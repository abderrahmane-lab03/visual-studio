# Visual Studio (`visual-studio`) — Production Engineering Presentation System (v4.1)

**Visual Studio** is a production-grade Google Antigravity & VS Code Agent skill for Windows that transforms engineering reports, technical PDFs, CAD/FEA/Simulink outputs, scientific datasets, and calculations into polished, **editable 16:9 PowerPoint (`.pptx`)** presentations with domain-tailored light visual identity, storytelling rhythm choreography (`rhythm_map` + `[CLIC N]` cues), zero-repair OOXML validation, native PowerPoint COM Morph (`!!name`) transitions, zero-codec looping scientific GIFs, hidden jury Q&A annexes (`show="0"` + solid-fill jump buttons), 9-domain vector diagrams, scientific verification, and manual click-only `ByCategory` chart animations.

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

### Multi-IDE Global Sync (Antigravity + VS Code Copilot + VS Code Agents)
Run the included sync script to mirror `visual-studio` cleanly (excluding `.git/`, `node_modules/`, `__pycache__/`) into all three portable Windows locations:
- `$env:USERPROFILE\.gemini\config\skills\visual-studio\` *(Google Antigravity)*
- `$env:USERPROFILE\.copilot\skills\visual-studio\` *(VS Code / GitHub Copilot)*
- `$env:USERPROFILE\.agents\skills\visual-studio\` *(VS Code / Agents)*

```powershell
powershell -ExecutionPolicy Bypass -File scripts/sync-skill.ps1
```

---

## 2. Full End-to-End CLI Pipeline

```powershell
# 0. Extract authentic high-res photos/figures from source PDFs
python scripts/extract-pdf-assets.py --pdf "<source.pdf>" --out examples/my-study/assets/extracted

# 1. Generate a fresh project-design-brief.json BEFORE authoring deck.json (avoiding prior theme)
node scripts/plan-deck.mjs --project-id my-study --title "My Engineering Study" --domain pumping --mode industrial-energy-audit --avoid-theme keynote-light --out examples/my-study/project-design-brief.json

# 2. Generate project-isolated engineering vector SVG diagrams (never overwriting shared assets/diagrams)
python scripts/generate-diagrams.py --all --out examples/my-study/diagrams --brief examples/my-study/project-design-brief.json

# 3. Render equations, publication-grade Matplotlib figures & optional zero-codec looping scientific GIFs
python scripts/render-equations.py --spec examples/my-study/equations.json --out examples/my-study/equations --brief examples/my-study/project-design-brief.json
python scripts/generate-figures.py --out examples/my-study/figures --brief examples/my-study/project-design-brief.json
python scripts/generate-sim-gif.py --mode cp_pitch_sweep --out examples/my-study/assets/gifs --brief examples/my-study/project-design-brief.json

# 4. Run independent scientific recalculation & provenance verification
python scripts/verify-science.py --project examples/my-study

# 5. Build editable PowerPoint (.pptx) & inject smart restrained native PowerPoint animations (bar-by-bar charts!)
node scripts/build-deck.mjs --deck examples/my-study/deck.json --brief examples/my-study/project-design-brief.json --out examples/my-study/My-Study.pptx
powershell -ExecutionPolicy Bypass -File scripts/apply-animations.ps1 -PptxPath examples/my-study/My-Study.pptx

# 6. Generate presenter rehearsal guide & engineering jury Q&A
python scripts/generate-rehearsal.py --deck examples/my-study/deck.json --provenance examples/my-study/provenance.json --out examples/my-study/rehearsal-guide.md --target-min 15

# 7. Run automated Node + Python unit tests & full QA + auto-discovered anti-clone audit
npm test
python scripts/audit-pptx.py examples/my-study/My-Study.pptx --spec examples/my-study/deck.json --brief examples/my-study/project-design-brief.json --provenance examples/my-study/provenance.json --compare-dir examples

# 8. Export PDF, per-slide PNGs, and contact sheet via PowerPoint COM
powershell -ExecutionPolicy Bypass -File scripts/render-preview.ps1 -PptxPath examples/my-study/My-Study.pptx -OutDir examples/my-study/renders
```

---

## 3. Antigravity Invocation Examples
- **French Academic Defense (`academic-defense`):**
  > *"/visual-studio Convert `C:\path\to\rapport.pdf` into a French academic defense `.pptx` with a fresh `project-design-brief.json`, Python verification, 20-minute `rehearsal-guide.md`, manual click-only animations, and PowerPoint visual QA."*
- **Engineering Design Review (`design-review`):**
  > *"/visual-studio Build a `design-review` `.pptx` from our CAD/FEA files and MoS tables, reserving `imageSlot` boxes for high-res SolidWorks captures, with full anti-generic and layout-similarity QA."*
- **Industrial Energy Audit (`industrial-energy-audit`):**
  > *"/visual-studio Create an `industrial-energy-audit` `.pptx` from `pump-data.csv` with Matplotlib H(Q) loss curves, ROI comparison, and automated verification."*

---

## 4. Attribution
The v4.1 Zero-Repair OOXML validator, native `!!` Morph transition workflow, zero-codec looping scientific GIF pipeline, and hidden `show="0"` jury Q&A annex / solid-fill jump-button patterns were inspired by the MIT-licensed [`yassirHam/powerpoint-skill`](https://github.com/yassirHam/powerpoint-skill) project and natively engineered for Visual Studio's light-canvas scientific workflow.
