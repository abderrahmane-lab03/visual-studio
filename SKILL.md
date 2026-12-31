---
name: visual-studio
description: >-
  Transform engineering topics, reports, technical PDFs, CAD/FEA/Simulink outputs,
  scientific datasets, or even a single title into editable Apple Keynote-inspired
  PowerPoint (.pptx) presentations, slides, and decks. Use whenever the user asks
  for a présentation, soutenance, exposé, diaporama, PowerPoint, pptx, slides,
  PFE defense deck, technical deck, or invokes visual-studio (even with only a title).
---

# Visual Studio (`visual-studio` v5.0)

**Role Split — Agent as Motor, Skill as Guide:**
- **You (the Agent)** are the **motor and creative director**: analyze the project or title, consult concisely once before building, invent fresh domain-specific visual storytelling, author bespoke slides (`custom-slides.mjs`), and visually inspect rendered slides.
- **This Skill (`visual-studio`)** is your **precision toolkit**: light visual archetypes, composable layout primitives, living 3D physical phenomenon GIFs, native editable charts/equations, Python verification, COM Morph/animations, zero-memorization oral coaching, and automated QA—never a rigid cage.

## Mode « Titre Seul » (Zero-Friction Invocation)

When the user provides **only a title/topic** (e.g., `visual-studio : Les pompes à chaleur industrielles`) without specifying mode, language, structure, or style:
1. Auto-load [`templates/user-defaults.json`](./templates/user-defaults.json) (`default_language: "auto"`, `default_mode: "academic-defense"` unless industrial/executive is stated, UAE/ENSAH academic profile, `15 min`, `default_output_root: "examples"` by title slug or current folder if specified).
2. Infer the engineering domain and pick a **fresh 100 % light visual identity** distinct from the last generated deck.
3. Present a **1-screen compact Pre-Build Consultation** (never a long questionnaire):
   - **Plan proposé :** 10–12 visible slides with short nominal objective titles (`2–6` words, 1 line) + 1–2 relevant hidden Q&A annexes (`show="0"`).
   - **Direction visuelle & médias :** light theme archetype, varied data visualizations (native `ByCategory` bars + `19-dual-donut`, zero back-to-back vertical bar charts), living 3D physical GIFs or PDF-safe Frame 0 scientific GIFs, Morph chain (`!!nav_cursor` + shared `!!` pivots), and optional offline interactive Q&A simulator (`Simulateur_<Projet>.html`).
   - **Confirmation unique :** *« Complète si besoin (coéquipiers, encadrant, PDF/photos) ou réponds **OK** pour lancer le build complet. »*
4. As soon as the user replies **`OK`** (or adds only a supervisor/file), run the entire pipeline autonomously end-to-end (build `.pptx`, COM animations, PDF/PNG renders, `audit-pptx.py`, `contact-sheet.png`, `rehearsal-guide.md`).

## Core Guardrails (v5.0)
1. **100 % Light, projector-ready canvases:** Clean light backgrounds (`luminance >= 0.85`) from `templates/themes/` or a fresh light palette in `project-design-brief.json` — never dark/black/navy slides.
2. **Compose freely, zero clipart, short nominal titles, zero chart repetition:** Combine `templates/layout-primitives.mjs`, `custom-slides.mjs`, and patterns (`01..19`). Follow [references/design-system.md](./references/design-system.md) (1 dominant visual, `~25–45` prose words, `<= 35 %` boxed grids, zero raw-shape clipart or drop shadows).
   - **Short, nominal & objective titles:** Slides 2+ must use **`2–6 words` (`<= 50 chars`, 1 line)**, neutral and factual. Never use long conjugated sentence-titles or marketing slogans.
   - **No consecutive vertical bar charts (v5.0):** Never stack two vertical bar charts on adjacent slides — alternate with `19-dual-donut` (`scripts/generate-donut.py` or native Doughnut), horizontal bars, continuous scientific curves, or living 3D cutaways.
   - **Visual craft & Anti-AI cliché guardrails (v5.0):** Avoid thick vertical colored left-accent stripes (`0.05–0.10 in`), sharp full-width top bars on rounded cards, redundant tiny card dashes, and pill-badge overload (`<= 2` outlined pills/slide — use borderless colored kickers for card headers). Check rendered PNGs for orphan single-word line wraps (use `\u00A0` in proper names like `Al\u00A0Hoceïma`).
3. **Slide 1, Horizontal Plan & Airy Closing (v5.0):**
   - **Academic cover (`academic-defense`):** Official centered 4-line UAE/ENSAH header (`references/logo/uae logo.png` & `ensah logo.png`, Slide 1 only) + main title + real photo or `imageSlot` (never a chart/table on Slide 1) + metadata strip.
   - **Plan (`17-plan`, Slide 2):** High-level *feuille de route* (`<= 6` axes max, horizontal connected timeline `01 › 02 › 03 › 04` by default for 3–4 axes). Kicker section numbers (`01 /`…) must never exceed Plan axes.
   - **Airy Closing & Provenance Transparency:** Use `15-conclusion-next-steps` airy mode (unified sleek top KPI/selection bar showing exact raw source values underneath rounded equipment sizing, e.g., `Calcul HAP : 6,2 kW` under `~7 kW`, + 3 single-sentence pillars instead of 9-bullet walls) → minimalist ***"Merci pour votre attention"*** (`18-thank-you`, `unnumbered: true`, carrying Morph-linked `!!annex_1..N` pills cleanly) → hidden Q&A annexes (`hidden: true`, `show="0"`). Never add a dedicated `Sources`/`Traçabilité` slide.
4. **Living 3D Physical GIFs & PDF-Safe Scientific GIFs (v5.0):**
   - **Living 3D Cutaways (`scripts/generate-physical-gif.py`):** Generate zero-text 3D engineering cutaways on pure `#FFFFFF`, overlay pixel coordinates with `--grid` to map exact waypoints, synthesize smooth looping comet-tail/LED/mist GIFs (`--config`, shared global 256-color palette, zero codec, PDF-safe Frame 0), and pair with native editable PowerPoint click callouts.
   - **Scientific Curve GIFs (`scripts/generate-sim-gif.py`):** Universal Frame 0 complete state held `~0.8 s` for PDF safety. For psychrometric/parametric curve families, always include target highlight levels (`highlight_rh`) in the plotted curve set (`sorted(set(base_levels + [highlight_rh]))`).
5. **Continuous « Invisible » Morph, Progressive Masking & Zero-Memorization Oral Coaching (v5.0):**
   - Follow [references/storytelling-choreography.md](./references/storytelling-choreography.md) and `scripts/apply-animations.ps1` (`AdvanceOnClick = true`, `AdvanceOnTime = false`, `0.75 s` Morph, `!!nav_cursor` + shared `!!` pivots, `0–3` internal clicks max, `0` clicks on Cover/Plan/Thank-You/Annexes).
   - **Zero-Memorization Scripts (`scripts/generate-rehearsal.py`):** Author a `🧠 IDÉE CLÉ` + `1` short natural spoken sentence per click (`[À L'ÉCRAN : ...]` + `👉 [CLIC N → Affiche : ...]`, verified `1:1` with `<p:timing>` by `audit-pptx.py`). Never recite tables or decimals already projected on screen. Always provide domain-specific `juryQA` in `deck.json` and review the generated **« Le film complet en N phrases »**, **« Chiffres clés à connaître »**, and speaking-time calibration.
6. **Safety, Surgical In-Place Editing & Optional Offline Q&A Simulator (v5.0):**
   - **Never close the user's PowerPoint:** `apply-animations.ps1` and `render-preview.ps1` check `$wasRunning` and never call `$ppt.Quit()` when PowerPoint is already open.
   - **Surgical OOXML Splicing:** When updating 1–2 slides of a user-edited `.pptx`, rebuild only those slides and splice their `slideN.xml`, `_rels/slideN.xml.rels`, and new `ppt/media/*` into the existing archive (preserving untouched slides and `<p:transition>` Morph XML byte-for-byte); delete obsolete slides via PowerPoint COM so internal slide hyperlinks auto-remap.
   - **Optional Offline Interactive Q&A Simulator:** For technical defenses with live parameter questions, offer a 100 % offline zero-CDN single-file HTML5/SVG dashboard (`Simulateur_<Projet>.html`) following [references/interactive-simulator.md](./references/interactive-simulator.md).

## Execution Pipeline
```powershell
# 1. Brief, Diagrams, Figures, Donuts & Physical/Scientific GIFs
node scripts/plan-deck.mjs --project-id <id> --title "<Title>" --domain <domain> --mode <mode> --avoid-theme <prior> --out <dir>/project-design-brief.json
python scripts/generate-diagrams.py --domains <list> --out <dir>/diagrams --brief <dir>/project-design-brief.json
python scripts/generate-figures.py --out <dir>/figures --brief <dir>/project-design-brief.json
python scripts/generate-donut.py --config <dir>/donuts.json
python scripts/generate-physical-gif.py --grid <dir>/cutaway.png --out <dir>/grid_cutaway.png
python scripts/generate-physical-gif.py --config <dir>/anim_config.json
python scripts/verify-science.py --project <dir>

# 2. Build, COM Animations & Zero-Memorization Rehearsal Guide
node scripts/build-deck.mjs --deck <dir>/deck.json --brief <dir>/project-design-brief.json --out <dir>/<Deck>.pptx
powershell -ExecutionPolicy Bypass -File scripts/apply-animations.ps1 -PptxPath <dir>/<Deck>.pptx
python scripts/generate-rehearsal.py --deck <dir>/deck.json --provenance <dir>/provenance.json --out <dir>/rehearsal-guide.md --target-min 15

# 3. Automated QA & Visual Inspection
python scripts/audit-pptx.py <dir>/<Deck>.pptx --spec <dir>/deck.json --brief <dir>/project-design-brief.json --provenance <dir>/provenance.json --compare-dir examples
powershell -ExecutionPolicy Bypass -File scripts/render-preview.ps1 -PptxPath <dir>/<Deck>.pptx -OutDir <dir>/renders
```

## Reference Library
- [Design System](./references/design-system.md) · [Storytelling & Morph Choreography](./references/storytelling-choreography.md) · [Anti-Generic Gate](./references/anti-generic-design.md)
- [Diagram Standards](./references/diagram-standards.md) · [Presentation Modes](./references/presentation-modes.md) · [Slide Patterns (01–19)](./references/slide-patterns.md) · [Integrity Rules](./references/integrity-rules.md) · [Interactive Q&A Simulator](./references/interactive-simulator.md)
- [User Defaults](./templates/user-defaults.json) · Examples: [Al Hoceïma HVAC Isolation (v5.0)](./examples/al-hoceima-hvac-isolation/) · [NREL 5 MW DFIG](./examples/nrel-5mw-dfig/) · [Y-12 Pumping Audit](./examples/y12-pumping-audit/)
