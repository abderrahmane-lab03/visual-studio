# Visual Studio (v4.1) — QA & Visual Verification Report

**Verified Deliverables:**
1. `examples/nrel-5mw-dfig/NREL-5MW-DFIG-Demo.pptx` — 10 visible slides, 16:9 widescreen, French, `academic-defense` (`keynote-light`)
2. `examples/y12-pumping-audit/Y12-Pumping-Audit.pptx` — 7 visible slides + 1 hidden Q&A annex (`show="0"`), 16:9 widescreen, French, `industrial-energy-audit` (`industrial-contrast`, warm alabaster `#FAF8F5`)

**Environment:** Windows · Node `v26.15.1` · npm `11.21.3` · Python `3.13.17` · Microsoft PowerPoint (`Office16\POWERPNT.EXE` COM)

---

## 1. Executed Verification Matrix (`PASS / FAIL / BLOCKED / NOT TESTED`)

| Check / Test Suite | Status | Evidence / Detail |
|---|---|---|
| Node pattern, schema & `imageSlot` tests (`tests/patterns.test.mjs`) | **PASS** | `6 / 6` tests passed (`0` fail) |
| Python pipeline & v4.1 unit tests (`tests/test_pipeline.py`) | **PASS** | `7 / 7` tests passed (9 SVGs, science checks, brief-first planner, 20-min rehearsal, duplicate `cNvPr` / dangling `spid` negative test, GIF light-canvas & size test, Y-12 v4.1 matrix) |
| Zero-Repair OOXML Integrity (`audit-pptx.py`: `cNvPr`, `spid`, `.rels`, `mc:AlternateContent`) | **PASS** | NREL: `0` dup `cNvPr`, `0` dangling `spid`, `0` broken rels · Y-12: `0` dup `cNvPr`, `0` dangling `spid`, `0` broken rels |
| Native PowerPoint COM Morph (`!!name`) transitions | **PASS** | Verified on `Y12-Pumping-Audit.pptx` Slide 4 → 5 (`!!y12_accent_rail`): Office16 COM emitted valid `<p159:morph>` OOXML with `0` auto-timers |
| Zero-Codec Looping Scientific GIFs (`scripts/generate-sim-gif.py`) | **PASS** | `nrel_cp_pitch_sweep.gif` (`53` frames @ `14 fps`, `478.5 KB`) & `y12_pump_affinity_shift.gif` (`56` frames @ `14 fps`, `615.9 KB`), luminance `>= 0.85` |
| Hidden Jury Q&A Annexes (`show="0"`) & solid-fill jump buttons | **PASS** | Y-12 Slide 8 (`show="0"`, skipped in normal PDF export) + bidirectional solid-fill jump links (`Slide 7 ↔ Slide 8`) verified in OOXML |
| NREL 5 MW DFIG full v4.1 OOXML & rulebook audit (`audit-pptx.py`) | **PASS** | `26 / 26` active checks PASS (`0` errors, `0` warnings; `10` slides, `353` shapes, `8` images, `2` native charts, `2` tables) |
| Y-12 Pumping Audit full v4.1 OOXML & rulebook audit (`audit-pptx.py`) | **PASS** | `28 / 28` checks PASS (`0` errors, `0` warnings; `8` slides = `7` visible + `1` hidden, `179` shapes, `4` images including GIF) |
| Storytelling deck rhythm (`rhythm_map`, `max_dense_streak < 3`) | **PASS** | NREL: `10` slides (`max dense streak = 1`) · Y-12: `8` slides (`max dense streak = 1`) |
| Light-canvas (`>= 0.85` luminance) & WCAG contrast | **PASS** | `18 / 18` slides verified 100% light canvas (`0` contrast errors) |
| Native PowerPoint animations (manual click-only + `ByCategory` bars) | **PASS** | NREL: `4` timed slides (`7` base beats + `2` `ByCategory` native charts), `0` auto-timers · Y-12: `2` timed slides, `1` Morph, `1` hidden, `0` auto-timers |
| Cross-project & intra-deck anti-clone audit (`--compare-dir examples`) | **PASS** | `max_jaccard = 0.15` between NREL & Y-12; `0` intra-deck clones |
| PowerPoint COM PDF + PNG + contact-sheet render & visual inspection | **PASS** | Both `contact-sheet.png` grids visually inspected and verified clean (Slide 8 hidden annex skipped cleanly in normal Y-12 export) |
| LibreOffice (`soffice`) fallback renderer | **NOT TESTED** | `soffice` is not installed on this Windows machine (native PowerPoint COM verified) |

---

## 2. What Was Added in v4.1
1. **Zero-Repair OOXML Validator (`scripts/audit-pptx.py`):** Per-slide unique `p:cNvPr/@id`, dangling `<p:timing>` `p:spTgt/@spid`, `.rels` target integrity, and `<mc:AlternateContent>` (3D) bounding-box overlap awareness.
2. **Native PowerPoint COM Morph (`!!name`):** Declarative `"transition": "morph"` + `"morphAnchor"` (`objectName: "!!..."`) in `build-deck.mjs` and `ppEffectMorphByObject = 3954` in `apply-animations.ps1`, verified in saved OOXML.
3. **Looping Scientific GIF Engine (`scripts/generate-sim-gif.py`):** Reusable Matplotlib + Pillow generator (`cp_pitch_sweep`, `pump_affinity_shift`) enforcing `>= 0.85` light canvas, French decimal commas, and `<= 2.5 MB` size, with GIF aspect-ratio detection in `_shared.mjs`.
4. **Hidden Jury Q&A Annexes (`show="0"`) & Solid-Fill Jump Buttons:** `addJumpButton` in `templates/layout-primitives.mjs`, `SlideShowTransition.Hidden = -1` in `apply-animations.ps1`, and visible-only footer/closing validation in `audit-pptx.py`.

---

## 3. Honest Limitations
- **Fonts:** `Aptos` and `Inter` are not installed on this Windows machine; `Segoe UI` (installed) is used with zero substitution in PowerPoint COM.
- **Scientific validation boundary:** `verify-science.py` confirms arithmetic and dimensional consistency; full scientific validation against Jonkman et al. (2009) / OpenFAST transient time-series remains pending.
- **Subjective art direction:** Automated checks catch gross imbalance, OOXML corruption, and cloning, but human visual inspection of `contact-sheet.png` remains mandatory for every deck.
