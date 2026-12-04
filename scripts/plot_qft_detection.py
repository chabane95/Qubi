"""Nachweis des Phasenfehlers durch mindestens einen Treffer in 101."""

import math
from pathlib import Path
from statistics import NormalDist

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


def wilson_interval(detected, series):
    """95-%-Intervall für den Anteil der Reihen mit mindestens einem Treffer."""
    z = NormalDist().inv_cdf(0.975)
    fraction = detected / series
    scale = 1 + z**2 / series
    center = (fraction + z**2 / (2 * series)) / scale
    half_width = z * math.sqrt(fraction * (1 - fraction) / series
                               + z**2 / (4 * series**2)) / scale
    lower = 0.0 if detected == 0 else center - half_width
    upper = 1.0 if detected == series else center + half_width
    return lower, upper


def plot(rows, threshold_deg):
    angles = [row["abs_error_deg"] for row in rows]
    shots = rows[0]["shots"]
    measured = []
    lower_errors = []
    upper_errors = []
    for row in rows:
        fraction = row["detected_series"] / row["series"]
        lower, upper = wilson_interval(row["detected_series"], row["series"])
        measured.append(100 * fraction)
        lower_errors.append(100 * (fraction - lower))
        upper_errors.append(100 * (upper - fraction))

    grid = [max(angles) * i / 500 for i in range(501)]
    # In einer ganzen Reihe muss mindestens einmal 101 auftreten.
    # Der Gegenfall ist, bei allen Messungen 101 zu verfehlen.
    theory = []
    for angle in grid:
        p_hit = math.sin(math.radians(angle) / 2) ** 2
        theory.append(-100 * math.expm1(shots * math.log1p(-p_hit)))

    style = {
        "font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42,
    }
    with plt.rc_context(style):
        fig, ax = plt.subplots(figsize=(136 / 25.4, 76 / 25.4))
        fig.subplots_adjust(left=0.125, right=0.975, bottom=0.20, top=0.96)
        ax.plot([0, threshold_deg, threshold_deg], [95, 95, 0],
                color="0.45", linestyle=(0, (3, 3)), linewidth=0.65)
        ax.annotate("95 %", (0.25, 95), xytext=(0, -3), textcoords="offset points",
                    va="top", fontsize=7, color="0.25")
        threshold_label = f"{threshold_deg:.2f}".replace(".", ",") + "°"
        ax.annotate(threshold_label, (threshold_deg, 51), xytext=(4, 0),
                    textcoords="offset points", va="center", color="0.25")
        ax.plot(grid, theory, color="#0072B2", linewidth=1.2, label="Theorie")
        ax.errorbar(angles, measured, yerr=[lower_errors, upper_errors],
                    fmt="o", markersize=3.3, markerfacecolor="white", markeredgewidth=0.7,
                    color="black", capsize=1.7, elinewidth=0.65,
                    label="Simulation (95-%-Wilson-Intervall)")
        ax.set(xlim=(-0.23, max(angles) + 0.23), ylim=(-3.5, 104),
               xlabel=r"Betrag des Phasenfehlers $|\delta|$ (°)",
               ylabel="Nachweiswahrscheinlichkeit (%)")
        ax.set_xticks(range(0, math.floor(max(angles)) + 1, 2))
        ax.set_yticks(range(0, 101, 20))
        ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
        ax.legend(loc="upper left", bbox_to_anchor=(0.015, 0.85),
                  frameon=False, handlelength=2, fontsize=7)

        (ROOT / "figures").mkdir(exist_ok=True)
        (ROOT / "build").mkdir(exist_ok=True)
        fig.savefig(ROOT / "figures/qft-detection.png", dpi=600)
        fig.savefig(ROOT / "build/qft-detection.pdf")
        plt.close(fig)
