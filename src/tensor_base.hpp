#pragma once
#include <vector>
#include <complex>
#include <memory>
#include <numeric>
#include <map>

// Abstract base class for all tensor types.
// This defines the essential interface for tensor-like objects.
template <typename T>
class TensorBase {
public:
    virtual ~TensorBase() = default;

    virtual size_t get_element_count() const = 0;

    virtual std::complex<double> get_amplitude(size_t index) const = 0;

    virtual void set_amplitude(size_t index, std::complex<double> value) = 0;

    virtual std::map<size_t, std::complex<double>> get_non_zero_elements() const = 0;

    virtual void update_state(const std::map<size_t, std::complex<double>>& new_state) = 0;

protected:
    TensorBase(size_t element_count) : _element_count(element_count) {}
    size_t _element_count;
};
