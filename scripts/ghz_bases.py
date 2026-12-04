"""Gemeinsame Wahrscheinlichkeiten des GHZ-Zustands in der Z- und der X-Basis."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from bell_bases import OUTCOMES, ROOT, probabilities


def plot(distributions):
    style = {
        "font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.6, "pdf.fonttype": 42,
    }
    colors = LinearSegmentedColormap.from_list("probability", ["white", "#235579"])
    with plt.rc_context(style):
        fig, axes = plt.subplots(1, 2, figsize=(145 / 25.4, 53 / 25.4))
        fig.subplots_adjust(left=0.105, right=0.98, top=0.83, bottom=0.27, wspace=0.25)
        for ax, (basis, final) in zip(axes, distributions.items()):
            labels = [symbol.replace("-", "−") for symbol in OUTCOMES[basis]]
            pairs = [first + second for first in labels for second in labels]
            # Das linke Bit q₂ wählt die Zeile, die beiden rechten Bits
            # q₁q₀ bestimmen die Spalte. So bleibt die Bitreihenfolge des C-Traces erhalten.
            matrix = [[final[f"{row}{col:02b}"] for col in range(4)] for row in range(2)]
            ax.pcolormesh(range(5), range(3), matrix, cmap=colors, vmin=0, vmax=0.5,
                          edgecolors="0.62", linewidth=0.4)
            for row, values in enumerate(matrix):
                for col, value in enumerate(values):
                    ax.text(col + 0.5, row + 0.5, f"{100 * value:.0f} %",
                            ha="center", va="center", color="white" if value > 0.35 else "black")
            ax.set_title(basis * 3, fontsize=9, pad=5)
            ax.set(xlim=(0, 4), ylim=(2, 0), aspect="equal")
            ax.set_xticks([0.5, 1.5, 2.5, 3.5], pairs)
            ax.set_yticks([0.5, 1.5], labels)
            ax.tick_params(length=0, pad=3)
        fig.supxlabel(r"Messergebnisse an $q_1 q_0$", fontsize=8, y=0.06)
        fig.supylabel(r"Messergebnis an $q_2$", fontsize=8, x=0.018)
        (ROOT / "figures").mkdir(exist_ok=True)
        fig.savefig(ROOT / "figures/ghz-bases.png", dpi=600)
        fig.savefig(ROOT / "build/ghz-bases.pdf")
        plt.close(fig)


def main():
    ghz = (ROOT / "examples/ghz.qasm").read_text(encoding="ascii")
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "readout.qasm"
        distributions = {basis: probabilities(ghz, basis * 3, circuit) for basis in ("Z", "X")}

    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/ghz-bases.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["basis_q2", "basis_q1", "basis_q0",
                         "outcome_q2", "outcome_q1", "outcome_q0", "probability"])
        for basis, final in distributions.items():
            for bits, value in final.items():
                outcomes = [OUTCOMES[basis][int(bit)] for bit in bits]
                writer.writerow([basis, basis, basis, *outcomes, value])
    plot(distributions)


if __name__ == "__main__":
    main()
