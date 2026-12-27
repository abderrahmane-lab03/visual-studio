# Visual Studio (v4.1) — Engineering Diagram Standards

## 1. Supported Modular SVG Generators (`scripts/generate-diagrams.py`)
1. `wind_conversion` — Wind turbine aerodynamic-to-electrical energy chain
2. `dfig_architecture` — DFIG / MADA stator direct path + rotor converter split
3. `rsc_gsc_converters` — Back-to-back Rotor-Side (RSC) & Grid-Side (GSC) DC-bus architecture
4. `control_loop` — Closed-loop pitch/torque/speed feedback control diagram
5. `hvac_circuit` — Air, chilled-water, and refrigerant thermal loop
6. `hydraulic_loop` — Centrifugal pump, throttling valve, and hydraulic energy balance
7. `mechanical_assembly` — Load paths, structural supports, and torque transmission
8. `simulink_architecture` — Model boundaries, solver blocks, and subsystem interfaces
9. `numerical_workflow` — Data ingestion, physics solver, verification, and optimization pipeline

## 2. Mandatory Schematic Rules
- **Clear system boundaries** and unambiguous distinction between **energy flow** (solid thick arrows) and **control/signal flow** (dashed thin arrows).
- **Physical accuracy:** Never invent undocumented connections or wire control loops to the wrong physical block (e.g., pitch command acts on the aerodynamic rotor, never directly on the generator electrical stator).
- **Clean SVG hygiene:** Escape XML entities (`&`, `<`, `>`) and adapt strokes/fills to the active light `project-design-brief.json` palette.
- **Project isolation:** Always output project diagrams to `--out <project>/diagrams` rather than overwriting shared `assets/diagrams/`.
- **Conceptual honesty:** If source documentation is incomplete, label schematic simplifications transparently in speaker notes.
