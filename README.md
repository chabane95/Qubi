# Qubi

Für die erste Version wollte ich ein einzelnes Qubit in C selbst durchrechnen. Ich speichere dafür zwei komplexe Amplituden und wende die Gatter direkt auf diese beiden Werte an.

| Qubit startet bei 0 | Wahrscheinlichkeit für 0 | Wahrscheinlichkeit für 1 |
|---|---:|---:|
| Vor dem ersten Gatter | 100 % | 0 % |
| Nach einem Hadamard-Gatter | 50 % | 50 % |
| Nach dem zweiten Hadamard-Gatter | 100 % | 0 % |

Beim zweiten Hadamard heben sich die beiden Beiträge zur Amplitude von `|1⟩` auf.

Mit drei Qubits habe ich zwei Schaltungen für dieselbe Quanten-Fouriertransformation (QFT) verglichen. Das Original und meine Zerlegung stimmen bis auf eine globale Phase überein. Für die Abbildung habe ich im Original einen Winkel von π/4 auf π/8 geändert und beide Varianten mit der Eingabe `001` durchgerechnet. [Die drei Schaltungen](examples/)

![QFT für die Eingabe 001. Oben liegen die Ausgangswahrscheinlichkeiten beider Schaltungen bei jeweils einem Achtel. Unten beträgt die Phasendifferenz für ungerade Indizes minus 22,5 Grad und für gerade Indizes null.](figures/qft-phase.png)

Alle acht Ausgänge haben in beiden Rechnungen dieselbe Messwahrscheinlichkeit von 12,5 %. Bei den vier Bitstrings, die auf `1` enden, verschiebt sich die Phase um −22,5°. Als Bezug für die Phase dient jeweils die Amplitude von `000`. [Auswertung in Python](scripts/qft_phase.py)

## Wochenplan

- [x] **KW 48 (23.–29. November)** Ein Qubit in C durchgerechnet und die beiden QFT-Schaltungen verglichen.
- [x] **KW 49 (30. November–6. Dezember)** Die Ergebnisse der ersten Version dokumentiert und den Phasenfehler bei der QFT gezeichnet.
- [ ] **KW 50 (7.–13. Dezember)** Zwei Schaltungen mit und ohne Z-Gatter vergleichen. Nach einem weiteren Hadamard zeigen, wie das Vorzeichen das Messergebnis verändert.
- [ ] **KW 51 (14.–20. Dezember)** Für den Bell-Zustand die vier Amplituden nach Hadamard und nach CNOT nebeneinanderschreiben.
- [ ] **KW 52 (21.–27. Dezember)** Den Winkel in der QFT schrittweise verändern und für `001` den Abstand zur ursprünglichen Ausgabe auftragen.

[Theorie und Praxis (PDF)](docs/Theorie-und-Praxis.pdf) · [LaTeX-Quelle](docs/Theorie-und-Praxis.tex)
