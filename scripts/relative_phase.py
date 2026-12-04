"""Reelle Amplituden vor und Wahrscheinlichkeiten nach dem letzten Hadamard."""

import math
import os
from pathlib import Path
import subprocess

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / ("kettrace.exe" if os.name == "nt" else "kettrace")


def read_trace(circuit):
    result = subprocess.run(
        [BINARY, "trace", ROOT / "examples" / circuit, "--input", "0"],
        capture_output=True, check=True, text=True,
    )
    states = []
    for line in result.stdout.splitlines():
        if line.startswith("Initial state") or line[:1].isdigit():
            states.append({})
        elif line.lstrip().startswith("|"):
            ket, real, imaginary, _ = line.split()
            states[-1][ket[1:-1]] = complex(float(real), float(imaginary[:-1]))
    return states[-2], states[-1]


def main():
    plt.rcParams.update({
        "font.size": 7, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65,
    })
    fig, (amplitude, probability) = plt.subplots(1, 2, figsize=(145 / 25.4, 63 / 25.4))
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.19, top=0.75, wspace=0.43)

    bits = ["0", "1"]
    for filename, label, marker, fill, edge, size in [
        ("hh.qasm", "H H", "o", "none", "black", 7),
        ("hzh.qasm", "H Z H", "s", "#0072B2", "#0072B2", 3.2),
    ]:
        before, after = read_trace(filename)
        # Bei H und Z bleiben die Amplituden für den Startzustand |0⟩ reell.
        amplitude.plot(bits, [before[k].real for k in bits], marker, markersize=size,
                       markerfacecolor=fill, markeredgecolor=edge, markeredgewidth=0.8, label=label)
        probability.plot(bits, [100 * abs(after[k])**2 for k in bits], marker, markersize=size,
                         markerfacecolor=fill, markeredgecolor=edge, markeredgewidth=0.8)

    amplitude.axhline(0, color="0.5", linestyle="--", linewidth=0.55, zorder=0)
    amplitude.set_ylim(-0.88, 0.88)
    amplitude.set_yticks([-1 / math.sqrt(2), 0, 1 / math.sqrt(2)],
                         [r"$-1/\sqrt{2}$", "0", r"$1/\sqrt{2}$"])
    amplitude.set_ylabel("Amplitude (Realteil)")
    probability.set_ylim(-9, 109)
    probability.set_yticks([0, 50, 100])
    probability.set_ylabel("Wahrscheinlichkeit (%)")

    for ax, title in [(amplitude, "a   Vor dem letzten H"), (probability, "b   Nach dem letzten H")]:
        ax.set_title(title, loc="left", fontsize=7.5)
        ax.set_xlabel("Basiszustand")
        ax.set_xlim(-0.4, 1.4)
        ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
    fig.legend(*amplitude.get_legend_handles_labels(), loc="upper center", ncol=2,
               frameon=False, handlelength=1, columnspacing=2, bbox_to_anchor=(0.5, 0.99))
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures/relative-phase.png", dpi=600)
    plt.close(fig)


if __name__ == "__main__":
    main()
