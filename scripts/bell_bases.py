"""Joint outcome probabilities for a Bell pair in four measurement settings."""

import csv
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap


ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / ("kettrace.exe" if os.name == "nt" else "kettrace")
BASES = ("ZZ", "XX", "ZX", "XZ")  # The left symbol refers to the left output bit, q[1].
OUTCOMES = {"Z": ("0", "1"), "X": ("+", "-"), "Y": ("+", "-")}


def probabilities(preparation, bases, circuit, flip_mask=0):
    qubits = len(bases)
    if not isinstance(flip_mask, int) or not 0 <= flip_mask < 2**qubits:
        raise ValueError("The readout flip mask must fit the measured register.")
    rotations = []
    for qubit, basis in enumerate(reversed(bases)):
        if basis not in OUTCOMES:
            raise ValueError(f"Unknown measurement basis {basis!r} for q[{qubit}]")
        if basis == "Y":
            # Up to a global phase, Rz(−π/2) equals S†. It maps the Y eigenstates
            # (|0> ± i|1>)/√2 to the corresponding X eigenstates.
            rotations.append(f"rz(-pi/2) q[{qubit}];")
        if basis in ("X", "Y"):
            # H maps |+> to |0> and |-> to |1>, so a Z readout resolves the X outcomes.
            rotations.append(f"h q[{qubit}];")
    # Mask bit j flips q[j] after the basis rotation and immediately before Z readout.
    for qubit in range(qubits):
        if flip_mask & (1 << qubit):
            rotations.append(f"x q[{qubit}];")
    circuit.write_text(preparation + "\n" + "\n".join(rotations) + "\n", encoding="ascii")
    trace = subprocess.run([BINARY, "trace", circuit, "--input", "0" * qubits],
                           check=True, capture_output=True, text=True)
    final = {}
    for line in trace.stdout.splitlines()[-(2**qubits):]:
        ket, _, _, probability = line.split()
        final[ket[1:-1]] = float(probability.split("=")[1])
    return final


def plot(distributions):
    style = {
        "font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.6, "pdf.fonttype": 42,
    }
    colors = LinearSegmentedColormap.from_list("probability", ["white", "#235579"])
    with plt.rc_context(style):
        fig, axes = plt.subplots(1, 4, figsize=(154 / 25.4, 53 / 25.4))
        fig.subplots_adjust(left=0.105, right=0.985, top=0.83, bottom=0.28, wspace=0.32)
        for ax, bases in zip(axes, BASES):
            final = distributions[bases]
            matrix = [[final[f"{row}{col}"] for col in range(2)] for row in range(2)]
            ax.pcolormesh([0, 1, 2], [0, 1, 2], matrix, cmap=colors, vmin=0, vmax=0.5,
                          edgecolors="0.62", linewidth=0.4)
            for row, values in enumerate(matrix):
                for col, value in enumerate(values):
                    ax.text(col + 0.5, row + 0.5, f"{value:.0%}",
                            ha="center", va="center", color="white" if value > 0.35 else "black")
            ax.set_title(bases, fontsize=9, pad=5)
            ax.set(xlim=(0, 2), ylim=(2, 0), aspect="equal")
            for axis, basis in [(ax.yaxis, bases[0]), (ax.xaxis, bases[1])]:
                axis.set_ticks([0.5, 1.5], [label.replace("-", "−") for label in OUTCOMES[basis]])
            ax.tick_params(length=0, pad=3)
        fig.supxlabel(r"Outcome on $q_0$", fontsize=8, y=0.06)
        fig.supylabel(r"Outcome on $q_1$", fontsize=8, x=0.018)
        (ROOT / "figures").mkdir(exist_ok=True)
        fig.savefig(ROOT / "figures/bell-bases.png", dpi=600)
        fig.savefig(ROOT / "build/bell-bases.pdf")
        plt.close(fig)


def main():
    bell = (ROOT / "examples/bell.qasm").read_text(encoding="ascii")
    distributions = {}
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "readout.qasm"
        for bases in BASES:
            distributions[bases] = probabilities(bell, bases, circuit)

    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/bell-bases.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["basis_q1", "basis_q0", "outcome_q1", "outcome_q0", "probability"])
        for (basis_q1, basis_q0), final in distributions.items():
            for row, outcome_q1 in enumerate(OUTCOMES[basis_q1]):
                for col, outcome_q0 in enumerate(OUTCOMES[basis_q0]):
                    writer.writerow([basis_q1, basis_q0, outcome_q1, outcome_q0, final[f"{row}{col}"]])
    plot(distributions)


if __name__ == "__main__":
    main()
