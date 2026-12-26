<#
.SYNOPSIS
  Visual Studio - Portable Global Skill Sync Script (Windows)
.DESCRIPTION
  Cleanly mirrors the workspace visual-studio skill into:
    - $env:USERPROFILE\.gemini\config\skills\visual-studio  (Google Antigravity)
    - $env:USERPROFILE\.copilot\skills\visual-studio        (VS Code / GitHub Copilot)
    - $env:USERPROFILE\.agents\skills\visual-studio         (VS Code / Cross-Agent standard)
  Excludes .git, __pycache__, and temp files while keeping node_modules runnable.
#>
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$src = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$targets = @(
  (Join-Path $env:USERPROFILE ".gemini\config\skills\visual-studio"),
  (Join-Path $env:USERPROFILE ".copilot\skills\visual-studio"),
  (Join-Path $env:USERPROFILE ".agents\skills\visual-studio")
)

Write-Output "Synced Visual Studio skill cleanly:"
Write-Output "  Source : $src"

foreach ($dest in $targets) {
  $destRoot = Split-Path -Parent $dest
  New-Item -ItemType Directory -Force -Path $destRoot | Out-Null
  robocopy $src $dest /MIR /XD .git __pycache__ /XF *.pyc *.tmp Thumbs.db .DS_Store /NFL /NDL /NJH /NJS /NC /NS | Out-Null
  if ($LASTEXITCODE -ge 8) {
    throw "robocopy failed for $dest with exit code $LASTEXITCODE"
  }
  Write-Output "  Target : $dest"
}

exit 0
