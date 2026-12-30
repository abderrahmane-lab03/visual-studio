# Visual Studio (v5.0) — Optional Offline Interactive Q&A Simulator (`Simulateur_<Projet>.html`)

For high-stakes academic defenses (PFE, master's, doctoral) or industrial design reviews where the jury asks *"What if parameter X changes?"* (e.g., hotter summer climate, higher flow rate, different motor speed, tighter margin), offer and optionally generate a **100 % offline, zero-CDN, single-file HTML5/SVG parametric dashboard** alongside the `.pptx`.

## 1. Strict Engineering Rules
1. **Zero external dependencies (100 % offline):** Never link to Google Fonts, Chart.js CDNs, Tailwind CDNs, or remote APIs. Use pure inline CSS, vanilla JavaScript, and crisp inline `<svg>` plots/schematics so the file opens instantaneously with a double-click on any offline defense PC.
2. **Exact Baseline Calibration:** Initialize every slider to the exact nominal design case verified in `provenance.json` / `verify-science.py`, and include a prominent **"Réinitialiser (cas de référence)"** button that snaps every control back to the exact slide values.
3. **3–5 Physical Sliders Max:** Expose only the governing engineering levers (e.g., outdoor temperature/humidity, air/water flow rate, rotational speed, recovery efficiency, safety margin). Avoid cluttered control walls.
4. **Live Visual Proof:** Moving any slider must update in real time:
   - Top **KPI cards** with exact units and delta vs. baseline (`+14 %`, `−38 %`).
   - At least one **live inline SVG chart** (e.g., Magnus-Tetens psychrometric trajectory with guaranteed target RH curve, $H(Q)$ pump affinity shift, or $C_p(\lambda,\beta)$ curve) showing the baseline dashed vs. live active curve.
5. **Visual Continuity with the Deck:** Reuse the exact light palette (`#FFFFFF` / `#F8FAFC` background, primary/secondary/positive/alert hex colors from `project-design-brief.json`) so switching from PowerPoint to the simulator feels like one unified Apple Keynote presentation.

## 2. Mandatory Pre-Delivery Verification
Before handing `Simulateur_<Projet>.html` to the user:
1. Extract the inline `<script>` block and verify zero syntax errors with `node --check`.
2. Assert that the default nominal slider state reproduces the exact headline numbers shown on the slides (zero contradiction between `.pptx` and simulator).
3. Confirm zero `http://` or `https://` `<script>` / `<link>` dependencies remain in the HTML file.
