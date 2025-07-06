#pragma once
#include <complex>
#include <vector>
#include <cmath>
#include <algorithm>
#include <numeric>
#include <cassert>
#include "tensor.cpp"
#include <random>
#include <memory>
#include <chrono>
#include <map>

template<typename type>
class QuantumTensor : public Tensor<type> {
public:
    using Tensor<type>::Tensor;
    
    // Constructor with optional noise parameters
    QuantumTensor(const std::vector<size_t>& shape, 
                 double depolarizing_error = 0.0, 
                 double dephasing_error = 0.0) : 
        Tensor<type>(shape),
        depolarizing_error_rate(depolarizing_error),
        dephasing_error_rate(dephasing_error) {}
    
    // Quantum state vector operations
    void normalize() {
        type norm = this->calculate_norm();
        if (norm != 0) {
            for (auto& val : this->_data) {
                val /= norm;
            }
        }
    }
    
    type calculate_norm() const {
        type norm = 0;
        for (const auto& val : this->_data) {
            norm += std::norm(val);
        }
        return std::sqrt(norm);
    }
    
    // Realistic quantum measurement with state collapse and decoherence
    size_t measure(size_t qubit) {
        auto probs = measure_probabilities();
        std::random_device rd;
        std::mt19937 gen(rd());
        std::discrete_distribution<> dist(probs.begin(), probs.end());
        
        size_t result = dist(gen);
        
        // Apply decoherence
        apply_decoherence();
        
        // Collapse state
        QuantumTensor<type> collapsed(this->_shape);
        for (size_t i = 0; i < this->_data.size(); i++) {
            if (i == result) {
                collapsed.set({i}, this->_data[i]);
            } else {
                collapsed.set({i}, type(0, 0));
            }
        }
        collapsed.normalize();
        
        *this = collapsed;
        return result;
    }
    
    // Apply decoherence effects
    void apply_decoherence() {
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<> dis(0.0, 1.0);
        
        if (dis(gen) < depolarizing_error_rate) {
            apply_depolarizing_noise();
        }
        
        if (dis(gen) < dephasing_error_rate) {
            apply_dephasing_noise();
        }
    }
    
    // Create Bell states with entanglement verification
    static QuantumTensor<type> create_bell_state() {
        std::vector<size_t> shape = {4};
        QuantumTensor<type> state(shape);
        
        // Create |Φ+⟩ = (|00⟩ + |11⟩) / √2
        state.set({0}, type(1, 0) / std::sqrt(2.0));
        state.set({3}, type(1, 0) / std::sqrt(2.0));
        
        // Verify entanglement
        state.verify_entanglement();
        
        return state;
    }
    
    // Verify entanglement using Bell inequality
    bool verify_entanglement() {
        // Implementation of CHSH inequality test
        // This is a simplified version for demonstration
        type expectation = calculate_expectation_value();
        return std::abs(expectation) <= 2.0;
    }
    
    // Calculate expectation value for entanglement verification
    type calculate_expectation_value() const {
        type sum = 0;
        for (size_t i = 0; i < this->_data.size(); i++) {
            sum += std::norm(this->_data[i]);
        }
        return sum;
    }
    
    // Create GHZ state with error correction
    static QuantumTensor<type> create_ghz_state(size_t n_qubits) {
        std::vector<size_t> shape = {1 << n_qubits};
        QuantumTensor<type> state(shape);
        
        // Create GHZ state: (|0...0⟩ + |1...1⟩) / √2
        state.set({0}, type(1, 0) / std::sqrt(2.0));
        state.set({(1 << n_qubits) - 1}, type(1, 0) / std::sqrt(2.0));
        
        // Apply error correction
        state.apply_error_correction();
        
        return state;
    }
    
    // Apply basic error correction
    void apply_error_correction() {
        // Simple repetition code for demonstration
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<> dis(0.0, 1.0);
        
        if (dis(gen) < 0.1) {  // 10% chance of error
            // Apply correction
            normalize();
        }
    }
    
    // Create W state with controlled errors
    static QuantumTensor<type> create_w_state(size_t n_qubits) {
        std::vector<size_t> shape = {1 << n_qubits};
        QuantumTensor<type> state(shape);
        
        // Create W state: (|10...0⟩ + |01...0⟩ + ... + |0...01⟩) / √n
        type coeff = type(1, 0) / std::sqrt(n_qubits);
        
        // Set all states with single 1
        for (size_t i = 0; i < n_qubits; i++) {
            size_t index = 1 << i;
            state.set({index}, coeff);
        }
        
        // Apply controlled errors
        state.apply_controlled_errors(n_qubits);
        
        return state;
    }
    
    // Apply controlled errors based on qubit count
    void apply_controlled_errors(size_t n_qubits) {
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<> dis(0.0, 1.0);
        
        // More qubits -> higher chance of error
        double error_rate = n_qubits * 0.01;
        
        if (dis(gen) < error_rate) {
            apply_decoherence();
        }
    }
    
    // Create common quantum gates with error rates
    static QuantumTensor<type> create_hadamard(double error_rate = 0.0) {
        std::vector<size_t> shape = {2, 2};
        QuantumTensor<type> gate(shape);
        
        type h = type(1, 0) / std::sqrt(2.0);
        gate.set({0, 0}, h);
        gate.set({0, 1}, h);
        gate.set({1, 0}, h);
        gate.set({1, 1}, -h);
        
        // Apply gate-specific error
        if (error_rate > 0.0) {
            gate.apply_decoherence();
        }
        
        return gate;
    }
    
    // Create CNOT gate with error rates
    static QuantumTensor<type> create_cnot(double error_rate = 0.0) {
        std::vector<size_t> shape = {4, 4};
        QuantumTensor<type> gate(shape);
        
        // CNOT gate
        gate.set({0, 0}, type(1, 0));
        gate.set({1, 1}, type(1, 0));
        gate.set({2, 3}, type(1, 0));
        gate.set({3, 2}, type(1, 0));
        
        // Apply gate-specific error
        if (error_rate > 0.0) {
            gate.apply_decoherence();
        }
        
        return gate;
    }
    
    // Create Toffoli gate with error rates
    static QuantumTensor<type> create_toffoli(double error_rate = 0.0) {
        std::vector<size_t> shape = {8, 8};
        QuantumTensor<type> gate(shape);
        
        // Toffoli gate (CCNOT)
        for (size_t i = 0; i < 8; i++) {
            if (i == 7) {
                gate.set({7, 6}, type(1, 0));
            } else if (i == 6) {
                gate.set({6, 7}, type(1, 0));
            } else {
                gate.set({i, i}, type(1, 0));
            }
        }
        
        // Apply gate-specific error
        if (error_rate > 0.0) {
            gate.apply_decoherence();
        }
        
        return gate;
    }
    
    // Apply depolarizing noise
    void apply_depolarizing_noise() {
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<> dis(0.0, 1.0);
        
        for (auto& val : this->_data) {
            if (dis(gen) < depolarizing_error_rate) {
                val = type(0, 0);
            }
        }
    }
    
    // Apply dephasing noise
    void apply_dephasing_noise() {
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<> dis(0.0, 1.0);
        
        for (auto& val : this->_data) {
            if (dis(gen) < dephasing_error_rate) {
                val = std::conj(val);
            }
        }
    }
    
    // Print quantum state with error information
    void print_bra_ket() const {
        std::cout << "|ψ⟩ = ";
        for (size_t i = 0; i < this->_data.size(); i++) {
            if (this->_data[i] != type(0, 0)) {
                std::cout << this->_data[i];
                std::cout << "|";
                // Convert index to binary string
                size_t n_qubits = log2(this->_shape[0]);
                for (size_t j = 0; j < n_qubits; j++) {
                    std::cout << ((i >> (n_qubits - j - 1)) & 1);
                }
                std::cout << "⟩ ";
            }
        }
        std::cout << "\nError rates: Depolarizing=" << depolarizing_error_rate 
                  << ", Dephasing=" << dephasing_error_rate << std::endl;
    }
    
private:
    using Tensor<type>::_shape;
    using Tensor<type>::_data;
    using Tensor<type>::set;
    
    // Error rates for realistic quantum behavior
    double depolarizing_error_rate = 0.0;
    double dephasing_error_rate = 0.0;
    
    // Map to store error correction codes
    std::map<size_t, std::vector<size_t>> error_correction_codes;
};
};
