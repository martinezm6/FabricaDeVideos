const fs=require('node:fs')
const path=require('node:path')
const {createHash}=require('node:crypto')
const huella=texto=>createHash('sha256').update(texto).digest('hex')
const raiz=path.resolve(process.env.BRIAN_RAIZ || path.join(require('os').homedir(),'OneDrive/Desktop/ANTIGRAVITY/fabrica-videos'))
const archivos=['PROTOCOLO_TRABAJO','ESTADO_PROYECTO','DECISIONES','ENCARGOS_TECNICOS','REPORTE_DESARROLLO','AUDITORIA']
function archivo(nombre){
  const ruta=path.join(raiz,'coordinacion',nombre)
  if(!fs.realpathSync(ruta).startsWith(fs.realpathSync(raiz)+path.sep))throw Error('Ruta externa')
  return fs.readFileSync(ruta,'utf8')
}
function evidencia(){
 const casos={bad:'INVALID_CLIP_CHECKSUM',empty:'MISSING_CLIP_CHECKSUM',nosha:'MISSING_CLIP_CHECKSUM',swap:'CLIP_CHECKSUM_MISMATCH',stale:'STALE_SHOT_CLIP',crash:'MISSING_OR_STALE_SHOT_REPORT',silent:'MISSING_OR_STALE_SHOT_REPORT',valid:'OK'}
 return Object.entries(casos).map(([caso,esperado])=>{
   try{
     const raw=archivo('evidencias/EB-T-0004/r01/e02/codex/'+caso+'/report.json')
     const r=JSON.parse(raw)
     const ok=r.episodio_id==='EP_EB0004_TEST' && (caso==='valid'?
       r.ok===true && r.estado==='ok':r.ok===false && r.estado==='failed' && raw.includes(esperado))
     return {caso,esperado,ok,sha:huella(raw)}
   }catch{return {caso,esperado,ok:false}}
 })
}
function leer(){
 for(const f of ['producir_episodio.py','motor_v5','personajes'])fs.accessSync(path.join(raiz,f))
 const docs=archivos.map(n=>archivo(n+'.md'))
 const [protocolo,,,encargos,desarrollo,auditoria]=docs
 const version=protocolo.match(/Protocolo (\d+\.\d+)/)?.[1]
 const roles=['CODEX','ANTIGRAVITY']
 const reservas=roles.filter(r=>fs.existsSync(path.join(raiz,'coordinacion',r+'.lock')))
 const firmas=[encargos,desarrollo].map((doc,i)=>{
    const firma=doc.split('\n').filter(l=>l.startsWith('ACUSE_PROTOCOLO |')).at(-1)?.split(' | ')
    return firma?.[1]===version && firma?.[3]?.toUpperCase()===roles[i]
 })
 const cambios=[]
 for(const [rol,doc] of [['Antigravity',desarrollo],['Auditoría',auditoria]]){
   for(const bloque of doc.split(/^## /m).slice(1)){
     const titulo=bloque.split('\n')[0]
     const id=titulo.match(/EB-T-\d{4}\/r\d+\/e\d+/)?.[0]
     const fecha=titulo.match(/\d{4}-\d\d-\d\dT[\d:.+-]+/)?.[0]
     const estado=(rol==='Auditoría'?bloque:titulo).match(/\b(EN_CURSO|ENTREGADA|BLOQUEADA|CERRADA|REABIERTA|PENDIENTE_VERIFICACION)\b/g)?.at(-1)
     if(id&&fecha&&estado&&Number.isFinite(Date.parse(fecha)))cambios.push({id,fecha,estado,rol})
   }
 }
 cambios.sort((a,b)=>Date.parse(b.fecha)-Date.parse(a.fecha))
 const informes=evidencia()
 const tareas=bandeja(cambios,desarrollo)
 const base=huella(JSON.stringify([docs.map(huella),reservas,informes,tareas]))
 if(docs.some((texto,i)=>texto!==archivo(archivos[i]+'.md')))throw Error('Lectura concurrente')
 return {version,firmas,reservas,cambios,informes,base,tareas}
}
let ultimo
function consultar(){
 try{
   const datos=leer()
   if(datos.base!==ultimo){
     const registro=path.join(__dirname,'seguimiento.jsonl')
     const anterior=fs.existsSync(registro)?fs.readFileSync(registro,'utf8').trim().split('\n').at(-1):''
     if(!anterior.includes(datos.base))fs.appendFileSync(registro,JSON.stringify({...datos,fecha:new Date()})+'\n')
     ultimo=datos.base
   }
   return {...datos,hora:new Date()}
 }catch{return {error:'Lectura pendiente. Se reintentará automáticamente.'}}
}
module.exports={consultar}
function verificarEntrega(id,desarrollo){
 const bloque=desarrollo.split(/^## /m).find(b=>b.split('\n')[0].includes(id+' · ENTREGADA'))
 if(!bloque)return []
 const pruebas=new Map()
 for(const linea of bloque.split('\n')){
   const archivo=linea.match(/\x60((?:motor_v5|coordinacion\/evidencias)\/[a-zA-Z0-9_.\/-]+)\x60/)?.[1]
   const esperado=linea.match(/\b[a-f0-9]{64}\b/ig)?.at(-1)?.toLowerCase()
   if(!archivo||!esperado||archivo.includes('..'))continue
   if(!archivo.startsWith('coordinacion/evidencias/'+id+'/antigravity/')&&!/^motor_v5\/[\w-]+\.py$/.test(archivo))continue
   try{
     const file=fs.realpathSync(path.join(raiz,archivo))
     if(!file.startsWith(fs.realpathSync(raiz)+path.sep)||fs.statSync(file).size>16*1024*1024)throw Error()
     const actual=huella(fs.readFileSync(file))
     pruebas.set(archivo,{archivo,esperado,actual,ok:esperado===actual})
   }catch{pruebas.set(archivo,{archivo,esperado,ok:false})}
 }
 return [...pruebas.values()]
}
function bandeja(cambios,desarrollo){
 const vistos=new Set()
 const tareas=[]
 for(const evento of cambios){
   const clave=evento.id.split('/')[0]
   if(vistos.has(clave))continue
   vistos.add(clave)
   const pruebas=evento.estado==='ENTREGADA'?verificarEntrega(evento.id,desarrollo):[]
   tareas.push({...evento,pruebas})
 }
 return tareas
}
