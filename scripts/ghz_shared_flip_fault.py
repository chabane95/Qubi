"""Compare independent missed X gates with one shared fault per GHZ shot."""

import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from bell_bases import ROOT
from ghz_bitflip_averaging import compare_readout, masked_distributions
from ghz_bitflip_failures import FAILURE_RATES, distributions_given_request, theory_correct_shot
from ghz_sign import parity_weights
from ghz_sign_stats import success_probability, threshold_radians
from plot_ghz_shared_flip_fault import plot


def shared_distributions(states, failure):
    """For each requested mask, either all its gates execute or none do."""
    if not 0 <= failure <= 1:
        raise ValueError("The failure probability must lie in [0, 1].")
    no_flips = states[0]
    return [
        {bits: (1 - failure) * p + failure * no_flips[bits] for bits, p in requested.items()}
        for requested in states
    ]


def shared_correct_shot(phase, error_0_to_1, error_1_to_0, failure):
    """Probability of a correct parity vote, averaged over shots with and without a fault."""
    contrast = (1 - error_0_to_1 - error_1_to_0)**3
    # On a fault, the fresh uniform mask randomizes the reported parity.
    return (1 + (1 - failure) * contrast * math.sin(phase)) / 2


def calculate():
    phase = threshold_radians()
    shots = 1000
    error_0_to_1, error_1_to_0 = 0.005, 0.015
    ghz = (ROOT / "examples/ghz.qasm").read_text(encoding="ascii")
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "readout.qasm"
        plus = masked_distributions(ghz + f"\nrz({phase:.17g}) q[0];", circuit)
        minus = masked_distributions(ghz + f"\nrz({-phase:.17g}) q[0];", circuit)

    models = (("independent", distributions_given_request, theory_correct_shot),
              ("shared", shared_distributions, shared_correct_shot))
    rows = []
    for failure in FAILURE_RATES:
        row = {
            "abs_phi_deg": math.degrees(phase), "shots": shots,
            "error_0_to_1": error_0_to_1, "error_1_to_0": error_1_to_0,
            "failure_per_requested_flip": failure,
        }
        for name, mix_gates, model_parity in models:
            # compare_readout reverses the requested mask, even on a missed gate.
            _, corrected_plus = compare_readout(mix_gates(plus, failure), error_0_to_1, error_1_to_0)
            _, corrected_minus = compare_readout(mix_gates(minus, failure), error_0_to_1, error_1_to_0)
            p_plus, _ = parity_weights(corrected_plus)
            _, p_minus = parity_weights(corrected_minus)
            p_theory = model_parity(phase, error_0_to_1, error_1_to_0, failure)
            for label, p in (("plus", p_plus), ("minus", p_minus), ("theory", p_theory)):
                row[f"p_correct_shot_{name}_{label}"] = p
                row[f"p_success_{name}_{label}"] = success_probability(p, shots)
        rows.append(row)
    return rows


def main():
    rows = calculate()
    with (ROOT / "data/ghz-shared-flip-fault.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    plot(rows, theory_correct_shot, shared_correct_shot)


if __name__ == "__main__":
    main()
