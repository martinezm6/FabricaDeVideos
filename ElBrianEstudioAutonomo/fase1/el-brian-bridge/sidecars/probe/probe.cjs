'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const dir=process.env.BRIAN_EXCHANGE
if(!dir || !path.isAbsolute(dir)) process.exit(0)
const exe=path.join(process.env.USERPROFILE,'AppData/Local/Programs/antigravity/resources/bin/language_server.exe')
const context=!!process.env.ANTIGRAVITY_LS_ADDRESS
const instance=crypto.randomUUID()
const save=(name,data)=>fs.writeFileSync(path.join(dir,name+'.json'),JSON.stringify({instance,time:new Date(),context,...data}),{flag:'wx'})
save('ready-'+instance,{})
let left=600, last='',count=0
const timer=setInterval(()=>{
 if(--left<=0||fs.existsSync(path.join(dir,'STOP')))return clearInterval(timer)
 const f=path.join(dir,'ping')
 if(!fs.existsSync(f)||fs.lstatSync(f).size!==36||!fs.lstatSync(f).isFile())return
 const ping=fs.readFileSync(f,'ascii')
 if(!/^[a-f0-9-]{36}$/.test(ping)||ping===last||fs.existsSync(path.join(dir,ping+'.json')))return
 last=ping
 let result='no-context'
 if(context){
 const r=require('node:child_process').spawnSync(exe,['agentapi','get-conversation-metadata',crypto.randomUUID()],{windowsHide:true,timeout:5000,encoding:'utf8',maxBuffer:65536})
 const s=r.stdout+' '+r.stderr
 result=r.error?'process-error':/unauthorized|permission denied|unauthenticated/i.test(s)?'denied':/not found|not_found|does not exist/i.test(s)?'not-found':r.status===0?'exit-zero':'unverified'
 }
 save(ping,{ping,result})
 if(++count>=3)clearInterval(timer)
},1000)
