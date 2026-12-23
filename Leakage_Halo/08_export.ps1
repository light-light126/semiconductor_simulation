$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$tp='C:/Users/LENOVO/sedatools/exe/tonyplot.exe'
function Export-LeakagePlot($id,$spec){
 $out="08_$id-$(Get-Random).png"
 $proc=Start-Process -WindowStyle Hidden -FilePath $tp -ArgumentList "$spec -png $out" -PassThru
 if(!$proc.WaitForExit(45000)){throw "Timeout $id"}
 Copy-Item -LiteralPath $out -Destination "#image/Leakage_$id.png" -Force
 Remove-Item -LiteralPath $out
 Write-Output $id
}
Export-LeakagePlot '01' '01_off.log -set 01.set'
Export-LeakagePlot '02' '-overlay 01_off.log 02_btbt.log -set 02.set'
Export-LeakagePlot '03' '-overlay 03_gate_neg.log 02_btbt.log 04_gate_pos.log -set 03.set'
Export-LeakagePlot '04' '-overlay 03_gate_neg.log 02_btbt.log 04_gate_pos.log -set 04.set'
Export-LeakagePlot '05' '05_gate.log -set 05.set'
Export-LeakagePlot '06_1' '06_refine.log -set 06_1.set'
Export-LeakagePlot '06_2' '06_refine.str -set 06_2.set'
