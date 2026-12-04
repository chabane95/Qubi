"""Detect a QFT angle error with a fixed number of independent shots."""

import argparse
import csv
import math
import os
from pathlib import Path
import random
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / ("kettrace.exe" if os.name == "nt" else "kettrace")
IDEAL = ROOT / "examples/qft3.qasm"
SHOTS = 1_000
SERIES = 5_000
SEED = 20261204


def threshold_deg(shots):
    p_95 = -math.expm1(math.log(0.05) / shots)
    return math.degrees(2 * math.asin(math.sqrt(p_95)))


def run_series(probability, rng, shots=SHOTS):
    detected_series = 0
    total_hits = 0
    for _ in range(SERIES):
        hits = 0
        # Every preparation gives 101 the same probability.
        # One such outcome is enough to detect the error.
        for _ in range(shots):
            if rng.random() < probability:
                hits += 1
        total_hits += hits
        if hits > 0:
            detected_series += 1
    return detected_series, total_hits


def simulate(angles, shots=SHOTS, seed=SEED):
    before_gate, after_gate = IDEAL.read_text(encoding="ascii").split("cu1(pi/4) q[0], q[2];")
    rng = random.Random(seed)  # Use one random stream for the whole angle sweep.
    rows = []
    with tempfile.TemporaryDirectory() as directory:
        forward = Path(directory) / "forward.qasm"
        for error_deg in angles:
            delta = math.radians(error_deg)
            gate_angle = math.pi / 4 - delta
            forward.write_text(f"{before_gate}cu1({gate_angle:.17g}) q[0], q[2];{after_gate}",
                               encoding="ascii")
            trace = subprocess.run(
                [BINARY, "trace", forward, "--uncompute", IDEAL, "--input", "001", "--show", "101"],
                check=True, capture_output=True, text=True,
            )
            # Qubi reports the probability after the ideal inverse QFT.
            probability = float(trace.stdout.rsplit("P(101)=", 1)[1])
            detected, hits = run_series(probability, rng, shots)
            p_theory = math.sin(delta / 2) ** 2
            rows.append({
                "abs_error_deg": error_deg,
                "p_101_qubi": probability,
                "shots": shots,
                "series": SERIES,
                "detected_series": detected,
                "total_101": hits,
                "p_detect_theory": -math.expm1(shots * math.log1p(-p_theory)),
                "seed": seed,
            })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-shots", action="store_true",
                        help="compare 100, 1,000 and 10,000 shots per run")
    args = parser.parse_args()

    # Reuse the angles and seed of the original 1,000-shot experiment
    # for the middle series.
    angles = {SHOTS: [k / 2 for k in range(21)]}
    if args.compare_shots:
        angles[100] = [k * 2.5 for k in range(13)]
        angles[10_000] = [k / 4 for k in range(13)] + [5.0]
    rows = []
    for shots in sorted(angles):
        scan = sorted(angles[shots] + [threshold_deg(shots)])
        seed = SEED if shots == SHOTS else SEED + shots
        rows.extend(simulate(scan, shots, seed))

    filename = "qft-shot-comparison.csv" if args.compare_shots else "qft-detection.csv"
    path = ROOT / "data" / filename
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    if args.compare_shots:
        from plot_qft_detection import plot_shot_comparison
        plot_shot_comparison(rows)
    else:
        from plot_qft_detection import plot
        plot(rows, threshold_deg(SHOTS))


if __name__ == "__main__":
    main()
