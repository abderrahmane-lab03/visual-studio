#!/usr/bin/env python3
"""
Visual Studio (v5.1) — Publication-Grade 300-DPI Conceptual Visuals Generator
Generates crisp, zero-overlap Matplotlib conceptual diagrams matching any light theme/brief palette:
  1. venn3     — 3-ring alignment Venn diagram (with white pill halos on pairwise intersections + central medallion)
  2. matrix2x2 — 2x2 Priority / Competency Audit Matrix (4 labeled quadrants + non-overlapping skill markers)
  3. pdca      — 4-quadrant Continuous Improvement Loop (PDCA / Kaizen with outer rim badges + clockwise arrows)

Usage:
  python scripts/generate-concept-visuals.py --config concepts.json
  python scripts/generate-concept-visuals.py --type pdca --out assets/pdca.png [--brief project-design-brief.json]
"""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch, Wedge

SKILL_ROOT = Path(__file__).resolve().parents[1]
TOKENS_PATH = SKILL_ROOT / "templates" / "design-tokens.json"

plt.rcParams["font.family"] = "DejaVu Sans"


def load_palette(brief_path=None):
    base = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))["colors"]
    pal = {
        "bg": "#FAF8F5",
        "white": "#FFFFFF",
        "border": f"#{base.get('border', 'D6D1C7')}",
        "text_primary": "#1C1917",
        "text_secondary": "#44403C",
        "text_muted": "#78716C",
        "primary": f"#{base.get('accentPrimary', '0369A1')}",
        "teal": f"#{base.get('accentTeal', '0F766E')}",
        "positive": f"#{base.get('semanticPositive', '059669')}",
        "caution": f"#{base.get('semanticCaution', 'C2410C')}",
    }
    if brief_path and Path(brief_path).exists():
        brief = json.loads(Path(brief_path).read_text(encoding="utf-8"))
        bp = brief.get("color_palette", {})
        if bp.get("primary"):
            pal["primary"] = bp["primary"]
        if bp.get("secondary"):
            pal["teal"] = bp["secondary"]
        if bp.get("positive"):
            pal["positive"] = bp["positive"]
        if bp.get("caution"):
            pal["caution"] = bp["caution"]
        theme_id = brief.get("theme_archetype")
        theme_p = SKILL_ROOT / "templates" / "themes" / f"{theme_id}.json"
        if theme_id and theme_p.exists():
            tc = json.loads(theme_p.read_text(encoding="utf-8")).get("colors", {})
            if tc.get("canvas"):
                pal["bg"] = f"#{tc['canvas']}"
            if tc.get("border"):
                pal["border"] = f"#{tc['border']}"
            if tc.get("textPrimary"):
                pal["text_primary"] = f"#{tc['textPrimary']}"
            if tc.get("textSecondary"):
                pal["text_secondary"] = f"#{tc['textSecondary']}"
            if tc.get("textMuted"):
                pal["text_muted"] = f"#{tc['textMuted']}"
    return pal


def render_venn3(out_path: Path, cfg: dict, pal: dict, dpi: int = 300):
    bg = cfg.get("bg", pal["bg"])
    fig, ax = plt.subplots(figsize=(5.6, 5.15), dpi=dpi)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(-2.55, 2.55)
    ax.set_ylim(-2.58, 2.40)
    ax.set_aspect("equal")
    ax.axis("off")

    outer = Circle((0, 0.04), 2.22, facecolor="none", edgecolor=pal["border"], linewidth=1.1, linestyle=(0, (4, 4)), zorder=1)
    ax.add_patch(outer)

    default_rings = [
        {"title": "VALEURS", "sub": "Principes &\nrepères éthiques", "color": pal["primary"], "fill": "#BAE6FD"},
        {"title": "PAROLES", "sub": "Promesses &\ntransparence", "color": pal["teal"], "fill": "#99F6E4"},
        {"title": "ACTES", "sub": "Décisions &\ncomportements", "color": pal["positive"], "fill": "#A7F3D0"},
    ]
    user_rings = cfg.get("rings") or default_rings
    geom = [
        ((0.0, 0.84), (0.0, 1.32)),
        ((-0.84, -0.54), (-1.18, -0.82)),
        ((0.84, -0.54), (1.18, -0.82)),
    ]
    for i in range(3):
        r_cfg = {**default_rings[i], **(user_rings[i] if i < len(user_rings) else {})}
        (cx, cy), (tx, ty) = geom[i]
        ax.add_patch(Circle((cx, cy), 1.18, facecolor=r_cfg["fill"], edgecolor="none", alpha=0.40, zorder=2))
        ax.add_patch(Circle((cx, cy), 1.18, facecolor="none", edgecolor=r_cfg["color"], linewidth=2.2, zorder=3))
        ax.text(tx, ty + 0.16, r_cfg["title"], ha="center", va="center", fontsize=11.5, fontweight="bold", color=r_cfg["color"], zorder=6)
        ax.text(tx, ty - 0.18, r_cfg["sub"], ha="center", va="center", fontsize=8.8, color=pal["text_secondary"], linespacing=1.25, zorder=6)

    intersections = cfg.get("intersections") or ["Sincérité", "Cohérence", "Fiabilité"]
    pill_box = dict(boxstyle="round,pad=0.22,rounding_size=0.18", facecolor=pal["white"], edgecolor=pal["border"], linewidth=0.7, alpha=0.95)
    inter_pos = [(-0.80, 0.28), (0.80, 0.28), (0.0, -1.04)]
    for (ix, iy), lbl in zip(inter_pos, intersections):
        ax.text(ix, iy, lbl, ha="center", va="center", fontsize=8.2, fontweight="bold", color=pal["text_primary"], bbox=pill_box, zorder=7)

    center_title = cfg.get("center_title", "INTÉGRITÉ")
    center_sub = cfg.get("center_sub", "Confiance")
    ax.add_patch(Circle((0, -0.04), 0.50, facecolor=pal["white"], edgecolor=pal["text_primary"], linewidth=2.1, zorder=8))
    ax.text(0, 0.06, center_title, ha="center", va="center", fontsize=9.6, fontweight="bold", color=pal["text_primary"], zorder=9)
    ax.text(0, -0.17, center_sub, ha="center", va="center", fontsize=8.2, fontweight="bold", color=pal["caution"], zorder=9)

    caption = cfg.get("caption", "Schéma conceptuel · Alignement des trois dimensions")
    if caption:
        ax.text(0, -2.42, caption, ha="center", va="center", fontsize=8.0, style="italic", color=pal["text_muted"])

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, facecolor=bg)
    plt.close(fig)
    return str(out_path)


def render_matrix2x2(out_path: Path, cfg: dict, pal: dict, dpi: int = 300):
    bg = cfg.get("bg", pal["white"])
    fig, ax = plt.subplots(figsize=(6.4, 5.15), dpi=dpi)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    default_quads = [
        {"title": "PRIORITÉS DE PROGRESSION", "sub": "Fort impact · À développer en priorité", "fill": "#FFF7ED", "color": pal["caution"]},
        {"title": "FORCES CLÉS À VALORISER", "sub": "Fort impact · Leviers immédiats", "fill": "#ECFDF5", "color": pal["positive"]},
        {"title": "VEILLE CIBLÉE", "sub": "Impact modéré · Observer selon le poste", "fill": "#F5F3EE", "color": pal["text_muted"]},
        {"title": "ACQUIS DE SOUTIEN", "sub": "Bien maîtrisés · À entretenir", "fill": "#F0F9FF", "color": pal["primary"]},
    ]
    user_quads = cfg.get("quadrants") or default_quads
    q_boxes = [
        (0.08, 5.08, 4.84, 4.84, (2.5, 9.32), -0.46),
        (5.08, 5.08, 4.84, 4.84, (7.5, 9.32), -0.46),
        (0.08, 0.08, 4.84, 4.84, (2.5, 0.62), 0.46),
        (5.08, 0.08, 4.84, 4.84, (7.5, 0.62), 0.46),
    ]
    for i in range(4):
        q = {**default_quads[i], **(user_quads[i] if i < len(user_quads) else {})}
        qx, qy, qw, qh, (tx, ty), sub_off = q_boxes[i]
        ax.add_patch(FancyBboxPatch((qx, qy), qw, qh, boxstyle="round,pad=0.04,rounding_size=0.18",
                                    facecolor=q["fill"], edgecolor=pal["border"], linewidth=0.9, zorder=1))
        ax.text(tx, ty, q["title"], ha="center", va="center", fontsize=8.8, fontweight="bold", color=q["color"], zorder=3)
        ax.text(tx, ty + sub_off, q["sub"], ha="center", va="center", fontsize=7.6, color=pal["text_secondary"], zorder=3)

    ax.axhline(5.0, color=pal["text_muted"], linewidth=1.1, linestyle="--", alpha=0.65, zorder=2)
    ax.axvline(5.0, color=pal["text_muted"], linewidth=1.1, linestyle="--", alpha=0.65, zorder=2)

    default_pts = [
        {"x": 1.85, "y": 7.85, "label": "Priorité A", "color": pal["caution"]},
        {"x": 7.55, "y": 8.05, "label": "Force clé A", "color": pal["positive"]},
        {"x": 7.50, "y": 3.65, "label": "Acquis socle", "color": pal["primary"]},
        {"x": 2.50, "y": 3.55, "label": "Veille", "color": pal["text_muted"]},
    ]
    for pt in (cfg.get("points") or default_pts):
        px, py = float(pt["x"]), float(pt["y"])
        col = pt.get("color", pal["primary"])
        ax.scatter([px], [py], s=115, color=col, edgecolors=bg, linewidths=1.8, zorder=5)
        ax.text(px + float(pt.get("dx", 0)), py + float(pt.get("dy", -0.35)), pt["label"],
                ha="center", va="top", fontsize=8.2, fontweight="bold", color=pal["text_primary"], linespacing=1.15, zorder=6)

    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax.spines[sp].set_color(pal["text_secondary"])
        ax.spines[sp].set_linewidth(1.3)

    ax.set_xlabel(cfg.get("xlabel", "Niveau de maîtrise actuelle  (Faible → Élevé)"), fontsize=9.8, fontweight="bold", color=pal["text_primary"], labelpad=8)
    ax.set_ylabel(cfg.get("ylabel", "Impact sur la performance  (Modéré → Stratégique)"), fontsize=9.8, fontweight="bold", color=pal["text_primary"], labelpad=8)
    ax.set_title(cfg.get("title", "Matrice d'audit personnel (exemple conceptuel)"), fontsize=11.0, fontweight="bold", color=pal["text_primary"], pad=10)

    plt.tight_layout(pad=0.6)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, facecolor=bg)
    plt.close(fig)
    return str(out_path)


def render_pdca(out_path: Path, cfg: dict, pal: dict, dpi: int = 300):
    bg = cfg.get("bg", pal["bg"])
    fig, ax = plt.subplots(figsize=(5.4, 5.15), dpi=dpi)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(-2.65, 2.65)
    ax.set_ylim(-2.68, 2.58)
    ax.set_aspect("equal")
    ax.axis("off")

    r_out, r_in, cy0 = 2.18, 1.00, 0.08
    default_steps = [
        {"code": "P", "title": "PLANIFIER", "sub": "Objectif clair &\ncritères qualité", "color": pal["primary"], "fill": "#E0F2FE"},
        {"code": "D", "title": "EXÉCUTER", "sub": "Initiative &\nsoin du détail", "color": pal["teal"], "fill": "#CCFBF1"},
        {"code": "C", "title": "VÉRIFIER", "sub": "Relecture croisée\n& feedback", "color": pal["caution"], "fill": "#FFEDD5"},
        {"code": "A", "title": "AJUSTER", "sub": "Corriger &\nstandardiser", "color": pal["positive"], "fill": "#D1FAE5"},
    ]
    user_steps = cfg.get("steps") or default_steps
    geom = [
        (96, 174, 131, 166),
        (6, 84, 49, 14),
        (276, 354, 311, 346),
        (186, 264, 229, 194),
    ]
    cols = []
    for i in range(4):
        st = {**default_steps[i], **(user_steps[i] if i < len(user_steps) else {})}
        cols.append(st["color"])
        t1, t2, text_deg, badge_deg = geom[i]
        ax.add_patch(Wedge((0, cy0), r_out, t1, t2, width=r_out - r_in, facecolor=st["fill"], edgecolor=st["color"], linewidth=2.0, zorder=2))
        b_ang = np.deg2rad(badge_deg)
        bx, by = (r_out + 0.02) * np.cos(b_ang), cy0 + (r_out + 0.02) * np.sin(b_ang)
        ax.add_patch(Circle((bx, by), 0.25, facecolor=st["color"], edgecolor=bg, linewidth=2.4, zorder=6))
        ax.text(bx, by, st["code"], ha="center", va="center", fontsize=11.5, fontweight="bold", color=pal["white"], zorder=7)
        t_ang = np.deg2rad(text_deg)
        tx, ty = 1.62 * np.cos(t_ang), cy0 + 1.62 * np.sin(t_ang)
        ax.text(tx, ty + 0.17, st["title"], ha="center", va="center", fontsize=9.2, fontweight="bold", color=st["color"], zorder=5)
        ax.text(tx, ty - 0.16, st["sub"], ha="center", va="center", fontsize=7.6, color=pal["text_secondary"], linespacing=1.20, zorder=5)

    r_arr = 1.59
    arrows = [
        ((-0.18, cy0 + r_arr), (0.20, cy0 + r_arr), cols[0]),
        ((r_arr, cy0 + 0.19), (r_arr, cy0 - 0.19), cols[1]),
        ((0.18, cy0 - r_arr), (-0.20, cy0 - r_arr), cols[2]),
        ((-r_arr, cy0 - 0.19), (-r_arr, cy0 + 0.19), cols[3]),
    ]
    for p1, p2, col in arrows:
        ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>,head_length=5.5,head_width=3.8", color=col, linewidth=2.1, zorder=8))

    ax.add_patch(Circle((0, cy0), 0.85, facecolor=pal["white"], edgecolor=pal["border"], linewidth=1.6, zorder=4))
    ax.text(0, cy0 + 0.34, cfg.get("center_kicker", "KAIZEN"), ha="center", va="center", fontsize=9.0, fontweight="bold", color=pal["positive"], zorder=5)
    ax.text(0, cy0 + 0.02, cfg.get("center_title", "Norme\nd'excellence"), ha="center", va="center", fontsize=11.5, fontweight="bold", color=pal["text_primary"], linespacing=1.12, zorder=5)
    ax.text(0, cy0 - 0.42, cfg.get("center_sub", "Progrès continu"), ha="center", va="center", fontsize=8.0, color=pal["text_muted"], zorder=5)

    caption = cfg.get("caption", "Roue de Deming (PDCA) appliquée aux standards de travail")
    if caption:
        ax.text(0, -2.46, caption, ha="center", va="center", fontsize=8.0, style="italic", color=pal["text_muted"])

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, facecolor=bg)
    plt.close(fig)
    return str(out_path)


RENDERERS = {"venn3": render_venn3, "matrix2x2": render_matrix2x2, "pdca": render_pdca}


def main():
    ap = argparse.ArgumentParser(description="Visual Studio v5.1 — 300-DPI Conceptual Visuals Generator")
    ap.add_argument("--config", help="JSON file containing a single visual spec or list under 'visuals'")
    ap.add_argument("--type", choices=list(RENDERERS.keys()), help="Conceptual visual type (venn3, matrix2x2, pdca)")
    ap.add_argument("--out", help="Output PNG path")
    ap.add_argument("--brief", help="Optional project-design-brief.json to harmonize colors")
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    pal = load_palette(args.brief)
    if args.config:
        cfg_path = Path(args.config)
        raw = json.loads(cfg_path.read_text(encoding="utf-8"))
        items = raw if isinstance(raw, list) else raw.get("visuals", [raw])
        for it in items:
            vtype = it.get("type")
            if vtype not in RENDERERS:
                raise ValueError(f"Unknown conceptual visual type: {vtype}")
            out_p = Path(it["out"])
            if not out_p.is_absolute():
                out_p = (cfg_path.parent / out_p).resolve()
            item_pal = load_palette(it.get("brief") or args.brief)
            res = RENDERERS[vtype](out_p, it, item_pal, dpi=int(it.get("dpi", args.dpi)))
            print(f"Generated conceptual visual ({vtype} @ {it.get('dpi', args.dpi)} DPI) -> {res}")
    else:
        if not (args.type and args.out):
            ap.error("Provide either --config <file.json> or --type <venn3|matrix2x2|pdca> and --out <path.png>.")
        res = RENDERERS[args.type](Path(args.out), {}, pal, dpi=args.dpi)
        print(f"Generated conceptual visual ({args.type} @ {args.dpi} DPI) -> {res}")


if __name__ == "__main__":
    main()
