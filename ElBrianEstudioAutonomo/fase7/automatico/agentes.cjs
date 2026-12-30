'use strict'
// Solo para el sidecar aislado. El panel no expone este módulo.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {execFileSync,spawnSync}=require('node:child_process')
const {setTimeout:wait}=require('node:timers/promises')
const {sha,ciclo}=require('./ciclo.cjs')
const home=process.env.USERPROFILE
const leer=f=>JSON.parse(fs.readFileSync(f,'utf8'))
const opts={cwd:__dirname,windowsHide:true,encoding:'utf8',timeout:20000,stdio:['pipe','pipe','pipe']}
function agentes(verificar){
 const side='el-brian-bridge/probe'
 const config=path.join(home,'.gemini/config')
 const app=path.join(home,'AppData/Local/Programs/antigravity/resources/bin/language_server.exe')
 const api=(...args)=>JSON.parse(execFileSync(app,['agentapi',...args],opts)).response
 const env=Object.fromEntries(Object.entries(process.env).filter(([k])=>/^(path|pathext|userprofile|home|systemroot|temp|tmp|appdata|localappdata|comspec|windir|username)$/i.test(k)))
 let proyecto
 function control(){
  if(fs.existsSync(path.join(__dirname,'../EMERGENCIA'))||fs.existsSync(path.join(__dirname,'EMERGENCIA')))throw Error('Emergencia')
  const b=verificar?.()
  if(b?.soloCuota!==true||b.excedentes!==false||b.apiKey!==false||b.codexIncluido!==true||
     !Number.isSafeInteger(b.hasta)||b.hasta<=Date.now()||b.hasta>Date.now()+300000)
   throw Error('Sin verificación vigente de cuota incluida para ambos agentes')
  assert(process.env.ANTIGRAVITY_LS_ADDRESS)
  assert(!Object.keys(process.env).some(k=>/^(OPENAI_API_KEY|CODEX_API_KEY|GEMINI_API_KEY|GOOGLE_API_KEY|GOOGLE_APPLICATION_CREDENTIALS|OPENAI_BASE_URL|CODEX_HOME)$/i.test(k)))
  const id=leer(path.join(config,'config.json')).sidecars[side].projectId
  assert(/^[a-f0-9-]{36}$/.test(id)&&id===b.proyecto&&(!proyecto||proyecto===id))
  proyecto=id
  const p=leer(path.join(config,'projects',id+'.json'))
  assert(p.sidecar.sidecarId===side&&!Object.keys(p.projectResources).length&&!Object.keys(p.permissionGrants.permissionGrants).length)
 }
 function cuota(){
  verificar.renovar?.()
  control()
  const login=spawnSync('codex.exe',['login','status'],{...opts,env})
  assert(login.status===0&&/Logged in using ChatGPT/.test(login.stdout+login.stderr))
  const q=JSON.parse(execFileSync(process.execPath,['cuota.cjs'],{...opts,env}))
  assert(q.credits?.hasCredits===false&&q.credits.balance==='0'&&q.plan==='plus'&&[q.first,q.second].every(x=>Number.isFinite(x?.usedPercent)&&x.usedPercent<90))
  control()
 }
 return {modo:'vivo',control,
  async desarrollar(n,orden){
   cuota()
   const res=api('new-conversation','--model=flash_lite','--title=LAB-7003 e0'+n,orden)
   const id=JSON.stringify(res).match(/[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}/i)?.[0]
   assert(id)
   const m=api('get-conversation-metadata',id).conversationMetadata.metadata
   assert(m.projectId===proyecto&&m.rootConversationId===id&&!m.workspaceUris.length&&!m.workspaces.length&&!m.staticConfig.launchedMcpServers.length)
   const f=path.join(home,'.gemini/antigravity/brain',id,'.system_generated/logs/transcript.jsonl')
   for(let i=0;i<40;i++){
    await wait(750)
    control()
    if(!fs.existsSync(f))continue
    const rows=fs.readFileSync(f,'utf8').trim().split(/\r?\n/).map(JSON.parse)
    if(rows.length<2)continue
    const r=respuesta(rows,orden)
    if(!r)continue
    if(r.status!=='DONE')continue
    return {id,modelo:r.model,contenido:r.content,sha:sha(r.content)}
   }
   throw Error('Tiempo agotado')
  },
  auditar(n,digest,obj){
   cuota()
   const input='LAB-7003 e0'+n+'. No tools. Audit inventory. Required items 24,6,13 sorted ascending and total equal to sum. Return suma as computed sum and estado REABIERTA if defective or VERIFICADA if correct. Data: '+JSON.stringify(obj)
   const args=['exec','--ignore-user-config','--ignore-rules','--ephemeral','--skip-git-repo-check','--sandbox','read-only','--json','--output-schema','dictamen.schema.json','-']
   const rows=execFileSync('codex.exe',args,{...opts,env,input,timeout:75000}).trim().split(/\r?\n/).map(JSON.parse)
   assert(rows.at(-1).type==='turn.completed'&&rows.every(r=>!r.item||['agent_message','reasoning'].includes(r.item.type)))
   const a=JSON.parse(rows.findLast(r=>r.item?.type==='agent_message').item.text)
   return {...a,thread:rows.find(r=>r.type==='thread.started')?.thread_id}
  }
 }
}
async function iniciar(verificar){
 const actor=agentes(verificar)
 actor.control()
 return ciclo(actor)
}
function respuesta(rows,orden){
 assert(rows[0].content.includes(orden))
 if(rows[1]?.tool_calls?.length){
  const t=rows[1]
  assert(t.type==='PLANNER_RESPONSE'&&t.source==='MODEL'&&t.model==='gemini-3.5-flash-lite'&&!t.content)
  assert(t.tool_calls.length===1&&t.tool_calls[0].name==='update_focus')
  assert.deepEqual(Object.keys(t.tool_calls[0].args),['focus'])
  if(rows.length<4)return
  assert(rows.length===4&&t.status==='DONE'&&rows[2].type==='GENERIC'&&rows[2].source==='MODEL'&&rows[2].status==='DONE'&&rows[2].content.endsWith('\nOK')&&!rows[2].tool_calls?.length)
 }else assert(rows.length===2)
 const r=rows.at(-1)
 assert(r.source==='MODEL'&&r.type==='PLANNER_RESPONSE'&&!r.tool_calls?.length)
 return r
}
module.exports={iniciar,agentes,respuesta}
if(require.main===module)iniciar().catch(e=>{console.error(e.message);process.exitCode=1})
