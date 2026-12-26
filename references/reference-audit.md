# Reference Corpus Audit — Visual Studio (`visual-studio`)

> **Audit scope:** Phase 0 & Phase 1 inspection of the user's real engineering presentation corpus on Windows (`C:\Users\hakuna\Downloads\`).
> **Purpose:** Separate **visual inspiration** from **technical evidence**, codify high-performing engineering slide patterns to standardize, and explicitly ban recurring visual, typographic, and scientific failure modes.

---

## 1. Resolved Reference Corpus Inventory

| # | Reference Domain | Resolved Path on Disk | Pages / Slides | Status |
|---|---|---|---|---|
| 1 | **NREL 5 MW DFIG Wind Turbine** *(primary demo source)* | `C:\Users\hakuna\Downloads\Modélisation électromécanique d'une éolienne .pdf` *(note trailing space before `.pdf`)* | 17 pages (`1440×810`) | Verified & inspected |
| 2 | **Oversized Pumping System Optimization (Y-12 Complex)** | `C:\Users\hakuna\Downloads\Optimisation Énergétique d'un Système de Pompage Surdimensionné.pdf` | 16 pages (`1440×810`) | Verified & inspected |
| 3 | **Hydrogen RSCE Engine Thermodynamic Optimization** | `C:\Users\hakuna\Downloads\Black and White Modern Education Presentation.pdf` | 20 pages (`1440×810`) | Verified & inspected |
| 4 | **Semi-Monocoque Fuselage Structural Optimization** | `C:\Users\hakuna\Downloads\fv.pdf` *(plus cover-only mixed export `Copy of Copy of wind energy.pdf`, 28 pp.)* | 24 pages (`1440×810`) | Verified & inspected |
| 5 | **Thermal Machines Operating Principle & Classification** | `C:\Users\hakuna\Downloads\Copy of PRINCIPE DE FONCTIONNEMENT ET CLASSIFICATION DES MACHINES THERMIQUES.pdf` | 21 pages (`1440×810`) | Verified & inspected |
| 6 | **Wind Energy / Dakhla Wind Farm Case Study** | `C:\Users\hakuna\Downloads\Copy of wind energy.pdf` | 28 pages (`1440×810`) | Verified & inspected |
| 7 | **Existing NREL 5 MW DFIG PPTX Demo** | `C:\Users\hakuna\Downloads\apple-engineering-keynote-designer-package\apple-engineering-keynote-designer\Demo_Apple_Engineering_Keynote_NREL5MW_DFIG.pptx` | 8 slides (`13.333×7.5 in`) | Verified & inspected |

---

## 2. High-Performing Patterns to Adopt & Standardize

1. **Apple-Style Off-White Canvas & Eyebrow Kickers** *(Y-12 Pumping, RSCE)*
   - Light neutral background (`#F5F5F7`) with near-black headline (`#1D1D1F`), restrained single semantic accent for key insight terms, and clean uppercase phase kickers (`01 / CONTEXTE`).
2. **Publication-Grade Matplotlib Diagnostic Plots with Direct Annotations** *(Y-12 p.8 `H(Q)` throttling loss `ΔH = 227 ft`; NREL p.5 `Cp(λ, β)` with Betz limit; RSCE `η vs T_wall` and `NOx vs λ`)*
   - Direct on-curve labels, clean muted gridlines, explicit units on axes, and key operating points highlighted directly on the curve rather than buried in prose.
3. **6-Panel Small-Multiples Comparison Dashboard with Delta Badges** *(RSCE p.10)*
   - Compact comparative grid pairing baseline vs. optimized metrics with semantic delta pills (`▲/▼ %`) and a unified source attribution footer.
4. **Side-by-Side FEA Contour Plots + Semantic Pass/Fail MoS Summary & Hero CAD with Inset Callout** *(Fuselage `fv.pdf`)*
   - Clean visual pairing of structural contours/CAD geometry alongside structured Margin-of-Safety (MoS) pass/fail cards and Ashby performance-index equation tables (p.10).
5. **3-Regime Operating-State Cards** *(NREL p.8 DFIG slip regimes)*
   - Three equal-width cards separating Hyposynchrone (`s > 0`), Synchrone (`s = 0`), and Hypersynchrone (`s < 0`) power flow cleanly.
6. **Clean Academic Co-Branding Cover Mode** *(Y-12 p.1, NREL p.1, Fuselage p.1)*
   - Structured university/school/department header bar (e.g., Université Abdelmalek Essaâdi — ENSA Al Hoceïma) without leaking logos or clutter onto content slides.

---

## 3. Recurring Visual & Technical Failure Modes Explicitly Banned

| Failure Mode | Observed in Corpus | Visual Studio Rule |
|---|---|---|
| **AI-generated raster physics diagrams** | Thermal Machines (broken Carnot cycles, reversed heat arrows, gibberish French: `Composants Principaus`, `Turbine a vapur`, `Travil W > 0 Entrete`, scrambled colorbars) | **Hard Ban.** Every engineering schematic must be clean native SVG, Matplotlib, or editable PptxGenJS shapes. |
| **Wrong chart types** | RSCE p.2 (smoothed line chart for categorical energy breakdown), RSCE p.4 (treemap for sequential adoption phases) | **Hard Ban.** Match chart type strictly to data topology (bars for categories, lines for continuous variables, waterfalls for energy balances). |
| **Table fatigue** | Y-12 p.9–14 (6 consecutive full-slide dense tables) | **Hard Ban.** Never place more than 1 concise table consecutively; alternate KPI heroes, grouped bars, and before/after cards. |
| **Semantic color flips** | Y-12 p.9–14 (red used for positive savings on one slide, green on another) | **Hard Ban.** Lock semantic tokens globally across the entire deck (`positive` = green/blue, `negative/overshoot` = coral-red, `caution` = amber). |
| **Generic Canva clutter & raw markup** | Thermal Machines / Dakhla / Y-12 / RSCE (`-->`, `->`, raw underscores `Q_réel`, `P_asp`, `H_2`, `T_wall`, `P_peak`, heavy black table gridlines, diagonal stripes, dropdown icons) | **Hard Ban.** Automated QA rejects `-->`, `->`, raw `_` in visible prose, heavy gridlines, drop shadows, and rainbow ribbons. |
| **Template, numbering & caption leaks** | NREL p.2 Plan (`01, 02, 04, 05, 06` — `03` skipped), NREL Fig. numbering (`Fig 1`, unnumbered, `Fig 2, 3, 5, 7, 8, 9, 10, 11, 13, 13`), NREL Section `3 → 5`, clipped `Temps [s]` on p.14–15, leftover template labels (`Larana, Inc.`), typo units (`lbn` vs `lbm`) | **Hard Ban.** Automated QA validates sequential slide/figure numbering, bounding-box clipping, and zero template placeholders. |

---

## 4. Technical & Numerical Verification Findings

### Cross-Corpus Contradictions Flagged (Do Not Propagate Unverified)
- **RSCE Hydrogen Engine:** Conflicting efficiency claims across slides (`65%` vs `50.5%` vs `50%` vs `~51%`); `P_peak ≈ 42 bar` stated in text while plotted pressure curve exceeds `50 bar`; gasoline HC/CO emissions chart used for H₂ combustion at $\lambda = 2.2$.
- **Dakhla Wind Farm (`Copy of wind energy.pdf`):** Page 17 claims *"Les données opérationnelles du parc confirment l'excellence"* for a planned/unbuilt 900 MW project — must be tagged `ASSUMED` / `UNVERIFIED` rather than `MEASURED`.
- **Fuselage (`fv.pdf`):** Unit typo `lbn` instead of `lbm`; alternate file `Copy of Copy of wind energy.pdf` mixes a fuselage cover page (p.1) with 27 wind energy slides (p.2–28).

### Primary Demo Source Audit — NREL 5 MW DFIG PDF (17 Pages)

Every parameter extracted from `Modélisation électromécanique d'une éolienne .pdf` was verified mathematically:

| Parameter | Source PDF Value (p.3–16) | Numerical / Physics Verification | Action in Demo Deck |
|---|---|---|---|
| Rated electrical power $P_{\text{nom}}$ | `5 MW` (p.3) | Matches NREL 5 MW reference (Jonkman et al., 2009) | Retain (`SOURCE`) |
| Rotor diameter $D$ / radius $R$ | `126 m` / `63 m` (p.3) | Swept area $A = \pi R^2 = 12\,468.98\text{ m}^2 \approx 12\,469\text{ m}^2$ | Retain (`SOURCE` + `CALCULATED`) |
| Blade length & Hub radius | Fig. 1 (p.3): `Longueur de pale : 61,5 m`, **`Rayon du moyeu : 3 m`** | **Error detected:** $R - L_{\text{pale}} = 63 - 61.5 = 1.5\text{ m}$. Hub **radius** is `1,5 m`; hub **diameter** is `3 m` (confirmed by Jonkman et al., 2009). | **Fix in Slide 2** + document discrepancy in speaker notes |
| Hub height $H_{\text{moyeu}}$ | `90 m` (p.3) | Matches NREL 5 MW reference | Retain (`SOURCE`) |
| Rated wind speed $v_{\text{nom}}$ | `11,4 m/s` (p.3) | At $\rho = 1.225\text{ kg/m}^3$: $P_{\text{vent}} = \frac{1}{2}\rho A v^3 = 11.31\text{ MW}$ | Retain + verify in Slide 3 (`CALCULATED`) |
| Rated rotor speed $N_r$ | `12,1 tr/min` (p.3) | $\omega_r = 2\pi(12.1)/60 = 1.2671\text{ rad/s}$; rated $\lambda_{\text{nom}} = R\omega_r / v_{\text{nom}} = 7.002$ | Retain + compute in Slide 3–4 (`CALCULATED`) |
| Gearbox ratio $G$ | `97` (p.3) | Rated generator speed $N_g = 97 \times 12.1 = 1\,173.7\text{ tr/min}$ | Retain (`SOURCE` + `CALCULATED`) |
| Peak power coefficient $C_{p,\max}$ | `0,4659` at $\lambda = 7,5,\ \beta = 0^\circ$ (p.5 Fig. 2) | Below Betz limit $16/27 = 0.5926$ ($78.6\%$ of Betz) | Retain (`SOURCE`); tag parametric curves clearly |
| Simulink architecture (p.9 Fig. 7) | `Commande de pitch` arrow points to `DFIG` block | **Physics wiring error:** Pitch angle $\beta$ acts on the **aerodynamic rotor model**, not the electrical generator. | **Fix wiring** in Slide 6 editable vector diagram |
| Simulink subsystems (p.10–13) | Figs. 8–11 present (`Wind_Profile`, `Mechanical_Drivetrain` 1-mass, `DFIG_Generator_dq`, `Pitch_Controller` & `DFIG_Torque_Controller`) | Confirmed present in PDF | Summarize accurately in Slide 6 (`SOURCE`) |
| Dynamic scenarios S1–S4 (p.14–16) | S1 (`10,6 m/s → ~4,14 MW`, $\beta \approx 0,06^\circ$); S2 (`11,4→12,0 m/s → 5,64 MW`, $\beta \approx 1,4^\circ$); S3 (`11,4→15,0 m/s` step → `~5,00 MW`, $\beta \approx 10,4^\circ$); S4 (`11,4→15,0 m/s` ramp → `~5,00 MW`, $\beta \approx 10,5^\circ$) | **Overshoot confirmed on p.14 & p.16:** S2 stabilizes at `5,64 MW` (`+12,8 %` above `5,00 MW` rated target). Axis label `Temps [s]` clipped on p.14–15; duplicate `Figure 13`. | Report faithfully in Slides 7–8 (`SOURCE` / `DIGITIZED`); **zero invented time-series** |
