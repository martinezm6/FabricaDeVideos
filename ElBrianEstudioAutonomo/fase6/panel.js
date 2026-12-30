const $=id=>document.getElementById(id)
const labels={PROPUESTA:'Por aprobar',LISTA:'En cola',EN_CURSO:'En desarrollo',ENTREGADA:'Entregada',EN_REVISION:'En revisión',REABIERTA:'Reabierta',BLOQUEADA:'Bloqueada',VERIFICADA:'Verificada',CERRADA:'Cerrada',PENDIENTE_VERIFICACION:'Falta evidencia'}
const escapeText=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const hora=e=>new Date(e.fecha).toLocaleTimeString('es-MX',{hour12:false})
let data, tasks=[],view='Panel',selected='',busy=false
$('filtro').innerHTML='<option value="">Todos los estados</option>'+Object.entries(labels).map(([key,val])=>'<option value="'+key+'">'+val+'</option>').join('')
const pill=t=>'<span class="pill '+t.estado+'">'+labels[t.estado]+'</span>'
function row(t,history=false){
 const sub=history?hora(t)+' · '+t.rol:t.id+' · P'+t.prioridad+' · '+t.revision+' / '+t.entrega
 return '<button class="row" data-id="'+t.id+'"><div><b>'+escapeText(history?t.id+' · '+labels[t.estado]:t.titulo)+'</b><small>'+sub+'</small></div>'+(history?'':pill(t))+' ›</button>'
}
function list(){
 $('titulo').textContent=view==='Panel'?'Encargos':view
 $('nuevo').hidden=$('filtros').hidden=view!=='Panel'
 let html=''
 if(view==='Panel'){
   const q=$('buscar').value.toLowerCase()
   html=tasks.filter(t=>(!$('filtro').value||$('filtro').value===t.estado)&&(t.id+' '+t.titulo).toLowerCase().includes(q)).map(t=>row(t)).join('')
 }else if(view==='Historial')html=data.eventos.slice().reverse().map(t=>row(t,true)).join('')
 else{
  html='<p>Tokens de entrada y salida de los ensayos de Fase 4B. Datos históricos de cuatro entregas.</p>'
  for(const item of data.consumo){
    html+='<h3>'+item.id+'</h3>'
    const sums=['flash','codex'].map(key=>item.turns.reduce((s,t)=>s+t[key],0))
    sums.forEach((n,i)=>html+='<p>'+(i?'Codex CLI':'Flash Lite')+' · '+n.toLocaleString('es-MX')+' tokens</p><progress max="'+(sums[0]+sums[1])+'" value="'+n+'"></progress>')
  }
  html+='<p>Fase 5 · 0 solicitudes a modelos. Las cuotas actuales se consultan en cada proveedor.</p>'
 }
 $('lista').innerHTML=html||'<p>Sin coincidencias</p>'
}
function render(){
 tasks=[...new Map(data.eventos.map(t=>[t.id,t])).values()].reverse()
 $('activar').textContent=data.activo?'Ⅱ  Pausar cola':'▶  Activar cola'
 $('paso').disabled=data.activo||data.detenido
 $('activar').disabled=$('nuevo').disabled=data.detenido
 $('alto').textContent=data.detenido?'Liberar parada':'Parada de emergencia'
 $('conexion').textContent=data.detenido?'Parada activa':data.activo?'Cola activa':'Cola en pausa'
 $('alerta').textContent=data.error
 $('stats').innerHTML=[['','Encargos','▦'],['PROPUESTA','Por aprobar','◷'],['BLOQUEADA','Bloqueados','⊘'],['CERRADA','Cerrados','✓']].map(([k,l,i])=>'<button data-filter="'+k+'"><span>'+i+'</span>'+l+'<b>'+tasks.filter(t=>!k||t.estado===k).length+'</b></button>').join('')
 $('agentes').innerHTML=['Codex','Antigravity'].map((name,i)=>{
  const t=tasks.find(t=>i?t.estado==='EN_CURSO':t.estado==='EN_REVISION')
  return '<div class="row"><span class="avatar '+(i?'ag':'')+'">'+(i?'A':'C')+'</span><div><b>'+name+'</b><small>'+(i?'Desarrollo':'Auditoría')+'</small></div>'+(t?t.id:'En espera')+'</div>'
 }).join('')
 $('actividad').innerHTML=data.eventos.slice(-3).reverse().map(t=>row(t,true)).join('')
 list()
 if(selected) detail(selected)
}
function detail(id){
 selected=id
 const t=tasks.find(t=>t.id===id)
 const action=t.estado==='PROPUESTA'?'Aprobar simulación':t.estado==='BLOQUEADA'?'Probar revisión corregida':''
 $('detalle').innerHTML='<small>'+id+' · '+t.revision+'</small><h2>'+escapeText(t.titulo)+'</h2><p>'+pill(t)+'</p><p>Escenario '+t.caso+' · P'+t.prioridad+'</p><p>Dependencias · '+(t.dep.join(', ')||'Ninguna')+'</p><p>'+escapeText(t.motivo||t.siguiente)+'</p>'+(t.sha?'<small>SHA-256 · '+t.sha+'</small>':'')+(action?'<button id="aprobar">'+action+'</button>':'')+'<h3>Historial</h3>'+data.eventos.filter(e=>e.id===id).reverse().map(e=>'<div class="row"><div>'+labels[e.estado]+' · '+e.revision+'/'+e.entrega+'<small>'+e.rol+' · '+hora(e)+' · '+escapeText(e.motivo||e.siguiente)+'</small></div></div>').join('')
 if(action)$('aprobar').onclick=()=>sync({accion:'aprobar',id})
 if(!$('modal').open)$('modal').showModal()
}
async function sync(action){
 if(busy&&!action)return
 busy=true
 try{
  const response=await fetch(action?'/accion':'/estado',action?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...action,version:data.version})}:{})
  const next=await response.json()
  if(!response.ok)throw Error(next.fallo)
  if(action&&$('modal').open){selected='';$('modal').close()}
  if(!data||action||next.version!==data.version||$('conexion').textContent==='Desconectado'){data=next;render()}
 }catch(e){$('alerta').textContent=e.message;$('conexion').textContent='Desconectado'}
 finally{busy=false}
}
$('modal').onclose=()=>selected=''
$('cerrar').onclick=()=>$('modal').close()
$('alto').onclick=()=>sync({accion:data.detenido?'liberar':'alto'})
$('activar').onclick=()=>sync({accion:'activar'})
$('paso').onclick=()=>sync({accion:'paso'})
$('buscar').oninput=$('filtro').onchange=list
document.onclick=event=>{
 const b=event.target.closest('button')
 if(!b||!data)return
 if(b.dataset.id)detail(b.dataset.id)
 if(b.dataset.view||b.hasAttribute('data-filter')){
  view=b.dataset.view||'Panel'
  $('filtro').value=b.dataset.filter||''
  $('buscar').value=''
  document.querySelectorAll('nav button').forEach(btn=>btn.classList.toggle('on',btn.dataset.view===view))
  list()
 }
}
$('nuevo').onclick=()=>{
 $('detalle').innerHTML='<h2>Nuevo encargo</h2><form><label>Nombre del ensayo<input name="titulo" required maxlength="72" placeholder="Ej. Revisar secuencia ficticia"></label><label>Escenario<select name="caso"><option value="correcto">Entrega correcta</option><option value="corregible">Corrección en segundo intento</option><option value="persistente">Fallo persistente</option></select></label><label>Prioridad<select name="prioridad"><option value="0">P0 · Crítica</option><option value="1">P1 · Alta</option><option value="2" selected>P2 · Normal</option><option value="3">P3 · Baja</option></select></label><button>Crear propuesta</button></form>'
 $('modal').showModal()
 document.querySelector('form').onsubmit=e=>{
  e.preventDefault()
  const values=Object.fromEntries(new FormData(e.target))
  sync({...values,prioridad:Number(values.prioridad),accion:'crear'})
 }
}
sync()
setInterval(()=>sync(),1200)
