const fs=require('node:fs')
const path=require('node:path')
const crypto=require('node:crypto')
const {execFileSync}=require('node:child_process')
const {setTimeout:wait}=require('node:timers/promises')
const home=process.env.USERPROFILE
const config=path.join(home,'.gemini/config')
const app=path.join(home,'AppData/Local/Programs/antigravity/resources/bin/language_server.exe')
const local=name=>path.join(__dirname,name)
const save=(name,data)=>fs.writeFileSync(local(name),JSON.stringify(data,null,2),{flag:'wx'})
const log=(estado,datos={})=>fs.appendFileSync(local('eventos.jsonl'),JSON.stringify({fecha:new Date(),id:'LAB-4001',revision:'r01',estado,...datos})+'\n')
const sha=s=>crypto.createHash('sha256').update(s).digest('hex')
const project=process.env.BRIAN_PROJECT_ID
if(!project || !/^[a-f0-9-]{36}$/.test(project)) process.exit(0)
function check(ok){if(!ok) throw Error('control')}
function api(...args){
  return JSON.parse(execFileSync(app,['agentapi',...args],{encoding:'utf8',windowsHide:true,timeout:30000,stdio:['ignore','pipe','ignore']})).response
}
async function entrega(n,orden){
  const p=JSON.parse(fs.readFileSync(path.join(config,'projects',project+'.json')))
  check(p.sidecar.sidecarId==='el-brian-bridge/probe' && !Object.keys(p.projectResources).length && !Object.keys(p.permissionGrants.permissionGrants).length)
  check(JSON.parse(fs.readFileSync(path.join(config,'config.json'))).sidecars['el-brian-bridge/probe'].projectId===project)
  check(Date.now()<limite)
  const e='e0'+n
  save(e+'.solicitud.json',{orden})
  log('EN_CURSO',{e})
  const response=api('new-conversation','--model=flash_lite','--title=LAB-4001 '+e,orden)
  const id=JSON.stringify(response).match(/[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}/i)?.[0]
  check(id)
  save(e+'.id.json',{id})
  const meta=api('get-conversation-metadata',id).conversationMetadata.metadata
  check(meta.projectId===project && meta.rootConversationId===id && !meta.workspaceUris.length && !meta.workspaces.length && !meta.staticConfig.launchedMcpServers.length)
  const file=path.join(home,'.gemini/antigravity/brain',id,'.system_generated/logs/transcript.jsonl')
  for(let i=0;i<40;i++){
    await wait(750)
    if(!fs.existsSync(file)) continue
    const rows=fs.readFileSync(file,'utf8').trim().split(/\r?\n/).map(JSON.parse)
    if(rows.length<2) continue
    const m=rows[1]
    check(rows.length===2 && rows[0].content.includes(orden) && m.source==='MODEL' && m.type==='PLANNER_RESPONSE' && m.status==='DONE' && /flash-lite/.test(m.model))
    const digest=sha(m.content)
    save(e+'.json',{id,project,modelo:m.model,entrada:m.input_tokens,salida:m.output_tokens,contenido:m.content,sha:digest})
    log('ENTREGADA',{e,digest})
    log('EN_REVISION',{e})
    return digest
  }
  throw Error('timeout')
}
const limite=Number(process.argv[2])
async function main(){
  if(!process.env.ANTIGRAVITY_LS_ADDRESS||!(Date.now()<limite)||fs.existsSync(local('inicio.json')))return
  save('inicio.json',{limite})
  const tarea='LAB-4001. Only return compact JSON, no markdown, no tools or files. Build a fictional inventory with exactly keys items and total. items is the sorted ascending array of integers 17,4,9. total is their sum.'
  log('LISTA',{tarea})
  const digest=await entrega(1,tarea+' For this controlled negative test deliberately replace total with 0.')
  while(Date.now()<limite){
    await wait(1000)
    if(!fs.existsSync(local('revision1.json')))continue
    const a=JSON.parse(fs.readFileSync(local('revision1.json')))
    check(a.sha===digest && a.estado==='REABIERTA' && sha(JSON.parse(fs.readFileSync(local('e01.json'))).contenido)===digest)
    log(a.estado,a)
    await entrega(2,tarea+' Correct the previous defect. '+a.motivo)
    return
  }
}
main().catch(()=>log('BLOQUEADA'))
