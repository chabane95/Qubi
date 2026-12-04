import cmath
import math
import re
import subprocess
import sys


def check_trace(binary, forward, options, expected):
    result = subprocess.run(
        [binary, "trace", forward, *options], capture_output=True, text=True, check=True
    )
    # Each step prints eight probabilities. Check the final state.
    rows = re.findall(r"\|([01]{3})>\s+(\S+)\s+(\S+)i\s+P\(\1\)=(\S+)", result.stdout)
    amplitudes = {}
    for bits, real, imag, probability in rows[-8:]:
        amplitudes[bits] = complex(float(real), float(imag))
        value = float(probability)
        target = expected.get(bits, 0.0)
        if not math.isclose(value, target, rel_tol=0.0, abs_tol=1e-9):
            raise AssertionError(f"{forward}: P({bits}) = {value}, expected {target}")
    if len(amplitudes) != 8:
        raise AssertionError(f"{forward}: found only {len(amplitudes)} of eight basis states.")
    return amplitudes


def main(binary):
    ideal = "examples/qft3.qasm"
    decomposed = "examples/qft3-decomposed.qasm"
    phase_error = "examples/qft3-phase-error.qasm"
    check_trace(binary, ideal, ["--uncompute", ideal, "--input", "001"], {"001": 1.0})
    check_trace(binary, ideal, ["--input", "001", "--uncompute", decomposed], {"001": 1.0})

    # Odd Fourier components acquire an extra phase of -π/8.
    # After the inverse QFT only |001> and |101> have nonzero amplitudes.
    expected = {"001": math.cos(math.pi / 16) ** 2, "101": math.sin(math.pi / 16) ** 2}
    amps = check_trace(binary, phase_error, ["--uncompute", ideal, "--input", "001"], expected)
    # Taking the ratio cancels the common phase and preserves the sign of the rotation.
    ratio = amps["101"] / amps["001"]
    if not cmath.isclose(ratio, 1j * math.tan(math.pi / 16), rel_tol=0.0, abs_tol=1e-9):
        raise AssertionError(f"Unexpected relative amplitude a(101)/a(001) = {ratio}")

    mismatch = subprocess.run(
        [binary, "trace", ideal, "--uncompute", "examples/hh.qasm"], capture_output=True
    )
    if mismatch.returncode != 2:
        raise AssertionError(f"Mismatched register sizes returned exit code {mismatch.returncode}")


if __name__ == "__main__":
    main(sys.argv[1])
