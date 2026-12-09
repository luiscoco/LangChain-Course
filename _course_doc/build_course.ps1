# Builds "LangChain - Course.docx" from course_content.ps1.
# Usage:  pwsh -File build_course.ps1  [-OutFile path] [-NoPageNumbers] [-FirstLecture n -LastLecture m]
# After building, Word (COM) opens the file to fill in the page numbers of the contents page.
# -NoPageNumbers skips that step (faster; the links still work, numbers show as '#').
# -FirstLecture/-LastLecture write only those lectures (the front matter stays whole), to keep files under
# GitHub's 50 MB limit. The course is split at the Section 7/8 boundary:
#   -FirstLecture 1 -LastLecture 58 -OutFile "..\LangChain - Course (Part 1).docx"
#   -FirstLecture 59 -LastLecture 120 -OutFile "..\LangChain - Course (Part 2).docx"
param([string]$OutFile, [switch]$NoPageNumbers, [int]$FirstLecture = 1, [int]$LastLecture = 0)

. (Join-Path $PSScriptRoot 'docx_lib.ps1')
. (Join-Path $PSScriptRoot 'course_content.ps1')
if (-not $OutFile) { $OutFile = Join-Path (Split-Path $PSScriptRoot -Parent) 'LangChain - Course.docx' }

function Format-Duration([int]$Min) { '{0} h {1:00} min' -f [math]::Floor($Min / 60), ($Min % 60) }

# Number sections, lectures and prompts in order.
$lectures = @{}; $prompts = @{}; $i = 0; $s = 0; $p = 0
foreach ($sec in $Course.Sections) {
    $s++; $sec.n = $s; $sec.first = $i + 1; $sec.firstPrompt = $p + 1
    foreach ($l in $sec.lectures) {
        $i++
        $lec = @{ n = $i; title = $l[0]; min = [int]$l[1]; section = $sec; firstPrompt = $p + 1; prompts = @() }
        foreach ($concept in @($l[2])) { $p++; $prompts[$p] = @{ n = $p; title = $concept; lecture = $lec }; $lec.prompts += $p }
        $lec.lastPrompt = $p
        $lectures[$i] = $lec
    }
    $sec.last = $i; $sec.lastPrompt = $p
    $sec.min = ($sec.lectures | ForEach-Object { [int]$_[1] } | Measure-Object -Sum).Sum
}
$total = $i; $totalPrompts = $p
$totalMin = ($Course.Sections | ForEach-Object { $_.min } | Measure-Object -Sum).Sum
if ($Course.PromptTarget -and $totalPrompts -ne $Course.PromptTarget) { Write-Warning "Curriculum has $totalPrompts prompts, target is $($Course.PromptTarget)." }
if ($Course.Title.Length -gt 60) { Write-Warning "Udemy title is $($Course.Title.Length) characters (max 60)." }
if ($Course.Subtitle.Length -gt 120) { Write-Warning "Udemy subtitle is $($Course.Subtitle.Length) characters (max 120)." }

$written = @($Course.Lessons | ForEach-Object { $_.n })
foreach ($n in $written) { if (-not $lectures.ContainsKey($n)) { throw "Lesson $n is not a lecture in the curriculum." } }
$writtenPrompts = @(foreach ($lesson in $Course.Lessons) {
    foreach ($b in $lesson.blocks) { if ($b.t -eq 'prompt') { $lectures[$lesson.n].prompts[$b.k - 1] } }
})
function Format-PromptRange($Item) { ($Item.firstPrompt -eq $Item.lastPrompt) ? "#$($Item.firstPrompt)" : "#$($Item.firstPrompt)–$($Item.lastPrompt)" }
$nextUp = (1..$total | Where-Object { $_ -notin $written } | Select-Object -First 1)
$updated = (Get-Date).ToString('d MMMM yyyy', [cultureinfo]'en-GB')
if ($LastLecture -le 0) { $LastLecture = $total }
$isPart = ($FirstLecture -gt 1) -or ($LastLecture -lt $total)
function Test-InPart([int]$N) { ($N -in $written) -and $N -ge $FirstLecture -and $N -le $LastLecture }

function Get-Status([int]$N) {
    if ($N -in $written) { @{ x = 'Written'; rpr = '<w:b/><w:color w:val="2E7D32"/>' } }
    elseif ($N -eq $nextUp) { @{ x = 'Next up'; rpr = '<w:b/><w:color w:val="B26A00"/>' } }
    else { @{ x = 'Planned'; rpr = '<w:color w:val="7F7F7F"/>' } }
}

$body = [System.Text.StringBuilder]::new()
function Add-Xml([string]$Xml) { [void]$body.Append($Xml) }

# Cover
Add-Xml (New-Para 'Title' (Get-TitleRuns $Course.Title))
Add-Xml (New-Para 'Subtitle' (Get-Runs $Course.Subtitle))
Add-Xml (New-Para 'Meta' (Get-Runs "Course production document   ·   Last updated: **$updated**   ·   Lectures written: **$($written.Count) of $total**   ·   Prompts written: **$($writtenPrompts.Count) of $totalPrompts**"))
if ($isPart) {
    $partSecs = @($Course.Sections | Where-Object { $_.last -ge $FirstLecture -and $_.first -le $LastLecture })
    Add-Xml (New-Para 'Meta' (Get-Runs "**This file holds lectures $FirstLecture–$LastLecture** (Sections $($partSecs[0].n)–$($partSecs[-1].n)). The other lectures are in the other part; their contents lines are grey here."))
}
Add-Xml (New-Para 'Heading2' (Get-Runs 'Course at a glance'))
Add-Xml (New-Table @(4513, 4513) @(
    , @('Item', 'Value')
    , @('Sections', [string]$Course.Sections.Count)
    , @('Lectures', [string]$total)
    , @('Prompt units (concepts)', "**$totalPrompts**")
    , @('Planned video time', "**$(Format-Duration $totalMin)**")
    , @('Average lecture length', "about $([math]::Round($totalMin / $total)) min")
    , @('Written so far', "$($written.Count) lectures, $($writtenPrompts.Count) prompts")
))
Add-Xml (Add-Bookmark (New-Para 'Heading2' (Get-Runs 'About this course')) '_About')
foreach ($para in $Course.Intro) { Add-Xml (New-Para '' (Get-Runs $para)) }
Add-Xml (Add-Bookmark (New-Para 'Heading2' (Get-Runs 'The 250-Prompt Method')) '_Method')
foreach ($para in $Course.Method) { Add-Xml (New-Para '' (Get-Runs $para)) }
Add-Xml (New-Table @(2200, 6826) (@(, @('Part', 'What it is')) + @($Course.MethodParts | ForEach-Object { , @("**$($_[0])**", $_[1]) })))

# Contents: every line is a link. Planned lectures have no script yet, so they are grey and not linked.
function Get-LectureAnchor([int]$N) { '_Lec{0:000}' -f $N }
function Get-SectionAnchor([int]$N) { '_Sec{0:00}' -f $N }
Add-Xml (Add-Bookmark (New-Para 'Heading1' (Get-Runs 'Contents')) '_Contents')
Add-Xml (New-Para 'LectureMeta' (Get-Runs 'Click a line to jump to it. Grey lectures are planned and not written yet. Every lecture has a **↑ Contents** link to come back here.'))
Add-Xml (New-TocLine 'TocSection' 'Course' '_About')
foreach ($item in @(@('About this course', '_About'), @('The 250-Prompt Method', '_Method'), @('Udemy landing page', '_Landing'), @('Curriculum', '_Curriculum'), @("Prompt catalog ($totalPrompts concepts)", '_Catalog'))) {
    Add-Xml (New-TocLine 'TocEntry' $item[0] $item[1])
}
foreach ($sec in $Course.Sections) {
    Add-Xml (New-TocLine 'TocSection' "Section $($sec.n) · $($sec.title)" (Get-SectionAnchor $sec.n))
    foreach ($n in $sec.first..$sec.last) {
        $anchor = (Test-InPart $n) ? (Get-LectureAnchor $n) : ''
        Add-Xml (New-TocLine 'TocEntry' "Lecture $n · $($lectures[$n].title)" $anchor)
    }
}

# Landing page
Add-Xml (Add-Bookmark (New-Para 'Heading1' (Get-Runs 'Udemy landing page')) '_Landing')
foreach ($part in @(@('What you will learn', $Course.Outcomes), @('Requirements', $Course.Requirements), @('Who this course is for', $Course.Audience))) {
    Add-Xml (New-Para 'Heading2' (Get-Runs $part[0]))
    Add-Xml (ConvertTo-BlockXml @{ t = 'bullets'; items = $part[1] })
}

# Curriculum
Add-Xml (Add-Bookmark (New-Para 'Heading1' (Get-Runs 'Curriculum')) '_Curriculum')
Add-Xml (New-Para 'Heading2' (Get-Runs 'Overview'))
$rows = @(, @('Section', 'Title', 'Lectures', 'Prompts', 'Duration', 'Written'))
foreach ($sec in $Course.Sections) {
    $w = @($written | Where-Object { $_ -ge $sec.first -and $_ -le $sec.last }).Count
    $rows += , @([string]$sec.n, "**$($sec.title)**", "$($sec.first)–$($sec.last)", (Format-PromptRange $sec), (Format-Duration $sec.min), "$w / $($sec.lectures.Count)")
}
$rows += , @('', '**Total**', "**$total**", "**$totalPrompts**", "**$(Format-Duration $totalMin)**", "**$($written.Count) / $total**")
Add-Xml (New-Table @(800, 3426, 1100, 1300, 1400, 1000) $rows)

foreach ($sec in $Course.Sections) {
    Add-Xml (Add-Bookmark (New-Para 'Heading2' (Get-Runs "Section $($sec.n) · $($sec.title)")) (Get-SectionAnchor $sec.n))
    Add-Xml (New-Para 'LectureMeta' (Get-Runs "$($sec.goal)   ·   $($sec.lectures.Count) lectures   ·   $($sec.lastPrompt - $sec.firstPrompt + 1) prompts   ·   $(Format-Duration $sec.min)"))
    $rows = @(, @('#', 'Lecture', 'Prompts', 'Min', 'Status'))
    foreach ($n in $sec.first..$sec.last) { $rows += , @([string]$n, $lectures[$n].title, (Format-PromptRange $lectures[$n]), [string]$lectures[$n].min, (Get-Status $n)) }
    Add-Xml (New-Table @(700, 5026, 1300, 800, 1200) $rows)
}

# Prompt catalog
Add-Xml (Add-Bookmark (New-Para 'Heading1' (Get-Runs "Prompt catalog ($totalPrompts concepts)")) '_Catalog')
Add-Xml (New-Para '' (Get-Runs 'Every concept of the course, in teaching order. Each one becomes a prompt unit: learn prompt, code snippet and run prompt.'))
foreach ($sec in $Course.Sections) {
    Add-Xml (New-Para 'Heading2' (Get-Runs "Section $($sec.n) · $($sec.title)"))
    $rows = @(, @('Prompt', 'Concept', 'Lecture', 'Status'))
    foreach ($n in $sec.firstPrompt..$sec.lastPrompt) {
        $status = ($n -in $writtenPrompts) ? @{ x = 'Written'; rpr = '<w:b/><w:color w:val="2E7D32"/>' } : @{ x = 'Planned'; rpr = '<w:color w:val="7F7F7F"/>' }
        $rows += , @("#$n", $prompts[$n].title, [string]$prompts[$n].lecture.n, $status)
    }
    Add-Xml (New-Table @(1000, 5626, 1100, 1300) $rows)
}

# Written lectures
foreach ($lesson in ($Course.Lessons | Where-Object { $_.n -ge $FirstLecture -and $_.n -le $LastLecture } | Sort-Object { $_.n })) {
    $lec = $lectures[$lesson.n]
    $script:CurrentLecture = $lec
    Add-Xml (Add-Bookmark (New-Para 'Heading1' (Get-Runs "Lecture $($lec.n) · $($lec.title)")) (Get-LectureAnchor $lec.n))
    $backLink = Get-LinkXml '_Contents' (Get-Runs '↑ Contents' '<w:color w:val="2E5597"/><w:u w:val="single"/>')
    Add-Xml (New-Para 'LectureMeta' ((Get-Runs "Section $($lec.section.n) · $($lec.section.title)   ·   Prompts $(Format-PromptRange $lec)   ·   about $($lec.min) min   ·   ") + $backLink))
    foreach ($b in $lesson.blocks) { Add-Xml (ConvertTo-BlockXml $b) }

    # Infographic summary page, if infographics\lectureNN_infographic.png exists (made by infographics\render.ps1).
    $img = Join-Path (Split-Path $PSScriptRoot -Parent) ('infographics\lecture{0:00}_infographic.png' -f $lec.n)
    if (Test-Path $img) {
        Add-Xml (New-Para 'Heading2' (Get-Runs "Lecture $($lec.n) at a glance") '<w:pageBreakBefore/>')
        Add-Xml (New-ImageParagraph $img 6.27 8.75)
    }
}

Save-Docx $body.ToString() $OutFile $Course.Title
$pages = (-not $NoPageNumbers) -and (Update-DocxFields (Resolve-Path $OutFile).Path)
"Built: $OutFile  ($($written.Count) of $total lectures written, $(Format-Duration $totalMin) planned$($pages ? ', contents page numbers updated' : ''))"
