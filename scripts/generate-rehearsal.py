#!/usr/bin/env python3
"""
Visual Studio (v5.0) — Zero-Memorization Presenter Rehearsal Assistant
Reads a finished deck.json + optional provenance.json and outputs rehearsal-guide.md with:
  - "Le film complet en N phrases" (1-sentence-per-slide narrative memory map)
  - "Chiffres clés à connaître" (compact anti-blanking cheat sheet from keyNumbers / provenance)
  - "Zéro par-cœur" speaking calibration & pacing check
  - Per-slide synchronized speaking scripts (1:1 with PowerPoint Speaker Notes & [CLIC N] beats)
  - Domain-specific jury Q&A from deck.json (slide.juryQA / deck.juryQA) with a clean
    domain-agnostic engineering fallback (zero hardcoded off-topic NREL/Simulink leaks!)
"""
import argparse
import json
import re
from pathlib import Path


# Clean, strictly domain-agnostic engineering jury Q&A fallbacks by slide pattern
GENERIC_JURY_QA_BY_PATTERN = {
    "01-title": (
        "Pourquoi ce périmètre technique a-t-il été retenu et quel est l'enjeu ingénierie central de l'étude ?",
        "Rappeler en deux phrases le cahier des charges, le contexte opérationnel (site, norme ou système étudié) et le critère de succès quantitatif principal.",
    ),
    "17-plan": (
        "Quel est le fil conducteur logique entre les grandes étapes annoncées dans votre feuille de route ?",
        "Montrer l'enchaînement causal : cadrage & contraintes → modélisation/calcul → résultats quantifiés → dimensionnement, limites et recommandations.",
    ),
    "02-problem-statement": (
        "Quelle contrainte physique ou réglementaire rend ce problème critique par rapport à un cas standard ?",
        "Citer la contrainte dimensionnante majeure et son impact chiffré direct sur la conception ou la consommation.",
    ),
    "03-hero-visual": (
        "Comment circulent concrètement les flux (énergie, matière, air ou signal) dans votre architecture ?",
        "Suivre le schéma visuel de l'entrée vers la sortie en nommant les organes clés et les frontières du système.",
    ),
    "04-hero-kpi": (
        "Comment cet indicateur clé a-t-il été calculé et sur quel régime nominal repose-t-il ?",
        "Préciser les conditions de référence, les unités SI et l'écart relatif par rapport à la situation de base.",
    ),
    "05-governing-equation": (
        "Quel paramètre physique gouverne le plus fortement cette équation en analyse de sensibilité ?",
        "Identifier le terme dominant (exposant, débit ou écart Δ) et rappeler les hypothèses de constance retenues.",
    ),
    "06-baseline-vs-optimized": (
        "Qu'est-ce qui explique l'écart principal entre le cas de référence et le cas optimisé ?",
        "Isoler le mécanisme physique ou le levier technique responsable de l'essentiel du gain observé.",
    ),
    "07-bento-overview": (
        "Comment avez-vous vérifié la cohérence géométrique et physique des données d'entrée ?",
        "Rappeler les sources primaires, les contrôles d'ordres de grandeur et les unités SI consolidées dans la traçabilité.",
    ),
    "08-methodology-assumptions": (
        "Quelle hypothèse simplificatrice pourrait modifier le plus les résultats si elle était levée ?",
        "Indiquer la limite du modèle retenu, son domaine de validité et le sens (conservatif ou non) de l'écart attendu.",
    ),
    "09-validation-verification": (
        "Comment démontrez-vous que votre outil ou calcul est fiable face à une référence indépendante ?",
        "Présenter l'écart relatif obtenu entre le calcul analytique / référence et la simulation, en précisant la tolérance admise.",
    ),
    "10-results-dashboard": (
        "Quel est le résultat le plus contre-intuitif ou le plus structurant de ce bilan ?",
        "Pointer directement le poste dominant sur le graphique et expliquer physiquement pourquoi il pilote le dimensionnement.",
    ),
    "11-sensitivity-analysis": (
        "Comment évolue la performance si les conditions d'exploitation s'écartent du point nominal ?",
        "Décrire la pente de sensibilité observée sur les courbes et la marge de sécurité prévue face aux cas extrêmes.",
    ),
    "12-industrial-case-study": (
        "Quelles sont les conditions pratiques d'intégration et d'exploitation sur le site réel ?",
        "Mentionner les contraintes d'implantation, de maintenance, de sécurité et de retour sur investissement.",
    ),
    "13-limitations-uncertainty": (
        "Quelle est la priorité numéro un pour lever les limites actuelles du modèle ?",
        "Hiérarchiser l'action la plus rentable en précision ou en sécurité avant un déploiement industriel complet.",
    ),
    "14-recommendations": (
        "Pourquoi recommandez-vous cet ordre de priorité parmi les leviers d'optimisation ?",
        "Justifier par le ratio gain énergétique / complexité technique, la sécurité de fonctionnement et le temps de retour.",
    ),
    "15-conclusion-next-steps": (
        "Si l'on ne devait retenir qu'un seul chiffre et une seule décision d'ingénierie de votre étude, lesquels seraient-ils ?",
        "Formuler la conclusion centrale en une phrase claire suivie de la valeur de dimensionnement ou du gain principal.",
    ),
    "18-thank-you": (
        "Avez-vous des annexes prêtes pour détailler les calculs horaires, les hypothèses ou les équations ?",
        "Utiliser les boutons d'annexes masquées (cliquables directement depuis la diapositive Merci) pour projeter la preuve correspondante.",
    ),
    "19-dual-donut": (
        "Pourquoi la répartition change-t-elle autant entre les deux régimes comparés ?",
        "Comparer directement les deux pourcentages centraux et expliquer la cause physique du basculement de la charge dominante.",
    ),
}


def _extract_raw_notes(sl: dict) -> str:
    """Build exact synchronized speaker-note text matching scripts/build-deck.mjs."""
    if isinstance(sl.get("clickScript"), dict):
        cs = sl["clickScript"]
        parts = []
        key_idea = cs.get("keyIdea") or sl.get("keyIdea")
        if key_idea:
            parts.append(f"🧠 IDÉE CLÉ : {key_idea}")
        if cs.get("onScreen") or cs.get("intro"):
            parts.append(f"[À L'ÉCRAN : {cs.get('onScreen', 'Cadrage initial')}]\n{cs.get('intro', '')}".strip())
        for ci, c in enumerate(cs.get("clicks") or [], 1):
            parts.append(f"👉 [CLIC {c.get('num', ci)} → Affiche : {c.get('label', f'Bloc {ci}')}]\n{c.get('text', '')}".strip())
        if cs.get("transition"):
            parts.append(f"→ Transition : {cs['transition']}")
        return "\n\n".join(p for p in parts if p)
    raw = sl.get("notes") or ""
    if sl.get("keyIdea") and "IDÉE CLÉ" not in raw:
        raw = f"🧠 IDÉE CLÉ : {sl['keyIdea']}\n\n{raw}".strip()
    return raw


def _extract_key_idea(sl: dict, raw_notes: str) -> str:
    """Extract a 1-sentence core memory anchor for 'Le film complet'."""
    if isinstance(sl.get("clickScript"), dict) and sl["clickScript"].get("keyIdea"):
        return str(sl["clickScript"]["keyIdea"]).strip()
    if sl.get("keyIdea"):
        return str(sl["keyIdea"]).strip()
    m = re.search(r"IDÉE\s+CLÉ\s*:\s*(.+)", raw_notes, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    # Strip bracket directives and take first clean spoken sentence
    cleaned_lines = [
        ln.strip() for ln in raw_notes.splitlines()
        if ln.strip()
        and not ln.strip().startswith("[")
        and not ln.strip().startswith("👉")
        and not ln.strip().startswith("→")
    ]
    if cleaned_lines:
        first_para = cleaned_lines[0]
        m_sent = re.match(r"^(.+?[.!?])(?:\s|$)", first_para)
        sent = m_sent.group(1) if m_sent else first_para
        return sent if len(sent) <= 165 else sent[:162].rstrip() + "…"
    return (sl.get("subtitle") or sl.get("title") or "").strip()


def _resolve_slide_qa(sl: dict, deck_qa_map: dict) -> list:
    """Return list of (question, answer) pairs from slide.juryQA -> deck.juryQA -> clean generic fallback."""
    qa_list = []
    raw_qa = sl.get("juryQA")
    if not raw_qa and sl.get("id") in deck_qa_map:
        raw_qa = deck_qa_map[sl["id"]]

    if isinstance(raw_qa, dict):
        q = raw_qa.get("question") or raw_qa.get("q")
        a = raw_qa.get("answer") or raw_qa.get("a")
        if q and a:
            qa_list.append((str(q).strip(), str(a).strip()))
    elif isinstance(raw_qa, list):
        for item in raw_qa:
            if isinstance(item, dict):
                q = item.get("question") or item.get("q")
                a = item.get("answer") or item.get("a")
                if q and a:
                    qa_list.append((str(q).strip(), str(a).strip()))

    if not qa_list:
        pat = sl.get("pattern", "")
        q, a = GENERIC_JURY_QA_BY_PATTERN.get(
            pat,
            (
                "Quelles hypothèses clés conditionnent la validité des résultats présentés sur cette diapositive ?",
                "Rappeler les conditions aux limites, les unités SI et le statut de vérification consignés dans les notes techniques.",
            ),
        )
        qa_list.append((q, a))
    return qa_list


def _spoken_word_count(raw_notes: str) -> int:
    """Count only actually spoken words (excluding [À L'ÉCRAN], 👉 [CLIC N], and 🧠 IDÉE CLÉ cues)."""
    spoken_lines = []
    for ln in raw_notes.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("[À L'ÉCRAN") or s.startswith("👉") or s.startswith("🧠"):
            continue
        s = re.sub(r"^→\s*Transition\s*:\s*", "", s, flags=re.IGNORECASE)
        spoken_lines.append(s)
    return len(" ".join(spoken_lines).split())


def _resolve_presenters(meta: dict) -> list:
    """Extract list of presenter names from meta.presenters[] or split meta.author ('A & B' / 'A, B')."""
    pres = meta.get("presenters")
    if isinstance(pres, list):
        cleaned = [str(x).strip() for x in pres if str(x).strip()]
        if cleaned:
            return cleaned
    author = str(meta.get("author") or "").strip()
    if author:
        parts = [p.strip() for p in re.split(r"\s*(?:&|\bet\b|,|;|\n)\s*", author) if p.strip()]
        if parts:
            return parts
    return []


def _build_team_split_lines(slides: list, visible_indices: list, vis_weights: dict, talk_budget_sec: float, total_w: float, presenters: list) -> list:
    """Build a balanced presenter-turn handoff table when >= 2 presenters share the deck (v5.1)."""
    if len(presenters) < 2 or len(visible_indices) < 4:
        return []
    n_p = len(presenters)
    # Partition visible slides cleanly into contiguous blocks (alternating per 2-3 slides / logical axes)
    blocks = []
    # Prefer natural 2-slide chunks after Cover+Plan when count permits, else balanced contiguous slices
    cur_start = 0
    vis_n = len(visible_indices)
    chunk_size = max(2, round(vis_n / max(n_p * 2, n_p)))
    if vis_n >= n_p * 4:
        # Alternating rhythm (e.g., 1-4, 5-6, 7-8, 9-12) keeps audience attention high
        boundaries = [0]
        # First block covers Cover + Plan + first 2 content slides if >= 8 visible slides
        if vis_n >= 8 and n_p == 2:
            boundaries = [0, 4, 6, 8, vis_n]
        else:
            step = max(2, vis_n // (n_p * 2))
            pos = step
            while pos < vis_n - 1:
                boundaries.append(pos)
                pos += step
            boundaries.append(vis_n)
    else:
        boundaries = [round(k * vis_n / n_p) for k in range(n_p + 1)]

    for b_idx in range(len(boundaries) - 1):
        a, b = boundaries[b_idx], boundaries[b_idx + 1]
        if a >= b:
            continue
        sl_slice = visible_indices[a:b]
        who = presenters[b_idx % n_p]
        sec = sum(talk_budget_sec * (vis_weights.get(si, 30) / total_w) for si in sl_slice)
        mm = int(round(sec / 60.0))
        sec_str = f"~{max(1, mm)} min"
        first_num = a + 1
        last_num = b
        lbl = f"Slide {first_num:02d}" if first_num == last_num else f"Slides {first_num:02d}–{last_num:02d}"
        first_title = (slides[sl_slice[0]].get("title") or "").strip()
        last_title = (slides[sl_slice[-1]].get("title") or "").strip()
        scope = first_title if first_num == last_num else f"{first_title} → {last_title}"
        blocks.append((scope.replace("|", "\\|"), lbl, who.replace("|", "\\|"), sec_str))

    out = [
        "## 👥 Répartition conseillée du binôme / de l'équipe",
        "",
        "| Séquence | Slides | Présentateur conseillé | Temps estimé |",
        "|---|---|---|---|",
    ]
    for scope, lbl, who, sec_str in blocks:
        out.append(f"| {scope} | {lbl} | **{who}** | {sec_str} |")
    out.append("")
    return out


def generate_rehearsal(deck_path: Path, out_path: Path, prov_path: Path = None, target_min: float = 15.0, wpm: int = 125):
    deck = json.loads(deck_path.read_text(encoding="utf-8"))
    prov = json.loads(prov_path.read_text(encoding="utf-8")) if prov_path and prov_path.exists() else {"entries": []}
    slides = deck.get("slides", [])

    # Optional deck-level juryQA (either dict keyed by slide id or list of global Q&As)
    deck_qa_raw = deck.get("juryQA")
    deck_qa_map = deck_qa_raw if isinstance(deck_qa_raw, dict) else {}
    global_jury_qa = deck_qa_raw if isinstance(deck_qa_raw, list) else []

    raw_notes_list = [_extract_raw_notes(s) for s in slides]
    spoken_counts = [_spoken_word_count(rn) for rn in raw_notes_list]
    visible_indices = [i for i, s in enumerate(slides) if not s.get("hidden")]

    total_words = sum(spoken_counts[i] for i in visible_indices)
    est_talk_min = total_words / max(60, wpm)
    # Realistic live pacing includes ~15 % pauses/clicks/transitions
    est_live_min = est_talk_min * 1.15
    rec_word_low = int(round(target_min * wpm * 0.65))
    rec_word_high = int(round(target_min * wpm * 0.85))

    if est_live_min > target_min * 1.08:
        pacing_verdict = f"⚠️ Script un peu long (~{est_live_min:.1f} min estimées > {target_min:.0f} min) — raccourcir vers {rec_word_low}–{rec_word_high} mots."
    elif est_live_min < target_min * 0.50 and total_words > 0:
        pacing_verdict = f"💡 Script très concis (~{est_live_min:.1f} min parlées) — prévoir des développements fluides au tableau ou du temps Q&A."
    else:
        pacing_verdict = f"✅ Rythme confortable (~{est_live_min:.1f} min pauses/clics inclus pour un créneau de {target_min:.0f} min)."

    # Allocate proportional speaking budget across visible (non-hidden) slides
    talk_budget_sec = target_min * 60.0
    vis_weights = {i: max(30, spoken_counts[i]) for i in visible_indices}
    total_w = sum(vis_weights.values()) or 1

    lines = [
        f"# Guide de répétition & soutenance — {deck.get('meta', {}).get('title', 'Présentation')}",
        "",
        f"> **Durée cible :** `{target_min:.0f} min` · **Mots parlés (slides visibles) :** `{total_words}` mots (~{est_talk_min:.1f} min à {wpm} mots/min, ~{est_live_min:.1f} min avec clics/pauses)",
        f"> **Calibrage :** {pacing_verdict}",
        f"> **Mode :** `{deck.get('meta', {}).get('mode', 'academic-defense')}` · **Diapositives :** {len(visible_indices)} principales"
        + (f" + {len(slides) - len(visible_indices)} annexe(s) Q&A masquée(s)" if len(slides) > len(visible_indices) else ""),
        "",
        "## 🎙️ Règles d'or « Zéro par-cœur »",
        "- **Retiens le fil (1 idée clé par slide), pas les mots exacts** — reformule naturellement à l'oral.",
        "- **1 phrase courte par clic** : annonce ce que le jury regarde, puis clique pour révéler la preuve.",
        "- **Ne récite jamais les décimales déjà projetées** : commente l'ordre de grandeur et le *pourquoi* physique.",
        "",
        "---",
        "",
        f"## 🎬 Le film complet en {len(visible_indices)} phrases (mémo express)",
        "",
        "| Slide | Titre | Idée clé à retenir (1 phrase) |",
        "|---|---|---|",
    ]

    for idx_v, s_i in enumerate(visible_indices, 1):
        sl = slides[s_i]
        idea = _extract_key_idea(sl, raw_notes_list[s_i]).replace("|", "\\|")
        title_clean = (sl.get("title") or "").replace("|", "\\|")
        lines.append(f"| **{idx_v:02d}** | {title_clean} | {idea} |")
    lines.append("")

    # Compact anti-blanking key numbers cheat sheet (from deck.keyNumbers or top provenance entries)
    key_nums = deck.get("keyNumbers") or []
    if not key_nums and prov.get("entries"):
        key_nums = [
            {"label": e.get("id", ""), "value": e.get("claim", ""), "meaning": e.get("note") or e.get("reference") or ""}
            for e in prov["entries"][:8]
        ]
    if key_nums:
        lines.extend([
            "## 🔢 Chiffres clés à connaître (anti-blocage)",
            "",
            "| Repère | Valeur / Ordre de grandeur | Rôle à l'oral |",
            "|---|---|---|",
        ])
        for kn in key_nums:
            if isinstance(kn, dict):
                lbl = str(kn.get("label") or kn.get("name") or "").replace("|", "\\|")
                val = str(kn.get("value") or kn.get("claim") or "").replace("|", "\\|")
                mng = str(kn.get("meaning") or kn.get("role") or kn.get("note") or "").replace("|", "\\|")
                lines.append(f"| **{lbl}** | `{val}` | {mng} |")
        lines.append("")

    # Optional balanced team / binôme handoff table when >= 2 presenters are declared (v5.1)
    presenters = _resolve_presenters(deck.get("meta", {}))
    team_lines = _build_team_split_lines(slides, visible_indices, vis_weights, talk_budget_sec, total_w, presenters)
    if team_lines:
        lines.extend(team_lines)

    lines.extend(["---", ""])

    for idx, sl in enumerate(slides, 1):
        pat = sl.get("pattern", "")
        is_hidden = bool(sl.get("hidden"))
        raw_notes = raw_notes_list[idx - 1]
        key_idea = _extract_key_idea(sl, raw_notes)
        qa_pairs = _resolve_slide_qa(sl, deck_qa_map)

        if is_hidden:
            time_str = "Annexe Q&A (à la demande)"
        else:
            alloc_sec = int(round(talk_budget_sec * (vis_weights.get(idx - 1, 30) / total_w)))
            mm, ss = divmod(alloc_sec, 60)
            time_str = f"`{mm} min {ss:02d} s`"

        explicit_clicks = re.findall(r"\[CLIC\s+(\d+)\s*(?:→|->)?\s*(?:Affiche\s*:\s*)?([^\]]*)\]", raw_notes)
        if explicit_clicks:
            click_summary = " · ".join(
                f"[CLIC {n}] {lbl.strip()}" if lbl.strip() else f"[CLIC {n}]"
                for n, lbl in explicit_clicks
            )
        elif idx == 1 or pat in ("01-title", "17-plan", "18-thank-you", "04-hero-kpi", "04-kpi-hero") or is_hidden:
            click_summary = "0 clic — affichage immédiat (cadrage / synthèse sans micro-animation)"
        else:
            click_summary = "0 clic — affichage immédiat"

        tag_annex = " *(Annexe masquée Q&A)*" if is_hidden else ""
        lines.extend([
            f"## Diapositive {idx:02d} — {sl.get('title', '')}{tag_annex}",
            f"- **Temps conseillé :** {time_str} *(gabarit `{pat}` · {spoken_counts[idx - 1]} mots parlés)*",
            f"- **🧠 Idée clé :** {key_idea}",
            f"- **Repères d'animation (clic manuel) :** {click_summary}",
            "- **Script oral synchronisé (identique aux Notes Présentateur `.pptx`) :**",
            "",
            "\n".join(f"  > {ln}" if ln.strip() else "  >" for ln in raw_notes.splitlines()),
            "",
        ])
        for q, a in qa_pairs:
            lines.append(f"- **Question probable du jury :** *{q}*")
            lines.append(f"- **Réponse technique suggérée :** {a}")
        lines.append("")

    if global_jury_qa:
        lines.extend([
            "---",
            "",
            "## 🎯 Banque Q&A globale du jury",
            "",
        ])
        for item in global_jury_qa:
            if isinstance(item, dict):
                q = item.get("question") or item.get("q") or ""
                a = item.get("answer") or item.get("a") or ""
                if q and a:
                    lines.append(f"- **Question :** *{q}*")
                    lines.append(f"  **Réponse :** {a}")
        lines.append("")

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
    return {
        "slides": len(slides),
        "visible_slides": len(visible_indices),
        "total_note_words": total_words,
        "approx_minutes": round(est_live_min, 1),
        "out": str(out_path),
    }


def main():
    ap = argparse.ArgumentParser(description="Visual Studio v5.0 — Zero-Memorization Rehearsal Guide Generator.")
    ap.add_argument("--deck", required=True, help="Path to deck.json")
    ap.add_argument("--out", required=True, help="Path to output rehearsal-guide.md")
    ap.add_argument("--provenance", help="Optional path to provenance.json")
    ap.add_argument("--target-min", type=float, default=15.0, help="Target presentation duration in minutes")
    ap.add_argument("--wpm", type=int, default=125, help="Speaking rate in words per minute")
    args = ap.parse_args()

    res = generate_rehearsal(
        Path(args.deck),
        Path(args.out),
        Path(args.provenance) if args.provenance else None,
        target_min=args.target_min,
        wpm=args.wpm,
    )
    print(
        f"Generated rehearsal guide ({res['visible_slides']} visible / {res['slides']} total slides, "
        f"{res['total_note_words']} spoken words, ~{res['approx_minutes']} min) -> {res['out']}"
    )


if __name__ == "__main__":
    main()
