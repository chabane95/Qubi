"""Recover a GHZ phase sign when an unflagged pre-readout X gate can fail."""

import csv
import math
import random
from pathlib import Path
from tempfile import TemporaryDirectory

from bell_bases import ROOT
from ghz_bitflip_averaging import compare_readout, masked_distributions
from ghz_sign import parity_weights
from ghz_sign_stats import success_probability, threshold_radians
from plot_ghz_bitflip_failures import plot


FAILURE_RATES = (0, 0.001, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1)


def distributions_given_request(states, failure):
    """Mix the circuit outputs for all subsets of the X gates actually requested."""
    if not 0 <= failure <= 1:
        raise ValueError("The failure probability must lie in [0, 1].")
    mixed = []
    for requested in range(8):
        branches = []
        for executed, outcomes in enumerate(states):
            if executed & ~requested:
                continue  # An unrequested gate never fires.
            misses = (requested ^ executed).bit_count()
            weight = failure**misses * (1 - failure)**executed.bit_count()
            branches.append((weight, outcomes))
        mixed.append({bits: math.fsum(w * outcomes[bits] for w, outcomes in branches)
                      for bits in states[0]})
    return mixed


def theory_correct_shot(phase, error_0_to_1, error_1_to_0, failure):
    """Probability that one corrected YXX parity agrees with the prepared phase sign."""
    contrast = (1 - failure) * (1 - error_0_to_1 - error_1_to_0)
    return (1 + contrast**3 * math.sin(phase)) / 2


def sample_runs(p_correct, shots, runs, rng):
    """Sample individual parity votes using their calculated one-shot probability."""
    recovered = 0
    for _ in range(runs):
        votes = sum(rng.random() < p_correct for _ in range(shots))
        if 2 * votes == shots:
            recovered += rng.random() < 0.5
        else:
            recovered += 2 * votes > shots
    return recovered


def calculate():
    phase = threshold_radians()
    shots = 1000
    error_0_to_1, error_1_to_0 = 0.005, 0.015
    ghz = (ROOT / "examples/ghz.qasm").read_text(encoding="ascii")
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "readout.qasm"
        plus = masked_distributions(ghz + f"\nrz({phase:.17g}) q[0];", circuit)
        minus = masked_distributions(ghz + f"\nrz({-phase:.17g}) q[0];", circuit)

    rows = []
    for failure in FAILURE_RATES:
        # Indexing the mixtures by request lets compare_readout undo the intended mask,
        # including X gates that failed without being reported.
        _, corrected_plus = compare_readout(distributions_given_request(plus, failure),
                                            error_0_to_1, error_1_to_0)
        _, corrected_minus = compare_readout(distributions_given_request(minus, failure),
                                             error_0_to_1, error_1_to_0)
        p_plus, _ = parity_weights(corrected_plus)
        _, p_minus = parity_weights(corrected_minus)
        theory = theory_correct_shot(phase, error_0_to_1, error_1_to_0, failure)
        row = {
            "abs_phi_deg": math.degrees(phase), "shots": shots,
            "error_0_to_1": error_0_to_1, "error_1_to_0": error_1_to_0,
            "failure_per_requested_flip": failure,
            "p_correct_shot_plus": p_plus, "p_correct_shot_minus": p_minus,
            "p_correct_shot_theory": theory, "p_success_plus": success_probability(p_plus, shots),
            "p_success_minus": success_probability(p_minus, shots),
            "p_success_theory": success_probability(theory, shots),
            "sampled_runs_per_sign": None, "runs_correct_plus": None,
            "runs_correct_minus": None, "sample_seed": None,
        }
        if failure == 0.01:
            runs, seed = 5000, 2048
            rng = random.Random(seed)  # Draw +phase first, then -phase, from one stream.
            row.update(sampled_runs_per_sign=runs, sample_seed=seed,
                       runs_correct_plus=sample_runs(p_plus, shots, runs, rng),
                       runs_correct_minus=sample_runs(p_minus, shots, runs, rng))
        rows.append(row)
    return rows


def main():
    rows = calculate()
    with (ROOT / "data/ghz-bitflip-failures.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    plot(rows, theory_correct_shot)


if __name__ == "__main__":
    main()
