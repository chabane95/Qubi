#include "kettrace.h"

#include <ctype.h>
#include <errno.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { STATEMENT_SIZE = 512, NAME_SIZE = 64 };

static void skip_space(const char **cursor)
{
    while (isspace((unsigned char)**cursor)) {
        ++*cursor;
    }
}

static bool literal(const char **cursor, const char *expected)
{
    skip_space(cursor);
    size_t length = strlen(expected);
    if (strncmp(*cursor, expected, length) != 0) {
        return false;
    }
    *cursor += length;
    return true;
}

static bool at_end(const char **cursor)
{
    skip_space(cursor);
    return **cursor == '\0';
}

static bool identifier(const char **cursor, char name[NAME_SIZE])
{
    skip_space(cursor);
    const char *start = *cursor;
    if (!isalpha((unsigned char)*start) && *start != '_') {
        return false;
    }
    do {
        ++*cursor;
    } while (isalnum((unsigned char)**cursor) || **cursor == '_');
    size_t length = (size_t)(*cursor - start);
    if (length >= NAME_SIZE) {
        return false;
    }
    memcpy(name, start, length);
    name[length] = '\0';
    return true;
}

static bool index_in_brackets(const char **cursor, size_t *index)
{
    if (!literal(cursor, "[")) {
        return false;
    }
    skip_space(cursor);
    if (!isdigit((unsigned char)**cursor)) {
        return false;
    }
    char *end;
    unsigned long value = strtoul(*cursor, &end, 10);
    *cursor = end;
    if (value > MAX_QUBITS || !literal(cursor, "]")) {
        return false;
    }
    *index = (size_t)value;
    return true;
}

static bool angle_factor(const char **cursor, double *value)
{
    double sign = 1.0;
    if (literal(cursor, "-")) {
        sign = -1.0;
    } else {
        literal(cursor, "+");
    }
    if (literal(cursor, "pi")) {
        *value = sign * 3.14159265358979323846;
        return true;
    }
    if (!isdigit((unsigned char)**cursor) && **cursor != '.') {
        return false;
    }
    char *end;
    errno = 0;
    double number = strtod(*cursor, &end);
    if (end == *cursor || errno == ERANGE || !isfinite(number)) {
        return false;
    }
    *cursor = end;
    *value = sign * number;
    return true;
}

static bool angle_argument(const char **cursor, double *value)
{
    if (!literal(cursor, "(") || !angle_factor(cursor, value)) {
        return false;
    }
    skip_space(cursor);
    while (**cursor == '*' || **cursor == '/') {
        char operation = **cursor;
        ++(*cursor);
        double factor;
        if (!angle_factor(cursor, &factor) || (operation == '/' && factor == 0.0)) {
            return false;
        }
        *value = operation == '*' ? *value * factor : *value / factor;
        if (!isfinite(*value)) {
            return false;
        }
        skip_space(cursor);
    }
    return literal(cursor, ")");
}

static bool qubit_argument(const char **cursor, const char *register_name, size_t qubits,
                           size_t *index)
{
    char name[NAME_SIZE];
    return identifier(cursor, name) && strcmp(name, register_name) == 0 &&
           index_in_brackets(cursor, index) && *index < qubits;
}

static bool parse_gate(const char *cursor, Gate *gate, const char *name,
                       const char *register_name, size_t qubits)
{
    for (GateKind kind = H; kind <= SWAP; ++kind) {
        if (strcmp(name, gate_name(kind)) != 0 && !(kind == CP && strcmp(name, "cu1") == 0)) {
            continue;
        }
        gate->kind = kind;
        if ((kind == RZ || kind == CP) && !angle_argument(&cursor, &gate->angle)) {
            return false;
        }
        if (!qubit_argument(&cursor, register_name, qubits, &gate->first)) {
            return false;
        }
        if (kind == CX || kind == CP || kind == SWAP) {
            if (!literal(&cursor, ",") ||
                !qubit_argument(&cursor, register_name, qubits, &gate->second) ||
                gate->first == gate->second) {
                return false;
            }
        }
        return at_end(&cursor);
    }
    return false;
}

static int read_statement(FILE *file, char statement[STATEMENT_SIZE],
                          size_t *line, size_t *start_line)
{
    // Eine Anweisung endet am Semikolon und kann über mehrere Zeilen gehen.
    // Für die Fehlermeldung merken wir uns ihre erste Zeile.
    size_t length = 0;
    int character;
    while ((character = fgetc(file)) != EOF) {
        if (character == '/') {
            int next = fgetc(file);
            if (next == '/') {
                while ((character = fgetc(file)) != EOF && character != '\n') {
                }
                if (character == EOF) {
                    break;
                }
            } else if (next != EOF) {
                ungetc(next, file);
            }
        }
        if (length == 0) {
            *start_line = *line;
        }
        if (character == '\n') {
            ++*line;
        }
        if (length == 0 && isspace(character)) {
            continue;
        }
        if (character == ';') {
            statement[length] = '\0';
            return 1;
        }
        if (character == '\0' || length == STATEMENT_SIZE - 1) {
            return -1;
        }
        statement[length++] = (char)character;
    }
    return length == 0 && !ferror(file) ? 0 : -1;
}

static bool append_gate(Circuit *circuit, size_t *capacity, Gate gate)
{
    if (*capacity == circuit->gate_count) {
        if (*capacity > SIZE_MAX / 2 / sizeof(*circuit->gates)) {
            return false;
        }
        size_t next_capacity = *capacity == 0 ? 16 : *capacity * 2;
        Gate *next = realloc(circuit->gates, next_capacity * sizeof(*next));
        if (next == NULL) {
            return false;
        }
        circuit->gates = next;
        *capacity = next_capacity;
    }
    circuit->gates[circuit->gate_count++] = gate;
    return true;
}

bool load_qasm(const char *path, Circuit *circuit, char error[QASM_ERROR_SIZE])
{
    FILE *file = fopen(path, "r");
    if (file == NULL) {
        snprintf(error, QASM_ERROR_SIZE, "could not open file");
        return false;
    }

    Circuit parsed = {0};
    size_t capacity = 0;
    char register_name[NAME_SIZE];
    char statement[STATEMENT_SIZE];
    size_t line = 1;
    size_t start_line = 1;
    const char *problem = NULL;
    bool got_header = false;
    bool got_include = false;
    int status;

    while ((status = read_statement(file, statement, &line, &start_line)) > 0) {
        const char *cursor = statement;
        char name[NAME_SIZE];
        Gate gate = {0};
        if (!identifier(&cursor, name)) {
            problem = "expected a declaration or gate name";
        } else if (!got_header) {
            got_header = strcmp(name, "OPENQASM") == 0 &&
                literal(&cursor, "2.0") && at_end(&cursor);
            if (!got_header) {
                problem = "expected OPENQASM 2.0 header";
            }
        } else if (strcmp(name, "include") == 0) {
            if (got_include || parsed.qubits != 0 ||
                !literal(&cursor, "\"qelib1.inc\"") || !at_end(&cursor)) {
                problem = "only one include of qelib1.inc before qreg is supported";
            }
            got_include = true;
        } else if (strcmp(name, "qreg") == 0) {
            if (parsed.qubits != 0 || !identifier(&cursor, register_name) ||
                !index_in_brackets(&cursor, &parsed.qubits) || parsed.qubits == 0 ||
                !at_end(&cursor)) {
                problem = "expected one qreg with 1 to 20 qubits";
            }
        } else if (parsed.qubits == 0) {
            problem = "declare a qreg before applying gates";
        } else if (!parse_gate(cursor, &gate, name, register_name, parsed.qubits)) {
            snprintf(error, QASM_ERROR_SIZE, "line %zu: unsupported statement or invalid gate: %s",
                     start_line, name);
            break;
        } else if (!append_gate(&parsed, &capacity, gate)) {
            problem = "could not allocate circuit storage";
        }
        if (problem != NULL) {
            break;
        }
    }
    fclose(file);

    if (status == 0 && got_header && parsed.qubits != 0) {
        *circuit = parsed;
        return true;
    }
    free(parsed.gates);
    if (status == -1) {
        problem = "incomplete statement, invalid input or statement too long";
    } else if (status == 0) {
        problem = "missing OPENQASM 2.0 header or qreg";
    }
    if (problem != NULL) {
        snprintf(error, QASM_ERROR_SIZE, "line %zu: %s", start_line, problem);
    }
    return false;
}
