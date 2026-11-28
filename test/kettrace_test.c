#include "kettrace.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static const double tolerance = 1e-9;

static void require(bool condition, const char *message)
{
    if (!condition) {
        fprintf(stderr, "FAIL: %s\n", message);
        exit(EXIT_FAILURE);
    }
}

static Circuit read_example(const char *path)
{
    Circuit circuit;
    char error[QASM_ERROR_SIZE];
    if (!load_qasm(path, &circuit, error)) {
        fprintf(stderr, "%s: %s\n", path, error);
        exit(EXIT_FAILURE);
    }
    return circuit;
}

static void test_hadamard_and_bell(void)
{
    Complex state[4];
    prepare_state(state, 2, 0, 0);
    apply_gate(state, 2, (Gate){.kind = H});
    require(fabs(probability(state[0]) - 0.5) < tolerance &&
            fabs(probability(state[1]) - 0.5) < tolerance, "H produces equal probabilities");
    apply_gate(state, 2, (Gate){.kind = H});
    require(fabs(state[0].re - 1.0) < tolerance && probability(state[1]) < tolerance,
            "H applied twice returns to |0>");

    prepare_state(state, 4, 0, 0);
    apply_gate(state, 4, (Gate){.kind = H, .first = 0});
    require(fabs(state[1].re - sqrt(0.5)) < tolerance && probability(state[2]) == 0.0,
            "q[0] selects the rightmost bit");
    apply_gate(state, 4, (Gate){.kind = CX, .first = 0, .second = 1});
    require(fabs(state[0].re - sqrt(0.5)) < tolerance &&
            fabs(state[3].re - sqrt(0.5)) < tolerance &&
            probability(state[1]) == 0.0 && probability(state[2]) == 0.0,
            "H and CX prepare the Bell state");
}

static void test_phase_witness(void)
{
    Gate z = {.kind = Z};
    Circuit identity = {.qubits = 1};
    Circuit relative_phase = {.qubits = 1, .gate_count = 1, .gates = &z};
    Verification report;
    require(verify_circuits(&identity, &relative_phase, tolerance, &report) &&
            !report.equivalent && report.failing_basis == 1 && report.use_superposition &&
            fabs(report.witness_error - sqrt(2.0)) < tolerance,
            "a relative phase needs a superposition as a witness");

    Gate rz = {.kind = RZ, .angle = 2.0 * acos(-1.0)};
    Circuit global_phase = {.qubits = 1, .gate_count = 1, .gates = &rz};
    require(verify_circuits(&identity, &global_phase, tolerance, &report) && report.equivalent,
            "a global phase is accepted");
}

static void test_qft(void)
{
    Circuit original = read_example("examples/qft3.qasm");
    Circuit decomposed = read_example("examples/qft3-decomposed.qasm");
    Circuit phase_error = read_example("examples/qft3-phase-error.qasm");
    Verification report;
    Complex state[8];
    const size_t length = sizeof(state) / sizeof(state[0]);
    const double two_pi = 2.0 * acos(-1.0);

    // Independent check against the analytical matrix of the three-qubit QFT.
    for (size_t column = 0; column < length; ++column) {
        prepare_state(state, length, column, column);
        for (size_t i = 0; i < original.gate_count; ++i) {
            apply_gate(state, length, original.gates[i]);
        }
        for (size_t row = 0; row < length; ++row) {
            double angle = two_pi * (double)(row * column) / (double)length;
            require(fabs(state[row].re - cos(angle) / sqrt((double)length)) < tolerance &&
                    fabs(state[row].im - sin(angle) / sqrt((double)length)) < tolerance,
                    "QFT agrees with its analytical matrix");
        }
    }
    require(verify_circuits(&original, &decomposed, tolerance, &report) && report.equivalent,
            "QFT and its decomposition are equivalent");
    require(verify_circuits(&original, &phase_error, tolerance, &report) && !report.equivalent &&
            report.witness_error > 0.1, "a changed controlled phase is detected");

    free(phase_error.gates);
    free(decomposed.gates);
    free(original.gates);
}

int main(void)
{
    test_hadamard_and_bell();
    test_phase_witness();
    test_qft();
    puts("KetTrace tests passed");
    return EXIT_SUCCESS;
}
