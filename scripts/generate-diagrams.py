#!/usr/bin/env python3
"""
Visual Studio — Modular Engineering Vector SVG Diagram Engine (9 Domains)
Generates clean, scalable, zero-overlap engineering schematics with explicit system
boundaries and unambiguous energy vs. signal arrows:
  1. wind_conversion       — Wind turbine aerodynamic-to-grid energy conversion
  2. dfig_architecture     — DFIG/MADA electrical architecture (stator + rotor split)
  3. rsc_gsc_converters    — Rotor-side (RSC) & grid-side (GSC) back-to-back converters
  4. control_loop          — Closed-loop PI/PID control & signal-flow diagram
  5. hvac_circuit          — HVAC air, chilled-water, and refrigerant circuits
  6. hydraulic_loop        — Pumping system & hydraulic energy balance
  7. mechanical_assembly   — Mechanical loads, structural load paths & reactions
  8. simulink_architecture — Coupled simulation architecture & model boundaries
  9. numerical_workflow    — Numerical modeling & iterative optimization workflow
"""
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape
import argparse
import json

SKILL_ROOT = Path(__file__).resolve().parents[1]
TOKENS_PATH = SKILL_ROOT / "templates" / "design-tokens.json"


def load_colors(brief_path=None):
    data = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    colors = {k: f"#{v}" for k, v in data["colors"].items()}
    if brief_path and Path(brief_path).exists():
        brief = json.loads(Path(brief_path).read_text(encoding="utf-8"))
        bp = brief.get("color_palette", {})
        if bp.get("primary"):
            colors["accentPrimary"] = bp["primary"]
        if bp.get("secondary"):
            colors["accentTeal"] = bp["secondary"]
        if bp.get("positive"):
            colors["semanticPositive"] = bp["positive"]
        if bp.get("alert"):
            colors["semanticNegative"] = bp["alert"]
        if bp.get("caution"):
            colors["semanticCaution"] = bp["caution"]
    return colors


def svg_header(w, h, bg="#FFFFFF"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" font-family="Segoe UI, Arial, sans-serif">\n'
        f"  <defs>\n"
        f'    <marker id="arr-gray" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#6E6E73"/></marker>\n'
        f'    <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#0071E3"/></marker>\n'
        f'    <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#0A7E8C"/></marker>\n'
        f'    <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#1D8348"/></marker>\n'
        f'    <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#C93B3B"/></marker>\n'
        f"  </defs>\n"
        f'  <rect width="{w}" height="{h}" fill="{bg}" rx="12"/>\n'
    )


def boundary(x, y, w, h, label, color="#D2D2D7"):
    return (
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="{color}" stroke-width="1.3" stroke-dasharray="6,4"/>\n'
        f'  <text x="{x + 12}" y="{y + 18}" font-size="10.5" font-weight="600" fill="#6E6E73">{xml_escape(label)}</text>'
    )


def box(x, y, w, h, title, sub="", fill="#FFFFFF", stroke="#D2D2D7", title_color="#1D1D1F"):
    parts = [
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
        f'  <text x="{x + w/2}" y="{y + (h*0.42 if sub else h*0.55)}" text-anchor="middle" font-size="13" font-weight="600" fill="{title_color}">{xml_escape(title)}</text>',
    ]
    if sub:
        parts.append(
            f'  <text x="{x + w/2}" y="{y + h*0.72}" text-anchor="middle" font-size="10.5" fill="#515154">{xml_escape(sub)}</text>'
        )
    return "\n".join(parts)


def gen_wind_conversion(c):
    return "\n".join([
        svg_header(960, 280),
        boundary(15, 15, 930, 250, "Chaîne de conversion énergétique éolienne (Schéma conceptuel)"),
        box(35, 85, 150, 82, "Vent incident", "P_vent = ½ρAv³", c["canvas"], c["border"]),
        box(225, 85, 160, 82, "Rotor aérodynamique", "Capture Cₚ(λ, β)", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(425, 85, 150, 82, "Multiplicateur", "Rapport G · η_méc", c["canvas"], c["border"]),
        box(615, 85, 150, 82, "Génératrice", "Conversion η_él", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(800, 85, 125, 82, "Réseau", "P_export [MW]", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        f'  <line x1="185" y1="126" x2="223" y2="126" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="385" y1="126" x2="423" y2="126" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="575" y1="126" x2="613" y2="126" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="765" y1="126" x2="798" y2="126" stroke="{c["semanticPositive"]}" stroke-width="2.2" marker-end="url(#arr-green)"/>',
        f'  <line x1="305" y1="167" x2="305" y2="215" stroke="{c["semanticNegative"]}" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>',
        f'  <text x="305" y="235" text-anchor="middle" font-size="10.5" fill="{c["semanticNegative"]}">Limite de Betz (1 − Cₚ)</text>',
        f'  <line x1="595" y1="167" x2="595" y2="215" stroke="{c["semanticNegative"]}" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>',
        f'  <text x="595" y="235" text-anchor="middle" font-size="10.5" fill="{c["semanticNegative"]}">Pertes mécaniques &amp; Joule</text>',
        "</svg>",
    ])


def gen_dfig_architecture(c):
    return "\n".join([
        svg_header(960, 340),
        boundary(15, 12, 930, 316, "Architecture électromécanique MADA (DFIG)"),
        box(35, 95, 145, 86, "Rotor éolien", "D = 126 m · 12,1 tr/min", c["canvas"], c["border"]),
        box(215, 95, 140, 86, "Multiplicateur", "Rapport G = 97", c["canvas"], c["border"]),
        box(395, 70, 195, 134, "Génératrice MADA", "Stator direct + Rotor bobiné", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(755, 70, 170, 134, "Réseau électrique", "50 Hz · Puissance exportée", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        box(420, 238, 120, 68, "RSC", "Convertisseur rotor", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(580, 238, 120, 68, "GSC", "Convertisseur réseau", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        f'  <line x1="180" y1="138" x2="213" y2="138" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="355" y1="138" x2="393" y2="138" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="590" y1="112" x2="753" y2="112" stroke="{c["accentPrimary"]}" stroke-width="2.4" marker-end="url(#arr-blue)"/>',
        f'  <text x="672" y="100" text-anchor="middle" font-size="11" font-weight="600" fill="{c["accentPrimary"]}">Stator direct (Pₛ)</text>',
        f'  <line x1="480" y1="204" x2="480" y2="236" stroke="{c["accentTeal"]}" stroke-width="2" marker-start="url(#arr-teal)" marker-end="url(#arr-teal)"/>',
        f'  <line x1="540" y1="272" x2="578" y2="272" stroke="{c["accentTeal"]}" stroke-width="2" marker-start="url(#arr-teal)" marker-end="url(#arr-teal)"/>',
        f'  <text x="560" y="261" text-anchor="middle" font-size="10" fill="{c["accentTeal"]}">Bus DC</text>',
        f'  <path d="M 700 272 L 840 272 L 840 206" fill="none" stroke="{c["accentTeal"]}" stroke-width="2" marker-start="url(#arr-teal)" marker-end="url(#arr-teal)"/>',
        f'  <text x="772" y="294" text-anchor="middle" font-size="10.5" font-weight="600" fill="{c["accentTeal"]}">Voie rotorique bidirectionnelle (Pᵣ)</text>',
        "</svg>",
    ])


def gen_rsc_gsc_converters(c):
    return "\n".join([
        svg_header(960, 290),
        boundary(15, 15, 930, 260, "Chaîne de conversion dos à dos RSC / Bus DC / GSC (25–30 % P_nom)"),
        box(35, 95, 130, 82, "Rotor bobiné", "Bagues & balais", c["canvas"], c["border"]),
        box(205, 95, 155, 82, "Convertisseur RSC", "Contrôle couple / Qₛ", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(400, 95, 140, 82, "Bus continu DC", "Condensateur C_dc", c["semanticCautionLight"], c["semanticCaution"], c["semanticCaution"]),
        box(580, 95, 155, 82, "Convertisseur GSC", "Régulation V_dc", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(775, 95, 145, 82, "Filtre RL + Réseau", "Injection sinusoïdale", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        f'  <line x1="165" y1="136" x2="203" y2="136" stroke="{c["accentTeal"]}" stroke-width="2.2" marker-start="url(#arr-teal)" marker-end="url(#arr-teal)"/>',
        f'  <line x1="360" y1="136" x2="398" y2="136" stroke="{c["accentTeal"]}" stroke-width="2.2" marker-start="url(#arr-teal)" marker-end="url(#arr-teal)"/>',
        f'  <line x1="540" y1="136" x2="578" y2="136" stroke="{c["accentTeal"]}" stroke-width="2.2" marker-start="url(#arr-teal)" marker-end="url(#arr-teal)"/>',
        f'  <line x1="735" y1="136" x2="773" y2="136" stroke="{c["semanticPositive"]}" stroke-width="2.2" marker-start="url(#arr-green)" marker-end="url(#arr-green)"/>',
        f'  <text x="470" y="222" text-anchor="middle" font-size="11" fill="{c["textSecondary"]}">Flux bidirectionnel : absorption en hyposynchrone (s &gt; 0) · injection en hypersynchrone (s &lt; 0)</text>',
        "</svg>",
    ])


def gen_control_loop(c):
    return "\n".join([
        svg_header(860, 260),
        boundary(15, 15, 830, 230, "Boucle de régulation fermée (flux de signaux)"),
        box(35, 75, 130, 74, "Consigne r(t)", "Cible nominale", c["canvas"], c["border"]),
        box(225, 75, 155, 74, "Régulateur PI/PID", "Commande u(t)", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(430, 75, 170, 74, "Système physique", "Dynamique G(s)", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(655, 75, 165, 74, "Sortie mesurée y(t)", "Grandeur régulée", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        f'  <circle cx="195" cy="112" r="14" fill="#FFFFFF" stroke="{c["textPrimary"]}" stroke-width="1.5"/>',
        f'  <text x="195" y="116" text-anchor="middle" font-size="13" font-weight="700" fill="{c["textPrimary"]}">Σ</text>',
        f'  <line x1="165" y1="112" x2="179" y2="112" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="209" y1="112" x2="223" y2="112" stroke="{c["accentPrimary"]}" stroke-width="2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="380" y1="112" x2="428" y2="112" stroke="{c["accentPrimary"]}" stroke-width="2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="600" y1="112" x2="653" y2="112" stroke="{c["semanticPositive"]}" stroke-width="2" marker-end="url(#arr-green)"/>',
        f'  <path d="M 738 149 L 738 205 L 195 205 L 195 128" fill="none" stroke="{c["textMuted"]}" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arr-gray)"/>',
        f'  <text x="466" y="196" text-anchor="middle" font-size="10.5" fill="{c["textMuted"]}">Mesure de retour (erreur e = r − y)</text>',
        "</svg>",
    ])


def gen_hvac_circuit(c):
    return "\n".join([
        svg_header(960, 310),
        boundary(15, 15, 930, 280, "Architecture CVC — Boucles air, eau glacée et fluide frigorigène"),
        box(35, 65, 175, 84, "Local / Zone traitée", "Charges thermiques Q_s, Q_l", c["semanticCautionLight"], c["semanticCaution"], c["semanticCaution"]),
        box(260, 65, 190, 84, "CTA / Batterie froide", "Soufflage & reprise d'air", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(500, 65, 190, 84, "Groupe eau glacée", "Évaporateur 7/12 °C", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(740, 65, 180, 84, "Condenseur / Rejet", "Rejet thermique extérieur", c["semanticNegativeLight"], c["semanticNegative"], c["semanticNegative"]),
        f'  <line x1="260" y1="92" x2="212" y2="92" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="210" y1="126" x2="258" y2="126" stroke="{c["semanticCaution"]}" stroke-width="1.8" stroke-dasharray="5,3" marker-end="url(#arr-gray)"/>',
        f'  <line x1="500" y1="92" x2="452" y2="92" stroke="{c["accentTeal"]}" stroke-width="2.2" marker-end="url(#arr-teal)"/>',
        f'  <line x1="450" y1="126" x2="498" y2="126" stroke="{c["accentTeal"]}" stroke-width="1.8" stroke-dasharray="5,3" marker-end="url(#arr-teal)"/>',
        f'  <line x1="690" y1="107" x2="738" y2="107" stroke="{c["semanticNegative"]}" stroke-width="2.2" marker-end="url(#arr-red)"/>',
        f'  <text x="235" y="210" text-anchor="middle" font-size="11" font-weight="600" fill="{c["accentPrimary"]}">Boucle Air</text>',
        f'  <text x="475" y="210" text-anchor="middle" font-size="11" font-weight="600" fill="{c["accentTeal"]}">Boucle Eau glacée</text>',
        f'  <text x="715" y="210" text-anchor="middle" font-size="11" font-weight="600" fill="{c["semanticNegative"]}">Cycle Frigorifique</text>',
        "</svg>",
    ])


def gen_hydraulic_loop(c):
    return "\n".join([
        svg_header(880, 270),
        boundary(15, 15, 850, 240, "Circuit hydraulique fermé & bilan de pertes par laminage"),
        box(35, 75, 165, 82, "Pompe centrifuge", "H(Q) · N tr/min", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(250, 75, 165, 82, "Vanne de laminage", "Perte de charge ΔH", c["semanticNegativeLight"], c["semanticNegative"], c["semanticNegative"]),
        box(465, 75, 175, 82, "Échangeur / Procédé", "Débit utile Q_req", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(690, 75, 150, 82, "Collecteur retour", "Pression aspiration", c["canvas"], c["border"]),
        f'  <line x1="200" y1="116" x2="248" y2="116" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="415" y1="116" x2="463" y2="116" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="640" y1="116" x2="688" y2="116" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <path d="M 765 157 L 765 218 L 118 218 L 118 159" fill="none" stroke="{c["textMuted"]}" stroke-width="1.8" marker-end="url(#arr-gray)"/>',
        f'  <text x="442" y="209" text-anchor="middle" font-size="10.5" fill="{c["textMuted"]}">Boucle fermée — Retour vers aspiration pompe</text>',
        "</svg>",
    ])


def gen_mechanical_assembly(c):
    return "\n".join([
        svg_header(900, 270),
        boundary(15, 15, 870, 240, "Cheminement des efforts mécaniques & vérification structurelle (MoS)"),
        box(35, 80, 165, 82, "Chargements externes", "Efforts F, Moments M, ΔP", c["semanticCautionLight"], c["semanticCaution"], c["semanticCaution"]),
        box(250, 80, 185, 82, "Structure primaire", "Revêtement, cadres, lisses", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(485, 80, 165, 82, "Liaisons & appuis", "Conditions aux limites", c["canvas"], c["border"]),
        box(700, 80, 160, 82, "Critère FEA / MoS", "σ_vM ≤ σ_adm · MoS ≥ 0", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        f'  <line x1="200" y1="121" x2="248" y2="121" stroke="{c["semanticCaution"]}" stroke-width="2.2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="435" y1="121" x2="483" y2="121" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="650" y1="121" x2="698" y2="121" stroke="{c["semanticPositive"]}" stroke-width="2.2" marker-end="url(#arr-green)"/>',
        "</svg>",
    ])


def gen_simulink_architecture(c):
    return "\n".join([
        svg_header(960, 350),
        boundary(15, 12, 930, 326, "Frontière du modèle MATLAB/Simulink (transmission 1 masse · DFIG repère d-q)"),
        box(30, 52, 148, 82, "Profil de vent", "v(t) : S1 à S4", c["canvas"], c["border"]),
        box(210, 52, 165, 82, "Modèle aérodynamique", "Cₚ(λ, β) → Pₐₑᵣₒ", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(408, 52, 155, 82, "Transmission 1 masse", "Inertie J · G = 97", c["canvas"], c["border"]),
        box(596, 52, 165, 82, "Génératrice DFIG", "Modèle électrique d-q", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(794, 52, 134, 82, "Sorties & Mesures", "Pₑ, ωg, β", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        box(210, 200, 165, 72, "Commande de pitch", "Action β sur rotor", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(596, 200, 165, 72, "Commande de couple", "Action Tₑₘ sur DFIG", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        f'  <line x1="178" y1="93" x2="208" y2="93" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="375" y1="93" x2="406" y2="93" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="563" y1="93" x2="594" y2="93" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="761" y1="93" x2="792" y2="93" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="292" y1="200" x2="292" y2="136" stroke="{c["accentPrimary"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="678" y1="200" x2="678" y2="136" stroke="{c["accentTeal"]}" stroke-width="2.2" marker-end="url(#arr-teal)"/>',
        f'  <path d="M 861 134 L 861 305 L 292 305 L 292 274" fill="none" stroke="{c["textMuted"]}" stroke-width="1.5" stroke-dasharray="5,4" marker-end="url(#arr-gray)"/>',
        f'  <path d="M 678 305 L 678 274" fill="none" stroke="{c["textMuted"]}" stroke-width="1.5" stroke-dasharray="5,4" marker-end="url(#arr-gray)"/>',
        f'  <text x="576" y="324" text-anchor="middle" font-size="10.5" fill="{c["textMuted"]}">Boucle de retour : vitesse ωg et puissance exportée Pₑ</text>',
        "</svg>",
    ])


def gen_numerical_workflow(c):
    return "\n".join([
        svg_header(940, 270),
        boundary(15, 15, 910, 240, "Workflow numérique & boucle d'optimisation itérative"),
        box(35, 75, 150, 78, "1. Données & CL", "Paramètres & bornes", c["canvas"], c["border"]),
        box(225, 75, 160, 78, "2. Modèle paramétrique", "Équations / CAO / Maillage", c["accentPrimaryLight"], c["accentPrimary"], c["accentPrimary"]),
        box(425, 75, 155, 78, "3. Solveur physique", "Simulink / FEA / Python", c["accentTealLight"], c["accentTeal"], c["accentTeal"]),
        box(620, 75, 140, 78, "4. Contraintes", "Critères & MoS", c["semanticCautionLight"], c["semanticCaution"], c["semanticCaution"]),
        box(795, 75, 110, 78, "5. Optimum", "Solution validée", c["semanticPositiveLight"], c["semanticPositive"], c["semanticPositive"]),
        f'  <line x1="185" y1="114" x2="223" y2="114" stroke="{c["textMuted"]}" stroke-width="2" marker-end="url(#arr-gray)"/>',
        f'  <line x1="385" y1="114" x2="423" y2="114" stroke="{c["accentPrimary"]}" stroke-width="2" marker-end="url(#arr-blue)"/>',
        f'  <line x1="580" y1="114" x2="618" y2="114" stroke="{c["accentTeal"]}" stroke-width="2" marker-end="url(#arr-teal)"/>',
        f'  <line x1="760" y1="114" x2="793" y2="114" stroke="{c["semanticPositive"]}" stroke-width="2" marker-end="url(#arr-green)"/>',
        f'  <path d="M 690 153 L 690 212 L 305 212 L 305 155" fill="none" stroke="{c["semanticCaution"]}" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arr-gray)"/>',
        f'  <text x="498" y="203" text-anchor="middle" font-size="10.5" fill="{c["semanticCaution"]}">Itération si contrainte non satisfaite (mise à jour variables)</text>',
        "</svg>",
    ])


GENERATORS = {
    "wind_conversion": gen_wind_conversion,
    "dfig_architecture": gen_dfig_architecture,
    "rsc_gsc_converters": gen_rsc_gsc_converters,
    "control_loop": gen_control_loop,
    "hvac_circuit": gen_hvac_circuit,
    "hydraulic_loop": gen_hydraulic_loop,
    "mechanical_assembly": gen_mechanical_assembly,
    "simulink_architecture": gen_simulink_architecture,
    "numerical_workflow": gen_numerical_workflow,
}


def main():
    ap = argparse.ArgumentParser(description="Generate clean 9-domain engineering SVG diagrams.")
    ap.add_argument("--outdir", "--out", dest="outdir", default=str(SKILL_ROOT / "assets" / "diagrams"), help="Output directory")
    ap.add_argument("--only", "--domains", dest="only", nargs="*", choices=list(GENERATORS.keys()), help="Specific diagrams to generate")
    ap.add_argument("--all", action="store_true", help="Generate all 9 domain diagrams")
    ap.add_argument("--brief", help="Optional project-design-brief.json to match project palette")
    args = ap.parse_args()

    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    c = load_colors(args.brief)
    targets = list(GENERATORS.keys()) if (args.all or not args.only) else args.only
    for name in targets:
        dest = out / f"{name}.svg"
        dest.write_text(GENERATORS[name](c) + "\n", encoding="utf-8")
        print(f"Generated SVG ({name}): {dest}")


if __name__ == "__main__":
    main()
