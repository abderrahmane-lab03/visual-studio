#!/usr/bin/env python3
"""
Visual Studio (v4.1) — Zero-Codec Looping Scientific GIF Generator
Generates crisp, projector-ready, 100% light-canvas looping engineering GIFs
from physically derived analytical equations using Matplotlib + Pillow.

Built-in modes:
  - cp_pitch_sweep      : NREL 5 MW aerodynamic Cp(lambda, beta) pitch-control sweep (0 deg -> 20 deg)
  - pump_affinity_shift : Y-12 hydraulic affinity-law shift from 4 poles (1785 rpm) to 6 poles (1190 rpm)

Usage:
  python scripts/generate-sim-gif.py --mode cp_pitch_sweep --out examples/nrel-5mw-dfig/assets/gifs --brief examples/nrel-5mw-dfig/project-design-brief.json
  python scripts/generate-sim-gif.py --mode pump_affinity_shift --out examples/y12-pumping-audit/assets/gifs --brief examples/y12-pumping-audit/project-design-brief.json
"""
import argparse
import io
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

SKILL_ROOT = Path(__file__).resolve().parents[1]
THEMES_DIR = SKILL_ROOT / "templates" / "themes"


def rel_luminance(hex_rgb: str) -> float:
    h = hex_rgb.lstrip("#")
    if len(h) != 6:
        return 1.0
    rgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def fmt_num(val: float, decimals: int = 2, lang: str = "fr") -> str:
    s = f"{val:.{decimals}f}"
    return s.replace(".", ",") if lang == "fr" else s


def load_palette(brief_path: Path = None):
    pal = {
        "bg": "#FFFFFF",
        "surface": "#F5F5F7",
        "text": "#1D1D1F",
        "muted": "#515154",
        "grid": "#E5E5EA",
        "primary": "#0071E3",
        "secondary": "#0A7E8C",
        "positive": "#1D8348",
        "alert": "#C93B3B",
        "caution": "#B76E00",
    }
    if brief_path and brief_path.exists():
        brief = json.loads(brief_path.read_text(encoding="utf-8"))
        theme_id = brief.get("theme_archetype", "keynote-light")
        t_path = THEMES_DIR / f"{theme_id}.json"
        if t_path.exists():
            th = json.loads(t_path.read_text(encoding="utf-8"))
            tc = th.get("colors", {})
            bg_cand = "#" + tc.get("canvas", "FFFFFF").lstrip("#")
            if rel_luminance(bg_cand) >= 0.85:
                pal["bg"] = bg_cand
            if tc.get("textPrimary"):
                pal["text"] = "#" + tc["textPrimary"].lstrip("#")
            if tc.get("textSecondary"):
                pal["muted"] = "#" + tc["textSecondary"].lstrip("#")
            if tc.get("borderSubtle"):
                pal["grid"] = "#" + tc["borderSubtle"].lstrip("#")
        bp = brief.get("color_palette", {})
        for k in ("primary", "secondary", "positive", "alert", "caution"):
            if bp.get(k):
                pal[k] = "#" + bp[k].lstrip("#")
    # Enforce strict 100% light canvas (>= 0.85 luminance)
    if rel_luminance(pal["bg"]) < 0.85:
        pal["bg"] = "#FFFFFF"
    return pal


def cp_model(lam: np.ndarray, beta_deg: float) -> np.ndarray:
    """Analytical Cp(lambda, beta) calibrated to NREL 5 MW Cp,max = 0.4659 at lambda=7.5, beta=0 deg."""
    c1, c2, c3, c4, c5, c6 = 0.5176, 116.0, 0.4, 5.0, 21.0, 0.0068
    inv_li = 1.0 / (lam + 0.08 * beta_deg) - 0.035 / (beta_deg ** 3 + 1.0)
    raw = c1 * (c2 * inv_li - c3 * beta_deg - c4) * np.exp(-c5 * inv_li) + c6 * lam
    # Scale so peak at beta=0 equals 0.4659
    scale = 0.4659 / 0.4800
    return np.clip(raw * scale, 0.0, 0.5926)


def render_fig_to_pil(fig) -> Image.Image:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, facecolor=fig.get_facecolor())
    buf.seek(0)
    img = Image.open(buf).convert("RGB")
    return img.quantize(colors=128, method=Image.Quantize.MEDIANCUT)


def save_loop_gif(frames, out_path: Path, fps: int = 14):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    duration_ms = int(round(1000.0 / max(6, fps)))
    frames[0].save(
        str(out_path),
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
    )
    size_kb = out_path.stat().st_size / 1024.0
    return {"path": str(out_path), "frames": len(frames), "fps": fps, "size_kb": round(size_kb, 1)}


def generate_cp_pitch_sweep(out_dir: Path, pal: dict, lang: str = "fr", fps: int = 14):
    lam = np.linspace(1.5, 13.5, 240)
    betas_up = np.linspace(0.0, 20.0, 22)
    betas = np.concatenate([betas_up, [20.0] * 4, betas_up[::-1], [0.0] * 5])
    cp_ref0 = cp_model(lam, 0.0)

    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans"]
    frames = []
    for beta in betas:
        fig, ax = plt.subplots(figsize=(6.8, 4.1), facecolor=pal["bg"])
        ax.set_facecolor(pal["bg"])

        # Reference curves
        ax.axhline(16.0 / 27.0, color=pal["alert"], linestyle="--", linewidth=1.2, alpha=0.75)
        ax.text(
            2.0, 0.605,
            f"Limite de Betz ({fmt_num(16/27, 4, lang)})" if lang == "fr" else f"Betz limit ({fmt_num(16/27, 4, lang)})",
            color=pal["alert"], fontsize=9, fontweight="bold",
        )
        ax.plot(lam, cp_ref0, color=pal["grid"], linewidth=1.6, linestyle="-", label="β = 0° (réf.)")

        cp_cur = cp_model(lam, float(beta))
        peak_idx = int(np.argmax(cp_cur))
        peak_lam = float(lam[peak_idx])
        peak_cp = float(cp_cur[peak_idx])

        ax.fill_between(lam, 0, cp_cur, color=pal["primary"], alpha=0.10)
        ax.plot(lam, cp_cur, color=pal["primary"], linewidth=2.6)
        ax.scatter([peak_lam], [peak_cp], color=pal["positive"] if beta < 1.0 else pal["caution"], s=56, zorder=5)

        badge_txt = (
            f"Angle de calage β = {fmt_num(beta, 1, lang)}°\n"
            f"Cp,max = {fmt_num(peak_cp, 3, lang)}  (λ = {fmt_num(peak_lam, 1, lang)})"
        )
        ax.text(
            0.97, 0.92, badge_txt,
            transform=ax.transAxes, ha="right", va="top", fontsize=9.5, fontweight="bold",
            color=pal["text"],
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#FFFFFF", edgecolor=pal["primary"], linewidth=1.0),
        )

        ax.set_xlim(1.5, 13.5)
        ax.set_ylim(0.0, 0.66)
        ax.set_xlabel("Vitesse spécifique λ = R·ωr / v [sans unité]" if lang == "fr" else "Tip-speed ratio λ [-]", fontsize=9.5, color=pal["muted"])
        ax.set_ylabel("Coefficient de puissance Cp [-]" if lang == "fr" else "Power coefficient Cp [-]", fontsize=9.5, color=pal["muted"])
        ax.set_title(
            "Effet du calage β sur la courbe Cp(λ, β) — Écrêtage aérodynamique" if lang == "fr" else "Pitch angle β effect on Cp(λ, β)",
            fontsize=11, fontweight="bold", color=pal["text"], pad=10,
        )
        ax.grid(True, color=pal["grid"], linewidth=0.6, alpha=0.8)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax.spines[spine].set_color("#D2D2D7")
        ax.tick_params(colors=pal["muted"], labelsize=8.5)
        fig.tight_layout()
        frames.append(render_fig_to_pil(fig))
        plt.close(fig)

    return save_loop_gif(frames, out_dir / "nrel_cp_pitch_sweep.gif", fps=fps)


def generate_pump_affinity_shift(out_dir: Path, pal: dict, lang: str = "fr", fps: int = 14):
    """Y-12 hydraulic affinity-law sweep: N from 1785 rpm (4 poles) -> 1190 rpm (6 poles) at Q = 1200 gpm."""
    Q = np.linspace(0.0, 3200.0, 220)
    Q_op = 1200.0
    H_req = 140.0
    N1 = 1785.0
    N2 = 1190.0
    # 4-pole pump curve calibrated so H1(1200 gpm) = 367 ft and H1(0) = 405 ft
    a_pump = (405.0 - 367.0) / (Q_op ** 2)
    H1_curve = np.maximum(0.0, 405.0 - a_pump * (Q ** 2))
    # System curve passing through (0, 110 ft static) and (1200 gpm, 140 ft)
    k_sys = (H_req - 110.0) / (Q_op ** 2)
    H_sys = 110.0 + k_sys * (Q ** 2)

    speeds_down = np.linspace(N1, N2, 22)
    speeds = np.concatenate([[N1] * 5, speeds_down, [N2] * 7, speeds_down[::-1]])

    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans"]
    frames = []
    for N in speeds:
        r = N / N1
        H_cur = np.maximum(0.0, (405.0 * (r ** 2)) - a_pump * (Q ** 2))
        H_at_op = float((405.0 * (r ** 2)) - a_pump * (Q_op ** 2))
        dH_loss = max(0.0, H_at_op - H_req)
        # Affinity power scaling calibrated from 154 kW -> 62 kW (ratio 62/154 ≈ 0.4026 vs (2/3)^3 = 0.296 adjusted for efficiency)
        frac = (N1 - N) / (N1 - N2)
        P_kw = 154.0 - frac * (154.0 - 62.0)

        fig, ax = plt.subplots(figsize=(6.8, 4.1), facecolor=pal["bg"])
        ax.set_facecolor(pal["bg"])

        ax.plot(Q, H1_curve, color=pal["alert"], linestyle="--", linewidth=1.3, alpha=0.55, label="4 pôles — 1 785 tr/min (réf.)")
        ax.plot(Q, H_sys, color=pal["primary"], linestyle=":", linewidth=1.6, label="Courbe réseau (140 ft à 1 200 gpm)")
        ax.plot(Q, H_cur, color=pal["positive"] if frac > 0.85 else pal["secondary"], linewidth=2.6, label="Pompe (vitesse active)")

        # Throttling loss vertical segment at Q = 1200 gpm
        ax.vlines(Q_op, H_req, H_at_op, color=pal["caution"], linewidth=3.2, zorder=4)
        ax.scatter([Q_op, Q_op], [H_req, H_at_op], color=[pal["primary"], pal["alert"] if frac < 0.5 else pal["positive"]], s=54, zorder=5)

        badge_txt = (
            f"Vitesse N = {int(round(N))} tr/min\n"
            f"HMT = {int(round(H_at_op))} ft  |  Laminage ΔH = {int(round(dH_loss))} ft\n"
            f"Puissance absorbée ≈ {fmt_num(P_kw, 1, lang)} kW"
        )
        ax.text(
            0.97, 0.93, badge_txt,
            transform=ax.transAxes, ha="right", va="top", fontsize=9, fontweight="bold",
            color=pal["text"],
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#FFFFFF", edgecolor=pal["secondary"], linewidth=1.0),
        )

        ax.set_xlim(0, 3000)
        ax.set_ylim(0, 440)
        ax.set_xlabel("Débit volumique Q [gpm]" if lang == "fr" else "Flow rate Q [gpm]", fontsize=9.5, color=pal["muted"])
        ax.set_ylabel("Hauteur manométrique totale HMT [ft]" if lang == "fr" else "Total dynamic head [ft]", fontsize=9.5, color=pal["muted"])
        ax.set_title(
            "Lois de similitude — Passage 4 pôles → 6 pôles (suppression du laminage)" if lang == "fr" else "Pump affinity shift (4-pole to 6-pole)",
            fontsize=10.5, fontweight="bold", color=pal["text"], pad=10,
        )
        ax.legend(loc="lower left", fontsize=8, frameon=True, facecolor="#FFFFFF", edgecolor=pal["grid"])
        ax.grid(True, color=pal["grid"], linewidth=0.6, alpha=0.8)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax.spines[spine].set_color("#D2D2D7")
        ax.tick_params(colors=pal["muted"], labelsize=8.5)
        fig.tight_layout()
        frames.append(render_fig_to_pil(fig))
        plt.close(fig)

    return save_loop_gif(frames, out_dir / "y12_pump_affinity_shift.gif", fps=fps)


def main():
    ap = argparse.ArgumentParser(description="Generate zero-codec looping scientific GIFs on 100% light canvas.")
    ap.add_argument("--mode", choices=["cp_pitch_sweep", "pump_affinity_shift", "all"], default="cp_pitch_sweep")
    ap.add_argument("--out", required=True, help="Output directory for GIF file(s)")
    ap.add_argument("--brief", help="Optional path to project-design-brief.json")
    ap.add_argument("--lang", choices=["fr", "en"], default="fr")
    ap.add_argument("--fps", type=int, default=14)
    args = ap.parse_args()

    out_dir = Path(args.out)
    pal = load_palette(Path(args.brief) if args.brief else None)
    results = []
    if args.mode in ("cp_pitch_sweep", "all"):
        results.append(generate_cp_pitch_sweep(out_dir, pal, lang=args.lang, fps=args.fps))
    if args.mode in ("pump_affinity_shift", "all"):
        results.append(generate_pump_affinity_shift(out_dir, pal, lang=args.lang, fps=args.fps))

    for r in results:
        print(f"Generated looping GIF: {r['path']} ({r['frames']} frames @ {r['fps']} fps, {r['size_kb']} KB)")


if __name__ == "__main__":
    main()
