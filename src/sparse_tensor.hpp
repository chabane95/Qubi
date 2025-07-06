#pragma once

#include "tensor_base.hpp"
#include <vector>
#include <map>
#include <cmath> // For std::abs

// Concrete implementation for a sparse tensor using a map for storage.
template<typename T>
class SparseTensor : public TensorBase<T> {
public:

    // Constructor initializes a tensor with a given element count.
    SparseTensor(size_t element_count) : TensorBase<T>(element_count) {}

    // --- Overridden functions from TensorBase ---
    size_t get_element_count() const override {
        return this->_element_count;
    }

    std::complex<double> get_amplitude(size_t index) const override {
        auto it = _data.find(index);
        if (it != _data.end()) {
            return it->second;
        }
        return T(0.0);
    }

    void set_amplitude(size_t index, std::complex<double> value) override {
        if (std::abs(value.real()) > 1e-12 || std::abs(value.imag()) > 1e-12) {
            _data[index] = value;
        } else {
            _data.erase(index);
        }
    }

    std::map<size_t, std::complex<double>> get_non_zero_elements() const override {
        return _data;
    }

    void update_state(const std::map<size_t, std::complex<double>>& new_state) override {
        _data.clear();
        for (const auto& pair : new_state) {
            // Ensure we only store non-zero elements, consistent with set_amplitude
            if (std::abs(pair.second.real()) > 1e-12 || std::abs(pair.second.imag()) > 1e-12) {
                _data[pair.first] = pair.second;
            }
        }
    }

private:
    std::map<size_t, T> _data; // Sparse data storage
};
