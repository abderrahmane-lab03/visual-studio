# Visual Studio (v5.0) — 19 Reusable Slide Patterns

All 19 patterns live in `templates/slide-patterns/` as modular ES modules exporting `render(slide, data, ctx)`. Every pattern enforces `13.333" × 7.5"` margins, consistent typography, and zero drop shadows.

| # | Pattern ID | Purpose | Key Props (`slide.props`) |
|---|---|---|---|
| 1 | `01-title` | Academic defense or industrial review cover | `mode` (`academic`/`industrial`), `institution`, `department`, `badge`, `metaItems[]`, `accentStats[]` |
| 2 | `02-problem-statement` | Engineering challenge, stakes, and core tension | `headlineMetric`, `challengeCards[]` (3 cards), `objectiveBanner` |
| 3 | `03-hero-visual` | Hero CAD, FEA, Simulink, or vector architecture visual | `visualPath` (or `diagramType`), `caption`, `insetCallout`, `sideLegend[]` |
| 4 | `04-hero-kpi` | Single dominant engineering metric with context | `kpiValue`, `kpiUnit`, `kpiLabel`, `deltaBadge`, `supportingCards[]` (3 cards) |
| 5 | `05-governing-equation` | Crisp equation card(s) + structured variable definitions & numerical check | `equations[]` (`title`, `imagePath`, `fallbackText`, `tag`), `variables[]` (`symbol`, `name`, `unit`, `value`), `numericalCheck` |
| 6 | `06-baseline-vs-optimized` | Direct side-by-side comparison without heavy tables | `baseline` (`title`, `metrics[]`), `optimized` (`title`, `metrics[]`), `deltaSummary` |
| 7 | `07-bento-overview` | Bento-grid technical overview (KPIs + visual or 3-regime cards) | `layout` (`kpi-visual`, `grid-2x3`, `regimes-3`), `cards[]`, `visualPath`, `visualCaption` |
| 8 | `08-methodology-assumptions` | Simulation pipeline / architecture diagram + explicit assumptions | `diagramBlocks[]` (editable PptxGenJS flow or `visualPath`), `assumptions[]` (concise tagged cards) |
| 9 | `09-validation-verification` | Reference/experiment vs. model comparison + error KPIs | `visualPath`, `errorMetrics[]`, `verdictBadge`, `notesList[]` |
| 10 | `10-results-dashboard` | 2-up plots or 6-panel small-multiples with delta pills + compact summary | `mode` (`plots-and-table`, `small-multiples`), `visualPath`, `panels[]`, `summaryRows[]` |
| 11 | `11-sensitivity-analysis` | Multi-curve parametric chart + operating-point callout cards | `visualPath`, `equationImagePath`, `callouts[]` (key regimes/sensitivities) |
| 12 | `12-industrial-case-study` | Site/asset context + field visual + quantified impact KPIs | `siteHeader`, `visualPath`, `impactKpis[]`, `engineeringNote` |
| 13 | `13-limitations-uncertainty` | Prominent quantitative alert/gap + structured limitation cards | `highlightAlert` (`value`, `target`, `delta`, `label`), `limitations[]` (`title`, `detail`, `status`) |
| 14 | `14-recommendations` | Prioritized engineering actions with target impact & horizon | `actions[]` (`priority`, `title`, `impact`, `horizon`, `owner`) |
| 15 | `15-conclusion-next-steps` | Airy closing (`kpiStrip[]` with raw provenance + 3 single-sentence `pillars[]`) or classic 2-col `achievements[]` + `roadmap[]` | `kpiStrip[]` (`value`, `label`, `sourceNote`), `pillars[]` (`title`, `sentence`), `achievements[]`, `roadmap[]`, `closingTakeaway` |
| 16 | `16-references-provenance` | Structured traceability table + provenance legend (hidden annex only, never visible main slide) | `provenanceLegend[]`, `references[]` (`id`, `source`, `scope`, `tag`, `verification`) |
| 17 | `17-plan` | **Mandatory Slide 2 — Plan / Agenda** (`layout: 'timeline'` connected `01 › 02 › 03 › 04` default for 3–4 axes, or `'grid'`) | `layout` (`timeline`/`grid`), `sections[]` (`title`, `detail`, `slidesHint`, `tone`), `framingNote` |
| 18 | `18-thank-you` | Minimalist unnumbered closing (*Merci pour votre attention*) with optional Morph-linked Q&A annex pills | `subtitle`, `tone`, `annexPills[]` (`label`, `targetId`, `morphId`), `author`, `institution` |
| 19 | `19-dual-donut` | **Dual-Donut Comparative Split (v5.0)** — Keynote alternative to consecutive vertical bar charts (native Doughnut or 300-DPI PNG) | `panels[]` (`title`, `badge`, `tone`, `visualPath` or `slices[]`, `centerValue`, `centerLabel`, `legendItems[]`), `takeaway` |
