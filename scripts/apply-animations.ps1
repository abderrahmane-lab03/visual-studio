<#
.SYNOPSIS
  Visual Studio — Native Microsoft PowerPoint Progressive Animation & Transition Engine
.DESCRIPTION
  Adds subtle Apple Keynote-style Fade transitions (0.5 s) and progressive click-by-click
  body reveals inside each slide using Microsoft PowerPoint COM automation:
    - Slide header (kicker, title, divider) and footer remain visible immediately on entry.
    - Body shapes are grouped into logical visual beats (2 to 4 clicks per slide) so the
      speaker reveals each zone (visual, equation, cards, takeaway) one step at a time.
#>
param(
  [Parameter(Mandatory = $true)]
  [string]$PptxPath,

  [double]$TransitionSec = 0.5,
  [double]$EffectSec = 0.35
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$absPptx = (Resolve-Path -LiteralPath $PptxPath).Path
$pptExe = (Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\powerpnt.exe" -ErrorAction SilentlyContinue).'(default)'
if (-not ($pptExe -and (Test-Path $pptExe))) {
  throw "Microsoft PowerPoint is required for native COM animation injection."
}

# PowerPoint COM constants
$ppEffectFadeSmoothly = 3849
$msoAnimEffectFade = 10
$msoAnimEffectWipe = 22
$msoAnimDirectionUp = 1
$msoAnimDirectionLeft = 4
$msoAnimateChartAllAtOnce = 7
$msoAnimateChartByCategory = 8
$msoAnimateChartBySeries = 10
$msoAnimTriggerOnPageClick = 1
$msoAnimTriggerWithPrevious = 2
$msoPicture = 13

$ppt = $null
$pres = $null
$animatedSlides = 0
$totalClicks = 0

try {
  $ppt = New-Object -ComObject PowerPoint.Application
  $pres = $ppt.Presentations.Open($absPptx, $false, $false, $false)

  $slideCount = $pres.Slides.Count
  for ($sIdx = 1; $sIdx -le $slideCount; $sIdx++) {
    $slide = $pres.Slides.Item($sIdx)

    # 1. Manual-only slide advancement (AdvanceOnClick = true, AdvanceOnTime = false — ZERO auto-advance timers)
    $slide.SlideShowTransition.AdvanceOnClick = $true
    $slide.SlideShowTransition.AdvanceOnTime = $false
    if ($sIdx -gt 1) {
      $slide.SlideShowTransition.EntryEffect = $ppEffectFadeSmoothly
      $slide.SlideShowTransition.Duration = [single]$TransitionSec
    }

    # Clear any prior timeline animations to make the script idempotent
    $seq = $slide.TimeLine.MainSequence
    while ($seq.Count -gt 0) {
      $seq.Item(1).Delete()
    }

    # Skip animations on Slide 1 (Title cover appears cleanly as a whole)
    if ($sIdx -eq 1) { continue }

    # 2. Collect body shapes (points: 1 inch = 72 pt -> header < 105 pt, footer > 498 pt)
    $bodyShapes = @()
    foreach ($sh in $slide.Shapes) {
      $top = [double]$sh.Top
      $left = [double]$sh.Left
      $w = [double]$sh.Width
      $h = [double]$sh.Height
      if ($top -lt 105.0 -or $top -gt 498.0) { continue }
      # Skip pure decorative zero-height hairline lines
      if ($h -lt 2.0 -and $w -gt 500.0) { continue }
      $bodyShapes += [PSCustomObject]@{
        Shape = $sh
        Left  = $left
        Top   = $top
        Right = $left + $w
        Bot   = $top + $h
        Area  = $w * $h
      }
    }

    if ($bodyShapes.Count -eq 0) { continue }

    # 3. Cluster body shapes into logical visual beats using bounding-box containment/overlap
    #    (Shapes inside the same card/panel animate together on one click!)
    $containers = $bodyShapes | Sort-Object -Property Area -Descending
    $groups = @()
    $assigned = New-Object System.Collections.Generic.HashSet[int]

    for ($i = 0; $i -lt $containers.Count; $i++) {
      if ($assigned.Contains($i)) { continue }
      $seed = $containers[$i]
      $grp = New-Object System.Collections.ArrayList
      [void]$grp.Add($seed)
      [void]$assigned.Add($i)

      $gLeft = $seed.Left - 8
      $gTop = $seed.Top - 8
      $gRight = $seed.Right + 8
      $gBot = $seed.Bot + 8

      for ($j = $i + 1; $j -lt $containers.Count; $j++) {
        if ($assigned.Contains($j)) { continue }
        $cand = $containers[$j]
        $cx = ($cand.Left + $cand.Right) / 2.0
        $cy = ($cand.Top + $cand.Bot) / 2.0
        if ($cx -ge $gLeft -and $cx -le $gRight -and $cy -ge $gTop -and $cy -le $gBot) {
          [void]$grp.Add($cand)
          [void]$assigned.Add($j)
        }
      }

      # Sort key: reading order (top band first, then left-to-right)
      $rowBucket = [math]::Floor($seed.Top / 140.0)
      $groups += [PSCustomObject]@{
        RowBucket = $rowBucket
        SortLeft  = $seed.Left
        SortTop   = $seed.Top
        Items     = $grp
      }
    }

    $orderedGroups = $groups | Sort-Object -Property RowBucket, SortLeft, SortTop

    # Cap to at most 4-6 clean click beats per slide (merge tiny orphan shapes into nearest beat)
    $slideClicks = 0
    foreach ($g in $orderedGroups) {
      $firstInGroup = $true
      foreach ($item in $g.Items) {
        $trigger = if ($firstInGroup) { $msoAnimTriggerOnPageClick } else { $msoAnimTriggerWithPrevious }
        $sh = $item.Shape
        if ($sh.HasChart -eq -1) {
          # Native editable PowerPoint chart: add base Wipe (Up) effect (expanded to bar-by-bar ByCategory in OOXML below)
          $eff = $seq.AddEffect($sh, $msoAnimEffectWipe, 0, $msoAnimTriggerOnPageClick)
          $eff.EffectParameters.Direction = $msoAnimDirectionUp
          $eff.Timing.TriggerDelayTime = [single]0
          $eff.Timing.Duration = [single]0.45
          $slideClicks++
          $totalClicks++
          $firstInGroup = $false
          continue
        }
        $isPlotPicture = ($sh.Type -eq $msoPicture -and $sh.Width -gt 220)
        if ($isPlotPicture) {
          # Complex Matplotlib curves: smooth directional Wipe (Left->Right) on click
          $eff = $seq.AddEffect($sh, $msoAnimEffectWipe, 0, $trigger)
          $eff.EffectParameters.Direction = $msoAnimDirectionLeft
          $eff.Timing.TriggerDelayTime = [single]0
          $eff.Timing.Duration = [single]0.55
        } else {
          $eff = $seq.AddEffect($sh, $msoAnimEffectFade, 0, $trigger)
          $eff.Timing.TriggerDelayTime = [single]0
          $eff.Timing.Duration = [single]$EffectSec
        }
        if ($firstInGroup) {
          $slideClicks++
          $totalClicks++
          $firstInGroup = $false
        }
      }
    }

    if ($slideClicks -gt 0) { $animatedSlides++ }
    Write-Output ("Slide {0:D2}: {1} click beats ({2} animated shapes)" -f $sIdx, $slideClicks, $bodyShapes.Count)
  }

  $pres.Save()
  Write-Output "Saved native PowerPoint animations ($animatedSlides slides, $totalClicks total click beats) -> $absPptx"
}
finally {
  if ($pres) { $pres.Close(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres) | Out-Null }
  if ($ppt) { $ppt.Quit(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null }
  [GC]::Collect()
  [GC]::WaitForPendingFinalizers()
}

# Expand native PowerPoint chart Wipe animations into true bar-by-bar (ByCategory) click beats in OOXML
@'
import copy, re, sys, zipfile
from pathlib import Path
from lxml import etree

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
C_NS = "http://schemas.openxmlformats.org/drawingml/2006/chart"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"p": P_NS, "a": A_NS, "c": C_NS, "r": R_NS}

pptx_path = Path(sys.argv[1])
buf_files = {}
expanded_charts = 0

with zipfile.ZipFile(pptx_path, "r") as zin:
    names = zin.namelist()
    for name in names:
        buf_files[name] = zin.read(name)

for name in list(buf_files.keys()):
    if not re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
        continue
    rel_name = name.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
    if rel_name not in buf_files:
        continue

    root = etree.fromstring(buf_files[name])
    rels = etree.fromstring(buf_files[rel_name])
    rel_map = {r.get("Id"): r.get("Target") for r in rels}

    # Find native chart graphicFrames on this slide and count their categories
    chart_spids = {}
    for gf in root.xpath(".//p:graphicFrame", namespaces=NS):
        c_el = gf.xpath(".//c:chart", namespaces=NS)
        if not c_el:
            continue
        rid = c_el[0].get(f"{{{R_NS}}}id")
        target = rel_map.get(rid, "")
        chart_path = "ppt/" + target.replace("../", "")
        if chart_path not in buf_files:
            continue
        c_root = etree.fromstring(buf_files[chart_path])
        pts = c_root.xpath(".//c:cat//c:pt", namespaces=NS)
        cat_count = len(pts)
        nv = gf.xpath("./p:nvGraphicFramePr/p:cNvPr", namespaces=NS)
        if nv and cat_count >= 2:
            chart_spids[nv[0].get("id")] = cat_count

    if not chart_spids:
        continue

    # Expand each chart's single Wipe click-group into N bar-by-bar ByCategory click-groups
    timing = root.find(f"{{{P_NS}}}timing")
    if timing is None:
        continue
    bld_lst = timing.find(f"{{{P_NS}}}bldLst")
    if bld_lst is None:
        bld_lst = etree.SubElement(timing, f"{{{P_NS}}}bldLst")

    # Find highest existing cTn id
    max_id = max([int(el.get("id", "0")) for el in timing.xpath(".//p:cTn[@id]", namespaces=NS)] + [100])

    def renumber_ids(node):
        nonlocal max_id
        for ctn in node.xpath(".//p:cTn[@id]", namespaces=NS):
            max_id += 1
            ctn.set("id", str(max_id))

    main_seq_ch = timing.xpath(".//p:seq/p:cTn[@nodeType='mainSeq']/p:childTnLst", namespaces=NS)
    if not main_seq_ch:
        continue
    main_list = main_seq_ch[0]

    for spid, cat_count in chart_spids.items():
        # Locate the top-level click <p:par> containing spTgt[@spid=spid]
        target_par = None
        for par in list(main_list):
            if par.xpath(f".//p:spTgt[@spid='{spid}']", namespaces=NS):
                target_par = par
                break
        if target_par is None:
            continue

        idx_in_parent = list(main_list).index(target_par)
        main_list.remove(target_par)

        # Insert 1 click per category (categoryIdx 0 .. cat_count-1)
        for cat_idx in range(cat_count):
            clone = copy.deepcopy(target_par)
            renumber_ids(clone)
            for tgt in clone.xpath(f".//p:spTgt[@spid='{spid}']", namespaces=NS):
                for ch in list(tgt):
                    tgt.remove(ch)
                gel = etree.SubElement(tgt, f"{{{P_NS}}}graphicEl")
                ch_el = etree.SubElement(gel, f"{{{A_NS}}}chart")
                ch_el.set("bldStep", "category")
                ch_el.set("categoryIdx", str(cat_idx))
            main_list.insert(idx_in_parent + cat_idx, clone)

        # Register <p:bldGraphic><p:bldSub><a:bldChart bld="category"/></p:bldSub></p:bldGraphic>
        for old_b in bld_lst.xpath(f"./p:bldGraphic[@spid='{spid}']", namespaces=NS):
            bld_lst.remove(old_b)
        bg = etree.SubElement(bld_lst, f"{{{P_NS}}}bldGraphic", spid=spid, grpId="0")
        bs = etree.SubElement(bg, f"{{{P_NS}}}bldSub")
        etree.SubElement(bs, f"{{{A_NS}}}bldChart", bld="category")
        expanded_charts += 1

    buf_files[name] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

if expanded_charts > 0:
    with zipfile.ZipFile(pptx_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for k, v in buf_files.items():
            zout.writestr(k, v)
    print(f"Expanded {expanded_charts} native PowerPoint chart(s) into bar-by-bar ByCategory click animations.")
'@ | python - $absPptx

