const {spawn}=require('node:child_process')
const assert=require('node:assert/strict')
const server=spawn(process.execPath,['servidor.cjs','--test'],{windowsHide:true})
const origin='http://127.0.0.1:41754'
server.stdout.once('data',async()=>{
 try{
 let state=await (await fetch(origin+'/estado')).json()
 async function send(accion,extra={}){
 const response=await fetch(origin+'/accion',{method:'POST',headers:{Origin:origin,'Content-Type':'application/json'},body:JSON.stringify({version:state.version,accion,...extra})})
 assert.equal(response.status,200)
 state=await response.json()
 }
 await send('crear',{titulo:'Prueba única',caso:'persistente',prioridad:0})
 const id=state.eventos.at(-1).id
 await send('aprobar',{id})
 for(let n=0;n<40;n++)await send('paso')
 assert.equal(state.eventos.findLast(e=>e.id===id).estado,'BLOQUEADA')
 await send('aprobar',{id})
 for(let n=0;n<6;n++)await send('paso')
 assert.equal(state.eventos.findLast(e=>e.id===id).estado,'CERRADA')
 await send('activar')
 assert(state.activo)
 await send('activar')
 assert(!state.activo)
 assert.equal((await fetch(origin+'/accion',{method:'POST'})).status,403)
 console.log('OK',state.eventos.length)
 }finally{server.kill()}
})
