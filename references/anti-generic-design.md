# Visual Studio (v5.0) — Anti-Generic Design Gate

## 1. Visual Craft Benchmarks
- **Apple Keynote:** Visual restraint, generous breathing room, crisp typography, zero gratuitous chrome.
- **NASA Technical Briefings:** Unambiguous system boundaries, directional energy/signal flow, labeled operating envelopes.
- **MIT Scientific Figure Guidance:** Publication-grade plots with direct on-curve annotations, readable presentation-scale axes, and SI units.
- **Industrial Design Portfolios:** Evidence-led asymmetric splits, real photography/CAD, and varied rhythm across slides.

## 2. Hard Rejections & Title Guardrails (Enforced by `scripts/audit-pptx.py`)
- **Zero raw-shape clipart:** Never draw stick-figure turbines, yellow circle suns, or decorative icons with PowerPoint rectangles/ellipses.
- **Zero template cloning:** Neither cross-project (`max_jaccard` vs prior decks) nor intra-deck (`>= 3` slide pairs at `>= 0.78` Jaccard).
- **Zero boxed-grid fatigue & zero chart monotony (v5.0):** Boxed card grids must stay `<= 35%` of slides; decks of `>= 8` slides must use `>= 4` distinct composition families; **never place two consecutive vertical bar charts back-to-back** (vary with `19-dual-donut`, horizontal bars, curves, or living 3D cutaways — checked by `audit-pptx.py`).
- **Zero hollow slides & visual craft polish:** `>= 2` slides with `< 18%` body occupancy fail QA; decks with `>= 5` slides must contain `>= 2` real visuals (plots, diagrams, photos, or native charts). Inspect rendered PNGs for orphan single-word line wraps and avoid flush sharp rectangles overhanging rounded card corners.
- **Short, nominal & objective titles only (v4.4):** Keep every content slide title to **`2–6 words` (`<= 50 chars`, 1 single line)**, factual and neutral (e.g., *Situation énergétique du Maroc*, *Cycle psychrométrique d'été*, *Défis et perspectives*). Never use long conjugated sentence-titles or promotional/subjective wording (*« incarnent… »*, *« moteur technique… »*, *« révolutionne… »*, *« incontournable »*, *« exceptionnel »*, *« devenir un hub… »*). `audit-pptx.py` flags titles exceeding `7 words` or `55 characters` or containing promotional wording.
- **Zero dark backgrounds:** 100% light canvases (`luminance >= 0.85`) and WCAG AA text contrast (`>= 4.5:1`).

