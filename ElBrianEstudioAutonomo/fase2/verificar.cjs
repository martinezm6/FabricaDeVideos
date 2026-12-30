const fs=require('node:fs')
const {spawn,execFileSync}=require('node:child_process')
const {DatabaseSync}=require('node:sqlite')
const assert=require('node:assert/strict')
const path=require('node:path')
const dir=fs.mkdtempSync(path.join(__dirname,'ensayo-'))
for (const file of ['coordinador.cjs','desarrollo.cjs','auditoria.cjs','flash.jsonl'])
  fs.copyFileSync(path.join(__dirname,file),path.join(dir,file))
const opts={cwd:dir,windowsHide:true,stdio:'ignore'}
function run(...args){execFileSync(process.execPath,['coordinador.cjs',...args],{...opts,timeout:10000})}
run('agregar','LAB-0010','corregible')
run('paso')
const db=new DatabaseSync(path.join(dir,'laboratorio.sqlite'),{readOnly:true})
const estados=()=>db.prepare('SELECT estado FROM eventos ORDER BY numero').all().map(row=>row.estado)
assert.deepEqual(estados(),['LISTA','EN_CURSO'])
const pause=path.join(dir,'PAUSA')
fs.writeFileSync(pause,'')
run('procesar')
assert.equal(estados().length,2)
fs.renameSync(pause,pause+'.fin')
const monitor=()=>spawn(process.execPath,['coordinador.cjs','vigilar'],opts)
const workers=[monitor(),monitor()]
async function check(){
  try {
    for(let i=0;i<50 && estados().length<10;i++) await new Promise(r=>setTimeout(r,100))
    assert.equal(estados().length,10)
    run('agregar','LAB-0011','correcto')
    run('agregar','LAB-0011','correcto')
    assert.throws(()=>run('agregar','LAB-0011','persistente'))
    assert.throws(()=>run('agregar','EB-T-0004','correcto'))
    for(let i=0;i<30 && estados().length<16;i++) await new Promise(r=>setTimeout(r,150))
    const ciclo=['EN_CURSO','ENTREGADA','EN_REVISION']
    const cierre=[...ciclo,'VERIFICADA','CERRADA']
    assert.deepEqual(estados(),['LISTA',...ciclo,'REABIERTA',...cierre,'LISTA',...cierre])
    assert.ok(workers.every(w=>w.exitCode===null))
    fs.writeFileSync(path.join(dir,'verificado.json'),JSON.stringify(estados(),null,2))
    console.log('OK',dir)
  } finally {
    workers.forEach(w=>w.kill())
    db.close()
  }
}
check()
