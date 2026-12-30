<#
.SYNOPSIS
  Visual Studio (v5.0) - Portable Global Skill Sync Script (Windows)
.DESCRIPTION
  Cleanly mirrors the workspace visual-studio skill into:
    - $env:USERPROFILE\.gemini\config\skills\visual-studio  (Google Antigravity)
    - $env:USERPROFILE\.copilot\skills\visual-studio        (VS Code / GitHub Copilot)
    - $env:USERPROFILE\.agents\skills\visual-studio         (VS Code / Cross-Agent standard)
  Excludes .git, node_modules, __pycache__, and temp files.
  With -InstallDeps (or automatically if node_modules\pptxgenjs is missing in a mirror),
  installs production Node dependencies via `npm ci --omit=dev` so build-deck.mjs works
  immediately from any global mirror on a fresh machine.
#>
param(
  [switch]$InstallDeps
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$src = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$srcNorm = [System.IO.Path]::GetFullPath($src).TrimEnd('\')
$targets = @(
  (Join-Path $env:USERPROFILE ".gemini\config\skills\visual-studio"),
  (Join-Path $env:USERPROFILE ".copilot\skills\visual-studio"),
  (Join-Path $env:USERPROFILE ".agents\skills\visual-studio")
)

Write-Output "Synced Visual Studio skill cleanly:"
Write-Output "  Source : $src"

foreach ($dest in $targets) {
  $destNorm = [System.IO.Path]::GetFullPath($dest).TrimEnd('\')
  if ($srcNorm -ieq $destNorm) {
    Write-Output "  Target : $dest (source directory — skipped self-mirror)"
    continue
  }
  $destRoot = Split-Path -Parent $dest
  New-Item -ItemType Directory -Force -Path $destRoot | Out-Null
  robocopy $src $dest /MIR /XD .git node_modules __pycache__ .pytest_cache /XF *.pyc *.tmp Thumbs.db .DS_Store /NFL /NDL /NJH /NJS /NC /NS | Out-Null
  if ($LASTEXITCODE -ge 8) {
    throw "robocopy failed for $dest with exit code $LASTEXITCODE"
  }

  $pptxgenPkg = Join-Path $dest "node_modules\pptxgenjs\package.json"
  if ($InstallDeps -or -not (Test-Path -LiteralPath $pptxgenPkg)) {
    Write-Output "  Installing Node runtime deps in $dest ..."
    Push-Location -LiteralPath $dest
    try {
      npm ci --omit=dev --no-audit --no-fund | Out-Null
      if ($LASTEXITCODE -ne 0) {
        throw "npm ci failed in $dest with exit code $LASTEXITCODE"
      }
    } finally {
      Pop-Location
    }
  }
  Write-Output "  Target : $dest (pptxgenjs ready)"
}

exit 0
