"""Vorzeichen einer GHZ-Phase aus dem Produkt der drei YXX-Messergebnisse."""

import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from bell_bases import ROOT, probabilities
from ghz_sign_stats import success_probability, threshold_radians


def parity_weights(final):
    weights = [0.0, 0.0]
    for bits, probability in final.items():
        # 0 kodiert den Eigenwert +1, 1 den Eigenwert −1.
        weights[bits.count("1") % 2] += probability
    return weights


def simulate(angles):
    ghz = (ROOT / "examples/ghz.qasm").read_text(encoding="ascii")
    rows = {}
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "readout.qasm"
        for angle in angles:
            phi = math.radians(angle)
            preparation = ghz + f"\nrz({phi:.17g}) q[0];\n"
            xxx_even, xxx_odd = parity_weights(probabilities(preparation, "XXX", circuit))
            yxx_even, yxx_odd = parity_weights(probabilities(preparation, "YXX", circuit))
            # Bei +φ spricht das Produkt +1 für das richtige Vorzeichen, bei −φ das Produkt −1.
            p_correct = yxx_even if angle >= 0 else yxx_odd
            rows[angle] = {
                "phi_deg": angle, "phi_rad": phi,
                "p_even_xxx": xxx_even, "p_odd_xxx": xxx_odd, "xxx_trace": xxx_even - xxx_odd,
                "p_even_yxx": yxx_even, "p_odd_yxx": yxx_odd, "yxx_trace": yxx_even - yxx_odd,
                "p_correct_1000_given_phi": success_probability(p_correct),
            }
    for angle, row in rows.items():
        opposite = rows[-angle]
        row["p_correct_1000_equal_priors"] = (
            row["p_correct_1000_given_phi"] + opposite["p_correct_1000_given_phi"]
        ) / 2
    return rows


def plot(rows, coarse, fine, threshold):
    style = {
        "font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42,
    }
    with plt.rc_context(style):
        fig, (corr, decision) = plt.subplots(1, 2, figsize=(164 / 25.4, 71 / 25.4))
        fig.subplots_adjust(left=0.084, right=0.98, bottom=0.205, top=0.90, wspace=0.36)
        grid = [math.radians(-90 + 180 * i / 360) for i in range(361)]
        handles = []
        for basis, theory, label, color, line, marker in [
            ("xxx_trace", math.cos, r"$XXX\ (\cos\varphi)$", "#0072B2", "-", "o"),
            ("yxx_trace", math.sin, r"$YXX\ (\sin\varphi)$", "#A24605", "--", "^"),
        ]:
            corr.plot(grid, [theory(phi) for phi in grid], color=color, linestyle=line, linewidth=1.1)
            corr.plot([rows[a]["phi_rad"] for a in coarse], [rows[a][basis] for a in coarse],
                      linestyle="none", marker=marker, markersize=3.8, markeredgewidth=0.75,
                      markeredgecolor=color, markerfacecolor="white")
            handles.append(Line2D([], [], color=color, linestyle=line, marker=marker,
                                  markersize=3.8, markerfacecolor="white", label=label))
        corr.axhline(0, color="0.68", linewidth=0.55, zorder=0)
        corr.set(xlim=(-1.65, 1.65), ylim=(-1.10, 1.10), xlabel=r"Phase $\varphi$ (rad)",
                 ylabel="Dreiqubit-Korrelation")
        corr.set_xticks([math.radians(a) for a in (-90, -60, 0, 60, 90)],
                        [r"$-\pi/2$", r"$-\pi/3$", "0", r"$\pi/3$", r"$\pi/2$"])
        corr.set_yticks([-1, -0.5, 0, 0.5, 1], ["−1", "−0,5", "0", "0,5", "1"])
        corr.legend(handles=handles, loc="lower right", frameon=False, handlelength=2.3, fontsize=7)

        grid_deg = [6 * i / 300 for i in range(301)]
        prediction = [success_probability((1 + math.sin(math.radians(a))) / 2) for a in grid_deg]
        decision.plot(grid_deg, [100 * p for p in prediction], color="black", linewidth=1.15,
                      label="Binomialmodell")
        decision.plot(fine, [100 * rows[a]["p_correct_1000_equal_priors"] for a in fine],
                      "o", markersize=3.8, markerfacecolor="white", markeredgecolor="black",
                      markeredgewidth=0.75, label="aus Qubi-Paritäten")
        decision.plot([0, threshold, threshold], [95, 95, 50], color="0.45",
                      linestyle=(0, (3, 3)), linewidth=0.65, zorder=0)
        decision.annotate("95 %", (0.18, 95), xytext=(0, -3), textcoords="offset points",
                          fontsize=7, va="top", color="0.28")
        threshold_label = f"{threshold:.2f}°".replace(".", ",")
        decision.annotate(threshold_label, (threshold, 75), xytext=(3, 0),
                          textcoords="offset points", va="center", color="0.28", fontsize=7)
        decision.set(xlim=(-0.13, 6.13), ylim=(47.5, 102),
                     xlabel=r"Phasenbetrag $a = |\varphi|$ (°)", ylabel="Richtige Entscheidung (%)")
        decision.set_xticks(range(7))
        decision.set_yticks(range(50, 101, 10))
        decision.legend(loc="lower right", frameon=False, fontsize=7, handlelength=1.8)
        decision.set_title("1.000 Messungen", loc="right", fontsize=8, pad=4)
        for ax, tag in [(corr, "a"), (decision, "b")]:
            ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
            ax.text(0, 1.035, tag, transform=ax.transAxes, ha="left", va="bottom",
                    fontsize=8, fontweight="bold")
        (ROOT / "figures").mkdir(exist_ok=True)
        fig.savefig(ROOT / "figures/ghz-sign.png", dpi=600)
        fig.savefig(ROOT / "build/ghz-sign.pdf")
        plt.close(fig)


def main():
    threshold = math.degrees(threshold_radians())
    coarse = list(range(-90, 91, 15))
    fine = [k / 2 for k in range(13)]
    magnitudes = fine + [threshold]
    angles = sorted(set(coarse + magnitudes + [-a for a in magnitudes]))
    rows = simulate(angles)
    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/ghz-sign.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        for row in rows.values():
            writer.writerow({key: f"{value:.15g}" for key, value in row.items()})
    plot(rows, coarse, fine, threshold)


if __name__ == "__main__":
    main()
