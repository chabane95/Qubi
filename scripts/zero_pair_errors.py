"""Use coincident errors on q[0] and q[1] of 000 to identify a shared flip fault."""

import csv
import math
import random
from pathlib import Path
from tempfile import TemporaryDirectory

from bell_bases import ROOT, probabilities
from ghz_bitflip_averaging import compare_readout
from ghz_bitflip_failures import FAILURE_RATES, distributions_given_request
from ghz_shared_flip_fault import shared_distributions
from ghz_sign_stats import binomial_weights
from plot_zero_pair_errors import plot


def theory_pair_probabilities(mean_readout_error, failure):
    marginal = (1 - failure) * mean_readout_error + failure / 2
    independent = marginal**2
    # On a shared fault the XOR with the requested mask gives a uniform two-bit word.
    shared = (1 - failure) * mean_readout_error**2 + failure / 4
    return marginal, independent, shared


def pair_errors(corrected, first=0, second=1):
    # The rightmost printed bit is q[0]. Sum over the value of the unselected bit.
    p_first = math.fsum(p for bits, p in corrected.items() if bits[-1 - first] == "1")
    p_second = math.fsum(p for bits, p in corrected.items() if bits[-1 - second] == "1")
    p_both = math.fsum(p for bits, p in corrected.items()
                      if bits[-1 - first] == bits[-1 - second] == "1")
    return p_first, p_second, p_both


def count_test(p_independent, p_shared, shots, alpha=0.05):
    """Choose the smallest count whose upper tail under independent faults is at most alpha."""
    independent = binomial_weights(p_independent, shots)
    total = math.fsum(independent)
    critical_count = shots + 1
    tail = 0.0
    while critical_count > 0 and tail + independent[critical_count - 1] <= alpha * total:
        critical_count -= 1
        tail += independent[critical_count]
    shared = binomial_weights(p_shared, shots)
    false_positive = math.fsum(independent[critical_count:]) / total
    power = math.fsum(shared[critical_count:]) / math.fsum(shared)
    return critical_count, false_positive, power


def calculate():
    shots = 1000
    error_0_to_1, error_1_to_0 = 0.005, 0.015
    mean_error = (error_0_to_1 + error_1_to_0) / 2
    zero = (ROOT / "examples/zero3.qasm").read_text(encoding="ascii")
    with TemporaryDirectory() as directory:
        circuit = Path(directory) / "zero-readout.qasm"
        states = [probabilities(zero, "ZZZ", circuit, flip_mask=mask) for mask in range(8)]

    rows = []
    sample_seed = 2048
    rng = random.Random(sample_seed)
    for failure in FAILURE_RATES:
        marginal, independent, shared = theory_pair_probabilities(mean_error, failure)
        row = {
            "failure_per_requested_flip": failure, "shots": shots,
            "error_0_to_1": error_0_to_1, "error_1_to_0": error_1_to_0,
            "p_error_theory": marginal, "p_11_independent_theory": independent,
            "p_11_shared_theory": shared,
            "sample_seed": None, "sample_count_independent": None, "sample_count_shared": None,
        }
        for model, mix in (("independent", distributions_given_request), ("shared", shared_distributions)):
            _, corrected = compare_readout(mix(states, failure), error_0_to_1, error_1_to_0)
            p0, p1, p11 = pair_errors(corrected)
            row[f"p_error_q0_{model}"] = p0
            row[f"p_error_q1_{model}"] = p1
            row[f"p_11_{model}"] = p11
            row[f"covariance_{model}"] = p11 - p0 * p1
            if failure == 0.1:
                # Draw full corrected words for the independent model first, then the shared model.
                records = rng.choices(list(corrected), weights=corrected.values(), k=shots)
                row["sample_seed"] = sample_seed
                row[f"sample_count_{model}"] = sum(bits.endswith("11") for bits in records)
        cutoff, false_positive, power = count_test(row["p_11_independent"], row["p_11_shared"], shots)
        row.update(critical_count=cutoff, false_positive_probability=false_positive, power=power)
        rows.append(row)
    return rows


def main():
    rows = calculate()
    with (ROOT / "data/zero-pair-errors.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    plot(rows, theory_pair_probabilities, binomial_weights)


if __name__ == "__main__":
    main()
