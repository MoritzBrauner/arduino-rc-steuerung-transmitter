# Senderboard MTX-47 – Rev B

Trägerplatine für den umgebauten HPI MTX-47: Arduino Nano und Funkmodul nRF24L01+PA+LNA werden
gesteckt, Potis, Schalter und Akku werden mit Kabeln angesteckt. Rev B macht den Sender zum
Universalsender für mehrere Modelle: je ein Stecker pro Gehäuseecke (3-Stufen-Schalter und
Schulterschalter), Drehschalter für die Modellwahl, Reserve-Poti und optional eine Link-LED.
Grundlage sind die Skizze [`hardware/PCB_Skizze.png`](../PCB_Skizze.png) /
[`hardware/Skizze_PCB.FCStd`](../Skizze_PCB.FCStd), der Entwurf [`entwurf_rev_b.md`](entwurf_rev_b.md)
und die Pinbelegung aus [`include/config.h`](../../include/config.h).

![Bestückungsplan](render/bestueckungsplan.png)

## Was ist drauf?

- **Platine 45 × 90 mm** (Außenmaß der Skizze), 2 Lagen, nur bedrahtete Bauteile.
- **U2 Funkmodul** in einer Buchse 2×4 **auf der Unterseite**, genau an der Stelle aus der Skizze: Mitte
  der Leiste 22,5 mm von links und 35,0 mm von oben. Das Modul liegt unter der Platine und zeigt nach
  oben, Modulende und SMA ragen über die Oberkante (laut Skizze 1,9 mm). Oben passt es nicht ins Gehäuse.
  Die Pads sind dafür links/rechts gespiegelt (Pad 1 GND rechts unten, von oben gesehen).
- **U1 Arduino Nano** senkrecht darunter wie in der Skizze, USB an der Unterkante. Je Reihe eine
  Buchsenleiste 1×10 und eine 1×5 stumpf aneinander (= 1×15).
- **U3 LF33ABV** (3,3 V, TO-220 stehend, ca. 16 mm hoch, etwa so hoch wie die SMA-Buchse des Moduls)
  versorgt das Funkmodul aus den +5 V des Nano. Der 3V3-Pin des Nano liefert für das PA+LNA-Modul zu
  wenig Strom. C5–C8 puffern, C7/C8 sitzen direkt an der Buchse.
- **J1 AKKU** unten rechts (wie „V in" in der Skizze): Schraubklemme, dahinter **D1** als Verpolschutz
  zum VIN-Pin des Nano. Der Regler auf dem Nano macht daraus +5 V.
- **J2 / J5 Eckenstecker** (JST XH 7-polig links, 6-polig rechts, stehend an der Kante): alles, was in
  einer oberen Gehäuseecke sitzt, kommt über einen Kabelbaum an einen Stecker: ein analoger
  3-Stufen-Schalter (SA links, SB rechts), ein digitaler 3-Stufen-Schalter (SC links, SD rechts) und
  der Schulterschalter (links gefedert mit beiden Richtungen, rechts rastend).
- **Potis (JST XH 3-polig, liegend)**: links LY, LX, darunter **J8 MODELL** (Drehschalter) und
  **J9 POTI S1** (Reserve); rechts RY, RX. Pin 1 (eckiges Pad) liegt außen an der Kante, das Signal innen,
  Reihenfolge wie ein Servokabel `-` `+` `S` (schwarz, rot, weiß).
- **J10 LED** unten links (optional): Link-LED, leuchtet solange der Empfänger die Pakete bestätigt.
  **R5** 1k ist der Vorwiderstand.
- **R1/R2, R3/R4** 10k: Spannungsteiler am Mittelkontakt der analogen 3-Stufen-Schalter SA/SB. Der
  Schalter legt den Mittelkontakt auf `+` oder `-`, in der Mittelstellung liefert der Teiler 2,5 V.
- Alle digitalen Schalter schalten gegen GND, der Nano liest mit internem Pull-up. Keine Widerstände
  dafür auf der Platine, nur **R6** (1 k) in Reihe zum Taster an D1/TX.
- **H1, H2**: Befestigungslöcher M3 oben, optional (unten sitzen J10 und J1).

## Stecker

| Ref | Name | Typ | Belegung |
|---|---|---|---|
| J1 | AKKU | Schraubklemme 2-pol., RM 5,08 | 1 VBAT (Plus, 6,5–12 V) · 2 GND |
| J2 | ECKE L | JST XH 7-pol., stehend, Pin 1 oben | 1 GND · 2 +5V · 3 A7 (SA) · 4 SW_L1 (Taster, D1 über R6) · 5 D2 (SC1) · 6 D4 (SC2) · 7 D5 (Taster) |
| J3 | POTI LX | JST XH 3-pol. | 1 GND · 2 +5V · 3 A3 (POTI_LX) |
| J4 | POTI LY | JST XH 3-pol. | 1 GND · 2 +5V · 3 A5 (POTI_LY) |
| J5 | ECKE R | JST XH 6-pol., stehend, Pin 1 unten | 1 GND · 2 +5V · 3 A6 (SB) · 4 D9 (SD1) · 5 D3 (SD2) · 6 D6 (Kippschalter) |
| J6 | POTI RX | JST XH 3-pol. | 1 GND · 2 +5V · 3 A2 (POTI_RX) |
| J7 | POTI RY | JST XH 3-pol. | 1 GND · 2 +5V · 3 A4 (POTI_RY) |
| J8 | MODELL | JST XH 3-pol. | 1 GND · 2 +5V · 3 A1 (MODEL) |
| J9 | POTI S1 | JST XH 3-pol. | 1 GND · 2 +5V · 3 A0 (POTI_S1) |
| J10 | LED | JST XH 2-pol. | 1 GND · 2 LED_A (Anode, D10 über R5) |
| U2 | nRF24 | Buchse 2×4 | 1 GND · 2 +3V3_RF · 3 D7 (CE) · 4 D8 (CSN) · 5 D13 (SCK) · 6 D11 (MOSI) · 7 D12 (MISO) · 8 offen (IRQ) |

Kabel mit Servo-Farben: **schwarz = GND (`-`), rot = +5 V (`+`), weiß = Signal (`S`)**. Bei den Potis
liegen die drei Adern in genau dieser Reihenfolge im XH-Gehäuse (Pin 1 schwarz), ein flaches Servokabel
passt also ohne Kreuzen.

**Eckenstecker**, im Druck `- + A T 1 2 T` (links, 7-polig) bzw. `- + B 1 2 K` (rechts, 6-polig):

- Analoger 3-Stufen-Schalter (EIN-AUS-EIN, A/B): Mittelkontakt an Pin 3, die Außenkontakte an `+` und
  `-`. Ergibt 0 / 2,5 / 5 V.
- Digitaler 3-Stufen-Schalter (EIN-AUS-EIN, 1/2): Mittelkontakt an `-`, die Außenkontakte an die
  beiden Pins `1` und `2` (links Pin 5/6, rechts Pin 4/5).
- Schulter-Taster links ((EIN)-AUS-(EIN), beide Richtungen): Mittelkontakt an `-`, die Außenkontakte an
  Pin 4 und Pin 7 (`T` und `T`). Im Paket steht er als 0 / 1 / 2. Pin 4 geht über **R6** (1 k) an D1/TX
  des Nano, siehe unten.
- Schulter-Kippschalter rechts (K): ein Kontakt an `-`, der andere an Pin 6.
- `-` und `+` dürfen im Kabelbaum verzweigen (ein Ring für alle Schalter der Ecke).

**D1/TX als Eingang:** Dem Nano fehlte ein Eingang für die zweite Taster-Richtung, D10 (LED) scheidet
als SPI-SS aus. D1 ist der TX-Pin der USB-Seriell-Schnittstelle, am Nano über 1 k nur am Eingang des
USB-Chips. Die Firmware startet `Serial` deshalb nur im Debug-Build (`DEBUG true` in `main.cpp`); im
Normalbetrieb ist D1 ein gewöhnlicher Eingang mit Pull-up. R6 begrenzt den Strom, falls TX doch sendet
(Debug-Build oder Bootloader beim Upload) und der Taster gerade gehalten wird. Konsequenzen: **Upload
nur mit Taster in Mittelstellung**, und im Debug-Build Richtung 1 nicht benutzen.

**Drehschalter Modellwahl (J8)**: Stufenschalter 1×12. Zwischen die Kontakte 1–12 kommen elf
1k-Widerstände als Kette (direkt an die Lötfahnen, Beine kurz), Kontakt 1 an `-`, Kontakt 12 an `+`,
Schleifer an `S`. Stellung 1 … 12 liefert 0 … 5 V in Stufen von 0,45 V (etwa 93 ADC-Schritte je Stufe);
die Firmware rundet auf die nächste Stufe, macht daraus Modell 0 … 11 und wählt die Funkadresse aus
`config::ADDRESSES`. Stellungen ohne Modell sind einfach Stellungen, auf denen niemand antwortet
(Link-LED bleibt aus). Elektrisch sieht der Nano ein Poti mit Rastung, deshalb reichen drei Adern.

```
 +   ── K12 ─1k─ K11 ─1k─ K10 ─ … ─ K2 ─1k─ K1 ── -
                 Schleifer ──────────────────── S
```

Die Potis (5k–10k linear) hängen zwischen +5 V und GND, der Schleifer geht auf `S`. Vertauschte Enden
drehen nur die Richtung um (im Code oder durch Umstecken der Außenanschlüsse korrigierbar).

## Firmware und Empfänger

`src/main.cpp` schickt ein generisches Paket: Modellnummer, vier Stickachsen (0–1023, kalibriert),
Reserve-Poti roh, SA–SD als 0/1/2, der linke Schulter-Taster als 0/1/2, der rechte Schulterschalter
als 0/1. Was ein Schalter bedeutet,
entscheidet der jeweilige Empfänger. Die Modellnummer wählt die Adresse aus `config::ADDRESSES`
(Modell 0 = `00100` wie bisher, vorhandene Empfänger laufen weiter). **Empfänger müssen `Data_Package`
identisch definieren** und sollten nach ~0,5 s ohne Paket auf Neutral gehen, damit beim Umschalten des
Modells nichts weiterfährt.

## Abweichungen von der Skizze

- **Reihenfolge der Stecker:** Links von oben J2, J4 (LY), J3 (LX), J8, J9, J10; rechts J5, J7 (RY),
  J6 (RX). Die Reihenfolge der Poti-Stecker folgt der Pinfolge am Nano, nur so kreuzt sich nichts.
  Die Kabel sind beschriftet, die Lage am Gehäuse ist damit egal.
- **Poti-Stecker in Servo-Reihenfolge:** `-` `+` `S`, damit Kabel in Servo-Farben (schwarz, rot, weiß)
  der Reihe nach passen.
- **Stecker JST XH statt Stiftleisten:** verpolsicher und rastend. Die 6-poligen Eckenstecker stehen
  an der Kante (Pinreihe senkrecht), weil sie liegend nicht neben die Nano-Leiste passen.
- **J1 als Schraubklemme:** Ein Akku-Stecker im gleichen System wie die Signalstecker könnte
  versehentlich auf einen Signalstecker gesteckt werden und würde dann den Nano mit Akkuspannung zerstören.
- **Neu dazugekommen:** 3,3-V-Regler für das Funkmodul, Verpolschutzdiode, Teiler für SA/SB,
  LED-Vorwiderstand, zwei optionale Befestigungslöcher.

### Änderungen gegenüber Rev A

- Eckenstecker J2 7-polig / J5 6-polig statt 2-polig; Schalter gegen GND mit internem Pull-up (R1/R2
  von Rev A entfallen), neue Teiler R1–R4, LED R5, Schutz R6 am D1/TX-Eingang.
- Neue Stecker J8 (Modellwahl), J9 (Reserve-Poti), J10 (LED). Loch H3 entfällt.
- Glättungskondensatoren C1–C4 an den Stick-Schleifern entfallen (kein Platz; 10k-Potis sind als
  ADC-Quelle in Ordnung).
- Andere Pinbelegung der Sticks (A2–A5), damit die Leiterbahnen kreuzungsfrei bleiben; `config.h` passt.
- nRF-Buchse auf der Unterseite (Pads gespiegelt). Weil damit die Pinfolge des Moduls umgekehrt zur
  Nano-Pinfolge liegt, kreuzen sich die fünf SPI-Leitungen in einem kleinen Via-Feld unter der Buchse.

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

- **Funkmodul:** Ausdruck umdrehen (die Buchse sitzt unten), Modul mit den Pins auf die 2×4-Pads
  legen, SMA nach oben. Von oben gesehen liegen **GND und VCC** (auf dem Modul beschriftet) auf den
  beiden **rechten** Pads: GND unten (eckiges Pad), VCC darüber; von unten gesehen also links. Der
  Modulumriss auf der Druckvorlage stammt aus der Skizze (15 × 41 mm, Leiste quer mittig). Sitzt die
  Leiste auf dem echten Modul seitlich versetzt, steht das Modul entsprechend weiter links oder
  rechts – im Gehäuse prüfen, jetzt unter der Platine.
- **Nano:** Reihenabstand 15,24 mm (Mitte zu Mitte). USB-Buchse zeigt zur Unterkante.
- **Elkos:** C7 Ø 6,3 mm (Raster 2,5), C5 und C6 Ø 5 mm (Raster 2). Gekaufte Elkos auf die Kreise im
  Ausdruck stellen.
- Die übrigen Teile (Widerstände stehend Raster 2,54 mm, Diode 7,62 mm, Keramik Raster 2,5 mm, Stecker) auflegen.

## Bestellen (JLCPCB)

`fertigung/senderboard_gerber.zip` hochladen. Einstellungen: **2 Lagen, 1,6 mm, HASL (mit Blei),
1 oz Kupfer, keine Bestückung** (kein „PCB Assembly"), Farbe nach Wunsch. Die Platine ist kleiner als
100 × 100 mm (günstigste Preisstufe).

## Bauteile (Reichelt)

`fertigung/reichelt_warenkorb.csv` enthält je Reichelt-Artikel eine Zeile mit **Artikelnummer und
Menge**, dazu Verwendung, Preis und Lieferbarkeit (Stand im Spaltenkopf). Im Reichelt-Warenkorb unter
„Artikelnummer" die Nummer genau so eintragen (mit Leerzeichen und Komma, z. B. `MKDS 1,5 2 5,08`) und
die Menge setzen. Vor dem Bestellen prüfen, ob jede Zeile noch „ab Lager" ist.

- Die Liste hat drei Teile: Platine (aus `design.py`), Kabelseite der Stecker (`KABEL`) und die
  Bedienelemente im Gehäuse (`BEDIENELEMENTE`, Spalte Verwendung „Gehäuse: …"): 4 × Kippschalter
  EIN-AUS-EIN `MS 500C` (SA–SD), Schulter-Taster `MS 500E`, Drehschalter `DS 1` (Lorlin, 1×12
  Stellungen) mit 11 × `METALL 1,00K` und LED `5634G3C-KSA-A`.
- Vor dem Bestellen am Gehäuse messen: Die Kippschalter brauchen 6,2 mm Bohrung (M6×0,75), der
  Drehschalter eine 10-mm-Bohrung, Poti 7 mm. Der DS 1 hat eine verstellbare Raste: Standard sind
  alle 12 Stellungen frei, so lassen. Ist das Original-Schulterschalterloch kleiner oder der
  Hebel zu kurz, passt ein anderer Hebelschalter; MS 500 hat einen 13-mm-Hebel.
- Nicht enthalten: Arduino Nano und Funkmodul (vorhanden), Schulterschalter rechts (vorhanden),
  Stickpotis (im Gehäuse), Reserve-Poti S1 (10k linear, Achse 6 mm, anderweitig besorgen; bei
  Reichelt wäre es `PO6M-LIN 10K`), Knöpfe für Drehschalter und Poti (3D-Druck, Achse 6 mm), Litze
  (vorhanden, 0,14–0,33 mm² passt in die XH-Crimpkontakte), Akku, Schrumpfschlauch und die
  Befestigung H1–H2 (Schrauben und Abstandshalter je nach Gehäuse).
- Die Crimpkontakte brauchen eine Crimpzange für JST XH. Ohne Zange fertig konfektionierte XH-Kabel nehmen.
- Die Nummern stehen in `reichelt.py`. Kommt in `design.py` ein Bauteil dazu oder fällt eines weg, bricht
  `make_fertigung.py` ab, bis `reichelt.py` wieder passt. Ein geänderter Wert muss dort von Hand
  nachgezogen werden.

### Alternativ: Mouser

`fertigung/mouser_warenkorb.csv` ist dieselbe Liste mit Mouser-Nummern (aus `mouser.py`, Stand im
Spaltenkopf), für den Fall, dass Reichelt nicht liefert. Hochladen bei Mouser unter *Bestellen → BOM-Tool*,
dort die Spalten „Artikelnummer" als Mouser-Nr. und „Menge" zuordnen. Versandkostenfrei ab 75 €, darunter
ca. 20 €. Unterschiede zur Reichelt-Liste:

- **Kippschalter E-Switch 100-Serie**: Gewinde 1/4-40, also 6,4 mm Bohrung statt 6,2 mm (M6). Hebel 10,4 mm.
  Die Serie gibt es laut Mouser-Filter auch mit M6×0,75, die Teilenummer dafür ist nicht geprüft.
- **Elkos**: 100 µF statt 10 µF an C5/C6 (gleiche Bauform 5 × 11 mm, RM 2; der LF33 verträgt das), weil
  ein 10-µF-Typ in dieser Bauform nicht prüfbar war.
- **Drehschalter Lorlin CK1029** (= Reichelt DS 1) ist bei Mouser erst ab 27.01.2027 lieferbar. Ab Lager gibt
  es nur den Grayhill 56P30-01A12N für 32,57 €.
- Buchsenleisten 1×15 am Stück (Samtec SSW-115) statt 1×10 + 1×5.

## Löten

Reihenfolge von flach nach hoch, jeweils von der Oberseite stecken, unten löten:

1. Diode **D1**: Ring (Kathode) zum eckigen Pad / zum Strich im Druck (rechts).
2. Keramik-Kondensator C8 (100 nF) – ohne Polung.
3. Widerstände **R1–R6** stehend: Beine auf 2,54 mm biegen, der Körper steht über dem eckigen Pad 1.
   R1/R2 und R3/R4 sind 10k, R5 und R6 sind 1k (R6 sitzt unter R2 neben J2).
4. Regler **U3 LF33ABV**: Metallfahne zur Oberkante der Platine (Seite mit der Doppellinie im Druck),
   Beschriftung zum Nano. Pin 1 (Eingang) ist das eckige Pad.
5. Buchsenleisten für den Nano (2 × 1×15, von oben) und das Funkmodul (2×4, **von unten stecken, oben
   löten**): gerade ausrichten, zuerst nur je einen Pin löten, prüfen, dann den Rest. Tipp: Nano bzw.
   Modul zum Ausrichten einstecken. Die Buchse des Funkmoduls ist 8,5 mm hoch, das Modul hängt also
   8,5 mm unter der Platine; Lötstellen darunter vorher kurz schneiden.
6. XH-Stecker: liegende J3, J4, J6–J10 (Pin 1 = eckiges Pad, außen), stehende J2/J5 (Pin 1 = eckiges
   Pad, links oben bzw. rechts unten; Rastnase zur Kante) und die Schraubklemme J1 (Drahteinführung zur
   Unterkante).
7. Elkos C5, C6, C7: **langes Bein = Plus** = eckiges Pad, Plus-Zeichen im Druck; die bedruckte Hälfte des
   Kreises ist Minus.

## Erstes Einschalten

1. Board **ohne Nano und ohne Funkmodul** an den Akku bzw. ein Netzteil mit 7–9 V anschließen (J1, Plus
   links): Am VIN-Pad des Nano-Steckplatzes (rechte Leiste, oben) liegt die Spannung minus ca. 0,4 V.
   Sonst ist noch nichts versorgt.
2. Stromlos den **Nano** stecken, wieder einschalten: an `+` der Stecker ca. 5 V, am VCC-Pad der
   nRF-Buchse (von oben gesehen rechts oben, neben C8) 3,3 V.
3. Stromlos das **Funkmodul** stecken. USB und Akku dürfen gleichzeitig angeschlossen sein, wenn der Nano
   eine Diode zwischen USB-5V und dem 5V-Pin hat (Original: ja; bei Klonen mit dem Multimeter im
   Diodentest prüfen).
4. Spannung des Akkus: 6,5–12 V (z. B. 2S-LiPo oder 6–8 AA). Mit 4 AA (4,8–6 V) reicht es nach Diode
   und Nano-Regler nicht für stabile 5 V.

## Neu erzeugen

Alles in einem Schritt, mit dem Python von KiCad 10:

```
"C:/Users/braun/AppData/Local/Programs/KiCad/10.0/bin/python.exe" alles_erzeugen.py
```

Auf dem Mac:

```
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 alles_erzeugen.py
```

(Pillow muss in diesem Python installiert sein: `… /python3 -m pip install --user Pillow`.)

Einzelschritte: `make_footprints.py` (eigene Footprints), `make_sch.py` + `check_sch.py` (Schaltplan,
ERC, Netzliste, PDF), `make_pcb.py` (Platine), `check_design.py` (Vergleich mit config.h, main.cpp, Skizze
und Steckertabelle, Pinbelegungen), `make_fertigung.py` (DRC-Bericht, Gerber, Stückliste, Reichelt- und Mouser-Liste,
Druckvorlage, Bilder). Gleiche Eingaben ergeben gleiche Dateien.

| Datei / Ordner | Inhalt |
|---|---|
| `design.py` | Bauteile, Netze, Steckerbelegung (einzige Datenquelle) |
| `routes.py`, `silk.py` | Leiterbahnen (Wegpunkte, von Hand gelegt) und Bestückungsdruck |
| `reichelt.py`, `mouser.py` | Artikelnummern, Preise und Lieferbarkeit bei Reichelt bzw. Mouser (von Hand recherchiert, Stand im Kopf) |
| `senderboard.pretty/` | eigene Footprints (Nano-Sockel, nRF-Buchse, XH-Stecker mit größeren Pads) |
| `fertigung/` | Gerber-ZIP, Bohrdaten, Stückliste, Reichelt- und Mouser-Warenkorb, Positionen, DRC-Bericht, Druckvorlage 1:1 |
| `render/` | 3D-Ansichten und Bestückungsplan |
