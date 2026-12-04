# Reading notes for Qubi

## State vectors and gates

**Noson S. Yanofsky and Mirco A. Mannucci, *Quantum Computing for Computer Scientists* (2008).** Section 2.7 introduces the tensor product, Sections 4.1–4.3 connect the state vector to measurement probabilities, and Section 5.4 covers quantum gates. Together they give enough detail to work out the ordering of the four Bell-state amplitudes in the C array by hand. [Cambridge University Press](https://doi.org/10.1017/CBO9780511813887)

**Michael A. Nielsen and Isaac L. Chuang, *Quantum Computation and Quantum Information* (10th anniversary edition, 2010).** Chapter 4 shows how to decompose a unitary operation into single-qubit and controlled gates. Section 5.1 gives the quantum Fourier transform used in Qubi's three-qubit example. Chapter 8 covers the quantum channels needed for the planned dephasing calculation. [Cambridge University Press](https://doi.org/10.1017/CBO9780511976667)

**Daniel M. Greenberger, Michael A. Horne and Anton Zeilinger, *Going Beyond Bell’s Theorem* (1989).** The authors study predictions that hold with certainty for entangled states of several particles. Qubi's three-qubit example illustrates one such prediction. For the GHZ state with zero relative phase, any two X outcomes determine the third. [Authors' electronic edition, 2007](https://arxiv.org/abs/0712.0921) · [The GHZ state in Qubi](../README.md#the-ghz-state)

## Interference and the Fourier transform

**Deny R. Hamel et al., *Direct generation of three-photon polarization entanglement* (2014).** Figure 2 reports an optical measurement of the three-photon correlation. The authors vary the relative phase of a GHZ state and measure all three photons in the diagonal polarization basis, which plays the role of the X basis in Qubi. [Nature Photonics](https://doi.org/10.1038/nphoton.2014.218) · [Qubi's phase sweep](../README.md#a-phase-between-000-and-111)

**Norman F. Ramsey, *A Molecular Beam Resonance Method with Separated Oscillating Fields* (1950).** Two separate interaction regions turn the phase accumulated between them into a measurable change in transition probability. Qubi's `H → Rz(θ) → H` sequence illustrates this interference principle for an ideal qubit. [Physical Review](https://doi.org/10.1103/PhysRev.78.695) · [The single-qubit angle sweep](../README.md#intermediate-angles)

**Don Coppersmith, *An approximate Fourier transform useful in quantum factoring* (IBM Research Report RC 19642, 1994).** Coppersmith develops the Fourier circuit and examines the effect of omitting small phase rotations. Qubi keeps the controlled phase gate and changes its angle from π/4 to π/8, introducing a single known error. [Author's version on arXiv, 2002](https://arxiv.org/abs/quant-ph/0201067) · [The three-qubit Fourier circuit](../README.md#the-three-qubit-fourier-circuit)

## Numerical simulation and circuit comparison

**Kathleen E. Hamilton et al., *Scalable quantum processor noise characterization* (2020).** Section II.B uses one- and two-qubit measurement probabilities to quantify correlations between errors. For Qubi's `000` calibration, the corresponding quantity is the probability that two bits are both wrong minus the product of their individual error probabilities. [IEEE QCE](https://doi.org/10.1109/QCE49297.2020.00060) · [Authors' version](https://arxiv.org/abs/2006.01805) · [Pair errors in Qubi](../README.md#counting-double-errors-on-000)

**Sergey Bravyi et al., *Mitigating measurement errors in multiqubit experiments* (2021).** Equation (5) assigns separate probabilities to recording a 0 as a 1 and a 1 as a 0. For independent errors, the register's transition matrix is the tensor product of the single-qubit matrices. Qubi applies this model to the eight GHZ outcomes and compares the two phase signs at the same average error rate. [Physical Review A](https://doi.org/10.1103/PhysRevA.103.042605) · [Asymmetric readout in Qubi](../README.md#which-phase-sign-does-asymmetric-readout-favor)

**Alistair W. R. Smith, Kiran E. Khosla, Chris N. Self and M. S. Kim, *Qubit readout error mitigation with bit-flip averaging* (2021).** Figure 1 shows how random X gates just before measurement are reversed on the corresponding recorded bits. The authors assume that errors in these extra gates are negligible. In Qubi I first checked all eight masks with ideal X gates, then repeated the calculation with a known probability that a requested gate does nothing. [Science Advances](https://doi.org/10.1126/sciadv.abi8009) · [Ideal flips](../README.md#removing-the-phase-sign-bias-with-random-bit-flips) · [Missed flips](../README.md#when-a-requested-flip-fails)

**Tyson Jones, Anna Brown, Ian Bush and Simon C. Benjamin, *QuEST and High Performance Simulation of Quantum Computers* (2019).** Equation (1) identifies the pair of amplitudes that a single-qubit gate updates together. Qubi uses the same index calculation in its C loop. The paper also examines how memory requirements and data transfer limit simulations of larger registers. [Scientific Reports](https://doi.org/10.1038/s41598-019-47174-9) · [The gate implementation in C](../src/qubit.c)

**Lukas Burgholzer and Robert Wille, *Advanced Equivalence Checking for Quantum Circuits* (2021).** Qubi can evaluate every computational basis input for small registers. The authors use the reversibility of gates to compare larger circuits. When two circuits differ, one well-chosen input can sometimes reveal the difference. [IEEE TCAD](https://doi.org/10.1109/TCAD.2020.3032630) · [Authors' open-access version](https://arxiv.org/abs/2004.08420)

**Andrew W. Cross, Lev S. Bishop, John A. Smolin and Jay M. Gambetta, *Open Quantum Assembly Language* (2017).** The language specification for the OpenQASM 2 circuit files in `examples/`. Qubi reads a quantum register and the gate instructions it supports from each file. [Language specification](https://arxiv.org/abs/1707.03429) · [Example circuits](../examples/)

## Qiskit as a reference

The Qiskit SDK can construct circuits and compile them for a target processor. Its QFT definition uses the same positive Fourier exponent as Qubi's calculation. The Aer simulator will also provide an independent check when I add noise to Qubi's circuits. [Qiskit SDK](https://www.ibm.com/quantum/qiskit) · [QFTGate](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.QFTGate) · [AerSimulator](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html)
