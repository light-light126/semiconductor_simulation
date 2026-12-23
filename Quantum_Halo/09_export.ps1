$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$tp='C:/Users/LENOVO/sedatools/exe/tonyplot.exe'
function Export-QuantumPlot($id,$spec){
 $out="09_$id-$(Get-Random).png"
 $proc=Start-Process -WindowStyle Hidden -FilePath $tp -ArgumentList "$spec -png $out" -PassThru
 if(!$proc.WaitForExit(45000)){throw "Timeout $id"}
 Copy-Item -LiteralPath $out -Destination "#image/Quantum_$id.png" -Force
 Remove-Item -LiteralPath $out
 Write-Output $id
}
Export-QuantumPlot '01' '-overlay 01_classic_low.log 02_bqp_low.log -set 01.set'
Export-QuantumPlot '02' '-overlay 01_classic_low.log 02_bqp_low.log -set 02.set'
Export-QuantumPlot '03' '-overlay 03_classic_high.log 04_bqp_high.log -set 03.set'
Export-QuantumPlot '04' '-overlay 03_classic_high.log 04_bqp_high.log -set 04.set'
Export-QuantumPlot '05' '-overlay 05_gamma08.log 02_bqp_low.log 06_gamma12.log -set 05.set'
Export-QuantumPlot '06_1' '01_classic_low_on.str -set 06_1.set'
Export-QuantumPlot '06_2' '02_bqp_low_on.str -set 06_2.set'
Export-QuantumPlot '07_1' '-overlay 07_Classic_mid.dat 07_BQP_mid.dat -set 07_1.set'
Export-QuantumPlot '07_2' '-overlay 07_Classic_on.dat 07_BQP_on.dat -set 07_2.set'
