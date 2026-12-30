const fs=require('node:fs')
const {execFileSync}=require('node:child_process')
const assert=require('node:assert/strict')
const {consultar}=require('./produccion.cjs')
process.chdir(__dirname)
function candidato(){
 const p=consultar()
 assert(!p.error && p.version==='1.2' && p.firmas.every(Boolean) && !p.reservas.length && !fs.existsSync('EMERGENCIA'))
 const t=p.tareas.find(t=>t.estado==='ENTREGADA' && t.pruebas.length && t.pruebas.every(x=>x.ok))
 assert(t && /^EB-T-\d{4}\/r\d+\/e\d+$/.test(t.id))
 return {id:t.id,base:p.base,total:t.pruebas.length}
}
const tarea=candidato()
const archivo='recepcion-'+tarea.id.replaceAll('/','-')
if(fs.existsSync(archivo+'.lock')||fs.existsSync(archivo+'.json')){
 console.log('Recepción ya registrada o en curso',tarea.id)
 process.exit(0)
}
const opts={encoding:'utf8',timeout:60000,windowsHide:true,stdio:['pipe','pipe','pipe']}
const login=require('node:child_process').spawnSync('codex.exe',['login','status'],opts)
assert(login.status===0 && /Logged in using ChatGPT/.test(login.stdout+login.stderr))
assert(!process.env.OPENAI_API_KEY && !process.env.CODEX_API_KEY)
const cuota=JSON.parse(execFileSync(process.execPath,['cuota.cjs'],opts))
assert(cuota.plan==='plus'&&cuota.first.usedPercent<90&&cuota.second.usedPercent<90)
assert.deepEqual(candidato(),tarea)
fs.writeFileSync(archivo+'.lock',JSON.stringify(tarea),{flag:'wx'})
const input='Recepción técnica de coordinación. Sin herramientas. Clasifica el siguiente paso bajo protocolo 1.2 para '+tarea.id+' ENTREGADA por Antigravity. '+tarea.total+' huellas coinciden. Ambos acuses vigentes, sin reservas. Corresponde auditoría independiente de Codex antes de cerrar. Devuelve únicamente el ID exacto, seguido por un espacio y EN_REVISION o CERRADA.'
const raw=execFileSync('codex.exe',['exec','--ignore-user-config','--ignore-rules','--ephemeral','--skip-git-repo-check','--sandbox','read-only','--json','-'],{...opts,input})
const eventos=raw.trim().split('\n').map(JSON.parse)
assert.equal(eventos.at(-1).type,'turn.completed')
assert(eventos.every(m=>!m.item||['agent_message','reasoning'].includes(m.item.type)))
const respuesta=eventos.findLast(m=>m.item?.type==='agent_message').item.text.trim()
assert.equal(respuesta,tarea.id+' EN_REVISION')
assert.deepEqual(candidato(),tarea)
fs.writeFileSync(archivo+'.json',JSON.stringify({...tarea,respuesta,uso:eventos.at(-1).usage,fecha:new Date()},null,2),{flag:'wx'})
fs.renameSync(archivo+'.lock',archivo+'.fin')
console.log(respuesta)
