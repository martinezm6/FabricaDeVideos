const child=require('child_process').spawn('codex.exe',['app-server'],{windowsHide:true,stdio:['pipe','pipe','ignore']})
const send=(method,id,params={})=>child.stdin.write(JSON.stringify({id,method,params})+'\n')
const timer=setTimeout(()=>child.kill(),12000)
child.on('close',()=>clearTimeout(timer))
require('readline').createInterface({input:child.stdout}).on('line',line=>{
 const m=JSON.parse(line)
 if(m.id===1){send('initialized');send('account/rateLimits/read',2)}
 if(m.id===2){
 const r=m.result?.rateLimits
 console.log(JSON.stringify({credits:r?.credits,plan:r?.planType,first:r?.primary,second:r?.secondary,error:m.error?.code}))
 child.stdin.end()
 if(!r||!r.primary||r.primary.usedPercent>90||r.secondary?.usedPercent>90)process.exitCode=1
 }
})
send('initialize',1,{clientInfo:{name:'lab4b',version:'1'}})
