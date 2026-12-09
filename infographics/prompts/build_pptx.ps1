# Builds "Learn LangChain in 250 Prompts - Infographics.pptx": one 16:9 slide per prompt, filled by its infographic.
# Each course section is a PowerPoint section; the prompt to send to Claude is in the speaker notes.
# Needs PowerPoint (COM) and the JPEG copies from build_illustrated_doc.ps1 (infographics\prompts\docx_img).
# Usage:  pwsh -File infographics\prompts\build_pptx.ps1 [-First 1 -Last 250] [-Out "file name.pptx"]
# For GitHub (files under 50 MB), build it in two parts at the Section 7/8 boundary:
#   -First 1 -Last 117 -Out "Learn LangChain in 250 Prompts - Infographics (Part 1).pptx"
#   -First 118 -Last 250 -Out "Learn LangChain in 250 Prompts - Infographics (Part 2).pptx"
param([int]$First = 1, [int]$Last = 250, [string]$Out = 'Learn LangChain in 250 Prompts - Infographics.pptx')
$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot)
$out = Join-Path $root $Out
$data = Get-Content (Join-Path $PSScriptRoot 'prompts.json') -Raw -Encoding utf8 | ConvertFrom-Json
$content = @{}
foreach ($f in Get-ChildItem (Join-Path $PSScriptRoot 'content') -Filter 's*.json') {
    foreach ($c in (Get-Content $f.FullName -Raw -Encoding utf8 | ConvertFrom-Json)) { $content[[int]$c.n] = $c }
}
function Get-Plain([string]$s) { ($s -replace '\*\*', '') -replace '`', '' }
$W = 960; $H = 540   # 13.333 x 7.5 in (16:9), in points

$pp = New-Object -ComObject PowerPoint.Application
try {
    $pres = $pp.Presentations.Add(0)
    $pres.PageSetup.SlideWidth = $W; $pres.PageSetup.SlideHeight = $H
    $bg = $pres.SlideMaster.Background.Fill; $bg.Solid(); $bg.ForeColor.RGB = 0xFFFFFF
    $firstOfSection = [ordered]@{}
    $i = 0
    foreach ($p in $data.prompts | Where-Object { [int]$_.n -ge $First -and [int]$_.n -le $Last } | Sort-Object { [int]$_.n }) {
        $n = [int]$p.n
        $jpg = Join-Path $PSScriptRoot ('docx_img\prompt{0:D3}.jpg' -f $n)
        if (-not (Test-Path $jpg)) { Write-Warning "no image for prompt $n"; continue }
        $c = $content[$n]; $sec = $data.sections | Where-Object { [int]$_.n -eq [int]$p.section }
        $i++
        if (-not $firstOfSection.Contains("$($sec.n)")) { $firstOfSection["$($sec.n)"] = @($i, "Section $($sec.n): $($sec.name)") }
        $slide = $pres.Slides.Add($i, 12)   # ppLayoutBlank
        $pic = $slide.Shapes.AddPicture($jpg, 0, -1, 0, 0, $W, $H)
        $pic.Name = "Infographic $n"
        $pic.AlternativeText = "Prompt ${n}: $(Get-Plain $c.title). $(Get-Plain $c.hook)"
        $slide.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = "Prompt ${n}: $($p.learn)"
    }
    foreach ($e in $firstOfSection.GetEnumerator()) { [void]$pres.SectionProperties.AddBeforeSlide($e.Value[0], $e.Value[1]) }
    if (Test-Path $out) { Remove-Item $out }
    $pres.SaveAs($out, 24)   # ppSaveAsOpenXMLPresentation
    "{0} slides, {1} sections -> {2} ({3:N1} MB)" -f $pres.Slides.Count, $pres.SectionProperties.Count, (Split-Path $out -Leaf), ((Get-Item $out).Length / 1MB)
    $pres.Close()
} finally { $pp.Quit() }
