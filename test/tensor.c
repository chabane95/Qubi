#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// A tensor with row-major storage.
/*
In a row-major array, adjacent elements along the last axis occupy consecutive memory locations.

Each stride gives the number of elements to advance in memory when the index on axis k increases by one.
Compute the strides starting from the last axis.
1. The last axis has stride one because its elements are contiguous.
2. For k = n-2 down to zero, strides[k] = strides[k+1] * shape[k+1].

The flat offset for an index tuple is
offset = \sum^{n-1}_{k=0} ik * strides[k]


Example for a 2-by-3 matrix.
- Shape: (d0, d1) = (2,3)
- Rank: n=2
- The last axis has strides[1] = 1
- Rank n=2.
- d0 = 2, d1=3
- strides[2-1] = strides[1] = 1.
Last axis:
strides[1] = 1
First axis (k=0):
strides[0] = strides[1] x d1 = 1 x 3 = 3

--> Strides[3,1]

*/
// shape[k] 

// Tensor with a rank chosen at run time.
typedef struct {
    size_t rank;       // Number of dimensions
    size_t *shape;     // Length of each axis
    size_t *strides;   // Stride along each axis, in elements
    double *data;      // Flat data array
} Tensor;

// Allocate the tensor on the heap so the caller can keep using it after this function returns.
Tensor* tensor_create(size_t rank, const size_t *shape) {
    Tensor *T = malloc(sizeof *T); // Allocate the tensor.
    T->rank = rank; // init rank

    // Keep a copy of the axis lengths.
    T->shape = malloc(rank * sizeof *T->shape);
    for (size_t i = 0; i < rank; ++i)
        T->shape[i] = shape[i];

    // Compute the row-major strides.
    T->strides = malloc(rank * sizeof *T->strides);
    T->strides[rank-1] = 1; // Last axis.
    for (int k = rank - 2; k >= 0; --k) {
        T->strides[k] = T->strides[k+1] * T->shape[k+1];
    }

    // Multiply the axis lengths to find the total number of elements.
    size_t total = 1;
    for (size_t i = 0; i < rank; ++i)
        total *= shape[i];

    // Allocate space for every element.
    T->data = malloc(total * sizeof *T->data);
    return T;
}

// Set one value using an index array of length rank.
// Compute its offset in the flat array.
void tensor_set(Tensor *T, const size_t *idx, double value) {
  size_t offset = 0;
  for (size_t k = 0; k < T->rank; ++k)
      offset += idx[k] * T->strides[k];
  T->data[offset] = value; // Store the value at this offset.
}

// Read one value.
double tensor_get(const Tensor *T, const size_t *idx) {
    size_t offset = 0;
    for (size_t k = 0; k < T->rank; ++k)
        offset += idx[k] * T->strides[k];
    return T->data[offset];
}
void printTensor(const Tensor *T){
    // prod^n-1 _ k=0 shape[k]
    size_t total = 1;
    for (size_t k = 0; k < T->rank; k++){ 
        total *= T->shape[k];
    }
    // Print the elements in storage order.
    printf("T = [");
    for (int i=0; i<total; i++){
        printf("%g, ", T->data[i]);  // %g -> double
    }
    printf("]\n");

    // Print a second view in rows and columns for a matrix.
    if (T->rank==2){
        size_t rows = T->shape[0];
        size_t cols = T->shape[1];
        size_t idx[2];
        printf("\nMatrix Notation:\n");
        printf("T = [\n");
        for(idx[0] = 0; idx[0] < rows; ++idx[0]){
            for(idx[1] = 0; idx[1] < cols; ++idx[1]){
                printf("%g ", tensor_get(T, idx));
            }
            printf("\t \n");
        }
        printf("]\n");
    }
}

// Release the tensor and its storage.
void tensor_free(Tensor *T) {
    free(T->shape);
    free(T->strides);
    free(T->data);
    free(T);
}

// ---------------------------------------------------------------
// Tensor operations
// ---------------------------------------------------------------

// Vector addition: w = u + v
void vec_add(size_t n, const double *u, const double *v, double *w){
    //for (int i=0; i <n; i++){}
}

// Vector scaling: w = alpha * u
void vec_scale(size_t n, double alpha, const double *u, double *w);

// Dot product: returns sum_{i=0..n-1} u[i] * v[i]
double vec_dot(size_t n, const double *u, const double *v);

// Matrix-vector product y = A * x for a row-major m-by-n matrix A.
void mat_vec_mul(size_t m, size_t n,
                 const double *A, const double *x, double *y);

// Matrix product C = A * B for m-by-k and k-by-n matrices.
void mat_mat_mul(size_t m, size_t k, size_t n,
                 const double *A, const double *B, double *C);

// Transpose B = A^T for an m-by-n matrix A.
void mat_transpose(size_t m, size_t n,
                   const double *A, double *B);





int main(void) {
    double init_vals[4] = {
        1., 2.,
        3., 3.
    };
    size_t shape[2] = {2,2};
    Tensor *A = tensor_create(2, shape);
    size_t total = shape[0] * shape[1];
    memcpy(A->data, init_vals, total * sizeof *A->data);
    
    printTensor(A);
    // Flat representation
    //size_t total = shape[0] * shape[1];
    //printf("Flat data: ");
    //for (size_t i = 0; i < total; ++i)
    //    printf("%.0f ", A->data[i]);
    //printf("\n");
//
    //// Matrix representation
    //printf("Matrix A:\n");
    //for (idx[0] = 0; idx[0] < shape[0]; ++idx[0]) {
    //    for (idx[1] = 0; idx[1] < shape[1]; ++idx[1]) {
    //        printf("%.0f ", tensor_get(A, idx));
    //    }
    //    printf("\n");
    //}

    tensor_free(A);
    return 0;
}
