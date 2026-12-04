# Was ich mit Qubi untersuchen möchte

Der Ausgangspunkt ist ein Register im Zustand $\lvert\psi_0\rangle$. Für eine Folge von Gattern $G_1,\ldots,G_m$ berechne ich die Wahrscheinlichkeit jeder möglichen Ausgabe $x$ in der Rechenbasis,

$$
p(x)=\bigl|\langle x\rvert G_m\cdots G_1\lvert\psi_0\rangle\bigr|^2.
$$

Bei meiner Fourier-Schaltung mit drei Qubits kann ich einen Gatterwinkel von π/4 auf π/8 ändern, und für den Eingang `001` haben hinterher alle acht Ausgänge immer noch dieselbe Wahrscheinlichkeit. In den Amplituden sehe ich den Fehler sofort. Mich interessiert, wie ich ihn auch in den Messergebnissen erkennen kann. [Die beiden Rechnungen](../README.md#drei-qubits)

## Interferenz am einzelnen Qubit

Beim einzelnen Qubit genügt ein Vorzeichenwechsel zwischen zwei Hadamard-Gattern. Ohne Z-Gatter ergibt die Rechnung am Ende `0` mit Wahrscheinlichkeit eins, mit Z-Gatter ergibt sie `1`. [Relative Phase am einzelnen Qubit](../README.md#eine-relative-phase-sichtbar-machen)

Für die Winkel dazwischen habe ich $R_z(\theta)$ eingesetzt. Nach dem zweiten Hadamard folgt die Wahrscheinlichkeit für `1` der Kurve $\sin^2(\theta/2)$. Bei einem Drittel von π ergibt Qubi 25 %, bei zwei Dritteln 75 %. [Die 13 berechneten Punkte](../README.md#zwischenwinkel)

## Zurück zur Fourier-Schaltung

Für den Versuch mit drei Qubits brauche ich die inverse Fourier-Schaltung. Die möchte ich aus der vorhandenen Schaltung erzeugen, indem ich die Gatterfolge umkehre und die Winkel der Phasengatter negiere. Hänge ich diese ideale Rücktransformation an die veränderte Schaltung an, erwarte ich für den Winkel π/8 in rund 3,81 % der Fälle den Ausgang `101`. Mit dem ursprünglichen Winkel sollte jeder Durchlauf zum Eingang `001` zurückführen.

Bislang berechnet Qubi die Wahrscheinlichkeiten direkt aus dem Zustandsvektor. Für Version 1.0 möchte ich einzelne Messergebnisse ziehen und zählen können. Am Ende soll ein Diagramm zeigen, welchen Winkelfehler ich bei 1.000 Wiederholungen in 95 % der Versuche erkenne. Die genaue Wahrscheinlichkeit aus dem Zustandsvektor gibt mir dafür den Vergleichswert.

## Weitere Schaltungen

Mit einer frei wählbaren Messbasis möchte ich zuerst die Korrelationen eines Bell-Paars untersuchen. Für drei Qubits bietet sich der GHZ-Zustand an. Als Beispiele für Algorithmen interessieren mich die Grover-Suche unter vier Einträgen und die Phasenschätzung mit zwei Auslesequbits. [Grovers Originalarbeit](https://arxiv.org/abs/quant-ph/9605043)

Für die Teleportation eines Qubits fehlt noch eine andere Funktion. Hier muss eine Messung mitten in der Schaltung möglich sein, damit ihr Ergebnis die anschließende Korrektur am Zielqubit bestimmt. [Teleportationsprotokoll von Bennett et al.](https://doi.org/10.1103/PhysRevLett.70.1895)

## Wenn das Qubit seine Phase verliert

Ein konstanter Winkelfehler verschiebt die Interferenzkurve. Bei reiner Dephasierung nimmt ihr Kontrast ab. Um beides in derselben Rechnung zu untersuchen, möchte ich den Zustand kleiner Register als Dichtematrix fortschreiben und den Ramsey-Kontrast mit $e^{-t/T_2}$ vergleichen. Mich interessiert dann, welche Messbasis die ideale und die fehlerhafte Schaltung noch unterscheiden kann. Die Spurdistanz der beiden Ausgangszustände gibt an, wie weit ihre Ergebnisverteilungen bei optimaler Messung auseinanderliegen können. Damit kann ich beurteilen, wie viel Information eine einfache Ausleseschaltung erfasst. [Nielsen und Chuang, Kapitel 8 und 9](https://doi.org/10.1017/CBO9780511976667)

Für diese Erweiterung bieten sich zwei unabhängige Gegenrechnungen an. Beim einzelnen Qubit kenne ich die analytische Lösung. Für mehrere Qubits kann ich dieselbe Schaltung mit demselben Rauschmodell in Qiskit Aer auswerten. [Quellen zu Simulation und Interferenz](../literature/README.md) · [Simulationsverfahren in Qiskit Aer](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html)

Eine spätere Anwendung wäre die Magnetisierung einer kurzen Ising-Spinkette im transversalen Feld. Ihre Zeitentwicklung lässt sich durch eine Folge von Gattern annähern. Für wenige Spins kann ich den Hamiltonoperator auch direkt diagonalisieren. So hätte ich eine Referenzkurve für die Magnetisierung und könnte getrennt untersuchen, welcher Fehler vom endlichen Zeitschritt stammt und welcher von einem ungenauen Gatterwinkel.
