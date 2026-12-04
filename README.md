# Qubi

Für die erste Version wollte ich ein einzelnes Qubit in C selbst durchrechnen. Ich speichere dafür zwei komplexe Amplituden und wende die Gatter direkt auf diese beiden Werte an.

| Qubit startet bei 0 | Wahrscheinlichkeit für 0 | Wahrscheinlichkeit für 1 |
|---|---:|---:|
| Vor dem ersten Gatter | 100 % | 0 % |
| Nach einem Hadamard-Gatter | 50 % | 50 % |
| Nach dem zweiten Hadamard-Gatter | 100 % | 0 % |

Beim zweiten Hadamard heben sich die beiden Beiträge zur Amplitude von `|1⟩` auf.

Mit drei Qubits habe ich zwei Schaltungen für dieselbe Quanten-Fouriertransformation (QFT) verglichen. Das Original und meine Zerlegung stimmen bis auf eine globale Phase überein. Ändere ich einen Winkel von π/4 auf π/8, unterscheiden sich die Amplituden schon bei der Eingabe `001`. [Die drei Schaltungen](examples/)

## Wochenplan

- [x] **KW 48 (23.–29. November)** Ein Qubit in C durchgerechnet und die beiden QFT-Schaltungen verglichen.
- [x] **KW 49 (30. November–6. Dezember)** Die Ergebnisse der ersten Version dokumentiert.
- [ ] **KW 50 (7.–13. Dezember)** Zwei Schaltungen mit und ohne Z-Gatter vergleichen. Nach einem weiteren Hadamard zeigen, wie das Vorzeichen das Messergebnis verändert.
- [ ] **KW 51 (14.–20. Dezember)** Für den Bell-Zustand die vier Amplituden nach Hadamard und nach CNOT nebeneinanderschreiben.
- [ ] **KW 52 (21.–27. Dezember)** Den Winkel in der QFT schrittweise verändern und für `001` den Abstand zur ursprünglichen Ausgabe auftragen.

[Erste Version mit Herleitung und Quellen (PDF)](docs/KetTrace-01-Grundlagen-und-Umsetzung.pdf) · [Ergebnisse und Wochenplan (PDF)](docs/02-Ergebnisse-und-Wochenplan.pdf)
