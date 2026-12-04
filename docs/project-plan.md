# What I want to study with Qubi

I start with a register in state $\lvert\psi_0\rangle$. After a sequence of gates $G_1,\ldots,G_m$, the probability of measuring a bit string $x$ in the computational basis is

$$
p(x)=\bigl|\langle x\rvert G_m\cdots G_1\lvert\psi_0\rangle\bigr|^2.
$$

In my three-qubit Fourier circuit, changing one gate angle from π/4 to π/8 shifts the phases of four amplitudes. Yet for input `001`, all eight outcomes are still equally likely. I want to know which measurement can reveal that error. [The three-qubit Fourier circuit](../README.md#the-three-qubit-fourier-circuit)

## Interference with one qubit

Two Hadamard gates take the input `0` back to `0` with probability one. Inserting a Z gate between them flips the sign of one amplitude, and the final outcome is always `1`. [Reading out a relative phase](../README.md#reading-out-a-relative-phase)

To explore the intermediate angles, I replaced Z with $R_z(\theta)$. After the second Hadamard, the probability of `1` follows $\sin^2(\theta/2)$. Qubi gives 25% at $\pi/3$ and 75% at $2\pi/3$. [The 13 calculated points](../README.md#intermediate-angles)

## Reading out a Fourier-circuit error

I use the original QFT to undo both versions of the circuit. With the original angle π/4, the state returns to `001`. With π/8, the inverse transform gives `101` with probability 3.81%. That outcome reveals the angle error that direct measurement missed. [Readout with the inverse QFT](../README.md#readout-with-the-inverse-qft)

I then sampled individual shots from Qubi's calculated probabilities. In this model, a single `101` detects the error. For a run of 1,000 shots, the probability of detection reaches 95% at an angle error of 6.27°. The threshold is 19.78° for 100 shots and 1.98° for 10,000. [Comparing three shot counts](../README.md#how-much-do-more-shots-help)

## Bell and GHZ correlations

For the Bell pair, knowing either qubit's outcome determines the other when I measure both in Z or both in X. For the GHZ state with zero relative phase, I need two X outcomes to predict the third. [The Bell pair](../README.md#the-bell-pair) · [The GHZ state](../README.md#the-ghz-state)

With a relative phase $\varphi$ between $\lvert000\rangle$ and $\lvert111\rangle$, the mean product of the three X outcomes follows $\cos\varphi$. Reading one qubit in Y and the other two in X gives $\sin\varphi$, which lets me distinguish positive and negative phases. [The phase sweep](../README.md#a-phase-between-000-and-111) · [The sign of the GHZ phase](../README.md#the-sign-of-the-ghz-phase)

With 1,000 ideal shots, I can identify the sign in 95% of runs at a phase magnitude of 2.9803°. Independent, symmetric readout errors of 1% per qubit move this threshold to 3.1667°. Holding the phase magnitude at the **unrounded** ideal threshold for 1,000 shots (about 2.98030332994682°), the noisy model needs **1,129 shots**, or 129 more (+12.9%). At 1,128 shots the success probability is 94.9926%. One more shot raises it to 95.0077%. [Readout error per qubit](../README.md#one-percent-readout-error-per-qubit) · [The minimum shot count](../README.md#how-many-shots-recover-the-ideal-threshold)

With readout error rates of 0.5% for $0\to1$ and 1.5% for $1\to0$, the majority vote favors the positive phase by 0.00076 percentage points at the same angle and 1,000 shots. Random flips before readout, reversed on the recorded bits, bring both signs to 93.9189% success. If 1% of the requested flips fail independently, both signs fall to 93.3448%. [Phase-sign comparison](../README.md#which-phase-sign-does-asymmetric-readout-favor) · [Random bit flips](../README.md#removing-the-phase-sign-bias-with-random-bit-flips) · [Missed flips](../README.md#when-a-requested-flip-fails)

When the same 1% chance of failure applies to all requested gates in a shot together, recovery is 93.7301%. The two models give the same error rate on any one bit. I can distinguish them by preparing `000` and counting simultaneous errors on two bits. At 1% failure, two or more such errors in 1,000 shots flag the shared model in 73.28% of runs, with 2.13% false alarms under independent failures. Next I want to find the smallest shot count that raises detection to 95% while keeping false alarms at or below 5%. [Independent and shared faults](../README.md#when-several-flips-fail-together) · [Calibration on `000`](../README.md#counting-double-errors-on-000)

## Other circuits

Two algorithms I would like to try are Grover's search over four entries and phase estimation with two readout qubits. [Grover's original paper](https://arxiv.org/abs/quant-ph/9605043)

Teleporting a qubit will also require mid-circuit measurement. The measured bits determine which correction to apply to the receiving qubit. [Bennett et al.'s teleportation protocol](https://doi.org/10.1103/PhysRevLett.70.1895)

## When a qubit loses its phase

A constant angle error shifts an interference fringe. Pure dephasing reduces its contrast. To study both effects in the same calculation, I want to evolve the density matrix of a small register and compare the Ramsey contrast with $e^{-t/T_2}$. The trace distance between the ideal and faulty output states gives the largest possible difference in outcome distributions, measured by total variation distance, over all measurements. I can compare that limit with what a simple choice of readout basis reveals. [Nielsen and Chuang, Chapters 8 and 9](https://doi.org/10.1017/CBO9780511976667)

For one qubit I can check the calculation against the analytical solution. For several qubits I can run the same circuit and noise model independently in Qiskit Aer. [Reading notes on interference and simulation](../literature/README.md) · [Qiskit Aer simulation methods](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html)

One application I would like to explore is the magnetization of a short transverse-field Ising chain. A sequence of gates can approximate its time evolution. For a few spins I can also diagonalize the Hamiltonian directly. The resulting magnetization curve would let me measure the error from a finite time step separately from the error caused by an inaccurate gate angle.
