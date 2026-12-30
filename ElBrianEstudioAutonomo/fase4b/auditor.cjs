const fs=require('node:fs')
const {execFileSync}=require('node:child_process')
const {createHash}=require('node:crypto')
const assert=require('node:assert/strict')
const wait=require('node:timers/promises').setTimeout
const sha=s=>createHash('sha256').update(s).digest('hex')
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'))
const save=(f,x)=>{fs.writeFileSync(f+'.part',JSON.stringify(x,null,2),{flag:'wx'});fs.renameSync(f+'.part',f)}
function audit(n){
  const e='e0'+n
  const r=read(e+'.json')
  assert.equal(r.modelo,'gemini-3.5-flash-lite')
  assert.equal(sha(r.contenido),r.sha)
  const bloque=r.contenido.trim().match(/^`{3}json\s*([\s\S]*?)\s*`{3}$/i)
  const data=JSON.parse(bloque ? bloque[1] : r.contenido)
  save(e+'.normalizado.json',data)
  assert.deepEqual(Object.keys(data).sort(),['items','total'])
  assert.deepEqual(data.items,[6,13,24])
  assert.ok(Number.isSafeInteger(data.total))
  const quota=JSON.parse(execFileSync(process.execPath,['cuota.cjs'],{encoding:'utf8'}))
  assert.equal(quota.plan,'plus')
  assert.ok(quota.first.usedPercent<90 && quota.second.usedPercent<90)
  const prompt='Audit fictional inventory '+e+'. Do not use tools. Required items: 24,6,13 sorted ascending. Required total: sum of all three. Evaluate this JSON: '+JSON.stringify(data)+'. Return REABIERTA for any defect, VERIFICADA if correct. Give a brief reason in English and your computed sum.'
  const raw=execFileSync('codex.exe',['exec','--ignore-user-config','--ignore-rules','--ephemeral','--skip-git-repo-check','--sandbox','read-only','--json','--output-schema','schema.json','-o',e+'.dictamen.json','-'],{windowsHide:true,input:prompt,encoding:'utf8',timeout:75000,stdio:['pipe','pipe','pipe']})
  const messages=raw.trim().split(/\r?\n/).map(JSON.parse)
  assert.equal(messages.at(-1).type,'turn.completed')
  assert.ok(messages.every(m=>!m.item||['agent_message','reasoning'].includes(m.item.type)))
  const a=read(e+'.dictamen.json')
  assert.equal(a.suma,43)
  assert.equal(a.estado,data.total===43?'VERIFICADA':'REABIERTA')
  assert.equal(a.estado,n===1?'REABIERTA':'VERIFICADA')
  assert.equal(sha(read(e+'.json').contenido),r.sha)
  const last=JSON.parse(fs.readFileSync('eventos.jsonl','utf8').trim().split('\n').at(-1))
  assert.equal(last.id,'LAB-4003')
  assert.equal(last.e,e)
  assert.equal(last.estado,'EN_REVISION')
  const rev={e,formato:bloque?'bloque JSON':'JSON',sha:r.sha,autor:'Codex CLI',estado:a.estado,motivo:a.motivo,uso:messages.at(-1).usage,thread:messages.find(m=>m.type==='thread.started')?.thread_id}
  assert.ok(rev.thread)
  save('revision'+n+'.json',rev)
  console.log(e,a)
  if(n===2){
    assert.notEqual(read('revision1.json').thread,rev.thread)
    for(const estado of ['VERIFICADA','CERRADA']){
      fs.appendFileSync('eventos.jsonl',JSON.stringify({...rev,estado,id:last.id,revision:'r01',fecha:new Date()})+'\n')
    }
  }
}
async function run(){
  const reanudar=process.argv[2]==='--reanudar'
  if(reanudar){
    assert.equal(read('revision1.json').estado,'REABIERTA')
    assert.equal(sha(read('e01.json').contenido),read('revision1.json').sha)
    assert.ok(!fs.existsSync('e02.dictamen.json'))
  }
  fs.writeFileSync(reanudar?'reanudacion.lock':'auditor.lock',String(process.pid),{flag:'wx'})
  for(const n of (reanudar?[2]:[1,2])){
    for(let i=0;i<160;i++){
      if(fs.existsSync('eventos.jsonl')){
        const last=JSON.parse(fs.readFileSync('eventos.jsonl','utf8').trim().split('\n').at(-1))
        assert.notEqual(last.estado,'BLOQUEADA')
        if(last.estado==='EN_REVISION'&&last.e==='e0'+n)break
      }
      await wait(500)
    }
    audit(n)
  }
}
run().catch(err=>{
 console.error(err.code||err.status,err.stderr?.toString().slice(-400)||err.message.slice(0,120))
 process.exitCode=1
})
