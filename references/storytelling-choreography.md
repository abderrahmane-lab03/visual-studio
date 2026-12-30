# Visual Studio (v5.0) — Storytelling Rhythm, Invisible Morph & Zero-Memorization Choreography

## 1. Narrative Arc & Rhythm Map (`rhythm_map`)

Every presentation planned via `scripts/plan-deck.mjs` stores a `rhythm_map` and a `morph_chain` inside `project-design-brief.json` assigning each slide:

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

## 2. Restrained, Manual Click-Only Choreography & Morph Click Economy

Animations exist to **pace the audience's eyes**, never to decorate text.

### Core Rules
1. **Manual click ONLY (`AdvanceOnClick = msoTrue`, `AdvanceOnTime = msoFalse`):** Zero auto-advance timers, zero timed builds. The presenter controls every beat with the clicker or arrow key.
2. **Immediate framing:** Titles, kickers, footers, and static context appear immediately when the slide opens.
3. **Strict click economy on Morph slides (`0` to `2` internal clicks max):**
   - When a slide arrives via **Morph (`0.75 s`)**, **never add static entrance animations on text boxes**.
   - Reserve internal clicks strictly for high-value causal reveals:
     - `BySeries` / `ByCategory` (`<a:bldChart bld="category"/>`) on native editable PowerPoint charts,
     - `Wipe Right` (from left to right) on temporal curves or physical flows,
     - or **1** final synthesis banner.
   - `audit-pptx.py` alerts whenever a Morph-arriving slide exceeds `3` superfluous internal clicks.
4. **Standard non-Morph slides (`0` or `1–4` click beats max):**
   - **Cover, Plan, Thank-You, Hidden Q&A Annexes, KPI-only, and text-only slides:** `0` clicks (clean immediate display — never micro-animate individual bullet points or text boxes).
   - Reserve **Matplotlib** for continuous scientific curves ($C_p(\lambda,\beta)$, $H(Q)$) or FEA plots; use native PowerPoint charts for discrete bar/column comparisons.

### Allowed vs. Banned Effects
- **Allowed:** Continuous **Invisible Morph (`transition: "morph"`, `0.75 s`)**, subtle `Fade`, clean directional `Wipe` (`Wipe Right` for flows/curves, `Wipe Up` for bars), `Appear`.
- **Banned:** `Bounce`, `Spin`, `Swivel`, `Zoom` chaos, or chaotic `Fly` entrances.

---

## 3. Continuous Morph Chain & « Invisible Transitions » (`!!name` Pivots)

Use `addMorphProgressBar` (`templates/layout-primitives.mjs`) and shared `!!` object names across consecutive `"transition": "morph"` slides (`0.75 s`, `AdvanceOnClick = msoTrue`, `AdvanceOnTime = msoFalse`) so the deck flows like a single continuous visual canvas:

| Morph Continuity Pattern | Shared Pivot (`!!name`) | Engineering Storytelling Purpose |
|---|---|---|
| **Continuous Section Progress Cursor** | `!!nav_cursor` | Discreet `2 pt` top bar via `addMorphProgressBar` whose active segment glides smoothly from section `01 → 02 → … → N`. |
| **Context Zoom → Detail** | `!!context_anchor` | System overview anchor zooms smoothly into a subsystem deep-dive container. |
| **Global View → Decomposition** | `!!chart_frame` | Fixed chart container stays locked in place while the analytical breakdown evolves inside/beside it. |
| **Symmetric Comparison A ↔ B** | `!!visual_card` + `!!step_1..N` | Left/right spatial swap for paired regimes (e.g. summer/winter, before/after, baseline/optimized). |
| **Quantified Problem → Action Lever #1** | `!!problem_kpi` | Headline diagnostic loss metric glides directly into the first corrective engineering lever. |
| **Final Condensation** | `!!condense_1..4` | Multiple result or recommendation cards condense cleanly into a single horizontal takeaway banner on the Conclusion slide. |
| **Conclusion → Thank-You** | `!!annex_1..N` | Solid-fill Q&A annex jump buttons glide cleanly from Conclusion onto the closing *Merci pour votre attention* slide. |
| **Traveling Focus Contour** | `!!focus_frame` | Hollow rounded contour (`fill: "none"`, `borderPt: 2.0`) glides from block #1 to block #2 across consecutive slides. |

*Automatic Planning:* `scripts/plan-deck.mjs` automatically detects these consecutive transitions and emits a `morph_chain` + `morph_policy` in `project-design-brief.json`.

---

## 4. Progressive Block Masking, 1:1 Notes Sync & Zero-Memorization Coaching (v5.0)

To prevent the audience from reading ahead and eliminate rote-memorization stress for the presenter:
1. **State 0 (`[À L'ÉCRAN]`):** When a content slide opens, show **only** the title + the first anchor block (or Morph pivot arriving from the previous slide). Keep every subsequent block **hidden** until its manual click (`msoAnimTriggerOnPageClick` on the block's first shape + `msoAnimTriggerWithPrevious` on all of its sub-elements).
2. **1:1 Notes–Clicks Contract (`slide.addNotes` / `clickScript` & `rehearsal-guide.md`):**
   - Start each slide with a crisp **`🧠 IDÉE CLÉ : <1 memorable takeaway sentence>`** (`slide.keyIdea` or `clickScript.keyIdea`) — this automatically builds the top-of-guide **« Le film complet en N phrases »**.
   - Follow with `[À L'ÉCRAN : <visible State 0 anchor>]` and **1 short natural spoken sentence** to deliver before clicking.
   - Prefix every click beat with `👉 [CLIC N → Affiche : <exact block revealed>]` followed by **1–2 concise conversational sentences** — never reciting tables or exact decimals already visible on screen.
   - `scripts/audit-pptx.py` automatically verifies that the number of `[CLIC N]` markers in each slide's Speaker Notes is **strictly equal (`1:1`)** to the number of `clickEffect` triggers in `<p:timing>` — zero drift between script and animations.
3. **Domain-Specific Jury Q&A & Pacing Calibration (`scripts/generate-rehearsal.py`):**
   - Populate `slide.juryQA` (or deck-level `deck.juryQA`) and optional `deck.keyNumbers` in `deck.json` so `rehearsal-guide.md` produces a 100 % domain-matched **« Chiffres clés à connaître »** anti-blanking cheat sheet and realistic jury Q&A, calibrated to `target_min` (~125 words/min + 15 % live click/pause buffer).
