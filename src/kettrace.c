#include "kettrace.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { EQUIVALENT = 0, DIFFERENT = 1, ERROR = 2, TRACE_AMPLITUDES = 8 };
static const double tolerance = 1e-9;

static void format_basis(char *bits, size_t basis, size_t qubits)
{
    // q[0] ist das niederwertigste Indexbit und steht im Bitstring ganz rechts.
    for (size_t i = 0; i < qubits; ++i) {
        bits[qubits - i - 1] = (basis & ((size_t)1 << i)) != 0 ? '1' : '0';
    }
    bits[qubits] = '\0';
}

static bool parse_basis(const char **text, size_t qubits, size_t *basis)
{
    *basis = 0;
    for (size_t i = 0; i < qubits; ++i) {
        char bit = **text;
        if (bit != '0' && bit != '1') {
            return false;
        }
        *basis = (*basis << 1) | (size_t)(bit - '0');
        ++*text;
    }
    return true;
}

static bool parse_input(const char *text, size_t qubits, size_t *first, size_t *second)
{
    if (!parse_basis(&text, qubits, first)) {
        return false;
    }
    *second = *first;
    if (*text == '+') {
        ++text;
        if (!parse_basis(&text, qubits, second) || *first == *second) {
            return false;
        }
    }
    return *text == '\0';
}

static void print_amplitudes(const Complex *state, size_t qubits, size_t start, size_t count)
{
    for (size_t basis = start; basis < start + count; ++basis) {
        char bits[MAX_QUBITS + 1];
        format_basis(bits, basis, qubits);
        printf("  |%s>  % .9g %+.9gi  P(%s)=%.9g\n", bits, state[basis].re,
               state[basis].im, bits, probability(state[basis]));
    }
}

static void demo(void)
{
    Complex state[2];
    prepare_state(state, 2, 0, 0);
    puts("Initial state");
    print_amplitudes(state, 1, 0, 2);
    for (size_t step = 1; step <= 2; ++step) {
        apply_gate(state, 2, (Gate){.kind = H});
        printf("After H (%zu)\n", step);
        print_amplitudes(state, 1, 0, 2);
    }
}

static bool load_circuit(const char *path, Circuit *circuit)
{
    char error[QASM_ERROR_SIZE];
    if (!load_qasm(path, circuit, error)) {
        fprintf(stderr, "%s: %s\n", path, error);
        return false;
    }
    return true;
}

static void print_gate(size_t step, Gate gate)
{
    printf("%zu. %s", step, gate_name(gate.kind));
    if (gate.kind == RZ || gate.kind == CP) {
        printf("(%.9g)", gate.angle);
    }
    printf(" q[%zu]", gate.first);
    if (gate.kind == CX || gate.kind == CP || gate.kind == SWAP) {
        printf(", q[%zu]", gate.second);
    }
    putchar('\n');
}

static void trace_gates(const Circuit *circuit, bool inverse, size_t step, Complex *state,
                        size_t start, size_t count)
{
    size_t length = (size_t)1 << circuit->qubits;
    for (size_t i = 0; i < circuit->gate_count; ++i) {
        size_t index = inverse ? circuit->gate_count - 1 - i : i;
        Gate gate = circuit->gates[index];
        // Für den Rückweg laufen die Gatter rückwärts. Rz und CP drehen dabei
        // um den negativen Winkel. Die übrigen unterstützten Gatter sind selbstinvers.
        if (inverse && (gate.kind == RZ || gate.kind == CP)) {
            gate.angle = -gate.angle;
        }
        apply_gate(state, length, gate);
        print_gate(++step, gate);
        print_amplitudes(state, circuit->qubits, start, count);
    }
}

static int trace(const Circuit *circuit, const Circuit *reference, const char *input,
                 const char *show)
{
    size_t first = 0;
    size_t second = 0;
    if (input != NULL && !parse_input(input, circuit->qubits, &first, &second)) {
        fprintf(stderr, "--input requires a %zu-bit string or two distinct strings joined by +\n",
                circuit->qubits);
        return ERROR;
    }

    size_t length = (size_t)1 << circuit->qubits;
    size_t start = 0;
    size_t count = length < TRACE_AMPLITUDES ? length : TRACE_AMPLITUDES;
    if (show != NULL) {
        if (!parse_basis(&show, circuit->qubits, &start) || *show != '\0') {
            fprintf(stderr, "--show requires one %zu-bit string\n", circuit->qubits);
            return ERROR;
        }
        count = 1;
    } else if (count < length) {
        printf("Showing the first %zu of %zu amplitudes. Use --show to select one.\n", count, length);
    }

    Complex *state = malloc(length * sizeof(*state));
    if (state == NULL) {
        fputs("Could not allocate the state vector\n", stderr);
        return ERROR;
    }
    prepare_state(state, length, first, second);
    puts("Initial state");
    print_amplitudes(state, circuit->qubits, start, count);
    trace_gates(circuit, false, 0, state, start, count);
    if (reference != NULL && reference->gate_count > 0) {
        puts("Inverse reference circuit");
        trace_gates(reference, true, circuit->gate_count, state, start, count);
    }
    free(state);
    return EQUIVALENT;
}

static int run_trace(int argc, char **argv)
{
    const char *input = NULL;
    const char *show = NULL;
    const char *reference_path = NULL;
    for (int i = 3; i + 1 < argc; i += 2) {
        if (strcmp(argv[i], "--input") == 0 && input == NULL) {
            input = argv[i + 1];
        } else if (strcmp(argv[i], "--show") == 0 && show == NULL) {
            show = argv[i + 1];
        } else if (strcmp(argv[i], "--uncompute") == 0 && reference_path == NULL) {
            reference_path = argv[i + 1];
        } else {
            fputs("Expected --input, --show or --uncompute, each at most once\n", stderr);
            return ERROR;
        }
    }
    if ((argc - 3) % 2 != 0) {
        fputs("Trace options need a value\n", stderr);
        return ERROR;
    }
    Circuit circuit;
    if (!load_circuit(argv[2], &circuit)) {
        return ERROR;
    }
    Circuit reference = {0};
    int status;
    if (reference_path == NULL) {
        status = trace(&circuit, NULL, input, show);
    } else if (!load_circuit(reference_path, &reference)) {
        status = ERROR;
    } else if (reference.qubits != circuit.qubits) {
        fputs("Both circuits must have the same qubit count\n", stderr);
        status = ERROR;
    } else {
        status = trace(&circuit, &reference, input, show);
    }
    free(reference.gates);
    free(circuit.gates);
    return status;
}

static void print_verification(const Verification *result, size_t qubits, bool json)
{
    char basis[MAX_VERIFY_QUBITS + 1];
    char zero[MAX_VERIFY_QUBITS + 1];
    char input[2 * MAX_VERIFY_QUBITS + 2];
    format_basis(basis, result->failing_basis, qubits);
    format_basis(zero, 0, qubits);
    if (result->use_superposition) {
        snprintf(input, sizeof(input), "%s+%s", zero, basis);
    } else {
        snprintf(input, sizeof(input), "%s", basis);
    }

    const char *status = result->equivalent ? "equivalent" : "different";
    if (json) {
        printf("{\"status\":\"%s\",\"qubits\":%zu,\"tolerance\":%.9g,\"column_error\":%.9g",
               status, qubits, tolerance, result->column_error);
        if (!result->equivalent) {
            printf(",\"failing_basis\":\"%s\",\"trace_input\":\"%s\",\"witness_error\":%.9g",
                   basis, input, result->witness_error);
        }
        puts("}");
    } else {
        printf("%s (column error %.9g, tolerance %.9g)\n", status, result->column_error, tolerance);
        if (!result->equivalent) {
            printf("First failing basis: |%s>\nTrace either circuit with --input %s\n"
                   "Output distance for that input after phase alignment: %.9g\n",
                   basis, input, result->witness_error);
        }
    }
}

static int run_verify(const char *left_path, const char *right_path, bool json)
{
    Circuit left;
    Circuit right;
    if (!load_circuit(left_path, &left)) {
        return ERROR;
    }
    if (!load_circuit(right_path, &right)) {
        free(left.gates);
        return ERROR;
    }

    Verification result;
    int status = ERROR;
    if (left.qubits != right.qubits) {
        fputs("Both circuits must have the same qubit count\n", stderr);
    } else if (left.qubits > MAX_VERIFY_QUBITS) {
        fprintf(stderr, "Full verification is limited to %d qubits\n", MAX_VERIFY_QUBITS);
    } else if (!verify_circuits(&left, &right, tolerance, &result)) {
        fputs("Could not initialize circuit verification\n", stderr);
    } else {
        print_verification(&result, left.qubits, json);
        status = result.equivalent ? EQUIVALENT : DIFFERENT;
    }
    free(right.gates);
    free(left.gates);
    return status;
}

static void usage(FILE *stream)
{
    fputs("Usage:\n  kettrace demo\n"
          "  kettrace trace CIRCUIT.qasm [--input BITS[+BITS]] [--show BITS] [--uncompute REFERENCE.qasm]\n"
          "  kettrace verify LEFT.qasm RIGHT.qasm [--json]\n", stream);
}

int main(int argc, char **argv)
{
    if (argc == 2 && strcmp(argv[1], "demo") == 0) {
        demo();
        return EQUIVALENT;
    }
    if (argc == 2 && strcmp(argv[1], "--help") == 0) {
        usage(stdout);
        return EQUIVALENT;
    }
    if (argc >= 3 && strcmp(argv[1], "trace") == 0) {
        return run_trace(argc, argv);
    }
    if ((argc == 4 || (argc == 5 && strcmp(argv[4], "--json") == 0)) &&
        strcmp(argv[1], "verify") == 0) {
        return run_verify(argv[2], argv[3], argc == 5);
    }
    usage(stderr);
    return ERROR;
}
