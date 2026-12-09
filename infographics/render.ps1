# Renders infographic HTML pages to PNG with headless Microsoft Edge (2x resolution, exact page height).
# Usage:  pwsh -File infographics\render.ps1                 # all lectureNN_infographic.html files
#         pwsh -File infographics\render.ps1 lecture02       # only files whose name starts with this
param([string]$Only = 'lecture')

$ErrorActionPreference = 'Stop'
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") |
    Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $edge) { throw 'Microsoft Edge was not found.' }
$profileDir = Join-Path $env:TEMP 'edge-headless-infographic'

foreach ($html in Get-ChildItem -Path $PSScriptRoot -Filter "$Only*_infographic.html" | Sort-Object Name) {
    $url = 'file:///' + ($html.FullName -replace '\\', '/')
    $png = [IO.Path]::ChangeExtension($html.FullName, '.png')
    $common = @('--headless=new', '--disable-gpu', '--hide-scrollbars', "--user-data-dir=$profileDir", '--window-size=1200,1000')

    # Pass 1: measure the page height (the page writes it to <body data-h="...">).
    $dom = & $edge @common '--virtual-time-budget=3000' '--dump-dom' $url 2>$null | Out-String
    $height = if ($dom -match 'data-h="(\d+)"') { [int]$Matches[1] } else { 2000 }

    # Pass 2: screenshot at that exact height, at 2x resolution.
    & $edge @($common[0..3]) "--window-size=1200,$height" '--force-device-scale-factor=2' "--screenshot=$png" $url 2>$null | Out-Null
    "{0,-34} {1,5} px high -> {2}" -f $html.Name, $height, (Split-Path $png -Leaf)
}
