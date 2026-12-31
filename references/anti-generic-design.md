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
- **Zero AI-template clichés (v5.0):**
  - **No thick vertical colored left-accent bars (`0.05–0.10 in`):** Classic Gamma/Notion/AI-deck tell. Use clean typographic hierarchy, subtle card borders, or thin `0.75 pt` horizontal gray hairlines instead (flagged as `WARN` by `audit-pptx.py`).
  - **No sharp full-width colored top strips on rounded cards:** Sharp 90° corners protrude past rounded corners and look template-generated.
  - **No redundant tiny colored dashes inside cards** that already carry a colored number badge or icon, and no unnecessary floating colored bars over header dividers.
  - **No pill-badge overload (`<= 2` outlined rounded pills per slide):** Render card section headers as clean borderless colored kickers (`10.5–11 pt` bold) instead of outlined pill boxes.
  - **No orphan trailing words on titles or legends:** Keep proper names together with non-breaking spaces (`Al\u00A0Hoceïma`) and inspect rendered PNGs to eliminate awkward 1-word trailing lines.
  - **Keep titles 100 % faithful to slide content:** If a section (e.g., *Perspectives*) is removed, update the slide title accordingly (*Conclusion*).
- **Zero dark backgrounds:** 100% light canvases (`luminance >= 0.85`) and WCAG AA text contrast (`>= 4.5:1`).

