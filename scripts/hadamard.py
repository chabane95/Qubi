"""Zeichnet die Wahrscheinlichkeiten aus der C-Demo. Benötigt Matplotlib."""

import os
from pathlib import Path
import subprocess

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / ("kettrace.exe" if os.name == "nt" else "kettrace")


def main():
    demo = subprocess.run([BINARY, "demo"], capture_output=True, check=True, text=True)
    probabilities = {"0": [], "1": []}
    for line in demo.stdout.splitlines():
        if line.lstrip().startswith("|"):
            probability, value = line.split()[-1].split("=")
            bit = probability[2]  # Der Ausdruck P(0) bzw. P(1) gibt den Messwert an.
            probabilities[bit].append(100 * float(value))

    plt.rcParams.update({
        "font.size": 7, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "axes.linewidth": 0.65,
    })
    stages = ["Start", "Nach dem ersten H", "Nach dem zweiten H"]
    fig, ax = plt.subplots(figsize=(112 / 25.4, 53 / 25.4))
    fig.subplots_adjust(left=0.15, right=0.97, bottom=0.17, top=0.82)

    # Nach dem ersten H fallen die beiden Punkte zusammen. Das offene Symbol bleibt sichtbar.
    ax.plot(stages, probabilities["0"], "o", markersize=7, markerfacecolor="none",
            markeredgecolor="black", markeredgewidth=0.85, label="Messwert 0")
    ax.plot(stages, probabilities["1"], "s", markersize=3.1, color="#0072B2", label="Messwert 1")
    ax.set_ylabel("Wahrscheinlichkeit (%)")
    ax.set_ylim(-7, 107)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlim(-0.2, 2.32)
    ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, frameon=False,
              handlelength=1, columnspacing=1.5)
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures/hadamard.png", dpi=600)
    plt.close(fig)


if __name__ == "__main__":
    main()
