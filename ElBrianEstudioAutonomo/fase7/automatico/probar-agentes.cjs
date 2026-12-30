'use strict'
const {test}=require('node:test'),assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process')
const {randomUUID}=require('node:crypto')
test('Integración con ejecutables simulados y perfil ficticio',async t=>{
 const root=fs.mkdtempSync(path.join(__dirname,'ensayo-monitor-'))
 const proyecto=randomUUID(),side='el-brian-bridge/probe'
 function guardar(nombre,datos){
  const f=path.join(root,'.gemini',nombre)
  fs.mkdirSync(path.dirname(f),{recursive:true})
  fs.writeFileSync(f,typeof datos==='string'?datos:JSON.stringify(datos))
 }
 guardar('config/config.json',{sidecars:{[side]:{projectId:proyecto}}})
 guardar('config/projects/'+proyecto+'.json',{sidecar:{sidecarId:side},projectResources:{},permissionGrants:{permissionGrants:{}}})
 for(const f of ['agentes.cjs','ciclo.cjs'])fs.copyFileSync(path.join(__dirname,f),path.join(root,f))
 const original={...process.env}
 t.after(()=>{process.env=original})
 process.env={USERPROFILE:root,ANTIGRAVITY_LS_ADDRESS:'ficticio'}
 let entregas=0,auditorias=0,habilitado=true
 const control=()=>({proyecto,soloCuota:habilitado,excedentes:false,apiKey:false,codexIncluido:true,hasta:Date.now()+60000})
 const lineas=rows=>rows.map(r=>JSON.stringify(r)).join('\n')
 t.mock.method(cp,'spawnSync',(_,args)=>{
  assert.deepEqual(args,['login','status'])
  return {status:0,stdout:'Logged in using ChatGPT',stderr:''}
 })
 t.mock.method(cp,'execFileSync',(exe,args,ops)=>{
  assert.equal(ops.cwd,root)
  if(exe===process.execPath)return JSON.stringify({plan:'plus',credits:{hasCredits:false,balance:'0'},first:{usedPercent:1},second:{usedPercent:2}})
  if(exe==='codex.exe'){
   assert(!ops.env.ANTIGRAVITY_LS_ADDRESS)
   assert(args.includes('read-only')&&args.includes('--ephemeral'))
   auditorias++
   const text=JSON.stringify({estado:auditorias===1?'REABIERTA':'VERIFICADA',suma:43})
   return lineas([{type:'thread.started',thread_id:randomUUID()},{item:{type:'agent_message',text}},{type:'turn.completed'}])
  }
  assert.equal(args[0],'agentapi')
  if(args[1]==='new-conversation'){
   assert.equal(args[2],'--model=flash_lite')
   const id=randomUUID(),orden=args.at(-1)
   assert(orden.startsWith('LAB-7003.'))
   if(++entregas===2)assert(orden.includes('instead of 43'))
   const content=JSON.stringify({items:[6,13,24],total:entregas===1?0:43})
   guardar('antigravity/brain/'+id+'/.system_generated/logs/transcript.jsonl',lineas([{content:orden},{source:'MODEL',type:'PLANNER_RESPONSE',status:'DONE',model:'gemini-3.5-flash-lite',content}]))
   return JSON.stringify({response:{id}})
  }
  assert.equal(args[1],'get-conversation-metadata')
  return JSON.stringify({response:{conversationMetadata:{metadata:{projectId:proyecto,rootConversationId:args[2],workspaceUris:[],workspaces:[],staticConfig:{launchedMcpServers:[]}}}}})
 })
 const {iniciar}=require(path.join(root,'agentes.cjs'))
 const fin=await iniciar(control)
 assert.equal(fin.estado,'CERRADA')
 assert.equal(fin.id,'LAB-7003')
 habilitado=false
 await assert.rejects(iniciar(control),/Sin verificación/)
 assert.deepEqual([entregas,auditorias],[2,2])
})
