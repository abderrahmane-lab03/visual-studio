<#
.SYNOPSIS
  Visual Studio (v5.0) - Smart Restrained PowerPoint Animation Engine (Manual Click Only & Invisible Morph)
.DESCRIPTION
  Applies Morph (0.75 s) on consecutive slides sharing paired !! objects (or explicit transition: "morph")
  and subtle Fade transitions elsewhere (AdvanceOnClick = true, AdvanceOnTime = false).
  Enforces strict click economy:
    - Slide 1 (Cover), Slide 2 (Plan), Thank-You, Hidden Q&A Annexes, and pure text/KPI slides: 0 clicks.
    - Morph-arriving slides: 0 to 2 internal clicks max (never static text-box appearances; reserved strictly
      for ByCategory/BySeries native charts, Wipe Right temporal curves/flows, or 1 final synthesis banner).
    - Native editable PowerPoint charts: animated bar-by-bar (ByCategory, Wipe upward) on click.
    - Complex Matplotlib plots / schematics: clean left-to-right Wipe Right click.
#>
param(
  [Parameter(Mandatory = $true)]
  [string]$PptxPath,

  [string]$DeckPath = "",
  [double]$TransitionSec = 0.45,
  [double]$MorphSec = 0.75,
  [double]$EffectSec = 0.35
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$absPptx = (Resolve-Path -LiteralPath $PptxPath).Path
if (-not $DeckPath) {
  $candidateDeck = Join-Path (Split-Path -Parent $absPptx) "deck.json"
  if (Test-Path -LiteralPath $candidateDeck) { $DeckPath = $candidateDeck }
}
$deckSlides = @()
if ($DeckPath -and (Test-Path -LiteralPath $DeckPath)) {
  $deckObj = Get-Content -LiteralPath $DeckPath -Raw -Encoding UTF8 | ConvertFrom-Json
  if ($deckObj.slides) { $deckSlides = @($deckObj.slides) }
}

$pptExe = (Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\powerpnt.exe" -ErrorAction SilentlyContinue).'(default)'
if (-not ($pptExe -and (Test-Path $pptExe))) {
  throw "Microsoft PowerPoint is required for native COM animation injection."
}

$ppEffectFadeSmoothly = 3849
$ppEffectPushLeft = 3844
$ppEffectMorphByObject = 3954
$msoAnimEffectFade = 10
$msoAnimEffectWipe = 22
$msoAnimDirectionUp = 1
$msoAnimDirectionLeft = 4
$msoAnimTriggerOnPageClick = 1
$msoAnimTriggerWithPrevious = 2
$msoPicture = 13

$ppt = $null
$pres = $null
$wasRunning = @(Get-Process -Name POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
$animatedSlides = 0
$totalClicks = 0
$morphApplied = 0
$hiddenApplied = 0

try {
  $ppt = New-Object -ComObject PowerPoint.Application
  $pres = $ppt.Presentations.Open($absPptx, $false, $false, $false)

  $slideCount = $pres.Slides.Count
  $prevMorphNames = @()
  for ($sIdx = 1; $sIdx -le $slideCount; $sIdx++) {
    $slide = $pres.Slides.Item($sIdx)
    $metaSlide = if ($sIdx -le $deckSlides.Count) { $deckSlides[$sIdx - 1] } else { $null }
    $curMorphNames = @()
    foreach ($shNameObj in $slide.Shapes) {
      if ($shNameObj.Name -and $shNameObj.Name.StartsWith("!!")) {
        $curMorphNames += $shNameObj.Name
      }
    }
    $hasPairedMorph = $false
    foreach ($mn in $curMorphNames) {
      if ($prevMorphNames -contains $mn) {
        $hasPairedMorph = $true
        break
      }
    }
    $reqTrans = if ($metaSlide -and $metaSlide.transition) {
      [string]$metaSlide.transition
    } elseif ($sIdx -gt 1 -and $hasPairedMorph) {
      "morph"
    } else {
      "fade"
    }
    $isMorphSlide = ($sIdx -gt 1 -and $reqTrans -eq "morph")
    $isHidden = if ($metaSlide -and $metaSlide.hidden -eq $true) { $true } else { $false }
    $prevMorphNames = $curMorphNames

    # Manual-only slide advancement (ZERO auto-advance timers)
    $slide.SlideShowTransition.AdvanceOnClick = $true
    $slide.SlideShowTransition.AdvanceOnTime = $false
    $slide.SlideShowTransition.Hidden = if ($isHidden) { -1 } else { 0 }
    if ($isHidden) { $hiddenApplied++ }

    if ($sIdx -gt 1) {
      if ($reqTrans -eq "morph") {
        try {
          $slide.SlideShowTransition.EntryEffect = $ppEffectMorphByObject
          $slide.SlideShowTransition.Duration = [single]$MorphSec
          $morphApplied++
        } catch {
          Write-Output ("Slide {0:D2}: Morph COM not supported, falling back to Fade" -f $sIdx)
          $slide.SlideShowTransition.EntryEffect = $ppEffectFadeSmoothly
          $slide.SlideShowTransition.Duration = [single]$TransitionSec
        }
      } elseif ($reqTrans -eq "push-left") {
        $slide.SlideShowTransition.EntryEffect = $ppEffectPushLeft
        $slide.SlideShowTransition.Duration = [single]$TransitionSec
      } else {
        $slide.SlideShowTransition.EntryEffect = $ppEffectFadeSmoothly
        $slide.SlideShowTransition.Duration = [single]$TransitionSec
      }
    }

    # Clear existing animations for idempotency
    $seq = $slide.TimeLine.MainSequence
    while ($seq.Count -gt 0) {
      $seq.Item(1).Delete()
    }

    # Never animate Slide 1 (Cover), Slide 2 (Plan/Overview), Thank-You slide, or Hidden Q&A Annexes -- show cleanly immediately
    $isThankYou = if ($metaSlide -and ($metaSlide.pattern -eq "18-thank-you" -or $metaSlide.unnumbered -eq $true)) { $true } else { $false }
    if ($sIdx -le 2 -or $isHidden -or $isThankYou) {
      $tag = if ($isHidden) { "hidden Q&A annex (show=0)" } elseif ($isThankYou) { "thank-you closing slide (unnumbered)" } else { "clean immediate display" }
      Write-Output ("Slide {0:D2}: 0 clicks ({1})" -f $sIdx, $tag)
      continue
    }

    # Categorize high-value body objects (skip header < 105 pt and footer > 498 pt, and skip !! Morph objects)
    # v5.1: First detect explicit progressive reveal groups tagged @click1_*, @click2_*, @click3_*
    $clickGroups = @{}
    $charts = @()
    $plots = @()
    $tables = @()
    foreach ($sh in $slide.Shapes) {
      if ($sh.Name -and $sh.Name.StartsWith("!!")) { continue }
      if ($sh.Name -and $sh.Name -match '^@click([1-3])_') {
        $gNum = [int]$Matches[1]
        if (-not $clickGroups.ContainsKey($gNum)) { $clickGroups[$gNum] = @() }
        $clickGroups[$gNum] += $sh
        continue
      }
      $top = [double]$sh.Top
      if ($top -lt 105.0 -or $top -gt 498.0) { continue }
      if ($sh.HasChart -eq -1) {
        $charts += $sh
      } elseif ($sh.HasTable -eq -1) {
        $tables += $sh
      } elseif ($sh.Type -eq $msoPicture -and [double]$sh.Width -gt 240.0) {
        $plots += $sh
      }
    }

    $slideClicks = 0
    # Strict click economy on Morph slides: 0 to 3 internal clicks max (2 default for auto-media, up to 3 for explicit @clickN_)
    $maxBeats = if ($isMorphSlide) { 2 } else { 4 }

    if ($clickGroups.Count -gt 0) {
      # Strategy 0 (v5.1): Explicit grouped progressive reveal (@click1_*, @click2_*, @click3_*)
      $groupLimit = if ($isMorphSlide) { 3 } else { 4 }
      foreach ($gKey in ($clickGroups.Keys | Sort-Object)) {
        if ($slideClicks -ge $groupLimit) { break }
        $firstInGroup = $true
        foreach ($gSh in $clickGroups[$gKey]) {
          $trig = if ($firstInGroup) { $msoAnimTriggerOnPageClick } else { $msoAnimTriggerWithPrevious }
          $eff = $seq.AddEffect($gSh, $msoAnimEffectFade, 0, $trig)
          $eff.Timing.TriggerDelayTime = [single]0
          $eff.Timing.Duration = [single]$EffectSec
          $firstInGroup = $false
        }
        $slideClicks++
        $totalClicks++
      }
    } elseif ($charts.Count -gt 0) {
      # Strategy A: Native PowerPoint charts -> animate bar-by-bar (ByCategory) on click, then table (if any) in 1 click
      foreach ($ch in ($charts | Sort-Object -Property Left)) {
        if ($slideClicks -ge $maxBeats) { break }
        $eff = $seq.AddEffect($ch, $msoAnimEffectWipe, 0, $msoAnimTriggerOnPageClick)
        $eff.EffectParameters.Direction = $msoAnimDirectionUp
        $eff.Timing.TriggerDelayTime = [single]0
        $eff.Timing.Duration = [single]0.45
        $slideClicks++
        $totalClicks++
      }
      foreach ($tb in $tables) {
        if ($slideClicks -ge $maxBeats) { break }
        $eff = $seq.AddEffect($tb, $msoAnimEffectFade, 0, $msoAnimTriggerOnPageClick)
        $eff.Timing.TriggerDelayTime = [single]0
        $eff.Timing.Duration = [single]$EffectSec
        $slideClicks++
        $totalClicks++
      }
    } elseif ($plots.Count -gt 0) {
      # Strategy B: Complex Matplotlib plot/curve -> clean left-to-right Wipe Right click on the plot only (text stays readable)
      foreach ($pl in ($plots | Sort-Object -Property Left)) {
        if ($slideClicks -ge $maxBeats) { break }
        $eff = $seq.AddEffect($pl, $msoAnimEffectWipe, 0, $msoAnimTriggerOnPageClick)
        $eff.EffectParameters.Direction = $msoAnimDirectionLeft
        $eff.Timing.TriggerDelayTime = [single]0
        $eff.Timing.Duration = [single]0.55
        $slideClicks++
        $totalClicks++
      }
    } else {
      # Strategy C: Pure text / KPI / diagram / editorial slides -> 0 unnecessary clicks!
      Write-Output ("Slide {0:D2}: 0 clicks (clean immediate display - no text micro-animation)" -f $sIdx)
      continue
    }

    if ($slideClicks -gt 0) {
      $animatedSlides++
      $modeTag = if ($isMorphSlide) { "Morph slide, max 2" } else { "charts/plots/tables only" }
      Write-Output ("Slide {0:D2}: {1} purposeful click beat(s) ({2})" -f $sIdx, $slideClicks, $modeTag)
    }
  }

  $pres.Save()
  Write-Output "Saved smart restrained PowerPoint animations ($animatedSlides animated slides, $totalClicks base beats, $morphApplied morph, $hiddenApplied hidden) -> $absPptx"
}
finally {
  if ($pres) { $pres.Close(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres) | Out-Null }
  if ($ppt) {
    # v5.0 safety guard: NEVER quit PowerPoint if the user already had it open
    if (-not $wasRunning) { $ppt.Quit() }
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
  }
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
    for name in zin.namelist():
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

    timing = root.find(f"{{{P_NS}}}timing")
    if timing is None:
        continue
    bld_lst = timing.find(f"{{{P_NS}}}bldLst")
    if bld_lst is None:
        bld_lst = etree.SubElement(timing, f"{{{P_NS}}}bldLst")

    id_box = [max([int(el.get("id", "0")) for el in timing.xpath(".//p:cTn[@id]", namespaces=NS)] + [100])]

    def renumber_ids(node):
        for ctn in node.xpath(".//p:cTn[@id]", namespaces=NS):
            id_box[0] += 1
            ctn.set("id", str(id_box[0]))

    main_seq_ch = timing.xpath(".//p:seq/p:cTn[@nodeType='mainSeq']/p:childTnLst", namespaces=NS)
    if not main_seq_ch:
        continue
    main_list = main_seq_ch[0]

    for spid, cat_count in chart_spids.items():
        target_par = None
        for par in list(main_list):
            if par.xpath(f".//p:spTgt[@spid='{spid}']", namespaces=NS):
                target_par = par
                break
        if target_par is None:
            continue

        idx_in_parent = list(main_list).index(target_par)
        main_list.remove(target_par)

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
