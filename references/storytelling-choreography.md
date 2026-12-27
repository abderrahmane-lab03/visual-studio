# Visual Studio (v4.0) — Storytelling Rhythm & Click Choreography

## 1. Narrative Arc & Rhythm Map (`rhythm_map`)

Every presentation planned via `scripts/plan-deck.mjs` stores a `rhythm_map` inside `project-design-brief.json` assigning each slide:

| Narrative Role | Purpose in the Talk | Typical Visual Density |
|---|---|---|
| `hook` | Clean title/cover or opening real-world engineering anchor | `visual-hero` |
| `tension` | Problem framing, energy loss, or gap to solve | `balanced-diagram` |
| `mechanism` | Physical geometry, system architecture, governing equations | `balanced-diagram` |
| `evidence` | Quantitative plots, parametric curves, scenario charts, tables | `analytical-dense` |
| `climax` | Headline savings, ROI, or decisive comparative result | `visual-hero` |
| `nuance` | Limitations, uncertainty, operating envelope, caveats | `balanced-diagram` |
| `synthesis` | Substantive engineering conclusion & actionable next steps | `balanced-diagram` |

### Pacing Guardrail
- Never place **`>= 3` consecutive `analytical-dense` slides** in a row without inserting a `visual-hero` or `balanced-diagram` breather.
- Never repeat the same visual composition on consecutive slides unless intentionally comparing two states side-by-side.

---

## 2. Restrained, Manual Click-Only Choreography

Animations exist to **pace the audience's eyes**, never to decorate text.

### Core Rules
1. **Manual click ONLY (`AdvanceOnClick = true`, `AdvanceOnTime = false`):** Zero auto-advance timers, zero timed builds. The presenter controls every beat with the clicker or arrow key.
2. **Immediate framing:** Titles, kickers, footers, and static context appear immediately when the slide opens.
3. **Purposeful restraint (`0` or `1–4` click beats per slide):**
   - **Cover, Plan, KPI-only, and text-only slides:** `0` clicks (clean immediate display — never micro-animate individual bullet points or text boxes).
   - **Plots, diagrams, and tables:** `1–4` purposeful click beats revealing primary visual evidence (e.g., `[CLIC 1]` shows the diagnostic curve, `[CLIC 2]` shows the comparison table).
   - **Native PowerPoint bar/column charts (`slide.addChart`):** Expand via `ByCategory` (`<a:bldChart bld="category"/>`) so each bar/percentage reveals on click (`[CLIC 1]` bar 1, `[CLIC 2]` bar 2, etc.).
   - Reserve **Matplotlib** for continuous scientific curves ($C_p(\lambda,\beta)$, $H(Q)$) or FEA plots; use native PowerPoint charts for discrete bar/column comparisons.

### Allowed vs. Banned Effects
- **Allowed:** Subtle `Fade`, clean directional `Wipe` (left-to-right for flows/curves, bottom-to-top for bars), `Appear`, subtle slide transitions (`Fade` / gentle `Push`), and **creative native Morph (`transition: "morph"` + `!!name` pairs)**.
- **Banned:** `Bounce`, `Spin`, `Swivel`, `Zoom` chaos, or chaotic `Fly` entrances.

---

## 3. Creative Morph Choreography (Apple Keynote Magic Move Style)

Do **not** limit transitions to flat fades or simply sliding an image left/right. Use `morphElements` with shared `"morphId": "!!<name>"` across consecutive `"transition": "morph"` slides to guide the audience's eye organically:

| Creative Morph Pattern | How It Works (`morphElements` + `!!name`) | Best Engineering Use Case |
|---|---|---|
| **Traveling Focus Contour** (`!!focus_frame`) | A hollow rounded contour (`fill: "none"`, `borderColor: accent`, `borderPt: 2.0`) wraps paragraph/card #1 on Slide A, then glides and resizes smoothly onto paragraph/card #2 on Slide B. | Walking through a 2–3 step physical argument, comparing hypotheses, or stepping through an equation's terms. |
| **Subsystem Zoom Frame** (`!!subsystem_box`) | A thin highlight frame circles one block of an architecture schematic (e.g., *RSC/GSC* or *Vanne de laminage*) on Slide A and expands into the main content container on Slide B. | Moving from global system overview to a deep-dive subsystem slide. |
| **Metric-to-Climax Continuity** (`!!climax_rail`) | An accent bar or badge anchored beside a comparison metric on Slide A smoothly glides and expands into the central climax callout on Slide B. | Transitioning from a before/after table or split into a headline KPI/ROI slide. |
| **Gliding Roadmap Marker** (`!!phase_dot`) | A subtle accent pill/underline moves horizontally across numbered section steps from one chapter to the next. | Multi-part academic defenses or multi-phase industrial audits. |

*Rule:* Keep Morph elements restrained (`1–2` paired `!!` elements per transition, `0.75–0.85 s` duration, manual click only) so the motion clarifies structure without ever looking gimmicky.

---

## 4. Presenter Rehearsal Cue Sync (`[CLIC N]`)

`scripts/generate-rehearsal.py` embeds `[CLIC 1]`, `[CLIC 2]`, `[CLIC 3]` cues inside `rehearsal-guide.md` aligned to each slide's actual animated visual beats or native `ByCategory` chart categories, so the presenter knows the exact sentence where to press the clicker.
