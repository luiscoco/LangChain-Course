# Shared Word (.docx) helpers for the course documents. Dot-source this file:
#   . (Join-Path $PSScriptRoot 'docx_lib.ps1')
# Then build the body with ConvertTo-BlockXml / New-Para / New-Table and call Save-Docx.

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"' +
      ' xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"' +
      ' xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"'
$TextWidth = 9026            # A4 width minus 2.5 cm margins, in twentieths of a point
$Accent = '1F3864'

# ---------------------------------------------------------------- helpers
function ConvertTo-XmlText([string]$s) { [System.Security.SecurityElement]::Escape($s) }

# Turns 'text with **bold** and `code`' into Word runs.
function Get-Runs([string]$Text, [string]$BaseRpr = '') {
    $sb = [System.Text.StringBuilder]::new()
    foreach ($part in [regex]::Split($Text, '(\*\*[^*]+\*\*|`[^`]+`)')) {
        if ($part -eq '') { continue }
        if ($part -match '^\*\*(.+)\*\*$') {
            $rpr = ($BaseRpr -like '*<w:b/>*') ? $BaseRpr : ('<w:b/>' + $BaseRpr); $t = $Matches[1]
        } elseif ($part -match '^`(.+)`$') {
            $rpr = '<w:rStyle w:val="InlineCode"/>' + $BaseRpr; $t = $Matches[1]
        } else {
            $rpr = $BaseRpr; $t = $part
        }
        [void]$sb.Append("<w:r><w:rPr>$rpr</w:rPr><w:t xml:space=`"preserve`">$(ConvertTo-XmlText $t)</w:t></w:r>")
    }
    $sb.ToString()
}

# Runs for a title: hyphens become non-breaking so "250-Prompt" never splits.
function Get-TitleRuns([string]$Text) {
    (Get-Runs $Text) -replace '-', '</w:t></w:r><w:r><w:noBreakHyphen/></w:r><w:r><w:t xml:space="preserve">'
}

function New-Para([string]$Style, [string]$Inner = '', [string]$ExtraPpr = '') {
    $ppr = ($Style ? "<w:pStyle w:val=`"$Style`"/>" : '') + $ExtraPpr
    "<w:p><w:pPr>$ppr</w:pPr>$Inner</w:p>"
}

function New-Spacer { New-Para 'Spacer' }

# ---------------------------------------------------------------- links and bookmarks
$script:BookmarkId = 0
# Wraps a paragraph's content in a bookmark, so links and PAGEREF fields can point to it.
function Add-Bookmark([string]$ParaXml, [string]$Name) {
    $id = ++$script:BookmarkId
    $ParaXml = ([regex]'</w:pPr>').Replace($ParaXml, "</w:pPr><w:bookmarkStart w:id=`"$id`" w:name=`"$Name`"/>", 1)
    $ParaXml -replace '</w:p>$', "<w:bookmarkEnd w:id=`"$id`"/></w:p>"
}

# An internal link to a bookmark. $Inner is run XML.
function Get-LinkXml([string]$Anchor, [string]$Inner) {
    "<w:hyperlink w:anchor=`"$Anchor`" w:history=`"1`">$Inner</w:hyperlink>"
}

# A tab, then the page number of a bookmark. Word fills in the number (Update-DocxFields).
function Get-PageRefRuns([string]$Anchor) {
    '<w:r><w:tab/></w:r><w:r><w:fldChar w:fldCharType="begin"/></w:r>' +
    "<w:r><w:instrText xml:space=`"preserve`"> PAGEREF $Anchor \h </w:instrText></w:r>" +
    '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>#</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'
}

# One line of the contents page: linked text with its page number, or grey text with a note when there is no target yet.
function New-TocLine([string]$Style, [string]$Text, [string]$Anchor, [string]$Note = 'planned') {
    if ($Anchor) { return New-Para $Style (Get-LinkXml $Anchor ((Get-Runs $Text) + (Get-PageRefRuns $Anchor))) }
    New-Para $Style ((Get-Runs $Text '<w:color w:val="8C8C8C"/>') + '<w:r><w:tab/></w:r>' + (Get-Runs $Note '<w:i/><w:color w:val="8C8C8C"/>'))
}

# ---------------------------------------------------------------- images
$script:Images = [System.Collections.Generic.List[hashtable]]::new()   # PNGs packed into word/media by Save-Docx

# A centered paragraph with a PNG, scaled to fit inside MaxWidthIn x MaxHeightIn (inches), aspect ratio kept.
function New-ImageParagraph([string]$Path, [double]$MaxWidthIn, [double]$MaxHeightIn) {
    $bytes = [System.IO.File]::ReadAllBytes($Path)
    if ($bytes.Length -lt 24 -or $bytes[1] -ne 0x50 -or $bytes[2] -ne 0x4E -or $bytes[3] -ne 0x47) { throw "Not a PNG file: $Path" }
    $w = ([long]$bytes[16] -shl 24) -bor ([long]$bytes[17] -shl 16) -bor ([long]$bytes[18] -shl 8) -bor $bytes[19]
    $h = ([long]$bytes[20] -shl 24) -bor ([long]$bytes[21] -shl 16) -bor ([long]$bytes[22] -shl 8) -bor $bytes[23]
    $scale = [math]::Min($MaxWidthIn / $w, $MaxHeightIn / $h)            # inches per pixel
    $cx = [long]($w * $scale * 914400); $cy = [long]($h * $scale * 914400)  # EMU
    $n = $script:Images.Count + 1
    $script:Images.Add(@{ rid = "rIdImg$n"; name = "image$n.png"; bytes = $bytes })
    $alt = ConvertTo-XmlText ([IO.Path]::GetFileNameWithoutExtension($Path))
    "<w:p><w:pPr><w:spacing w:before=`"0`" w:after=`"0`"/><w:jc w:val=`"center`"/></w:pPr><w:r><w:drawing>" +
    "<wp:inline distT=`"0`" distB=`"0`" distL=`"0`" distR=`"0`"><wp:extent cx=`"$cx`" cy=`"$cy`"/><wp:docPr id=`"$n`" name=`"Picture $n`" descr=`"$alt`"/>" +
    '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>' +
    '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>' +
    "<pic:nvPicPr><pic:cNvPr id=`"$n`" name=`"image$n.png`"/><pic:cNvPicPr/></pic:nvPicPr>" +
    "<pic:blipFill><a:blip r:embed=`"rIdImg$n`"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>" +
    "<pic:spPr><a:xfrm><a:off x=`"0`" y=`"0`"/><a:ext cx=`"$cx`" cy=`"$cy`"/></a:xfrm><a:prstGeom prst=`"rect`"><a:avLst/></a:prstGeom></pic:spPr>" +
    '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
}

# Opens the .docx in Word, updates every field (page numbers in the contents) and saves it.
function Update-DocxFields([string]$Path) {
    $word = $null
    try {
        $word = New-Object -ComObject Word.Application
        $word.DisplayAlerts = 0
        $doc = $word.Documents.Open($Path, $false, $false)
        $doc.Repaginate()
        [void]$doc.Fields.Update()
        $doc.Save()
        $doc.Close($false)
        $true
    } catch {
        Write-Warning "Could not update page numbers with Word: $($_.Exception.Message). Links still work; page numbers show as '#'."
        $false
    } finally {
        if ($word) { $word.Quit(); [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) }
    }
}

$script:NumInstances = [System.Collections.Generic.List[int]]::new()   # numIds of numbered lists
function New-NumberedListId {
    $id = 10 + $script:NumInstances.Count
    $script:NumInstances.Add($id)
    $id
}

function New-Table([int[]]$Widths, $Rows) {
    $sb = [System.Text.StringBuilder]::new()
    $border = 'w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"'
    [void]$sb.Append("<w:tbl><w:tblPr><w:tblW w:w=`"$TextWidth`" w:type=`"dxa`"/>")
    [void]$sb.Append("<w:tblBorders><w:top $border/><w:left $border/><w:bottom $border/><w:right $border/><w:insideH $border/><w:insideV $border/></w:tblBorders>")
    [void]$sb.Append('<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="70" w:type="dxa"/><w:left w:w="110" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/><w:right w:w="110" w:type="dxa"/></w:tblCellMar></w:tblPr>')
    [void]$sb.Append('<w:tblGrid>' + (($Widths | ForEach-Object { "<w:gridCol w:w=`"$_`"/>" }) -join '') + '</w:tblGrid>')
    for ($r = 0; $r -lt $Rows.Count; $r++) {
        $isHeader = $r -eq 0
        [void]$sb.Append('<w:tr>' + ($isHeader ? '<w:trPr><w:tblHeader/></w:trPr>' : '<w:trPr><w:cantSplit/></w:trPr>'))
        for ($c = 0; $c -lt $Widths.Count; $c++) {
            $cell = $Rows[$r][$c]
            $text = ($cell -is [hashtable]) ? $cell.x : [string]$cell
            $rpr = ($cell -is [hashtable] -and $cell.rpr) ? $cell.rpr : ''
            $fill = $isHeader ? $Accent : (($r % 2 -eq 0) ? 'F6F8FA' : '')
            if ($isHeader) { $rpr = '<w:b/><w:color w:val="FFFFFF"/>'; $text = $text -replace '`', '' }   # inline-code shading would hide white text
            $shd = $fill ? "<w:shd w:val=`"clear`" w:color=`"auto`" w:fill=`"$fill`"/>" : ''
            [void]$sb.Append("<w:tc><w:tcPr><w:tcW w:w=`"$($Widths[$c])`" w:type=`"dxa`"/>$shd</w:tcPr>")
            [void]$sb.Append((New-Para 'TableText' (Get-Runs $text $rpr)) + '</w:tc>')
        }
        [void]$sb.Append('</w:tr>')
    }
    [void]$sb.Append('</w:tbl>')
    $sb.ToString() + (New-Spacer)
}

function ConvertTo-BlockXml($b) {
    switch ($b.t) {
        'h1' { return New-Para 'Heading1' (Get-Runs $b.x) }
        'h2' { return New-Para 'Heading2' (Get-Runs $b.x) }
        'p'  {
            # A paragraph ending in ':' introduces what follows, so keep them on the same page.
            $keep = ($b.x.TrimEnd('*', ' ').EndsWith(':')) ? '<w:keepNext/>' : ''
            return New-Para '' (Get-Runs $b.x) $keep
        }
        'bullets' {
            return ($b.items | ForEach-Object {
                New-Para 'ListParagraph' (Get-Runs $_) '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
            }) -join ''
        }
        'steps' {
            $id = New-NumberedListId
            return ($b.items | ForEach-Object {
                New-Para 'ListParagraph' (Get-Runs $_) "<w:numPr><w:ilvl w:val=`"0`"/><w:numId w:val=`"$id`"/></w:numPr>"
            }) -join ''
        }
        'code' {
            $out = $b.label ? (New-Para 'CodeLabel' (Get-Runs $b.label)) : ''
            foreach ($line in ($b.x -split '\r?\n')) {
                if ($line -eq '') { $out += New-Para 'CodeBlock'; continue }
                $rpr = $line.TrimStart().StartsWith('#') ? '<w:color w:val="6A737D"/>' : ''
                $out += New-Para 'CodeBlock' "<w:r><w:rPr>$rpr</w:rPr><w:t xml:space=`"preserve`">$(ConvertTo-XmlText $line)</w:t></w:r>"
            }
            return $out + (New-Spacer)
        }
        'callout' {
            $style = @{ idea = 'CalloutIdea'; tip = 'CalloutTip'; warn = 'CalloutWarn' }[$b.kind]
            $out = New-Para $style (Get-Runs "**$($b.title)**") '<w:keepNext/>'
            for ($j = 0; $j -lt $b.lines.Count; $j++) {
                $keep = ($j -lt $b.lines.Count - 1) ? '<w:keepNext/>' : ''   # keep the box on one page
                $out += New-Para $style (Get-Runs $b.lines[$j]) $keep
            }
            return $out + (New-Spacer)
        }
        'table' { return New-Table $b.widths $b.rows }
        'prompt' {
            # Needs $script:CurrentLecture and $prompts from build_course.ps1.
            $lec = $script:CurrentLecture
            $pn = $lec.prompts[$b.k - 1]
            if (-not $pn) { throw "Lecture $($lec.n) has no concept number $($b.k)." }
            $q1 = [string][char]0x201C; $q2 = [string][char]0x201D
            $out = New-Para 'PromptHeading' (Get-Runs "Prompt #$pn · $($prompts[$pn].title)")
            $out += New-Para 'CalloutPrompt' (Get-Runs '**Learn prompt**   ·   ask your AI assistant')
            $out += New-Para 'CalloutPrompt' (Get-Runs "$q1$($b.learn)$q2" '<w:i/>')
            $out += New-Para 'Spacer' '' '<w:keepNext/>'   # keep the learn prompt on the same page as its code
            $out += ConvertTo-BlockXml @{ t = 'code'; label = ('Code snippet' + ($b.label ? "   ·   $($b.label)" : '')); x = $b.code }
            if ($b.run) {
                $out += New-Para 'CalloutRun' (Get-Runs '**Run prompt**   ·   what the model receives') '<w:keepNext/>'
                $out += New-Para 'CalloutRun' (Get-Runs "$q1$($b.run)$q2" '<w:i/>')
                $out += New-Spacer
            }
            if ($b.output) { $out += ConvertTo-BlockXml @{ t = 'code'; label = 'Output (example)'; x = $b.output } }
            return $out
        }
        default { throw "Unknown block type '$($b.t)'" }
    }
}

# ---------------------------------------------------------------- package
function Save-Docx([string]$BodyXml, [string]$OutFile, [string]$FooterText) {
    $sectPr = '<w:sectPr><w:footerReference w:type="default" r:id="rId3"/><w:pgSz w:w="11906" w:h="16838"/>' +
              '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>'
    $documentXml = "<?xml version=`"1.0`" encoding=`"UTF-8`" standalone=`"yes`"?><w:document $NS><w:body>$BodyXml$sectPr</w:body></w:document>"

    function New-ParaStyle($Id, $Name, $Ppr, $Rpr, $Extra = '') {
        "<w:style w:type=`"paragraph`" w:customStyle=`"1`" w:styleId=`"$Id`"><w:name w:val=`"$Name`"/><w:basedOn w:val=`"Normal`"/>$Extra<w:qFormat/><w:pPr>$Ppr</w:pPr><w:rPr>$Rpr</w:rPr></w:style>"
    }
    $mono = '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
    $codeBorder = 'w:val="single" w:sz="4" w:space="4" w:color="D0D7DE"'
    function Get-CalloutPpr($Color, $Fill) {
        "<w:pBdr><w:left w:val=`"single`" w:sz=`"24`" w:space=`"8`" w:color=`"$Color`"/></w:pBdr><w:shd w:val=`"clear`" w:color=`"auto`" w:fill=`"$Fill`"/><w:spacing w:before=`"40`" w:after=`"40`"/><w:ind w:left=`"200`" w:right=`"120`"/>"
    }

    $stylesXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles $NS>
<w:docDefaults>
  <w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/><w:color w:val="262626"/><w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="en-GB"/></w:rPr></w:rPrDefault>
  <w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="1200" w:after="80"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri Light" w:hAnsi="Calibri Light"/><w:b/><w:color w:val="$Accent"/><w:sz w:val="64"/><w:szCs w:val="64"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="0" w:after="200"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri Light" w:hAnsi="Calibri Light"/><w:color w:val="595959"/><w:sz w:val="32"/><w:szCs w:val="32"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:keepLines/><w:pageBreakBefore/><w:pBdr><w:bottom w:val="single" w:sz="12" w:space="6" w:color="$Accent"/></w:pBdr><w:spacing w:before="0" w:after="240"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri Light" w:hAnsi="Calibri Light"/><w:b/><w:color w:val="$Accent"/><w:sz w:val="40"/><w:szCs w:val="40"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="320" w:after="100"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:color w:val="2E5597"/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
$(New-ParaStyle 'Meta' 'Meta' '<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="8" w:color="BFBFBF"/></w:pBdr><w:spacing w:before="0" w:after="240"/>' '<w:color w:val="595959"/><w:sz w:val="20"/>')
$(New-ParaStyle 'LectureMeta' 'Lecture Meta' '<w:keepNext/><w:spacing w:before="0" w:after="160"/>' '<w:i/><w:color w:val="595959"/><w:sz w:val="20"/><w:szCs w:val="20"/>')
$(New-ParaStyle 'ListParagraph' 'List Paragraph' '<w:spacing w:after="60"/><w:ind w:left="720" w:hanging="360"/>' '')
$(New-ParaStyle 'TableText' 'Table Text' '<w:spacing w:before="0" w:after="0" w:line="252" w:lineRule="auto"/>' '<w:sz w:val="20"/><w:szCs w:val="20"/>')
$(New-ParaStyle 'CodeLabel' 'Code Label' '<w:keepNext/><w:spacing w:before="120" w:after="40"/>' "$mono<w:color w:val=`"595959`"/><w:sz w:val=`"17`"/><w:szCs w:val=`"17`"/>")
$(New-ParaStyle 'CodeBlock' 'Code Block' "<w:keepNext/><w:keepLines/><w:pBdr><w:top $codeBorder/><w:left $codeBorder/><w:bottom $codeBorder/><w:right $codeBorder/></w:pBdr><w:shd w:val=`"clear`" w:color=`"auto`" w:fill=`"F6F8FA`"/><w:spacing w:before=`"0`" w:after=`"0`" w:line=`"240`" w:lineRule=`"auto`"/><w:ind w:left=`"120`" w:right=`"120`"/>" "$mono<w:color w:val=`"1F2328`"/><w:sz w:val=`"19`"/><w:szCs w:val=`"19`"/>")
$(New-ParaStyle 'CalloutIdea' 'Callout Idea' (Get-CalloutPpr '2E5597' 'EEF3FB') '')
$(New-ParaStyle 'CalloutTip' 'Callout Tip' (Get-CalloutPpr '2E7D32' 'EDF7EE') '')
$(New-ParaStyle 'CalloutWarn' 'Callout Warning' (Get-CalloutPpr 'C77700' 'FFF6E5') '')
$(New-ParaStyle 'CalloutPrompt' 'Callout Learn Prompt' ('<w:keepNext/>' + (Get-CalloutPpr '6F42C1' 'F3EEFC')) '')
$(New-ParaStyle 'CalloutRun' 'Callout Run Prompt' (Get-CalloutPpr '00838F' 'E6F5F6') '')
$(New-ParaStyle 'PromptHeading' 'Prompt Heading' '<w:keepNext/><w:keepLines/><w:spacing w:before="360" w:after="120"/><w:outlineLvl w:val="1"/>' '<w:b/><w:color w:val="6F42C1"/><w:sz w:val="26"/><w:szCs w:val="26"/>')
$(New-ParaStyle 'TocSection' 'TOC Section' "<w:keepNext/><w:tabs><w:tab w:val=`"right`" w:leader=`"dot`" w:pos=`"$TextWidth`"/></w:tabs><w:spacing w:before=`"180`" w:after=`"40`"/>" "<w:b/><w:color w:val=`"$Accent`"/>")
$(New-ParaStyle 'TocEntry' 'TOC Entry' "<w:tabs><w:tab w:val=`"right`" w:leader=`"dot`" w:pos=`"$TextWidth`"/></w:tabs><w:spacing w:before=`"0`" w:after=`"20`" w:line=`"252`" w:lineRule=`"auto`"/><w:ind w:left=`"360`"/>" '<w:color w:val="2E5597"/><w:sz w:val="20"/><w:szCs w:val="20"/>')
$(New-ParaStyle 'Spacer' 'Spacer' '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>' '<w:sz w:val="12"/><w:szCs w:val="12"/>')
$(New-ParaStyle 'Footer' 'footer' '<w:spacing w:after="0"/><w:jc w:val="center"/>' '<w:color w:val="7F7F7F"/><w:sz w:val="18"/><w:szCs w:val="18"/>')
<w:style w:type="character" w:customStyle="1" w:styleId="InlineCode"><w:name w:val="Inline Code"/><w:qFormat/><w:rPr>$mono<w:color w:val="B4235A"/><w:sz w:val="20"/><w:szCs w:val="20"/><w:shd w:val="clear" w:color="auto" w:fill="F3F4F6"/></w:rPr></w:style>
</w:styles>
"@

    $bullet = [string][char]0x2022
    $numNums = ($script:NumInstances | ForEach-Object {
        "<w:num w:numId=`"$_`"><w:abstractNumId w:val=`"1`"/><w:lvlOverride w:ilvl=`"0`"><w:startOverride w:val=`"1`"/></w:lvlOverride></w:num>"
    }) -join ''
    $numberingXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering $NS>
<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="$bullet"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:color w:val="2E5597"/></w:rPr></w:lvl></w:abstractNum>
<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr></w:lvl></w:abstractNum>
<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
$numNums
</w:numbering>
"@

    $footerXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr $NS><w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr><w:r><w:t xml:space="preserve">$(ConvertTo-XmlText $FooterText)   |   Page </w:t></w:r><w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>
"@

    $settingsXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings $NS><w:defaultTabStop w:val="720"/><w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>
"@

    $parts = [ordered]@{
        '[Content_Types].xml' = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Default Extension="png" ContentType="image/png"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
</Types>
'@
        '_rels/.rels' = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>
'@
        'word/_rels/document.xml.rels' = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
$(($script:Images | ForEach-Object { "<Relationship Id=`"$($_.rid)`" Type=`"http://schemas.openxmlformats.org/officeDocument/2006/relationships/image`" Target=`"media/$($_.name)`"/>" }) -join "`n")
</Relationships>
"@
        'word/document.xml'  = $documentXml
        'word/styles.xml'    = $stylesXml
        'word/numbering.xml' = $numberingXml
        'word/footer1.xml'   = $footerXml
        'word/settings.xml'  = $settingsXml
    }
    foreach ($img in $script:Images) { $parts["word/media/$($img.name)"] = $img.bytes }

    # Check every XML part is well-formed before writing.
    foreach ($k in $parts.Keys) {
        if ($parts[$k] -is [byte[]]) { continue }
        try { [xml]$parts[$k] | Out-Null } catch { throw "Part '$k' is not valid XML: $($_.Exception.Message)" }
    }

    $tmp = "$OutFile.tmp"
    if (Test-Path $tmp) { Remove-Item $tmp -Force }
    $utf8 = [System.Text.UTF8Encoding]::new($false)
    $zip = [System.IO.Compression.ZipFile]::Open($tmp, 'Create')
    try {
        foreach ($k in $parts.Keys) {
            $stream = $zip.CreateEntry($k).Open()
            $bytes = ($parts[$k] -is [byte[]]) ? $parts[$k] : $utf8.GetBytes($parts[$k])
            $stream.Write($bytes, 0, $bytes.Length)
            $stream.Dispose()
        }
    } finally { $zip.Dispose() }

    try { Move-Item -LiteralPath $tmp -Destination $OutFile -Force }
    catch {
        Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
        throw "Could not write '$OutFile'. Is it open in Word? Close it and run again. ($($_.Exception.Message))"
    }
}
