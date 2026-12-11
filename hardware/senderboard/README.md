# Senderboard MTX-47 – Rev A

Trägerplatine für den umgebauten HPI MTX-47: Arduino Nano und Funkmodul nRF24L01+PA+LNA werden
gesteckt, die vier Potis der Sticks, die beiden Schalter und der Akku werden mit Kabeln angesteckt.
Grundlage sind die Skizze [`hardware/PCB_Skizze.png`](../PCB_Skizze.png) /
[`hardware/Skizze_PCB.FCStd`](../Skizze_PCB.FCStd) und die Pinbelegung aus
[`include/config.h`](../../include/config.h). Am Code muss nichts geändert werden.

![Bestückungsplan](render/bestueckungsplan.png)

## Was ist drauf?

- **Platine 45 × 90 mm** (Außenmaß der Skizze), 2 Lagen, nur bedrahtete Bauteile.
- **U2 Funkmodul** in einer Buchse 2×4, genau an der Stelle aus der Skizze: Mitte der Leiste 22,5 mm
  von links und 35,0 mm von oben. Das Modul steht nach oben, Modulende und SMA ragen über die
  Oberkante (laut Skizze 1,9 mm).
- **U1 Arduino Nano** senkrecht darunter wie in der Skizze, USB an der Unterkante. Je Reihe eine
  Buchsenleiste 1×10 und eine 1×5 stumpf aneinander (= 1×15).
- **U3 LF33ABV** (3,3 V, TO-220 stehend, ca. 16 mm hoch, etwa so hoch wie die SMA-Buchse des Moduls)
  versorgt das Funkmodul aus den +5 V des Nano. Der 3V3-Pin des Nano liefert für das PA+LNA-Modul zu
  wenig Strom. C5–C8 puffern, C7/C8 sitzen direkt an der Buchse.
- **J1 AKKU** unten rechts (wie „V in" in der Skizze): Schraubklemme, dahinter **D1** als Verpolschutz
  zum VIN-Pin des Nano. Der Regler auf dem Nano macht daraus +5 V.
- **Stecker (JST XH)**: links Schalter L, Poti LY, Poti LX; rechts Schalter R, Poti RY, Poti RX.
  Pin 1 (eckiges Pad) liegt außen an der Kante, das Signal innen. Potis wie ein Servokabel von außen nach
  innen `-` `+` `S` (schwarz, rot, weiß), Schalter `+` `S` (rot, weiß). Im Druck stehen Name und je Pin
  `+` (+5 V), `-` (GND) und `S` (Signal bzw. Schleifer).
- **R1/R2** 10k: Pull-down für die Schalter (offen = LOW, geschlossen = HIGH).
  **C1–C4** 100 nF: glätten die Poti-Schleifer.
- **H1–H3**: Befestigungslöcher M3, optional (unten rechts sitzt J1).

## Stecker

| Ref | Name | Typ | Belegung |
|---|---|---|---|
| J1 | AKKU | Schraubklemme 2-pol., RM 5,08 | 1 VBAT (Plus, 6,5–12 V) · 2 GND |
| J2 | SCHALTER L | JST XH 2-pol. | 1 +5V · 2 A2 (SWITCH_L) |
| J3 | POTI LX | JST XH 3-pol. | 1 GND · 2 +5V · 3 A0 (POTI_LX) |
| J4 | POTI LY | JST XH 3-pol. | 1 GND · 2 +5V · 3 A1 (POTI_LY) |
| J5 | SCHALTER R | JST XH 2-pol. | 1 +5V · 2 A5 (SWITCH_R) |
| J6 | POTI RX | JST XH 3-pol. | 1 GND · 2 +5V · 3 A3 (POTI_RX) |
| J7 | POTI RY | JST XH 3-pol. | 1 GND · 2 +5V · 3 A4 (POTI_RY) |
| U2 | nRF24 | Buchse 2×4 | 1 GND · 2 +3V3_RF · 3 D7 (CE) · 4 D8 (CSN) · 5 D13 (SCK) · 6 D11 (MOSI) · 7 D12 (MISO) · 8 offen (IRQ) |

Kabel mit Servo-Farben: **schwarz = GND (`-`), rot = +5 V (`+`), weiß = Signal (`S`)**. Bei den Potis
liegen die drei Adern in genau dieser Reihenfolge im XH-Gehäuse (Pin 1 schwarz), ein flaches Servokabel
passt also ohne Kreuzen. Bei den Schaltern Pin 1 rot, Pin 2 weiß.

Die Potis (5k–10k linear) hängen zwischen +5 V und GND, der Schleifer geht auf `S`. Vertauschte Enden
drehen nur die Richtung um (im Code oder durch Umstecken der Außenanschlüsse korrigierbar). Die Schalter
verbinden `+` mit `S`.

## Abweichungen von der Skizze

- **Reihenfolge Y über X:** Links sitzt POTI LY über POTI LX, rechts POTI RY über POTI RX (in der
  Skizze umgekehrt). Am Nano liegen die Pins von oben nach unten A5, A4, A3, A2, A1, A0. Nur in dieser
  Reihenfolge kreuzen sich die Leitungen nicht. Die Kabel sind beschriftet, die Lage am Gehäuse ist
  damit egal.
- **Poti-Stecker in Servo-Reihenfolge:** `-` `+` `S` statt `+` `-` `S` wie in der Skizze, damit Kabel in
  Servo-Farben (schwarz, rot, weiß) der Reihe nach passen.
- **Stecker JST XH statt Stiftleisten:** verpolsicher und rastend. Die Stecker liegen waagerecht an der
  Kante, auch die beiden Schalter-Stecker.
- **J1 als Schraubklemme:** Ein Akku-Stecker im gleichen System wie die Schalter könnte versehentlich
  auf einen Schalter-Stecker gesteckt werden und würde dann den Nano mit Akkuspannung zerstören.
- **Neu dazugekommen:** 3,3-V-Regler für das Funkmodul, Verpolschutzdiode, Pull-downs für die Schalter,
  Kondensatoren an den Poti-Schleifern, drei optionale Befestigungslöcher.

## In KiCad öffnen

KiCad 10 → *Datei → Projekt öffnen* → `senderboard.kicad_pro`. Im Projektfenster:

- **Schaltplan-Editor**: Schaltplan ansehen (gleiche Labelnamen = verbunden).
- **Leiterplatten-Editor**: Platine ansehen. `Strg+H` schaltet den Hochkontrast-Modus (nur die aktive
  Lage hell) ein und aus, `Alt+3` öffnet die 3D-Ansicht. Mit der Taste `B` füllt man die Kupferflächen neu.

**Wichtig:** Alle KiCad-Dateien werden von Skripten erzeugt. Änderungen von Hand in KiCad werden beim
nächsten Lauf der Skripte **überschrieben**. Dauerhafte Änderungen gehören in `design.py`
(Bauteile/Netze), `make_pcb.py` (Platzierung), `routes.py` (Leiterbahnen) oder `silk.py` (Druck).

## Papiertest vor dem Bestellen

1. `fertigung/druckvorlage_1zu1.pdf` in **Originalgröße (100 %, „Tatsächliche Größe", keine
   Seitenanpassung)** auf A4 drucken.
2. Mit dem Lineal das **Kontrollmaß 50 mm** unter der Platine nachmessen. Stimmt es nicht, war die
   Druckskalierung falsch.
3. Ausdruck ausschneiden und **ins Gehäuse legen**: Passen Außenmaß, Kabelwege zu den Sticks und
   der Akku-Anschluss unten rechts?
4. Echte Teile auflegen: Die kleinen Kreise und Rechtecke mit Nummer sind die Lötpads, die Beine gehören
   in ihre Mitte.

Vor dem Bestellen messen und prüfen:

- **Funkmodul:** Modul mit den Pins auf die 2×4-Pads legen, SMA nach oben. **GND und VCC** (auf dem
  Modul beschriftet) müssen auf den beiden linken Pads liegen: GND unten (Dreieck im Druck), VCC
  darüber. Der Modulumriss auf der Druckvorlage stammt aus der Skizze (15 × 41 mm, Leiste quer
  mittig). Sitzt die Leiste auf dem echten Modul seitlich versetzt, steht das Modul entsprechend weiter
  links oder rechts – im Gehäuse prüfen.
- **Nano:** Reihenabstand 15,24 mm (Mitte zu Mitte). USB-Buchse zeigt zur Unterkante.
- **Elkos:** C7 Ø 6,3 mm (Raster 2,5), C5 und C6 Ø 5 mm (Raster 2). Gekaufte Elkos auf die Kreise im
  Ausdruck stellen.
- Die übrigen Teile (Widerstände Raster 7,62 mm, Diode 7,62 mm, Keramik Raster 2,5 mm, Stecker) auflegen.

## Bestellen (JLCPCB)

`fertigung/senderboard_gerber.zip` hochladen. Einstellungen: **2 Lagen, 1,6 mm, HASL (mit Blei),
1 oz Kupfer, keine Bestückung** (kein „PCB Assembly"), Farbe nach Wunsch. Die Platine ist kleiner als
100 × 100 mm (günstigste Preisstufe).

## Bauteile (Reichelt)

`fertigung/reichelt_warenkorb.csv` enthält je Reichelt-Artikel eine Zeile mit **Artikelnummer und
Menge**, dazu Verwendung, Preis und Lieferbarkeit (Stand im Spaltenkopf). Im Reichelt-Warenkorb unter
„Artikelnummer" die Nummer genau so eintragen (mit Leerzeichen und Komma, z. B. `MKDS 1,5 2 5,08`) und
die Menge setzen. Vor dem Bestellen prüfen, ob jede Zeile noch „ab Lager" ist.

- Nicht enthalten: Arduino Nano und Funkmodul (vorhanden), Potis, Schalter, Kabel, Akku und die
  Befestigung H1–H3 (Schrauben und Abstandshalter je nach Gehäuse).
- Die Crimpkontakte brauchen eine Crimpzange für JST XH. Ohne Zange fertig konfektionierte XH-Kabel nehmen.
- Die Nummern stehen in `reichelt.py`. Kommt in `design.py` ein Bauteil dazu oder fällt eines weg, bricht
  `make_fertigung.py` ab, bis `reichelt.py` wieder passt. Ein geänderter Wert muss dort von Hand
  nachgezogen werden.

## Löten

Reihenfolge von flach nach hoch, jeweils von der Oberseite stecken, unten löten:

1. Widerstände R1, R2.
2. Diode **D1**: Ring (Kathode) zum eckigen Pad / zum Strich im Druck (rechts).
3. Keramik-Kondensatoren C1–C4, C8 (100 nF) – ohne Polung.
4. Regler **U3 LF33ABV**: Metallfahne zur Oberkante der Platine (Seite mit der Doppellinie im Druck),
   Beschriftung zum Nano. Pin 1 (Eingang) ist das eckige Pad.
5. Buchsenleisten für den Nano (2 × 1×15) und das Funkmodul (2×4): gerade ausrichten, zuerst nur je
   einen Pin löten, prüfen, dann den Rest. Tipp: Nano bzw. Modul zum Ausrichten einstecken.
6. XH-Stecker J2–J7 (Pin 1 = eckiges Pad, außen) und die Schraubklemme J1 (Drahteinführung zur
   Unterkante).
7. Elkos C5, C6, C7: **langes Bein = Plus** = eckiges Pad, Plus-Zeichen im Druck; die bedruckte Hälfte des
   Kreises ist Minus.

## Erstes Einschalten

1. Board **ohne Nano und ohne Funkmodul** an den Akku bzw. ein Netzteil mit 7–9 V anschließen (J1, Plus
   links): Am VIN-Pad des Nano-Steckplatzes (rechte Leiste, oben) liegt die Spannung minus ca. 0,4 V.
   Sonst ist noch nichts versorgt.
2. Stromlos den **Nano** stecken, wieder einschalten: an `+` der Stecker ca. 5 V, am VCC-Pad der
   nRF-Buchse (links oben) 3,3 V.
3. Stromlos das **Funkmodul** stecken. USB und Akku dürfen gleichzeitig angeschlossen sein, wenn der Nano
   eine Diode zwischen USB-5V und dem 5V-Pin hat (Original: ja; bei Klonen mit dem Multimeter im
   Diodentest prüfen).
4. Spannung des Akkus: 6,5–12 V (z. B. 2S-LiPo oder 6–8 AA). Mit 4 AA (4,8–6 V) reicht es nach Diode
   und Nano-Regler nicht für stabile 5 V.

## Neu erzeugen

Alles in einem Schritt:

```
"C:/Users/braun/AppData/Local/Programs/KiCad/10.0/bin/python.exe" alles_erzeugen.py
```

Einzelschritte: `make_footprints.py` (eigene Footprints), `make_sch.py` + `check_sch.py` (Schaltplan,
ERC, Netzliste, PDF), `make_pcb.py` (Platine), `check_design.py` (Vergleich mit config.h, main.cpp, Skizze
und Steckertabelle, Pinbelegungen), `make_fertigung.py` (DRC-Bericht, Gerber, Stückliste, Reichelt-Liste,
Druckvorlage, Bilder). Gleiche Eingaben ergeben gleiche Dateien.

| Datei / Ordner | Inhalt |
|---|---|
| `design.py` | Bauteile, Netze, Steckerbelegung (einzige Datenquelle) |
| `routes.py`, `silk.py` | Leiterbahnen (Wegpunkte, von Hand gelegt) und Bestückungsdruck |
| `reichelt.py` | Reichelt-Artikelnummern, Preise und Lieferbarkeit (von Hand recherchiert, Stand im Kopf) |
| `senderboard.pretty/` | eigene Footprints (Nano-Sockel, nRF-Buchse, XH-Stecker mit größeren Pads) |
| `fertigung/` | Gerber-ZIP, Bohrdaten, Stückliste, Reichelt-Warenkorb, Positionen, DRC-Bericht, Druckvorlage 1:1 |
| `render/` | 3D-Ansichten und Bestückungsplan |
