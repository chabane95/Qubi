"""Compare GHZ phase signs at fixed mean readout error and 1,000 YXX shots."""

import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from bell_bases import ROOT
from ghz_readout import phase_distributions, readout, theory_success
from ghz_sign import parity_weights
from ghz_sign_stats import success_probability, threshold_radians
from plot_ghz_readout_asymmetry import plot


def calculate():
    phase = threshold_radians()
    ghz = (ROOT / "examples/ghz.qasm").read_text(encoding="ascii")
    with TemporaryDirectory() as directory:
        plus, minus = phase_distributions(ghz, phase, Path(directory) / "readout.qasm")

    contrast = (1 - 2 * 0.01)**3
    sin_target = math.sin(phase)
    rows = []
    for step in range(-8, 9):
        # Both rates start at 1%. Move 0.125 percentage points from one to the other per step.
        error_0_to_1 = (8 - step) / 800
        error_1_to_0 = (8 + step) / 800
        delta = step / 400
        # Even parity casts a vote for +phase, odd parity for -phase.
        p_plus, _ = parity_weights(readout(plus, error_0_to_1, error_1_to_0))
        _, p_minus = parity_weights(readout(minus, error_0_to_1, error_1_to_0))
        theory_plus, theory_minus = theory_success(phase, error_0_to_1, error_1_to_0)
        # At either 95% crossing, the correct-vote probability equals the ideal one at phase.
        threshold_plus = math.asin((sin_target - delta**3) / contrast)
        threshold_minus = math.asin((sin_target + delta**3) / contrast)
        rows.append({
            "abs_phi_deg": math.degrees(phase), "shots": 1000,
            "error_0_to_1": error_0_to_1, "error_1_to_0": error_1_to_0, "delta": delta,
            "p_correct_shot_plus_qubi": p_plus, "p_correct_shot_minus_qubi": p_minus,
            "p_success_plus_qubi": success_probability(p_plus),
            "p_success_minus_qubi": success_probability(p_minus),
            "p_success_plus_theory": theory_plus, "p_success_minus_theory": theory_minus,
            "threshold_plus_deg": math.degrees(threshold_plus),
            "threshold_minus_deg": math.degrees(threshold_minus),
        })
    return rows


def main():
    rows = calculate()
    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/ghz-readout-asymmetry.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: f"{value:.16g}" for key, value in row.items()})
    plot(rows)


if __name__ == "__main__":
    main()
