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

**Visual Studio** produces editable, 16:9 widescreen (`13.333 in × 7.5 in`) engineering PowerPoint decks grounded in **Apple Keynote** clarity and strict **scientific provenance**.

## Creative Freedom & Art-Direction-First Workflow (v2.1)

**Every new project must look custom art-directed for its own engineering domain — never a clone of a previous deck.**
1. **Light Canvas Only (No Dark Colors / No Dark Slides):** Always use bright, airy light surfaces (`#FFFFFF`, `#F5F5F7`, `#FAF9F6`, `#F8FAFC`, `#F4F6F9`, `#EDF2F7`) across every slide—never dark, black, or navy slide backgrounds. Choose a distinct light archetype (`keynote-light`, `swiss-editorial`, `industrial-contrast`, `scientific-monograph`, `studio-dark` pearl light) + domain accent palette inside `project-design-brief.json` (`scripts/plan-deck.mjs --avoid-theme <prior>`).
2. **Compose bespoke slides (`custom-slides.mjs` + `templates/layout-primitives.mjs`):** Author custom slide renderers using the 8 composable primitives (`fullBleedHero`, `asymmetricSplit`, `statementSlide`, `editorialColumns`, `annotatedCanvas`, `horizontalFlow`, `contrastBand`, `compactDataStrip`) for at least the **Cover, Hero Visual, Primary Findings, and Closing slides** so boxed card grids never exceed 35% of the deck. Use `01..17` patterns only as theme-aware fallbacks.
3. **Theme-match all figures & equations:** Pass `--theme dark|light` and `--accent <hex>` to `generate-figures.py` and `render-equations.py`.
4. **Core non-negotiable standards:**
   - **Academic cover (`academic-defense`):** Official UAE / ENSAH 3-column logo header + main title only + real-world photo or `imageSlot` (never a statistical chart, graph, or data figure on Slide 1!) + bottom metadata strip (`Présenté par` | `Encadré par` | `Année universitaire`) when authentic logos exist; industrial/executive modes use crisp light covers.
   - **Plan slide (`17-plan`):** Included when `meta.requirePlan` is true (`academic-defense` default), optional in other modes.
   - **Tables, case & cleanliness:** Centered & highlighted tables, proper grammatical sentence case (no arbitrary ALL CAPS), zero visible internal meta-tags (`SOURCE`, `CALCULATED`, `VÉRIFICATION PYTHON`), `imageSlot` for real photos/CAD/captures better sourced by the user, and close on a substantive **Conclusion** slide (never a forced References slide).
   - **Native Animated Charts (`nativeCharts`):** For bar, column, and category comparison charts, prefer **native editable PowerPoint charts** (`slide.addChart` via `props.nativeCharts`) over static PNGs so `scripts/apply-animations.ps1` animates them **bar-by-bar (`ByCategory`, Wipe upward) on each click** — letting the speaker reveal one bar/percentage at a time! Reserve Matplotlib PNGs for complex continuous physics curves ($C_p(\lambda,\beta)$, $H(Q)$) or FEA contours.
   - **Post-processing & anti-clone QA:** Always run `scripts/apply-animations.ps1` (manual click-only reveals, directional left-to-right `Wipe` animation on graphs/charts, `Fade` on text/cards, `AdvanceOnTime = false`), `scripts/audit-pptx.py --compare-pptx <prior.pptx>` (checks contrast, `<= 35%` boxed grids, `>= 4` composition families, and anti-clone similarity), and `scripts/render-preview.ps1` + visual inspection of `contact-sheet.png`.

### Authentic Engineering Presentation — Anti-Generic Design Rules

Before designing slides, study real engineering presentations, scientific figures, industrial design portfolios, and the user's actual project files.

Use Apple Keynote presentations for visual restraint, NASA technical presentations for system communication, MIT scientific figure-design guidance for quantitative visualization, and professional engineering portfolios for composition.

Do not imitate any single source or reproduce its branding. Build a visual identity specific to the engineering project.

Mandatory rules:
- Use authentic project images, simulation outputs, CAD renders, diagrams, and verified datasets whenever available.
- Do not generate fictional engineering equipment or fabricated results to fill empty space.
- Vary slide composition according to the technical purpose.
- Avoid repetitive card grids, decorative icons, generic gradients, stock imagery, and formulaic AI-generated layouts.
- Use descriptive, evidence-based slide headlines instead of generic section titles.
- Preserve units, assumptions, sources, uncertainty, and model limitations.
- Distinguish actual results from illustrative examples.
- Create visual hierarchy through composition, typography, and evidence rather than decoration.
- Review the entire deck as a coherent technical narrative, not as a collection of independent templates.
- Render every slide and inspect the actual output before delivery.
- When a slide looks generic, redesign it using the actual engineering content instead of adding more decoration.

## Core Architecture (Strict Separation of Concerns)

1. **Numerical verification & scientific plots (Python):** `scripts/generate-figures.py` and `scripts/render-equations.py` handle calculations, unit/dimensional checks, publication-grade Matplotlib plots, and crisp 300 DPI transparent equations.
2. **Editable presentation layout (Node.js + PptxGenJS):** `scripts/build-deck.mjs` compiles a declarative `deck.json` (validated against `templates/deck-schema.json` and styled solely from `templates/design-tokens.json`) using 16 modular slide patterns in `templates/slide-patterns/`.
3. **Automated QA & visual verification:** `scripts/audit-pptx.py` checks OOXML integrity, bounding boxes, overlaps, forbidden markup, units, speaker notes, and provenance; `scripts/render-preview.ps1` exports PDF + per-slide PNGs + contact sheet via PowerPoint COM (or LibreOffice fallback) for visual inspection.

## Phased Execution Workflow

### 1. Source Ingestion & Verification
- Read source PDFs, datasets, or notes. Never invent measurements, time-series, or citations.
- Log every parameter, equation, figure, and claim in `provenance.json` with a mandatory tag: `SOURCE`, `MEASURED`, `CALCULATED`, `DIGITIZED`, `ASSUMED`, `ILLUSTRATIVE`, or `UNVERIFIED` (see [references/integrity-rules.md](./references/integrity-rules.md)).
- Run dimensional and arithmetic consistency checks in Python before authoring slides. Flag any contradictions in the source material and document them in speaker notes.

### 2. Visual & Structural Planning
- Follow [references/design-system.md](./references/design-system.md) and `templates/design-tokens.json`:
  - `#F5F5F7` canvas, `#FFFFFF` flat hairline cards (`0.75 pt`, zero drop shadows), `Segoe UI` (or `Aptos`/`Inter` if installed).
  - One central engineering finding per slide; 70–80% visual canvas; concise prose (`≤ 12` words per prose block); full derivations and caveats in speaker notes.
  - Lock semantic colors globally: blue/teal/green for target/optimized/pass, coral-red for baseline loss/overshoot/fail, amber for caution/assumptions.
- Select from the 16 reusable slide patterns in [references/slide-patterns.md](./references/slide-patterns.md).
- **Mandatory Slide 1 Academic Cover:** Every academic cover slide (`01-title`, default mode) keeps text strictly objective and minimal: (1) top 3-column header with `references/logo/uae logo.png` (left), centered 4-line institutional block (*Université Abdelmalek Essaadi / École Nationale des Sciences Appliquées d'Al Hoceïma / Département : Génie Civil, Énergétique et Environnement / Filière : Génie Énergétique et Énergies Renouvelables*), and `references/logo/ensah logo.png` (right); (2) **only the main title** (no subtitle paragraph, kicker, or stat cards) plus optional clean visual; and (3) bottom metadata strip (`PRÉSENTÉ PAR` | `ENCADRÉ PAR` | `ANNÉE UNIVERSITAIRE`). Never place these logos on content slides 2+.
- **Mandatory Slide 2 Plan:** The second slide of every deck must always be the **Plan** (`17-plan`), listing all presentation sections with strictly sequential numbering (`01, 02, 03...`) and zero skipped numbers.
- **No Dedicated Sources/Traceability Slide — Close on Conclusion:** Do **not** add a final "Références & traçabilité" slide at the end of presentations. Keep provenance rigorously tracked in `provenance.json`, speaker notes, and thin slide footers, and always end the deck with a strong **Conclusion** slide (`15-conclusion-next-steps`).
- **Progressive Native PowerPoint Animations (Manual Click Only):** After building `.pptx`, run `scripts/apply-animations.ps1` (Microsoft PowerPoint COM) to add subtle `Fade` slide transitions and click-by-click progressive body reveals inside each slide with **zero auto-advance timers** (`AdvanceOnClick = true`, `AdvanceOnTime = false`, `TriggerDelayTime = 0` — advances strictly on button/keyboard/mouse click).
- **Balanced Whitespace & Visual Harmony:** Keep cards and visual zones harmoniously proportioned with centered vertical rhythm—avoid large awkward empty voids inside cards, maintain consistent outer margins and card gutters, and visually inspect `contact-sheet.png` to confirm cohesive visual density across the entire deck.
- **Grammatical Capitalization Only (No Arbitrary ALL CAPS):** Respect proper French/English sentence case on all kickers, badges, pills, labels, and headings (e.g., *Plan de présentation*, *Point nominal*, *Présenté par*). Reserve uppercase strictly for genuine acronyms (`NREL`, `MW`, `DFIG`, `MADA`, `RSC`, `GSC`, `SI`, `CAO`).
- **No Internal Meta-Tags on Visible Slides:** Never print internal provenance or tool tags (`SOURCE`, `CALCULATED`, `ASSUMED`, `DIGITIZED`, `ILLUSTRATIVE`, `[SOURCE]`, `VÉRIFICATION PYTHON`, `Audit Visual Studio`) on visible slides, pills, tables, or footers. Keep all provenance tags strictly inside `provenance.json` and speaker notes so slides read naturally for a human jury.
- **Tables (Centered & Highlighted):** Center all text horizontally and vertically (`align: center`, `valign: middle`) in every table header and cell, and visually highlight the most important rows/values with subtle semantic tints + bold accent color.
- **User-Sourced Image Slots (`imageSlot`):** Generate quantitative plots (`Matplotlib`), equations (`mathtext`), and clean vector block diagrams programmatically. Whenever a real-world photograph, authentic CAD/FEA render, industrial site photo, or Simulink capture is better sourced by the user rather than generated, **do not generate an artificial image** — reserve a clean editable dashed frame using `props.imageSlot` (`{ badge, title, searchHint, ratio }`) so the user can search for and drop in the real image directly in PowerPoint.
- **Mandatory Slide 1 Academic Cover:** Every academic cover slide (`01-title`, default mode) keeps text strictly objective and minimal: (1) top 3-column header with `references/logo/uae logo.png` (left), centered 4-line institutional block (*Université Abdelmalek Essaadi / École Nationale des Sciences Appliquées d'Al Hoceïma / Département : Génie Civil, Énergétique et Environnement / Filière : Génie Énergétique et Énergies Renouvelables*), and `references/logo/ensah logo.png` (right); (2) **only the main title** (no subtitle paragraph, kicker, or stat cards) plus optional clean visual; and (3) bottom metadata strip (`PRÉSENTÉ PAR` | `ENCADRÉ PAR` | `ANNÉE UNIVERSITAIRE`). Never place these logos on content slides 2+.
- **Mandatory Slide 2 Plan:** The second slide of every deck must always be the **Plan** (`17-plan`), listing all presentation sections with strictly sequential numbering (`01, 02, 03...`) and zero skipped numbers.
- **No Dedicated Sources/Traceability Slide — Close on Conclusion:** Do **not** add a final "Références & traçabilité" slide at the end of presentations. Keep provenance rigorously tracked in `provenance.json`, speaker notes, and thin slide footers, and always end the deck with a strong **Conclusion** slide (`15-conclusion-next-steps`).
- **Progressive Native PowerPoint Animations (Manual Click Only):** After building `.pptx`, run `scripts/apply-animations.ps1` (Microsoft PowerPoint COM) to add subtle `Fade` slide transitions and click-by-click progressive body reveals inside each slide with **zero auto-advance timers** (`AdvanceOnClick = true`, `AdvanceOnTime = false`, `TriggerDelayTime = 0` — advances strictly on button/keyboard/mouse click).
- **Balanced Whitespace & Visual Harmony:** Keep cards and visual zones harmoniously proportioned with centered vertical rhythm—avoid large awkward empty voids inside cards, maintain consistent outer margins and card gutters, and visually inspect `contact-sheet.png` to confirm cohesive visual density across the entire deck.
- **Grammatical Capitalization Only (No Arbitrary ALL CAPS):** Respect proper French/English sentence case on all kickers, badges, pills, labels, and headings (e.g., *Plan de présentation*, *Point nominal*, *Présenté par*). Reserve uppercase strictly for genuine acronyms (`NREL`, `MW`, `DFIG`, `MADA`, `RSC`, `GSC`, `SI`, `CAO`).
- **No Internal Meta-Tags on Visible Slides:** Never print internal provenance or tool tags (`SOURCE`, `CALCULATED`, `ASSUMED`, `DIGITIZED`, `ILLUSTRATIVE`, `[SOURCE]`, `VÉRIFICATION PYTHON`, `Audit Visual Studio`) on visible slides, pills, tables, or footers. Keep all provenance tags strictly inside `provenance.json` and speaker notes so slides read naturally for a human jury.
- **Tables (Centered & Highlighted):** Center all text horizontally and vertically (`align: center`, `valign: middle`) in every table header and cell, and visually highlight the most important rows/values with subtle semantic tints + bold accent color.
- **User-Sourced Image Slots (`imageSlot`):** Generate quantitative plots (`Matplotlib`), equations (`mathtext`), and clean vector block diagrams programmatically. Whenever a real-world photograph, authentic CAD/FEA render, industrial site photo, or Simulink capture is better sourced by the user rather than generated, **do not generate an artificial image** — reserve a clean editable dashed frame using `props.imageSlot` (`{ badge, title, searchHint, ratio }`) so the user can search for and drop in the real image directly in PowerPoint.
- Ban AI-generated raster physics schematics, consecutive full-slide tables, raw ASCII arrows (`-->`, `->`), raw underscores in visible prose (`T_wall`, `P_élec`), and skipped/duplicate numbering (see [references/reference-audit.md](./references/reference-audit.md)).

### 3. Asset, Brief, Deck & Rehearsal Build
1. Generate a fresh `project-design-brief.json` (domain visual direction + 2-concept evaluation):
   ```powershell
   node scripts/plan-deck.mjs --deck <deck.json> --out <project-design-brief.json>
   ```
2. Generate verified diagrams, equations, and scientific figures, and run scientific verification:
   ```powershell
   python scripts/generate-diagrams.py --outdir assets/diagrams
   python scripts/render-equations.py --config <equations.json> --outdir <equations>
   python scripts/generate-figures.py --outdir <figures>
   python scripts/verify-science.py --provenance <provenance.json> --summary <figures/verification-summary.json>
   ```
3. Build editable `.pptx`, inject manual click-only native PowerPoint animations, and generate the presenter rehearsal guide:
   ```powershell
   node scripts/build-deck.mjs <deck.json> <output.pptx>
   powershell -ExecutionPolicy Bypass -File scripts/apply-animations.ps1 -PptxPath <output.pptx>
   python scripts/generate-rehearsal.py --deck <deck.json> --provenance <provenance.json> --out <rehearsal-guide.md> --target-min 20
   ```

### 4. Automated QA & Visual Inspection Loop (Mandatory)
1. Run structural & integrity QA:
   ```powershell
   python scripts/audit-pptx.py <output.pptx> --spec <deck.json> --provenance <provenance.json>
   ```
2. Render PDF, per-slide PNGs, and contact sheet:
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/render-preview.ps1 -PptxPath <output.pptx> -OutDir <renders>
   ```
3. Visually inspect `contact-sheet.png` and individual slide PNGs for text overflow, clipping, alignment, and chart legibility. Fix any defects in `deck.json` or pattern modules, rebuild, and re-verify until zero issues remain.

## Reference Library
- [Reference Corpus Audit](./references/reference-audit.md) — Verified patterns to adopt and failure modes banned from real engineering decks.
- [Reference Learning Library](./references/reference-library.md) — Curated page-by-page engineering slide & figure catalog.
- [Design System](./references/design-system.md) — Grid, surfaces, typography, semantic color tokens, and technical notation rules.
- [Anti-Generic Design Gate](./references/anti-generic-design.md) — Quality rules against repetitive layouts, decoration, and generic headlines.
- [Engineering Diagram Standards](./references/diagram-standards.md) — 9-domain vector diagram engine rules and system-boundary conventions.
- [Adaptive Presentation Modes](./references/presentation-modes.md) — 6 configurable modes (`academic-defense`, `design-review`, `industrial-energy-audit`, `scientific-briefing`, `executive-briefing`, `educational`).
- [17 Slide Patterns Catalog](./references/slide-patterns.md) — Props, layout zones, and use cases for all reusable PptxGenJS patterns.
- [Engineering Integrity Rules](./references/integrity-rules.md) — Provenance taxonomy, unit formatting, and zero-fabrication gates.
- [NREL 5 MW DFIG Reference Example](./examples/nrel-5mw-dfig/) — Complete French-language 10-slide demonstration deck, design brief, provenance, and 20-minute rehearsal guide.
