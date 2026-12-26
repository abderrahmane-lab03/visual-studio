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
$msoAnimDirectionLeft = 4
$msoAnimDirectionUp = 1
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
        $isGraphOrVisual = ($sh.Type -eq $msoPicture -and $sh.Width -gt 220) -or ($sh.HasChart -eq -1)
        if ($isGraphOrVisual) {
          # Graphs & charts draw cleanly with a directional Wipe (Left->Right) on click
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
