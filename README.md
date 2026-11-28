# KetTrace

*Verify quantum circuit changes and inspect them gate by gate.*

KetTrace ist ein Kommandozeilenwerkzeug in C17 für kleine Quantenschaltungen. `trace` zeigt, wie sich komplexe Amplituden nach jedem Gate ändern. `verify` vergleicht zwei Schaltungen und liefert bei einer Abweichung eine Eingabe für die Fehlersuche. So lässt sich zum Beispiel prüfen, ob die Zerlegung eines kontrollierten Phasengatters die Quantenoperation erhält.

## Projektberichte

Die nummerierten PDF-Berichte in `docs/` halten jeden größeren Umsetzungsschritt mit Motivation, Physik, Code und Prüfergebnissen fest. [Bericht 01 · Grundlagen und Umsetzung](docs/KetTrace-01-Grundlagen-und-Umsetzung.pdf)

## Warum diese erste Version?

Das Projekt begann mit einem C-Experiment für komplexe Zahlen und wurde später als C++-Prototyp weitergeführt. KetTrace greift den `Complex`-Typ aus dem ersten Experiment auf. Zwei `double`-Werte speichern Real- und Imaginärteil. Ein zusammenhängendes Array speichert den Zustand. Die Gate-Funktionen ändern die betroffenen Amplituden direkt. So kannst du die Rechnung auf Papier herleiten und dieselbe Rechnung im Code wiederfinden. Der Simulator verwendet nur die C-Standardbibliothek einschließlich `math.h`. [C-Experiment](test/main.c) · [C++-Prototyp](src/quantum_tensors.hpp) · [C-Simulationskern](src/qubit.c)

Hadamard ist der erste Schritt, weil du den Übergang zur Überlagerung und zurück von Hand prüfen kannst. Nach einem $H$ haben `0` und `1` jeweils Wahrscheinlichkeit $1/2$. Nach einem zweiten $H$ heben sich die Beiträge zur Amplitude von `1` auf. Der Bell-Zustand prüft anschließend, wie sich zwei Qubits und ein kontrolliertes Gate im Array verhalten. Als erster Anwendungsfall kommt die Drei-Qubit-Quanten-Fouriertransformation (QFT) hinzu. Die Tests prüfen ihre komplette Matrix gegen die analytische Formel und vergleichen anschließend eine von Hand geschriebene Gate-Zerlegung sowie eine Variante mit einem absichtlichen Phasenfehler.

OpenQASM 2 dient als Dateiformat, weil sich damit eigene Schaltungen und Exporte aus vorhandenen Werkzeugen über dieselbe Kommandozeile prüfen lassen. Der kleine importierte Sprachumfang hält den Parser überschaubar. Dieselben Prüfbefehle laufen lokal und in GitHub Actions, sodass sich ein abweichendes Ergebnis aus einem Pull Request am eigenen Rechner nachvollziehen lässt.

## Bauen und ausprobieren

Voraussetzung ist ein C17-Compiler. Im Wurzelverzeichnis des Repos mit GCC oder Clang ausführen.

```sh
mkdir -p build
cc -std=c17 -O2 -Wall -Wextra -Wpedantic src/kettrace.c src/qubit.c src/kettrace_qasm.c src/kettrace_verify.c -lm -o build/kettrace
./build/kettrace demo
```

Unter Windows mit MinGW-GCC in PowerShell verwenden.

```powershell
New-Item -ItemType Directory -Force build | Out-Null
gcc -std=c17 -O2 -Wall -Wextra -Wpedantic src/kettrace.c src/qubit.c src/kettrace_qasm.c src/kettrace_verify.c -lm -o build/kettrace.exe
.\build\kettrace.exe demo
```

`demo` zeigt den Start in `|0>` und die Zustände nach einem und nach zwei Hadamard-Gates. Für die QFT eignen sich diese Befehle.

```sh
./build/kettrace verify examples/qft3.qasm examples/qft3-decomposed.qasm
./build/kettrace verify examples/qft3.qasm examples/qft3-phase-error.qasm --json
./build/kettrace trace examples/qft3-phase-error.qasm --input 001
```

Die erste Prüfung meldet `equivalent` und endet mit Statuscode `0`. Die zweite meldet `different` und endet mit `1`. Der Fehlerbericht enthält `trace_input`, hier `001`. Mit dieser Eingabe kannst du beide Schaltungen ausführen und die resultierenden Amplituden vergleichen. Eingabe- und Programmfehler verwenden Statuscode `2` und schreiben eine Meldung auf stderr.

## Unterstützter Umfang

- Der **Import** erwartet `OPENQASM 2.0` und genau ein `qreg`. Die optionale Zeile `include "qelib1.inc"` bezeichnet die eingebauten Gates. Unterstützt werden `h`, `x`, `z`, `rz`, `cx`, `cu1` beziehungsweise `cp` und `swap`. Winkel akzeptieren Zahlen in Radiant und Ausdrücke wie `-pi/8` oder `3*pi/4`. Der Import verarbeitet unitäre Schaltungen mit explizit indizierten Qubits. Unbekannte Anweisungen, darunter Messungen und benutzerdefinierte Gates, liefern einen Fehler mit Zeilennummer.
- `trace` unterstützt bis zu 20 Qubits. Die Bitstrings schreiben `q[0]` ganz rechts. Der Startzustand ist standardmäßig der Nullzustand. `--input` akzeptiert einen Basiszustand oder zwei durch `+` verbundene Bitstrings. Standardmäßig zeigt die Ausgabe bis zu acht Amplituden. Mit `--show` kannst du eine bestimmte auswählen.
- `verify` unterstützt bis zu acht Qubits bei gleicher logischer Qubit-Reihenfolge. Jede Basiseingabe ergibt eine Spalte der unitären Matrix. KetTrace richtet beide Schaltungen anhand der ersten Spalte an einer gemeinsamen globalen Phase aus und verlangt pro Spalte einen euklidischen Abstand von höchstens `1e-9`. Bei einer Abweichung meldet es die erste betroffene Spalte und den phasenbereinigten Abstand für die vorgeschlagene Trace-Eingabe. Bei reinen relativen Phasenfehlern kombiniert es zwei Basiseingaben als Überlagerung.

Die erste Version verwendet dichte Vektoren, weil sich ihre Indizes direkt aus den Basiszuständen ergeben. Für $n$ Qubits enthält ein Vektor $2^n$ Amplituden. Der vollständige Vergleich führt pro Schaltung bis zu $2^n$ Basissimulationen aus und hält jeweils zwei Vektoren im Speicher. Ein nächster Forschungsschritt wäre, diese Methode mit Entscheidungsdiagrammen auf denselben Schaltungspaaren zu vergleichen und Laufzeit sowie Speicherbedarf zu messen.

## Tests

```sh
cc -std=c17 -O2 -Wall -Wextra -Wpedantic -Werror -Isrc test/kettrace_test.c src/qubit.c src/kettrace_qasm.c src/kettrace_verify.c -lm -o build/kettrace_test
./build/kettrace_test
```

Der [GitHub-Actions-Workflow](.github/workflows/kettrace.yml) baut den Simulator und führt die Handrechnungs- und QFT-Tests aus. Die mitgelieferten QFT-Schaltungen können als Vorlage für eigene Regressionstests dienen.

## Referenzen

- Noson S. Yanofsky und Mirco A. Mannucci, *Quantum Computing for Computer Scientists*, Cambridge University Press, 2008. Kapitel 2 behandelt komplexe Vektorräume, Abschnitt 4.3 Messungen und Kapitel 5 Qubits und Quantengatter. [Verlagsseite](https://www.cambridge.org/core/books/quantum-computing-for-computer-scientists/8AEA723BEE5CC9F5C03FDD4BA850C711)
- Andrew W. Cross, Lev S. Bishop, John A. Smolin und Jay M. Gambetta, *Open Quantum Assembly Language*, 2017. Beschreibt OpenQASM 2 und die Gatterbibliothek. [Originalpublikation](https://arxiv.org/abs/1707.03429)
- IBM Quantum, *OpenQASM 2 and the Qiskit SDK*. Dokumentiert den Export mit `qasm2.dump()`. [Dokumentation](https://quantum.cloud.ibm.com/docs/en/qiskit/interoperate-qiskit-qasm2)
- IBM Quantum, *QFTGate*. Gibt die analytische Definition der Quanten-Fouriertransformation an, gegen die der C-Test prüft. [Dokumentation](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.QFTGate)
- Lukas Burgholzer und Robert Wille, *Advanced Equivalence Checking for Quantum Circuits*, 2020. Beschreibt weiterführende Methoden für den Schaltungsvergleich. [Originalpublikation](https://arxiv.org/abs/2004.08420)
