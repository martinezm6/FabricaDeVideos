const {id,caso,resultado} = JSON.parse(require('node:fs').readFileSync(0,'utf8'))
const esperado = caso === 'archivo' ? 'EB-42ddd2ad22' : 'lab_'+id.slice(4)
const ok = resultado === esperado
console.log(JSON.stringify({ok,motivo:ok?'C1 conforme':'C1 esperaba '+esperado}))
