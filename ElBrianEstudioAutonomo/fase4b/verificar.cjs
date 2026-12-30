const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {createHash} = require('node:crypto')
const hashes = new Set()
for (const id of ['LAB-4002','LAB-4003']) {
  const read = file => fs.readFileSync(path.join(__dirname,id,file),'utf8').trim()
  const events = read('eventos.jsonl').split(/\r?\n/).map(JSON.parse)
  assert.equal(events.map(x=>x.estado).join(' '),
    'LISTA EN_CURSO ENTREGADA EN_REVISION REABIERTA EN_CURSO ENTREGADA EN_REVISION VERIFICADA CERRADA')
  const mismatch = events.flatMap((x,i)=>x.id===id?[]:[i+1])
  assert.deepEqual(mismatch,id==='LAB-4003'?[9,10]:[])
  for (const n of [1,2]) {
    const e = 'e0'+n
    const result = JSON.parse(read(e+'.json'))
    const review = JSON.parse(read('revision'+n+'.json'))
    const sha = createHash('sha256').update(result.contenido).digest('hex')
    assert.equal(result.sha,sha)
    assert.equal(review.sha,sha)
    assert.equal(review.e,e)
    assert.equal(review.estado,n===1?'REABIERTA':'VERIFICADA')
    assert.equal(events.find(x=>x.e===e && x.estado==='ENTREGADA').digest,sha)
    for (const event of events.filter(x=>x.e===e && x.sha)) assert.equal(event.sha,sha)
    assert.equal(events[n===1?4:8].sha,sha)
    if(n===2) assert.equal(events[9].sha,sha)
    const json = result.contenido.trim().replace(/^`{3}json\s*([\s\S]*?)\s*`{3}$/i,'$1')
    assert.deepEqual(JSON.parse(json),{items:[6,13,24],total:n===1?0:43})
    if (n===2) hashes.add(sha)
  }
  console.log(id,'Huellas verificadas. Eventos con ID distinto:',mismatch)
}
assert.equal(hashes.size,2)
