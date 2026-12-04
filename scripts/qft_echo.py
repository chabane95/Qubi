"""Ausgangswahrscheinlichkeiten beider QFT-Schaltungen vor und nach dem Rücklauf."""

import csv
import os
from pathlib import Path
import subprocess

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / ("kettrace.exe" if os.name == "nt" else "kettrace")
IDEAL = ROOT / "examples/qft3.qasm"
CHANGED = ROOT / "examples/qft3-phase-error.qasm"
BASIS = [f"{index:03b}" for index in range(8)]


def probabilities(circuit, echo=False):
    command = [BINARY, "trace", circuit, "--input", "001"]
    if echo:
        # Bei beiden Vorwärtsvarianten wird dieselbe ideale QFT rückgängig gemacht.
        command.extend(["--uncompute", IDEAL])
    trace = subprocess.run(command, check=True, text=True, capture_output=True)
    final = {}
    for row in trace.stdout.splitlines()[-len(BASIS):]:
        ket, _, _, probability = row.split()
        final[ket[1:-1]] = float(probability.split("=")[1])
    return [final[bits] for bits in BASIS]


def main():
    forward_ideal = probabilities(IDEAL)
    forward_changed = probabilities(CHANGED)
    echo_ideal = probabilities(IDEAL, echo=True)
    echo_changed = probabilities(CHANGED, echo=True)
    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/qft-echo.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["basis", "p_forward_pi_4", "p_forward_pi_8", "p_echo_pi_4", "p_echo_pi_8"])
        writer.writerows(zip(BASIS, forward_ideal, forward_changed, echo_ideal, echo_changed))

    plt.rcParams.update({
        "font.size": 7, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42,
    })
    fig, (population, difference) = plt.subplots(2, 1, sharex=True, figsize=(150 / 25.4, 80 / 25.4))
    fig.subplots_adjust(left=0.15, right=0.975, bottom=0.155, top=0.97, hspace=0.13)

    # Der kleinere Marker bleibt auch bei übereinstimmenden Wahrscheinlichkeiten sichtbar.
    population.plot(BASIS, [100 * p for p in echo_ideal], "o", markersize=6.5,
                    markerfacecolor="none", markeredgecolor="black", markeredgewidth=0.8,
                    label=r"$\theta=\pi/4$")
    population.plot(BASIS, [100 * p for p in echo_changed], "s", markersize=2.8,
                    color="#0072B2", label=r"$\theta=\pi/8$")
    population.set_ylabel(r"$P_{\rm Echo}(k)$ (%)")
    population.set_ylim(-8, 109)
    population.set_yticks([0, 50, 100])
    population.legend(loc="upper right", ncol=2, frameon=False, handlelength=1,
                      handletextpad=0.5, columnspacing=1.5)

    delta = [100 * (b - a) for a, b in zip(echo_ideal, echo_changed)]
    difference.axhline(0, color="0.5", linestyle="--", linewidth=0.55, zorder=0)
    difference.plot(BASIS, delta, "o", markersize=4, color="black")
    difference.set_ylabel(r"$\Delta P$ (Prozentpunkte)")
    difference.set_ylim(-5, 5)
    difference.set_yticks([-4, -2, 0, 2, 4])
    difference.set_xlabel(r"Basiszustand $k$")
    difference.set_xlim(-0.45, len(BASIS) - 0.55)
    for ax, label in [(population, "a"), (difference, "b")]:
        ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
        ax.text(-0.15, 1, label, transform=ax.transAxes, ha="left", va="top",
                weight="bold", fontsize=8)
    fig.align_ylabels()
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures/qft-echo.png", dpi=600)
    fig.savefig(ROOT / "build/qft-echo.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
