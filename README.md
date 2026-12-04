# Qubi

Qubi ist mein Simulator für ideale Quantenschaltungen, geschrieben in C. Nach jedem Gatter kann ich die Amplituden und Messwahrscheinlichkeiten der einzelnen Basiszustände ablesen. Für einen gewählten Eingang rechnet Qubi mit bis zu 20 Qubits. Bei bis zu acht Qubits kann ich außerdem prüfen, ob zwei Gatterfolgen bis auf eine gemeinsame globale Phase dieselbe Wirkung haben. [Projektplan](docs/Projektplan.md)

## Ein Qubit, zweimal Hadamard

Ein einzelnes Qubit speichere ich als zwei komplexe Amplituden $\alpha$ und $\beta$. Das Hadamard-Gatter $H$ bildet daraus $(\alpha+\beta)/\sqrt{2}$ und $(\alpha-\beta)/\sqrt{2}$. Für den Start in `0` sind nach dem ersten Hadamard beide Amplituden gleich. Beim zweiten verschwindet ihre Differenz, und das Qubit kehrt in den Zustand `0` zurück. [Rechnung in C](src/qubit.c) · [Auswertung](scripts/hadamard.py)

![Wahrscheinlichkeiten für 0 und 1. Am Anfang liegt der Zustand bei 0, nach dem ersten Hadamard sind beide Ausgänge gleich wahrscheinlich, nach dem zweiten liegt er wieder bei 0.](figures/hadamard.png)

## Eine relative Phase sichtbar machen

Für die zweite Rechnung habe ich zwischen die beiden Hadamard-Gatter ein Z-Gatter gesetzt. Es ändert nur das Vorzeichen von $\beta$. Vor dem letzten Hadamard steht deshalb einmal $(\lvert 0\rangle+\lvert 1\rangle)/\sqrt{2}$ und einmal $(\lvert 0\rangle-\lvert 1\rangle)/\sqrt{2}$. An dieser Stelle würde eine Messung in beiden Fällen zu gleichen Teilen `0` und `1` liefern.

![Vergleich der beiden Simulationen. Vor dem letzten Hadamard wechselt das Z-Gatter das Vorzeichen der Amplitude von 1. Nach dem Hadamard steigt dadurch die Wahrscheinlichkeit für 1 von 0 auf 100 Prozent.](figures/relative-phase.png)

Nach dem letzten Hadamard liefert die Schaltung ohne Z sicher `0`, die mit Z sicher `1`. Das Minuszeichen entspricht einer relativen Phase von π. Es entscheidet hier darüber, an welchem Ausgang sich die beiden Amplituden addieren. [Schaltung ohne Z](examples/hh.qasm) · [Schaltung mit Z](examples/hzh.qasm) · [Auswertung](scripts/relative_phase.py)

## Drei Qubits

Für die Quanten-Fouriertransformation (QFT) habe ich die ursprüngliche Gatterfolge mit einer Zerlegung verglichen. Beide stimmen bis auf eine globale Phase überein. Ändere ich im Original einen kontrollierten Phasenwinkel von π/4 auf π/8, ergibt sich für den Eingang `001` folgendes Bild. [QFT](examples/qft3.qasm) · [Zerlegung](examples/qft3-decomposed.qasm) · [Geänderter Winkel](examples/qft3-phase-error.qasm)

![QFT für die Eingabe 001. Oben liegen die Ausgangswahrscheinlichkeiten beider Schaltungen bei jeweils einem Achtel. Unten beträgt die Phasendifferenz für ungerade Indizes minus 22,5 Grad und für gerade Indizes null.](figures/qft-phase.png)

Alle acht Ausgänge haben in beiden Rechnungen eine Wahrscheinlichkeit von 12,5 %. Bei den vier Bitfolgen mit einer `1` am Ende verschiebt sich die Phase um −22,5°, bezogen auf die Amplitude von `000`. [Auswertung](scripts/qft_phase.py)

## Stand

- [x] Ein Qubit mit zwei Hadamard-Gattern durchgerechnet.
- [x] Eine relative Phase von π mit einem weiteren Hadamard sichtbar gemacht.
- [ ] Den Winkel zwischen 0 und π variieren und die berechneten Wahrscheinlichkeiten mit $P(1)=\sin^2(\theta/2)$ vergleichen.

[Begleitender Projektartikel](https://doktorchabane.org/blog/qubi-quantenschaltungen/) · [Theorie und Praxis (PDF)](docs/Theorie-und-Praxis.pdf) · [LaTeX-Quelle](docs/Theorie-und-Praxis.tex)
