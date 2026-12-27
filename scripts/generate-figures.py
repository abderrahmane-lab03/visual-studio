#!/usr/bin/env python3
"""
Visual Studio — Scientific Numerical Verification & Publication-Grade Figure Generator
Strict separation of concerns: all physics math, dimensional checks, and Matplotlib plots
live here in Python, independent of PptxGenJS layout code.
"""
import argparse
import json
import math
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle, FancyBboxPatch

SKILL_ROOT = Path(__file__).resolve().parents[1]
TOKENS = json.loads((SKILL_ROOT / "templates" / "design-tokens.json").read_text(encoding="utf-8"))
C = {k: f"#{v}" for k, v in TOKENS["colors"].items()}


def configure_matplotlib(theme="light", accent=None):
    is_dark = theme == "dark"
    if accent:
        C["accentPrimary"] = accent if accent.startswith("#") else f"#{accent}"
    bg = "#0D1017" if is_dark else "#FFFFFF"
    fg = "#F8FAFC" if is_dark else C["textPrimary"]
    muted = "#94A3B8" if is_dark else C["textMuted"]
    grid_col = "#242D3F" if is_dark else C["chartGrid"]
    edge_col = "#334155" if is_dark else C["border"]
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        "axes.edgecolor": edge_col,
        "axes.linewidth": 0.9,
        "axes.labelcolor": fg,
        "text.color": fg,
        "xtick.color": muted,
        "ytick.color": muted,
        "grid.color": grid_col,
        "grid.linewidth": 0.7,
        "figure.facecolor": bg,
        "axes.facecolor": bg,
        "savefig.dpi": 300,
    })


def verify_nrel_5mw_physics() -> dict:
    """
    Reproducible dimensional & arithmetic verification of NREL 5 MW parameters
    from source PDF (p.3, p.5, p.14-16) and Jonkman et al. (2009).
    """
    P_nom_MW = 5.0
    D_m = 126.0
    R_m = D_m / 2.0
    L_blade_m = 61.5
    R_hub_true_m = R_m - L_blade_m  # 1.5 m (hub diameter = 3.0 m)
    H_hub_m = 90.0
    v_nom_ms = 11.4
    N_r_rpm = 12.1
    G = 97.0
    rho_kgm3 = 1.225  # ISO standard sea-level air density (ASSUMED)

    A_m2 = math.pi * (R_m ** 2)
    omega_r_rads = 2.0 * math.pi * N_r_rpm / 60.0
    lambda_nom = (R_m * omega_r_rads) / v_nom_ms
    N_g_rpm = G * N_r_rpm
    P_wind_W = 0.5 * rho_kgm3 * A_m2 * (v_nom_ms ** 3)
    P_wind_MW = P_wind_W / 1e6
    Cp_betz = 16.0 / 27.0
    Cp_max_source = 0.4659
    P_aero_at_Cpmax_MW = P_wind_MW * Cp_max_source

    # S2 overshoot verification (source PDF p.14 & p.16)
    P_S2_MW = 5.64
    overshoot_pct = (P_S2_MW - P_nom_MW) / P_nom_MW * 100.0

    # Dimensional & consistency assertions
    assert abs(R_hub_true_m - 1.5) < 1e-9, "Hub radius must be 1.5 m (diameter 3.0 m)"
    assert 12468.0 < A_m2 < 12470.0, "Swept area mismatch"
    assert 6.95 < lambda_nom < 7.05, "Rated tip-speed ratio mismatch"
    assert 11.2 < P_wind_MW < 11.4, "Available wind power mismatch"
    assert abs(overshoot_pct - 12.8) < 0.05, "S2 overshoot percentage mismatch"

    return {
        "P_nom_MW": P_nom_MW,
        "D_m": D_m,
        "R_m": R_m,
        "L_blade_m": L_blade_m,
        "R_hub_verified_m": R_hub_true_m,
        "D_hub_verified_m": 2.0 * R_hub_true_m,
        "H_hub_m": H_hub_m,
        "v_nom_ms": v_nom_ms,
        "N_r_rpm": N_r_rpm,
        "omega_r_rads": round(omega_r_rads, 4),
        "lambda_nom": round(lambda_nom, 3),
        "G": G,
        "N_g_rpm": round(N_g_rpm, 1),
        "rho_assumed_kgm3": rho_kgm3,
        "A_m2": round(A_m2, 1),
        "P_wind_nom_MW": round(P_wind_MW, 2),
        "Cp_betz": round(Cp_betz, 4),
        "Cp_max_source": Cp_max_source,
        "P_aero_Cpmax_nom_MW": round(P_aero_at_Cpmax_MW, 2),
        "P_S2_MW": P_S2_MW,
        "S2_overshoot_pct": round(overshoot_pct, 1),
    }


def plot_turbine_profile(outdir: Path):
    """Clean architectural vector elevation of NREL 5 MW wind turbine."""
    fig, ax = plt.subplots(figsize=(5.0, 5.2), dpi=300)
    ax.set_xlim(-88, 96)
    ax.set_ylim(-14, 176)
    ax.set_aspect("equal")
    ax.axis("off")

    # Ground line
    ax.plot([-78, 84], [0, 0], color=C["textMuted"], lw=1.6)
    ax.add_patch(Rectangle((-78, -6), 162, 6, facecolor=C["canvas"], edgecolor="none"))

    # Tower (tapered clean polygon, 0 to 87.6 m, hub center at 90 m)
    tower = Polygon([(-3.6, 0), (3.6, 0), (2.1, 88), (-2.1, 88)], closed=True,
                    facecolor="#E5E5EA", edgecolor=C["textSecondary"], lw=1.2)
    ax.add_patch(tower)

    # Swept rotor disk circle (dashed technical blue)
    rotor_circle = Circle((0, 90), 63, facecolor=C["accentPrimaryLight"], alpha=0.35,
                          edgecolor=C["accentPrimary"], lw=1.3, linestyle="--")
    ax.add_patch(rotor_circle)

    # Three clean aerodynamic blades (61.5 m from 1.5 m hub radius -> 63 m tip)
    for deg in [90, 210, 330]:
        rad = math.radians(deg)
        perp = rad + math.pi / 2
        x0, y0 = 1.5 * math.cos(rad), 90 + 1.5 * math.sin(rad)
        xm, ym = 16.0 * math.cos(rad), 90 + 16.0 * math.sin(rad)
        xt, yt = 63.0 * math.cos(rad), 90 + 63.0 * math.sin(rad)
        pts = [
            (x0 - 1.3 * math.cos(perp), y0 - 1.3 * math.sin(perp)),
            (xm - 2.3 * math.cos(perp), ym - 2.3 * math.sin(perp)),
            (xt, yt),
            (xm + 1.4 * math.cos(perp), ym + 1.4 * math.sin(perp)),
            (x0 + 1.3 * math.cos(perp), y0 + 1.3 * math.sin(perp)),
        ]
        ax.add_patch(Polygon(pts, closed=True, facecolor="#FFFFFF", edgecolor=C["textPrimary"], lw=1.1, zorder=4))

    # Hub
    ax.add_patch(Circle((0, 90), 2.8, facecolor=C["accentPrimary"], edgecolor="#FFFFFF", lw=1.0, zorder=5))

    # Dimension: Hub height 90 m (right side)
    ax.annotate("", xy=(72, 90), xytext=(72, 0),
                arrowprops=dict(arrowstyle="<->", color=C["accentTeal"], lw=1.3))
    ax.plot([3.5, 75], [90, 90], color=C["accentTeal"], lw=0.7, ls=":")
    ax.text(75, 45, "Hauteur\nmoyeu\n90 m", color=C["accentTeal"], fontsize=9.5, fontweight="bold", va="center")

    # Dimension: Rotor diameter 126 m (top, with clean headroom)
    ax.annotate("", xy=(-63, 161), xytext=(63, 161),
                arrowprops=dict(arrowstyle="<->", color=C["accentPrimary"], lw=1.3))
    ax.plot([-63, -63], [90, 163], color=C["accentPrimary"], lw=0.7, ls=":")
    ax.plot([63, 63], [90, 163], color=C["accentPrimary"], lw=0.7, ls=":")
    ax.text(0, 166, "Diamètre rotor D = 126 m", color=C["accentPrimary"], fontsize=10, fontweight="bold", ha="center")

    # Callout: Blade length 61,5 m & verified hub radius 1,5 m (kept clear of blade tip)
    ax.annotate("Pale : 61,5 m\nRayon moyeu : 1,5 m*", xy=(-24, 76), xytext=(-85, 22),
                fontsize=8.6, color=C["textPrimary"], fontweight="semibold",
                bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor=C["border"], lw=0.9),
                arrowprops=dict(arrowstyle="->", color=C["textSecondary"], lw=1.0))

    ax.text(0, -11, "*R = 63 m = 61,5 m + 1,5 m (diamètre moyeu = 3 m)",
            fontsize=8, color=C["textMuted"], ha="center", style="italic")

    fig.tight_layout(pad=0.2)
    fig.savefig(outdir / "nrel_turbine_profile.png", dpi=300, facecolor="#FFFFFF")
    fig.savefig(outdir / "nrel_turbine_profile.svg", facecolor="#FFFFFF")
    plt.close(fig)


def plot_cp_lambda_beta(outdir: Path):
    """
    Publication-grade parametric Cp(lambda, beta) curves calibrated to the source PDF peak
    (Cp,max = 0.4659 at lambda = 7.5, beta = 0 deg) using standard Heier/Slootweg analytical form.
    Explicitly labeled on-plot as analytical curve calibrated to source peak.
    """
    lam = np.linspace(1.5, 14.0, 500)

    def cp_model(lmbda, beta_deg):
        # Standard wind turbine analytical Cp(lambda, beta) calibrated to peak 0.4659 at lambda=7.5, beta=0
        lam_i = 1.0 / (1.0 / (lmbda + 0.08 * beta_deg) - 0.035 / (beta_deg ** 3 + 1.0))
        c1, c2, c3, c4, c5, c6 = 0.5176, 116.0, 0.4, 5.0, 21.0, 0.0068
        raw = c1 * (c2 / lam_i - c3 * beta_deg - c4) * np.exp(-c5 / lam_i) + c6 * lmbda
        return raw

    # Compute exact calibration factor so beta=0 peak matches source PDF Cp,max = 0.4659
    ref_peak = float(np.max(cp_model(lam, 0.0)))
    scale = 0.4659 / ref_peak
    # Shift lambda slightly so peak aligns cleanly at lambda = 7.5
    lam_peak_raw = float(lam[np.argmax(cp_model(lam, 0.0))])
    shift = 7.5 - lam_peak_raw

    fig, ax = plt.subplots(figsize=(7.6, 4.7), dpi=300)

    palette = [
        (0, C["accentPrimary"], 2.4, "β = 0° (optimal)"),
        (5, C["accentTeal"], 1.9, "β = 5°"),
        (10, C["semanticPositive"], 1.8, "β = 10°"),
        (15, C["semanticCaution"], 1.7, "β = 15°"),
        (20, C["semanticNegative"], 1.7, "β = 20°"),
    ]

    for beta, col, lw, lbl in palette:
        vals = np.maximum(0.0, cp_model(lam - shift, beta) * scale)
        ax.plot(lam, vals, color=col, lw=lw, label=lbl)

    # Betz limit line (placed cleanly on upper-left away from upper-right legend)
    betz = 16.0 / 27.0
    ax.axhline(betz, color=C["semanticBaseline"], ls="--", lw=1.3)
    ax.text(2.15, betz + 0.015, "Limite de Betz (16/27 = 0,5926)", color=C["textMuted"],
            fontsize=8.8, ha="left", fontweight="semibold")

    # Source peak marker
    ax.scatter([7.5], [0.4659], color=C["semanticNegative"], s=52, zorder=6)
    ax.annotate("Optimum source\nCp,max = 0,4659 (λ = 7,5 ; β = 0°)",
                xy=(7.5, 0.4659), xytext=(8.6, 0.495),
                fontsize=8.8, fontweight="bold", color=C["textPrimary"],
                bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor=C["border"], lw=0.9),
                arrowprops=dict(arrowstyle="->", color=C["semanticNegative"], lw=1.2))

    # Nominal operating point marker (lambda = 7.00 at v=11.4 m/s, 12.1 rpm)
    ax.axvline(7.00, color=C["accentPrimary"], ls=":", lw=1.1, alpha=0.65)
    ax.text(6.85, 0.03, "λ nom ≈ 7,00", color=C["accentPrimary"], fontsize=8.5, ha="right", fontweight="semibold")

    ax.set_xlim(2.0, 14.0)
    ax.set_ylim(0.0, 0.67)
    ax.set_xlabel("Vitesse spécifique λ = R·ωᵣ / v  [sans unité]", fontsize=10, fontweight="semibold")
    ax.set_ylabel("Coefficient de puissance Cₚ  [sans unité]", fontsize=10, fontweight="semibold")
    ax.set_title("Sensibilité paramétrique Cₚ(λ, β) — Modèle analytique calibré sur le pic source",
                 fontsize=10.5, fontweight="bold", color=C["textPrimary"], pad=10)
    ax.grid(True, linestyle="-", alpha=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor=C["borderSubtle"], fontsize=8.5, loc="upper right", ncol=2)

    fig.tight_layout(pad=0.5)
    fig.savefig(outdir / "nrel_cp_lambda_beta.png", dpi=300)
    fig.savefig(outdir / "nrel_cp_lambda_beta.svg")
    plt.close(fig)


def plot_scenarios_s1_s4(outdir: Path):
    """
    Strictly faithful 2-panel comparative dashboard of the 4 documented steady-state Simulink
    scenarios from the source PDF (p.14-16). Zero invented time-series waveforms.
    """
    scenarios = ["S1\n10,6 m/s\n(constant)", "S2\n11,4 → 12,0\n(échelon)", "S3\n11,4 → 15,0\n(échelon)", "S4\n11,4 → 15,0\n(rampe)"]
    p_export = [4.14, 5.64, 5.00, 5.00]   # SOURCE / DIGITIZED from PDF p.14-16
    beta_deg = [0.06, 1.40, 10.4, 10.5]   # DIGITIZED steady-state from PDF p.14-15

    bar_colors_p = [C["accentPrimary"], C["semanticNegative"], C["semanticPositive"], C["semanticPositive"]]
    bar_colors_b = [C["semanticBaseline"], C["semanticCaution"], C["accentTeal"], C["accentTeal"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 3.35), dpi=300)
    x = np.arange(len(scenarios))
    w = 0.52

    # Panel 1: Steady-state Exported Power
    bars1 = ax1.bar(x, p_export, width=w, color=bar_colors_p, edgecolor="none", zorder=3)
    ax1.axhline(5.0, color=C["textPrimary"], ls="--", lw=1.3, zorder=4)
    ax1.text(-0.42, 5.16, "Cible nominale : 5,00 MW", fontsize=8.2, fontweight="bold", color=C["textPrimary"], ha="left")

    for b, val in zip(bars1, p_export):
        lbl = f"{val:.2f} MW".replace(".", ",")
        if val > 5.05:
            lbl += "\n(+12,8 %)"
        ax1.text(b.get_x() + b.get_width() / 2, val + 0.12, lbl,
                 ha="center", va="bottom", fontsize=8.5, fontweight="bold",
                 color=C["semanticNegative"] if val > 5.05 else C["textPrimary"])

    ax1.set_xticks(x)
    ax1.set_xticklabels(scenarios, fontsize=8.5)
    ax1.set_ylim(0, 6.65)
    ax1.set_ylabel("Puissance exportée stabilisée [MW]", fontsize=9.2, fontweight="semibold")
    ax1.set_title("Puissance électrique exportée (régime établi)", fontsize=10, fontweight="bold", color=C["textPrimary"], pad=8)
    ax1.grid(axis="y", alpha=0.6, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel 2: Steady-state Pitch Angle beta
    bars2 = ax2.bar(x, beta_deg, width=w, color=bar_colors_b, edgecolor="none", zorder=3)
    for b, val in zip(bars2, beta_deg):
        lbl = f"~{val:.2f}°".replace(".", ",") if val < 1 else f"~{val:.1f}°".replace(".", ",")
        ax2.text(b.get_x() + b.get_width() / 2, val + 0.3, lbl,
                 ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=C["textPrimary"])

    ax2.set_xticks(x)
    ax2.set_xticklabels(scenarios, fontsize=8.5)
    ax2.set_ylim(0, 12.6)
    ax2.set_ylabel("Angle de calage β stabilisé [°]", fontsize=9.2, fontweight="semibold")
    ax2.set_title("Réponse du régulateur de calage (pitch β)", fontsize=10, fontweight="bold", color=C["textPrimary"], pad=8)
    ax2.grid(axis="y", alpha=0.6, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(pad=0.8, w_pad=2.2)
    fig.savefig(outdir / "nrel_scenarios_s1_s4.png", dpi=300)
    fig.savefig(outdir / "nrel_scenarios_s1_s4.svg")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description="Verify NREL 5 MW physics and generate publication figures.")
    ap.add_argument("--outdir", "--out", dest="outdir", required=True, help="Output directory for generated figures & verification JSON")
    ap.add_argument("--brief", help="Optional project-design-brief.json to inherit project accent color")
    ap.add_argument("--theme", choices=["light", "dark"], default="light", help="Plot surface theme")
    ap.add_argument("--accent", help="Optional primary accent hex color")
    args = ap.parse_args()

    accent = args.accent
    if not accent and args.brief and Path(args.brief).exists():
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        accent = brief.get("color_palette", {}).get("primary")

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    configure_matplotlib(theme=args.theme, accent=accent)
    summary = verify_nrel_5mw_physics()
    (outdir / "verification-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    plot_turbine_profile(outdir)
    plot_cp_lambda_beta(outdir)
    plot_scenarios_s1_s4(outdir)

    print("Physics verification passed:", json.dumps(summary, ensure_ascii=False))
    print(f"Generated figures in {outdir}")


if __name__ == "__main__":
    main()
