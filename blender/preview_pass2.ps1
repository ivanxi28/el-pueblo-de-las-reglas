# Second preview pass after the framing fixes: ep1 blocks 4-20 + covers, ep2-5 re-rendered, then contact sheets.
Set-Location $PSScriptRoot
$blender = if ($env:BLENDER) { $env:BLENDER } else { "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" }
$env:PREVIEW = "1"; $env:ANIM = "0"
$ep1 = @()
foreach ($b in 4..20) { $n = if ($b -in 14, 20) { 3 } else { 5 }; foreach ($s in 1..$n) { $ep1 += "b{0:d2}_s{1}" -f $b, $s } }
$ep1 += "portada_parte1", "portada_parte2"
$env:SHOTS = $ep1 -join ","; $env:FORCE = "0"
& $blender -b --factory-startup -P shots_ep1.py 2>&1 | Select-String -Pattern 'Traceback|Error:|File "|RENDERED|DONE' | ForEach-Object { $_.Line }
$env:SHOTS = ""; $env:FORCE = "1"
foreach ($n in 2..5) { & $blender -b --factory-startup -P "shots_ep$n.py" 2>&1 | Select-String -Pattern 'Traceback|Error:|File "|SHOT |DONE|no clear' | ForEach-Object { $_.Line } }
Add-Type -AssemblyName System.Drawing
function Make-Sheet($dir, $out, $cols = 10, $W = 162, $H = 288) {
    $fs = Get-ChildItem $dir -Filter b*.png | Sort-Object Name
    if (-not $fs) { return }
    $rows = [math]::Ceiling($fs.Count / $cols); $lab = 16
    $bmp = New-Object Drawing.Bitmap ($cols * ($W + 4) + 4), ($rows * ($H + $lab + 4) + 4)
    $g = [Drawing.Graphics]::FromImage($bmp); $g.Clear([Drawing.Color]::FromArgb(25, 25, 30)); $g.InterpolationMode = 'HighQualityBicubic'
    $font = New-Object Drawing.Font 'Arial', 9, ([Drawing.FontStyle]::Bold); $i = 0
    foreach ($f in $fs) {
        $x = 4 + ($i % $cols) * ($W + 4); $y = 4 + [math]::Floor($i / $cols) * ($H + $lab + 4)
        $im = [Drawing.Image]::FromFile($f.FullName); $g.DrawImage($im, $x, $y + $lab, $W, $H); $im.Dispose()
        $g.DrawString($f.BaseName, $font, [Drawing.Brushes]::White, $x, $y + 1); $i++
    }
    $bmp.Save($out); $g.Dispose(); $bmp.Dispose()
}
foreach ($n in 1..5) { Make-Sheet "..\ep$n\frames_preview" "..\ep$n\hoja_preview_ep$n.png" }
"=== PASS 2 DONE"
