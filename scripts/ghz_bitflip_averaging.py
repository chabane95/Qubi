"""Randomize GHZ readout labels before measurement and undo each mask in software."""

import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from bell_bases import ROOT, probabilities
from ghz_readout import readout, theory_success
from ghz_sign import parity_weights
from ghz_sign_stats import success_probability, threshold_radians
from plot_ghz_bitflip_averaging import plot


def masked_distributions(preparation, circuit):
    """Run the YXX measurement circuit with each of its eight final X masks."""
    return [probabilities(preparation, "YXX", circuit, flip_mask=mask) for mask in range(8)]


def compare_readout(states, error_0_to_1, error_1_to_0):
    """Return full output distributions without masking and with a fresh mask per shot."""
    reported = [readout(state, error_0_to_1, error_1_to_0) for state in states]
    corrected = {}
    for bits in reported[0]:
        # A corrected result x came from the recorded string x XOR mask.
        index = int(bits, 2)
        corrected[bits] = math.fsum(outcomes[f"{index ^ mask:03b}"]
                                    for mask, outcomes in enumerate(reported)) / len(reported)
    return reported[0], corrected


def calculate():
    phase = threshold_radians()
    shots = 1000
    symmetric, _ = theory_success(phase, 0.01, 0.01)
    ghz = (ROOT / "examples/ghz.qasm").read_text(encoding="ascii")
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "readout.qasm"
        plus = masked_distributions(ghz + f"\nrz({phase:.17g}) q[0];", circuit)
        minus = masked_distributions(ghz + f"\nrz({-phase:.17g}) q[0];", circuit)

    rows = []
    for i in range(17):
        # Transfer 0.125 percentage points between the two errors at each step.
        error_0_to_1 = (16 - i) / 800
        error_1_to_0 = i / 800
        plus_raw, plus_avg = compare_readout(plus, error_0_to_1, error_1_to_0)
        minus_raw, minus_avg = compare_readout(minus, error_0_to_1, error_1_to_0)
        p_plus, _ = parity_weights(plus_avg)
        _, p_minus = parity_weights(minus_avg)
        # Each shot draws its own mask, so the binomial vote uses the averaged one-shot parity.
        rows.append({
            "abs_phi_deg": math.degrees(phase), "shots": shots,
            "error_0_to_1": error_0_to_1, "error_1_to_0": error_1_to_0,
            "p_correct_shot_masked_plus": p_plus, "p_correct_shot_masked_minus": p_minus,
            "p_success_unmasked_plus": success_probability(parity_weights(plus_raw)[0], shots),
            "p_success_unmasked_minus": success_probability(parity_weights(minus_raw)[1], shots),
            "p_success_masked_plus": success_probability(p_plus, shots),
            "p_success_masked_minus": success_probability(p_minus, shots),
            "p_success_symmetric_theory": symmetric,
        })
    return rows


def main():
    rows = calculate()
    with (ROOT / "data/ghz-bitflip-averaging.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    plot(rows)


if __name__ == "__main__":
    main()
