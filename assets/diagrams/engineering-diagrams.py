#!/usr/bin/env python3
"""
Visual Studio — Reusable Engineering Vector SVG Diagram Generators
Covers 6 engineering domains with zero AI-generated raster artifacts:
  1. energy_flow         — Thermodynamic / energy conversion balance
  2. dfig_architecture   — DFIG / MADA stator-rotor-RSC-GSC power split
  3. hydraulic_loop      — Closed-loop industrial pumping & throttling circuit
  4. wind_turbine_profile — Scaled geometric elevation of a wind turbine
  5. control_loop        — Closed-loop PID / feedback control architecture
  6. simulink_architecture — Modular coupled simulation pipeline
"""
from pathlib import Path
import json
import argparse

TOKENS_PATH = Path(__file__).resolve().parents[2] / "templates" / "design-tokens.json"


def load_colors():
    data = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    return {k: f"#{v}" for k, v in data["colors"].items()}


def svg_header(w, h, bg="none"):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}" rx="12"/>' if bg != "none" else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" font-family="Segoe UI, Arial, sans-serif">\n'
        f"  <defs>\n"
        f'    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="#6E6E73"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrow-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0071E3"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrow-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0A7E8C"/>\n'
        f"    </marker>\n"
        f"  </defs>\n"
        f"  {rect}\n"
    )


def box(x, y, w, h, title, sub="", fill="#FFFFFF", stroke="#D2D2D7", title_color="#1D1D1F"):
    parts = [
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
        f'  <text x="{x + w/2}" y="{y + (h*0.42 if sub else h*0.54)}" text-anchor="middle" font-size="14" font-weight="600" fill="{title_color}">{title}</text>',
    ]
    if sub:
        parts.append(
            f'  <text x="{x + w/2}" y="{y + h*0.72}" text-anchor="middle" font-size="11" fill="#515154">{sub}</text>'
        )
    return "\n".join(parts)


def gen_dfig_svg(c):
    body = [
        svg_header(960, 340, "#FFFFFF"),
        box(25, 95, 145, 90, "Rotor éolien", "D = 126 m · 12,1 tr/min", c["canvas"], c["border"]),
        box(210, 95, 140, 90, "Multiplicateur", "Rapport G = 97", c["canvas"], c["border"]),
        box(395, 70, 195, 140, "Génératrice MADA", "Stator + Rotor bobiné", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(760, 70, 175, 140, "Réseau électrique", "50 Hz · Puissance exportée", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        box(420, 245, 120, 68, "RSC", "Convertisseur rotor", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(580, 245, 120, 68, "GSC", "Convertisseur réseau", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        f'  <line x1="170" y1="140" x2="208" y2="140" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <line x1="350" y1="140" x2="393" y2="140" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <line x1="590" y1="112" x2="758" y2="112" stroke="{c["accentPrimary"]}" stroke-width="2.4" marker-end="url(#arrow-blue)"/>',
        f'  <text x="674" y="100" text-anchor="middle" font-size="11" font-weight="600" fill="{c["accentPrimary"]}">Stator → Réseau direct (Pₛ)</text>',
        f'  <path d="M 480 210 L 480 243" stroke="{c["accentTeal"]}" stroke-width="2" marker-end="url(#arrow-teal)" marker-start="url(#arrow-teal)"/>',
        f'  <line x1="540" y1="279" x2="578" y2="279" stroke="{c["accentTeal"]}" stroke-width="2" marker-end="url(#arrow-teal)" marker-start="url(#arrow-teal)"/>',
        f'  <text x="560" y="268" text-anchor="middle" font-size="10" fill="{c["accentTeal"]}">Bus DC</text>',
        f'  <path d="M 700 279 L 845 279 L 845 212" fill="none" stroke="{c["accentTeal"]}" stroke-width="2" marker-end="url(#arrow-teal)" marker-start="url(#arrow-teal)"/>',
        f'  <text x="778" y="268" text-anchor="middle" font-size="11" font-weight="600" fill="{c["accentTeal"]}">Voie rotorique bidirectionnelle (Pᵣ ≈ −s·Pₛ)</text>',
        "</svg>",
    ]
    return "\n".join(body)


def gen_simulink_svg(c):
    body = [
        svg_header(960, 340, "#FFFFFF"),
        box(20, 45, 155, 85, "Profil de vent", "v(t) : S1, S2, S3, S4", c["canvas"], c["border"]),
        box(210, 45, 165, 85, "Modèle aérodynamique", "Cₚ(λ, β) → Pₐₑᵣₒ, Tₐₑᵣₒ", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(410, 45, 160, 85, "Transmission 1 masse", "Inertie J · Rapport G = 97", c["canvas"], c["border"]),
        box(605, 45, 165, 85, "Génératrice DFIG", "Modèle électrique d-q", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(805, 45, 135, 85, "Sorties & Mesures", "Pₑ, ωg, β, couple", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        box(210, 200, 165, 76, "Commande de pitch", "Régulation de β (v > vₙₒₘ)", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(605, 200, 165, 76, "Commande de couple", "Régulation vitesse / couple", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        f'  <line x1="175" y1="88" x2="208" y2="88" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <line x1="375" y1="88" x2="408" y2="88" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <line x1="570" y1="88" x2="603" y2="88" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <line x1="770" y1="88" x2="803" y2="88" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        # Corrected physics wiring: pitch -> aerodynamic rotor; torque -> DFIG
        f'  <line x1="292" y1="200" x2="292" y2="132" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arrow-blue)"/>',
        f'  <text x="302" y="170" font-size="10.5" font-weight="600" fill="{c["accentPrimary"]}">β (calage pales)</text>',
        f'  <line x1="687" y1="200" x2="687" y2="132" stroke="{c["accentTeal"]}" stroke-width="2.2" marker-end="url(#arrow-teal)"/>',
        f'  <text x="697" y="170" font-size="10.5" font-weight="600" fill="{c["accentTeal"]}">Tₑₘ* (consigne)</text>',
        f'  <path d="M 872 130 L 872 308 L 292 308 L 292 278" fill="none" stroke="{c["textMuted"]}" stroke-width="1.5" stroke-dasharray="5,4" marker-end="url(#arrow)"/>',
        f'  <path d="M 687 308 L 687 278" fill="none" stroke="{c["textMuted"]}" stroke-width="1.5" stroke-dasharray="5,4" marker-end="url(#arrow)"/>',
        f'  <text x="580" y="326" text-anchor="middle" font-size="10.5" fill="{c["textMuted"]}">Boucle de retour : vitesse génératrice ωg et puissance exportée Pₑ</text>',
        "</svg>",
    ]
    return "\n".join(body)


def gen_energy_flow_svg(c):
    body = [
        svg_header(800, 220, "#FFFFFF"),
        box(20, 60, 160, 90, "Source primaire", "Flux entrant Eᵢₙ", c["canvas"], c["border"]),
        box(230, 60, 170, 90, "Convertisseur", "Rendement η", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(450, 25, 160, 75, "Énergie utile", "Travail / Puissance", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        box(450, 120, 160, 75, "Pertes thermiques", "Dissipation Qₚₑᵣₜₑ", c["semanticNegativeLight"], c["semanticNegative"], c["semanticNegative"]),
        f'  <line x1="180" y1="105" x2="228" y2="105" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <line x1="400" y1="82" x2="448" y2="62" stroke="{c["semanticPositive"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <line x1="400" y1="128" x2="448" y2="155" stroke="{c["semanticNegative"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        "</svg>",
    ]
    return "\n".join(body)


def gen_hydraulic_loop_svg(c):
    body = [
        svg_header(800, 240, "#FFFFFF"),
        box(30, 80, 150, 80, "Pompe centrifuge", "H(Q), N tr/min", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(240, 80, 150, 80, "Vanne de laminage", "Perte ΔH", c["semanticNegativeLight"], c["semanticNegative"], c["semanticNegative"]),
        box(450, 80, 150, 80, "Échangeur / Procédé", "Débit requis Q", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(640, 80, 130, 80, "Retour boucle", "Pression asp.", c["canvas"], c["border"]),
        f'  <line x1="180" y1="120" x2="238" y2="120" stroke="{c["accentPrimary"]}" stroke-width="2" marker-end="url(#arrow-blue)"/>',
        f'  <line x1="390" y1="120" x2="448" y2="120" stroke="{c["accentPrimary"]}" stroke-width="2" marker-end="url(#arrow-blue)"/>',
        f'  <line x1="600" y1="120" x2="638" y2="120" stroke="{c["accentPrimary"]}" stroke-width="2" marker-end="url(#arrow-blue)"/>',
        f'  <path d="M 705 160 L 705 210 L 105 210 L 105 162" fill="none" stroke="{c["textMuted"]}" stroke-width="1.8" marker-end="url(#arrow)"/>',
        "</svg>",
    ]
    return "\n".join(body)


def gen_control_loop_svg(c):
    body = [
        svg_header(800, 220, "#FFFFFF"),
        box(25, 65, 130, 70, "Consigne r(t)", "Cible nominale", c["canvas"], c["border"]),
        box(210, 65, 150, 70, "Régulateur PI/PID", "Action u(t)", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(420, 65, 160, 70, "Système physique", "Dynamique G(s)", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(640, 65, 130, 70, "Sortie y(t)", "Grandeur régulée", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        f'  <line x1="155" y1="100" x2="208" y2="100" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <line x1="360" y1="100" x2="418" y2="100" stroke="{c["accentPrimary"]}" stroke-width="2" marker-end="url(#arrow-blue)"/>',
        f'  <line x1="580" y1="100" x2="638" y2="100" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'  <path d="M 705 135 L 705 190 L 182 190 L 182 100" fill="none" stroke="{c["textMuted"]}" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arrow)"/>',
        "</svg>",
    ]
    return "\n".join(body)


GENERATORS = {
    "dfig_architecture": gen_dfig_svg,
    "simulink_architecture": gen_simulink_svg,
    "energy_flow": gen_energy_flow_svg,
    "hydraulic_loop": gen_hydraulic_loop_svg,
    "control_loop": gen_control_loop_svg,
}


def main():
    ap = argparse.ArgumentParser(description="Generate clean engineering SVG schematics.")
    ap.add_argument("--outdir", default=str(Path(__file__).resolve().parent), help="Output directory")
    ap.add_argument("--only", nargs="*", choices=list(GENERATORS.keys()), help="Specific diagrams")
    args = ap.parse_args()

    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    c = load_colors()
    targets = args.only or list(GENERATORS.keys())
    for name in targets:
        svg_text = GENERATORS[name](c)
        dest = out / f"{name}.svg"
        dest.write_text(svg_text, encoding="utf-8")
        print(f"Generated SVG: {dest}")


if __name__ == "__main__":
    main()
