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
Set-Location -LiteralPath "C:\Users\hakuna\Desktop\SKILLS\visual-studio"
npm install --no-audit --no-fund
pip install -r requirements.txt
```

### Global Antigravity Registration (All Workspaces)
`visual-studio` is also synced to `C:\Users\hakuna\.gemini\config\skills\visual-studio\` so Antigravity discovers `/visual-studio` automatically in any project.

---

## 2. Full End-to-End CLI Pipeline

```powershell
# 1. Generate a fresh project-design-brief.json (2-concept evaluation + domain direction)
node scripts/plan-deck.mjs --deck examples/nrel-5mw-dfig/deck.json --out examples/nrel-5mw-dfig/project-design-brief.json

# 2. Generate all 9 modular engineering vector SVG diagrams
python scripts/generate-diagrams.py --outdir assets/diagrams

# 3. Render LaTeX/mathtext equations & publication-grade Matplotlib figures
python scripts/render-equations.py --config examples/nrel-5mw-dfig/equations.json --outdir examples/nrel-5mw-dfig/equations
python scripts/generate-figures.py --outdir examples/nrel-5mw-dfig/figures

# 4. Run independent scientific recalculation & provenance verification
python scripts/verify-science.py --provenance examples/nrel-5mw-dfig/provenance.json --summary examples/nrel-5mw-dfig/figures/verification-summary.json

# 5. Build editable PowerPoint (.pptx) & inject manual click-only native PowerPoint animations
node scripts/build-deck.mjs examples/nrel-5mw-dfig/deck.json examples/nrel-5mw-dfig/NREL-5MW-DFIG-Demo.pptx
powershell -ExecutionPolicy Bypass -File scripts/apply-animations.ps1 -PptxPath examples/nrel-5mw-dfig/NREL-5MW-DFIG-Demo.pptx

# 6. Generate 20-minute presenter rehearsal guide & engineering jury Q&A
python scripts/generate-rehearsal.py --deck examples/nrel-5mw-dfig/deck.json --provenance examples/nrel-5mw-dfig/provenance.json --out examples/nrel-5mw-dfig/rehearsal-guide.md --target-min 20

# 7. Run automated Node + Python unit tests & full QA + layout-similarity audit
npm test
python scripts/audit-pptx.py examples/nrel-5mw-dfig/NREL-5MW-DFIG-Demo.pptx --spec examples/nrel-5mw-dfig/deck.json --provenance examples/nrel-5mw-dfig/provenance.json

# 8. Export PDF, per-slide PNGs, and contact sheet via PowerPoint COM
powershell -ExecutionPolicy Bypass -File scripts/render-preview.ps1 -PptxPath examples/nrel-5mw-dfig/NREL-5MW-DFIG-Demo.pptx -OutDir examples/nrel-5mw-dfig/renders
```

---

## 3. Antigravity Invocation Examples
- **French Academic Defense (`academic-defense`):**
  > *"/visual-studio Convert `C:\path\to\rapport.pdf` into a French academic defense `.pptx` with a fresh `project-design-brief.json`, Python verification, 20-minute `rehearsal-guide.md`, manual click-only animations, and PowerPoint visual QA."*
- **Engineering Design Review (`design-review`):**
  > *"/visual-studio Build a `design-review` `.pptx` from our CAD/FEA files and MoS tables, reserving `imageSlot` boxes for high-res SolidWorks captures, with full anti-generic and layout-similarity QA."*
- **Industrial Energy Audit (`industrial-energy-audit`):**
  > *"/visual-studio Create an `industrial-energy-audit` `.pptx` from `pump-data.csv` with Matplotlib H(Q) loss curves, ROI comparison, and automated verification."*
