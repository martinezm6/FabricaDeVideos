const fs=require('node:fs'),path=require('node:path')
const {spawnSync}=require('node:child_process')
const dir=path.join(__dirname,'exchange')
const run=spawnSync(process.execPath,['prueba.cjs'],{cwd:__dirname,encoding:'utf8',timeout:20000})
const id=run.stdout.match(/id: '([a-f0-9-]{36})'/)?.[1]
if(!id||run.status!==0||!run.stdout.includes('matched: true')||!run.stdout.includes('exit: 0'))throw Error('Codex handshake failed')
const dest=path.join(dir,id+'.json')
if(fs.existsSync(dest))throw Error('duplicate')
fs.writeFileSync(path.join(dir,'ping'),id)
let left=60
const wait=setInterval(()=>{
 if(--left===0)throw Error('Timeout')
 if(!fs.existsSync(dest))return
 const r=JSON.parse(fs.readFileSync(dest))
 const ready=JSON.parse(fs.readFileSync(path.join(dir,'ready-'+r.instance+'.json')))
 if(!r.context||!ready.context||r.ping!==id||ready.instance!==r.instance)throw Error('Invalid response')
 clearInterval(wait)
 console.log(r)
},200)
