const fs=require('node:fs')
const http=require('node:http')
const {randomUUID}=require('node:crypto')
const {abrir,C,A}=require('./motor/protocolo.cjs')
process.chdir(__dirname)
const test=process.argv.includes('--test')
const port=test?41754:41753
const host='127.0.0.1:'+port
const pages={'/':'index.html','/panel.js':'panel.js','/estilo.css':'estilo.css','/barrio.svg':'barrio.svg'}
const tipos={html:'text/html',js:'text/javascript',css:'text/css',svg:'image/svg+xml'}
const consumo=JSON.parse(fs.readFileSync('consumo.json'))
let lab,activo=false,error='',turno=C,version=0
function abrirPanel(){
  lab=abrir(test?'ensayo-'+Date.now():'ensayo-panel')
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
    if(lab.paso(rol)){version++;return}
  }
}
function aplicar(p){
  if(p.version!==version)throw Error('El panel cambió. Actualiza y vuelve a intentar.')
  if(p.accion==='crear')crear(p.titulo,p.caso,p.prioridad)
  else if(p.accion==='aprobar'){
    const t=tareas().find(t=>t.id===p.id)
    if(!t||!['PROPUESTA','BLOQUEADA'].includes(t.estado))throw Error('Revisa el estado')
    lab.publicar({...t,permiso:true,caso:t.estado==='BLOQUEADA'?'correcto':t.caso})
  }else if(p.accion==='activar')activo=!activo
  else if(p.accion==='paso'&&!activo)paso()
  else throw Error('Acción inválida')
  error=''
  version++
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
    json({activo,error,version,consumo,eventos:lab.leer().filter(e=>e.id)})
  }catch(e){res.statusCode=409;json({fallo:e.message})}
})
server.listen(port,'127.0.0.1',()=>{
  iniciar()
  setInterval(()=>{
    if(!activo)return
    try{paso()}catch(e){activo=false;error=e.message;version++}
  },2200)
  console.log('http://'+host)
})
