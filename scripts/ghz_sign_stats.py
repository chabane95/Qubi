"""Vorzeichenentscheidung aus 1.000 unabhängigen Paritätsmessungen."""

import math


def success_probability(p_correct):
    """Wahrscheinlichkeit für eine richtige Mehrheit, bei Gleichstand entscheidet das Los."""
    if not 0 <= p_correct <= 1:
        raise ValueError("p_correct muss zwischen 0 und 1 liegen.")
    if p_correct in (0, 0.5, 1):
        return float(p_correct)

    shots = 1000
    half = shots // 2
    p = p_correct
    q = 1 - p
    # Am häufigsten ist k = floor((n + 1)p). Dort setzen wir das Gewicht auf 1
    # und berechnen die Nachbarn aus dem Verhältnis zweier Binomialterme.
    mode = int((shots + 1) * p)
    weights = [0.0] * (shots + 1)
    weights[mode] = 1.0
    for k in range(mode, 0, -1):
        weights[k - 1] = weights[k] * (k * q) / ((shots - k + 1) * p)
    for k in range(mode, shots):
        weights[k + 1] = weights[k] * ((shots - k) * p) / ((k + 1) * q)

    wins = math.fsum(weights[half + 1:]) + 0.5 * weights[half]
    return wins / math.fsum(weights)


def threshold_radians():
    """Kleinster Phasenbetrag in [0, π/2] mit 95 % richtigen Entscheidungen."""
    low, high = 0.0, math.pi / 2
    for _ in range(56):
        angle = (low + high) / 2
        if success_probability((1 + math.sin(angle)) / 2) >= 0.95:
            high = angle
        else:
            low = angle
    return high
