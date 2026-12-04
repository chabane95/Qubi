# Was ich mit Qubi untersuchen möchte

Bei meiner Fourier-Schaltung mit drei Qubits kann ich einen Gatterwinkel von π/4 auf π/8 ändern, und für den Eingang `001` haben hinterher alle acht Ausgänge immer noch dieselbe Wahrscheinlichkeit. In den Amplituden sehe ich den Fehler sofort. Mich interessiert, wie ich ihn auch in den Messergebnissen erkennen kann. [Die beiden Rechnungen](../README.md#drei-qubits)

## Der nächste Versuch

Beim einzelnen Qubit genügt ein Vorzeichenwechsel zwischen zwei Hadamard-Gattern. Ohne Z-Gatter ergibt die Rechnung am Ende `0` mit Wahrscheinlichkeit eins, mit Z-Gatter ergibt sie `1`. [Relative Phase am einzelnen Qubit](../README.md#eine-relative-phase-sichtbar-machen)

Als Nächstes will ich das Z-Gatter durch eine Drehung $R_z(\theta)$ ersetzen und den Winkel von 0 bis π variieren. Dann sollte die Wahrscheinlichkeit für `1` von null auf eins steigen, gemäß $P(1)=\sin^2(\theta/2)$. Die beiden bisherigen Rechnungen liefern die Endpunkte. Für den Vergleich mit der Formel will ich auch die Zwischenwerte aus Qubi auftragen.

## Zurück zur Fourier-Schaltung

Für den Versuch mit drei Qubits brauche ich die inverse Fourier-Schaltung. Die möchte ich aus der vorhandenen Schaltung erzeugen, indem ich die Gatterfolge umkehre und die Winkel der Phasengatter negiere. Hänge ich diese ideale Rücktransformation an die veränderte Schaltung an, erwarte ich für den Winkel π/8 in rund 3,81 % der Fälle den Ausgang `101`. Mit dem ursprünglichen Winkel sollte jeder Durchlauf zum Eingang `001` zurückführen.

Bislang berechnet Qubi die Wahrscheinlichkeiten direkt aus dem Zustandsvektor. Für Version 1.0 möchte ich auch einzelne Messungen aus diesen Wahrscheinlichkeiten ziehen und zählen können. Dann kann ich untersuchen, wie oft ich einen kleinen Winkelfehler bei 1.000 Wiederholungen überhaupt entdecke. Die Rechnung mit dem Zustandsvektor gibt mir dafür den Vergleichswert.

## Weitere Schaltungen

Mit einer frei wählbaren Messbasis möchte ich zuerst die Korrelationen eines Bell-Paars untersuchen. Für drei Qubits bietet sich der GHZ-Zustand an. Als Beispiele für Algorithmen interessieren mich die Grover-Suche unter vier Einträgen und die Phasenschätzung mit zwei Auslesequbits. [Grovers Originalarbeit](https://arxiv.org/abs/quant-ph/9605043)

Später möchte ich untersuchen, wie sich die Interferenz bei Dephasierung abschwächt. Ein erster Vergleich wäre der Abfall des Kontrasts mit $e^{-t/T_2}$ in einem Ramsey-Versuch. Für die Teleportation eines Qubits fehlt noch eine andere Funktion. Hier muss eine Messung mitten in der Schaltung möglich sein, damit ihr Ergebnis die anschließende Korrektur am Zielqubit bestimmt. [Teleportationsprotokoll von Bennett et al.](https://doi.org/10.1103/PhysRevLett.70.1895)
