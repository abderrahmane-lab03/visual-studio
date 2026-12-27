# Visual Studio (`visual-studio`) — Engineering Presentation Skill (v4.1)

![Version](https://img.shields.io/badge/version-v4.1-0071E3?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-1D8348?style=flat-square)
![Compatible](https://img.shields.io/badge/Agent_Skills-Antigravity_%7C_VS_Code_Copilot-0A7E8C?style=flat-square)

**Visual Studio** is an open-source Agent Skill for **Google Antigravity** and **VS Code (GitHub Copilot / Agents)** that transforms engineering reports, technical PDFs, CAD/FEA/Simulink outputs, scientific datasets, and calculations into polished, **editable 16:9 PowerPoint (`.pptx`)** presentations.

Designed around **Apple Keynote visual restraint**, **NASA system clarity**, and **MIT scientific figure standards**—with 100% light projector-ready canvases, zero-repair OOXML validation, native PowerPoint COM Morph (`!!name`), bar-by-bar `ByCategory` native chart animations, zero-codec looping scientific GIFs, hidden jury Q&A annexes (`show="0"`), and independent Python numerical verification.

---

## Visual Showcase (Two Distinct Projects, Zero Template Cloning)

### 1. Academic Engineering Defense — NREL 5 MW DFIG Wind Turbine (`keynote-light`)
![NREL 5 MW DFIG Contact Sheet](./examples/nrel-5mw-dfig/renders/contact-sheet.png)

### 2. Industrial Energy Audit — Y-12 Pumping System Optimization (`industrial-contrast`, warm alabaster)
![Y-12 Pumping Audit Contact Sheet](./examples/y12-pumping-audit/renders/contact-sheet.png)

---

## Key Capabilities

- **Agent as Creative Motor, Skill as Guide:** Every new project starts from a fresh `project-design-brief.json` with a domain-tailored light theme (`templates/themes/`), storytelling `rhythm_map`, and bespoke `custom-slides.mjs` compositions via 12-column `layout-primitives.mjs`.
- **100% Editable PowerPoint:** Native `Cambria Math` equations, centered & highlighted tables, editable diagrams, real extracted PDF photos (`extract-pdf-assets.py`), and native PowerPoint charts animated **bar-by-bar (`ByCategory`) on click**.
- **Zero-Repair OOXML QA (`audit-pptx.py`):** 28 automated checks covering per-slide unique `cNvPr` IDs, dangling `<p:timing>` `spid`s, `.rels` target integrity, `mc:AlternateContent` 3D overlap bounds, `>= 0.85` light-canvas luminance, adaptive visual balance, anti-clone Jaccard similarity, and manual click-only animation hygiene.
- **Native PowerPoint COM Morph (`!!name`) & Hidden Jury Q&A Annexes (`show="0"`):** Verified native `<p159:morph>` transitions and solid-fill bidirectional jump buttons (`addJumpButton`) to hidden backup slides.
- **Zero-Codec Looping Scientific GIFs (`generate-sim-gif.py`):** Analytical Matplotlib + Pillow looping animations (`cp_pitch_sweep`, `pump_affinity_shift`) that play natively in PowerPoint without video codecs.
- **Presenter Rehearsal Assistant (`generate-rehearsal.py`):** Generates `rehearsal-guide.md` with per-slide speaking scripts, `[CLIC N]` animation cues, timing budgets, and engineering jury Q&A.

---

## Quick Start (Windows)

### Prerequisites
- **Node.js** `>= 20` & **Python** `>= 3.11`
- **Microsoft PowerPoint** (for native COM rendering, Morph, and click-only animations) or LibreOffice (`soffice`) as fallback renderer.

### 1. Clone & Install
```powershell
git clone https://github.com/abderrahmane-lab03/visual-studio.git
Set-Location visual-studio
npm install --no-audit --no-fund
pip install -r requirements.txt
```

### 2. Install Globally for Antigravity & VS Code
One command mirrors `visual-studio` cleanly (excluding `.git/`, `node_modules/`, `__pycache__/`) into all three Agent Skill discovery paths:
- `%USERPROFILE%\.gemini\config\skills\visual-studio\` *(Google Antigravity)*
- `%USERPROFILE%\.copilot\skills\visual-studio\` *(VS Code / GitHub Copilot)*
- `%USERPROFILE%\.agents\skills\visual-studio\` *(VS Code / Cross-Agent standard)*

```powershell
powershell -ExecutionPolicy Bypass -File scripts/sync-skill.ps1
```

### 3. Use in Antigravity or VS Code Chat (Agent Mode)
Invoke `/visual-studio` or ask naturally in any project folder:
> *"Convert `report.pdf` into an editable 16:9 PowerPoint defense presentation with verified figures, click-only animations, and a 20-minute rehearsal guide."*

---

## Full CLI Pipeline

```powershell
# 0. Extract real high-res photos/figures from source PDFs
python scripts/extract-pdf-assets.py --pdf "<source.pdf>" --out examples/my-study/assets/extracted

# 1. Generate a fresh project-design-brief.json BEFORE authoring deck.json
node scripts/plan-deck.mjs --project-id my-study --title "My Engineering Study" --domain pumping --mode industrial-energy-audit --avoid-theme keynote-light --out examples/my-study/project-design-brief.json

# 2. Generate project-isolated engineering vector SVG diagrams
python scripts/generate-diagrams.py --all --out examples/my-study/diagrams --brief examples/my-study/project-design-brief.json

# 3. Render equations, Matplotlib figures & optional zero-codec looping scientific GIFs
python scripts/render-equations.py --spec examples/my-study/equations.json --out examples/my-study/equations --brief examples/my-study/project-design-brief.json
python scripts/generate-figures.py --out examples/my-study/figures --brief examples/my-study/project-design-brief.json
python scripts/generate-sim-gif.py --mode cp_pitch_sweep --out examples/my-study/assets/gifs --brief examples/my-study/project-design-brief.json

# 4. Run independent scientific recalculation & provenance verification
python scripts/verify-science.py --project examples/my-study

# 5. Build editable .pptx & inject restrained click-only PowerPoint animations (bar-by-bar charts + Morph + hidden annexes)
node scripts/build-deck.mjs --deck examples/my-study/deck.json --brief examples/my-study/project-design-brief.json --out examples/my-study/My-Study.pptx
powershell -ExecutionPolicy Bypass -File scripts/apply-animations.ps1 -PptxPath examples/my-study/My-Study.pptx

# 6. Generate presenter rehearsal guide with [CLIC N] cues & engineering jury Q&A
python scripts/generate-rehearsal.py --deck examples/my-study/deck.json --provenance examples/my-study/provenance.json --out examples/my-study/rehearsal-guide.md --target-min 15

# 7. Run automated tests, 28-point Zero-Repair QA audit & render contact sheet
npm test
python scripts/audit-pptx.py examples/my-study/My-Study.pptx --spec examples/my-study/deck.json --brief examples/my-study/project-design-brief.json --provenance examples/my-study/provenance.json --compare-dir examples
powershell -ExecutionPolicy Bypass -File scripts/render-preview.ps1 -PptxPath examples/my-study/My-Study.pptx -OutDir examples/my-study/renders
```

---

## License & Attribution

Released under the [MIT License](./LICENSE).

The v4.1 Zero-Repair OOXML validator, native `!!` Morph transition workflow, zero-codec looping scientific GIF pipeline, and hidden `show="0"` jury Q&A annex / solid-fill jump-button patterns were inspired by the MIT-licensed [`yassirHam/powerpoint-skill`](https://github.com/yassirHam/powerpoint-skill) project and natively engineered for Visual Studio's light-canvas scientific workflow.
