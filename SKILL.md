---
name: visual-studio
description: >-
  Transform engineering reports, technical PDFs, CAD/FEA/Simulink outputs,
  scientific datasets, and calculations into editable Apple Keynote-inspired
  PowerPoint (.pptx) presentations for academic defenses and industrial reviews.
  Use when the user asks to create, redesign, or audit a technical/engineering
  presentation, PFE defense deck, or data-driven PowerPoint from PDFs, code,
  or engineering notes.
---

# Visual Studio (`visual-studio`)

**Role Split — Agent as Motor, Skill as Guide:**
- **You (the Agent)** are the **motor and creative director**: you analyze the user's engineering project, consult with the user before building, invent fresh project-specific visual storytelling, author bespoke slides (`custom-slides.mjs`), and visually judge the rendered slides.
- **This Skill (`visual-studio`)** is your **guide and precision toolkit**: it provides design guardrails, 5 light visual archetypes, composable layout primitives, native editable charts/equations, Python verification tools, PowerPoint COM animation/rendering scripts, and automated QA—never a rigid cage.

## Creative Freedom & Core Guardrails

You have **full creative freedom** to design fresh, bespoke layouts and narratives tailored to each engineering project, while naturally respecting these core user guardrails:
1. **Light, bright & projector-ready only:** Always use clean light slide backgrounds (`#FFFFFF`, `#F5F5F7`, `#FAF9F6`, `#F8FAFC`, `#F4F6F9`, `#EDF2F7`) — never dark, black, or navy slide backgrounds. Pick or adapt any of the 5 light themes in `templates/themes/` or craft a fresh light palette in `project-design-brief.json`.
2. **Compose freely (no template cloning, no raw-shape clipart):** Combine `templates/layout-primitives.mjs`, per-project `custom-slides.mjs`, and starter patterns (`templates/slide-patterns/01..17`) to fit the physics and evidence. Follow [references/design-system.md](./references/design-system.md) for **adaptive image–text balance** (1 dominant visual per slide, visual-area targets tailored to slide type, 4-step reading hierarchy, and `~25–45` explanatory prose words per slide). **Never draw primitive clipart** (stick-figure turbines, yellow circle suns, decorative boxes) with raw PowerPoint shapes, and never pad a deck with repetitive empty pastel-box slides—use real photos, reserved `imageSlot` frames, Matplotlib plots, native charts, or SVG schematics, and size the deck tightly to the real evidence. Avoid repetitive boxed card grids (`<= 35%`), decorative icons, and drop shadows.
   - **Short, nominal & objective slide titles (permanent v4.4 rule):** Every content slide title (Slides 2+) must be **short (`2–6 words`, `<= 50 characters`, strictly 1 line)**, **nominal**, technical, neutral, and factual (e.g. *Situation énergétique du Maroc*, *Architecture CVC et confinement*, *Cycle psychrométrique d'été*, *Grands projets : Noor et Tarfaya*, *Défis et perspectives*). **Forbidden:** long conjugated sentence-titles, marketing slogans, or subjective phrasing (*« incarnent… »*, *« moteur technique… »*, *« révolutionne… »*, *« devenir un hub… »*). Place quantitative findings or takeaways inside a **KPI**, a **chart**, or a short neutral subtitle — never in the main slide title.
3. **Slide 1 & structure preferences:**
   - **Academic defenses (`academic-defense`):** Official 3-column UAE / ENSAH logo header (`references/logo/uae logo.png` & `ensah logo.png`, never on slides 2+) + **main title only** + real-world photo or `imageSlot` (**never** a statistical chart or data graph on Slide 1) + bottom metadata strip (`Présenté par` | `Encadré par` | `Année universitaire`).
   - **Plan (Feuille de route) & Closing ("Merci pour votre attention"):**
     - **Slide 2 (`17-plan`):** Always a high-level **roadmap (*feuille de route*) with at most 6 strategic axes (`<= 6` points)** — **never** a granular slide-by-slide *sommaire*, even when the deck has many sub-topics.
     - **Closing:** Close the technical narrative on a substantive **Conclusion**, followed by a minimalist ***"Merci pour votre attention"*** (`18-thank-you`, `unnumbered: true`) slide that is **out of the slide count (*hors calcul*)** — e.g. a 12-slide presentation becomes 13 slides total while footer numbering stays `02 / 12` … `12 / 12`. **Never** add a dedicated `Traçabilité` / `Sources` / `Références` slide (keep provenance in `provenance.json`, speaker notes, and footers). Place optional **Hidden Q&A Annexes (`hidden: true`, `show="0"`)** after the Thank-You slide with solid-fill bidirectional `jumpButtons`.
4. **Native editability & scientific craft:**
   - **Equations as editable text (never PNG images):** Write equations natively in `Cambria Math` with PowerPoint `subscript` / `superscript` runs (`eq.runs` / `equationRuns`).
   - **Clean native animated charts (`addNativeChart` / `nativeCharts`):** Prefer native PowerPoint `slide.addChart` via `addNativeChart` for bar/column comparisons (automatically enforces `showLegendKey: false`, `valAxisMinVal: 0` for non-negative physics, stacked `< 3%` / `0` label suppression, French `# ##0` / `0,0` formatting, and dominant-bar accenting) so PowerPoint animates them **bar-by-bar (`ByCategory`) on click**; use Matplotlib for complex continuous physics curves ($C_p(\lambda,\beta)$, $H(Q)$) or FEA plots.
   - **Tables, case & cleanliness:** Center all table cells (`align: center`, `valign: middle`); keep UAE/ENSAH 4-line cover headers strictly centered; zero hyperlink underline on `addJumpButton`; natural grammatical sentence case (no arbitrary ALL CAPS); keep internal provenance tags, raw filenames (`.pdf`, `.csv`, `.xlsx`, `.png`, `.jpg`), and unfilled placeholders (`[À compléter]`, `[Nom complet]`) strictly out of visible slides/footers; ensure kicker section numbers (`01 /`…) never exceed Slide 2 Plan axes.
   - **Zero fabrication:** Never invent measurements, citations, or Simulink/FEA curves; keep authentic units, assumptions, and model limitations intact.
5. **Continuous « Invisible » Morph & strict click economy (manual click only):** Follow [references/storytelling-choreography.md](./references/storytelling-choreography.md) and run `scripts/apply-animations.ps1` (`AdvanceOnClick = true`, `AdvanceOnTime = false`, `0.75 s` Morph, zero banned tacky effects):
   - Use `addMorphProgressBar` (`!!nav_cursor`, discreet `2 pt` top bar) and shared `!!` pivots (`!!context_anchor`, `!!chart_frame`, `!!visual_card` + `!!step_1..N`, `!!problem_kpi`, `!!condense_1..4`, `!!annex_1..N`) planned automatically in `plan-deck.mjs`.
   - **Strict Morph click economy (`0–2` internal clicks max):** Never add static appearances on text boxes on Morph slides; reserve clicks strictly for `ByCategory`/`BySeries` native charts, `Wipe Right` temporal curves/flows, or 1 synthesis banner (`0` clicks on Cover, Plan, Thank-You, KPI, and text-only slides).
   - **PDF-safe looping scientific GIFs (`scripts/generate-sim-gif.py`):** Universal Frame 0 rule places the complete, readable trajectory/state in Frame 0 (held `~0.8 s`) so PDF/print exports stay jury-ready while Slideshow (`F5`) animates smoothly; sync `[CLIC N]` cues in `rehearsal-guide.md`.

### Anti-Generic Engineering Principles
Draw restraint from Apple Keynote, system clarity from NASA technical briefs, quantitative rigor from MIT scientific figure guidance, and composition from industrial design portfolios—without imitating any single brand. If a rendered slide looks generic, redesign it around the actual engineering evidence instead of adding decoration.

## Phased Execution Workflow

### 0. Mandatory Pre-Build Consultation Gate (Always Discuss Before Building)
Before generating `deck.json`, figures, or `.pptx` for any new user project (unless the user explicitly asks to skip confirmation), pause once and present:
1. **Storytelling structure & rhythm:** Proposed slide-by-slide blueprint (`hook → tension → mechanism → evidence → climax → nuance → synthesis`) avoiding `>= 3` consecutive dense analytical slides.
2. **Domain-tailored light visual direction:** Proposed light theme archetype, palette, and key bespoke visuals (`custom-slides.mjs`).
3. **Recommendations & gaps:** Missing inputs, numerical contradictions, real photos/CAD to extract or reserve via `imageSlot`, and what to trim.
Once confirmed or adjusted, execute Steps 1–3 autonomously end-to-end without further interruptions.

### 1. Brief, Science Verification & Assets
```powershell
node scripts/plan-deck.mjs --project-id <id> --title "<Title>" --domain <domain> --mode <mode> --avoid-theme <prior> --out <dir>/project-design-brief.json
python scripts/generate-diagrams.py --domains <list> --out <dir>/diagrams --brief <dir>/project-design-brief.json
python scripts/generate-figures.py --out <dir>/figures --brief <dir>/project-design-brief.json
python scripts/verify-science.py --project <dir>
```

### 2. Build, Smart Animate & Rehearsal Guide
```powershell
node scripts/build-deck.mjs --deck <dir>/deck.json --brief <dir>/project-design-brief.json --out <dir>/<Deck>.pptx
powershell -ExecutionPolicy Bypass -File scripts/apply-animations.ps1 -PptxPath <dir>/<Deck>.pptx
python scripts/generate-rehearsal.py --deck <dir>/deck.json --provenance <dir>/provenance.json --out <dir>/rehearsal-guide.md --target-min 20
```

### 3. Automated QA & Visual Inspection Loop
```powershell
python scripts/audit-pptx.py <dir>/<Deck>.pptx --spec <dir>/deck.json --brief <dir>/project-design-brief.json --provenance <dir>/provenance.json --compare-dir examples
powershell -ExecutionPolicy Bypass -File scripts/render-preview.ps1 -PptxPath <dir>/<Deck>.pptx -OutDir <dir>/renders
```
Visually inspect `contact-sheet.png` and individual slide PNGs; fix any visual or typographic defect, rebuild, and re-verify before delivering.

## Reference Library
- [Reference Corpus Audit](./references/reference-audit.md) · [Reference Learning Library](./references/reference-library.md)
- [Design System](./references/design-system.md) · [Storytelling & Choreography](./references/storytelling-choreography.md) · [Anti-Generic Design Gate](./references/anti-generic-design.md)
- [Engineering Diagram Standards](./references/diagram-standards.md) · [Adaptive Presentation Modes](./references/presentation-modes.md)
- [17 Slide Patterns Catalog](./references/slide-patterns.md) · [Engineering Integrity Rules](./references/integrity-rules.md)
- Reference Examples: [NREL 5 MW DFIG (academic-defense)](./examples/nrel-5mw-dfig/) · [Y-12 Pumping Audit (industrial-energy-audit)](./examples/y12-pumping-audit/)
