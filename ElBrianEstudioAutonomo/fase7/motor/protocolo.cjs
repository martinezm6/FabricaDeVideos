const fs = require('node:fs')
const path = require('node:path')
const {randomUUID, createHash} = require('node:crypto')
const {execFileSync} = require('node:child_process')
const {DatabaseSync} = require('node:sqlite')
const hash = data => createHash('sha256').update(data).digest('hex')
const C = 'CODEX', A = 'ANTIGRAVITY'
const numero = n => String(n).padStart(2,'0')
const acciones = {
  LISTA:'desarrollar', REABIERTA:'corregir', EN_CURSO:'entregar',
  ENTREGADA:'auditar', EN_REVISION:'dictaminar', VERIFICADA:'cerrar',
  BLOQUEADA:'resolver bloqueo', PENDIENTE_VERIFICACION:'revisar evidencia',
  PROPUESTA:'esperar permiso', CERRADA:'fin'
}
function validar(ok, mensaje) {
  if (!ok) throw Error(mensaje)
}
function proceso(nombre, datos) {
  return JSON.parse(execFileSync(process.execPath,[path.join(__dirname,nombre+'.cjs')],{
    cwd:__dirname, input:JSON.stringify(datos), timeout:4000, windowsHide:true,
    env:{SystemRoot:process.env.SystemRoot}, encoding:'utf8'
  }))
}
function guardar(ruta, texto) {
  const temporal = ruta+'.'+randomUUID()
  fs.writeFileSync(temporal,texto,{flag:'wx'})
  fs.renameSync(temporal,ruta)
}
function abrir(nombre) {
  validar(/^ensayo-[a-z0-9-]+$/.test(nombre),'Nombre de ensayo inválido')
  const raiz = path.join(__dirname,nombre,'coordinacion')
  for (const carpeta of [path.dirname(raiz),raiz]) {
    if (!fs.existsSync(carpeta)) fs.mkdirSync(carpeta)
    validar(!fs.lstatSync(carpeta).isSymbolicLink(),'Enlace rechazado')
  }
  const ruta = archivo => path.join(raiz,archivo)
  const db = new DatabaseSync(ruta('cola.sqlite'))
  db.exec(`PRAGMA busy_timeout=3000;
    CREATE TABLE IF NOT EXISTS eventos(n INTEGER PRIMARY KEY, dato TEXT NOT NULL)`)
  const leer = () => db.prepare('SELECT dato FROM eventos ORDER BY n').all().map(r=>JSON.parse(r.dato))
  function sesion(rol,fn) {
    validar([A,C].includes(rol),'Rol inválido')
    const uuid = randomUUID()
    const lock = ruta(rol+'.lock')
    fs.writeFileSync(lock,uuid+' '+new Date().toISOString(),{flag:'wx'})
    try {
      db.exec('BEGIN IMMEDIATE')
      const eventos = leer()
      const tareas = new Map()
      for (const e of eventos) if(e.id) tareas.set(e.id,e)
      const acuse = quien => eventos.some(e=>e.rol===quien && e.tipo==='ACUSE_PROTOCOLO' && e.version==='1.2')
      function registrar(tipo, datos={}) {
        const evento = {...datos,tipo,rol,uuid,version:'1.2',fecha:new Date().toISOString(),
          evento:(rol===A?'AG-':'LAB-')+randomUUID(),base:'laboratorio-1.2'}
        if(evento.estado) evento.siguiente=acciones[evento.estado]
        db.prepare('INSERT INTO eventos(dato) VALUES (?)').run(JSON.stringify(evento))
        return evento
      }
      function avanzar(t,estado,extra={}) {
        const tecnico=['EN_CURSO','ENTREGADA'].includes(estado)
        validar(rol===(tecnico?A:C),'Autor incorrecto')
        return registrar(tecnico?'DESARROLLO':(['PROPUESTA','LISTA','BLOQUEADA'].includes(estado)?'ENCARGO':'AUDITORIA'),
          {...t,...extra,estado})
      }
      const resultado = fn({tareas,registrar,avanzar,acuse,eventos})
      validar(fs.readFileSync(lock,'utf8').startsWith(uuid+' '),'Cambió la reserva')
      db.exec('COMMIT')
      return resultado
    } catch(error) {
      if(db.isTransaction) db.exec('ROLLBACK')
      throw error
    } finally {
      if(fs.readFileSync(lock,'utf8').startsWith(uuid+' ')) fs.renameSync(lock,lock+'.'+uuid+'.fin')
    }
  }
  function firmar(rol) {
    sesion(rol,({acuse,registrar})=>{
      if(!acuse(rol)) registrar('ACUSE_PROTOCOLO',{regla:rol===C?'Verificar ambas firmas y huellas':'Liberar rutas al entregar'})
    })
  }
  function publicar({titulo,caso,prioridad=2,dep=[],archivo,permiso=false,id}) {
    return sesion(C,({tareas,acuse,avanzar,registrar})=>{
      validar(acuse(C),'Falta acuse de Codex')
      validar(['correcto','corregible','persistente'].includes(caso),'Caso inválido')
      validar([0,1,2,3].includes(prioridad) && typeof permiso==='boolean','Datos inválidos')
      validar(/^datos\/[a-z0-9_-]+\.txt$/.test(archivo),'Ruta fuera del laboratorio')
      validar(Array.isArray(dep)&&dep.every(d=>/^LAB-\d{4}$/.test(d)),'Dependencia inválida')
      const anterior=tareas.get(id)
      if(id) validar(anterior && anterior.estado!=='EN_CURSO','Revisión ocupada o desconocida')
      if(anterior) validar(![...tareas.values()].some(u=>u.dep.includes(id)&&['EN_CURSO','ENTREGADA','EN_REVISION','VERIFICADA'].includes(u.estado)),'Dependencia ocupada')
      const clave=id || 'LAB-'+String(tareas.size+1).padStart(4,'0')
      const revision='r'+numero(anterior?Number(anterior.revision.slice(1))+1:1)
      const t={titulo,id:clave,revision,entrega:'e00',caso,archivo,prioridad,dep,orden:anterior?.orden ?? tareas.size,permiso}
      if(permiso) registrar('DECISION',{referencia:clave+'/'+revision,alcance:'simulación técnica autorizada'})
      avanzar(t,permiso?'LISTA':'PROPUESTA')
      return clave
    })
  }
  function paso(rol) {
    return sesion(rol,({tareas,acuse,avanzar,eventos})=>{
      if(!acuse(rol)) return false
      const lista=[...tareas.values()]
      function ciclo(id,visitados=new Set()) {
        if(visitados.has(id)) return true
        const t=tareas.get(id)
        if(!t || t.estado==='CERRADA') return false
        return t.dep.some(d=>ciclo(d,new Set([...visitados,id])))
      }
      if(rol===A) {
        const actual=lista.find(t=>t.estado==='EN_CURSO')
        if(actual) {
          const resultado=proceso('desarrollo',{...actual,entrega:Number(actual.entrega.slice(1))})
          const evidencia=escribir(actual,A,resultado)
          return avanzar(actual,'ENTREGADA',{evidencia,sha:hash(resultado),liberada:true})
        }
        const t=lista.filter(t=>['LISTA','REABIERTA'].includes(t.estado)&&t.permiso &&
          t.dep.every(d=>tareas.get(d)?.estado==='CERRADA') &&
          !lista.some(u=>u.id!==t.id && u.archivo===t.archivo && u.liberada===false))
          .sort((a,b)=>a.prioridad-b.prioridad||a.orden-b.orden)[0]
        if(!t) return false
        return avanzar(t,'EN_CURSO',{entrega:'e'+numero(Number(t.entrega.slice(1))+1),
          liberada:false,sha:null,evidencia:null,dictamen:null,shaAuditoria:null,auditoria:null})
      }
      const circular=lista.find(t=>t.estado==='LISTA'&&ciclo(t.id))
      if(circular) return avanzar(circular,'BLOQUEADA',{motivo:'Ciclo de dependencias'})
      if(!acuse(A)) return false
      const recuperada=lista.find(t=>t.estado==='PENDIENTE_VERIFICACION' &&
        fs.existsSync(ruta(t.evidencia)) && hash(fs.readFileSync(ruta(t.evidencia)))===t.sha &&
        (!t.shaAuditoria || (fs.existsSync(ruta(t.auditoria)) && hash(fs.readFileSync(ruta(t.auditoria)))===t.shaAuditoria)))
      if(recuperada) return avanzar(recuperada,'EN_REVISION',{motivo:'Evidencia recuperada'})
      const t=lista.find(t=>['ENTREGADA','EN_REVISION','VERIFICADA'].includes(t.estado))
      if(!t) return false
      if(t.estado==='ENTREGADA') return avanzar(t,'EN_REVISION')
      const valida=t.liberada && fs.existsSync(ruta(t.evidencia)) && hash(fs.readFileSync(ruta(t.evidencia)))===t.sha
      if(!valida) return avanzar(t,'PENDIENTE_VERIFICACION',{motivo:'C2 evidencia ausente o modificada'})
      if(t.estado==='VERIFICADA') {
        if(!fs.existsSync(ruta(t.auditoria)) || hash(fs.readFileSync(ruta(t.auditoria)))!==t.shaAuditoria)
          return avanzar(t,'PENDIENTE_VERIFICACION',{motivo:'Dictamen ausente o modificado'})
        const ref=t.id+'/'+t.revision
        validar(t.dictamen===ref+'/'+t.entrega+'/'+t.sha && eventos.some(e=>e.tipo==='DECISION'&&e.referencia===ref),'Falta aprobación')
        return avanzar(t,'CERRADA')
      }
      const resultado=fs.readFileSync(ruta(t.evidencia),'utf8')
      const prueba=proceso('auditoria',{...t,resultado})
      const informe={C1:prueba.motivo,C2:'SHA-256 conforme',sha:t.sha,resultado}
      const auditoria=escribir(t,C,JSON.stringify(informe,null,2))
      const estado=prueba.ok?'VERIFICADA':t.entrega==='e03'?'BLOQUEADA':'REABIERTA'
      return avanzar(t,estado,{auditoria,shaAuditoria:hash(JSON.stringify(informe,null,2)),dictamen:[t.id,t.revision,t.entrega,t.sha].join('/'),motivo:prueba.motivo})
    })
  }
  function escribir(t,rol,contenido) {
    const dir=['evidencias',t.id,t.revision,t.entrega,rol].join('/')
    fs.mkdirSync(ruta(dir),{recursive:true})
    const archivo=dir+'/'+(rol===A?'entrega.txt':'dictamen.json')
    if(fs.existsSync(ruta(archivo))) validar(fs.readFileSync(ruta(archivo),'utf8')===contenido,'Conflicto de evidencia')
    else fs.writeFileSync(ruta(archivo),contenido,{flag:'wx'})
    return archivo
  }
  return {raiz,leer,firmar,publicar,paso,cerrar:()=>db.close()}
}
module.exports={abrir,guardar,C,A}
