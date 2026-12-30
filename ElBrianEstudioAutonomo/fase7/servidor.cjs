const path=require('node:path')
const fs=require('node:fs')
const http=require('node:http')
const {randomUUID}=require('node:crypto')
const {abrir,C,A}=require('./motor/protocolo.cjs')
process.chdir(__dirname)
const test=process.argv.includes('--test')
const port=test?41758:41757
const monitor=require('./produccion.cjs')
let produccion={error:'Monitor en pausa'}
function actualizar(){
 if(test||fs.existsSync(alto))return
 produccion=monitor.consultar()
 for(const t of produccion.tareas||[]){
   const f='recepcion-'+t.id.replaceAll('/','-')+'.json'
   if(fs.existsSync(f))t.recibida=JSON.parse(fs.readFileSync(f,'utf8')).base===produccion.base
 }
}
const host='127.0.0.1:'+port
const pages={'/':'index.html','/panel.js':'panel.js','/estilo.css':'estilo.css','/barrio.svg':'barrio.svg'}
const tipos={html:'text/html',js:'text/javascript',css:'text/css',svg:'image/svg+xml'}
const consumo=JSON.parse(fs.readFileSync('consumo.json'))
const {copiar,restaurar,revisar}=require('./respaldo.cjs')
const {guardar}=require('./motor/protocolo.cjs')
const puntero=test?'prueba.local':'panel.local'
const alto=test?'prueba.stop':'EMERGENCIA'
let pasos=0
function respaldo(){
 try{copiar(lab)}catch(e){detener(e.message);throw e}
}
function detener(motivo){
 activo=false
 error=motivo
 guardar(alto,motivo)
 version++
}
let lab,activo=false,error='',turno=C,version=Date.now()
function abrirPanel(){
  let nombre=fs.existsSync(puntero)?fs.readFileSync(puntero,'utf8'):'ensayo-'+randomUUID()
  if(!/^ensayo-[a-z0-9-]+$/.test(nombre))throw Error('Identificador inválido')
  if(process.argv.includes('--recuperar')){
    const copia=restaurar(nombre)
    console.log('Restaurados',copia.cantidad,'eventos en',copia.nuevo)
    nombre=copia.nuevo
  }
  const dir=path.join(__dirname,'motor',nombre,'coordinacion')
  if(fs.existsSync(puntero))revisar(dir)
  lab=abrir(nombre)
  guardar(puntero,nombre)
  lab.firmar(C)
  lab.firmar(A)
}
function tareas(){
  const eventos=lab.leer().filter(e=>e.id)
  return [...new Map(eventos.map(e=>[e.id,e])).values()]
}
function crear(titulo,caso,prioridad,permiso=false,dep=[]){
  if(typeof titulo!=='string'||!titulo.trim()||titulo.length>72)throw Error('Revisa el nombre')
  lab.publicar({titulo:titulo.trim(),caso,prioridad,archivo:'datos/'+randomUUID()+'.txt',permiso,dep})
}
function iniciar(){
  abrirPanel()
  if(tareas().length)return
  crear('Validar orden de fotogramas','corregible',1,true)
  crear('Comprobar manifiesto de tomas','correcto',2,true)
  for(let n=0;n<40;n++) if(!lab.paso(C)&&!lab.paso(A))break
  crear('Revisar continuidad de utilería','correcto',1)
  crear('Simular entrega de secuencia','corregible',2,true)
  crear('Verificar nombres de archivo','correcto',3,true,['LAB-0004'])
}
function paso(){
  for(let i=0;i<2;i++){
    const rol=turno
    turno=rol===C?A:C
    if(lab.paso(rol)){
      version++
      pasos++
      if(pasos%5===0)respaldo()
      if(pasos>=100)detener('Límite de 100 pasos')
      return
    }
  }
}
function aplicar(p){
  if(p.accion==='alto'){detener('Parada de emergencia');return}
  if(p.accion==='liberar'&&p.version===version&&fs.existsSync(alto)){
    revisar(lab.raiz)
    fs.renameSync(alto,alto+'.'+randomUUID()+'.fin')
    actualizar();pasos=0;error='';version++;return
  }
  if(fs.existsSync(alto))throw Error('Parada de emergencia activa')
  if(p.version!==version)throw Error('El panel cambió. Actualiza y vuelve a intentar.')
  if(p.accion==='crear')crear(p.titulo,p.caso,p.prioridad)
  else if(p.accion==='aprobar'){
    const t=tareas().find(t=>t.id===p.id)
    if(!t||!['PROPUESTA','BLOQUEADA'].includes(t.estado))throw Error('Revisa el estado')
    lab.publicar({...t,permiso:true,caso:t.estado==='BLOQUEADA'?'correcto':t.caso})
  }else if(p.accion==='activar'){activo=!activo;if(activo)pasos=0}
  else if(p.accion==='paso'&&!activo)paso()
  else throw Error('Acción inválida')
  if(!fs.existsSync(alto))error=''
  version++
  respaldo()
}
const server=http.createServer(async(req,res)=>{
  res.setHeader('Cache-Control','no-store')
  res.setHeader('Content-Security-Policy',"default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'")
  const json=data=>{res.setHeader('Content-Type','application/json');res.end(JSON.stringify(data))}
  if(req.headers.host!==host){res.writeHead(403);return res.end()}
  const file=Object.hasOwn(pages,req.url)&&pages[req.url]
  if(req.method==='GET'&&file){
    res.setHeader('Content-Type',tipos[file.split('.').pop()]+'; charset=utf-8')
    return res.end(fs.readFileSync(file))
  }
  try{
    if(req.method==='POST'&&req.url==='/accion'&&req.headers.origin==='http://'+host&&req.headers['content-type']==='application/json'){
      let body=''
      req.setEncoding('utf8')
      for await(const part of req){body+=part;if(body.length>2048)throw Error('Solicitud extensa')}
      aplicar(JSON.parse(body))
    }else if(req.method!=='GET'||req.url!=='/estado'){res.writeHead(403);return res.end()}
    json({produccion,activo,detenido:fs.existsSync(alto),error,version,consumo,eventos:lab.leer().filter(e=>e.id)})
  }catch(e){res.statusCode=409;json({fallo:e.message})}
})
server.listen(port,'127.0.0.1',()=>{
  iniciar()
  actualizar()
  setInterval(actualizar,15000)
  respaldo()
  if(fs.existsSync(alto))error=fs.readFileSync(alto,'utf8')
  setInterval(()=>{
    if(!activo)return
    try{
      if(fs.existsSync(alto)){detener('Parada de emergencia');return}
      const antes=version
      paso()
      if(antes===version){activo=false;version++;respaldo()}
    }catch(e){detener(e.message)}
  },2200)
  console.log('http://'+host)
})
