# Visual Studio (`visual-studio`) — Production Engineering Presentation System (v2.0)

**Visual Studio** is a production-grade Google Antigravity skill for Windows that transforms engineering reports, technical PDFs, CAD/FEA/Simulink outputs, scientific datasets, and calculations into polished, **editable 16:9 PowerPoint (`.pptx`)** presentations with project-specific visual identity, 9-domain vector diagrams, scientific verification, adaptive modes, manual click-only native animations, and presenter rehearsal coaching.

---

## 1. Windows Setup & Dependencies

### Prerequisites (Verified on Windows)
- **Node.js** `>= 20` (tested on `v26.15.1` / `npm 11.21.3`)
- **Python** `>= 3.11` (tested on `3.13.17`)
- **Renderer & Native Animations:** Microsoft PowerPoint (`POWERPNT.EXE` via COM, verified on `Office16`) or LibreOffice (`soffice`) as rendering fallback.

### Installation
```powershell
Set-Location -LiteralPath "<path-to-workspace>\visual-studio"
npm install --no-audit --no-fund
pip install -r requirements.txt
```

### Portable Global Antigravity Sync (All Workspaces)
Run the included sync script to mirror `visual-studio` cleanly into `$env:USERPROFILE\.gemini\config\skills\visual-studio\`:
```powershell
powershell -ExecutionPolicy Bypass -File scripts/sync-skill.ps1
```

---

## 2. Full End-to-End CLI Pipeline

```powershell
# 1. Generate a fresh project-design-brief.json BEFORE authoring deck.json (avoiding prior theme)
node scripts/plan-deck.mjs --project-id my-study --title "My Engineering Study" --domain pumping --mode industrial-energy-audit --avoid-theme keynote-light --out examples/my-study/project-design-brief.json

# 2. Generate theme-matched engineering vector SVG diagrams
python scripts/generate-diagrams.py --all --out assets/diagrams --brief examples/my-study/project-design-brief.json

# 3. Render equations & publication-grade Matplotlib figures matched to the brief
python scripts/render-equations.py --spec examples/nrel-5mw-dfig/equations.json --out examples/nrel-5mw-dfig/equations --brief examples/nrel-5mw-dfig/project-design-brief.json
python scripts/generate-figures.py --out examples/nrel-5mw-dfig/figures --brief examples/nrel-5mw-dfig/project-design-brief.json

# 4. Run independent scientific recalculation & provenance verification
python scripts/verify-science.py --project examples/nrel-5mw-dfig

# 5. Build editable PowerPoint (.pptx) & inject manual click-only native PowerPoint animations (bar-by-bar charts!)
node scripts/build-deck.mjs --deck examples/y12-pumping-audit/deck.json --brief examples/y12-pumping-audit/project-design-brief.json --out examples/y12-pumping-audit/Y12-Pumping-Audit.pptx
powershell -ExecutionPolicy Bypass -File scripts/apply-animations.ps1 -PptxPath examples/y12-pumping-audit/Y12-Pumping-Audit.pptx

# 6. Generate presenter rehearsal guide & engineering jury Q&A
python scripts/generate-rehearsal.py --deck examples/y12-pumping-audit/deck.json --provenance examples/y12-pumping-audit/provenance.json --out examples/y12-pumping-audit/rehearsal-guide.md --target-min 12

# 7. Run automated Node + Python unit tests & full QA + auto-discovered anti-clone audit
npm test
python scripts/audit-pptx.py examples/y12-pumping-audit/Y12-Pumping-Audit.pptx --spec examples/y12-pumping-audit/deck.json --brief examples/y12-pumping-audit/project-design-brief.json --provenance examples/y12-pumping-audit/provenance.json --compare-dir examples

# 8. Export PDF, per-slide PNGs, and contact sheet via PowerPoint COM
powershell -ExecutionPolicy Bypass -File scripts/render-preview.ps1 -PptxPath examples/y12-pumping-audit/Y12-Pumping-Audit.pptx -OutDir examples/y12-pumping-audit/renders
```

---

## 3. Antigravity Invocation Examples
- **French Academic Defense (`academic-defense`):**
  > *"/visual-studio Convert `C:\path\to\rapport.pdf` into a French academic defense `.pptx` with a fresh `project-design-brief.json`, Python verification, 20-minute `rehearsal-guide.md`, manual click-only animations, and PowerPoint visual QA."*
- **Engineering Design Review (`design-review`):**
  > *"/visual-studio Build a `design-review` `.pptx` from our CAD/FEA files and MoS tables, reserving `imageSlot` boxes for high-res SolidWorks captures, with full anti-generic and layout-similarity QA."*
- **Industrial Energy Audit (`industrial-energy-audit`):**
  > *"/visual-studio Create an `industrial-energy-audit` `.pptx` from `pump-data.csv` with Matplotlib H(Q) loss curves, ROI comparison, and automated verification."*
