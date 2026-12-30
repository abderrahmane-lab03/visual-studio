# Engineering Design System & Image–Text Balance

Single source of truth for base tokens: [`templates/design-tokens.json`](../templates/design-tokens.json) and the 5 light theme archetypes in [`templates/themes/`](../templates/themes/). For anti-generic bans and provenance rules, see [`anti-generic-design.md`](./anti-generic-design.md) and [`integrity-rules.md`](./integrity-rules.md).

---

## 1. Canvas & 12-Column Grid
- **Aspect ratio:** 16:9 widescreen (`13.333 in × 7.5 in`).
- **Outer margins:** `0.65 in` left/right (`contentWidth = 12.033 in`), `0.45 in` top, `0.35 in` bottom.
- **Vertical zones:**
  - **Header zone (`y = 0.38–1.38 in`):** Grammatical sentence-case phase kicker (`10.5 pt`, accent color) + **short, nominal, objective title (`24 pt` bold, `2–6 words`, `<= 50 characters`, strictly 1 line)** + subtle `0.5 pt` hairline divider.
  - **Title discipline (v4.4):** Use neutral, factual noun phrases (e.g., *Situation énergétique du Maroc*, *Architecture CVC et confinement*, *Cycle psychrométrique d'été*, *Grands projets : Noor et Tarfaya*, *Défis et perspectives*). Never write long conjugated sentence-titles or subjective/marketing slogans (*« incarnent… »*, *« moteur technique… »*, *« révolutionne… »*, *« devenir un hub… »*). Put numerical conclusions in a KPI, chart, or brief neutral subtitle.
  - **Slide 1 Academic Cover (`academic-defense`):** 3-column UAE / ENSAH logo banner (`references/logo/uae logo.png` & `ensah logo.png`) + **main title only** + real project photo or `imageSlot` (never a statistical chart on Slide 1) + bottom metadata strip (*Présenté par* | *Encadré par* | *Année universitaire*).
  - **Body zone (`y = 1.52–6.84 in`, height `5.32 in`):** Governed by the adaptive Image–Text Balance rules below.
  - **Footer zone (`y = 7.02–7.32 in`):** Natural source/context caption on left (`8.5 pt`) and sequential slide number (`02 / 10`) on right.

---

## 2. Image–Text Balance & Visual Hierarchy

Never apply a single rigid visual-percentage quota across every slide; adapt visual-to-text balance to the slide's technical role:

- **Dominant-element rule:** Every slide has **one dominant visual or evidence anchor** (a plot, photo, schematic, equation spotlight, or hero KPI) that commands immediate attention.
- **Adaptive visual-area targets by slide type:**

| Slide Type | Target Visual Area | Primary Anchor |
|---|---|---|
| **Cover / Section Transition** | `75–90 %` | Full-bleed or hero real-world photo / CAD visual |
| **Concept / System Architecture** | `50–70 %` | Clean vector block diagram or flow schematic |
| **Results / Comparisons** | `40–65 %` | Native bar-by-bar chart, Matplotlib curve, or contrast split |
| **Methodology / Governing Equations** | `25–50 %` | Crisp equation spotlight + structured assumptions |
| **Parameter / Specification Tables** | `20–45 %` | Centered, highlighted table paired with scaled reference visual |
| **Conclusions / Recommendations** | `50–75 %` | Structured visual pillars, roadmap, or giant KPI climax |

- **4-step reading hierarchy:**
  1. **Short nominal title** (`2–6 words`, `<= 50 chars`, 1 line, factual and neutral).
  2. **Primary evidence** (plot, diagram, photo, equation, KPI, or comparison).
  3. **Short interpretation** (concise callouts explaining *why* the evidence matters).
  4. **Units, assumptions & sources** (subtle footer caption, axis units, and full detail in speaker notes).
- **Explanatory prose target:** Aim for **`~25–45` explanatory prose words per slide** (excluding slide title, footer, equations, axis/chart labels, units, and necessary table values). `audit-pptx.py` flags slides exceeding `~65` explanatory words for review.
- **Slide-level balance checklist & deck rhythm:**
  - Does one clear visual anchor lead the eye within 2 seconds?
  - Are card interiors and lower slide bands balanced without awkward dead voids?
  - Across `contact-sheet.png`, does the deck alternate visual density naturally (high-visual hero → analytical plot → Dual-Donut / equation / 3D cutaway → climax) instead of repeating the same grid or placing **two consecutive vertical bar charts** back-to-back?
  - **Orphan-word check (v5.0):** Inspect high-res PNGs (`slide-NN.png`) for isolated trailing words wrapped onto an extra line inside narrow KPI cards or chart legends; widen the text box or tighten the label immediately.
  - **Rounded-card corner hygiene (v5.0):** Never place a full-width sharp `rect` flush across the top edge of a `roundRect` card (its 90° corners protrude past the rounded radius). Always inset accent bars (`x + 0.24`, `y + 0.18`, short width `0.48–0.60 in`) or style via clean card border color.
  - **Data provenance transparency on closing slides (v5.0):** When rounding simulation outputs to commercial equipment sizing (e.g., `~7 kW` chiller from `6,2 kW` computed load), always display the exact raw computed value directly underneath in subtle muted text (`Calcul HAP : 6,2 kW + marge 10–15 %`) so the jury sees full arithmetic honesty at a glance.

---

## 3. Living 3D Physical GIFs & Surgical In-Place Splicing (v5.0)
- **Zero-text 3D cutaways + particle physics (`scripts/generate-physical-gif.py`):** Render clean isometric/cutaway 3D visuals on pure `#FFFFFF` with **zero baked text** (so every label stays 100 % editable in PowerPoint), run `--grid` to inspect exact pixel coordinates, then synthesize smooth comet-tail particle streams, pulsing sensor LEDs, and vapor/mist emitters (`--config`, shared 256-color palette, zero codec, PDF-safe Frame 0).
- **Psychrometric & parametric curve sets:** Always include target highlight levels inside the plotted curve family (e.g., `rh_levels = sorted(set([20, 40, 50, 60, 80, 100, highlight_rh]))`) so a highlighted `45 %` or `50 %` curve is never accidentally omitted.
- **Surgical OOXML splicing for user-edited `.pptx` decks:** When revising 1–2 slides of a deck the user has already edited manually in PowerPoint, rebuild only the modified slide(s) and splice `ppt/slides/slideN.xml`, `ppt/slides/_rels/slideN.xml.rels`, and any new `ppt/media/*` assets into the existing ZIP archive (preserving untouched slides and `<p:transition>` Morph XML byte-for-byte). To remove obsolete slides safely while keeping internal `ppaction://hlinksldjump` annex links valid, delete them via PowerPoint COM (`$pres.Slides.Item(N).Delete()`), which auto-remaps slide relationships.

---

## 4. Surfaces, Typography & Semantic Tokens
- **Light surfaces only:** Bright, projector-ready canvases (`#FFFFFF`, `#F5F5F7`, `#FAF8F5`, `#F8FAFC`, `#F4F6F9`, `#EDF2F7`); flat hairline borders (`0.5–0.75 pt`); **zero drop shadows**.
- **Typography:** `Segoe UI` (verified on Windows; fallbacks `Aptos → Inter → Calibri`), `Consolas` (code), `Cambria Math` (native editable math). Respect grammatical sentence case (no arbitrary ALL CAPS), proper subscripts/Greek symbols, non-breaking spaces before SI units, and typographic arrows (`→`, `↔`).
- **Semantic colors (globally consistent per deck):** Blue/teal/green = target, pass, or optimized state; coral-red = loss, fault, or overshoot; amber = caution, assumption, or uncertainty; neutral slate = baseline/reference.
