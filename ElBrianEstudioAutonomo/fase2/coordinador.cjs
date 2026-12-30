const fs = require('node:fs')
const {spawnSync} = require('node:child_process')
const {DatabaseSync} = require('node:sqlite')
const path = require('node:path')
process.chdir(__dirname)
const db = new DatabaseSync('laboratorio.sqlite')
db.exec(`
 PRAGMA busy_timeout=5000;
 CREATE TABLE IF NOT EXISTS cola(
 id TEXT PRIMARY KEY, caso TEXT, estado TEXT, entrega INTEGER, resultado TEXT);
 CREATE TABLE IF NOT EXISTS eventos(
 numero INTEGER PRIMARY KEY, fecha TEXT DEFAULT CURRENT_TIMESTAMP,
 id TEXT, estado TEXT, entrega INTEGER, detalle TEXT);
`)
function transaction(action) {
  db.exec('BEGIN IMMEDIATE')
  try {
    const result = action()
    db.exec('COMMIT')
    return result
  } catch (error) {
    db.exec('ROLLBACK')
    throw error
  }
}
function registrar(id, estado, entrega, detalle) {
  db.prepare('INSERT INTO eventos(id,estado,entrega,detalle) VALUES (?,?,?,?)')
    .run(id, estado, entrega, detalle)
}
function agregar(id, caso) {
  if (!/^LAB-[0-9]{4}$/.test(id) || !['correcto','corregible','persistente','archivo'].includes(caso))
    throw Error('Encargo fuera del formato de laboratorio')
  transaction(() => {
    const anterior = db.prepare('SELECT caso FROM cola WHERE id=?').get(id)
    if (anterior && anterior.caso !== caso) throw Error('ID ocupado por otro caso')
    if (anterior) return
    db.prepare("INSERT INTO cola VALUES (?,?,'LISTA',0,NULL)").run(id, caso)
    registrar(id,'LISTA',0,caso)
  })
}
function ejecutar(rol, datos) {
  const child = spawnSync(process.execPath, [path.join(__dirname,rol+'.cjs')], {
    input: JSON.stringify(datos), encoding:'utf8', timeout:4000, windowsHide:true,
    env:{SystemRoot:process.env.SystemRoot}, maxBuffer:8192
  })
  if (child.status !== 0) throw Error(rol+' sin respuesta válida')
  return JSON.parse(child.stdout)
}
// Una transición por transacción. Los procesos solo calculan y devuelven JSON.
function paso() {
  return transaction(() => {
    const tarea = db.prepare(`SELECT * FROM cola WHERE estado NOT IN ('CERRADA','BLOQUEADA')
      ORDER BY rowid LIMIT 1`).get()
    if (!tarea) return false
    let {id,caso,estado,entrega,resultado} = tarea
    let detalle = ''
    try {
      switch (estado) {
        case 'LISTA': case 'REABIERTA':
          entrega++
          resultado = null
          estado = 'EN_CURSO'
          break
        case 'EN_CURSO':
          resultado = ejecutar('desarrollo',{id,caso,entrega})
          if (typeof resultado !== 'string') throw Error('Entrega inválida')
          estado = 'ENTREGADA'
          detalle = resultado
          break
        case 'ENTREGADA':
          estado = 'EN_REVISION'
          break
        case 'EN_REVISION': {
          const dictamen = ejecutar('auditoria',{id,caso,resultado})
          if (typeof dictamen.ok !== 'boolean') throw Error('Dictamen inválido')
          detalle = dictamen.motivo
          estado = dictamen.ok ? 'VERIFICADA' : entrega < 3 ? 'REABIERTA' : 'BLOQUEADA'
          break
        }
        case 'VERIFICADA':
          estado = 'CERRADA'
          break
        default: throw Error('Estado desconocido')
      }
    } catch (error) {
      estado = 'BLOQUEADA'
      detalle = error.message
    }
    db.prepare('UPDATE cola SET estado=?, entrega=?, resultado=? WHERE id=?')
      .run(estado,entrega,resultado,id)
    registrar(id,estado,entrega,detalle)
    return true
  })
}
function procesar() {
  while (!fs.existsSync('PAUSA') && paso()) {}
}
const [orden,id,caso] = process.argv.slice(2)
switch (orden) {
  case 'agregar': agregar(id,caso); break
  case 'paso': if (!fs.existsSync('PAUSA')) paso(); break
  case 'vigilar': procesar(); setInterval(procesar,1000); break
  case 'procesar': procesar(); break
  case 'demo':
    ;['correcto','corregible','persistente','archivo'].forEach((tipo,i)=>agregar('LAB-000'+(i+1),tipo))
    procesar()
    break
  case 'estado': break
  case 'historial':
    console.table(db.prepare('SELECT * FROM eventos WHERE id=? ORDER BY numero').all(id))
    break
  default: throw Error('Usa demo, agregar, procesar, vigilar, paso, estado o historial')
}
console.table(db.prepare('SELECT * FROM cola ORDER BY rowid').all())
if (orden !== 'vigilar') db.close()
