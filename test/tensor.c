#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Also Ziel ist eine Tensorklase sauber zu definieren. 
/*
In C/C++ gilt "Row Major Layout", also index in (letzte Achse) am schnellsten via Memory --> CPU Cache.

STRIDES: Es sei ein Array strides[k], wobei k die Achse ist. Ein Stride gibt an, wie viele Elemente man im flachen Speicher überspringen muss, um den Index in Achse k um 1 zu erhöhen. 
Es gibt zwei Strides Gleichungen:
1. Basisfall: strides[n-1] = 1. (letzte Achse, weil i0,..,in-1 indizies.). In der letzten Dimension liegt jedes Element nebeneinander. Deshalb 1.
2. Rekursive Regel: strides[k] = strides[k+1] * d_k+1 mit k=n-2,n-3, ..,0 -- wobei d_k+1 die Länge der direkt nachfolgenden Achsen sind. 

Damit man die Elmente von einen Tupel (i,j) in der richtigen POSITION im flachen Speicher braucht man folgende Formel:
offset = \sum^{n-1}_{k=0} ik * strides[k]


Beispiel: 2x3 Matrix. 
- Form: (d0, d1) = (2,3)
- Rang: n=2
- Strides: Basis strides[1] = 1
- Rang n=2;
- d0 = 2, d1=3
- strides[2-1] = strides[1] = 1.
Also letzte Achse: 
strides[1] = 1
Erste Achse: k=0
strides[0] = strides[1] x d1 = 1 x 3 = 3

--> Strides[3,1]

*/
// shape[k] 

// Tensor-Struct für dynamischen Rang
typedef struct {
    size_t rank;       // Anzahl der Dimensionen
    size_t *shape;     // Länge jeder Achse
    size_t *strides;   // Versatz pro Achse (in Elementen)
    double *data;      // flaches Datenarray
} Tensor;

// Konstruktor eines Heap Tensors, brauche heap, da Objekt über den Funktionsaufruf bleiben soll. Heap ist ein manuell verwalter Bereich.
Tensor* tensor_create(size_t rank, const size_t *shape) {
    Tensor *T = malloc(sizeof *T); // allokiere object
    T->rank = rank; // init rank

    // allokiere shape via Copy
    T->shape = malloc(rank * sizeof *T->shape);
    for (size_t i = 0; i < rank; ++i)
        T->shape[i] = shape[i];

    // Strides berechnen (Row-Major)
    T->strides = malloc(rank * sizeof *T->strides);
    T->strides[rank-1] = 1; // letzte zeile
    for (int k = rank - 2; k >= 0; --k) {
        T->strides[k] = T->strides[k+1] * T->shape[k+1];
    }

    // Gesamtelementzahl = Produkt aller shape[k], zb mat[2][2], -> 3*3 = 9 Elemente. 
    size_t total = 1;
    for (size_t i = 0; i < rank; ++i)
        total *= shape[i];

    // Daten allokieren für totale Elemente. 
    T->data = malloc(total * sizeof *T->data);
    return T;
}

// Setzen eines Wertes: idx ist Array der Länge rank
// Offset formel.
void tensor_set(Tensor *T, const size_t *idx, double value) {
  size_t offset = 0;
  for (size_t k = 0; k < T->rank; ++k)
      offset += idx[k] * T->strides[k];
  T->data[offset] = value; // wert wird an dieser position gespeichert. 
}

// Auslesen eines Wertes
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
    // ausgeben als flachen tensor.
    printf("T = [");
    for (int i=0; i<total; i++){
        printf("%g, ", T->data[i]);  // %g -> double
    }
    printf("]\n");

    // spezial ausgabe, rank=2;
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

// Freigabe aller Ressourcen
void tensor_free(Tensor *T) {
    free(T->shape);
    free(T->strides);
    free(T->data);
    free(T);
}

// ---------------------------------------------------------------
// Operationen Tensor:
// ---------------------------------------------------------------

// Vektor-Addition: w = u + v
void vec_add(size_t n, const double *u, const double *v, double *w){
    //for (int i=0; i <n; i++){}
}

// Skalares Vector-Scaling: w = alpha * u
void vec_scale(size_t n, double alpha, const double *u, double *w);

// Skalarprodukt: returns sum_{i=0..n-1} u[i] * v[i]
double vec_dot(size_t n, const double *u, const double *v);

// Matrix-Vektor-Produkt: y = A * x, A ist m×n im Row-Major-Layout
void mat_vec_mul(size_t m, size_t n,
                 const double *A, const double *x, double *y);

// Matrix-Matrix-Produkt: C = A * B, A ist m×k, B ist k×n
void mat_mat_mul(size_t m, size_t k, size_t n,
                 const double *A, const double *B, double *C);

// Transposition: B = A^T für A m×n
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
    // Flache Darstellung
    //size_t total = shape[0] * shape[1];
    //printf("Flat data: ");
    //for (size_t i = 0; i < total; ++i)
    //    printf("%.0f ", A->data[i]);
    //printf("\n");
//
    //// Matrizendarstellung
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
