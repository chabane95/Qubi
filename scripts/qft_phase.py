"""Abbildung zum Vergleich in examples/qft3*.qasm. Benötigt Matplotlib."""

import cmath
import math
import os
from pathlib import Path
import subprocess

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / ("kettrace.exe" if os.name == "nt" else "kettrace")
BASIS = [f"{index:03b}" for index in range(8)]


def final_state(filename):
    trace = subprocess.run(
        [BINARY, "trace", ROOT / "examples" / filename, "--input", "001"],
        capture_output=True, check=True, text=True,
    )
    # Nach dem letzten Gatter gibt trace für drei Qubits alle acht Amplituden aus.
    amplitudes = {}
    for row in trace.stdout.splitlines()[-len(BASIS):]:
        ket, real, imaginary, _ = row.split()
        amplitudes[ket[1:-1]] = complex(float(real), float(imaginary[:-1]))
    return amplitudes


def main():
    original = final_state("qft3.qasm")
    changed = final_state("qft3-phase-error.qasm")

    # 000 dient in jeder Schaltung als Phasenreferenz. Eine globale Phase fällt so weg.
    phase_shift = []
    for bits in BASIS:
        original_relative = original[bits] / original["000"]
        changed_relative = changed[bits] / changed["000"]
        phase_shift.append(cmath.phase(changed_relative / original_relative))

    plt.rcParams.update({
        "font.size": 7, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42,
    })
    fig, (population, phase) = plt.subplots(2, 1, sharex=True, figsize=(160 / 25.4, 76 / 25.4))
    fig.subplots_adjust(left=0.125, right=0.98, bottom=0.16, top=0.97, hspace=0.13)

    # Offene Kreise und kleinere Quadrate bleiben bei gleichem Betrag übereinander sichtbar.
    population.plot(BASIS, [100 * abs(original[k])**2 for k in BASIS], "o",
                    markersize=6.5, markerfacecolor="none", markeredgecolor="black",
                    markeredgewidth=0.8, label=r"$\theta=\pi/4$")
    population.plot(BASIS, [100 * abs(changed[k])**2 for k in BASIS], "s",
                    markersize=2.8, color="#0072B2", label=r"$\theta=\pi/8$")
    population.set_ylabel(r"$P_\theta(k)$ (%)")
    population.set_ylim(0, 15.5)
    population.set_yticks([0, 6.25, 12.5], ["0", "6,25", "12,5"])
    population.legend(loc="lower right", ncol=2, frameon=False, handlelength=1.2,
                      handletextpad=0.5, columnspacing=1.5)

    phase.axhline(0, linestyle="--", linewidth=0.55, color="0.5", zorder=0)
    phase.plot(BASIS, phase_shift, "o", markersize=4, color="black")
    phase.set_ylabel(r"$\Delta\varphi(k)$ (rad)")
    phase.set_ylim(-math.pi * 0.16, math.pi * 0.035)
    phase.set_yticks([-math.pi / 8, -math.pi / 16, 0], [r"$-\pi/8$", r"$-\pi/16$", "0"])
    phase.set_xlabel(r"Basiszustand $k$")
    phase.set_xlim(-0.45, len(BASIS) - 0.55)

    for ax, label in [(population, "a"), (phase, "b")]:
        ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
        ax.text(-0.123, 1.0, label, transform=ax.transAxes, ha="left", va="top",
                weight="bold", fontsize=8)
    fig.align_ylabels()
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures/qft-phase.png", dpi=600)
    fig.savefig(ROOT / "build/qft-phase.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
