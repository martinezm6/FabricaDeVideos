const {test}=require('node:test'),assert=require('node:assert/strict')
const {evaluar}=require('./control.cjs')
function ejemplo(){
 const fecha=Date.now()
 const ventana=(t)=>({windowDurationMins:t,usedPercent:40,resetsAt:Math.floor(fecha/1000)+100})
 return [{fecha,api:{pidAg:2,vista:'Models',pista:true,vacia:true},uso:{pidAg:2,vista:'Usage',plan:true,switch:'Off',refresh:true,cinco:'100%',semana:'38%'}},{plan:'plus',credits:{hasCredits:false,unlimited:false,balance:'0'},first:ventana(300),second:ventana(10080)}]
}
test('límites vigentes',()=>assert.deepEqual(evaluar(...ejemplo()).codex,[60,60]))
for(const [nombre,cambio] of Object.entries({
 excedentes:a=>a.uso.switch='On',desconocido:a=>a.uso.switch='Indeterminate',clave:a=>a.api.vacia=false,
 anterior:a=>a.fecha-=16000,otraVentana:a=>a.api.pidAg++,plan:a=>a.uso.plan=false,
 sinActualizar:a=>a.uso.refresh=false,limite:a=>a.uso.semana='10%',ausente:a=>delete a.uso.cinco,
 creditos:(a,q)=>q.credits.balance='1',sinSaldoConfirmado:(a,q)=>delete q.credits,
 sinVentana:(a,q)=>delete q.first,agotada:(a,q)=>q.second.usedPercent=90,
 otroPlan:(a,q)=>q.plan='api',reinicio:(a,q)=>q.first.resetsAt=0
}))test(nombre,()=>{const v=ejemplo();cambio(...v);assert.throws(()=>evaluar(...v))})
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const {restaurar}=require('./restaurar.cjs')
for(const caso of ['recuperar','reserva activa','edición ajena'])test(caso,()=>{
 const root=fs.mkdtempSync(path.join(__dirname,'ensayo-monitor-'))
 const f=x=>path.join(root,x),token=crypto.randomUUID(),h=x=>crypto.createHash('sha256').update(x).digest('hex')
 const valor=caso==='edición ajena'?'externo':'temporal'
 fs.writeFileSync(f('lock'),token)
 fs.writeFileSync(f('puente'),valor)
 fs.writeFileSync(f(token+'.respaldo.local'),JSON.stringify({base:Buffer.from('original').toString('base64'),temporal:h('temporal'),hasta:caso==='reserva activa'?Date.now():1}))
 const run=()=>restaurar(f('lock'),f('puente'),h('original'))
 if(caso==='recuperar')assert(run());else assert.throws(run)
 assert.equal(fs.readFileSync(f('puente'),'utf8'),caso==='recuperar'?'original':valor)
})
