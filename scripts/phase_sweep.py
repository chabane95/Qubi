"""Vergleicht P(1) für H Rz(θ) H mit der analytischen Interferenzkurve."""

import csv
import math
import os
from pathlib import Path
import subprocess
import tempfile

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / ("kettrace.exe" if os.name == "nt" else "kettrace")


def simulate():
    template = (ROOT / "examples/hrzh.qasm").read_text(encoding="ascii")
    before_angle, after_angle = template.split("rz(pi/3)")
    probabilities = []
    with tempfile.TemporaryDirectory() as directory:
        circuit = Path(directory) / "hrzh.qasm"
        for k in range(13):
            circuit.write_text(f"{before_angle}rz({k}*pi/12){after_angle}", encoding="ascii")
            trace = subprocess.run([BINARY, "trace", circuit, "--input", "0"],
                                   check=True, capture_output=True, text=True)
            # Das letzte P(1) gehört zum Zustand nach dem zweiten Hadamard.
            probabilities.append(float(trace.stdout.rsplit("P(1)=", 1)[1]))
    return probabilities


def main():
    angles = [k * math.pi / 12 for k in range(13)]
    probabilities = simulate()
    theory = [math.sin(angle / 2)**2 for angle in angles]
    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/phase-sweep.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["k", "theta_rad", "p1_trace", "p1_theory"])
        for k, (angle, p1, exact) in enumerate(zip(angles, probabilities, theory)):
            writer.writerow([k, f"{angle:.16g}", f"{p1:.9g}", f"{exact:.16g}"])
    error = max(abs(p1 - exact) for p1, exact in zip(probabilities, theory))
    print(f"Maximum |P_trace(1) - P_theory(1)| = {error:.6g}")

    plt.rcParams.update({
        "font.size": 7, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42,
    })
    fig, ax = plt.subplots(figsize=(120 / 25.4, 66 / 25.4))
    fig.subplots_adjust(left=0.15, right=0.97, bottom=0.19, top=0.97)
    grid = [j * math.pi / 240 for j in range(241)]
    ax.plot(grid, [math.sin(t / 2)**2 for t in grid], color="#0072B2", linewidth=1.1,
            label=r"$\sin^2(\theta/2)$")
    ax.plot(angles, probabilities, "o", markersize=4.5, markerfacecolor="white",
            markeredgecolor="black", markeredgewidth=0.8, label="Qubi")
    ax.set_xlabel(r"Drehwinkel $\theta$ (rad)")
    ax.set_ylabel(r"Wahrscheinlichkeit $P(1)$")
    ax.set_xticks([0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi],
                  ["0", r"$\pi/4$", r"$\pi/2$", r"$3\pi/4$", r"$\pi$"])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "0,25", "0,5", "0,75", "1"])
    ax.set_xlim(-0.09, math.pi + 0.09)
    ax.set_ylim(-0.05, 1.05)
    ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
    ax.legend(loc="upper left", frameon=False)
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures/phase-sweep.png", dpi=600)
    fig.savefig(ROOT / "build/phase-sweep.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
