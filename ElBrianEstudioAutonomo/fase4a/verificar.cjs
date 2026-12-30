const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {execFileSync} = require('node:child_process')
const cwd = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'lab4001-'))
const read = name => fs.readFileSync(path.join(__dirname, 'evidencias', name), 'utf8')
const eventos = read('eventos.jsonl').trim().split('\n').map(JSON.parse)
assert.deepEqual(eventos.map(e => e.estado), [
  'LISTA','EN_CURSO','ENTREGADA','EN_REVISION','REABIERTA',
  'EN_CURSO','ENTREGADA','EN_REVISION','VERIFICADA','CERRADA'
])
for (const n of [1,2]) {
  const entrega = 'e0' + n
  const indice = eventos.findIndex(e => e.e === entrega && e.estado === 'EN_REVISION')
  assert.ok(indice > 0)
  fs.writeFileSync(path.join(cwd, entrega+'.json'), read(entrega+'.json'))
  fs.writeFileSync(path.join(cwd,'eventos.jsonl'), eventos.slice(0,indice+1).map(e=>JSON.stringify(e)).join('\n'))
  execFileSync(process.execPath,[path.join(__dirname,'auditar.cjs'),String(n)],{cwd})
  const nombre = 'revision'+n+'.json'
  const resultado = JSON.parse(fs.readFileSync(path.join(cwd,nombre),'utf8'))
  assert.deepEqual(resultado, JSON.parse(read(nombre)))
  assert.equal(resultado.sha,eventos[indice+1].sha)
  assert.equal(resultado.estado,eventos[indice+1].estado)
}
assert.equal(eventos.at(-1).sha, eventos.at(-2).sha)
console.log('LAB-4001 OK · dos dictámenes y diez eventos')
