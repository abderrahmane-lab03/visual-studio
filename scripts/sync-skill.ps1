<#
.SYNOPSIS
  Visual Studio — Portable Global Skill Sync Script (Windows)
.DESCRIPTION
  Cleanly mirrors the workspace visual-studio skill into
  $env:USERPROFILE\.gemini\config\skills\visual-studio\ excluding .git, __pycache__, and temp files.
#>
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$src = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$destRoot = Join-Path $env:USERPROFILE ".gemini\config\skills"
$dest = Join-Path $destRoot "visual-studio"

New-Item -ItemType Directory -Force -Path $destRoot | Out-Null
# Mirror cleanly excluding .git and Python caches (keeps node_modules runnable)
robocopy $src $dest /MIR /XD .git __pycache__ /XF *.pyc *.tmp Thumbs.db .DS_Store /NFL /NDL /NJH /NJS /NC /NS | Out-Null
if ($LASTEXITCODE -ge 8) {
  throw "robocopy failed with exit code $LASTEXITCODE"
}

Write-Output "Synced Visual Studio skill cleanly:"
Write-Output "  Source : $src"
Write-Output "  Target : $dest"
exit 0
