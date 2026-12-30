const {spawn,spawnSync}=require('node:child_process')
const fs=require('node:fs'), path=require('node:path')
const id=require('node:crypto').randomUUID()
const root=fs.mkdtempSync(path.join(__dirname,'run-'))
const env={SystemRoot:process.env.SystemRoot,PATH:process.env.PATH,USERPROFILE:root,HOME:root,TEMP:root,TMP:root,CODEX_HOME:root,APPDATA:root,LOCALAPPDATA:root}
const opts={env,cwd:root,windowsHide:true}
const report={id,time:new Date().toISOString()}
const cli=spawn('codex.exe',['app-server','--listen','stdio://'],opts)
let err=''
cli.stderr.on('data',x=>err+=x)
const timer=setTimeout(()=>{report.timeout=true;cli.kill()},12000)
function send(method,params,n){cli.stdin.write(JSON.stringify({method,params,id:n})+'\n')}
require('node:readline').createInterface({input:cli.stdout}).on('line',line=>{
 const msg=JSON.parse(line)
 if(msg.error){report.error=msg.error.code;cli.stdin.end();return}
 if(msg.id===1){
 report.codex=msg.result.userAgent
 send('initialized',{})
 send('thread/list',{limit:1,cwd:root},id)
 }else if(msg.id===id){
 report.matched=true
 report.threads=msg.result.data.length
 cli.stdin.end()
 }
})
cli.on('close',code=>{
 clearTimeout(timer)
 report.exit=code
 console.log(report)
 fs.writeFileSync(path.join(root,'result.json'),JSON.stringify(report,null,2))
 if(!report.matched||code!==0)console.error(err.slice(-450))
})
send('initialize',{clientInfo:{name:'brian_lab',version:'0.1'}},1)
