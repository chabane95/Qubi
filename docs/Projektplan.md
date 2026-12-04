# Was ich mit Qubi machen möchte

Qubi soll ein Simulator in C werden, mit dem ich kleine Quantenexperimente selbst entwerfen, durchrechnen und auswerten kann. Am Anfang steht eine physikalische Vorhersage. Am Ende möchte ich angeben können, welche Größe ich messen würde, welchen Wert ich erwarte und wie genau ich ihn aus endlich vielen Messungen bestimmen kann.

Mein Ziel für **Version 1.0** ist eine Untersuchung zu einem Gatterfehler. Zwei Varianten der Quanten-Fouriertransformation liefern für denselben Eingang identische Wahrscheinlichkeiten. Kann ich den veränderten Winkel mit einer anderen Ausleseschaltung erkennen? Wie klein darf die Abweichung werden, wenn ich nur 1.000 Messwiederholungen zur Verfügung habe?

Für die Breite des Simulators setze ich mir zehn Aufgaben. **Acht davon sollen mit Version 1.0 durchgängig lösbar sein.** Die 80 % beziehen sich auf meine Auswahl an Rechenexperimenten. Die übrigen beiden Aufgaben brauchen Messungen während der Schaltung beziehungsweise ein Modell für ein offenes Quantensystem.

| Bereich | Aufgaben für Version 1.0 |
|---|---|
| Einzelne Qubits | Einen reinen Ein-Qubit-Zustand aus zwei Winkeln präparieren. Eine relative Phase durch Interferenz bestimmen. |
| Mehrere Qubits | Für ein Bell-Paar die Korrelation in zwei Messbasen bestimmen. Für einen GHZ-Zustand aus drei Qubits die gemeinsamen Messausgänge auswerten. |
| Algorithmen | Mit einer Grover-Iteration einen markierten Eintrag unter vier Möglichkeiten finden. Mit zwei Auslesequbits eine bekannte Eigenphase von einer Vierteldrehung bestimmen. [Grovers Originalarbeit](https://arxiv.org/abs/quant-ph/9605043) |
| Schaltungsvergleich | Eine Gatterzerlegung auf Äquivalenz prüfen. Einen gezielt eingebauten QFT-Winkelfehler anhand simulierter Messungen nachweisen. |

## Was heute funktioniert

Der C-Kern liest einen Teil von OpenQASM 2 und wendet sieben Gatter direkt auf den Zustandsvektor an. Er berechnet Amplituden und Born-Wahrscheinlichkeiten für bis zu 20 Qubits. Für bis zu acht Qubits vergleicht er zwei unitäre Schaltungen numerisch über alle Basiseingänge. Dabei muss dieselbe globale Phase für jeden Eingang gelten. Wenn der Vergleich scheitert, gibt Qubi einen Eingang aus, an dem sich der Unterschied untersuchen lässt. Die Hadamard- und QFT-Beispiele sind bereits dokumentiert. [Ergebnisse](../README.md) · [C-Kern](../src/qubit.c) · [Schaltungsvergleich](../src/kettrace_verify.c)

## Der Weg zu Version 1.0

| Schritt | Was ich umsetzen möchte | Woran ich das Ergebnis prüfe |
|---|---|---|
| **1 · Interferenz sichtbar machen** | Für den Eingang `0` die Folgen `H → H` und `H → Z → H` mit den vorhandenen Gattern rechnen. In einer Abbildung Amplituden und Wahrscheinlichkeiten gegenüberstellen. | Vor dem letzten Hadamard liefern beide Varianten 50/50. Danach liefert die erste sicher `0`, die zweite sicher `1`. Damit ist die erste Lernversion abgeschlossen. |
| **2 · Schaltungen zusammensetzen** | Zur Zustandspräparation Drehungen um die y- und z-Achse anbieten, Gatterfolgen in C verketten und ihre Umkehrschaltung bilden. Dieselbe Schaltung soll sich aus einer Datei laden oder im Programm aufbauen lassen. Grover-Suche und Phasenschätzung dienen als erste Anwendungen. | Ein Winkeldurchlauf ergibt für `H → Rz(θ) → H` die Kurve $P(1)=\sin^2(\theta/2)$. Die Drei-Qubit-QFT mit anschließender Umkehrung führt jeden der acht Basiseingänge auf sich selbst zurück. |
| **3 · Messungen und Observablen** | Einzelne Qubits in X-, Y- oder Z-Basis auslesen. Exakte Erwartungswerte und Korrelationen berechnen. Wiederholte Präparation und Messung simulieren und die beobachteten Häufigkeiten mit ihrem statistischen Intervall ausgeben. | Für das Bell-Paar $\lvert\Phi^+\rangle$ sind die einzelnen Z-Erwartungswerte null, die ZZ-Korrelation ist +1. Beim Zustand nach einem Hadamard schwankt die beobachtete Häufigkeit für `1` um ½. Derselbe Zufallsstartwert reproduziert dieselbe Stichprobe. |
| **4 · Einen Gatterfehler nachweisen** | Eine QFT mit verändertem Winkel ausführen, dann die ideale inverse QFT anhängen. Winkel, Eingang, Anzahl der Wiederholungen und Ausgangshäufigkeiten gemeinsam speichern. | Für den Eingang `001` und den vorhandenen Winkelfehler von $-\pi/8$ muss am Ausgang `101` eine Wahrscheinlichkeit von rund 3,81 % auftreten. Bei korrektem Winkel kehrt die Schaltung sicher zu `001` zurück. |

Für den letzten Schritt lässt sich „erkennbar“ präzise definieren. Im idealen Modell weist schon ein einziges Ergebnis `101` den hier untersuchten Fehler nach. Pro Durchlauf tritt es mit $p=\sin^2(\delta/2)$ auf, wobei $\delta$ die Abweichung vom Sollwinkel ist. Bei $N$ unabhängigen Wiederholungen beträgt die Chance auf mindestens einen Nachweis $1-(1-p)^N$. Für 1.000 Wiederholungen liegt die 95-%-Nachweisgrenze mit dieser Auslese bei rund 6,27° Abweichung vom Sollwinkel. Diese Vorhersage möchte ich mit den simulierten Häufigkeiten vergleichen.

Zur Version 1.0 gehört für jede der acht Aufgaben eine kleine Beispielschaltung mit einer von Hand prüfbaren Vorhersage. Winkelreihen und Stichproben sollen sich als CSV mit Zufallsstartwert speichern lassen, damit sich eine veröffentlichte Abbildung aus denselben Daten erneut erzeugen lässt.

## Fortgeschrittener Ausbau

- **Messungen innerhalb einer Schaltung.** Das Ergebnis einer projektiven Messung speichern, den Zustand entsprechend aktualisieren und spätere Gatter vom gemessenen Bit abhängig machen. Ein Anwendungsbeispiel ist die Teleportation eines Qubits. Für jeden der vier möglichen Messausgänge muss nach der passenden Korrektur wieder der Eingangszustand am Zielqubit vorliegen. [Teleportationsprotokoll von Bennett et al.](https://doi.org/10.1103/PhysRevLett.70.1895)
- **Ein physikalisches Rauschmodell.** Mit reiner Dephasierung anfangen. In einem Ramsey-Versuch soll der Interferenzkontrast wie $e^{-t/T_2}$ abfallen, während die Besetzungen während der Dephasierung konstant bleiben. Dafür bietet sich eine Dichtematrix für wenige Qubits an. Sie speichert $4^n$ komplexe Zahlen, der bisherige Zustandsvektor nur $2^n$. Erst danach würde ich untersuchen, wie sich die Nachweisgrenze für den QFT-Fehler unter Rauschen verschiebt.
- **Numerische Grenzen bestimmen.** Für feste Schaltungsfamilien Laufzeit, Speicherbedarf und Abweichung von der analytischen Lösung messen. Ausgewählte Ergebnisse unabhängig mit Qiskit Aer gegenrechnen. Die Simulation selbst bleibt in C, Python übernimmt Abbildungen und Auswertung. [Simulationsverfahren in Qiskit Aer](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html)

## Wann ein zweites Repository sinnvoll wird

Die Experimente zu Interferenz, Messung und Gatterfehlern gehören zu Qubi. An ihnen lässt sich prüfen, was der Simulator leistet. Ein eigenes Repository würde ich für eine Anwendung mit einer eigenen physikalischen Frage anlegen. Ein Beispiel ist die Zeitentwicklung einer Spinkette im transversalen Ising-Modell. Dort würden Modell, Anfangszustände, Referenzrechnung und Magnetisierungskurven liegen. Die Anwendung könnte eine veröffentlichte Qubi-Version für die Schaltungssimulation verwenden.
