# Visual Studio (v4.4) — Adaptive Presentation Modes

Set `meta.mode` in `deck.json` and `--mode` in `scripts/plan-deck.mjs` to tailor structure, cover rules, density, and rehearsal tone:

| Mode (`meta.mode`) | Default Narrative Arc | Cover & Plan Rules | Closing & Annexes |
|---|---|---|---|
| `academic-defense` | Cover → Plan → Context/Specs → Physics/Equations → Architecture → Results → Limitations → Conclusion | Official 3-column UAE/ENSAH logo header (Slide 1 only, zero stats/charts) + Slide 2 Plan (`17-plan`) | Substantive Conclusion + optional hidden `show="0"` Q&A annexes |
| `industrial-energy-audit` | Cover → Baseline Losses → Diagnostic Curve → Before/After → ROI Climax → Field Validation → Conclusion | Clean light editorial cover with real plant photo; Plan optional | Substantive Conclusion + optional hidden Q&A annexes |
| `design-review` | Cover → Requirements → Architecture → Design Decisions → Verification/FEA → Risks → Recommendations | Engineering project cover with real CAD/FEA hero; Plan optional | Prioritized sign-off & action roadmap |
| `scientific-briefing` | Cover → Research Question → Methodology → Quantitative Findings → Uncertainty → Implications | Clean monograph cover; Plan optional | Technical synthesis & open validation items |
| `executive-briefing` | Cover → Decision Required → Evidence → Options → Risks → Recommendation | Crisp KPI-free cover; concise 6–9 slide arc | Clear go/no-go decision summary |
| `educational` | Cover → Core Concept → Governing Equations → Worked Example → Visual Intuition → Summary | Clean instructional cover; optional Plan | Key takeaways & formula sheet |

**Universal rules across all modes:** 100% light canvas (`luminance >= 0.85`), **short nominal objective titles (`2–6 words`, `<= 50 chars`, 1 line — zero conjugated sentence-titles or marketing slogans)**, Slide 2 Plan = **feuille de route (`<= 6` axes max, never a granular *sommaire*)**, minimalist ***"Merci pour votre attention"*** (`18-thank-you`, unnumbered / **hors calcul** — e.g. 12 planned slides → 13th slide is Thank You) after the Conclusion, zero dedicated `Sources`/`Traçabilité` closing slides, hidden internal provenance tags, and manual click-only animations.
