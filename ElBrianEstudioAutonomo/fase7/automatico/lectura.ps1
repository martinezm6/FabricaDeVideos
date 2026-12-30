$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$p=@(Get-Process Antigravity | Where-Object {$_.MainWindowHandle -ne 0 -and $_.Path -eq "$env:LOCALAPPDATA\Programs\antigravity\Antigravity.exe"})
if($p.Count -ne 1){throw 'Ventana no disponible'}
$w=[Windows.Automation.AutomationElement]::FromHandle($p[0].MainWindowHandle)
$scope=[Windows.Automation.TreeScope]::Descendants
function BuscarElemento($nombre){
 $c=[Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::NameProperty,$nombre)
 $r=@($w.FindAll($scope,$c) | Where-Object {!$_.Current.IsOffscreen})
 if($nombre -in "Enable AI credit overages","Models","Usage","Refresh quota and credits data"){$r=@($r | Where-Object {$_.Current.ControlType.ProgrammaticName -eq "ControlType.Button"})} if($r.Count -eq 1){return $r[0]}
}
$b=BuscarElemento 'Enable AI credit overages'
$k=BuscarElemento 'Gemini API key'
$result=@{pidAg=$p[0].Id;vista='no disponible'}
if($b){
 $result.vista='Usage'
 $result.plan=$null -ne (BuscarElemento 'Your plan: Google AI Pro')
 $result.switch=$b.GetCurrentPattern([Windows.Automation.TogglePattern]::Pattern).Current.ToggleState.ToString()
 $result.refresh=(BuscarElemento 'Refresh quota and credits data').Current.IsEnabled
 $texts=$w.FindAll($scope,[Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::ControlTypeProperty,[Windows.Automation.ControlType]::Text))
 $names=@($texts|ForEach-Object {$_.Current.Name})
 $i=[array]::IndexOf($names,'Gemini Models')
 if($i -ge 0 -and $names[$i+1] -eq 'Weekly Limit Remaining' -and $names[$i+4] -eq 'Five Hour Limit Remaining'){
  $result.semana=$names[$i+3];$result.cinco=$names[$i+5]
 }
}
if($k){
 $result.vista='Models'
 $result.pista=$k.Current.HelpText -eq 'Enter API key'
 $result.vacia=$k.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value -ceq ''
}
$result | ConvertTo-Json -Compress
