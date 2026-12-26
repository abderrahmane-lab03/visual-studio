#!/usr/bin/env python3
"""
Visual Studio — Presenter Rehearsal Assistant
Reads a finished deck.json + optional provenance.json and outputs rehearsal-guide.md
with per-slide speaking scripts, technical explanations, assumptions/limitations,
transitions, likely engineering jury Q&A, claims to defend, and approximate duration.
"""
import argparse
import json
import math
from pathlib import Path


JURY_QA_BY_PATTERN = {
    "01-title": (
        "Pourquoi avoir choisi l'éolienne de référence NREL 5 MW couplée à une MADA (DFIG) plutôt qu'une machine synchrone à aimants permanents (PMSG) ?",
        "La NREL 5 MW est un benchmark international ouvert (Jonkman et al., 2009) largement documenté, et la MADA permet la vitesse variable tout en limitant la puissance des convertisseurs RSC/GSC à environ 25–30 % de la puissance nominale, ce qui réduit le coût et les pertes."
    ),
    "17-plan": (
        "Quel est le fil conducteur logique entre la modélisation aérodynamique et les scénarios Simulink S1–S4 ?",
        "Chaque bloc alimente le suivant : les paramètres géométriques fixent la puissance disponible, les courbes Cp(λ, β) pilotent le couple mécanique transmis par le multiplicateur G = 97 à la DFIG, et les scénarios S1–S4 testent la régulation globale en dessous et au-dessus de 11,4 m/s."
    ),
    "07-bento-overview": (
        "Votre source indiquait un rayon de moyeu de 3 m ; comment avez-vous vérifié la cohérence géométrique ?",
        "Avec un diamètre rotor de 126 m (R = 63 m) et une longueur de pale de 61,5 m, le rayon du moyeu vaut exactement R − L_pale = 1,5 m ; 3 m correspond au diamètre du moyeu, ce qui est confirmé par le rapport NREL/TP-500-38060."
    ),
    "05-governing-equation": (
        "Quelle est la sensibilité de la puissance disponible aux hypothèses sur la masse volumique de l'air ρ ?",
        "P_vent est proportionnelle à ρ (1,225 kg/m³ en conditions ISO niveau de la mer) et surtout au cube de la vitesse du vent v³ : une variation de 10 % sur v entraîne +33 % sur P_vent, bien supérieure aux écarts de densité thermique."
    ),
    "11-sensitivity-analysis": (
        "Pourquoi le modèle ne peut-il jamais atteindre la limite théorique de Betz (0,5926) ?",
        "La limite de Betz suppose un disque actuateur idéal sans traînée ni pertes en bout de pale ; les effets visqueux, la rotation du sillage et le nombre fini de pales limitent l'optimum pratique de la NREL 5 MW à Cp,max = 0,4659 (78,6 % de Betz)."
    ),
    "03-hero-visual": (
        "Comment circule l'énergie dans le rotor en régime hyposynchrone par rapport au régime hypersynchrone ?",
        "En hyposynchrone (s > 0, ωg < ωs), la voie rotorique absorbe de la puissance du réseau via GSC/RSC pour maintenir le synchronisme du champ ; en hypersynchrone (s < 0, ωg > ωs), le stator et le rotor injectent tous deux de la puissance active vers le réseau."
    ),
    "08-methodology-assumptions": (
        "Quelles sont les conséquences principales de l'hypothèse d'une transmission mécanique à 1 masse ?",
        "Le modèle 1 masse capture correctement le bilan énergétique moyen mais néglige les modes propres de torsion entre l'arbre lent et l'arbre rapide, qui deviennent critiques lors des rafales brusques ou des défauts réseau."
    ),
    "10-results-dashboard": (
        "Pourquoi la puissance exportée se stabilise-t-elle à 5,64 MW en S2 alors que S3 et S4 régulent bien à 5,00 MW ?",
        "En S2 (12,0 m/s, juste au-dessus du nominal 11,4 m/s), l'angle de calage atteint seulement ~1,4°, insuffisant pour écrêter l'excédent aérodynamique sans limitation active stricte ; à 15,0 m/s (S3/S4), la boucle pitch s'ouvre à ~10,4°–10,5° et ramène la puissance à 5,00 MW."
    ),
    "13-limitations-uncertainty": (
        "Quelle est la priorité numéro un pour rendre ce modèle exploitable en ingénierie industrielle ?",
        "Implémenter une limitation active stricte à 5,00 MW en zone de transition (11,4–12,5 m/s) pour supprimer le dépassement +12,8 % en S2, puis intégrer les convertisseurs RSC/GSC et valider les transitoires face à OpenFAST."
    ),
    "15-conclusion-next-steps": (
        "Comment validez-vous quantitativement les prochaines évolutions du modèle ?",
        "En comparant les courbes de puissance, vitesse rotor et angle de calage obtenues sous Simulink aux résultats de référence publiés par Jonkman et al. (2009) sous FAST/OpenFAST sur des profils de vent identiques."
    ),
}


def generate_rehearsal(deck_path: Path, out_path: Path, prov_path: Path = None, target_min: float = 20.0, wpm: int = 130):
    deck = json.loads(deck_path.read_text(encoding="utf-8"))
    prov = json.loads(prov_path.read_text(encoding="utf-8")) if prov_path and prov_path.exists() else {"entries": []}
    slides = deck.get("slides", [])
    total_words = sum(len((s.get("notes") or "").split()) for s in slides)
    est_script_min = total_words / max(60, wpm)
    # Allocate proportional speaking budget across slides for target_min (e.g. 20 min total = ~15 min talk + 5 min buffer/transitions)
    talk_budget_sec = target_min * 60.0
    weights = [max(40, len((s.get("notes") or "").split())) for s in slides]
    total_w = sum(weights) or 1

    lines = [
        f"# Guide de répétition & soutenance — {deck.get('meta', {}).get('title', 'Présentation')}",
        "",
        f"> **Durée cible configurée :** ~{target_min:.0f} minutes *(estimation approximative basée sur {wpm} mots/min et le poids technique de chaque diapositive ; durée brute des notes actuelles ≈ {est_script_min:.1f} min avant développements oraux et questions)*.",
        f"> **Mode :** `{deck.get('meta', {}).get('mode', 'academic-defense')}` · **Nombre de diapositives :** {len(slides)}",
        "",
        "---",
        "",
    ]

    for idx, sl in enumerate(slides, 1):
        pat = sl.get("pattern", "")
        next_title = slides[idx].get("title") if idx < len(slides) else None
        alloc_sec = int(round(talk_budget_sec * (weights[idx - 1] / total_w)))
        mm, ss = divmod(alloc_sec, 60)
        q, a = JURY_QA_BY_PATTERN.get(
            pat,
            (
                "Quelles hypothèses clés conditionnent la validité des résultats présentés sur cette diapositive ?",
                "Rappeler les conditions aux limites, les unités SI et le statut de vérification consignés dans les notes techniques."
            ),
        )

        # Derive click choreography cues synced to apply-animations.ps1
        click_cues = []
        if idx == 1 or pat in ("01-title", "17-plan", "04-kpi-hero", "13-limitations-uncertainty", "15-conclusion-next-steps"):
            click_summary = "0 clic — affichage immédiat (cadrage / synthèse sans micro-animation)"
        else:
            beat_i = 1
            if sl.get("nativeCharts"):
                for ch in sl["nativeCharts"]:
                    cats = ch.get("labels") or ch.get("categories") or []
                    if cats:
                        c_labels = ", ".join(f"[CLIC {beat_i + k}] {str(c).splitlines()[0]}" for k, c in enumerate(cats[:4]))
                        click_cues.append(f"Graphique natif bar-par-bar ({ch.get('title', 'courbe')}): {c_labels}")
                        beat_i += len(cats[:4])
                    else:
                        click_cues.append(f"[CLIC {beat_i}] Révélation du graphique natif « {ch.get('title', '')} »")
                        beat_i += 1
            if sl.get("image") or sl.get("figure") or sl.get("chart") or sl.get("diagram") or sl.get("heroImage"):
                click_cues.append(f"[CLIC {beat_i}] Révélation de la figure / courbe technique principale")
                beat_i += 1
            if sl.get("table") or sl.get("rows"):
                click_cues.append(f"[CLIC {beat_i}] Révélation du tableau de synthèse centré")
                beat_i += 1
            click_summary = " · ".join(click_cues) if click_cues else "0 clic — affichage immédiat (diapositive conceptuelle / texte)"

        lines.extend([
            f"## Diapositive {idx:02d} — {sl.get('title', '')}",
            f"- **Temps conseillé :** `{mm} min {ss:02d} s` *(gabarit `{pat}`)*",
            f"- **Repères d'animation (clic manuel) :** {click_summary}",
            f"- **Message principal à faire passer :** {sl.get('title', '')}",
            f"- **Trame orale & explication technique :** {sl.get('notes', '')}",
            f"- **Transition vers la suite :** " + (f"« Après avoir établi ce point, passons à : *{next_title}*. »" if next_title else "« Je vous remercie de votre attention et reste à votre disposition pour vos questions. »"),
            f"- **Question probable du jury :** *{q}*",
            f"- **Réponse technique suggérée :** {a}",
            "",
        ])

    if prov.get("entries"):
        lines.extend([
            "---",
            "",
            "## Points techniques clés à être prêt à défendre (traçabilité interne)",
            "",
            "| ID | Affirmation / Valeur | Statut interne | Justification |",
            "|---|---|---|---|",
        ])
        for e in prov["entries"]:
            ref = e.get("reference") or e.get("formula") or e.get("note") or ""
            lines.append(f"| {e.get('id', '')} | {e.get('claim', '')} | `{e.get('tag', '')}` | {ref} |")
        lines.append("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return {"slides": len(slides), "total_note_words": total_words, "approx_minutes": round(est_script_min, 1), "out": str(out_path)}


def main():
    ap = argparse.ArgumentParser(description="Generate presenter rehearsal guide and jury Q&A.")
    ap.add_argument("--deck", required=True, help="Path to deck.json")
    ap.add_argument("--out", required=True, help="Path to output rehearsal-guide.md")
    ap.add_argument("--provenance", help="Optional path to provenance.json")
    ap.add_argument("--target-min", type=float, default=20.0, help="Target presentation duration in minutes")
    ap.add_argument("--wpm", type=int, default=130, help="Speaking rate in words per minute")
    args = ap.parse_args()

    res = generate_rehearsal(
        Path(args.deck),
        Path(args.out),
        Path(args.provenance) if args.provenance else None,
        target_min=args.target_min,
        wpm=args.wpm,
    )
    print(f"Generated rehearsal guide ({res['slides']} slides, {res['total_note_words']} note words) -> {res['out']}")


if __name__ == "__main__":
    main()
