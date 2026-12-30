const fs=require('node:fs')
const {spawn}=require('node:child_process')
const assert=require('node:assert/strict')
const {once}=require('node:events')
process.chdir(__dirname)
let child,state
const origin='http://127.0.0.1:41756'
const get=async()=> (await fetch(origin+'/estado')).json()
async function start(...args){
 child=spawn(process.execPath,['servidor.cjs','--test',...args],{windowsHide:true})
 child.stderr.pipe(process.stderr)
 await new Promise((resolve,reject)=>{
  child.on('exit',()=>reject(Error('Inicio fallido')))
  child.stdout.on('data',s=>{if(String(s).includes(origin))resolve()})
 })
 state=await get()
 assert(!state.activo)
}
async function stop(){
 const done=once(child,'exit')
 child.kill()
 await done
}
const send=(accion,extra={})=>fetch(origin+'/accion',{method:'POST',headers:{Origin:origin,'Content-Type':'application/json'},body:JSON.stringify({version:state.version,accion,...extra})})
async function act(...args){
 const r=await send(...args)
 const value=await r.json()
 assert.equal(r.status,200,value.fallo)
 state=value
}
async function main(){
 if(fs.existsSync('prueba.local'))fs.renameSync('prueba.local','prueba-'+Date.now()+'.fin')
 await start()
 assert.equal((await fetch(origin+'/accion',{method:'POST'})).status,403)
 const body={titulo:'Duplicado',prioridad:0,caso:'persistente'}
 const respuestas=await Promise.all(Array.from({length:12},()=>send('crear',body)))
 assert.equal(respuestas.filter(r=>r.ok).length,1)
 state=await get()
 const id=state.eventos.at(-1).id
 await act('aprobar',{id})
 await act('paso')
 const n=state.eventos.length
 await stop()
 await start()
 assert.equal(state.eventos.length,n)
 await act('activar')
 await act('alto')
 assert.equal((await send('paso')).status,409)
 await stop()
 await start()
 assert(state.detenido)
 await act('liberar')
 for(let i=0;i<32;i++)await act('paso')
 const eventos=state.eventos.filter(e=>e.id===id)
 assert.equal(eventos.at(-1).estado,'BLOQUEADA')
 assert.equal(eventos.filter(e=>e.estado==='ENTREGADA').length,3)
 await stop()
 const dir='motor/'+fs.readFileSync('prueba.local','utf8')+'/copias/'
 const copias=fs.readdirSync(dir).filter(s=>s.endsWith('.sha')).sort()
 const ultima=copias.at(-1).slice(0,-4)
 fs.appendFileSync(dir+ultima+'/cola.sqlite','daño simulado')
 await start('--recuperar')
 const restored=require('./respaldo.cjs').revisar('motor/'+fs.readFileSync('prueba.local','utf8')+'/coordinacion')
 assert.equal(restored,parseInt(copias.at(-2)))
 console.log('OK',n,'eventos de tareas al reiniciar, registros restaurados',restored,'de',Number(ultima))
 await stop()
}
main().catch(e=>{child?.kill();console.error(e);process.exitCode=1})
