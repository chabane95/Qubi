#include <stdio.h>   // für printf, perror
#include <stdlib.h>  // für calloc, free, exit
#include <math.h>    // für sqrt, atan2, cos, sin

// -------------------------------------------------------------------------
// Framework Complex
// -------------------------------------------------------------------------
//typedef struct{
//  double first;
//  double second;
//} Pair;

// Eine Komplexe Zahl kann vollständig durch zwei Reele Zahlen als (geordnetes) Pair dargestellt werden. Es sei z = a+ib. Wobei z->(a,b). Eine reele Zahl ist dann einfach Re(z) -> (a, 0) und eine imaginäre Im(z)-> (0, b). 
//typedef struct{
//  double re, im;
//} Complex;
//typedef Pair Complex; // Complex ist jetzt ein Datentyp pair. 
// Im folgenden sind ALLE grundrechenoperation in Kar. Koordinaten. Also NICHT in Polarkoordinaten. Da muss zb die Potenz addiert werden.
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

// Wandelt eine komplexe Zahl z = x + i y (kartesisch) in Polarkoordinaten um:
//   r     = |z|     = sqrt(x^2 + y^2)
//   phi   = Arg(z)  = atan2(y, x)
// Die Ergebnisse werden über out_r und out_phi zurückgegeben.
void toPolar(Complex z, double *out_r, double *out_phi){
  // Betrag r = sqrt(re^2 + im^2)
  *out_r   = sqrt(z.re * z.re + z.im * z.im);
  // Winkel φ = atan2(im, re) (liefert φ in ]−π, π])
  *out_phi = atan2(z.im, z.re);
}

// Erzeugt eine komplexe Zahl z aus den Polarkoordinaten (r, φ):
//   x = r * cos(φ)
//   y = r * sin(φ)
// z = x + i y
Complex fromPolar(double r, double phi) {
  Complex c;
  // Realteil x = r * cos(φ)
  c.re = r * cos(phi);
  // Imaginärteil y = r * sin(φ)
  c.im = r * sin(phi);
  return c;
}
// -------------------------------------------------------------------------
// Framework of the Vectorspace-
// -------------------------------------------------------------------------

// Auf den Stack zu arbeiten, macht nicht viel Sinn, da die Vektorlänge (2^n) zur Laufzeit varrieren kann. 
typedef struct{
  size_t length; // Anzahl der Elemente
  Complex *data;  // Heap Atrray mit der Länge "length"
} CVector;

//init heap vector
CVector initCVector(size_t n){
  CVector v;
  v.length = n;
  v.data   = calloc(n, sizeof(*v.data)); // reserviert genau n*sizeof(*Vdata) Speicher. Im Vergleich zu MALLOC füllt calloc direkt den Vektor mit 0er. Also falls n = 2; data[2] = {0, 0}; Malloc reserviert nur Speicher aber UNINITIALISERT. Falls malloc, dann memset(v.data, 0, n*sizeof(double))
  if (!v.data) { perror("calloc"); exit(1); } // Falls nicht genug Speicher, dann wird sofort abgebrochen. 
  return v;
}

void freeCVector(CVector *v) {
  free(v->data); // gibt Speicher wieder frei. Ohne das entstehen memory Leaks.
  v->data   = NULL;
  v->length = 0; // Vektor ist wieder leer.
}

// --- VEKTOR OPERATIONEN ---
// In folgenden werden die Operationen via out-Parameter berechnet. Also ergebnis wird mit einen Ziel in den Speicher eingetragen. out = a+b. 
void addCVector(const CVector *a, const CVector *b, CVector *out) {
  // Müssen const sein, ich will nix ändern.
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
  // a->data[i] und out->data[i] sind jetzt Complex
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
  //  v.data[i] = (Complex) i * 2.0;  // Ein Cast. Also size_t wird gecastet als double
  //  printf("%f\n", v.data[i]);
  //}   //
  //freeCVector(&v); // in the end: wieder freiräumen

  CVector v = initCVector(10);

    for (size_t i = 0; i < v.length; ++i) {
        // Komplettes struct-Literal für Complex
        v.data[i] = (Complex){ (double)i * 2.0, 0.0 };
        // Ausgabe beider Komponenten
        printf("v[%zu] = (%.2f, %.2f)\n",
               i,
               v.data[i].re,
               v.data[i].im);
    }

    freeCVector(&v);

  return 0;
}