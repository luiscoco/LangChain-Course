# Writes infographics\prompts\prompts.json: every prompt unit of the course (#1-#250), numbered like
# _course_doc\build_course.ps1, with its section, lecture, concept title, learn prompt, code, run prompt and output.
# Usage:  pwsh -File infographics\prompts\export_prompts.ps1
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\..\_course_doc\course_content.ps1')

$lectures = @{}; $i = 0; $s = 0; $p = 0
$sections = @()
foreach ($sec in $Course.Sections) {
    $s++
    $sections += [ordered]@{ n = $s; name = $sec.title }
    foreach ($l in $sec.lectures) {
        $i++
        $concepts = @($l[2])
        $lectures[$i] = @{ n = $i; title = $l[0]; section = $s; first = $p + 1; concepts = $concepts }
        $p += $concepts.Count
    }
}

$prompts = @()
foreach ($lesson in $Course.Lessons) {
    $lec = $lectures[$lesson.n]
    foreach ($b in $lesson.blocks) {
        if ($b.t -ne 'prompt') { continue }
        $prompts += [ordered]@{
            n        = $lec.first + $b.k - 1
            section  = $lec.section
            lecture  = $lec.n
            lectureTitle = $lec.title
            title    = $lec.concepts[$b.k - 1]
            learn    = $b.learn
            file     = $b.label
            run      = $b.run
            code     = $b.code
            output   = ($b.output -replace "`r", '').TrimEnd()
        }
    }
}
$prompts = $prompts | Sort-Object { $_.n }
$numbers = @($prompts | ForEach-Object { $_.n })
if (($numbers -join ',') -ne ((1..250) -join ',')) { throw "Expected prompts 1..250, got $($numbers.Count)" }
$out = Join-Path $PSScriptRoot 'prompts.json'
[ordered]@{ sections = $sections; prompts = $prompts } | ConvertTo-Json -Depth 5 |
    Set-Content -LiteralPath $out -Encoding utf8
"$($sections.Count) sections, $($prompts.Count) prompts -> $out"
