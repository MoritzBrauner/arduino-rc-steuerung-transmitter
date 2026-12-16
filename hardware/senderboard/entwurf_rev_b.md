# Senderboard Rev B – Entwurf

Stand 2026-12-14. Grundlage: Rev A (45 × 90 mm, Nano + nRF24) und die Entscheidung, den MTX-47 als
Universalsender für mehrere Modelle (Spur-G-Loks, Offroad-LKW, Panzer) auszubauen.

## Ziel

Mehr Bedienelemente, gleicher Platinenumriss, gleiche Lage von Nano, Funkmodul und Regler. Der Sender
schickt nur die rohen Stellungen aller Eingänge plus die gewählte Modellnummer; was ein Schalter
bedeutet, entscheidet der Empfänger.

Nicht Ziel: Telemetrie, Akkumessung, Summer, Display. Kein Port-Expander, kein zweites PCB.

## Bedienelemente

| Element | Lage im Gehäuse | Anschluss |
|---|---|---|
| 2 Stickpotis links, 2 rechts | wie bisher | A3 LX, A5 LY, A2 RX, A4 RY |
| Schulterschalter links, gefedert (Taster), beide Richtungen | Oberkante links | D1 über R6 (`SWITCH_L1`, TX nur im Debug) + D5 (`SWITCH_L2`) |
| Schulterschalter rechts, rastend | Oberkante rechts | D6 (`SW_R`) |
| 3-Stufen-Schalter SA (analog) | oben links, inneres Loch | A7, Teiler 2 × 10k auf dem Board |
| 3-Stufen-Schalter SB (analog) | oben rechts, inneres Loch | A6, Teiler 2 × 10k auf dem Board |
| 3-Stufen-Schalter SC (digital) | oben links, zweites Loch | D2 + D4 (`SC1`, `SC2`) |
| 3-Stufen-Schalter SD (digital) | oben rechts, zweites Loch | D9 + D3 (`SD1`, `SD2`) |
| Drehschalter Modellwahl, 1×12 | unten links | A1, Widerstandskette 11 × 1k am Schalter |
| Reserve-Poti S1 | unten (links oder rechts, Kabel entscheidet) | A0 |
| Link-LED (optional) | oben Mitte, Lichtleiter | D10 über 1k |

Alle Schalter schalten gegen GND, die Digitalpins laufen mit internem Pull-up. Analoge 3-Stufen-Schalter:
Mittelkontakt an S, Außenkontakte an + und −, Teiler 2 × 10k am Pin ergibt 0 / 2,5 / 5 V.
Drehschalter: Kontakt 1 an −, Kontakt 12 an +, dazwischen je 1k, Schleifer an S (0 … 5 V in Stufen von
0,45 V, Modell 0 … 11). Zwölf statt sechs Stellungen kosten nichts: 93 ADC-Schritte je Stufe, die Messung
ist ratiometrisch zur selben 5 V.

## Stecker (JST XH)

Ein Stecker je Gehäuseecke statt je Schalter, weil zwölf Einzelstecker nicht auf die Kanten passen.

| Ref | Name | Pins | Belegung |
|---|---|---|---|
| J2 | ECKE L | 7, stehend an der linken Kante, Pin 1 oben | 1 − · 2 + · 3 SA · 4 Taster 1 · 5 SC1 · 6 SC2 · 7 Taster 2 |
| J5 | ECKE R | 6, stehend an der rechten Kante, Pin 1 unten | 1 − · 2 + · 3 SB · 4 SD1 · 5 SD2 · 6 SW_R |
| J3/J4/J6/J7 | Potis | 3 wie bisher | − + S |
| J8 | MODELL | 3 | − + S |
| J9 | POTI S1 | 3 | − + S |
| J10 | LED | 2 | − S |
| J1 | AKKU | Schraubklemme wie bisher | |

## Was wegfällt, was dazukommt

Weg: R1/R2 (Pull-downs), C1–C4 (Glättung der Schleifer; die Potis hängen direkt am ADC, 10k Quelle
ist für den ATmega in Ordnung), Loch H3 (unten links sitzt jetzt der LED-Stecker).
Neu: R1/R2 (Teiler SA), R3/R4 (Teiler SB), R5 (LED-Vorwiderstand), alle als stehende 0207
(Lochabstand 2,54), J8, J9, J10, zwei 6-polige XH.

## Firmware

`Data_Package` wird generisch: Modellnummer, 4 Stickachsen (0–1023, kalibriert wie bisher), S1 roh,
SA–SD als 0/1/2, SW_L/SW_R als 0/1. Die Modellnummer wählt die Funkadresse aus einer Tabelle
(Modell 0 = bisherige Adresse `00100`, damit vorhandene Empfänger weiterlaufen); bei Wechsel wird die
Schreibadresse umgestellt. Empfänger müssen das neue Paket kennen und sollten nach ~0,5 s ohne Paket
auf Neutral gehen.

## nRF-Buchse auf der Unterseite

Das Modul passt oben nicht ins Gehäuse. Die Buchse sitzt deshalb auf der Unterseite, das Modul liegt unter
der Platine und zeigt wie bisher mit der Antenne nach oben über die Oberkante. Außenmaß, Lage der Leiste
und des Nano bleiben; nur die Pads sind links/rechts gespiegelt (Pad 1 GND rechts unten, von oben
gesehen). Folge: Die Pinfolge der Buchse ist umgekehrt zur Pinfolge am Nano, also kreuzen sich die fünf
SPI-Leitungen in einem Via-Feld unter der Buchse (y 38,4 … 42,8): oben in Nano-Reihenfolge hoch,
unten je Signal eine Querzeile, an der Zielspalte wieder nach oben. Der +5-V-Jog liegt darunter (y 45,5).

## Routing (umgesetzt in make_pcb.py / routes.py)

- Nano-Pins sind ab Rev B fast vollständig belegt, deshalb sind die Lücken der linken Leiste als
  Durchgang weg. Alle Signale der rechten Leiste, die nach links müssen (+5 V, A7, A5, A3, A1, A0),
  laufen auf der Unterseite unter dem Nano nach links oben (senkrechte Spuren x 16,4 … 19,5) und um
  die Nano-Oberkante herum (waagerechte Bänder y 41,2 … 44,4) in die linke Kantenspur, von dort zu
  den Steckern. Reihenfolge der Spuren ist durch Kreuzungsfreiheit festgelegt: flacher Pin = weiter
  rechts = höheres Band = weiter links in der Kantenspur = oberer Stecker. SA geht vom Band hoch zu
  J2 Pin 3.
- +5 V: unter dem Nano nach links, bei y 41 unter den SCK-Vias nach rechts an der Buchse vorbei
  (zwischen den Buchsenspalten passt keine 0,5-mm-Bahn), bei x 30 hoch auf das Band y 31,5, das über
  die ganze Breite läuft; links und rechts Lagenwechsel auf die Kantenspuren der Oberseite mit
  Stichen zu Pin 2 der Stecker.
- Rechte Seite: Poti-Signale (A6, A4, A2) auf der Oberseite in Spuren x 31,7 … 32,9. D9 geht unten
  rechts durch die Lücke AREF/A0 der rechten Leiste und auf der Unterseite hoch zu J5 Pin 4. D3 und
  D6 gehen auf der Oberseite zwischen den Nano-Leisten hoch, oben (y 29,2 / 30,1) auf die Unterseite
  und an der rechten Kante runter zu J5 Pin 5 / Pin 6.
- VIN: Unterseite rechte Kante hoch bis y 28,2, nach links, Lagenwechsel, oben auf x 30,12 runter
  zum Nano.
- Masse: Flächen auf beiden Lagen; R2 Pad 2 (links) bekommt eine eigene Bahn zu Nano-Pad 4, weil die
  Fläche zwischen den Bändern nicht hinkommt.
- Masse: zusätzliche Bahnen/Vias, wo die Flächen abgeschnürt sind (R2, Nano-Pad 29, nRF-GND über C8,
  rechte Pin-1-Pads bis zur Akku-Klemme, Nähvia neben R4).
- Ergebnis: DRC 0 Fehler, 0 Warnungen, 17 Durchkontaktierungen, Schaltplan-Parität sauber.

## Offen

- Rev A wurde nicht bestellt; Rev B ersetzt sie.
- Einbaudurchmesser des Schulterschalters und Bauhöhe der 3-Stufen-Schalter in den Außenlöchern (ca.
  7 mm) am Gehäuse messen, bevor Schalter gekauft werden.
