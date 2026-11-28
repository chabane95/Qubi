#ifndef KETTRACE_H
#define KETTRACE_H

#include <stdbool.h>
#include <stddef.h>

enum { MAX_QUBITS = 20, MAX_VERIFY_QUBITS = 8, QASM_ERROR_SIZE = 160 };

typedef struct {
    double re;
    double im;
} Complex;

typedef enum { H, X, Z, RZ, CX, CP, SWAP } GateKind;

typedef struct {
    GateKind kind;
    size_t first;
    size_t second;
    double angle;
} Gate;

typedef struct {
    size_t qubits;
    size_t gate_count;
    Gate *gates;
} Circuit;

typedef struct {
    Complex phase;
    double column_error;
    double witness_error;
    size_t failing_basis;
    bool use_superposition;
    bool equivalent;
} Verification;

Complex complex_multiply(Complex a, Complex b);
double probability(Complex amplitude);
void prepare_state(Complex *state, size_t length, size_t first, size_t second);
void apply_gate(Complex *state, size_t length, Gate gate);
const char *gate_name(GateKind kind);
bool load_qasm(const char *path, Circuit *circuit, char error[QASM_ERROR_SIZE]);
bool verify_circuits(const Circuit *left, const Circuit *right, double tolerance,
                     Verification *result);

#endif
