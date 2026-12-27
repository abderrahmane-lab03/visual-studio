# Visual Studio (v4.1) — Anti-Generic Design Gate

## 1. Visual Craft Benchmarks
- **Apple Keynote:** Visual restraint, generous breathing room, crisp typography, zero gratuitous chrome.
- **NASA Technical Briefings:** Unambiguous system boundaries, directional energy/signal flow, labeled operating envelopes.
- **MIT Scientific Figure Guidance:** Publication-grade plots with direct on-curve annotations, readable presentation-scale axes, and SI units.
- **Industrial Design Portfolios:** Evidence-led asymmetric splits, real photography/CAD, and varied rhythm across slides.

## 2. Hard Rejections (Enforced by `scripts/audit-pptx.py`)
- **Zero raw-shape clipart:** Never draw stick-figure turbines, yellow circle suns, or decorative icons with PowerPoint rectangles/ellipses.
- **Zero template cloning:** Neither cross-project (`max_jaccard` vs prior decks) nor intra-deck (`>= 3` slide pairs at `>= 0.78` Jaccard).
- **Zero boxed-grid fatigue:** Boxed card grids must stay `<= 35%` of slides; decks of `>= 8` slides must use `>= 4` distinct composition families.
- **Zero hollow slides:** `>= 2` slides with `< 18%` body occupancy fail QA; decks with `>= 5` slides must contain `>= 2` real visuals (plots, diagrams, photos, or native charts).
- **Zero generic titles:** Replace *"Introduction"*, *"Résultats"*, *"Méthodologie"*, or *"Conclusion"* with evidence-based insight headlines.
- **Zero dark backgrounds:** 100% light canvases (`luminance >= 0.85`) and WCAG AA text contrast (`>= 4.5:1`).

