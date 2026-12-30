'use strict'
const fs=require('node:fs'),path=require('node:path'),{createHash}=require('node:crypto')
const huella=x=>createHash('sha256').update(x).digest('hex')
function restaurar(lock,puente,original){
 if(!fs.existsSync(lock))return false
 const token=fs.readFileSync(lock,'utf8')
 if(!/^[a-f0-9-]{36}$/.test(token))throw Error('Reserva desconocida')
 const dir=path.dirname(lock),registro=path.join(dir,token+'.respaldo.local')
 if(!fs.existsSync(registro))throw Error('Existe otra reserva')
 const {hasta,temporal,base}=JSON.parse(fs.readFileSync(registro))
 if(!Number.isSafeInteger(hasta)||Date.now()<=hasta+90000)throw Error('Reserva aún vigente')
 const bytes=Buffer.from(base,'base64')
 if(huella(bytes)!==original)throw Error('Respaldo inválido')
 const actual=huella(fs.readFileSync(puente))
 if(actual===temporal)fs.writeFileSync(puente,bytes)
 if(huella(fs.readFileSync(puente))!==original)throw Error('Cambio externo, no se sobrescribe')
 fs.renameSync(lock,path.join(dir,token+'.interrumpida.fin'))
 return true
}
module.exports={restaurar}
