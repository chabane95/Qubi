#include "unit_test.hpp"
#include "quantum_tensors.hpp"

using namespace UnitTest;
using complex = std::complex<double>;



TEST_CASE(HadamardGate) {
    QuantumRegister q_reg(1, QuantumRegister::SPARSE);
    q_reg.apply_1q_gate(Gates::H(), 0);
    auto state = q_reg.get_non_zero_elements();
    ASSERT_TRUE(state.size() == 2);
    double val = 1.0 / std::sqrt(2.0);
    ASSERT_COMPLEX_EQUAL(state[0], complex(val, 0.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(state[1], complex(val, 0.0), 1e-9);
}

TEST_CASE(CNOTGate) {
    QuantumRegister q_reg(2, QuantumRegister::SPARSE);
    q_reg.apply_1q_gate(Gates::H(), 0); // |+0>
    q_reg.apply_cnot(0, 1); // Bell state
    auto state = q_reg.get_non_zero_elements();
    ASSERT_TRUE(state.size() == 2);
    double val = 1.0 / std::sqrt(2.0);
    ASSERT_COMPLEX_EQUAL(state[0b00], complex(val, 0.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(state[0b11], complex(val, 0.0), 1e-9);
}

TEST_CASE(SWAPGate) {
    QuantumRegister q_reg(2, QuantumRegister::SPARSE);
    q_reg.apply_1q_gate(Gates::X(), 1); // |01>
    q_reg.apply_swap(0, 1);
    auto state = q_reg.get_non_zero_elements();
    ASSERT_TRUE(state.size() == 1);
    ASSERT_COMPLEX_EQUAL(state[0b10], complex(1.0, 0.0), 1e-9);
}

TEST_CASE(CZGate) {
    QuantumRegister q_reg(2, QuantumRegister::SPARSE);
    q_reg.apply_1q_gate(Gates::H(), 0);
    q_reg.apply_1q_gate(Gates::H(), 1); // |++>
    q_reg.apply_cz(0, 1);
    auto state = q_reg.get_non_zero_elements();
    ASSERT_TRUE(state.size() == 4);
    double val = 0.5;
    ASSERT_COMPLEX_EQUAL(state[0b00], complex(val, 0.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(state[0b01], complex(val, 0.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(state[0b10], complex(val, 0.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(state[0b11], complex(-val, 0.0), 1e-9);
}
