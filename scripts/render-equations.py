#!/usr/bin/env python3
"""
Visual Studio — Equation Renderer (LaTeX/mathtext -> SVG + 300 DPI transparent PNG)
Uses Matplotlib's built-in STIX mathtext engine so equations render crisply on Windows
without requiring external TeX/MiKTeX installations, and embed reliably in PowerPoint & LibreOffice.
"""
import argparse
import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render_equation(latex: str, out_base: Path, fontsize: int = 24, color: str = "#1D1D1F", dpi: int = 300):
    plt.rcParams["mathtext.fontset"] = "stix"
    plt.rcParams["font.family"] = "STIXGeneral"

    fig = plt.figure(figsize=(6.0, 1.4), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.patch.set_alpha(0.0)

    ax.text(
        0.5,
        0.5,
        f"${latex}$",
        fontsize=fontsize,
        color=color,
        ha="center",
        va="center",
    )

    out_base.parent.mkdir(parents=True, exist_ok=True)
    png_path = out_base.with_suffix(".png")
    svg_path = out_base.with_suffix(".svg")
    fig.savefig(png_path, dpi=dpi, transparent=True, bbox_inches="tight", pad_inches=0.08)
    fig.savefig(svg_path, transparent=True, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    return png_path, svg_path


def main():
    ap = argparse.ArgumentParser(description="Render LaTeX equations to SVG and 300 DPI PNG.")
    ap.add_argument("--config", "--spec", dest="config", required=True, help="JSON file with list of {id, latex, fontsize?, color?}")
    ap.add_argument("--outdir", "--out", dest="outdir", required=True, help="Output directory for equation assets")
    ap.add_argument("--brief", help="Optional project-design-brief.json to inherit accent palette")
    ap.add_argument("--theme", choices=["light", "dark"], default="light", help="Theme surface for default math ink color")
    ap.add_argument("--accent", help="Optional accent hex color (e.g. #0284C7)")
    args = ap.parse_args()

    accent = args.accent
    if not accent and args.brief and Path(args.brief).exists():
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        accent = brief.get("color_palette", {}).get("primary")

    default_ink = "#F8FAFC" if args.theme == "dark" else "#1D1D1F"
    items = json.loads(Path(args.config).read_text(encoding="utf-8"))
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    for item in items:
        eq_id = item["id"]
        color = item.get("color", accent if item.get("useAccent") and accent else default_ink)
        png_p, svg_p = render_equation(
            item["latex"],
            outdir / eq_id,
            fontsize=item.get("fontsize", 24),
            color=color,
        )
        print(f"Rendered equation {eq_id} (theme={args.theme}): {png_p.name}, {svg_p.name}")


if __name__ == "__main__":
    main()
