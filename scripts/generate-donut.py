#!/usr/bin/env python3
"""
Visual Studio (v5.0) — High-Resolution Apple Keynote Donut Chart Generator (300 DPI)
Creates crisp, anti-aliased proportional Donut rings on pure light backgrounds
with bold centered headline KPI + sublabel — ideal alternative to consecutive bar charts.

Usage:
  python scripts/generate-donut.py --values 1656,1403,1090,204 --colors "#0B5CAD,#3B82F6,#0D9488,#C2410C" --center "70 %" --sublabel "Air neuf" --out donut_summer.png
  python scripts/generate-donut.py --config donuts.json
"""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def make_donut(
    out_path: Path,
    values: list,
    colors: list,
    center_value: str,
    center_sublabel: str = "",
    center_color: str = None,
    bg_color: str = "#FFFFFF",
    ring_width: float = 0.28,
    dpi: int = 300,
    figsize: float = 3.4,
) -> dict:
    if not values or sum(v for v in values if v > 0) <= 0:
        raise ValueError("Donut chart requires at least one positive value.")
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    c_col = center_color or (colors[0] if colors else "#0071E3")

    fig, ax = plt.subplots(figsize=(figsize, figsize), dpi=dpi)
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    ax.pie(
        values,
        colors=colors,
        startangle=90,
        counterclock=False,
        radius=1.0,
        wedgeprops=dict(width=ring_width, edgecolor=bg_color, linewidth=2.6),
    )

    if center_sublabel:
        ax.text(
            0, 0.08, center_value, ha="center", va="center",
            fontsize=34, fontweight="bold", color=c_col, fontfamily="DejaVu Sans",
        )
        ax.text(
            0, -0.22, center_sublabel, ha="center", va="center",
            fontsize=11.5, fontweight="bold", color="#475569", fontfamily="DejaVu Sans",
        )
    else:
        ax.text(
            0, 0.0, center_value, ha="center", va="center",
            fontsize=36, fontweight="bold", color=c_col, fontfamily="DejaVu Sans",
        )

    ax.set(aspect="equal")
    plt.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    fig.savefig(str(out_path), dpi=dpi, facecolor=bg_color)
    plt.close(fig)
    return {"out": str(out_path), "dpi": dpi, "slices": len(values)}


def main():
    ap = argparse.ArgumentParser(description="Visual Studio v5.0 — 300-DPI Keynote Donut Chart Generator")
    ap.add_argument("--config", help="Optional JSON file containing a single donut dict or list of donut specs")
    ap.add_argument("--values", help="Comma-separated numeric values (e.g. 1656,1403,1090,204)")
    ap.add_argument("--colors", help="Comma-separated hex colors (e.g. #0B5CAD,#3B82F6,#0D9488,#C2410C)")
    ap.add_argument("--center", default="", help="Big centered KPI text (e.g. '70 %')")
    ap.add_argument("--sublabel", default="", help="Small centered sublabel (e.g. 'Air neuf')")
    ap.add_argument("--center-color", default=None, help="Hex color for center KPI (defaults to first slice color)")
    ap.add_argument("--bg", default="#FFFFFF", help="Light canvas background color (default: #FFFFFF)")
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--out", help="Output PNG path")
    args = ap.parse_args()

    if args.config:
        cfg_path = Path(args.config)
        raw = json.loads(cfg_path.read_text(encoding="utf-8"))
        items = raw if isinstance(raw, list) else raw.get("donuts", [raw])
        for it in items:
            out_p = Path(it["out"])
            if not out_p.is_absolute():
                out_p = (cfg_path.parent / out_p).resolve()
            res = make_donut(
                out_p,
                values=[float(v) for v in it["values"]],
                colors=it["colors"],
                center_value=str(it.get("center", "")),
                center_sublabel=str(it.get("sublabel", "")),
                center_color=it.get("center_color"),
                bg_color=it.get("bg", "#FFFFFF"),
                ring_width=float(it.get("ring_width", 0.28)),
                dpi=int(it.get("dpi", args.dpi)),
            )
            print(f"Generated Donut PNG ({res['slices']} slices @ {res['dpi']} DPI) -> {res['out']}")
    else:
        if not (args.values and args.colors and args.out):
            ap.error("Provide either --config <file.json> or --values, --colors, and --out.")
        vals = [float(x.strip()) for x in args.values.split(",") if x.strip()]
        cols = [c.strip() for c in args.colors.split(",") if c.strip()]
        res = make_donut(
            Path(args.out),
            values=vals,
            colors=cols,
            center_value=args.center,
            center_sublabel=args.sublabel,
            center_color=args.center_color,
            bg_color=args.bg,
            dpi=args.dpi,
        )
        print(f"Generated Donut PNG ({res['slices']} slices @ {res['dpi']} DPI) -> {res['out']}")


if __name__ == "__main__":
    main()
