#include "kettrace.h"

#include <math.h>

static const double inv_sqrt_two = 0.7071067811865475244;

Complex complex_multiply(Complex a, Complex b)
{
    return (Complex){a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re};
}

double probability(Complex amplitude)
{
    // Nach der Born-Regel ist das Betragsquadrat die Wahrscheinlichkeit für diesen Basiszustand.
    return amplitude.re * amplitude.re + amplitude.im * amplitude.im;
}

void prepare_state(Complex *state, size_t length, size_t first, size_t second)
{
    for (size_t i = 0; i < length; ++i) {
        state[i] = (Complex){0.0, 0.0};
    }
    if (first == second) {
        state[first].re = 1.0;
    } else {
        // Beide Basiszustände sollen je mit Wahrscheinlichkeit 1/2 auftreten.
        state[first].re = inv_sqrt_two;
        state[second].re = inv_sqrt_two;
    }
}

static void swap_amplitudes(Complex *a, Complex *b)
{
    Complex previous = *a;
    *a = *b;
    *b = previous;
}

const char *gate_name(GateKind kind)
{
    static const char *const names[] = {
        [H] = "h", [X] = "x", [Z] = "z", [RZ] = "rz",
        [CX] = "cx", [CP] = "cp", [SWAP] = "swap"
    };
    return names[kind];
}

void apply_gate(Complex *state, size_t length, Gate gate)
{
    size_t first = (size_t)1 << gate.first;
    size_t second = (size_t)1 << gate.second;
    size_t target = gate.kind == CX ? second : first;

    switch (gate.kind) {
    case H:
    case X:
    case CX:
        // In der ersten Blockhälfte ist das Zielbit 0. Der Partner mit Zielbit 1
        // liegt jeweils target Plätze weiter. Alle anderen Bits stimmen überein.
        for (size_t block = 0; block < length; block += 2 * target) {
            for (size_t i = block; i < block + target; ++i) {
                if (gate.kind == H) {
                    // Summe und Differenz brauchen beide die ursprünglichen Amplituden.
                    Complex a = state[i];
                    Complex b = state[i + target];
                    state[i] = (Complex){(a.re + b.re) * inv_sqrt_two,
                                         (a.im + b.im) * inv_sqrt_two};
                    state[i + target] = (Complex){(a.re - b.re) * inv_sqrt_two,
                                                  (a.im - b.im) * inv_sqrt_two};
                } else if (gate.kind == X || (i & first) != 0) {
                    swap_amplitudes(&state[i], &state[i + target]);
                }
            }
        }
        break;
    case Z:
        for (size_t i = 0; i < length; ++i) {
            if ((i & first) != 0) {
                state[i] = (Complex){-state[i].re, -state[i].im};
            }
        }
        break;
    case RZ: {
        // Die beiden Basiszustände erhalten entgegengesetzte halbe Winkel.
        // Ihre relative Phase ändert sich dadurch um den ganzen Winkel.
        double cosine = cos(gate.angle / 2.0);
        double sine = sin(gate.angle / 2.0);
        for (size_t i = 0; i < length; ++i) {
            Complex factor = {cosine, (i & first) != 0 ? sine : -sine};
            state[i] = complex_multiply(factor, state[i]);
        }
        break;
    }
    case CP: {
        // Nur wenn beide Bits 1 sind, dreht sich die Amplitude. Ihr Betrag bleibt dabei gleich.
        Complex phase = {cos(gate.angle), sin(gate.angle)};
        size_t both = first | second;
        for (size_t i = 0; i < length; ++i) {
            if ((i & both) == both) {
                state[i] = complex_multiply(phase, state[i]);
            }
        }
        break;
    }
    case SWAP:
        // Ein Paar mit unterschiedlichen Bits nur einmal tauschen, sonst hebt sich SWAP auf.
        for (size_t i = 0; i < length; ++i) {
            if ((i & (first | second)) == first) {
                swap_amplitudes(&state[i], &state[i ^ (first | second)]);
            }
        }
        break;
    }
}
