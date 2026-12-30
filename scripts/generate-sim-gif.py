#!/usr/bin/env python3
"""
Visual Studio (v5.0) — Zero-Codec PDF-Safe Looping Scientific GIF Generator
Generates crisp, projector-ready, 100% light-canvas looping engineering GIFs
from physically derived analytical equations using Matplotlib + Pillow.

Universal PDF-Safe Frame 0 Rule (v4.3+):
  Every generated scientific GIF places the COMPLETE, fully readable final/envelope
  trajectory state in Frame 0 (held ~0.8 s / 800 ms), followed by the progressive
  animated build in a continuous loop. Any PDF or print export (which freezes Frame 0)
  therefore displays a complete, jury-ready diagram while Slideshow (F5) stays fluid.

Built-in modes:
  - cp_pitch_sweep      : NREL 5 MW aerodynamic Cp(lambda, beta) pitch-control sweep (0 deg -> 20 deg)
  - pump_affinity_shift : Y-12 hydraulic affinity-law shift from 4 poles (1785 rpm) to 6 poles (1190 rpm)
  - psychrometric_cycle : Magnus-Tetens moist-air HVAC process path (with guaranteed highlight_rh curve)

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


def save_loop_gif(frames, out_path: Path, fps: int = 14, frame0_hold_ms: int = 800):
    """Save looping GIF with PDF-safe Frame 0 held ~0.8 s (default 800 ms) before progressive loop."""
    if not frames:
        raise ValueError("save_loop_gif requires at least 1 frame.")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    step_ms = int(round(1000.0 / max(6, fps)))
    if len(frames) == 1:
        durations = [max(step_ms, int(frame0_hold_ms))]
    else:
        durations = [max(step_ms, int(frame0_hold_ms))] + [step_ms] * (len(frames) - 1)
    frames[0].save(
        str(out_path),
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    size_kb = out_path.stat().st_size / 1024.0
    return {
        "path": str(out_path),
        "frames": len(frames),
        "fps": fps,
        "frame0_hold_ms": durations[0],
        "size_kb": round(size_kb, 1),
    }


def _render_cp_complete_frame0(lam: np.ndarray, cp_ref0: np.ndarray, pal: dict, lang: str) -> Image.Image:
    """Universal Frame 0: Complete, readable Cp(lambda, beta) family (0°..20°) for PDF/print export."""
    fig, ax = plt.subplots(figsize=(6.8, 4.1), facecolor=pal["bg"])
    ax.set_facecolor(pal["bg"])

    ax.axhline(16.0 / 27.0, color=pal["alert"], linestyle="--", linewidth=1.2, alpha=0.75)
    ax.text(
        2.0, 0.605,
        f"Limite de Betz ({fmt_num(16/27, 4, lang)})" if lang == "fr" else f"Betz limit ({fmt_num(16/27, 4, lang)})",
        color=pal["alert"], fontsize=9, fontweight="bold",
    )

    for b_val, alpha_v, lw in [(20.0, 0.35, 1.4), (15.0, 0.45, 1.5), (10.0, 0.55, 1.7), (5.0, 0.72, 1.9)]:
        ax.plot(lam, cp_model(lam, b_val), color=pal["secondary"], linewidth=lw, alpha=alpha_v)

    peak_idx = int(np.argmax(cp_ref0))
    peak_lam = float(lam[peak_idx])
    peak_cp = float(cp_ref0[peak_idx])

    ax.fill_between(lam, 0, cp_ref0, color=pal["primary"], alpha=0.10)
    ax.plot(lam, cp_ref0, color=pal["primary"], linewidth=2.6, label="β = 0° (optimal)")
    ax.scatter([peak_lam], [peak_cp], color=pal["positive"], s=60, zorder=5)

    badge_txt = (
        f"Famille complète β = 0° → 20°\n"
        f"Cp,max = {fmt_num(peak_cp, 3, lang)}  (λ = {fmt_num(peak_lam, 1, lang)}, β = 0°)"
        if lang == "fr"
        else f"Complete family β = 0° → 20°\nCp,max = {fmt_num(peak_cp, 3, lang)}  (λ = {fmt_num(peak_lam, 1, lang)}, β = 0°)"
    )
    ax.text(
        0.97, 0.92, badge_txt,
        transform=ax.transAxes, ha="right", va="top", fontsize=9.2, fontweight="bold",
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
    img = render_fig_to_pil(fig)
    plt.close(fig)
    return img


def generate_cp_pitch_sweep(out_dir: Path, pal: dict, lang: str = "fr", fps: int = 14, frame0_hold_ms: int = 800):
    lam = np.linspace(1.5, 13.5, 240)
    betas_up = np.linspace(0.0, 20.0, 22)
    betas = np.concatenate([betas_up, [20.0] * 4, betas_up[::-1], [0.0] * 5])
    cp_ref0 = cp_model(lam, 0.0)

    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans"]
    # Frame 0: complete, readable multi-beta family (PDF/print-safe)
    frames = [_render_cp_complete_frame0(lam, cp_ref0, pal, lang)]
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

    return save_loop_gif(frames, out_dir / "nrel_cp_pitch_sweep.gif", fps=fps, frame0_hold_ms=frame0_hold_ms)


def _render_pump_complete_frame0(Q: np.ndarray, H1_curve: np.ndarray, H_sys: np.ndarray, a_pump: float, Q_op: float, H_req: float, N1: float, N2: float, pal: dict, lang: str) -> Image.Image:
    """Universal Frame 0: Complete 4-pole vs 6-pole affinity shift & full throttling savings for PDF/print export."""
    r2 = N2 / N1
    H2_curve = np.maximum(0.0, (405.0 * (r2 ** 2)) - a_pump * (Q ** 2))
    H1_op = float(405.0 - a_pump * (Q_op ** 2))
    H2_op = float((405.0 * (r2 ** 2)) - a_pump * (Q_op ** 2))

    fig, ax = plt.subplots(figsize=(6.8, 4.1), facecolor=pal["bg"])
    ax.set_facecolor(pal["bg"])

    ax.plot(Q, H1_curve, color=pal["alert"], linestyle="--", linewidth=1.6, alpha=0.80, label="4 pôles — 1 785 tr/min (réf.)")
    ax.plot(Q, H_sys, color=pal["primary"], linestyle=":", linewidth=1.7, label="Courbe réseau (140 ft à 1 200 gpm)")
    ax.plot(Q, H2_curve, color=pal["positive"], linewidth=2.6, label="6 pôles — 1 190 tr/min (optimisé)")

    ax.vlines(Q_op, H_req, H1_op, color=pal["caution"], linewidth=2.8, linestyle="-", alpha=0.85, zorder=4)
    ax.scatter([Q_op, Q_op, Q_op], [H1_op, H2_op, H_req], color=[pal["alert"], pal["positive"], pal["primary"]], s=56, zorder=5)

    badge_txt = (
        f"Bilan complet : 1 785 → 1 190 tr/min\n"
        f"Laminage ΔH : {int(round(H1_op - H_req))} → {int(round(max(0.0, H2_op - H_req)))} ft\n"
        f"Puissance : 154,0 → 62,0 kW (−60 %)"
        if lang == "fr"
        else f"Complete shift: 1785 → 1190 rpm\nThrottling ΔH: {int(round(H1_op - H_req))} → {int(round(max(0.0, H2_op - H_req)))} ft\nPower: 154.0 → 62.0 kW (-60%)"
    )
    ax.text(
        0.97, 0.93, badge_txt,
        transform=ax.transAxes, ha="right", va="top", fontsize=9, fontweight="bold",
        color=pal["text"],
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#FFFFFF", edgecolor=pal["positive"], linewidth=1.0),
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
    img = render_fig_to_pil(fig)
    plt.close(fig)
    return img


def generate_pump_affinity_shift(out_dir: Path, pal: dict, lang: str = "fr", fps: int = 14, frame0_hold_ms: int = 800):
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
    # Frame 0: complete, readable 4-pole -> 6-pole shift summary (PDF/print-safe)
    frames = [_render_pump_complete_frame0(Q, H1_curve, H_sys, a_pump, Q_op, H_req, N1, N2, pal, lang)]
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

    return save_loop_gif(frames, out_dir / "y12_pump_affinity_shift.gif", fps=fps, frame0_hold_ms=frame0_hold_ms)


def _humidity_ratio_g_kg(T_c: np.ndarray, rh_pct: float, P_pa: float = 101325.0) -> np.ndarray:
    """Magnus-Tetens humidity ratio w [g/kg dry air] at temperature T_c [°C] and RH [%]."""
    psat = 610.94 * np.exp((17.625 * T_c) / (T_c + 243.04))
    pv = (rh_pct / 100.0) * psat
    pv = np.minimum(pv, 0.95 * P_pa)
    return 621.945 * pv / (P_pa - pv)


def generate_psychrometric_cycle(
    out_dir: Path,
    pal: dict,
    lang: str = "fr",
    fps: int = 12,
    frame0_hold_ms: int = 800,
    highlight_rh: int = 45,
):
    """v5.0 HVAC psychrometric cycle GIF guaranteeing highlight_rh is always plotted in rh_levels."""
    T_grid = np.linspace(0.0, 38.0, 220)
    # Guardrail (v5.0): ALWAYS include highlight_rh in plotted RH curves so target RH (e.g. 45%) is never missing!
    rh_levels = sorted(set([20, 40, 50, 60, 80, 100, int(highlight_rh)]))

    # Sample winter heating + steam humidification path: Outdoor (6.8 °C, 80%) -> Preheat (24.5 °C) -> Humidify (22 °C, 45%)
    w_ext = float(_humidity_ratio_g_kg(np.array([6.8]), 80.0)[0])
    w_sup = float(_humidity_ratio_g_kg(np.array([22.0]), float(highlight_rh))[0])
    pts = [
        (6.8, w_ext, "Air neuf" if lang == "fr" else "Outdoor"),
        (24.5, w_ext, "Préchauffage" if lang == "fr" else "Preheat"),
        (22.0, w_sup, f"Soufflage ({highlight_rh} %)" if lang == "fr" else f"Supply ({highlight_rh}%)"),
    ]

    def draw_psycho_frame(progress: float, is_frame0: bool = False) -> Image.Image:
        fig, ax = plt.subplots(figsize=(6.8, 4.1), facecolor=pal["bg"])
        ax.set_facecolor(pal["bg"])

        for rh in rh_levels:
            w_curve = _humidity_ratio_g_kg(T_grid, float(rh))
            is_hi = int(rh) == int(highlight_rh)
            lw = 2.0 if is_hi else (1.5 if rh == 100 else 0.9)
            col = pal["secondary"] if is_hi else (pal["muted"] if rh == 100 else pal["grid"])
            ls = "-" if (is_hi or rh == 100) else "--"
            ax.plot(T_grid, w_curve, color=col, linewidth=lw, linestyle=ls, alpha=0.95 if is_hi else 0.85)
            # Label curve nicely inside axes
            mask = w_curve <= 22.0
            if np.any(mask):
                idx_lbl = int(np.where(mask)[0][-1])
                tx = min(35.8, float(T_grid[idx_lbl]))
                ty = float(w_curve[idx_lbl])
                if ty >= 1.5 and (is_hi or rh in (20, 40, 60, 80, 100)):
                    ax.text(
                        tx, ty + 0.35, f"{rh} %",
                        fontsize=7.8 if is_hi else 7.2,
                        fontweight="bold" if is_hi else "normal",
                        color=pal["secondary"] if is_hi else pal["muted"],
                        ha="right",
                    )

        # Interpolate progressive trajectory across the 2 segments
        seg_xs = [p[0] for p in pts]
        seg_ys = [p[1] for p in pts]
        if is_frame0 or progress >= 1.0:
            ax.plot(seg_xs, seg_ys, color=pal["primary"], linewidth=2.8, zorder=5)
            for px, py, plbl in pts:
                ax.scatter([px], [py], color=pal["primary"], s=60, edgecolors="#FFFFFF", linewidths=1.2, zorder=6)
                ax.text(px + 0.5, py + 0.65, plbl, fontsize=8.4, fontweight="bold", color=pal["text"], zorder=7)
        else:
            p2 = progress * 2.0
            if p2 <= 1.0:
                cx = seg_xs[0] + p2 * (seg_xs[1] - seg_xs[0])
                cy = seg_ys[0] + p2 * (seg_ys[1] - seg_ys[0])
                ax.plot([seg_xs[0], cx], [seg_ys[0], cy], color=pal["primary"], linewidth=2.8, zorder=5)
                ax.scatter([seg_xs[0], cx], [seg_ys[0], cy], color=pal["primary"], s=58, zorder=6)
            else:
                u = p2 - 1.0
                cx = seg_xs[1] + u * (seg_xs[2] - seg_xs[1])
                cy = seg_ys[1] + u * (seg_ys[2] - seg_ys[1])
                ax.plot([seg_xs[0], seg_xs[1], cx], [seg_ys[0], seg_ys[1], cy], color=pal["primary"], linewidth=2.8, zorder=5)
                ax.scatter([seg_xs[0], seg_xs[1], cx], [seg_ys[0], seg_ys[1], cy], color=pal["primary"], s=58, zorder=6)

        ax.set_xlim(0, 38)
        ax.set_ylim(0, 24)
        ax.set_xlabel("Température sèche T [°C]" if lang == "fr" else "Dry-bulb temperature T [°C]", fontsize=9.5, color=pal["muted"])
        ax.set_ylabel("Humidité absolue w [g/kg air sec]" if lang == "fr" else "Humidity ratio w [g/kg dry air]", fontsize=9.5, color=pal["muted"])
        ax.set_title(
            f"Évolution psychrométrique (cible {highlight_rh} % HR)" if lang == "fr" else f"Psychrometric Process ({highlight_rh}% RH target)",
            fontsize=11, fontweight="bold", color=pal["text"], pad=10,
        )
        ax.grid(True, color=pal["grid"], linewidth=0.5, alpha=0.65)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax.spines[spine].set_color("#D2D2D7")
        ax.tick_params(colors=pal["muted"], labelsize=8.5)
        fig.tight_layout()
        img = render_fig_to_pil(fig)
        plt.close(fig)
        return img

    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans"]
    frames = [draw_psycho_frame(1.0, is_frame0=True)]
    for prog in np.concatenate([np.linspace(0.05, 1.0, 20), [1.0] * 5]):
        frames.append(draw_psycho_frame(float(prog), is_frame0=False))

    return save_loop_gif(frames, out_dir / "psychrometric_cycle.gif", fps=fps, frame0_hold_ms=frame0_hold_ms)


def main():
    ap = argparse.ArgumentParser(description="Generate PDF-safe zero-codec looping scientific GIFs on 100% light canvas.")
    ap.add_argument("--mode", choices=["cp_pitch_sweep", "pump_affinity_shift", "psychrometric_cycle", "all"], default="cp_pitch_sweep")
    ap.add_argument("--out", required=True, help="Output directory for GIF file(s)")
    ap.add_argument("--brief", help="Optional path to project-design-brief.json")
    ap.add_argument("--lang", choices=["fr", "en"], default="fr")
    ap.add_argument("--fps", type=int, default=14)
    ap.add_argument("--highlight-rh", type=int, default=45, help="Target RH % curve guaranteed plotted in psychrometric_cycle mode")
    ap.add_argument("--frame0-hold-ms", type=int, default=800, help="Frame 0 hold duration in ms (default: 800 ms)")
    args = ap.parse_args()

    out_dir = Path(args.out)
    pal = load_palette(Path(args.brief) if args.brief else None)
    results = []
    if args.mode in ("cp_pitch_sweep", "all"):
        results.append(generate_cp_pitch_sweep(out_dir, pal, lang=args.lang, fps=args.fps, frame0_hold_ms=args.frame0_hold_ms))
    if args.mode in ("pump_affinity_shift", "all"):
        results.append(generate_pump_affinity_shift(out_dir, pal, lang=args.lang, fps=args.fps, frame0_hold_ms=args.frame0_hold_ms))
    if args.mode in ("psychrometric_cycle", "all"):
        results.append(generate_psychrometric_cycle(out_dir, pal, lang=args.lang, fps=min(12, args.fps), frame0_hold_ms=args.frame0_hold_ms, highlight_rh=args.highlight_rh))

    for r in results:
        print(f"Generated PDF-safe looping GIF: {r['path']} ({r['frames']} frames @ {r['fps']} fps, frame0={r['frame0_hold_ms']} ms, {r['size_kb']} KB)")


if __name__ == "__main__":
    main()
