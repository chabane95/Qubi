"""Wie oft tritt 101 in einer Serie von 1.000 QFT-Messungen mindestens einmal auf?"""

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


def run_series(probability, rng):
    detected_series = 0
    total_hits = 0
    for _ in range(SERIES):
        hits = 0
        # Bei jeder neuen Präparation kann 101 mit derselben Wahrscheinlichkeit
        # auftreten. Ein einziger solcher Treffer genügt für den Nachweis.
        for _ in range(SHOTS):
            if rng.random() < probability:
                hits += 1
        total_hits += hits
        if hits > 0:
            detected_series += 1
    return detected_series, total_hits


def simulate(angles):
    before_gate, after_gate = IDEAL.read_text(encoding="ascii").split("cu1(pi/4) q[0], q[2];")
    rng = random.Random(SEED)  # Ein fortlaufender Zufallsstrom für die gesamte Winkelreihe.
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
            # Qubi liefert die Wahrscheinlichkeit nach der idealen Rücktransformation.
            probability = float(trace.stdout.rsplit("P(101)=", 1)[1])
            detected, hits = run_series(probability, rng)
            p_theory = math.sin(delta / 2) ** 2
            rows.append({
                "abs_error_deg": error_deg,
                "p_101_qubi": probability,
                "shots": SHOTS,
                "series": SERIES,
                "detected_series": detected,
                "total_101": hits,
                "p_detect_theory": -math.expm1(SHOTS * math.log1p(-p_theory)),
                "seed": SEED,
            })
    return rows


def main():
    from plot_qft_detection import plot

    p_95 = -math.expm1(math.log(0.05) / SHOTS)
    threshold_deg = math.degrees(2 * math.asin(math.sqrt(p_95)))
    angles = sorted([k / 2 for k in range(21)] + [threshold_deg])
    rows = simulate(angles)
    path = ROOT / "data/qft-detection.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    plot(rows, threshold_deg)


if __name__ == "__main__":
    main()
