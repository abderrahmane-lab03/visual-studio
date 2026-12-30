<#
.SYNOPSIS
  Visual Studio (v5.0) — Windows PPTX -> PDF -> Per-Slide PNGs + Contact Sheet Renderer
.DESCRIPTION
  Uses Microsoft PowerPoint COM automation when installed (100% native Windows fidelity),
  falling back to LibreOffice (soffice) + PyMuPDF if PowerPoint is unavailable.
#>
param(
  [Parameter(Mandatory = $true)]
  [string]$PptxPath,

  [Parameter(Mandatory = $true)]
  [string]$OutDir,

  [int]$WidthPx = 1920
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$absPptx = (Resolve-Path -LiteralPath $PptxPath).Path
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$absOut = (Resolve-Path -LiteralPath $OutDir).Path
$baseName = [System.IO.Path]::GetFileNameWithoutExtension($absPptx)
$pdfPath = Join-Path $absOut "$baseName.pdf"

$rendererUsed = "none"

# Strategy 1: Microsoft PowerPoint COM automation
$pptExe = (Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\powerpnt.exe" -ErrorAction SilentlyContinue).'(default)'
if ($pptExe -and (Test-Path $pptExe)) {
  Write-Output "Rendering via Microsoft PowerPoint COM: $pptExe"
  $ppt = $null
  $pres = $null
  $wasRunning = @(Get-Process -Name POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
  try {
    $ppt = New-Object -ComObject PowerPoint.Application
    # Open read-only, untitled=false, withWindow=false
    $pres = $ppt.Presentations.Open($absPptx, $true, $false, $false)
    # 32 = ppSaveAsPDF
    $pres.SaveAs($pdfPath, 32)
    $rendererUsed = "Microsoft PowerPoint COM"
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
}
else {
  # Strategy 2: LibreOffice soffice fallback
  $soffice = Get-Command soffice -ErrorAction SilentlyContinue
  if (-not $soffice) {
    foreach ($p in @("C:\Program Files\LibreOffice\program\soffice.exe", "C:\Program Files (x86)\LibreOffice\program\soffice.exe")) {
      if (Test-Path $p) { $soffice = @{ Source = $p }; break }
    }
  }
  if (-not $soffice) {
    throw "Neither Microsoft PowerPoint nor LibreOffice soffice was found on this machine."
  }
  Write-Output "Rendering via LibreOffice: $($soffice.Source)"
  & $soffice.Source --headless --convert-to pdf --outdir $absOut $absPptx
  $rendererUsed = "LibreOffice"
}

if (-not (Test-Path -LiteralPath $pdfPath)) {
  throw "Expected PDF was not generated at: $pdfPath"
}

# Rasterize PDF pages to high-res PNGs + build 2-column contact sheet using PyMuPDF + Pillow
@'
import sys, math
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw

pdf_path = Path(sys.argv[1])
out_dir = Path(sys.argv[2])
target_w = int(sys.argv[3])

doc = pymupdf.open(str(pdf_path))
png_paths = []
for i, page in enumerate(doc, 1):
    scale = target_w / page.rect.width
    mat = pymupdf.Matrix(scale, scale)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    p = out_dir / f"slide-{i:02d}.png"
    pix.save(str(p))
    png_paths.append(p)

# Build contact sheet (2 columns)
cols = 2
rows = math.ceil(len(png_paths) / cols)
thumb_w, thumb_h = 800, 450
pad = 24
sheet = Image.new("RGB", (cols * thumb_w + (cols + 1) * pad, rows * thumb_h + (rows + 1) * pad), (245, 245, 247))
draw = ImageDraw.Draw(sheet)

for idx, p in enumerate(png_paths):
    r, c = divmod(idx, cols)
    im = Image.open(p).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
    x = pad + c * (thumb_w + pad)
    y = pad + r * (thumb_h + pad)
    sheet.paste(im, (x, y))
    draw.rectangle([x, y, x + thumb_w, y + thumb_h], outline=(210, 210, 215), width=2)

contact_path = out_dir / "contact-sheet.png"
sheet.save(str(contact_path))
print(f"Rendered {len(png_paths)} slide PNGs + {contact_path.name}")
'@ | python - $pdfPath $absOut $WidthPx

Write-Output "Renderer used: $rendererUsed"
Write-Output "PDF: $pdfPath"
