#include "unit_test.hpp"
#include "dense_tensor.hpp"
#include "sparse_tensor.hpp"

using namespace UnitTest;
using complex = std::complex<double>;

TEST_CASE(DenseTensor_Initialization) {
    DenseTensor<complex> tensor(8);
    ASSERT_TRUE(tensor.get_element_count() == 8);
    for (size_t i = 0; i < 8; ++i) {
        ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(i), complex(0.0, 0.0), 1e-9);
    }
}

TEST_CASE(DenseTensor_SetAndGet) {
    DenseTensor<complex> tensor(4);
    tensor.set_amplitude(2, complex(0.5, -0.5));
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(2), complex(0.5, -0.5), 1e-9);
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(0), complex(0.0, 0.0), 1e-9);
}

TEST_CASE(DenseTensor_UpdateState) {
    DenseTensor<complex> tensor(4);
    std::map<size_t, complex> new_state = {{1, complex(1.0, 0.0)}, {3, complex(0.0, 1.0)}};
    tensor.update_state(new_state);
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(1), complex(1.0, 0.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(3), complex(0.0, 1.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(0), complex(0.0, 0.0), 1e-9);
}

TEST_CASE(DenseTensor_GetNonZero) {
    DenseTensor<complex> tensor(4);
    tensor.set_amplitude(1, complex(1.0, 0.0));
    tensor.set_amplitude(3, complex(0.0, 1.0));
    auto non_zero = tensor.get_non_zero_elements();
    ASSERT_TRUE(non_zero.size() == 2);
    ASSERT_TRUE(non_zero.count(1));
    ASSERT_TRUE(non_zero.count(3));
}

TEST_CASE(SparseTensor_Initialization) {
    SparseTensor<complex> tensor(16);
    ASSERT_TRUE(tensor.get_element_count() == 16);
    ASSERT_TRUE(tensor.get_non_zero_elements().empty());
}

TEST_CASE(SparseTensor_SetAndGet) {
    SparseTensor<complex> tensor(8);
    tensor.set_amplitude(5, complex(-1.0, 0.0));
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(5), complex(-1.0, 0.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(1), complex(0.0, 0.0), 1e-9);
    ASSERT_TRUE(tensor.get_non_zero_elements().size() == 1);
}

TEST_CASE(SparseTensor_UpdateState) {
    SparseTensor<complex> tensor(8);
    std::map<size_t, complex> new_state = {{2, complex(1.0, 0.0)}, {6, complex(0.0, 1.0)}};
    tensor.update_state(new_state);
    auto non_zero = tensor.get_non_zero_elements();
    ASSERT_TRUE(non_zero.size() == 2);
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(2), complex(1.0, 0.0), 1e-9);
    ASSERT_COMPLEX_EQUAL(tensor.get_amplitude(6), complex(0.0, 1.0), 1e-9);
}

TEST_CASE(SparseTensor_ZeroingOut) {
    SparseTensor<complex> tensor(4);
    tensor.set_amplitude(1, complex(1.0, 0.0));
    tensor.set_amplitude(1, complex(0.0, 0.0)); // Should remove the element
    ASSERT_TRUE(tensor.get_non_zero_elements().empty());
}
