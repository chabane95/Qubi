"""Auswirkung symmetrischer Auslesefehler auf die Entscheidung zwischen +a und −a."""

import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from bell_bases import ROOT, probabilities
from ghz_sign import parity_weights
from ghz_sign_stats import success_probability, threshold_radians


ERRORS = (0.0, 0.01)


def readout(ideal, error):
    observed = {}
    for index in range(8):
        measured = f"{index:03b}"
        total = 0.0
        for actual, p in ideal.items():
            # Jedes abweichende Bit wurde falsch gelesen, jedes übereinstimmende richtig.
            flips = sum(a != b for a, b in zip(actual, measured))
            total += p * error**flips * (1 - error)**(3 - flips)
        observed[measured] = total
    return observed


def model(angle_deg, error):
    contrast = (1 - 2 * error)**3
    p_correct = (1 + contrast * math.sin(math.radians(angle_deg))) / 2
    return success_probability(p_correct)


def simulate(angles):
    ghz = (ROOT / "examples/ghz.qasm").read_text(encoding="ascii")
    rows = []
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "readout.qasm"
        for angle in angles:
            phi = math.radians(angle)
            plus = probabilities(ghz + f"\nrz({phi:.17g}) q[0];", "YXX", circuit)
            minus = probabilities(ghz + f"\nrz({-phi:.17g}) q[0];", "YXX", circuit)
            for error in ERRORS:
                # Gerade Parität stimmt für +a, ungerade für −a. Erst nach der
                # Mehrheitsentscheidung mitteln wir über die gleich wahrscheinlichen Vorzeichen.
                p_even_plus, _ = parity_weights(readout(plus, error))
                _, p_odd_minus = parity_weights(readout(minus, error))
                success_plus = success_probability(p_even_plus)
                success_minus = success_probability(p_odd_minus)
                rows.append({
                    "abs_phi_deg": angle, "readout_error_per_qubit": error, "shots": 1000,
                    "p_even_given_plus": p_even_plus, "p_odd_given_minus": p_odd_minus,
                    "p_success_given_plus": success_plus, "p_success_given_minus": success_minus,
                    "p_success_equal_priors": (success_plus + success_minus) / 2,
                    "p_success_theory": model(angle, error),
                })
    return rows


def plot(rows, overview_points, zoom_points, limits):
    style = {
        "font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42,
    }
    series = [(0.0, "#222222", "-", "o"), (0.01, "#0072B2", "--", "^")]
    with plt.rc_context(style):
        fig, (overview, zoom) = plt.subplots(1, 2, figsize=(162 / 25.4, 69 / 25.4))
        fig.subplots_adjust(left=0.088, right=0.975, top=0.89, bottom=0.19, wspace=0.23)
        for ax, start, end, samples in [(overview, 0, 6, overview_points),
                                        (zoom, 2.75, 3.40, zoom_points)]:
            grid = [start + (end - start) * i / 240 for i in range(241)]
            ax.axhline(95, color="0.55", linestyle=(0, (3, 3)), linewidth=0.65, zorder=0)
            for error, color, line, marker in series:
                ax.plot(grid, [100 * model(a, error) for a in grid], color=color,
                        linestyle=line, linewidth=1.15)
                points = [row for row in rows
                          if row["readout_error_per_qubit"] == error and row["abs_phi_deg"] in samples]
                ax.plot([row["abs_phi_deg"] for row in points],
                        [100 * row["p_success_equal_priors"] for row in points], linestyle="none",
                        marker=marker, markersize=3.8, markeredgewidth=0.75,
                        markeredgecolor=color, markerfacecolor="none")
            ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
            ax.set_xlabel(r"Phasenbetrag $a$ (°)")

        overview.set(xlim=(-0.13, 6.13), ylim=(47.5, 102), ylabel="Richtige Entscheidung (%)")
        overview.set_xticks(range(7))
        overview.set_yticks(range(50, 101, 10))
        handles = [Line2D([], [], color=color, linestyle=line, marker=marker,
                          markersize=3.8, markerfacecolor="none", label=f"{error:.0%}".replace("%", " %"))
                   for error, color, line, marker in series]
        overview.legend(handles=handles, loc="lower right", title="Auslesefehler pro Qubit",
                        frameon=False, handlelength=2.3, fontsize=7, title_fontsize=7)
        overview.set_title("1.000 YXX-Messungen", loc="right", fontsize=8, pad=4)

        ideal, noisy = limits
        zoom.set(xlim=(2.74, 3.41), ylim=(92, 97.4))
        zoom.set_yticks(range(92, 98))
        zoom.set_xticks([2.8, ideal, noisy, 3.35],
                        ["2,8", f"{ideal:.3f}".replace(".", ","), f"{noisy:.3f}".replace(".", ","), "3,35"])
        zoom.vlines(limits, 92, 95, color="0.55", linestyle=(0, (3, 3)), linewidth=0.65)
        zoom.annotate("", (noisy, 93), (ideal, 93),
                      arrowprops={"arrowstyle": "<->", "lw": 0.7, "shrinkA": 0, "shrinkB": 0})
        delta = f"+{noisy - ideal:.3f}°".replace(".", ",")
        zoom.text((ideal + noisy) / 2, 93.09, delta, ha="center", va="bottom", fontsize=7)
        zoom.set_title("95-%-Grenze", loc="right", fontsize=8, pad=4)
        for ax, letter in [(overview, "a"), (zoom, "b")]:
            ax.text(0, 1.035, letter, transform=ax.transAxes, ha="left", va="bottom",
                    fontweight="bold", fontsize=8)
        (ROOT / "figures").mkdir(exist_ok=True)
        fig.savefig(ROOT / "figures/ghz-readout.png", dpi=600)
        fig.savefig(ROOT / "build/ghz-readout.pdf")
        plt.close(fig)


def main():
    ideal = threshold_radians()
    limits = [math.degrees(math.asin(math.sin(ideal) / (1 - 2 * error)**3)) for error in ERRORS]
    overview = [k / 2 for k in range(13)]
    zoom = [2.8, 2.9, 3.1, 3.3, 3.4] + limits
    angles = sorted(set(overview + zoom + [15, 30, 60, 90]))
    rows = simulate(angles)
    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/ghz-readout.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: f"{value:.15g}" for key, value in row.items()})
    plot(rows, overview, zoom, limits)


if __name__ == "__main__":
    main()
