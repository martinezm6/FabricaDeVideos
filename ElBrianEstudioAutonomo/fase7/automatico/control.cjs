'use strict'
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process')
const local=f=>path.join(__dirname,f)
function exigir(ok,m){if(!ok)throw Error(m)}
function pausa(){
 exigir(!['EMERGENCIA','../EMERGENCIA'].some(f=>fs.existsSync(local(f))),'Parada activa')
 exigir(!Object.keys(process.env).some(k=>/^(OPENAI_API_KEY|CODEX_API_KEY|GEMINI_API_KEY|GOOGLE_API_KEY|GOOGLE_APPLICATION_CREDENTIALS|OPENAI_BASE_URL|CODEX_HOME|GOOGLE_GENAI_USE_VERTEXAI)$/i.test(k)),'Entorno de facturación ambiguo')
}
function evaluar({api,uso,fecha},q,ahora=Date.now()){
 exigir(Number.isSafeInteger(fecha)&&ahora>=fecha&&ahora-fecha<15000,'Lectura vencida')
 exigir(api.vista==='Models'&&api.pista===true&&api.vacia===true&&Number.isInteger(api.pidAg)&&api.pidAg===uso.pidAg,'API o sesión no verificable')
 exigir(uso.vista==='Usage'&&uso.plan===true&&uso.switch==='Off'&&uso.refresh===true,'Plan o excedentes')
 const pct=x=>typeof x==='string'&&/^(?:[1-9][0-9]|100)%$/.test(x)&&parseInt(x)>10
 exigir(pct(uso.cinco)&&pct(uso.semana),'Cuota Gemini insuficiente')
 exigir(q.plan==='plus'&&!q.error&&q.credits?.hasCredits===false&&q.credits.unlimited===false&&q.credits.balance==='0','Plan o créditos de Codex')
 for(const [x,t] of [[q.first,300],[q.second,10080]]){
  exigir(x?.windowDurationMins===t&&Number.isFinite(x.usedPercent)&&x.usedPercent>=0&&x.usedPercent<90&&Number.isSafeInteger(x.resetsAt)&&x.resetsAt*1000>ahora,'Cuota Codex no verificable')
 }
 return {gemini:[uso.cinco,uso.semana],codex:[100-q.first.usedPercent,100-q.second.usedPercent],hasta:fecha+60000,soloCuota:true,excedentes:false,apiKey:false,codexIncluido:true}
}
function proyecto(){
 const root=path.join(process.env.USERPROFILE,'.gemini/config')
 const leer=f=>JSON.parse(fs.readFileSync(path.join(root,f)))
 const side='el-brian-bridge/probe',id=leer('config.json').sidecars[side].projectId
 exigir(/^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i.test(id),'Proyecto desconocido')
 const p=leer('projects/'+id+'.json')
 exigir(p.sidecar.sidecarId===side&&!Object.keys(p.projectResources).length&&!Object.keys(p.permissionGrants.permissionGrants).length,'Proyecto no aislado')
 return id
}
function verificar(){
 pausa()
 const id=proyecto()
 const opts={cwd:__dirname,windowsHide:true,encoding:'utf8',timeout:18000,stdio:['ignore','pipe','pipe']}
 const login=cp.spawnSync('codex.exe',['login','status'],opts)
 exigir(login.status===0&&/Logged in using ChatGPT/.test(login.stdout+login.stderr),'Acceso Codex')
 const q=JSON.parse(cp.execFileSync(process.execPath,['cuota.cjs'],opts))
 const shell=path.join(process.env.SystemRoot,'System32/WindowsPowerShell/v1.0/powershell.exe')
 const a=JSON.parse(cp.execFileSync(shell,['-NoProfile','-NonInteractive','-File',local('verificar.ps1')],opts))
 pausa()
 exigir(proyecto()===id,'Cambio de proyecto')
 return {...evaluar(a,q),proyecto:id}
}
module.exports={evaluar,verificar,pausa,proyecto}
if(require.main===module){try{const {gemini,codex}=verificar();console.log({gemini,codex})}catch(e){console.error('BLOQUEADO',e.status?'Lectura incompleta':e.message.split('\n')[0]);process.exitCode=1}}
