const fs = require('node:fs')
const {id,caso,entrega} = JSON.parse(fs.readFileSync(0,'utf8'))
let respuesta = id.toLowerCase().replace('-', '_')
if (caso === 'persistente' || (caso === 'corregible' && entrega === 1))
  respuesta = 'incompleto'
if (caso === 'archivo') {
  const registros = fs.readFileSync('flash.jsonl','utf8').trim().split(/\r?\n/).map(JSON.parse)
  respuesta = registros.find(r=>r.source==='MODEL' && r.status==='DONE' && r.model==='gemini-3.5-flash-lite').content
}
console.log(JSON.stringify(respuesta))
