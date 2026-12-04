#include <iostream>
#include <vector>
#include <cstddef>
#include <cassert>

// rank = shape.size()
template<typename type>
class Tensor{
  private:
  std::vector<size_t> _shape;     // shape = (d0, d1)
  std::vector<size_t> _strides;   
  std::vector<type> _data;      
  public:
  // Constructor
  Tensor(const std::vector<size_t>& shape);
  // Destructor
  ~Tensor(){ std::cout << "Tensor free." << std::endl;}

  // getter
  size_t rank() const { return _shape.size(); }
  const std::vector<size_t>& shape()  const { return _shape; }
  const std::vector<size_t>& strides() const {return _strides;}

  // setter 
  void set(const std::vector<size_t>& idx, type value);
  // Print all elements in storage order.
  void print() const;
};

template<typename type>
void Tensor<type>::set(const std::vector<size_t>& idx, type value) {
    assert(idx.size() == rank());
    size_t offset = 0;
    for (size_t k = 0; k < rank(); ++k) {
        assert(idx[k] < _shape[k]);
        offset += idx[k] * _strides[k];
    }
    _data[offset] = value;
}




int main(void){
  Tensor<int> t({3,3});
    // Set three entries in the example tensor.
    t.set({0,0}, 1);
    t.set({0,1}, 2);
    t.set({1,2}, 5);
    t.print();
}


// ---------------------------------------------------------------
/* Method definitions.*/
// ---------------------------------------------------------------
template<typename type>
Tensor<type>::Tensor(const std::vector<size_t>& shape)
  : _shape(shape){
    size_t rank = _shape.size(); // The rank is the number of axes.
    // Compute row-major strides.
    _strides.resize(rank); // One stride per axis.
    _strides[rank-1] = 1;
    for (int k = int(rank) - 2; k >= 0; --k) {
      _strides[k] = _strides[k+1] * _shape[k+1];
    } 

    // The product of the axis lengths gives the element count.
    size_t total = 1;
    for (size_t i=0; i<_shape.size(); ++i){
      assert(_shape[i]>0 && "Axis length must be positive.");
      total *= _shape[i];
    }
    _data.resize(total); 
    std::cout << "Created tensor with shape [";
    for (size_t i=0; i<rank; ++i){
      std::cout << _shape[i];
      if (i+1 < rank) std::cout << "x";
    }
    std::cout << "] "     // Close the shape brackets.
          << "and a total of "
          << total   // Number of elements
          << " elements.\n";
}

//----------------------------------------------------------------

template<typename type>
void Tensor<type>::print() const {
  std::cout << "Data: [";
  for (std::size_t i = 0; i < _data.size(); ++i) {
      std::cout << _data[i] << (i+1<_data.size() ? ", " : "");
  }
  std::cout << "]\n";
}