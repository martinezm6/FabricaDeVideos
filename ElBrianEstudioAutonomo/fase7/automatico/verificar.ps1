$ErrorActionPreference='Stop'
. "$PSScriptRoot\lectura.ps1" | Out-Null
$pidInicial=$p[0].Id
function Navegar([ValidateSet('Models','Usage','Refresh quota and credits data')]$destino){
 if((Test-Path "$PSScriptRoot\..\EMERGENCIA") -or (Test-Path "$PSScriptRoot\EMERGENCIA")){throw 'Pausa'}
 $boton=BuscarElemento $destino
 if(!$boton -or $boton.Current.ProcessId -ne $pidInicial -or $boton.Current.ControlType.ProgrammaticName -ne 'ControlType.Button' -or !$boton.Current.IsEnabled){throw 'Control no disponible'}
 if(!(BuscarElemento 'Search settings') -or !(BuscarElemento 'Models') -or !(BuscarElemento 'Usage')){throw 'Se cerro Ajustes'}
 $boton.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
}
function LeerVista($vista){
 for($i=0;$i -lt 14;$i++){
  Start-Sleep -Milliseconds 180
  $dato=(& "$PSScriptRoot\lectura.ps1")|ConvertFrom-Json
  if($dato.pidAg -ne $pidInicial){throw 'Cambio de aplicacion'}
  if($dato.vista -eq $vista -and ($vista -eq 'Models' -or ($dato.refresh -and $dato.cinco))){return $dato}
 }
 throw 'Vista sin confirmar'
}
if($result.vista -notin 'Models','Usage'){throw 'Se requiere Ajustes en Models o Usage'}
if($result.vista -eq 'Usage'){Navegar Models}
$api=LeerVista Models
if(!$api.vacia -or !$api.pista){throw 'API no verificable'}
Navegar Usage
$prev=LeerVista Usage
if(!$prev.plan -or $prev.switch -ne 'Off'){throw 'Plan o excedentes'}
Navegar 'Refresh quota and credits data'
$actualizando=$false
for($j=0;$j -lt 20;$j++){
 $btn=BuscarElemento 'Refresh quota and credits data'
 if($btn -and !$btn.Current.IsEnabled){$actualizando=$true;break}
 Start-Sleep -Milliseconds 30
}
if(!$actualizando){throw 'No se observo actualizacion'}
$uso=LeerVista Usage
[pscustomobject]@{api=$api;uso=$uso;fecha=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()}|ConvertTo-Json -Compress
