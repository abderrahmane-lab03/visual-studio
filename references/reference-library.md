# Visual Studio (v4.1) — Engineering Reference-Learning Library

Curated reusable composition principles extracted from the audited engineering reference corpus (see [reference-audit.md](./reference-audit.md) for detailed page-level findings). Never copy third-party branding or clone copyrighted slides.

| Pattern Category | Source Inspiration | Visual / Technical Strengths to Adopt | Pitfalls to Avoid |
|---|---|---|---|
| **Diagnostic Curves** | Y-12 Pumping `H(Q)` & NREL `C_p(λ, β)` | Direct on-plot callouts (`ΔH = 227 ft`, Betz limit `0,5926`), French decimal commas, crisp legends | Clipped axis labels, colliding text boxes, wrong units |
| **Small-Multiples Dashboard** | RSCE 6-panel comparison | Compact delta pills (`−60 %`, `+12,8 %`), unified semantic palette, clean footer attribution | Flipping red/green semantics between slides |
| **Before / After Split** | Y-12 4-pole vs 6-pole contrast | Tonal light surface contrast (`#F2EFE9` vs `#FFFFFF`) with aligned delta pills | 6–8 consecutive full-slide dense tables |
| **Operating-Regime Cards** | NREL DFIG 3-regime slip | Clear physical boundary (`s > 0`, `s = 0`, `s < 0`) paired with energy-flow schematic | Repeating 3-column cards on >35% of slides |
| **FEA / CAD + MoS Summary** | Semi-monocoque fuselage | Real high-res CAD/FEA figure paired with pass/fail Margin-of-Safety readout | AI-generated fake hardware or illegible colorbars |
| **Academic Defense Cover** | ENSAH / UAE defense format | Balanced 3-column official header, title + real photo only, bottom metadata strip | Placing charts/KPIs on Slide 1 or repeating logos on Slides 2+ |
