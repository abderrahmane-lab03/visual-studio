# Visual Studio (`visual-studio`) — Engineering Presentation Skill (v5.0)

![Version](https://img.shields.io/badge/version-v5.0-0071E3?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-1D8348?style=flat-square)
![Compatible](https://img.shields.io/badge/Agent_Skills-Antigravity_%7C_VS_Code_Copilot-0A7E8C?style=flat-square)

**Visual Studio** is an open-source Agent Skill for **Google Antigravity** and **VS Code (GitHub Copilot / Agents)** that transforms engineering reports, technical PDFs, CAD/FEA/Simulink outputs, scientific datasets, and calculations into polished, **editable 16:9 PowerPoint (`.pptx`)** presentations.

Designed around **Apple Keynote visual restraint**, **NASA system clarity**, and **MIT scientific figure standards**—with 100% light projector-ready canvases, zero-repair OOXML validation, native PowerPoint COM Morph (`!!name`), bar-by-bar `ByCategory` native chart animations, zero-codec looping scientific GIFs, hidden jury Q&A annexes (`show="0"`), and independent Python numerical verification.

---

## Visual Showcase (Three Distinct Projects, Zero Template Cloning)

### 1. Hospital Negative-Pressure Isolation Room HVAC — Al Hoceïma (`studio-light`, v5.0 Flagship)
Includes **5 living 3D physical & psychrometric GIFs**, **Dual-Donut (`19-dual-donut`)**, **connected timeline Plan**, **12-min word-for-word script**, and a **100 % offline zero-CDN Q&A simulator** ([`examples/al-hoceima-hvac-isolation/`](./examples/al-hoceima-hvac-isolation/)).
![Al Hoceima HVAC Isolation Contact Sheet](./examples/al-hoceima-hvac-isolation/renders/contact-sheet.png)

### 2. Academic Engineering Defense — NREL 5 MW DFIG Wind Turbine (`keynote-light`)
![NREL 5 MW DFIG Contact Sheet](./examples/nrel-5mw-dfig/renders/contact-sheet.png)

### 3. Industrial Energy Audit — Y-12 Pumping System Optimization (`industrial-contrast`, warm alabaster)
![Y-12 Pumping Audit Contact Sheet](./examples/y12-pumping-audit/renders/contact-sheet.png)

---

## Key Capabilities

- **Agent as Creative Motor, Skill as Guide:** Every new project starts from a fresh `project-design-brief.json` with a domain-tailored light theme (`templates/themes/`), storytelling `rhythm_map`, automatic `morph_chain` pivot planning, and bespoke `custom-slides.mjs` compositions via 12-column `layout-primitives.mjs`.
- **100% Editable PowerPoint & Clean Native Charts:** Native `Cambria Math` equations, centered & highlighted tables, strictly centered UAE/ENSAH academic headers, real extracted PDF photos (`extract-pdf-assets.py`), and `addNativeChart` enforcing `showLegendKey: false`, `valAxisMinVal: 0`, stacked `< 3%` label suppression, strict French `# ##0` / `0,0` formatting, and bar-by-bar `ByCategory` click animations.
- **Living 3D Physical Phenomenon GIFs (`generate-physical-gif.py`):** Animate zero-text 3D architectural/engineering cutaways on pure `#FFFFFF` using `--grid` pixel coordinate mapping + `--config` smooth comet-tail particle streams, pulsing sensor LEDs, and vapor/mist emitters with a single flicker-free global palette and PDF-safe Frame 0.
- **Anti-Repetition Data Visualization (`19-dual-donut` + `generate-donut.py`):** Automatically audits against consecutive vertical bar charts and provides a Keynote Dual-Donut comparative split (native editable Doughnut or 300-DPI Matplotlib) plus a horizontal connected timeline Plan (`17-plan`, `01 › 02 › 03 › 04`) and airy Conclusion with transparent raw-vs-rounded data provenance (`15-conclusion-next-steps`).
- **Zero-Repair OOXML QA (`audit-pptx.py`):** 33+ automated checks covering per-slide unique `cNvPr` IDs, dangling `<p:timing>` `spid`s, `.rels` target integrity, **short nominal objective slide titles (`2–6 words`, `<= 50 chars`)**, Plan ↔ kicker section numbering, consecutive vertical bar-chart anti-repetition, `1:1` Speaker Notes ↔ click sync, zero raw filenames in footers, zero hyperlink underlines, `showLegendKey=false`, Morph click economy, `>= 0.85` light-canvas luminance, and anti-clone Jaccard similarity.
- **Continuous « Invisible » Morph (`0.75 s`) & Hidden Jury Q&A Annexes (`show="0"`):** Discreet `2 pt` `addMorphProgressBar` (`!!nav_cursor`), shared `!!` pivots (`!!context_anchor`, `!!chart_frame`, `!!visual_card`, `!!problem_kpi`, `!!condense_1..4`, `!!annex_1..N` gliding cleanly onto `18-thank-you`), strict `0–2` click economy on Morph slides, and solid-fill zero-underline bidirectional jump buttons (`addJumpButton`).
- **PDF-Safe Zero-Codec Scientific GIFs (`generate-sim-gif.py`):** Universal Frame 0 rule places the complete trajectory state in Frame 0 (held `~0.8 s`) for PDF/print safety across `cp_pitch_sweep`, `pump_affinity_shift`, and `psychrometric_cycle` (with guaranteed `highlight_rh` curve plotting).
- **Zero-Memorization Rehearsal Assistant (`generate-rehearsal.py`):** Generates `rehearsal-guide.md` with **« Le film complet en N phrases »**, **« Chiffres clés à connaître »**, duration calibration, synchronized `🧠 IDÉE CLÉ` + `[CLIC N]` scripts, and domain-specific jury Q&A (`slide.juryQA` / `deck.juryQA`) with zero off-topic template leaks.
- **PowerPoint-Safe Automation & Optional Offline Q&A Simulator:** `apply-animations.ps1` and `render-preview.ps1` never quit an already-open user PowerPoint session (`$wasRunning` guard), `sync-skill.ps1` safely skips self-mirroring, and `references/interactive-simulator.md` guides building 100 % offline zero-CDN HTML5/SVG live Q&A dashboards.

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
powershell -ExecutionPolicy Bypass -File scripts/sync-skill.ps1 -InstallDeps
```

### 3. Use in Antigravity or VS Code Chat (Agent Mode)

**Utilisation ultra-rapide : Mode « Titre seul » (Zéro friction)**
Donnez simplement le titre ou le sujet — le skill charge automatiquement [`templates/user-defaults.json`](./templates/user-defaults.json) (profil académique UAE/ENSAH, français auto-détecté, 15 min, thème clair inédit, titres courts nominaux, Morph `!!nav_cursor`) et propose un plan compact en 1 écran avant de lancer tout le build sur un simple **`OK`** :
> `visual-studio : Les pompes à chaleur industrielles`

**À partir d'un rapport ou de données techniques :**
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

## License

Released under the [MIT License](./LICENSE).
