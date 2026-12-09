# Makes 1920 px JPEG copies of the prompt infographics (png\promptNNN.png -> docx_img\promptNNN.jpg),
# then writes "Learn LangChain in 250 Prompts - Illustrated.docx" with each picture under its prompt.
# Needs "Learn LangChain in 250 Prompts.docx" first: .venv\Scripts\python.exe infographics\prompts\build_prompts_doc.py
# Usage:  pwsh -File infographics\prompts\build_illustrated_doc.ps1 [extra build_docx.py options]
#   e.g.  ... -- --first 1 --last 117 --out "Learn LangChain in 250 Prompts - Illustrated (Part 1).docx"
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$root = Split-Path (Split-Path $PSScriptRoot)
$jpgDir = Join-Path $PSScriptRoot 'docx_img'
New-Item -ItemType Directory -Force $jpgDir | Out-Null
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$params = New-Object System.Drawing.Imaging.EncoderParameters 1
$params.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, [long]84)

$made = 0
foreach ($png in Get-ChildItem (Join-Path $PSScriptRoot 'png') -Filter 'prompt*.png') {
    $jpg = Join-Path $jpgDir ($png.BaseName + '.jpg')
    if ((Test-Path $jpg) -and (Get-Item $jpg).LastWriteTime -ge $png.LastWriteTime) { continue }
    $src = [System.Drawing.Image]::FromFile($png.FullName)
    try {
        $w = 1920; $h = [int][Math]::Round($src.Height * $w / $src.Width)
        $bmp = New-Object System.Drawing.Bitmap $w, $h
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.InterpolationMode = 'HighQualityBicubic'; $g.SmoothingMode = 'HighQuality'; $g.PixelOffsetMode = 'HighQuality'
        $g.DrawImage($src, 0, 0, $w, $h)
        $bmp.Save($jpg, $codec, $params)
        $g.Dispose(); $bmp.Dispose(); $made++
    } finally { $src.Dispose() }
}
"$made JPEG copies updated"
& (Join-Path $root '.venv\Scripts\python.exe') (Join-Path $PSScriptRoot 'build_docx.py') @args
