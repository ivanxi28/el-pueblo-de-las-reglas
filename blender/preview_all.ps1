# Quick preview pass of everything (540x960, few samples). Final quality: render_all.bat on the GPU PC.
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$blender = if ($env:BLENDER) { $env:BLENDER } else { "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" }
$env:PREVIEW = "1"; $env:ANIM = "0"
function Run($label, $script, $shots) {
    $env:SHOTS = $shots
    $t = Get-Date
    & $blender -b --factory-startup -P $script 2>&1 | Select-String -Pattern 'Traceback|Error:|File "|SHOT |RENDERED|DONE' | ForEach-Object { $_.Line }
    "=== $label done in $([int]((Get-Date) - $t).TotalSeconds) s"
}
# episode 1, blocks 4-20 + covers (blocks 1-3 already have full-quality stills in ep1\frames_v2)
$ep1 = @()
foreach ($b in 4..20) { $n = if ($b -in 14, 20) { 3 } else { 5 }; foreach ($s in 1..$n) { $ep1 += "b{0:d2}_s{1}" -f $b, $s } }
$ep1 += "portada_parte1", "portada_parte2"
Run "ep1" "shots_ep1.py" ($ep1 -join ",")
foreach ($n in 2..5) { Run "ep$n" "shots_ep$n.py" "" }
Run "new cast" "cast2.py" ""
Run "lineup" "lineup.py" ""
$env:SHOTS = ""
& $blender -b --factory-startup -P reparto.py -- --preview 2>&1 | Select-String 'Error|RENDERED|DONE' | ForEach-Object { $_.Line }
& $blender -b --factory-startup -P sets.py 2>&1 | Select-String 'Error|RENDERED|DONE' | ForEach-Object { $_.Line }
"=== ALL PREVIEWS DONE"
