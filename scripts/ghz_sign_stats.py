"""Infer the sign of a phase from independent parity measurements."""

import math


def binomial_weights(p, shots):
    """Relative binomial weights for counts 0 to shots; divide by their sum for the PMF."""
    if not 0 <= p <= 1 or not isinstance(shots, int) or isinstance(shots, bool) or shots < 1:
        raise ValueError("Expected a probability in [0, 1] and a positive integer shot count.")
    q = 1 - p
    # Start with weight 1 at the most likely count. Ratios of neighboring
    # binomial terms give the remaining weights without large factorials.
    mode = min(shots, int((shots + 1) * p))
    weights = [0.0] * (shots + 1)
    weights[mode] = 1.0
    if p in (0, 1):
        return weights
    for k in range(mode, 0, -1):
        weights[k - 1] = weights[k] * (k * q) / ((shots - k + 1) * p)
    for k in range(mode, shots):
        weights[k + 1] = weights[k] * ((shots - k) * p) / ((k + 1) * q)
    return weights


def success_probability(p_correct, shots=1000):
    """Return the probability of a correct majority vote with a fair coin toss for ties."""
    if not 0 <= p_correct <= 1:
        raise ValueError("p_correct must be between 0 and 1.")
    if not isinstance(shots, int) or isinstance(shots, bool) or shots < 1:
        raise ValueError("shots must be a positive integer.")
    if p_correct in (0, 0.5, 1):
        return float(p_correct)

    weights = binomial_weights(p_correct, shots)
    half = shots // 2
    wins = math.fsum(weights[half + 1:])
    if shots % 2 == 0:
        wins += 0.5 * weights[half]
    return wins / math.fsum(weights)


def threshold_radians():
    """Smallest phase magnitude in [0, π/2] yielding 95% correct votes at 1,000 shots."""
    low, high = 0.0, math.pi / 2
    for _ in range(56):
        angle = (low + high) / 2
        if success_probability((1 + math.sin(angle)) / 2) >= 0.95:
            high = angle
        else:
            low = angle
    return high
