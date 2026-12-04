"""Dreiqubit-Korrelation des GHZ-Zustands nach einer Phasendrehung."""

import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt

from bell_bases import ROOT, probabilities


def simulate():
    ghz = (ROOT / "examples/ghz.qasm").read_text(encoding="ascii")
    rows = []
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "readout.qasm"
        for k in range(25):
            phi = k * math.pi / 12
            preparation = ghz + f"\nrz({k}*pi/12) q[0];\n"
            final = probabilities(preparation, "XXX", circuit)
            # Nach der X-Auslese steht jedes gesetzte Bit für ein Minuszeichen.
            # Bei gerader Anzahl ist das Produkt +1, bei ungerader Anzahl −1.
            p_even = sum(p for bits, p in final.items() if bits.count("1") % 2 == 0)
            p_odd = sum(p for bits, p in final.items() if bits.count("1") % 2 == 1)
            rows.append((k, phi, p_even, p_odd, p_even - p_odd, math.cos(phi)))
    return rows


def plot(angles, correlation):
    style = {
        "font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42,
    }
    with plt.rc_context(style):
        fig, ax = plt.subplots(figsize=(132 / 25.4, 69 / 25.4))
        fig.subplots_adjust(left=0.135, right=0.975, top=0.965, bottom=0.18)
        grid = [math.tau * j / 480 for j in range(481)]
        ax.axhline(0, color="0.60", linewidth=0.6, linestyle=(0, (3, 3)), zorder=0)
        ax.plot(grid, [math.cos(phi) for phi in grid], color="#0072B2", linewidth=1.15,
                label=r"$\cos(\varphi)$")
        ax.plot(angles, correlation, "o", markersize=4.2, markerfacecolor="white",
                markeredgecolor="black", markeredgewidth=0.75, label="Qubi")
        ax.set(xlim=(-0.12, math.tau + 0.12), ylim=(-1.09, 1.09),
               xlabel=r"Phasenwinkel $\varphi$ (rad)",
               ylabel=r"Korrelation $\langle X_2 X_1 X_0\rangle$")
        ax.set_xticks([0, math.pi / 2, math.pi, 3 * math.pi / 2, math.tau],
                      ["0", r"$\pi/2$", r"$\pi$", r"$3\pi/2$", r"$2\pi$"])
        ax.set_yticks([-1, -0.5, 0, 0.5, 1], ["−1", "−0,5", "0", "0,5", "1"])
        ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
        ax.legend(loc="upper center", ncol=2, frameon=False, handlelength=2)
        (ROOT / "figures").mkdir(exist_ok=True)
        fig.savefig(ROOT / "figures/ghz-phase.png", dpi=600)
        fig.savefig(ROOT / "build/ghz-phase.pdf")
        plt.close(fig)


def main():
    rows = simulate()
    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/ghz-phase.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["k", "phi_rad", "p_even", "p_odd", "xxx_trace", "cos_phi"])
        for k, phi, p_even, p_odd, correlation, reference in rows:
            writer.writerow([k, f"{phi:.16g}", f"{p_even:.12g}", f"{p_odd:.12g}",
                             f"{correlation:.12g}", f"{reference:.16g}"])
    plot([row[1] for row in rows], [row[4] for row in rows])


if __name__ == "__main__":
    main()
