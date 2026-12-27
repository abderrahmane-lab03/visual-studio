---
name: visual-studio
description: >-
  Transform engineering topics, reports, technical PDFs, CAD/FEA/Simulink outputs,
  scientific datasets, or even a single title into editable Apple Keynote-inspired
  PowerPoint (.pptx) presentations, slides, and decks. Use whenever the user asks
  for a présentation, soutenance, exposé, diaporama, PowerPoint, pptx, slides,
  PFE defense deck, technical deck, or invokes visual-studio (even with only a title).
---

# Visual Studio (`visual-studio` v4.6)

**Role Split — Agent as Motor, Skill as Guide:**
- **You (the Agent)** are the **motor and creative director**: analyze the project or title, consult concisely once before building, invent fresh domain-specific visual storytelling, author bespoke slides (`custom-slides.mjs`), and visually inspect rendered slides.
- **This Skill (`visual-studio`)** is your **precision toolkit**: light visual archetypes, composable layout primitives, native editable charts/equations, Python verification, COM Morph/animations, and automated QA—never a rigid cage.

## Mode « Titre Seul » (Zero-Friction Invocation)

When the user provides **only a title/topic** (e.g., `visual-studio : Les pompes à chaleur industrielles`) without specifying mode, language, structure, or style:
1. Auto-load [`templates/user-defaults.json`](./templates/user-defaults.json) (`default_language: "auto"`, `default_mode: "academic-defense"` unless industrial/executive is stated, UAE/ENSAH academic profile, `15 min`, `default_output_root: "examples"` by title slug or current folder if specified).
2. Infer the engineering domain and pick a **fresh 100 % light visual identity** distinct from the last generated deck.
3. Present a **1-screen compact Pre-Build Consultation** (never a long questionnaire):
   - **Plan proposé :** 10–12 visible slides with short nominal objective titles (`2–6` words, 1 line) + 1–2 relevant hidden Q&A annexes (`show="0"`).
   - **Direction visuelle & médias :** light theme archetype, native `ByCategory` charts, vector schematics, Morph chain (`!!nav_cursor` + shared `!!` pivots), and PDF-safe Frame 0 scientific GIF if relevant.
   - **Confirmation unique :** *« Complète si besoin (coéquipiers, encadrant, PDF/photos) ou réponds **OK** pour lancer le build complet. »*
4. As soon as the user replies **`OK`** (or adds only a supervisor/file), run the entire pipeline autonomously end-to-end (build `.pptx`, COM animations, PDF/PNG renders, `audit-pptx.py`, `contact-sheet.png`, `rehearsal-guide.md`).

## Core Guardrails
1. **100 % Light, projector-ready canvases:** Clean light backgrounds (`luminance >= 0.85`) from `templates/themes/` or a fresh light palette in `project-design-brief.json` — never dark/black/navy slides.
2. **Compose freely, zero clipart, short nominal titles:** Combine `templates/layout-primitives.mjs`, `custom-slides.mjs`, and patterns (`01..18`). Follow [references/design-system.md](./references/design-system.md) (1 dominant visual, `~25–45` prose words, `<= 35 %` boxed grids, zero raw-shape clipart or drop shadows).
   - **Short, nominal & objective titles (v4.4+):** Slides 2+ must use **`2–6 words` (`<= 50 chars`, 1 line)**, neutral and factual (e.g., *Situation énergétique du Maroc*, *Cycle psychrométrique d'été*, *Défis et perspectives*). Never use long conjugated sentence-titles or marketing slogans; put quantitative takeaways in KPIs, charts, or short subtitles.
3. **Slide 1, Plan & Closing:**
   - **Academic cover (`academic-defense`):** Official centered 4-line UAE/ENSAH header (`references/logo/uae logo.png` & `ensah logo.png`, Slide 1 only) + main title + real photo or `imageSlot` (never a chart/table on Slide 1) + metadata strip.
   - **Plan (`17-plan`, Slide 2):** High-level *feuille de route* (`<= 6` axes max, never a granular *sommaire*). Kicker section numbers (`01 /`…) must never exceed Plan axes.
   - **Closing:** Substantive **Conclusion** → minimalist ***"Merci pour votre attention"*** (`18-thank-you`, `unnumbered: true`, out of slide count) → optional hidden Q&A annexes (`hidden: true`, `show="0"`) with solid-fill zero-underline `addJumpButton`. Never add a dedicated `Sources`/`Traçabilité` slide.
4. **Native editability & cleanliness:** Editable `Cambria Math` equations (never PNGs); `addNativeChart` (`showLegendKey: false`, `valAxisMinVal: 0`, stacked `< 3 %`/`0` label suppression, French `# ##0`/`0,0`, dominant-bar accent, `ByCategory` clicks); centered tables; grammatical sentence case; zero raw filenames (`.pdf`/`.csv`/`.xlsx`/`.png`/`.jpg`) in footers, zero unfilled placeholders (`[À compléter]`, `[Nom complet]`), zero fabricated data.
5. **Continuous « Invisible » Morph, Progressive Block Masking & 1:1 Notes Sync (v4.6):** Follow [references/storytelling-choreography.md](./references/storytelling-choreography.md) and `scripts/apply-animations.ps1` (`AdvanceOnClick = true`, `AdvanceOnTime = false`, `0.75 s` Morph, `!!nav_cursor` + shared `!!` pivots, **`0–3` internal clicks max**, `0` clicks on Cover/Plan/Thank-You/Annexes). At slide arrival (`État 0`), display **only** the title + first anchor/Morph pivot; hide all subsequent blocks until their manual click (`OnPageClick` + `WithPrevious` on sub-elements). Structure PowerPoint Speaker Notes (`slide.addNotes` / `clickScript`) and `rehearsal-guide.md` with `[À L'ÉCRAN : ...]` and `👉 [CLIC N → Affiche : ...]` in **strict `1:1` correspondence** with `<p:timing>` clicks (verified automatically by `audit-pptx.py`). Use `scripts/generate-sim-gif.py` (universal Frame 0 complete state held `~0.8 s` for PDF safety).

## Execution Pipeline
```powershell
# 1. Brief, Diagrams, Figures & Science Verification
node scripts/plan-deck.mjs --project-id <id> --title "<Title>" --domain <domain> --mode <mode> --avoid-theme <prior> --out <dir>/project-design-brief.json
python scripts/generate-diagrams.py --domains <list> --out <dir>/diagrams --brief <dir>/project-design-brief.json
python scripts/generate-figures.py --out <dir>/figures --brief <dir>/project-design-brief.json
python scripts/verify-science.py --project <dir>

# 2. Build, COM Animations & Rehearsal Guide
node scripts/build-deck.mjs --deck <dir>/deck.json --brief <dir>/project-design-brief.json --out <dir>/<Deck>.pptx
powershell -ExecutionPolicy Bypass -File scripts/apply-animations.ps1 -PptxPath <dir>/<Deck>.pptx
python scripts/generate-rehearsal.py --deck <dir>/deck.json --provenance <dir>/provenance.json --out <dir>/rehearsal-guide.md --target-min 15

# 3. Automated QA & Visual Inspection
python scripts/audit-pptx.py <dir>/<Deck>.pptx --spec <dir>/deck.json --brief <dir>/project-design-brief.json --provenance <dir>/provenance.json --compare-dir examples
powershell -ExecutionPolicy Bypass -File scripts/render-preview.ps1 -PptxPath <dir>/<Deck>.pptx -OutDir <dir>/renders
```

## Reference Library
- [Design System](./references/design-system.md) · [Storytelling & Morph Choreography](./references/storytelling-choreography.md) · [Anti-Generic Gate](./references/anti-generic-design.md)
- [Diagram Standards](./references/diagram-standards.md) · [Presentation Modes](./references/presentation-modes.md) · [Slide Patterns](./references/slide-patterns.md) · [Integrity Rules](./references/integrity-rules.md)
- [User Defaults](./templates/user-defaults.json) · Examples: [NREL 5 MW DFIG](./examples/nrel-5mw-dfig/) · [Y-12 Pumping Audit](./examples/y12-pumping-audit/)
