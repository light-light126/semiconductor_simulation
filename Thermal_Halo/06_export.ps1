$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$tp='C:/Users/LENOVO/sedatools/exe/tonyplot.exe'
function Export-ThermalPlot($id,$spec){
 $out="06_$id-$(Get-Random).png"
 $proc=Start-Process -WindowStyle Hidden -FilePath $tp -ArgumentList "$spec -png $out" -PassThru
 if(!$proc.WaitForExit(45000)){throw "Timeout $id"}
 Copy-Item -LiteralPath $out -Destination "#image/Thermal_$id.png" -Force
 Remove-Item -LiteralPath $out
 Write-Output $id
}
Export-ThermalPlot 01_1 '-overlay 01_idvg_250K.log 01_idvg_300K.log 01_idvg_350K.log 01_idvg_400K.log -set 01_1.set'
Export-ThermalPlot 01_2 '-overlay 01_idvg_250K.log 01_idvg_300K.log 01_idvg_350K.log 01_idvg_400K.log -set 01_2.set'
Export-ThermalPlot '02' '-overlay 02_isothermal.log 03_selfheat.log -set 02.set'
Export-ThermalPlot 03_1 '03_selfheat.log -set 03_1.set'
Export-ThermalPlot 04_1 '-overlay 03_selfheat.log 04_drain_sink.log -set 04_1.set'
Export-ThermalPlot 03_2 '03_selfheat.str -set 03_2.set'
Export-ThermalPlot 04_2 '04_drain_sink.str -set 04_2.set'
