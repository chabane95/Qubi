#pragma once
#include <iostream>
#include <complex>
#include <vector>
#include <stdexcept>
#include <cmath>
#include <iomanip>
#include <string>
#include <numeric>
#include <memory>
#include <algorithm>
#include <random>
#include <map>
#include <set>
#include "dense_tensor.hpp"
#include "sparse_tensor.hpp"

// --- Helper for printing state ---
namespace detail {
    inline std::string to_binary_string(size_t n, size_t num_qubits) {
        if (num_qubits == 0) return "";
        std::string binary(num_qubits, '0');
        for (size_t i = 0; i < num_qubits; ++i) {
            if ((n >> (num_qubits - 1 - i)) & 1) {
                binary[i] = '1';
            }
        }
        return binary;
    }
}

// --- Main Quantum Register Class ---
class QuantumRegister {
public:
    using complex = std::complex<double>;

    enum TensorType { DENSE, SPARSE };

    QuantumRegister(size_t num_qubits, TensorType type = DENSE) : _num_qubits(num_qubits) {
        if (num_qubits == 0) throw std::invalid_argument("Number of qubits must be greater than 0.");
        const size_t state_size = (size_t)1 << num_qubits;
        if (type == DENSE) {
            _state_vector = std::make_unique<DenseTensor<complex>>(state_size);
        } else {
            _state_vector = std::make_unique<SparseTensor<complex>>(state_size);
        }
        _state_vector->set_amplitude(0, 1.0); // Initialize to |0...0>
    }

    void apply_1q_gate(const DenseTensor<complex>& gate, size_t target_qubit) {
        if (target_qubit >= _num_qubits) throw std::out_of_range("Target qubit index out of range.");
        
        const size_t bit_pos = _num_qubits - 1 - target_qubit;
        const size_t target_mask = (size_t)1 << bit_pos;
        const auto& g = gate.get_data();

        std::map<size_t, complex> new_state;
        std::set<size_t> processed_indices;

        for (const auto& [idx, amp] : _state_vector->get_non_zero_elements()) {
            if (processed_indices.count(idx)) continue;

            size_t partner_idx = idx ^ target_mask;
            complex amp0, amp1;
            size_t i0, i1;

            if ((idx & target_mask) == 0) { // idx is the '0' state of the pair
                i0 = idx; i1 = partner_idx;
                amp0 = amp;
                amp1 = _state_vector->get_amplitude(partner_idx);
            } else { // idx is the '1' state of the pair
                i0 = partner_idx; i1 = idx;
                amp0 = _state_vector->get_amplitude(partner_idx);
                amp1 = amp;
            }

            complex new_amp0 = g[0] * amp0 + g[1] * amp1;
            complex new_amp1 = g[2] * amp0 + g[3] * amp1;

            if (std::abs(new_amp0.real()) > 1e-12 || std::abs(new_amp0.imag()) > 1e-12) new_state[i0] = new_amp0;
            if (std::abs(new_amp1.real()) > 1e-12 || std::abs(new_amp1.imag()) > 1e-12) new_state[i1] = new_amp1;

            processed_indices.insert(i0);
            processed_indices.insert(i1);
        }
        _state_vector->update_state(new_state);
    }

    void apply_cnot(size_t control_qubit, size_t target_qubit) {
        if (control_qubit >= _num_qubits || target_qubit >= _num_qubits) throw std::out_of_range("Qubit index out of range.");
        if (control_qubit == target_qubit) throw std::invalid_argument("Control and target qubits must be unique.");

        const size_t control_bit_pos = _num_qubits - 1 - control_qubit;
        const size_t target_bit_pos = _num_qubits - 1 - target_qubit;
        const size_t control_mask = (size_t)1 << control_bit_pos;
        const size_t target_mask = (size_t)1 << target_bit_pos;

        std::map<size_t, complex> new_state;
        for (const auto& [i, amp] : _state_vector->get_non_zero_elements()) {
            if ((i & control_mask) != 0) {
                new_state[i ^ target_mask] = amp;
            } else {
                new_state[i] = amp;
            }
        }
        _state_vector->update_state(new_state);
    }

    void apply_toffoli(size_t c1, size_t c2, size_t t) {
        if (c1 >= _num_qubits || c2 >= _num_qubits || t >= _num_qubits) throw std::out_of_range("Qubit index out of range.");
        if (c1 == t || c2 == t || c1 == c2) throw std::invalid_argument("Control and target qubits must be unique.");

        const size_t c1_mask = (size_t)1 << (_num_qubits - 1 - c1);
        const size_t c2_mask = (size_t)1 << (_num_qubits - 1 - c2);
        const size_t t_mask = (size_t)1 << (_num_qubits - 1 - t);

        std::map<size_t, complex> new_state;
        for (const auto& [i, amp] : _state_vector->get_non_zero_elements()) {
            if ((i & c1_mask) && (i & c2_mask)) {
                new_state[i ^ t_mask] = amp;
            } else {
                new_state[i] = amp;
            }
        }
        _state_vector->update_state(new_state);
    }

    void apply_swap(size_t q1, size_t q2) {
        if (q1 >= _num_qubits || q2 >= _num_qubits) throw std::out_of_range("Qubit index out of range.");
        if (q1 == q2) return; // SWAP on the same qubit does nothing

        const size_t q1_mask = (size_t)1 << (_num_qubits - 1 - q1);
        const size_t q2_mask = (size_t)1 << (_num_qubits - 1 - q2);

        std::map<size_t, complex> new_state;
        std::set<size_t> processed_indices;

        for (const auto& [i, amp] : _state_vector->get_non_zero_elements()) {
            if (processed_indices.count(i)) continue;

            bool q1_bit = (i & q1_mask) != 0;
            bool q2_bit = (i & q2_mask) != 0;

            if (q1_bit != q2_bit) {
                size_t partner_idx = i ^ q1_mask ^ q2_mask;
                complex partner_amp = _state_vector->get_amplitude(partner_idx);
                
                new_state[i] = partner_amp;
                new_state[partner_idx] = amp;

                processed_indices.insert(i);
                processed_indices.insert(partner_idx);
            } else {
                new_state[i] = amp;
                processed_indices.insert(i);
            }
        }
        _state_vector->update_state(new_state);
    }

    void apply_cz(size_t control_qubit, size_t target_qubit) {
        if (control_qubit >= _num_qubits || target_qubit >= _num_qubits) throw std::out_of_range("Qubit index out of range.");
        if (control_qubit == target_qubit) throw std::invalid_argument("Control and target qubits must be unique.");

        const size_t control_mask = (size_t)1 << (_num_qubits - 1 - control_qubit);
        const size_t target_mask = (size_t)1 << (_num_qubits - 1 - target_qubit);
        const size_t condition_mask = control_mask | target_mask;
        
        std::map<size_t, complex> new_state;
        for (const auto& [i, amp] : _state_vector->get_non_zero_elements()) {
            if ((i & condition_mask) == condition_mask) {
                new_state[i] = -amp;
            } else {
                new_state[i] = amp;
            }
        }
        _state_vector->update_state(new_state);
    }

    size_t measure(size_t target_qubit) {
        if (target_qubit >= _num_qubits) throw std::out_of_range("Target qubit index out of range.");

        const size_t bit_pos = _num_qubits - 1 - target_qubit;
        const size_t target_mask = (size_t)1 << bit_pos;

        double prob_one = 0.0;
        for (const auto& [i, amp] : _state_vector->get_non_zero_elements()) {
            if ((i & target_mask) != 0) {
                prob_one += std::norm(amp);
            }
        }

        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<> dis(0.0, 1.0);
        size_t outcome = (dis(gen) < prob_one) ? 1 : 0;

        double norm_factor = (outcome == 1) ? prob_one : (1.0 - prob_one);
        if (norm_factor > 1e-12) norm_factor = std::sqrt(norm_factor); else norm_factor = 1.0;

        std::map<size_t, complex> new_state;
        for (const auto& [i, amp] : _state_vector->get_non_zero_elements()) {
            bool is_outcome_state = ((i & target_mask) != 0) == (outcome == 1);
            if (is_outcome_state) {
                new_state[i] = amp / norm_factor;
            }
        }
        _state_vector->update_state(new_state);
        return outcome;
    }

    // Method for testing and debugging to inspect the internal state.
    std::map<size_t, complex> get_non_zero_elements() const {
        return _state_vector->get_non_zero_elements();
    }

    void print_state(double tolerance = 1e-10) const {
        std::cout << std::fixed << std::setprecision(3);
        bool first_term = true;
        auto non_zero_elements = _state_vector->get_non_zero_elements();
        if (non_zero_elements.empty()) {
            std::cout << "(0.000,0.000)|...⟩" << std::endl;
            return;
        }
        for (const auto& [i, amp] : non_zero_elements) {
            if (std::abs(amp.real()) > tolerance || std::abs(amp.imag()) > tolerance) {
                if (!first_term) std::cout << " + ";
                std::cout << amp << "|" << detail::to_binary_string(i, _num_qubits) << "⟩";
                first_term = false;
            }
        }
        std::cout << std::endl;
    }

private:
    size_t _num_qubits;
    std::unique_ptr<TensorBase<complex>> _state_vector;
};

// --- Gate Factory ---
namespace Gates {
    using complex = std::complex<double>;

    // Gate factory functions now return DenseTensor with a dense representation
    inline DenseTensor<complex> H() {
        DenseTensor<complex> h(4);
        double val = 1.0 / std::sqrt(2.0);
        h.set_amplitude(0, val); h.set_amplitude(1, val);
        h.set_amplitude(2, val); h.set_amplitude(3, -val);
        return h;
    }

    inline DenseTensor<complex> X() {
        DenseTensor<complex> x(4);
        x.set_amplitude(1, 1.0); // g[1] for |0> -> |1>
        x.set_amplitude(2, 1.0); // g[2] for |1> -> |0>
        return x;
    }

    inline DenseTensor<complex> Y() {
        DenseTensor<complex> y(4);
        y.set_amplitude(1, complex(0, -1));
        y.set_amplitude(2, complex(0, 1));
        return y;
    }

    inline DenseTensor<complex> Z() {
        DenseTensor<complex> z(4);
        z.set_amplitude(0, 1.0);
        z.set_amplitude(3, -1.0);
        return z;
    }

    inline DenseTensor<complex> S() {
        DenseTensor<complex> s(4);
        s.set_amplitude(0, 1.0);
        s.set_amplitude(3, complex(0, 1));
        return s;
    }

    inline DenseTensor<complex> T() {
        DenseTensor<complex> t(4);
        t.set_amplitude(0, 1.0);
        t.set_amplitude(3, {1.0 / std::sqrt(2.0), 1.0 / std::sqrt(2.0)});
        return t;
    }
}
