param([Parameter(Mandatory)][guid]$Proyecto)
$ErrorActionPreference='Stop'
$f="$HOME/.gemini/config/plugins/el-brian-bridge/sidecars/probe/sidecar.json"
if ((Get-FileHash $f).Hash -ne 'A9D58AFA6CF624D476C98AD0FA0B5D04AD8042A0FE4C6E601C12428B2072883C') {throw 'Revisar versión del puente'}
$dir=New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot ('run-'+[guid]::NewGuid()))
Push-Location $dir.FullName
try {
  Copy-Item ../puente.cjs,../auditor.cjs,../cuota.cjs,../schema.json .
  Copy-Item $f original.json
  $x=Get-Content original.json -Raw | ConvertFrom-Json
  $x.args=@((Resolve-Path puente.cjs).Path,[string]([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()+180000),[string]$Proyecto)
  $x.description='LAB-4003. Dos entregas con auditor independiente.'
  $x | ConvertTo-Json | Set-Content temporal.json -Encoding utf8NoBOM
  if ((Get-FileHash $f).Hash -ne (Get-FileHash original.json).Hash){throw 'Cambio externo'}
  try {
    Copy-Item temporal.json $f
    node auditor.cjs
    if($LASTEXITCODE -ne 0){throw 'Auditor detenido'}
  } finally {
    if((Get-FileHash $f).Hash -eq (Get-FileHash temporal.json).Hash){Copy-Item original.json $f}
    if((Get-FileHash $f).Hash -ne (Get-FileHash original.json).Hash){throw 'Revisar restauración'}
  }
} finally { Pop-Location }
