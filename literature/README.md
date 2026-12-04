# Literatur zu Qubi

## Zustandsvektoren und Gatter

**Noson S. Yanofsky und Mirco A. Mannucci, *Quantum Computing for Computer Scientists* (2008).** Zum Nachrechnen des C-Codes sind drei Stellen besonders hilfreich. Abschnitt 2.7 beschreibt das Tensorprodukt, §§ 4.1–4.3 führen vom Zustand zur Messwahrscheinlichkeit und § 5.4 behandelt die Quantengatter. Damit lässt sich etwa die Reihenfolge der vier Amplituden im Bell-Beispiel auf Papier nachvollziehen. [Cambridge University Press](https://doi.org/10.1017/CBO9780511813887)

**Michael A. Nielsen und Isaac L. Chuang, *Quantum Computation and Quantum Information* (Jubiläumsausgabe, 2010).** Kapitel 4 erklärt, wie eine unitäre Operation in Ein-Qubit- und kontrollierte Gatter zerlegt wird. Für die Drei-Qubit-Rechnung in Qubi lohnt sich besonders § 5.1 zur Quanten-Fouriertransformation. Kapitel 8 behandelt Quantenkanäle und wird für die geplante Simulation von Dephasierung wichtig. [Cambridge University Press](https://doi.org/10.1017/CBO9780511976667)

**Daniel M. Greenberger, Michael A. Horne und Anton Zeilinger, *Going Beyond Bell’s Theorem* (1989).** Die Autoren untersuchen, welche Vorhersagen sich bei verschränkten Mehrteilchenzuständen mit Sicherheit treffen lassen. Im Drei-Qubit-Beispiel von Qubi lässt sich eine solche Vorhersage direkt nachrechnen. Zwei X-Messergebnisse legen das dritte fest. [Originalbeitrag, elektronische Fassung von 2007](https://arxiv.org/abs/0712.0921) · [GHZ-Zustand in Qubi](../README.md#der-ghz-zustand)

## Interferenz und Fouriertransformation

**Deny R. Hamel et al., *Direct generation of three-photon polarization entanglement* (2014).** Abbildung 2 zeigt eine optische Messung der Dreierkorrelation. Die Autoren variieren die relative Phase eines GHZ-Zustands und messen alle drei Photonen in der diagonalen Polarisationsbasis. Das entspricht der X-Basis in Qubi. [Nature Photonics](https://doi.org/10.1038/nphoton.2014.218) · [Phasenreihe in Qubi](../README.md#eine-phase-zwischen-000-und-111)

**Norman F. Ramsey, *A Molecular Beam Resonance Method with Separated Oscillating Fields* (1950).** Zwei räumlich getrennte Wechselwirkungszonen machen die dazwischen angesammelte Phase über eine Übergangswahrscheinlichkeit zugänglich. Die Folge `H → Rz(θ) → H` in Qubi zeigt dieses Interferenzprinzip an einem idealen Qubit. [Physical Review](https://doi.org/10.1103/PhysRev.78.695) · [Winkelreihe in Qubi](../README.md#zwischenwinkel)

**Don Coppersmith, *An approximate Fourier transform useful in quantum factoring* (IBM-Bericht RC 19642, 1994).** Coppersmith entwickelt die Fourier-Schaltung und untersucht, was geschieht, wenn kleine Phasendrehungen entfallen. Im Qubi-Beispiel bleibt das Gatter in der Schaltung, sein Winkel ändert sich von π/4 auf π/8. Das ergibt einen einzelnen, genau bekannten Fehler. [Autorenfassung auf arXiv, 2002](https://arxiv.org/abs/quant-ph/0201067) · [Drei-Qubit-Beispiel](../README.md#drei-qubits)

## Numerische Simulation und Schaltungsvergleich

**Sergey Bravyi et al., *Mitigating measurement errors in multiqubit experiments* (2021).** Bei unabhängigen Auslesefehlern schreiben die Autoren die Übergangsmatrix des Registers als Tensorprodukt der Einzelqubit-Matrizen. Für Qubis GHZ-Beispiel genügt die symmetrische Variante, bei der beide Bitwerte mit 1 % Wahrscheinlichkeit vertauscht werden. [Physical Review A](https://doi.org/10.1103/PhysRevA.103.042605) · [Auslesefehler in Qubi](../README.md#ein-prozent-auslesefehler-pro-qubit)

**Tyson Jones, Anna Brown, Ian Bush und Simon C. Benjamin, *QuEST and High Performance Simulation of Quantum Computers* (2019).** Gleichung (1) zeigt, welche beiden Amplituden ein Ein-Qubit-Gatter gemeinsam aktualisiert. Genau diese Indexrechnung findet sich in Qubis C-Schleife. Die Arbeit untersucht außerdem, wie Speicherbedarf und Datenaustausch die Simulation größerer Register begrenzen. [Scientific Reports](https://doi.org/10.1038/s41598-019-47174-9) · [Gatter im C-Code](../src/qubit.c)

**Lukas Burgholzer und Robert Wille, *Advanced Equivalence Checking for Quantum Circuits* (2021).** Qubi kann für kleine Register alle Basiseingänge durchrechnen. Die Autoren untersuchen, wie sich die Umkehrbarkeit der Gatter ausnutzen lässt, um auch größere Schaltungen zu vergleichen. Bei ungleichen Schaltungen kann schon ein geschickt gewählter Eingang den Unterschied zeigen. [IEEE TCAD](https://doi.org/10.1109/TCAD.2020.3032630) · [Offene Autorenfassung](https://arxiv.org/abs/2004.08420)

**Andrew W. Cross, Lev S. Bishop, John A. Smolin und Jay M. Gambetta, *Open Quantum Assembly Language* (2017).** Sprachbeschreibung für die OpenQASM-2-Dateien im Ordner `examples/`. Qubi liest daraus ein Quantenregister und die unterstützten Gatter. [Sprachbeschreibung](https://arxiv.org/abs/1707.03429) · [Schaltungsbeispiele](../examples/)

## Qiskit als Referenz

Im Qiskit SDK lassen sich Schaltungen aufbauen und für einen Zielprozessor übersetzen. Für Qubi sind vor allem die Definition der QFT und der Simulator Aer interessant. Die QFT-Dokumentation verwendet denselben positiven Fourier-Exponenten wie die Rechnung im Skript. Mit Aer lassen sich später auch die Ergebnisse für verrauschte Schaltungen unabhängig gegenrechnen. [Qiskit SDK](https://www.ibm.com/quantum/qiskit) · [QFTGate](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.QFTGate) · [AerSimulator](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html)
