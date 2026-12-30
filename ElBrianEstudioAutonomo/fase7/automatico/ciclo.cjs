'use strict'
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict')
const sha=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const base='Only return compact JSON, no markdown, no tools or files. Build a fictional inventory with exactly keys items and total. items is the sorted ascending array of integers 24,6,13. total is their sum.'
const negativo=' For this controlled negative test deliberately replace total with 0.'
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'))
function archivo(){
 const ruta=path.join(__dirname,'../../fase4b/continuo')
 const dato=f=>read(path.join(ruta,f+'.json'))
 return {
  modo:'archivo',
  desarrollar(n,orden){
   const e='e0'+n
   assert.equal(dato(e+'.solicitud').orden,orden)
   return dato(e)
  },
  auditar(n,huella){
   const r=dato('revision'+n), a=dato('e0'+n+'.dictamen')
   assert.equal(r.sha,huella)
   assert.equal(r.autor,'Codex CLI')
   assert.equal(r.e,'e0'+n)
   assert.equal(r.estado,a.estado)
   assert.equal(r.motivo,a.motivo)
   return {...a,thread:r.thread}
  }
 }
}
async function ciclo(actor,root=__dirname){
 const modo=actor.modo
 assert(['archivo','prueba','vivo'].includes(modo))
 const id=modo==='archivo'?'LAB-4003':'LAB-7003'
 const dir=path.join(root,'ciclo-'+modo+'.local')
 fs.mkdirSync(dir) // Exclusión por corrida. Incluso un fallo incierto conserva la reserva.
 const guardar=(nombre,x)=>fs.writeFileSync(path.join(dir,nombre+'.json'),JSON.stringify(x),{flag:'wx'})
 const log=(estado,n,extra={})=>{
  const ev={id,modo,revision:'r01',entrega:n,estado,fecha:new Date(),...extra}
  fs.appendFileSync(path.join(dir,'eventos.jsonl'),JSON.stringify(ev)+'\n')
  return ev
 }
 let n=1
 const plazo=Date.now()+240000
 const control=()=>{
  assert(!fs.existsSync(path.join(root,'EMERGENCIA')) && Date.now()<plazo)
  if(modo==='vivo')actor.control()
 }
 try{
  control()
  log('LISTA',n)
  let anterior='',hilo='',previa='',previaSha=''
  for(;n<=2;n++){
   control()
   const orden=id+'. '+base+(n===1?negativo:' Correct this audit finding. '+anterior)
   guardar('orden'+n,{orden})
   log('EN_CURSO',n)
   const d=await actor.desarrollar(n,orden)
   control()
   assert.equal(d.modelo,'gemini-3.5-flash-lite')
   assert(d.id && d.id!==previa && typeof d.contenido==='string' && d.contenido.length<1024)
   assert.equal(sha(d.contenido),d.sha)
   const bloque=d.contenido.trim().match(/^`{3}json\s*([\s\S]*?)\s*`{3}$/i)
   const obj=JSON.parse(bloque?bloque[1]:d.contenido)
   assert.deepEqual(Object.keys(obj).sort(),['items','total'])
   assert.deepEqual(obj.items,[6,13,24])
   assert(Number.isSafeInteger(obj.total))
   guardar('entrega'+n,{contenido:d.contenido,sha:d.sha})
   log('ENTREGADA',n,{sha:d.sha})
   log('EN_REVISION',n)
   control()
   const a=await actor.auditar(n,d.sha,obj)
   control()
   for(let j=1;j<=n;j++){
    const ent=read(path.join(dir,'entrega'+j+'.json'))
    assert.equal(sha(ent.contenido),j===n?d.sha:previaSha)
    assert.equal(ent.sha,sha(ent.contenido))
   }
   assert(a.thread && a.thread!==hilo)
   const suma=obj.items.reduce((x,y)=>x+y,0)
   assert.equal(a.suma,suma)
   assert.equal(a.estado,obj.total===suma?'VERIFICADA':'REABIERTA')
   guardar('dictamen'+n,{sha:d.sha,estado:a.estado,suma,hilo:sha(a.thread),conversacion:sha(d.id)})
   log(a.estado,n,{sha:d.sha})
   if(a.estado==='VERIFICADA')return log('CERRADA',n)
   if(n===2)throw Error('limite')
   assert.equal(obj.total,0)
   // El siguiente mensaje se construye con datos validados. Nunca reenvía texto libre.
   anterior='Items are correctly sorted, but the total is 0 instead of '+suma+'.'
   previa=d.id
   previaSha=d.sha
   hilo=a.thread
  }
 }catch(err){
  log('BLOQUEADA',n,{causa:err.code==='ERR_ASSERTION'?'control':'ejecucion'})
  throw err
 }
}
module.exports={ciclo,archivo,sha}
if(require.main===module){
 if(process.argv.length!==2)throw Error('Solo reproducción local')
 ciclo(archivo()).then(console.log).catch(e=>{console.error(e.code==='EEXIST'?'Corrida ya reservada. No se repite.':'Ciclo bloqueado',e.code);process.exitCode=1})
}
