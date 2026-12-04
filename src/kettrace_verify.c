#include "kettrace.h"

#include <math.h>
#include <stdlib.h>

static void run_input(const Circuit *circuit, Complex *state, size_t length,
                      size_t first, size_t second)
{
    prepare_state(state, length, first, second);
    for (size_t i = 0; i < circuit->gate_count; ++i) {
        apply_gate(state, length, circuit->gates[i]);
    }
}

static Complex alignment(const Complex *left, const Complex *right, size_t length)
{
    // The phase of the inner product <right|left> aligns right with left.
    Complex overlap = {0.0, 0.0};
    for (size_t i = 0; i < length; ++i) {
        Complex conjugate = {right[i].re, -right[i].im};
        Complex product = complex_multiply(left[i], conjugate);
        overlap.re += product.re;
        overlap.im += product.im;
    }
    double magnitude = hypot(overlap.re, overlap.im);
    if (magnitude == 0.0) {
        // For orthogonal states, every phase gives the same distance.
        return (Complex){1.0, 0.0};
    }
    return (Complex){overlap.re / magnitude, overlap.im / magnitude};
}

static double state_distance(const Complex *left, const Complex *right, size_t length,
                             Complex phase)
{
    double squared_distance = 0.0;
    for (size_t i = 0; i < length; ++i) {
        Complex aligned = complex_multiply(phase, right[i]);
        squared_distance += probability((Complex){left[i].re - aligned.re,
                                                  left[i].im - aligned.im});
    }
    return sqrt(squared_distance);
}

bool verify_circuits(const Circuit *left, const Circuit *right, double tolerance,
                     Verification *result)
{
    if (left->qubits != right->qubits || left->qubits == 0 ||
        left->qubits > MAX_VERIFY_QUBITS || !isfinite(tolerance) || tolerance <= 0.0) {
        return false;
    }

    size_t length = (size_t)1 << left->qubits;
    Complex *states = malloc(2 * length * sizeof(*states));
    if (states == NULL) {
        return false;
    }
    Complex *a = states;
    Complex *b = states + length;
    *result = (Verification){.equivalent = true};

    // Each basis input gives one column of the circuit matrix.
    // The global phase found for column zero must work for every column.
    for (size_t basis = 0; basis < length; ++basis) {
        run_input(left, a, length, basis, basis);
        run_input(right, b, length, basis, basis);
        if (basis == 0) {
            result->phase = alignment(a, b, length);
        }
        double distance = state_distance(a, b, length, result->phase);
        if (distance > result->column_error) {
            result->column_error = distance;
        }
        if (distance > tolerance) {
            result->equivalent = false;
            result->failing_basis = basis;
            result->witness_error = state_distance(a, b, length, alignment(a, b, length));
            result->use_superposition = basis != 0 && result->witness_error <= tolerance;
            if (result->use_superposition) {
                // This column agrees up to its own phase. A superposition with the
                // first basis input exposes the relative phase error.
                run_input(left, a, length, 0, basis);
                run_input(right, b, length, 0, basis);
                result->witness_error = state_distance(a, b, length, alignment(a, b, length));
            }
            break;
        }
    }

    free(states);
    return true;
}
