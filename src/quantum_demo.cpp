#include <iostream>
#include "quantum_tensors.hpp"

// Demonstration of Toffoli gate and Measurement
void run_swap_demo() {
    std::cout << "\n===== Running SWAP Gate Demo =====" << std::endl;
    QuantumRegister q_reg(2, QuantumRegister::SPARSE);
    
    // Create the state |01> by applying a Pauli-X gate to qubit 1.
    // Note: Our qubit indexing is big-endian, so |01> is index 1.
    std::cout << "Preparing initial state |01⟩..." << std::endl;
    q_reg.apply_1q_gate(Gates::X(), 1);

    std::cout << "Initial state |ψ⟩ = ";
    q_reg.print_state();

    std::cout << "\nApplying SWAP(0, 1)..." << std::endl;
    q_reg.apply_swap(0, 1);
    std::cout << "State after SWAP (expected |10⟩): ";
    q_reg.print_state();
    std::cout << "----------------------------------------" << std::endl;
}

void run_cz_demo() {
    std::cout << "\n===== Running CZ Gate Demo =====" << std::endl;
    QuantumRegister q_reg(2, QuantumRegister::SPARSE);
    std::cout << "Initial state |++⟩:" << std::endl;
    q_reg.apply_1q_gate(Gates::H(), 0);
    q_reg.apply_1q_gate(Gates::H(), 1);
    q_reg.print_state();

    std::cout << "\nApplying CZ(0, 1)..." << std::endl;
    q_reg.apply_cz(0, 1);
    std::cout << "State after CZ: ";
    q_reg.print_state();
    std::cout << "----------------------------------------" << std::endl;
}

int main() {
    try {
        run_swap_demo();
        run_cz_demo();
        std::cout << "\nGate demonstration complete." << std::endl;
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }
    return 0;
}
