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
  // Konstruktor
  Tensor(const std::vector<size_t>& shape);
  // Destruktor.
  ~Tensor(){ std::cout << "Tensor free." << std::endl;}

  // getter
  size_t rank() const { return _shape.size(); }
  const std::vector<size_t>& shape()  const { return _shape; }
  const std::vector<size_t>& strides() const {return _strides;}

  // setter 
  void set(const std::vector<size_t>& idx, type value);
  // Flache Ausgabe aller Elemente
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
    // Beispiel: Setze einige Werte
    t.set({0,0}, 1);
    t.set({0,1}, 2);
    t.set({1,2}, 5);
    t.print();
}


// ---------------------------------------------------------------
/* Methoden Implementierungen.*/
// ---------------------------------------------------------------
template<typename type>
Tensor<type>::Tensor(const std::vector<size_t>& shape)
  : _shape(shape){
    size_t rank = _shape.size(); // rank = shape.size(), shape per Def std::vector.
    // Calculating now Strides and offset.
    _strides.resize(rank); // strides auf die selbe dim wie rank bringen. 
    _strides[rank-1] = 1;
    for (int k = int(rank) - 2; k >= 0; --k) {
      _strides[k] = _strides[k+1] * _shape[k+1];
    } 

    // Gesamtzahl der Elemente; Produkte aller shapes.
    size_t total = 1;
    for (size_t i=0; i<_shape.size(); ++i){
      assert(_shape[i]>0 && "Dimension muss > 0 sein. ");
      total *= _shape[i];
    }
    _data.resize(total); 
    std::cout << "Tensor mit Form [";
    for (size_t i=0; i<rank; ++i){
      std::cout << _shape[i];
      if (i+1 < rank) std::cout << "x";
    }
    std::cout << "] "     // Shape-Klammer schließen
          << "und insgesamt " 
          << total   // Gesamtzahl der Elemente
          << " Elemente angelegt.\n";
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