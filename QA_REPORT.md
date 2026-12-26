# Visual Studio (v2.0) — QA & Visual Verification Report

**Target Deliverable:** `examples/nrel-5mw-dfig/NREL-5MW-DFIG-Demo.pptx` (10 slides, 16:9 widescreen, French, `academic-defense`)
**Environment:** Windows · Node `v26.15.1` · npm `11.21.3` · Python `3.13.17` · Microsoft PowerPoint (`Office16\POWERPNT.EXE` COM)

---

## 1. Pre-Upgrade File Audit (SHA-256 Baseline Hashes)

Recorded prior to v2.0 upgrade (v1 backup saved to conversation scratch directory):
- `SKILL.md`: `B38376B3EB8AD83E` · `templates/deck-schema.json`: `1D3BD9CC893E5FF6`
- `scripts/audit-pptx.py`: `F267533A66585CA8` · `scripts/apply-animations.ps1`: `28FBFBC2F6FA1CD3`
- `examples/nrel-5mw-dfig/deck.json`: `11181C8823B47A99` · `NREL-5MW-DFIG-Demo.pptx`: `6310441396088198`

---

## 2. Executed Verification Matrix (`PASS / FAIL / BLOCKED / NOT TESTED`)

| Check / Test Suite | Status | Evidence / Detail |
|---|---|---|
| Node pattern, schema & `imageSlot` tests (`tests/patterns.test.mjs`) | **PASS** | `6 / 6` tests passed (`0` fail) |
| Python pipeline unit tests (`tests/test_pipeline.py`) | **PASS** | `4 / 4` tests passed (9 SVGs XML-valid, science checks, 20-min rehearsal, QA matrix) |
| Independent physics & unit recalculation (`scripts/verify-science.py`) | **PASS** | `9 / 9` checks passed (`R_hub=1.5 m`, `A=12469 m²`, `λ=7.002`, `P_vent=11.31 MW`, `S2 +12.8 %`) |
| Project design brief & 2-concept evaluation (`scripts/plan-deck.mjs`) | **PASS** | `wind-energy`, `10` slides, `10` unique patterns, `0` consecutive repeats |
| 9-domain vector diagram engine (`scripts/generate-diagrams.py`) | **PASS** | `9 / 9` SVGs generated and parsed cleanly via `lxml` |
| 20-minute presenter rehearsal guide (`scripts/generate-rehearsal.py`) | **PASS** | `rehearsal-guide.md` generated (`10` slides, `799` note words, jury Q&A) |
| PPTX OOXML integrity & 16:9 dimensions (`audit-pptx.py`) | **PASS** | `13.333 × 7.500 in`, `10` slides, `352` shapes, `9` images, `2` tables |
| Mode-aware Plan slide check (`audit-pptx.py`) | **PASS** | `mode=academic-defense`, `requirePlan=true`, Slide 2 = `17-plan` |
| Anti-generic layout diversity & evidence headlines (`audit-pptx.py`) | **PASS** | `0` consecutive pattern repeats; all headings descriptive |
| Bounds, zero overlaps, image aspect ratios & speaker notes | **PASS** | `0` bounds/overlap/aspect errors; `10/10` slides have substantive notes |
| Zero forbidden placeholders, raw underscores, ASCII arrows & meta-tags | **PASS** | `0` violations (blocks `TODO`, `-->`, `T_wall`, `[SOURCE]`, `CALCULATED`, `VÉRIFICATION PYTHON`) |
| Native PowerPoint animations (manual click-only) | **PASS** | `9` timed slides (`41` click beats), `9` fade transitions, `0` auto-advance timers |
| Provenance manifest (`provenance.json`) | **PASS** | `10` verified entries across `SOURCE`, `CALCULATED`, `ASSUMED`, `DIGITIZED`, `ILLUSTRATIVE` |
| Layout-similarity audit vs prior deck (`--compare-pptx`) | **PASS** | `max_jaccard = 0.17` vs `Demo_Apple_Engineering_Keynote_NREL5MW_DFIG.pptx` (`0` warnings) |
| PowerPoint COM PDF + PNG + contact-sheet render & visual inspection | **PASS** | `10/10` slides (`1920×1080`) + `contact-sheet.png` visually inspected & polished |
| LibreOffice (`soffice`) fallback renderer | **NOT TESTED** | `soffice` is not installed on this Windows machine (native PowerPoint COM verified) |
| Programmatic PowerPoint Morph transitions | **BLOCKED** | `pptxgenjs` does not emit native Morph XML; smooth native `Fade` verified via PowerPoint COM |

---

## 3. Visual Inspection Fixes Applied Across Iterations
1. **Slide 5 (`nrel_cp_lambda_beta.png` & `eq_lambda.png`):** Relocated Betz limit label to open upper-left away from legend; enlarged $\lambda$ equation PNG.
2. **Slide 7 (`08-methodology-assumptions.mjs`):** Tightened Simulink feedback bus lines cleanly inside the architecture card.
3. **Slide 8 (`nrel_scenarios_s1_s4.png`):** Moved `"Cible nominale : 5,00 MW"` above S1 to eliminate collision with S4 bar label.
4. **Slide 1 & 2 & 10:** Added official UAE/ENSAH 3-column academic header + minimalist title-only cover, sequential Slide 2 Plan (`01`–`06`), and closed cleanly on Conclusion (removed forced References slide).
5. **Typography, tables & whitespace:** Removed arbitrary ALL CAPS (`.toUpperCase()`), centered all table cells with semantic highlights, stripped visible internal provenance tags (`SOURCE`/`CALCULATED`/`VÉRIFICATION PYTHON`), and vertically centered KPI cards to eliminate awkward bottom voids.
6. **XML validity bug caught by v2 test suite:** Escaped `&` characters in `scripts/generate-diagrams.py` using `xml.sax.saxutils.escape`, resolving `lxml.etree.XMLSyntaxError` across all 9 domain SVGs.

---

## 4. Honest Limitations
- **Fonts:** `Aptos` and `Inter` are not installed on this Windows machine; `Segoe UI` (installed) is used with zero substitution in PowerPoint COM.
- **Scientific validation boundary:** `verify-science.py` confirms arithmetic and dimensional consistency; full scientific validation against Jonkman et al. (2009) / OpenFAST transient time-series remains pending.
- **Subjective art direction:** Automated checks cannot fully certify aesthetic originality; visual inspection of `contact-sheet.png` remains mandatory for every deck.
