# Qubi

Qubi simuliert ideale Quantenschaltungen in C. Für einen gewählten Eingang kann ich nach jedem Gatter die komplexen Amplituden und die daraus berechneten Messwahrscheinlichkeiten ablesen. So lassen sich bis zu 20 Qubits verfolgen. Bei bis zu acht Qubits kann ich außerdem für alle Basiseingänge prüfen, ob zwei Gatterfolgen bis auf eine gemeinsame globale Phase dieselbe Wirkung haben.

Mit Qubi möchte ich kleine Quantenexperimente von der Rechnung auf Papier bis zur simulierten Messung selbst durchführen. Mich interessiert besonders, wie sich ein Fehler in einer Gatterfolge nachweisen lässt, wenn bei der Messung am Ende nur Nullen und Einsen herauskommen. [Projektziel und Implementierungsplan](docs/Projektplan.md)

## Ein Qubit, zweimal Hadamard

Für die erste Version habe ich ein Qubit als zwei komplexe Zahlen gespeichert. Das Hadamard-Gatter bildet aus diesen Amplituden eine Summe und eine Differenz. Im C-Code steht dafür dieselbe Rechnung wie auf dem Papier.

$$
(\alpha,\beta)\longmapsto
\left(\frac{\alpha+\beta}{\sqrt{2}},\frac{\alpha-\beta}{\sqrt{2}}\right).
$$

![Wahrscheinlichkeiten für 0 und 1. Am Anfang liegt der Zustand bei 0, nach dem ersten Hadamard sind beide Ausgänge gleich wahrscheinlich, nach dem zweiten liegt er wieder bei 0.](figures/hadamard.png)

Nach dem ersten Hadamard sind beide Amplituden gleich groß und haben dasselbe Vorzeichen. Beim zweiten Hadamard ist ihre Differenz null. So verschwindet die Wahrscheinlichkeit für `1`. [Rechnung in C](src/qubit.c) · [Abbildung aus der Programmausgabe](scripts/hadamard.py)

Eine Drehung $R_z(\theta)$ zwischen den beiden Hadamard-Gattern macht den Einfluss der Phase messbar. Dann gilt $P(1)=\sin^2(\theta/2)$. Auch Verschränkung lässt sich mit Qubi untersuchen. Ein Hadamard und ein CNOT erzeugen aus `00` den Bell-Zustand $(|00\rangle+|11\rangle)/\sqrt{2}$. Bei einer Messung sind `00` und `11` die einzigen möglichen Ergebnisse, beide mit 50 % Wahrscheinlichkeit.

## Drei Qubits, gleiche Wahrscheinlichkeiten und verschiedene Phasen

Für die Quanten-Fouriertransformation (QFT) habe ich zwei Gatterfolgen verglichen. Das Original und meine Zerlegung stimmen bis auf eine globale Phase überein. In einer dritten Variante habe ich einen kontrollierten Phasenwinkel von π/4 auf π/8 geändert. Die Abbildung zeigt, was sich dadurch für den Eingang `001` ändert. [Die drei Schaltungen](examples/)

![Oben liegen die Wahrscheinlichkeiten beider QFT-Varianten für alle acht Ausgänge bei 12,5 %. Unten ist die Phasendifferenz für Bitfolgen mit Endziffer 1 gleich −π/8, sonst null.](figures/qft-phase.png)

Alle acht Ausgänge bleiben gleich wahrscheinlich. Bei den vier Bitfolgen, die auf `1` enden, verschiebt sich jedoch die Phase um −22,5°. Als Bezug für die Phase dient in beiden Schaltungen die Amplitude von `000`. [Auswertung in Python](scripts/qft_phase.py)

## Ziele

- [x] **Ein Qubit selbst durchrechnen.** Der C-Code berechnet die Amplituden nach jedem Gatter. Zwei Hadamard-Gatter führen den Anfangszustand `0` wieder in `0` über.
- [ ] **Eine relative Phase messbar machen.** Als Nächstes will ich für den Eingang `0` die Folgen `H → H` und `H → Z → H` nebeneinander darstellen. Vor dem letzten Hadamard erwarte ich in beiden Fällen 50/50, danach einmal sicher `0` und einmal sicher `1`.

[Begleitender Projektartikel](https://doktorchabane.org/blog/qubi-quantenschaltungen/) · [Theorie und Praxis (PDF)](docs/Theorie-und-Praxis.pdf) · [LaTeX-Quelle](docs/Theorie-und-Praxis.tex)
