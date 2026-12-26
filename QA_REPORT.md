# Visual Studio (v3.1) — QA & Visual Verification Report

**Verified Deliverables:**
1. `examples/nrel-5mw-dfig/NREL-5MW-DFIG-Demo.pptx` — 10 slides, 16:9 widescreen, French, `academic-defense` (`keynote-light`)
2. `examples/y12-pumping-audit/Y12-Pumping-Audit.pptx` — 7 slides, 16:9 widescreen, French, `industrial-energy-audit` (`industrial-contrast`, warm alabaster `#FAF8F5`)

**Environment:** Windows · Node `v26.15.1` · npm `11.21.3` · Python `3.13.17` · Microsoft PowerPoint (`Office16\POWERPNT.EXE` COM)

---

## 1. Executed Verification Matrix (`PASS / FAIL / BLOCKED / NOT TESTED`)

| Check / Test Suite | Status | Evidence / Detail |
|---|---|---|
| Node pattern, schema & `imageSlot` tests (`tests/patterns.test.mjs`) | **PASS** | `6 / 6` tests passed (`0` fail) |
| Python pipeline & multi-project CLI tests (`tests/test_pipeline.py`) | **PASS** | `5 / 5` tests passed (9 SVGs XML-valid, science checks, brief-first planner, 20-min rehearsal, QA matrix) |
| Independent physics & unit recalculation (`scripts/verify-science.py`) | **PASS** | `9 / 9` NREL checks passed (`R_hub=1.5 m`, `A=12469 m²`, `λ=7.002`, `P_vent=11.31 MW`, `S2 +12.8 %`) |
| NREL 5 MW DFIG full OOXML & theme audit (`audit-pptx.py`) | **PASS** | `18 / 18` checks PASS (`0` errors, `0` warnings; `10` slides, `353` shapes, `8` images, `2` tables) |
| Y-12 Pumping Audit full OOXML & theme audit (`audit-pptx.py`) | **PASS** | `18 / 18` checks PASS (`0` errors, `0` warnings; `7` slides, `156` shapes, `3` images, `0` tables) |
| Adaptive visual balance (body occupancy) (`audit-pptx.py`) | **PASS** | NREL: `0` advisory warnings · Y-12: `0` advisory warnings (clipped body-zone coverage check) |
| Explanatory prose density (`~25–45w` target, `>65w` warn) (`audit-pptx.py`) | **PASS** | NREL: `0` advisory warnings · Y-12: `0` advisory warnings |
| Cross-project anti-clone similarity (`--compare-dir examples`) | **PASS** | `max_jaccard = 0.15` between NREL and Y-12 (`0` warnings; distinct themes, palettes & custom layouts) |
| Light-canvas enforcement & luminance contrast (`audit-pptx.py`) | **PASS** | `100%` light canvases verified across all `17` slides (`rel_luminance >= 0.50`, `0` contrast errors) |
| Native PowerPoint animations (manual click-only + `ByCategory` bars) | **PASS** | NREL: `4` timed slides (`7` base beats + `2` native charts expanded bar-by-bar), `0` auto-timers · Y-12: `2` timed slides, `0` auto-timers |
| Real PDF media extraction (`scripts/extract-pdf-assets.py`) | **PASS** | Real wind-turbine & pump-station photos extracted and placed on Slide 1 of both decks (`0` cover placeholders) |
| PowerPoint COM PDF + PNG + contact-sheet render & visual inspection | **PASS** | Both `contact-sheet.png` grids rendered at 1080p and visually verified |
| LibreOffice (`soffice`) fallback renderer | **NOT TESTED** | `soffice` is not installed on this Windows machine (native PowerPoint COM verified) |
| Programmatic PowerPoint Morph transitions | **BLOCKED** | `pptxgenjs` does not emit native Morph XML; smooth native `Fade` verified via PowerPoint COM |

---

## 2. Key Improvements Verified in v3.1 + Surgical Balance Update
1. **Adaptive Image–Text Balance (`references/design-system.md`):** Replaced the rigid `70–80% visual` rule with slide-type adaptive visual-area targets (`Cover/Transition: 75–90%`, `Concept/Architecture: 50–70%`, `Results/Comparisons: 40–65%`, `Methodology/Equations: 25–50%`, `Parameter Tables: 20–45%`, `Conclusions: 50–75%`), a 4-step reading hierarchy, and a `~25–45` explanatory prose words guideline.
2. **Non-Brittle Balance Audits (`scripts/audit-pptx.py`):** Added advisory checks for clipped body-zone visual occupancy (`< 22%` dead-space warning) and explanatory body prose density (`> 65` words warning) while deduplicating overlapping anti-generic/integrity wording.
3. **Real Source Media & Typography:** Replaced `"Image à insérer"` placeholders with extracted real PDF photos on both covers, enabled French decimal commas in Matplotlib charts, and rendered crisp stacked equations on NREL Slides 4–5.
4. **Cross-Project Creative Diversity:** Proven via two distinct decks (`academic-defense` vs `industrial-energy-audit`, `keynote-light` vs `industrial-contrast` warm alabaster, `max_jaccard = 0.15`).

---

## 3. Honest Limitations
- **Fonts:** `Aptos` and `Inter` are not installed on this Windows machine; `Segoe UI` (installed) is used with zero substitution in PowerPoint COM.
- **Scientific validation boundary:** `verify-science.py` confirms arithmetic and dimensional consistency; full scientific validation against Jonkman et al. (2009) / OpenFAST transient time-series remains pending.
- **Subjective art direction:** Automated occupancy and prose checks catch gross imbalance, but human visual inspection of `contact-sheet.png` remains mandatory for every deck.
