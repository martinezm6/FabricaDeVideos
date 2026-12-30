'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const {execFileSync}=require('node:child_process')
const {setTimeout:esperar}=require('node:timers/promises')
const {pausa,verificar,proyecto}=require('./control.cjs')
const local=f=>path.join(__dirname,f)
const puente=path.join(process.env.USERPROFILE,'.gemini/config/plugins/el-brian-bridge/sidecars/probe/sidecar.json')
const hash=x=>crypto.createHash('sha256').update(x).digest('hex')
const leer=f=>fs.readFileSync(f)
const seguro=(ok,m)=>{if(!ok)throw Error(m)}
const lock=local('arranque.local')
const original='a9d58afa6cf624d476c98ad0fa0b5d04ad8042a0fe4c6e601c12428b2072883c'
async function lanzar(modo){
 seguro(['ensayo','LAB-7003'].includes(modo),'Modo desconocido')
 pausa()
 if(require('./restaurar.cjs').restaurar(lock,puente,original))throw Error('Puente recuperado sin reenviar el encargo')
 const base=leer(puente)
 seguro(hash(base)===original,'Configuración externa distinta')
 seguro(modo==='ensayo'||!fs.existsSync(local('ciclo-vivo.local')),'Encargo reservado')
 const token=crypto.randomUUID(),fin=local(token+'.fin')
 fs.writeFileSync(lock,token,{flag:'wx'})
 let temporal
 try{
  const previo=verificar()
  console.log('Cuotas restantes (5 h, semana)',previo.gemini,previo.codex)
  const bin=execFileSync(path.join(process.env.SystemRoot,'System32/where.exe'),['codex.exe'],{windowsHide:true,encoding:'utf8'}).trim().split(/\r?\n/)[0]
  seguro(path.isAbsolute(bin)&&fs.existsSync(bin),'Codex inaccesible')
  const hasta=Date.now()+210000
  const cfg=JSON.parse(base)
  cfg.args=[__filename,'interno',token,modo,String(hasta),path.dirname(bin),previo.proyecto]
  temporal=Buffer.from(JSON.stringify(cfg))
  pausa()
  seguro(leer(puente).equals(base),'Cambio concurrente')
  fs.writeFileSync(local(token+'.respaldo.local'),JSON.stringify({hasta,temporal:hash(temporal),base:base.toString('base64')}),{flag:'wx'})
  fs.writeFileSync(puente,temporal)
  while(Date.now()<hasta){
   await esperar(500)
   pausa()
   seguro(leer(puente).equals(temporal),'El puente cambió')
   if(fs.existsSync(fin)){
    const r=JSON.parse(leer(fin))
    seguro(r.estado===(modo==='ensayo'?'PREPARADO':'CERRADA'),'Ejecución bloqueada')
    console.log(r)
    return
   }
  }
  throw Error('Tiempo agotado')
 }finally{
  if(temporal&&leer(puente).equals(temporal))fs.writeFileSync(puente,base)
  seguro(leer(puente).equals(base),'Revisar puente, cambio externo o restauración incompleta')
  fs.renameSync(lock,local(token+'.lock.fin'))
  console.log('Configuración original verificada')
 }
}
async function interno(token,modo,hasta,bin,id){
 seguro(/^[a-f0-9-]{36}$/.test(token)&&process.env.ANTIGRAVITY_LS_ADDRESS,'Contexto ausente')
 process.env.Path=bin+';'+process.env.Path
 const fin=local(token+'.fin')
 function activo(){
  pausa()
  seguro(leer(lock).toString()===token&&Date.now()<Number(hasta)&&proyecto()===id,'Sesión vencida')
 }
 activo()
 fs.writeFileSync(local(token+'.inicio.fin'),modo,{flag:'wx'})
 let estado='BLOQUEADA'
 try{
  let actual
  const guard=()=>{
   activo()
   if(!actual||actual.hasta<=Date.now())throw Error('Control vencido')
   return actual
  }
  guard.renovar=()=>{
   activo()
   actual=verificar()
   seguro(actual.proyecto===id,'Cambio de proyecto')
   guard()
  }
  guard.renovar()
  const actor=require('./agentes.cjs').agentes(guard)
  actor.control()
  if(modo==='ensayo')estado='PREPARADO'
  else if(modo==='LAB-7003')estado=(await require('./ciclo.cjs').ciclo(actor)).estado
 }finally{
  fs.writeFileSync(fin+'.part',JSON.stringify({modo,estado}),{flag:'wx'})
  fs.renameSync(fin+'.part',fin)
 }
}
const [accion,...args]=process.argv.slice(2)
if(require.main===module)(accion==='interno'?interno(...args):lanzar(accion||'ensayo')).catch(e=>{
 console.error('BLOQUEADO',e.status?'No se completó la lectura':e.message.split('\n')[0]);process.exitCode=1
})
