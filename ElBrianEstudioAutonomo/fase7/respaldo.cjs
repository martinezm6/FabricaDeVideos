const fs=require('node:fs')
const path=require('node:path')
const {DatabaseSync}=require('node:sqlite')
const {createHash,randomUUID}=require('node:crypto')
const {guardar}=require('./motor/protocolo.cjs')
const hash=b=>createHash('sha256').update(b).digest('hex')
function revisar(dir){
  const db=new DatabaseSync(path.join(dir,'cola.sqlite'),{readOnly:true})
  try{
    if(db.prepare('pragma integrity_check').get().integrity_check!=='ok') throw Error('SQLite dañado')
    const filas=db.prepare('select dato from eventos order by n').all()
    for(const fila of filas){
      const e=JSON.parse(fila.dato)
      for(const [nombre,digest] of [[e.evidencia,e.sha],[e.auditoria,e.shaAuditoria]]){
        if(!nombre||!digest)continue
        if(!/^evidencias\/LAB-\d+\/r\d+\/e\d+\/(CODEX|ANTIGRAVITY)\/(entrega.txt|dictamen.json)$/.test(nombre))throw Error('Ruta inválida')
        if(hash(fs.readFileSync(path.join(dir,nombre)))!==digest)throw Error('Evidencia alterada')
      }
    }
    return filas.length
  }finally{db.close()}
}
function firma(dir){
  const h=createHash('sha256')
  for(const f of fs.readdirSync(dir,{recursive:true}).sort()){
    const p=path.join(dir,f)
    const st=fs.lstatSync(p)
    if(st.isSymbolicLink())throw Error('Enlace en respaldo')
    if(st.isFile())h.update(JSON.stringify([f,hash(fs.readFileSync(p))]))
  }
  return h.digest('hex')
}
function copiar(lab){
  const n=lab.leer().length
  const raiz=path.dirname(lab.raiz)
  const dir=path.join(raiz,'copias')
  fs.mkdirSync(dir,{recursive:true})
  const destino=path.join(dir,String(n).padStart(10,'0'))
  if(fs.existsSync(destino+'.sha')) return
  revisar(lab.raiz)
  const tmp=destino+'-'+randomUUID()
  fs.mkdirSync(tmp)
  const origen=new DatabaseSync(path.join(lab.raiz,'cola.sqlite'))
  try{origen.prepare('VACUUM INTO ?').run(path.join(tmp,'cola.sqlite'))}finally{origen.close()}
  const ev=path.join(lab.raiz,'evidencias')
  if(fs.existsSync(ev))fs.cpSync(ev,path.join(tmp,'evidencias'),{recursive:true})
  if(revisar(tmp)!==n)throw Error('Copia incompleta')
  if(fs.existsSync(destino))fs.renameSync(destino,destino+'.parcial-'+randomUUID())
  fs.renameSync(tmp,destino)
  guardar(destino+'.sha',firma(destino))
}
function restaurar(nombre){
  const raiz=path.join(__dirname,'motor',nombre)
  const dir=path.join(raiz,'copias')
  for(const f of fs.readdirSync(dir).filter(x=>/^\d{10}\.sha$/.test(x)).sort().reverse()){
    const origen=path.join(dir,f.slice(0,-4))
    try{
      if(firma(origen)!==fs.readFileSync(origen+'.sha','utf8'))continue
      const cantidad=revisar(origen)
      const nuevo='ensayo-'+randomUUID()
      const destino=path.join(__dirname,'motor',nuevo,'coordinacion')
      fs.cpSync(origen,destino,{recursive:true})
      if(firma(destino)===firma(origen))return {nuevo,cantidad}
    }catch{continue}
  }
  throw Error('Sin copia válida')
}
module.exports={copiar,restaurar,revisar}
