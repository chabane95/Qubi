#pragma once
#include "tensor_base.hpp"
#include <vector>
#include <numeric> // For std::accumulate
#include <map>

// Concrete implementation for a dense tensor with contiguous storage.
template<typename T>
class DenseTensor : public TensorBase<T> {
public:
    // Constructor initializes a tensor with a given element count.
    DenseTensor(size_t element_count)
        : TensorBase<T>(element_count), _data(element_count, T(0.0)) {}

    // Provides read-only access to the underlying data vector.
    // NOTE: This is primarily for gate matrices, which are small and dense.
    const std::vector<T>& get_data() const {
        return _data;
    }

    // --- Overridden functions from TensorBase ---
    size_t get_element_count() const override {
        return _data.size();
    }

    std::complex<double> get_amplitude(size_t index) const override {
        return _data[index];
    }

    void set_amplitude(size_t index, std::complex<double> value) override {
        _data[index] = value;
    }

    std::map<size_t, std::complex<double>> get_non_zero_elements() const override {
        std::map<size_t, std::complex<double>> non_zero_elements;
        for (size_t i = 0; i < _data.size(); ++i) {
            if (std::abs(_data[i].real()) > 1e-12 || std::abs(_data[i].imag()) > 1e-12) {
                non_zero_elements[i] = _data[i];
            }
        }
        return non_zero_elements;
    }

    void update_state(const std::map<size_t, std::complex<double>>& new_state) override {
        _data.assign(this->_element_count, T(0.0));
        for (const auto& pair : new_state) {
            if (pair.first < this->_element_count) {
                _data[pair.first] = pair.second;
            }
        }
    }

private:
    std::vector<T> _data; // Contiguous data storage
};
