# Qubi

Qubi ist ein Zustandsvektorsimulator für Quantenschaltungen, geschrieben in C. Ich untersuche damit, wie sich ein Fehler in einem Gatter bis zur Messung auswirkt. Bei meiner Fourier-Schaltung ändern sich zum Beispiel vier der acht Phasen, obwohl alle Ausgänge gleich wahrscheinlich bleiben. Mein Ziel ist, für solche Fälle eine Messung zu finden, die den Fehler verrät, und ihre Nachweisgrenze zu berechnen.

Für ideale Schaltungen mit bis zu 20 Qubits gibt Qubi nach jedem Gatter die komplexen Amplituden und ihre Messwahrscheinlichkeiten aus. Bei bis zu acht Qubits kann ich zwei Gatterfolgen für alle Basiseingänge vergleichen. Dabei berücksichtigt Qubi die gemeinsame globale Phase. [Projektplan](docs/Projektplan.md) · [Literatur zu den Rechnungen](literature/README.md)

## Ein Qubit, zweimal Hadamard

Ein einzelnes Qubit speichere ich als zwei komplexe Amplituden $\alpha$ und $\beta$. Das Hadamard-Gatter $H$ bildet daraus $(\alpha+\beta)/\sqrt{2}$ und $(\alpha-\beta)/\sqrt{2}$. Für den Start in `0` sind nach dem ersten Hadamard beide Amplituden gleich. Beim zweiten verschwindet ihre Differenz, und das Qubit kehrt in den Zustand `0` zurück. [Rechnung in C](src/qubit.c) · [Auswertung](scripts/hadamard.py)

![Wahrscheinlichkeiten für 0 und 1. Am Anfang liegt der Zustand bei 0, nach dem ersten Hadamard sind beide Ausgänge gleich wahrscheinlich, nach dem zweiten liegt er wieder bei 0.](figures/hadamard.png)

## Eine relative Phase sichtbar machen

Für die zweite Rechnung habe ich zwischen die beiden Hadamard-Gatter ein Z-Gatter gesetzt. Es ändert nur das Vorzeichen von $\beta$. Vor dem letzten Hadamard steht deshalb einmal $(\lvert 0\rangle+\lvert 1\rangle)/\sqrt{2}$ und einmal $(\lvert 0\rangle-\lvert 1\rangle)/\sqrt{2}$. An dieser Stelle würde eine Messung in beiden Fällen zu gleichen Teilen `0` und `1` liefern.

![Vergleich der beiden Simulationen. Vor dem letzten Hadamard wechselt das Z-Gatter das Vorzeichen der Amplitude von 1. Nach dem Hadamard steigt dadurch die Wahrscheinlichkeit für 1 von 0 auf 100 Prozent.](figures/relative-phase.png)

Nach dem letzten Hadamard liefert die Schaltung ohne Z sicher `0`, die mit Z sicher `1`. Das Minuszeichen entspricht einer relativen Phase von π. Es entscheidet hier darüber, an welchem Ausgang sich die beiden Amplituden addieren. [Schaltung ohne Z](examples/hh.qasm) · [Schaltung mit Z](examples/hzh.qasm) · [Auswertung](scripts/relative_phase.py)

### Zwischenwinkel

Für die Zwischenwinkel habe ich das Z-Gatter durch eine Drehung $R_z(\theta)$ ersetzt. Der Eingang ist wieder `0`. Bei 15° Schrittweite ergeben sich 13 Rechnungen von 0 bis π. Die Punkte zeigen die von Qubi ausgegebene Wahrscheinlichkeit für `1` nach dem zweiten Hadamard. Die Linie ist die Vorhersage $P(1)=\sin^2(\theta/2)$.

![Wahrscheinlichkeit für 1 nach der Folge H, Rz, H. Die 13 berechneten Punkte liegen auf der Sinusquadratkurve. Bei π/3, π/2 und 2π/3 liegt die Wahrscheinlichkeit bei 25, 50 und 75 Prozent.](figures/phase-sweep.png)

Bei 60° ergibt sich für `1` eine Wahrscheinlichkeit von 25 %, bei 90° sind es 50 % und bei 120° sind es 75 %. Über alle 13 Winkel beträgt die größte absolute Abweichung der auf neun signifikante Stellen ausgegebenen Werte von der Kurve rund $4{,}49\cdot10^{-10}$. [Schaltung für 60°](examples/hrzh.qasm) · [Berechnete Werte (CSV)](data/phase-sweep.csv) · [Auswertung](scripts/phase_sweep.py)

## Das Bell-Paar

Ein Hadamard auf `q[0]` und ein CNOT von `q[0]` nach `q[1]` erzeugen aus `00` das Bell-Paar $\lvert\Phi^+\rangle=(\lvert 00\rangle+\lvert 11\rangle)/\sqrt{2}$. In der Z-Basis liefert jedes Qubit für sich mit gleicher Wahrscheinlichkeit `0` oder `1`. Kenne ich aber das Ergebnis eines Qubits, steht das des anderen fest. Das gilt auch, wenn ich beide in der X-Basis messe. Dort heißen die beiden möglichen Ergebnisse $+$ und $-$.

![Gemeinsame Wahrscheinlichkeiten des Bell-Paars. In gleicher Basis sind nur die beiden Diagonalfelder mit je 50 Prozent besetzt. Bei verschiedenen Basen tragen alle vier Felder je 25 Prozent.](figures/bell-bases.png)

Für jede der vier Basiswahlen präpariere ich dasselbe Bell-Paar neu. Die Zeile gibt das Ergebnis von `q[1]` an, die Spalte das von `q[0]`. Für die X-Messung setze ich direkt vor das Auslesen ein Hadamard auf das jeweilige Qubit. Wähle ich X nur auf einer Seite, sind alle vier Paare gleich wahrscheinlich. Aus dem Ergebnis eines Qubits lässt sich dann das andere nicht mehr vorhersagen. [Bell-Schaltung](examples/bell.qasm) · [Berechnete Wahrscheinlichkeiten (CSV)](data/bell-bases.csv) · [Auswertung](scripts/bell_bases.py)

## Der GHZ-Zustand

Für drei Qubits erweitere ich die Bell-Schaltung um ein zweites CNOT. Die Kontrolle bleibt `q[0]`, das neue Ziel ist `q[2]`. Aus `000` entsteht so der Zustand $(\lvert 000\rangle+\lvert 111\rangle)/\sqrt{2}$. Bei einer Messung aller drei Qubits in Z berechnet Qubi für `000` und `111` jeweils 50 %.

![Gemeinsame Wahrscheinlichkeiten des GHZ-Zustands. In Z treten nur 000 und 111 auf. In X haben die vier Tripel mit einer geraden Anzahl von Minuszeichen je 25 Prozent Wahrscheinlichkeit.](figures/ghz-bases.png)

In der X-Basis treten vier Tripel auf, jedes mit 25 %. Betrachte ich nur zwei Qubits, sind alle vier Vorzeichenpaare gleich wahrscheinlich. Kenne ich beide Vorzeichen, steht das dritte fest. Sind die beiden gleich, ist das dritte `+`. Sind sie verschieden, ist es `−`. Das Produkt aller drei Vorzeichen ist also bei jeder Messung $+1$. [GHZ-Schaltung](examples/ghz.qasm) · [Berechnete Wahrscheinlichkeiten (CSV)](data/ghz-bases.csv) · [Auswertung](scripts/ghz_bases.py)

### Eine Phase zwischen 000 und 111

Nach den beiden CNOT-Gattern drehe ich `q[0]` mit $R_z(\varphi)$. Dadurch erhält der Anteil $\lvert 111\rangle$ gegenüber $\lvert 000\rangle$ die Phase $\varphi$. In Z haben beide weiterhin je 50 % Wahrscheinlichkeit. Um die Phase zu sehen, messe ich alle drei Qubits in X und multipliziere ihre Vorzeichen.

![Mittelwert des Produkts der drei X-Messergebnisse über eine volle Periode. Die 25 Qubi-Punkte liegen auf der Kosinuskurve, mit einem Minimum bei π und Nulldurchgängen bei π/2 und 3π/2.](figures/ghz-phase.png)

Jeder Punkt fasst die acht von Qubi berechneten Wahrscheinlichkeiten bei einer Phase zusammen. Bei $\varphi=\pi/3$ ist das Produkt mit 75 % Wahrscheinlichkeit positiv und mit 25 % negativ. Sein Mittelwert ist also $0{,}75-0{,}25=0{,}5$. Bei $\pi/2$ sind beide Vorzeichen gleich wahrscheinlich, bei $\pi$ ist das Produkt immer negativ. Über die ganze Periode folgt der Mittelwert $\langle X\otimes X\otimes X\rangle=\cos\varphi$. [Werte für alle 25 Phasen (CSV)](data/ghz-phase.csv) · [Auswertung](scripts/ghz_phase.py)

### Das Vorzeichen der GHZ-Phase

Für $+\pi/3$ und $-\pi/3$ ergibt die Messung aller drei Qubits in X denselben Mittelwert $1/2$. Lese ich `q[2]` in Y aus und die beiden anderen weiter in X, bekomme ich $+\sqrt{3}/2$ und $-\sqrt{3}/2$. Für die Y-Messung genügen zwei Gatter vor dem Auslesen, erst $R_z(-\pi/2)$, dann ein Hadamard.

![Links die Qubi-Werte für XXX und YXX im Vergleich zu Kosinus und Sinus. Rechts die Wahrscheinlichkeit einer richtigen Vorzeichenentscheidung bei 1.000 YXX-Messungen. Sie erreicht 95 Prozent bei einem Phasenbetrag von 2,98 Grad.](figures/ghz-sign.png)

Wie nahe an null lassen sich die beiden Phasen noch unterscheiden? Ich nehme zwei gleich wahrscheinliche Möglichkeiten $+a$ und $-a$ an und präpariere den Zustand für jede der 1.000 Messungen neu. Die Mehrheit der Vorzeichenprodukte entscheidet, bei Gleichstand ein fairer Münzwurf. Im idealen Modell liegt die **95-%-Grenze bei einem Phasenbetrag von 2,9803°**. Bei 2° ist die Entscheidung in 86,51 % der Reihen richtig, bei 3° in 95,11 %. Die Prozentwerte sind aus der Binomialverteilung berechnet. [Daten](data/ghz-sign.csv) · [Schaltung und Auswertung](scripts/ghz_sign.py) · [Binomialrechnung](scripts/ghz_sign_stats.py)

### Ein Prozent Auslesefehler pro Qubit

Bei einem Phasenbetrag von 3° liefern 1.000 ideale YXX-Messungen in 95,11 % der Reihen das richtige Vorzeichen. Wird jedes Qubit unabhängig mit 1 % Wahrscheinlichkeit falsch abgelesen, sinkt der Anteil auf 94,04 %. Für 95 % richtige Entscheidungen steigt der nötige Phasenbetrag **von 2,9803° auf 3,1667°**, also um **0,1864° (6,25 %)**.

![Erfolgswahrscheinlichkeit der Vorzeichenentscheidung bei 1.000 Messungen. Die Kurve für 1 Prozent Auslesefehler pro Qubit erreicht die 95-Prozent-Linie bei 3,1667 Grad, die ideale Kurve bei 2,9803 Grad.](figures/ghz-readout.png)

In der Rechnung kann jedes ausgelesene Bit von 0 auf 1 oder von 1 auf 0 kippen. Ein einzelner Fehler kehrt das Vorzeichenprodukt um, zwei Fehler heben sich auf, drei kehren es wieder um. Damit kehrt die Auslese das Produkt in 2,9404 % der Einzelmessungen um. Der Mittelwert des abgelesenen Produkts beträgt $0{,}941192\,\sin\varphi$. [Berechnete Werte (CSV)](data/ghz-readout.csv) · [Auswertung](scripts/ghz_readout.py)

## Drei Qubits

Für die Quanten-Fouriertransformation (QFT) habe ich die ursprüngliche Gatterfolge mit einer Zerlegung verglichen. Beide stimmen bis auf eine globale Phase überein. Ändere ich im Original einen kontrollierten Phasenwinkel von π/4 auf π/8, ergibt sich für den Eingang `001` folgendes Bild. [QFT](examples/qft3.qasm) · [Zerlegung](examples/qft3-decomposed.qasm) · [Geänderter Winkel](examples/qft3-phase-error.qasm)

![QFT für die Eingabe 001. Oben liegen die Ausgangswahrscheinlichkeiten beider Schaltungen bei jeweils einem Achtel. Unten beträgt die Phasendifferenz für ungerade Indizes minus 22,5 Grad und für gerade Indizes null.](figures/qft-phase.png)

Alle acht Ausgänge haben in beiden Rechnungen eine Wahrscheinlichkeit von 12,5 %. Bei den vier Bitfolgen mit einer `1` am Ende verschiebt sich die Phase um −22,5°, bezogen auf die Amplitude von `000`. [Auswertung](scripts/qft_phase.py)

### Auslesen mit der inversen QFT

An beide Schaltungen habe ich dieselbe ideale inverse QFT angehängt. Mit `--uncompute examples/qft3.qasm` führt Qubi die Gatter der ursprünglichen QFT rückwärts aus und kehrt die Winkel ihrer kontrollierten Phasengatter um. Bei der idealen Schaltung landet die gesamte Wahrscheinlichkeit wieder beim Eingang `001`.

![Wahrscheinlichkeiten nach der inversen QFT für alle acht Bitfolgen. Mit dem Winkelfehler sinkt die Wahrscheinlichkeit für 001 von 100 auf 96,19 Prozent. Bei 101 steigt sie von null auf 3,81 Prozent.](figures/qft-echo.png)

Mit dem geänderten Winkel π/8 berechnet Qubi für `001` noch 96,19 %. Die restlichen 3,81 % entfallen auf `101`. Ein einziges Messergebnis `101` würde den Fehler in dieser idealisierten Rechnung verraten. Ein Ergebnis `001` ist mit beiden Schaltungen vereinbar. [Alle acht Ausgänge (CSV)](data/qft-echo.csv) · [Auswertung mit Qubi](scripts/qft_echo.py)

### Nachweis mit 1.000 Messungen

Wie weit muss der Gatterwinkel von seinem Sollwert 45° abweichen, damit in 95 % der Reihen mindestens einmal `101` auftaucht? Für jeden Winkel habe ich mit Qubi die Wahrscheinlichkeit für `101` berechnet und daraus 5.000 Reihen zu je 1.000 unabhängigen Messungen simuliert. Der Eingang ist bei jeder Messung wieder `001`.

![Nachweis eines Winkelfehlers bei 1.000 Messungen. Die Häufigkeit der Reihen mit mindestens einem Treffer 101 steigt mit dem Betrag der Winkelabweichung. Die theoretische Kurve erreicht 95 Prozent bei 6,27 Grad.](figures/qft-detection.png)

Im idealen Modell liegt die **95-%-Nachweisgrenze bei 6,2704° Abweichung vom Sollwinkel**. Am Grenzwinkel beträgt die Chance auf `101` pro Messung nur 0,2991 %. In der Simulation trat `101` in 4.767 der 5.000 Reihen mindestens einmal auf (95,34 %). In den übrigen 233 Reihen blieb der Fehler unentdeckt. [Ergebnisse je Winkel (CSV)](data/qft-detection.csv) · [Simulation](scripts/qft_detection.py)

### Wie viel bringen mehr Messungen?

Bei 100 Messungen pro Reihe muss der Winkel um rund 19,78° vom Sollwert abweichen, damit in 95 % der Reihen mindestens einmal `101` auftritt. Bei 1.000 Messungen genügen 6,27°, bei 10.000 sind es 1,98°. In allen drei Fällen startet die Schaltung in `001`, und die inverse QFT ist ideal.

![Nachweiswahrscheinlichkeit für den Ausgang 101 bei 100, 1.000 und 10.000 Messungen. Je größer die Messzahl, desto kleiner ist der Winkelfehler, bei dem die Kurve 95 Prozent erreicht.](figures/qft-shot-comparison.png)

Die Linien zeigen die Rechnung, die Punkte jeweils 5.000 simulierte Reihen. Bei einem festen Fehler von 5° enthielten mit 100 Messungen nur 861 Reihen einen Treffer. Mit 1.000 Messungen waren es 4.278, mit 10.000 alle 5.000. Für kleine Winkel wächst die Trefferwahrscheinlichkeit pro Messung quadratisch mit dem Fehler. Für einen halb so großen Winkelfehler brauche ich deshalb ungefähr viermal so viele Messungen. [Ergebnisse für alle drei Messzahlen (CSV)](data/qft-shot-comparison.csv) · [Auswertung mit der Option `--compare-shots`](scripts/qft_detection.py)

## Stand

- [x] Ein Qubit mit zwei Hadamard-Gattern durchgerechnet.
- [x] Eine relative Phase von π mit einem weiteren Hadamard sichtbar gemacht.
- [x] Die Zwischenwinkel von 0 bis π durchgerechnet und mit $P(1)=\sin^2(\theta/2)$ verglichen.
- [x] Den QFT-Winkelfehler mit der idealen Rücktransformation am Ausgang `101` sichtbar gemacht.
- [x] Die 95-%-Nachweisgrenze für 1.000 Messungen berechnet und mit simulierten Messreihen verglichen.
- [x] Die Nachweisgrenzen bei 100, 1.000 und 10.000 Messungen verglichen.
- [x] Die Korrelationen eines Bell-Paars in der X- und in der Z-Basis berechnet.
- [x] Für den GHZ-Zustand berechnet, wie zwei X-Messergebnisse das dritte festlegen.
- [x] Den Mittelwert des Produkts der drei X-Messergebnisse für 25 relative Phasen berechnet.
- [x] Das Vorzeichen der GHZ-Phase mit YXX ausgelesen und die 95-%-Grenze für 1.000 Messungen berechnet.
- [x] Die 95-%-Grenze für ideale Auslese und für 1 % Auslesefehler pro Qubit verglichen.
- [ ] Berechnen, wie viele Messungen bei 1 % Auslesefehler nötig sind, um die ideale Phasengrenze wieder zu erreichen.

[Begleitender Projektartikel](https://doktorchabane.org/blog/qubi-quantenschaltungen/) · [Theorie und Praxis (PDF)](docs/Theorie-und-Praxis.pdf) · [LaTeX-Quelle](docs/Theorie-und-Praxis.tex)
