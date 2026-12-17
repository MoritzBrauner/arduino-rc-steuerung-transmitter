# Universalsender MTX-47 (Arduino Nano + nRF24)

Stand 16.12.2026. Ein ausgeschlachteter **HPI MTX-47** wird zum Universalsender für mehrere Modelle:
Spur-G-Loks (Gartenbahn), Offroad-LKW, Panzer ([paffee](../paffee/)). Im Gehäuse sitzt eine eigene
Trägerplatine (Senderboard Rev B) mit einem **Arduino Nano** und einem Funkmodul
**nRF24L01+PA+LNA**. Der Sender schickt nur die rohen Stellungen aller Bedienelemente plus die am
Drehschalter gewählte Modellnummer. Was ein Schalter bedeutet, entscheidet der jeweilige Empfänger.

![Fernbedienung](hardware/fernbedienung.jpeg)

Der Aufdruck „DSM / AFS 2.4GHz" stammt vom Original, die Originalelektronik ist raus. Gefunkt wird
per nRF24 mit eigenem Protokoll.

## Kerndaten

| | |
|---|---|
| Gehäuse | HPI MTX-47, 2 Kreuzknüppel (je 2 Potis), 2 Schulterschalter, Antenne oben |
| Rechner | Arduino Nano (ATmega328P, 5 V, 16 MHz), PlatformIO `nanoatmega328new` |
| Funk | nRF24L01+PA+LNA mit SMA-Antenne, RF24-Bibliothek, 1 Mbps, Kanal 76, PA max, Auto-ACK |
| Platine | Senderboard Rev B, 45 × 90 mm, 2 Lagen, nur bedrahtete Bauteile, [hardware/senderboard/](hardware/senderboard/README.md) |
| Versorgung | Akku 6,5–12 V (z. B. 2S-LiPo) an Schraubklemme, Schottky-Diode als Verpolschutz, Regler des Nano macht 5 V, LF33 macht 3,3 V für das Funkmodul |
| Bedienelemente | 4 Stickachsen, 4 × 3-Stufen-Schalter, Schulter-Taster links (beide Richtungen), Schulterschalter rechts, Drehschalter Modellwahl 1×12, Reserve-Poti, Link-LED |
| Paket | 17 Byte, generisch (Rohwerte), siehe [Funkpaket](#funkpaket) |
| Modelle | 12 Adressen, Modell 0 = `00100` (bisherige Gartenbahn-Adresse) |

## Hardware

### Fernbedienung

Lage der Bedienelemente im Gehäuse (Draufsicht, Antenne oben):

```
  ┌─ Taster (EIN)-AUS-(EIN) ───────── Antenne ───────── Kippschalter EIN-AUS ─┐
  │  SC   SA              [Link-LED]              SB   SD                      │
  │                                                                            │
  │     ( Stick links )                       ( Stick rechts )                 │
  │       LX  /  LY                             RX  /  RY                      │
  │                                                                            │
  │  Drehschalter Modell 1…12                 Reserve-Poti S1                   │
  └────────────────────────────────────────────────────────────────────────────┘
```

| Element | Typ | Paketfeld | Werte |
|---|---|---|---|
| Stick links X / Y | Potis des MTX-47 (im Gehäuse) | `lx`, `ly` | 0–1023, kalibriert über `config.h` |
| Stick rechts X / Y | Potis des MTX-47 | `rx`, `ry` | 0–1023 |
| SA (oben links, innen) | Kippschalter EIN-AUS-EIN, analog | `sa` | 0 / 1 / 2 |
| SC (oben links, außen) | Kippschalter EIN-AUS-EIN, digital | `sc` | 0 / 1 / 2 |
| SB (oben rechts, innen) | Kippschalter EIN-AUS-EIN, analog | `sb` | 0 / 1 / 2 |
| SD (oben rechts, außen) | Kippschalter EIN-AUS-EIN, digital | `sd` | 0 / 1 / 2 |
| Schulter links | Taster (EIN)-AUS-(EIN), gefedert, beide Richtungen | `lz` | 0 = Richtung 1, 1 = Mitte, 2 = Richtung 2 |
| Schulter rechts | Kippschalter EIN-AUS, rastend (Original) | `rz` | 1 = eingeschaltet |
| Modellwahl (unten links) | Drehschalter 1×12 mit Widerstandskette 11 × 1k | `model` | 0–11, Stellung 1 = 0 |
| Reserve-Poti S1 (unten) | Poti 10k linear | `s1` | 0–1023 roh |
| Link-LED (oben Mitte, Lichtleiter) | LED 3 mm, optional | – | an, solange der Empfänger die Pakete bestätigt |

„Analog" heißt: Der Mittelkontakt des Schalters geht an einen Analogpin, die Außenkontakte an +5 V und
GND, ein Teiler 2 × 10k auf der Platine liefert in der Mittelstellung 2,5 V. „Digital" heißt: Der
Mittelkontakt liegt auf GND, jeder Außenkontakt hat seinen eigenen Digitalpin mit internem Pull-up.
Beides war nötig, weil der Nano nicht genug Digitalpins für vier 3-Stufen-Schalter hat.

Alles, was in einer oberen Gehäuseecke sitzt, hängt an einem gemeinsamen Kabelbaum und einem Stecker
(J2 links, J5 rechts). Die Potis, der Drehschalter, S1 und die LED haben je einen eigenen 3- bzw.
2-poligen Stecker. Belegung der Stecker, Kabelfarben und Verdrahtung der Widerstandskette:
[hardware/senderboard/README.md](hardware/senderboard/README.md#stecker). Bauteilliste mit
Reichelt-Nummern: [hardware/senderboard/fertigung/reichelt_warenkorb.csv](hardware/senderboard/fertigung/reichelt_warenkorb.csv),
alternativ mit Mouser-Nummern: [mouser_warenkorb.csv](hardware/senderboard/fertigung/mouser_warenkorb.csv).

### Senderboard Rev B

![Senderboard Rev B](hardware/senderboard/render/3d_oben.png)

Der Nano steckt in zwei Buchsenleisten, USB zeigt zur Unterkante. Das Funkmodul steckt in einer 2×4-Buchse
**auf der Unterseite** (oben passt es nicht ins Gehäuse) und ragt mit der SMA-Buchse über die Oberkante.
Die 3,3 V für das Funkmodul kommen aus einem eigenen LF33, weil der 3V3-Pin des Nano für das PA+LNA-Modul
zu schwach ist. Alles Weitere (Bestückung, Löten, Bestellen, Erstinbetriebnahme, KiCad) steht in
[hardware/senderboard/README.md](hardware/senderboard/README.md).

## Pinbelegung an den Stiftleisten

Arduino Nano von oben, **USB unten**, so wie er auf dem Senderboard steckt. Links die Digitalseite,
rechts die Analogseite.

| Belegung | Icon | Pin | | Pin | Icon | Belegung |
|---|---|---|---|---|---|---|
| Schulter-Taster links, Richtung 1 (über R6 1k) | 🔘 | D1/TX | | VIN | 🔋 | Akku über Diode D1 (6,5–12 V) |
| USB-Seriell RX – frei lassen | ❌ | D0/RX | | GND | ➖ | Masse |
| Reset – frei | | RST | | RST | | Reset – frei |
| Masse | ➖ | GND | | 5V | ➕ | +5 V für Potis, Schalter, LF33 |
| 3-Stufen SC links, Kontakt 1 | 🔀 | D2 | | A7 | 🔀 | 3-Stufen SA links, analog (Teiler R1/R2) |
| 3-Stufen SD rechts, Kontakt 2 | 🔀 | D3 | | A6 | 🔀 | 3-Stufen SB rechts, analog (Teiler R3/R4) |
| 3-Stufen SC links, Kontakt 2 | 🔀 | D4 | | A5 | 🕹️ | Stick links Y |
| Schulter-Taster links, Richtung 2 | 🔘 | D5 | | A4 | 🕹️ | Stick rechts Y |
| Schulterschalter rechts | 🔘 | D6 | | A3 | 🕹️ | Stick links X |
| nRF24 CE | 📡 | D7 | | A2 | 🕹️ | Stick rechts X |
| nRF24 CSN | 📡 | D8 | | A1 | 🔢 | Modellwahl, Schleifer der Widerstandskette |
| 3-Stufen SD rechts, Kontakt 1 | 🔀 | D9 | | A0 | 🎚️ | Reserve-Poti S1 |
| Link-LED über R5 1k | 💡 | D10 | | AREF | ❌ | frei |
| nRF24 MOSI | 📡 | D11 | | 3V3 | ❌ | frei (zu schwach für PA+LNA, dafür U3) |
| nRF24 MISO | 📡 | D12 | | D13 | 📡 | nRF24 SCK |

Belegt sind alle 20 I/O-Pins bis auf D0. D0 ist der Empfangspin der USB-Seriell-Schnittstelle und
bleibt für den Upload frei. Der IRQ-Pin des Funkmoduls ist nicht angeschlossen (die Firmware wertet
das Ergebnis von `radio.write()` aus). Es gibt keine Reserve mehr.

## Pinbelegung nach Baugruppe

| Baugruppe | Signal | Pin | Beschaltung / Hinweis |
|---|---|---|---|
| Sticks | LX / LY / RX / RY | A3 / A5 / A2 / A4 | Potis zwischen +5 V und GND, Schleifer an den Pin. Vertauschte Enden drehen nur die Richtung. Kalibrierung (Min/Max je Achse) in `config.h` |
| 3-Stufen analog | SA / SB | A7 / A6 | Mittelkontakt an den Pin, Teiler 2 × 10k auf der Platine: 0 / 2,5 / 5 V. Schwellen 256 / 768 in `config.h`. A6/A7 sind beim ATmega328P reine Analogeingänge, deshalb liegen die analogen Schalter dort |
| 3-Stufen digital | SC1 / SC2 | D2 / D4 | gegen GND, `INPUT_PULLUP`, LOW = Kontakt geschlossen, kein Widerstand auf der Platine |
| | SD1 / SD2 | D9 / D3 | wie SC |
| Schulter links | Richtung 1 / Richtung 2 | D1 / D5 | gegen GND, `INPUT_PULLUP`. **D1 ist TX der USB-Seriell-Schnittstelle:** nur mit `DEBUG false` ein Eingang, R6 1k in Reihe schützt den Pin, falls TX doch sendet. Upload nur mit Taster in Mittelstellung |
| Schulter rechts | SW_R | D6 | gegen GND, `INPUT_PULLUP` |
| Modellwahl | MODEL | A1 | Drehschalter 1×12, Kontakt 1 an GND, Kontakt 12 an +5 V, dazwischen 11 × 1k, Schleifer an den Pin: 0 … 5 V in Stufen von 0,45 V. Firmware rundet auf die nächste Stufe |
| Reserve | S1 | A0 | Poti wie die Sticks, roh ohne Kalibrierung |
| Link-LED | LED_LINK | D10 | HIGH = letztes Paket bestätigt, R5 1k auf der Platine (ca. 3 mA). D10 ist der SPI-SS-Pin und muss Ausgang bleiben, sonst fällt die SPI-Hardware in den Slave-Modus |
| Funk nRF24 | CE / CSN | D7 / D8 | frei wählbar, in `config.h` |
| | MOSI / MISO / SCK | D11 / D12 / D13 | Hardware-SPI des ATmega328P, nicht änderbar |
| | VCC | – | 3,3 V aus U3 LF33, Elko 100 µF + 100 nF direkt an der Buchse |
| Akku | VIN | VIN | 6,5–12 V über Schottky 1N5817 (Verpolschutz, ca. 0,4 V Abfall); der Linearregler des Nano macht 5 V. 4 × AA reichen nicht |

## Funkpaket

Aus [src/main.cpp](src/main.cpp). Der Empfänger muss die Struktur **identisch und `packed`** definieren.
Auf dem AVR gibt es keine Füllbytes, auf einem ESP32 ohne `packed` schon, dann passen die Offsets nicht.

```cpp
struct __attribute__((packed)) Data_Package {
  uint8_t  model;   // 0..11, Stellung des Drehschalters
  uint16_t lx;      // Sticks 0..1023 (kalibriert)
  uint16_t ly;
  uint16_t rx;
  uint16_t ry;
  uint16_t s1;      // Reserve-Poti roh 0..1023
  uint8_t  sa;      // 3-Stufen-Schalter: 0, 1 (Mitte), 2
  uint8_t  sb;
  uint8_t  sc;
  uint8_t  sd;
  uint8_t  lz;      // Schulter links: 0 = Richtung 1, 1 = Mitte, 2 = Richtung 2
  uint8_t  rz;      // Schulter rechts: 1 = eingeschaltet
};                  // 17 Byte
```

- RF24-Standardwerte: 1 Mbps, Kanal 76, CRC 16 Bit, Auto-ACK an, `RF24_PA_MAX`. Die Link-LED hängt am
  Rückgabewert von `radio.write()`, also an der Bestätigung durch den Empfänger.
- **Adresse = Modell:** `config::ADDRESSES[model]`, Modell 0 = `00100` (die bisherige Gartenbahn-Adresse,
  vorhandene Empfänger laufen weiter), Modell 1 = `00101` … Modell 11 = `00111`. Beim Drehen am
  Drehschalter stellt die Firmware die Schreibadresse um, es wird nichts gespeichert.
- Stellungen ohne Modell sind einfach Stellungen, auf denen niemand antwortet (LED bleibt aus).
- Empfänger sollten nach ~0,5 s ohne Paket auf Neutral gehen, damit beim Umschalten des Modells nichts
  weiterfährt.
- Das alte Gartenbahn-Paket (10 Byte: `lx, ly, lz, rx, ry, rz`) ist damit abgelöst. Empfänger, die es
  noch erwarten, bekommen falsche Werte und müssen auf das neue Paket umgestellt werden.

## Firmware

PlatformIO, Umgebung `nanoatmega328new` (Nano mit neuem Bootloader; für alte Klone `nanoatmega328`
in `platformio.ini` eintragen). Einzige Abhängigkeit: `nRF24/RF24`.

```bash
~/.platformio/penv/bin/pio run
```

```bash
~/.platformio/penv/bin/pio run -t upload
```

- **Vor dem Upload den linken Schulter-Taster loslassen** (Mittelstellung). Der Bootloader sendet über
  D1/TX; ist der Taster in Richtung 1 gedrückt, liegt der Pin über R6 auf GND und der Upload scheitert.
- `DEBUG true` in `main.cpp` schaltet `Serial` (9600 Baud) mit allen Rohwerten ein. Dann ist D1/TX kein
  Eingang mehr: Richtung 1 des Tasters liefert im Debug-Build nichts Sinnvolles. Im Normalbetrieb
  bleibt `DEBUG false`.
- Kalibrierung der Sticks: mit `DEBUG true` die Rohwerte an den Anschlägen ablesen und als Min/Max in
  `config::thresholds` eintragen. Die Firmware begrenzt und streckt die Achsen dann auf 0–1023.
- Pinbelegung in `include/config.h`. `hardware/senderboard/check_design.py` vergleicht die Datei und
  `main.cpp` mit der Platine und bricht ab, wenn etwas nicht zusammenpasst.

## Inhalt

| Pfad | Inhalt |
|---|---|
| [src/main.cpp](src/main.cpp) | Firmware: Eingänge lesen, Paket senden, Modellwahl, Link-LED |
| [include/config.h](include/config.h) | Pinbelegung, Modelladressen, Kalibrierwerte, Schaltschwellen |
| [platformio.ini](platformio.ini) | Board und Bibliotheken |
| [hardware/senderboard/README.md](hardware/senderboard/README.md) | Senderboard Rev B: Stecker, Kabelbaum, Löten, Bestellen, Erstinbetriebnahme, KiCad |
| [hardware/senderboard/entwurf_rev_b.md](hardware/senderboard/entwurf_rev_b.md) | Entwurf und Entscheidungen der Rev B, Routing-Plan |
| [hardware/senderboard/fertigung/](hardware/senderboard/fertigung/) | Gerber, Bohrdaten, Stückliste, Reichelt- und Mouser-Warenkorb, Druckvorlage 1:1 |
| [hardware/senderboard/render/](hardware/senderboard/render/) | 3D-Ansichten und Bestückungsplan |
| [hardware/PCB_Skizze.png](hardware/PCB_Skizze.png), [hardware/Skizze_PCB.FCStd](hardware/Skizze_PCB.FCStd) | Ursprüngliche Skizze: Außenmaß und Lage von Nano und Funkmodul im Gehäuse |
| [hardware/fernbedienung.jpeg](hardware/fernbedienung.jpeg) | Der MTX-47 vor dem Umbau auf Rev B |

## Status

- [x] Gehäuse MTX-47 ausgeschlachtet, Sticks und rechter Schulterschalter bleiben
- [x] Firmware (generisches Paket, Modellwahl, Link-LED), kompiliert
- [x] Senderboard Rev B entworfen, ERC/DRC sauber, Fertigungsdaten erzeugt
- [ ] Bohrungen am Gehäuse messen (Kippschalter 6,2 mm, Drehschalter 10 mm, Poti 7 mm), dann Bedienelemente bestellen
- [ ] Reserve-Poti (10k linear, Achse 6 mm) besorgen, Knöpfe für Drehschalter und Poti drucken
- [ ] Platine bei JLCPCB bestellen (Papiertest vorher, siehe Senderboard-README)
- [ ] Platine bestücken, Kabelbäume crimpen, Erstinbetriebnahme
- [ ] Sticks kalibrieren (`config::thresholds`)
- [ ] Empfänger auf das neue Paket umstellen (Gartenbahn, Panzer)
