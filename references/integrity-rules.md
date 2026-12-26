# Engineering Integrity & Provenance Rules

Visual Studio enforces strict scientific traceability so minimalism never degrades engineering rigor.

## 1. Mandatory Provenance Taxonomy (`provenance.json` & Speaker Notes Only)

Every key parameter, equation, figure, and performance claim must carry one of seven tags inside `provenance.json` and/or speaker notes — **never** printed as raw `[SOURCE]` / `CALCULATED` / `VÉRIFICATION PYTHON` badges on visible slides:

| Tag | Meaning | On-Slide / Note Requirement |
|---|---|---|
| `SOURCE` | Directly reported in the primary source document | Cite document + page/figure number |
| `MEASURED` | Field, bench, or experimental measurement | Cite instrument/test conditions if available |
| `CALCULATED` | Computed via reproducible Python script | Log formula, inputs, and units in `provenance.json` |
| `DIGITIZED` | Read directly from a published or source plot | State source figure + reading uncertainty |
| `ASSUMED` | Explicit modeling assumption (e.g., $\rho = 1.225\text{ kg/m}^3$) | State explicitly on slide or in speaker notes |
| `ILLUSTRATIVE` | Schematic or conceptual visualization | Label visibly as *Schéma conceptuel* / *Illustrative* |
| `UNVERIFIED` | Claimed in secondary source without primary confirmation | Flag explicitly; never present as verified fact |

## 2. Zero-Fabrication Gate
- **Never** invent time-series curves, experimental data points, validation errors, or bibliographic references.
- When a source PDF contains simulation curves (e.g., Simulink S1–S4), either display cleanly cropped, attributed source figures OR plot only the documented steady-state/peak values tagged `SOURCE`/`DIGITIZED` — never synthesize fake transient waveforms.
- When a source PDF contains an internal contradiction or physics error (e.g., hub radius `3 m` vs `1,5 m`, or pitch control wired to the electrical generator), **correct it transparently** and document the discrepancy in speaker notes and `provenance.json`.

## 3. Dimensional & Arithmetic Verification
- Before building any deck, execute `scripts/generate-figures.py` to assert dimensional consistency (e.g., $A = \pi R^2$, $\omega_r = 2\pi N_r / 60$, $\lambda = R\omega_r / v$, $P_{\text{vent}} = \frac{1}{2}\rho A v^3$).
- Every numerical KPI on a slide must retain its exact SI unit.

## 4. Speaker Notes Standard
- Every slide must include substantive speaker notes (`≥ 40` characters, typically 3–6 structured sentences) covering: physical derivations, modeling assumptions, verification checks, source page references, and known limitations.
