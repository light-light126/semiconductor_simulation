$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$tp='C:/Users/LENOVO/sedatools/exe/tonyplot.exe'
function Export-ReliabilityPlot($id,$spec){
 $out="09_$id-$(Get-Random).png"
 $proc=Start-Process -WindowStyle Hidden -FilePath $tp -ArgumentList "$spec -png $out" -PassThru
 if(!$proc.WaitForExit(45000)){throw "Timeout $id"}
 Copy-Item -LiteralPath $out -Destination "#image/Reliability_$id.png" -Force
 Remove-Item -LiteralPath $out
 Write-Output $id
}
Export-ReliabilityPlot '01' '-overlay 01_fresh.log 02_q5.log 03_q10.log -set 01.set'
Export-ReliabilityPlot '02' '-overlay 01_fresh.log 02_q5.log 03_q10.log -set 02.set'
Export-ReliabilityPlot '03' '-overlay 01_fresh.log 02_q5.log 03_q10.log -set 03.set'
Export-ReliabilityPlot '04' '-overlay 02_q5.log 04_traps.log -set 04.set'
Export-ReliabilityPlot '05_1' '05_pulse.log -set 05_1.set'
Export-ReliabilityPlot '05_2' '05_pulse_return.log -set 05_2.set'
Export-ReliabilityPlot '06' '-overlay 05_pulse_return.log 06_control_return.log -set 06.set'
Export-ReliabilityPlot '07_1' '-overlay 05_pulse_return.log 07_fine_return.log -set 07_1.set'
Export-ReliabilityPlot '07_2' '07_fine_return.log -set 07_2.set'
