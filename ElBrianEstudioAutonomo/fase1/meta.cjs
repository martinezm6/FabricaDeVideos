const fs=require('fs'),path=require('path')
const id=process.env.BRIAN_TEST_ID
if(!id || !/^[0-9a-f-]{36}$/.test(id))process.exit(0)
const r=require('child_process').spawnSync(path.join(process.env.USERPROFILE,'AppData/Local/Programs/antigravity/resources/bin/language_server.exe'),['agentapi','get-conversation-metadata',id],{encoding:'utf8',windowsHide:true,timeout:6000})
fs.writeFileSync(path.join(__dirname,'metadata-test.json'),r.stdout,{flag:'wx'})
