#include <stdio.h>   // for printf, perror
#include <stdlib.h>  // for calloc, free, exit
#include <math.h>    // for sqrt, atan2, cos, sin

// -------------------------------------------------------------------------
// Complex arithmetic
// -------------------------------------------------------------------------
//typedef struct{
//  double first;
//  double second;
//} Pair;

// Store a complex number a + ib as the ordered pair (a, b). Real and imaginary numbers take the forms (a, 0) and (0, b).
//typedef struct{
//  double re, im;
//} Complex;
//typedef Pair Complex; // Complex is an alias for Pair.
// These operations use Cartesian coordinates. In polar coordinates multiplication would add the two phases.
typedef struct {
  double re;
  double im;
} Complex;


Complex cAdd(Complex z1, Complex z2){
  Complex c;
  c.re = z1.re + z2.re;
  c.im = z1.im + z2.im;
  return c;
}
Complex cSub(Complex z1, Complex z2){
  Complex c;
  c.re = z1.re - z2.re;
  c.im = z1.im - z2.im;
  return c;
}
Complex cMult(Complex z1, Complex z2){
  Complex c;
  c.re = z1.re*z2.re - z1.im*z2.im;
  c.im = z1.re*z2.im + z2.re*z1.im;
  return c;
}
Complex cDiv(Complex z1, Complex z2){
  Complex c;
  c.re = (z1.re*z2.re + z1.im*z2.im)/( z2.re*z2.re +  z2.im*z2.im);

  c.im = (z2.re*z1.im - z1.re*z2.im)/( z2.re*z2.re +  z2.im*z2.im);
  return c;
}

Complex cConjugation(Complex z){
  Complex c;
  c.re = z.re;
  c.im = -z.im;
  return c;
}

double cLength(Complex z){
  return sqrt(z.re*z.re + z.im*z.im);
}

// Convert the Cartesian coordinates of z = x + i y to polar coordinates.
//   r     = |z|     = sqrt(x^2 + y^2)
//   phi   = Arg(z)  = atan2(y, x)
// Return the magnitude and phase through out_r and out_phi.
void toPolar(Complex z, double *out_r, double *out_phi){
  // Magnitude r = sqrt(re^2 + im^2)
  *out_r   = sqrt(z.re * z.re + z.im * z.im);
  // The phase from atan2 is in radians.
  *out_phi = atan2(z.im, z.re);
}

// Recover z from its polar coordinates (r, φ).
//   x = r * cos(φ)
//   y = r * sin(φ)
// z = x + i y
Complex fromPolar(double r, double phi) {
  Complex c;
  // Real part x = r * cos(φ)
  c.re = r * cos(phi);
  // Imaginary part y = r * sin(φ)
  c.im = r * sin(phi);
  return c;
}
// -------------------------------------------------------------------------
// Complex vectors
// -------------------------------------------------------------------------

// Allocate the vector on the heap because its length (2^n) is set at run time.
typedef struct{
  size_t length; // Number of elements
  Complex *data;  // Heap array containing length elements
} CVector;

//init heap vector
CVector initCVector(size_t n){
  CVector v;
  v.length = n;
  v.data   = calloc(n, sizeof(*v.data)); // calloc allocates and zeroes all n elements.
  if (!v.data) { perror("calloc"); exit(1); } // Stop if the allocation fails.
  return v;
}

void freeCVector(CVector *v) {
  free(v->data); // Release the heap allocation.
  v->data   = NULL;
  v->length = 0; // Mark the vector as empty.
}

// --- VECTOR OPERATIONS ---
// Store each result in the caller’s output vector. For addition, out = a + b.
void addCVector(const CVector *a, const CVector *b, CVector *out) {
  // Both input vectors are read-only.
  // Todo: a->length == b->length == out->length
  for (size_t i = 0; i < a->length; ++i) {
      out->data[i] = cAdd(a->data[i], b->data[i]);
  }
}

void subCVector(const CVector *a, const CVector *b, CVector *out) {
  // Todo: a->length == b->length == out->length
  for (size_t i = 0; i < a->length; ++i) {
      out->data[i] = cSub(a->data[i], b->data[i]);
  }
}

void scalarMultVecor(const CVector *a, Complex scalar, CVector *out){
  // Both the input and the output contain complex numbers.
  for (size_t i=0; i< a->length; ++i){
    out->data[i] = cMult(scalar, a->data[i]); // r*(1, 2,3) 
  } 
}

// -------------------------------------------------------------------------
// main
// -------------------------------------------------------------------------
int main(){
  //Pair p = {1.2, 1.5};
  //printf("p = (%.2f, %.2f)", p.re, p.im);
  //Complex c = {1., 3.};
  //printf("c = (%.2f, %.2f)", c.re, c.im);

  //Complex a = { -2., 1.};
  //Complex b = { 1., 2.};
  //Complex c = cDiv(a, b);
  //printf("c = (%.2f, %.2f)\n", c.re, c.im); //
  //Complex z = { -2., 1.};
  //Complex za = cConjugation(z);
  //printf("c = (%.2f, %.2f)\n", za.re, za.im);

  // Test CVector 

  //CVector v = initCVector(10);
  //for (size_t i = 0; i < v.length; ++i) {
  //  v.data[i] = (Complex) i * 2.0;  // Convert the index to a floating-point value.
  //  printf("%f\n", v.data[i]);
  //}   //
  //freeCVector(&v); // Release the vector after use.

  CVector v = initCVector(10);

    for (size_t i = 0; i < v.length; ++i) {
        // Initialize both components of the complex number.
        v.data[i] = (Complex){ (double)i * 2.0, 0.0 };
        // Print both components.
        printf("v[%zu] = (%.2f, %.2f)\n",
               i,
               v.data[i].re,
               v.data[i].im);
    }

    freeCVector(&v);

  return 0;
}