# Apple Keynote Engineering Design System

Single source of truth: [`templates/design-tokens.json`](../templates/design-tokens.json).

## 1. Canvas & 12-Column Grid
- **Aspect ratio:** 16:9 widescreen (`13.333 in × 7.5 in`).
- **Outer margins:** `0.65 in` left/right (`contentWidth = 12.033 in`), `0.45 in` top, `0.35 in` bottom.
- **Vertical zones:**
  - **Header zone (`y = 0.38–1.38 in`):** Uppercase semibold phase kicker (`10 pt`, `#0071E3`) + insight headline (`24 pt` bold, `#1D1D1F`) + subtle `0.5 pt` hairline divider (`#E5E5EA`).
  - **Slide 1 Academic Cover (always on first slide in `academic` mode):** Strictly objective text layout: (1) 3-column institutional banner with `references/logo/uae logo.png` (left), centered 4-line block (*Université Abdelmalek Essaadi*, *École Nationale des Sciences Appliquées d'Al Hoceïma*, *Département : Génie Civil, Énergétique et Environnement*, *Filière : Génie Énergétique et Énergies Renouvelables*), and `references/logo/ensah logo.png` (right); (2) **main title only** (no kicker, subtitle prose, or KPI cards) with optional clean visual; (3) bottom metadata strip (`PRÉSENTÉ PAR` | `ENCADRÉ PAR` | `ANNÉE UNIVERSITAIRE`). Configured as default in `templates/design-tokens.json` (`academicHeader`).
  - **Body zone (`y = 1.52–6.84 in`, height `5.32 in`):** Visual-first area targeting 70–80% visual density (charts, vector schematics, KPI heroes, structured equations, comparison cards).
  - **Footer zone (`y = 7.02–7.32 in`):** Thin provenance/source attribution on left (`8.5 pt`, `#86868B`) and sequential slide number (`01 / 10`) on right.

## 2. Surfaces & Elevation
- **Slide canvas:** Apple off-white `#F5F5F7` (or pure white `#FFFFFF` on cover/equation spotlight).
- **Cards:** Pure white `#FFFFFF` with rounded corners (`0.12 in`) and ultra-subtle `0.75 pt` hairline border (`#D2D2D7`).
- **Zero drop shadows:** Never add PowerPoint shadows, glows, bevels, or 3D extrusions.

## 3. Typography & Technical Notation
- **Font hierarchy:** Auto-resolved for Windows compatibility: `Segoe UI` (verified installed on Windows) with documented fallback priority `Aptos → Segoe UI → Inter → Calibri`. Monospace: `Consolas`. Math: `Cambria Math` (or 300 DPI Matplotlib/mathtext PNGs).
- **Scale:** Cover title `36 pt`, Hero KPI `46 pt`, Card KPI `30 pt`, Slide title `24 pt`, Card title `13.5 pt`, Body/labels `11.5 pt`, Table `10.5 pt`, Kicker `10 pt`, Footer `8.5 pt`.
- **Technical notation rules (enforced by QA):**
  - Never write raw underscores in visible prose (`T_wall`, `P_élec`, `Q_réel`, `H_2`). Use proper Unicode subscripts or formatted superscripts/subscripts (`Tₚₐᵣₒᵢ`, `Pₑ`, `H₂`, `Cₚ,max`, `λ`, `β`, `η`, `ω`, `ρ`, `Δ`).
  - Never write raw ASCII arrows (`-->`, `->`). Use proper typographic arrows (`→`, `↔`, `▲`, `▼`).
  - Use non-breaking spaces before SI units and `%` (`5 MW`, `11,4 m/s`, `+12,8 %`).

## 4. Semantic Color Tokens (Globally Locked)

| Semantic Role | Hex | Light Tint | Usage |
|---|---|---|---|
| **Primary Technical Accent** | `#0071E3` | `#E8F2FC` | Kickers, key curves, active control paths, primary metrics |
| **Secondary Engineering Teal** | `#0A7E8C` | `#E6F4F6` | Secondary variables (e.g., pitch angle $\beta$, secondary loops) |
| **Positive / Pass / Optimized** | `#1D8348` | `#EAF6EE` | Verified targets, energy savings, MoS pass, safe margins |
| **Negative / Loss / Overshoot / Fail** | `#C93B3B` | `#FCECEC` | Power overshoot (`5,64 MW`), throttling losses, MoS fail |
| **Caution / Assumption / Limit** | `#B76E00` | `#FDF4E3` | Modeling limits, unverified inputs, operating caveats |
| **Baseline / Reference** | `#6E6E73` | `#F0F0F3` | Baseline systems, reference thresholds, Betz limit line |

## 5. Explicitly Banned Anti-Patterns
1. AI-generated raster diagrams for physical systems or thermodynamic cycles.
2. Wrong chart types (smoothed lines for categorical shares; treemaps for time phases).
3. Consecutive full-slide tables (table fatigue) or heavy black table gridlines.
4. Semantic color flips between slides.
5. Canva decorative clutter (rainbow ribbons, diagonal stripes, dropdown icons, clip-art).
6. Leftover template strings (`Larana`, `Lorem`, `TODO`, `TBD`, `{{...}}`) or skipped/duplicate numbering.
