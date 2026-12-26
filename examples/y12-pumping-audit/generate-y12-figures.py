#!/usr/bin/env python3
"""
Y-12 Pumping System Optimization — Publication-Grade Matplotlib Figures
Strictly grounded in verified source measurements from:
  Optimisation Énergétique d'un Système de Pompage Surdimensionné.pdf (p. 5, 7, 8, 12-15)
"""
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUTDIR = Path(__file__).resolve().parent / "figures"
OUTDIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
    "savefig.dpi": 300,
})


def plot_hq_diagnostic():
    """H(Q) pump curves (4-pole 1785 rpm vs 6-pole 1190 rpm affinity scaling) + shaded throttling loss."""
    q = np.linspace(0, 4000, 300)
    # 4-pole curve passing cleanly through documented points: (1200 gpm, 367 ft) and rated (3700 gpm, 292 ft)
    # H4(Q) = H0 - k*Q^2 -> solve for H0, k:
    # 367 = H0 - k*(1200^2), 292 = H0 - k*(3700^2) => k = 75 / (3700^2 - 1200^2)
    k4 = (367.0 - 292.0) / (3700.0 ** 2 - 1200.0 ** 2)
    h0_4 = 367.0 + k4 * (1200.0 ** 2)
    h4 = h0_4 - k4 * (q ** 2)

    # 6-pole affinity curve (N2/N1 = 1190/1785 = 2/3 -> Q scales by 2/3, H scales by (2/3)^2 = 4/9)
    ratio = 1190.0 / 1785.0
    q6 = q * ratio
    h6 = h4 * (ratio ** 2)

    # System curve passing through required operating point (1200 gpm, 140 ft) with static head 80 ft
    h_stat = 80.0
    k_sys = (140.0 - h_stat) / (1200.0 ** 2)
    h_sys = h_stat + k_sys * (q ** 2)

    fig, ax = plt.subplots(figsize=(7.6, 4.9), dpi=300)
    ax.plot(q, h4, color="#DC2626", lw=2.4, label="Pompe 4 pôles — 1 785 tr/min (Baseline)")
    ax.plot(q6, h6, color="#059669", lw=2.4, label="Pompe 6 pôles — 1 190 tr/min (Similitude)")
    ax.plot(q[:210], h_sys[:210], color="#0284C7", lw=2.0, ls="--", label="Courbe réseau procédé (besoin réel)")

    # Throttling loss vertical drop at Q = 1200 gpm (367 ft -> 140 ft, ΔH = 227 ft)
    ax.annotate("", xy=(1200, 142), xytext=(1200, 365),
                arrowprops=dict(arrowstyle="<->", color="#D97706", lw=2.2))
    ax.fill_between([1080, 1320], [140, 140], [367, 367], color="#FEF3C7", alpha=0.55, zorder=1)
    ax.text(1360, 255, "Pertes par laminage\nΔH = 227 ft\n(vanne étranglée)", fontsize=9.2, fontweight="bold",
            color="#B45309", bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFBEB", edgecolor="#D97706", lw=1.0))

    # Key operating points
    ax.scatter([1200, 1200, 1200], [367, 162, 140], color=["#DC2626", "#059669", "#0284C7"], s=60, zorder=6)
    ax.annotate("Baseline : 367 ft\n(154 kW)", xy=(1200, 367), xytext=(1550, 382),
                fontsize=8.8, fontweight="bold", color="#DC2626",
                arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.1))
    ax.annotate("6 pôles : 162 ft\n(62 kW · −60 %)", xy=(1200, 162), xytext=(1680, 168),
                fontsize=8.8, fontweight="bold", color="#059669",
                arrowprops=dict(arrowstyle="->", color="#059669", lw=1.1))

    ax.set_xlim(0, 3900)
    ax.set_ylim(0, 430)
    ax.set_xlabel("Débit volumique Q  [gpm]  (1 200 gpm = 272,5 m³/h)", fontsize=9.8, fontweight="semibold", color="#334155")
    ax.set_ylabel("Hauteur manométrique totale HMT  [ft]", fontsize=9.8, fontweight="semibold", color="#334155")
    ax.set_title("Diagnostic hydraulique H(Q) — Suppression de 205 ft de laminage", fontsize=10.8, fontweight="bold", color="#0F172A", pad=10)
    ax.grid(True, color="#E2E8F0", lw=0.7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=8.4, loc="lower right")

    fig.tight_layout(pad=0.5)
    fig.savefig(OUTDIR / "y12_hq_curves.png", dpi=300)
    plt.close(fig)


def plot_validation_bars():
    """2-panel comparative chart: Electrical power (kW) & Annual cost ($/yr) — Baseline vs Theory vs Measured."""
    labels = ["Baseline\n(4 pôles · mesuré)", "Similitude\n(6 pôles · théorie)", "Modifiée\n(6 pôles · mesuré)"]
    power_kw = [154.0, 62.0, 62.0]
    cost_kusd = [72.85, 29.35, 29.35]
    colors = ["#DC2626", "#0284C7", "#059669"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 3.65), dpi=300)
    x = np.arange(len(labels))
    w = 0.48

    b1 = ax1.bar(x, power_kw, width=w, color=colors, zorder=3)
    for bar, v in zip(b1, power_kw):
        ax1.text(bar.get_x() + bar.get_width() / 2, v + 4, f"{v:.1f} kW".replace(".", ","),
                 ha="center", va="bottom", fontsize=9.2, fontweight="bold", color="#0F172A")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8.8)
    ax1.set_ylim(0, 185)
    ax1.set_ylabel("Puissance électrique [kW]", fontsize=9.5, fontweight="semibold", color="#334155")
    ax1.set_title("Validation puissance absorbée (écart théorie / terrain ≈ 0 %)", fontsize=10, fontweight="bold", color="#0F172A", pad=8)
    ax1.grid(axis="y", color="#E2E8F0", zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    b2 = ax2.bar(x, cost_kusd, width=w, color=colors, zorder=3)
    for bar, v in zip(b2, cost_kusd):
        ax2.text(bar.get_x() + bar.get_width() / 2, v + 2, f"{v:.1f} k$/an".replace(".", ","),
                 ha="center", va="bottom", fontsize=9.2, fontweight="bold", color="#0F172A")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=8.8)
    ax2.set_ylim(0, 88)
    ax2.set_ylabel("Coût électrique annuel [k$/an]", fontsize=9.5, fontweight="semibold", color="#334155")
    ax2.set_title("Économie annuelle : −43 499 USD/an (CAPEX 12 000 USD → ROI 3 mois)", fontsize=9.8, fontweight="bold", color="#0F172A", pad=8)
    ax2.grid(axis="y", color="#E2E8F0", zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(pad=0.7, w_pad=2.2)
    fig.savefig(OUTDIR / "y12_validation_bars.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    plot_hq_diagnostic()
    plot_validation_bars()
    print(f"Generated Y-12 Pumping figures in {OUTDIR}")
