'use strict'
const {test}=require('node:test'),assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const {ciclo,sha}=require('./ciclo.cjs')
const {iniciar}=require('./agentes.cjs')
for(const caso of ['cierre','alterada','paro','repetido','persistente','falso','modelo','cambio','revocada','sin cuota']){
 test(caso,async()=>{
 const root=fs.mkdtempSync(path.join(__dirname,'ensayo-monitor-'))
 let llamadas=0
 const dir=path.join(root,caso==='revocada'?'ciclo-vivo.local':'ciclo-prueba.local')
 const actor={modo:caso==='revocada'?'vivo':'prueba',control(){assert.equal(llamadas,0)},
  desarrollar(n,orden){
   llamadas++
   if(n===2){
    assert(orden.includes('instead of 43')&&!orden.includes('TEXTO EXTERNO'))
    if(caso==='cambio')fs.writeFileSync(path.join(dir,'entrega1.json'),'{}')
   }
   const contenido=JSON.stringify({items:[6,13,24],total:n===1||caso==='persistente'?0:43})
   return {id:String(n),modelo:caso==='modelo'?'otro':'gemini-3.5-flash-lite',contenido,sha:caso==='alterada'?'otro':sha(contenido)}
  },
  auditar(n){
   if(caso==='paro')fs.writeFileSync(path.join(root,'EMERGENCIA'),'')
   return {thread:caso==='repetido'?'1':String(n),suma:43,motivo:'TEXTO EXTERNO',estado:caso==='falso'||(n===2&&caso!=='persistente')?'VERIFICADA':'REABIERTA'}
  }
 }
 if(caso==='sin cuota'){
  await assert.rejects(iniciar(),/Sin verificación/)
  await assert.rejects(iniciar(()=>({soloCuota:true,excedentes:true})),/Sin verificación/)
  return
 }
 if(caso==='cierre'){
  const a=ciclo(actor,root)
  await assert.rejects(ciclo(actor,root),{code:'EEXIST'})
  assert.equal((await a).estado,'CERRADA')
  assert.equal(llamadas,2)
 }else{
  await assert.rejects(ciclo(actor,root))
  assert.equal(llamadas,['persistente','repetido','cambio'].includes(caso)?2:1)
  const log=fs.readFileSync(path.join(dir,'eventos.jsonl'),'utf8').trim().split('\n').map(JSON.parse)
  assert.equal(log.at(-1).estado,'BLOQUEADA')
  assert(!log.some(e=>e.estado==='CERRADA'))
 }
 })
}
