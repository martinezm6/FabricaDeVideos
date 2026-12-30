const fs=require('fs'),path=require('path'),crypto=require('crypto')
const d=path.join(process.env.USERPROFILE,'.gemini/config')
const pid=process.env.BRIAN_PROJECT_ID
if(!pid || !/^[0-9a-f-]{36}$/.test(pid))process.exit(0)
const p=require(path.join(d,'projects',pid+'.json'))
if(!process.env.ANTIGRAVITY_LS_ADDRESS||require(path.join(d,'config.json')).sidecars['el-brian-bridge/probe'].projectId!==pid||p.sidecar.sidecarId!=='el-brian-bridge/probe'||Object.keys(p.projectResources).length||Object.keys(p.permissionGrants.permissionGrants).length||!(Number(process.env.BRIAN_DEADLINE)>Date.now()))process.exit(0)
const file=path.join(__dirname,'flash-once.jsonl')
if(fs.existsSync(file))process.exit(0)
const nonce='EB-'+crypto.randomBytes(5).toString('hex')
fs.writeFileSync(file,JSON.stringify({nonce,pid,time:new Date()})+'\n',{flag:'wx'})
function call(...args){
const r=require('child_process').spawnSync(path.join(process.env.USERPROFILE,'AppData/Local/Programs/antigravity/resources/bin/language_server.exe'),['agentapi',...args],{encoding:'utf8',windowsHide:true,timeout:15000})
const s=(r.stdout||'')+(r.stderr||'')
let j={};try{j=JSON.parse(s)}catch{}
const id=s.match(/[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}/i)?.[0]
fs.appendFileSync(file,JSON.stringify({cmd:args[0],status:r.status,id,keys:Object.keys(j),match:s.includes(nonce),model:j.model,state:j.status,err:j.error?.toString().slice(0,120)})+'\n')
return r.status===0?id:null
}
const id=call('new-conversation','--model=flash_lite','--title=EB Bridge test','Reply only with '+nonce+'. No tools, files, commands, browsing or other actions.')
if(id)setTimeout(()=>call('get-conversation-metadata',id),8500)
