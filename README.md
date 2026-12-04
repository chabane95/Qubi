# Qubi

Qubi is a state-vector simulator for quantum circuits, written in C. I use it to study how a gate error shows up in a measurement. In my three-qubit Fourier circuit, changing one gate angle shifts four output phases while all eight outcomes remain equally likely. The question is which measurement reveals the error, and how small an error that measurement can detect.

Qubi reports the complex amplitudes and measurement probabilities after each gate for ideal circuits of up to 20 qubits. For up to eight qubits it can also compare two gate sequences on every computational basis input, allowing for one global phase shared across all inputs. [Project plan](docs/project-plan.md) · [Reading notes](literature/README.md)

## One qubit and two Hadamard gates

I store a qubit as two complex amplitudes, $\alpha$ and $\beta$. A Hadamard gate turns them into $(\alpha+\beta)/\sqrt{2}$ and $(\alpha-\beta)/\sqrt{2}$. Starting from `0`, the amplitudes are equal after the first gate. The second takes their difference at output `1`, so that amplitude vanishes and the qubit returns to `0`. [C implementation](src/qubit.c) · [Plot](scripts/hadamard.py)

![Probabilities of 0 and 1. The qubit starts in 0, gives either outcome with equal probability after the first Hadamard, and returns to 0 after the second.](figures/hadamard.png)

## Reading out a relative phase

I inserted a Z gate between the two Hadamard gates. It changes the sign of $\beta$. Just before the final Hadamard, the two circuits give $(\lvert0\rangle+\lvert1\rangle)/\sqrt{2}$ and $(\lvert0\rangle-\lvert1\rangle)/\sqrt{2}$. A measurement at that point would give `0` or `1` with equal probability in either circuit.

![The Z gate reverses the sign of the amplitude of 1. After the final Hadamard, the probability of 1 changes from zero to one.](figures/relative-phase.png)

After the final Hadamard the circuit without Z always gives `0`, and the circuit with Z always gives `1`. The minus sign corresponds to a relative phase of π and determines which output receives the two amplitudes in phase. [Circuit without Z](examples/hh.qasm) · [Circuit with Z](examples/hzh.qasm) · [Analysis](scripts/relative_phase.py)

### Intermediate angles

Replacing Z with $R_z(\theta)$ lets me vary the angle in 15° steps from 0 to π, again starting in `0`. The 13 points give Qubi's probability of measuring `1` after the second Hadamard. The line gives the prediction $P(1)=\sin^2(\theta/2)$.

![The 13 simulated probabilities lie on the sine-squared curve. At π/3, π/2 and 2π/3, the probability of 1 is 25%, 50% and 75%, respectively.](figures/phase-sweep.png)

At 60°, 90° and 120° the probabilities are 25%, 50% and 75%. Across all 13 angles, the largest absolute difference from the curve is about $4.49\times10^{-10}$ using the nine significant figures printed by Qubi. [Circuit at 60°](examples/hrzh.qasm) · [Data](data/phase-sweep.csv) · [Analysis](scripts/phase_sweep.py)

## The Bell pair

A Hadamard on `q[0]` followed by a CNOT from `q[0]` to `q[1]` prepares $\lvert\Phi^+\rangle=(\lvert00\rangle+\lvert11\rangle)/\sqrt{2}$ from `00`. Either qubit on its own gives a random Z result. Knowing one result fixes the other. The same holds when both are measured in X, where the possible outcomes are $+$ and $-$.

![Joint Bell-pair probabilities. With matching bases the two diagonal cells each hold 50%. With different bases all four cells hold 25%.](figures/bell-bases.png)

I prepare the pair again for each choice of bases. Rows give the result on `q[1]`, columns the result on `q[0]`. To measure X, I apply a Hadamard to that qubit just before readout. With X on one side and Z on the other, all four pairs are equally likely. [Bell circuit](examples/bell.qasm) · [Data](data/bell-bases.csv) · [Analysis](scripts/bell_bases.py)

## The GHZ state

For three qubits I add a second CNOT to the Bell circuit, with the same control `q[0]` and a new target `q[2]`. The input `000` becomes $(\lvert000\rangle+\lvert111\rangle)/\sqrt{2}$. Measuring all three qubits in Z gives `000` or `111` with 50% probability each.

![Joint GHZ probabilities. Only 000 and 111 occur in Z. In X, each of the four triples with an even number of minus signs has probability 25%.](figures/ghz-bases.png)

In X there are four possible triples, each with probability 25%. Any two qubits give all four sign pairs with equal probability. Once I know both signs, I can predict the third. Matching signs give `+`, different signs give `−`. The product of all three signs is always $+1$. [GHZ circuit](examples/ghz.qasm) · [Data](data/ghz-bases.csv) · [Analysis](scripts/ghz_bases.py)

### A phase between 000 and 111

After the two CNOT gates, I apply $R_z(\varphi)$ to `q[0]`. This shifts the phase of $\lvert111\rangle$ by $\varphi$ relative to $\lvert000\rangle$. Both still have 50% probability in Z. To read out the phase I measure all three qubits in X and multiply their signs.

![Mean product of the three X outcomes over one period. The 25 Qubi points follow a cosine, reaching a minimum at π and crossing zero at π/2 and 3π/2.](figures/ghz-phase.png)

Each point combines the probabilities of the eight outcomes at one phase. At $\varphi=\pi/3$ the product is positive with probability 75% and negative with probability 25%, giving a mean of $0.75-0.25=0.5$. At $\pi/2$ the two signs are equally likely, and at $\pi$ the product is always negative. Over the full period, $\langle X\otimes X\otimes X\rangle=\cos\varphi$. [Data for all 25 phases](data/ghz-phase.csv) · [Analysis](scripts/ghz_phase.py)

### The sign of the GHZ phase

At $+\pi/3$ and $-\pi/3$, measuring all three qubits in X gives the same mean product of $1/2$. When I measure `q[2]` in Y and the other two in X, the means are $+\sqrt{3}/2$ and $-\sqrt{3}/2$. On `q[2]`, the Y readout takes two gates, $R_z(-\pi/2)$ followed by a Hadamard.

![Left, the XXX and YXX correlations follow cosine and sine. Right, the probability of correctly identifying the sign in 1,000 YXX shots reaches 95% at a phase magnitude of 2.98°.](figures/ghz-sign.png)

How close to zero can I still tell the two phases apart? I take $+a$ and $-a$ to be equally likely and prepare a fresh state for each of the 1,000 shots. The majority of the parity signs decides, with a fair coin toss for a tie. For ideal readout the **95% threshold is 2.9803°**. At 2° the decision is correct in 86.51% of runs, and at 3° it is correct in 95.11%. These probabilities come from the binomial distribution. [Data](data/ghz-sign.csv) · [Circuit and analysis](scripts/ghz_sign.py) · [Binomial calculation](scripts/ghz_sign_stats.py)

### One percent readout error per qubit

At a phase magnitude of 3°, 1,000 ideal YXX shots give the correct sign in 95.11% of runs. If each qubit is read incorrectly with an independent probability of 1%, that fraction falls to 94.04%. The phase magnitude required for 95% success rises **from 2.9803° to 3.1667°**, an increase of **0.1864° (6.25%)**.

![Probability of a correct sign decision with 1,000 shots. The curve for 1% readout error per qubit reaches 95% at 3.1667°, and the ideal curve reaches it at 2.9803°.](figures/ghz-readout.png)

Each recorded bit can flip in either direction. One flipped bit reverses the product, two flips cancel, and three reverse it again. The readout reverses the parity in 2.9404% of shots. The measured mean product is $0.941192\sin\varphi$. [Data](data/ghz-readout.csv) · [Analysis](scripts/ghz_readout.py)

### How many shots recover the ideal threshold?

I fixed the phase magnitude at the unrounded ideal threshold for 1,000 shots, about 2.98030333°. With 1% readout error per qubit, 1,000 shots give the correct sign in 93.9189% of runs. **The minimum for 95% success is 1,129 shots**, or 129 more than the original 1,000 (+12.9%). At 1,128 shots the success probability is 94.9926%. At 1,129 it reaches 95.0077%.

![Sign-decision probability at a fixed phase magnitude. The close-up shows the last shot count below 95% and the first above it for noisy readout.](figures/ghz-readout-shots.png)

A fair tie-break gives adjacent odd and even shot counts the same success probability. This is why 1,129 and 1,130 shots give the same result. It also explains why 999 ideal shots already match the original 1,000-shot reference. [Data](data/ghz-readout-shots.csv) · [Analysis](scripts/ghz_readout_shots.py)

### Which phase sign does asymmetric readout favor?

I kept the average readout error at 1% per qubit and varied how often a true 0 is recorded as 1 and vice versa. Each run uses 1,000 independent YXX measurements at the same phase magnitude as before, $a_0\approx2.98030333^\circ$. The table gives the binomial probability that the majority vote identifies the prepared sign, with a fair coin toss for a tie.

| True 0 read as 1 | True 1 read as 0 | Correct for $+a_0$ | Correct for $-a_0$ |
|---:|---:|---:|---:|
| 0.5% | 1.5% | 93.9193% | 93.9185% |
| 1.0% | 1.0% | 93.9189% | 93.9189% |
| 1.5% | 0.5% | 93.9185% | 93.9193% |

![The two sign probabilities cross at 93.91893% when both error rates are 1%. As the 1-to-0 rate increases along the bottom axis, the 0-to-1 rate decreases along the top axis.](figures/ghz-readout-asymmetry.png)

The curves give the analytical prediction. The circles and triangles use the eight YXX outcome probabilities from Qubi. When a 1 is more often mistaken for a 0, even parity is slightly more likely and the vote favors the positive phase. The gap in the first row is only **0.00076 percentage points**. In the ideal YXX outcomes each bit is unbiased and every pair is uncorrelated. The offset in their mean product is therefore the **cube** of the difference between the two error rates. [All 17 rate pairs](data/ghz-readout-asymmetry.csv) · [Calculation](scripts/ghz_readout_asymmetry.py)

### Removing the phase-sign bias with random bit flips

At $a_0\approx2.98030333^\circ$ and 1,000 shots, random bit flips give **93.9189% correct decisions for either phase sign**. With readout errors of 0.5% for $0\to1$ and 1.5% for $1\to0$, the positive phase previously had a 0.00076-percentage-point advantage. After averaging, the gap is zero for all 17 rate pairs. The common success probability matches the symmetric 1% readout result.

![Difference between the probabilities of identifying the positive and negative phases correctly. The gap changes sign as the two error rates are exchanged. With random flips it stays at zero.](figures/ghz-bitflip-averaging.png)

After the YXX basis rotations, I flip each qubit independently with probability one half. I undo those same flips on the recorded bits before counting parity. For example, with the flip mask `101`, a recorded `111` becomes `010`. Each logical bit then encounters both directions of the readout error equally often on average. To calculate the result for a fresh random mask on every shot, I average the eight outcome distributions *before* computing the probability of a correct majority. Individual runs still fluctuate. [Data](data/ghz-bitflip-averaging.csv) · [Calculation](scripts/ghz_bitflip_averaging.py) · [Smith et al.](https://doi.org/10.1126/sciadv.abi8009)

### When a requested flip fails

If 1% of requested X gates silently do nothing, the majority vote recovers either phase sign in **93.3448%** of 1,000-shot runs, down from **93.9189%** when every gate works. I kept the phase magnitude at $a_0\approx2.98030333^\circ$ and the readout errors at 0.5% for $0\to1$ and 1.5% for $1\to0$. Each requested gate can fail independently. The software always reverses the requested flips because it cannot see which ones failed.

![Recovery of each GHZ phase sign versus the probability that a requested X gate fails. Both signs follow the same curve from 93.9189% to 50%. The right panel shows failure rates up to 5%.](figures/ghz-bitflip-failures.png)

A flip is requested on half the shots for each qubit. At a 1% failure rate, the detector and software together give a wrong bit with probability 1.49% in either direction. With 5% of requested flips missed, sign recovery falls to **90.7747%**. When every requested flip fails, the software applies a random mask to the detector output and the vote is correct exactly half the time.

As a check at 1% failure, I sampled 5,000 runs per sign from Qubi's single-shot parity probabilities. The vote recovered the positive phase in **4,677** runs (93.54%) and the negative phase in **4,670** (93.40%). Both signs have the same underlying probability. [All 13 failure rates and sample counts](data/ghz-bitflip-failures.csv) · [Calculation](scripts/ghz_bitflip_failures.py)

### When several flips fail together

At a 10% failure probability per requested X gate, the 1,000-shot vote identifies either GHZ phase sign in **87.0378%** of runs with independent failures and **91.8197%** with a shared fault. I used the same phases ($\pm a_0$, with $a_0\approx2.9803^\circ$), detector errors (0.5% for $0\to1$, 1.5% for $1\to0$), and fair coin toss for a tied vote.

In the shared model, one fault can occur on each shot, independently of the three-bit mask and of earlier shots. If it occurs, every requested X gate is skipped. Otherwise they all work. The software always undoes the requested mask. At the 10% setting, a single corrected bit is wrong 5.9% of the time in **both** models. The difference shows up in the product of the three measured signs.

![Recovery of the GHZ phase sign under independent and shared flip failures. Both curves start at 93.9189% and end at 50%. The shared-fault curve lies higher between those endpoints.](figures/ghz-shared-flip-fault.png)

On a shot with a shared fault, the detector sees none of the requested flips. Undoing the random mask then makes all eight corrected bit strings equally likely. The other shots retain their full noisy-readout signal. At failure probability $f$, the fraction of the original parity signal that survives is therefore $1-f$. With independent failures, each of the three factors loses contrast, giving $(1-f)^3$. The points use Qubi's eight masked circuits for each sign and the binomial probability of a correct majority. At $f=1\%$, this is **93.7301%** with a shared fault and **93.3448%** with independent failures. [All 13 failure rates](data/ghz-shared-flip-fault.csv) · [Calculation](scripts/ghz_shared_flip_fault.py)

### Counting double errors on `000`

I prepared `000`, measured in Z, and counted shots in which the two rightmost bits were both 1 after undoing the requested flips. Either `011` or `111` counts once. With a 10% failure probability per requested flip, each bit is wrong in **5.9%** of shots under either fault model. The two bits are wrong *together* in **0.3481%** of shots with independent failures and **2.509%** with a shared fault.

At this rate I expect about **3.5** double errors in 1,000 shots under independence and **25.1** under shared faults. I drew 1,000 corrected bit strings from each Qubi distribution and counted **4** and **25** double errors, respectively. A shared fault makes the corrected word uniformly random, so the chosen pair is `11` in one quarter of those shots. The resulting excess of double errors vanishes at the two endpoints, where the models coincide.

![Left, the probability of two wrong bits under independent and shared faults. Right, the distributions of double-error counts in 1,000 shots at 10% failure separate around the decision threshold of eight.](figures/zero-pair-errors.png)

For each known failure rate, I set the count threshold so that independent failures raise a false alarm in at most 5% of runs. At **10% failure**, eight or more double errors flag the shared fault model, with a **2.58%** false-alarm probability and **99.998%** detection probability. At **1% failure**, two or more double errors give a **2.13%** false-alarm probability and **73.28%** detection probability. These are exact binomial probabilities for one fixed pair and 1,000 independent shots. [Zero-state circuit](examples/zero3.qasm) · [All 13 failure rates](data/zero-pair-errors.csv) · [Calculation](scripts/zero_pair_errors.py)

## The three-qubit Fourier circuit

I compared the quantum Fourier transform (QFT) with a decomposition of the same circuit. They agree up to a global phase. Changing one controlled phase angle in the original from π/4 to π/8 gives the following result for input `001`. [QFT](examples/qft3.qasm) · [Decomposition](examples/qft3-decomposed.qasm) · [Circuit with the angle error](examples/qft3-phase-error.qasm)

![Three-qubit QFT on input 001. Both circuits give probability 1/8 for every output. The phase shift is −22.5° at odd indices and zero at even indices.](figures/qft-phase.png)

All eight outcomes have probability 12.5%. The four bit strings ending in `1` acquire a phase shift of −22.5° relative to the amplitude of `000`. [Analysis](scripts/qft_phase.py)

### Readout with the inverse QFT

I appended the same ideal inverse QFT to both circuits. With `--uncompute examples/qft3.qasm`, Qubi runs the original gates in reverse order and negates their controlled phase angles. In the ideal circuit all probability returns to the input `001`.

![After the inverse QFT, the angle error reduces the probability of 001 from 100% to 96.19% and raises the probability of 101 from zero to 3.81%.](figures/qft-echo.png)

With the changed angle π/8, Qubi gives 96.19% for `001` and 3.81% for `101`. One observation of `101` reveals the error in this idealized model. An observation of `001` is consistent with both circuits. [All eight outcomes](data/qft-echo.csv) · [Analysis](scripts/qft_echo.py)

### Detecting an error in 1,000 shots

How far must the gate angle deviate from its target of 45° for at least one `101` to appear in 95% of runs? For each angle I took the probability of `101` from Qubi and simulated 5,000 runs of 1,000 independent shots, each starting in `001`.

![The fraction of 1,000-shot runs containing at least one 101 increases with the size of the angle error. The theoretical curve reaches 95% at 6.27°.](figures/qft-detection.png)

The **95% detection threshold is a deviation of 6.2704°**. At that angle a single shot has only a 0.2991% chance of producing `101`. In the simulation, 4,767 of 5,000 runs (95.34%) produced at least one hit. The remaining 233 missed the error. [Data by angle](data/qft-detection.csv) · [Simulation](scripts/qft_detection.py)

### How much do more shots help?

With 100 shots per run, the angle error must reach about 19.78° for 95% detection. With 1,000 shots the threshold falls to 6.27°, and with 10,000 to 1.98°. All three calculations use input `001` and an ideal inverse QFT.

![Detection probability for outcome 101 with 100, 1,000 and 10,000 shots. The 95% threshold shifts to smaller angle errors as the shot count increases.](figures/qft-shot-comparison.png)

The lines give the calculation. Each point summarizes 5,000 simulated runs. At a fixed error of 5°, 861 runs contained a hit with 100 shots, 4,278 with 1,000 shots, and all 5,000 with 10,000 shots. For small angles the single-shot hit probability grows quadratically with the error. Halving the detectable angle therefore takes about four times as many shots. [Data for all three shot counts](data/qft-shot-comparison.csv) · [Simulation with `--compare-shots`](scripts/qft_detection.py)

## Progress

- [x] Apply two successive Hadamard gates to one qubit.
- [x] Read out a relative phase of π with a final Hadamard.
- [x] Sweep the angle from 0 to π and compare with $P(1)=\sin^2(\theta/2)$.
- [x] Reveal a QFT angle error at output `101` with the ideal inverse transform.
- [x] Calculate the 95% detection threshold for 1,000 shots and compare with simulated runs.
- [x] Compare detection thresholds at 100, 1,000 and 10,000 shots.
- [x] Calculate Bell-pair correlations in the X and Z bases.
- [x] Check how two X outcomes determine the third for the GHZ state.
- [x] Calculate the mean product of the three X outcomes at 25 relative phases.
- [x] Read out the sign of the GHZ phase with YXX and find the 95% threshold for 1,000 shots.
- [x] Compare ideal readout with 1% readout error per qubit.
- [x] Find the minimum shot count needed to recover the ideal phase threshold with 1% readout error.
- [x] Compare the two phase signs when a 0 and a 1 have different readout error rates.
- [x] Test whether random bit flips before readout, reversed in software, remove the preference for one phase sign.
- [x] Measure how often the phase sign is recovered when a requested bit flip sometimes fails.
- [x] Compare independent flip failures with a single fault that skips every requested flip in the same shot.
- [x] Prepare `000` and test whether errors on a pair of recorded bits distinguish the two fault models.
- [ ] Find the minimum number of calibration shots for 95% detection at a 1% flip-failure rate, with at most 5% false alarms.

[Project article](https://doktorchabane.org/blog/qubi-quantenschaltungen/) · [Theory and practice (PDF, in German)](docs/Theorie-und-Praxis.pdf) · [LaTeX source](docs/Theorie-und-Praxis.tex)
