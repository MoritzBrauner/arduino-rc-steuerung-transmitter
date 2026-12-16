# -*- coding: utf-8 -*-
"""
Senderboard (Arduino Nano + nRF24L01+PA+LNA) fuer den umgebauten HPI MTX-47 - Bauteile und Netze.

Einzige Datenquelle des Projekts. Reines Python ohne KiCad-Importe; alle anderen Skripte lesen nur
dieses Modul.

Quellen:
  include/config.h            -> Arduino-Pins (check_design.py liest die Datei und vergleicht)
  src/main.cpp              -> Schalter schalten gegen GND und werden mit INPUT_PULLUP gelesen
                               (kein Widerstand auf der Platine); 3-Stufen-Schalter SA/SB analog mit
                               Teiler 2 x 10k am Pin (0 / 2,5 / 5 V)
  hardware/PCB_Skizze.png,
  hardware/Skizze_PCB.FCStd -> Aussenmass 45 x 90 mm, Lage der nRF-Buchse (fest), Lage des Nano
  entwurf_rev_b.md          -> Bedienelemente und Steckerbelegung der Rev B

Inhalt:
  PARTS          Liste von dicts {ref, value, footprint, symbol, description, order}
  NETS           dict Netzname -> Liste (ref, pad)
  NC             bewusst unbeschaltete Pads
  NETCLASSES     Bahnbreiten je Netzklasse
  PIN_MAP        config.h-Name -> (Arduino-Pin, Nano-Pad, Ziel (ref, pad), Funktion)
  CONNECTORS     Steckerbelegung, unabhaengig von NETS getippt (Gegenprobe)
  PIN_FUNCTIONS  Datenblatt-Pinbelegung gepolter Bauteile (Gegenprobe)
  DIVIDERS       Spannungsteiler der analogen 3-Stufen-Schalter (Gegenprobe)

Nano-Sockel (senderboard:Arduino_Nano_Sockel): Pads 1..30 wie Module:Arduino_Nano und das Symbol
MCU_Module:Arduino_Nano_v3.x (1 = D1/TX ... 15 = D12, 16 = D13 ... 30 = VIN). Auf der Platine liegt der
Nano wie in der Skizze: Bauteilseite oben, USB an der Unterkante.
nRF-Buchse (senderboard:nRF24L01_PA_LNA_Buchse_2x04): Pads 1..8 = Modulpins GND, VCC, CE, CSN, SCK, MOSI,
MISO, IRQ, Lage wie RF_Module:nRF24L01_Breakout. Auf der Platine um 90 Grad gedreht und auf der UNTERSEITE
(make_pcb.FLIPPED, links/rechts gespiegelt: Pad 1 rechts): Modul unter der Platine, SMA zeigt nach oben
ueber die Oberkante hinaus. Oben passt das Modul nicht ins Gehaeuse.
"""

TITLE = "Senderboard MTX-47 (Nano + nRF24)"
REV = "B"
DATE = "2026-12-14"

# nRF24L01+PA+LNA: Modulpins 1..8
NRF_PINS = ["GND", "VCC", "CE", "CSN", "SCK", "MOSI", "MISO", "IRQ"]

# Arduino Nano: Pad -> Pinname (wie Symbol MCU_Module:Arduino_Nano_v3.x; check_design.py vergleicht)
NANO_PADS = {
    1: "D1/TX", 2: "D0/RX", 3: "~{RESET}", 4: "GND", 5: "D2", 6: "D3", 7: "D4", 8: "D5", 9: "D6", 10: "D7",
    11: "D8", 12: "D9", 13: "D10", 14: "D11", 15: "D12", 16: "D13", 17: "3V3", 18: "AREF", 19: "A0",
    20: "A1", 21: "A2", 22: "A3", 23: "A4", 24: "A5", 25: "A6", 26: "A7", 27: "+5V", 28: "~{RESET}",
    29: "GND", 30: "VIN",
}

# ---------------------------------------------------------------------------
# Footprints
# ---------------------------------------------------------------------------
FP_NANO = "senderboard:Arduino_Nano_Sockel"
FP_NRF = "senderboard:nRF24L01_PA_LNA_Buchse_2x04"
FP_R_V = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical"   # 0207 stehend, Lochabstand 2,54
FP_C_KER = "Capacitor_THT:C_Rect_L4.0mm_W2.5mm_P2.50mm"    # Vielschicht-Keramik 100 nF, RM 2,5 (ca. 4 x 2,5 mm)
FP_CP5 = "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm"         # 10 uF / 16 V (5 x 11)
FP_CP6 = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"         # 100 uF / 16 V (6,3 x 7..11)
FP_DO41 = "Diode_THT:D_DO-41_SOD81_P7.62mm_Horizontal"
FP_TO220 = "Package_TO_SOT_THT:TO-220-3_Vertical"
FP_TB2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
FP_HOLE = "MountingHole:MountingHole_3.2mm_M3"


def FP_XH(n):
    # Kopie der KiCad-Footprints mit Pads 1,8 x 2,0 mm (Restring >= 0,4 mm), siehe make_footprints.py
    return "senderboard:JST_XH_B%dB-XH-A_1x%02d_P2.50mm_Vertical" % (n, n)


XH_SIZES = (2, 3, 6, 7)  # verwendete Polzahlen (make_footprints.py)


def SYM_CONN(n):
    return "Connector_Generic:Conn_01x%02d" % n


# ---------------------------------------------------------------------------
# PARTS: description = deutsche Beschreibung (Stueckliste), order = Bestellhinweis
# ---------------------------------------------------------------------------
PARTS = []


def _p(ref, value, footprint, symbol, description, order):
    PARTS.append({"ref": ref, "value": value, "footprint": footprint, "symbol": symbol,
                  "description": description, "order": order})


_p("U1", "Arduino Nano", FP_NANO, "MCU_Module:Arduino_Nano_v3.x",
   "Steckplatz Arduino Nano (ATmega328P, 5 V): 2 Buchsenleisten 1x15, Reihenabstand 15,24 mm, USB unten",
   "2x Buchsenleiste 1x15, RM 2,54, gerade (oder 1x40 auf 15 kuerzen); Nano selbst ist vorhanden")
_p("U2", "nRF24L01+PA+LNA", FP_NRF, "RF:NRF24L01_Breakout",
   "Steckplatz Funkmodul nRF24L01+PA+LNA (SMA): Buchsenleiste 2x4 auf der Unterseite, Modul unter der Platine, Antenne nach oben",
   "1x Buchsenleiste 2x4, RM 2,54, gerade; Modul vorhanden")
_p("U3", "LF33ABV", FP_TO220, "Regulator_Linear:LF33_TO220",
   "LDO-Spannungsregler 3,3 V / 500 mA fuer das Funkmodul, aus +5 V des Nano (TO-220 stehend: 1 IN, 2 GND, 3 OUT)",
   "ST LF33ABV (TO-220), kein Kuehlkoerper noetig")
_p("D1", "1N5817", FP_DO41, "Diode:1N5817",
   "Schottky-Diode 1 A / 20 V: Akku -> VIN des Nano, Verpolschutz (Ring = Kathode)",
   "1N5817 (DO-41)")

_p("J1", "PWR", FP_TB2, "Connector:Screw_Terminal_01x02",
   "Schraubklemme 2-pol. RM 5,08 fuer den Akku: 1 = Plus (6,5..12 V), 2 = GND",
   "Phoenix MKDS 1,5/2-5,08 oder kompatibel (z. B. AKL 101-02)")
_p("J2", "ECKE_L", FP_XH(7), SYM_CONN(7),
   "Stecker Gehaeuseecke links, JST XH 7-pol. stehend an der Kante, Pin 1 oben: 1 GND, 2 +5 V, "
   "3 SA (3-Stufen analog, Mittelkontakt), 4 Taster Richtung 1 (D1/TX ueber R6), 5 SC1, 6 SC2 "
   "(3-Stufen digital, gegen GND), 7 Taster Richtung 2 (D5)",
   "JST B7B-XH-A (stehend)")
_p("J3", "POTI_LX", FP_XH(3), SYM_CONN(3),
   "Stecker Poti links X, JST XH 3-pol. wie Servokabel: 1 = GND (schwarz), 2 = +5 V (rot), 3 = Schleifer (weiss)",
   "JST B3B-XH-A (stehend)")
_p("J4", "POTI_LY", FP_XH(3), SYM_CONN(3),
   "Stecker Poti links Y, JST XH 3-pol. wie Servokabel: 1 = GND (schwarz), 2 = +5 V (rot), 3 = Schleifer (weiss)",
   "JST B3B-XH-A (stehend)")
_p("J5", "ECKE_R", FP_XH(6), SYM_CONN(6),
   "Stecker Gehaeuseecke rechts, JST XH 6-pol. stehend an der Kante, Pin 1 unten: 1 GND, 2 +5 V, "
   "3 SB (3-Stufen analog, Mittelkontakt), 4 SD1, 5 SD2 (3-Stufen digital, gegen GND), 6 Schulterschalter",
   "JST B6B-XH-A (stehend)")
_p("J6", "POTI_RX", FP_XH(3), SYM_CONN(3),
   "Stecker Poti rechts X, JST XH 3-pol. wie Servokabel: 1 = GND (schwarz), 2 = +5 V (rot), 3 = Schleifer (weiss)",
   "JST B3B-XH-A (stehend)")
_p("J7", "POTI_RY", FP_XH(3), SYM_CONN(3),
   "Stecker Poti rechts Y, JST XH 3-pol. wie Servokabel: 1 = GND (schwarz), 2 = +5 V (rot), 3 = Schleifer (weiss)",
   "JST B3B-XH-A (stehend)")
_p("J8", "MODELL", FP_XH(3), SYM_CONN(3),
   "Stecker Drehschalter Modellwahl, JST XH 3-pol.: 1 = GND, 2 = +5 V, 3 = Schleifer; Widerstandskette "
   "11 x 1k zwischen den Kontakten 1..12 sitzt am Schalter (0 .. 5 V in Stufen von 0,45 V)",
   "JST B3B-XH-A (stehend)")
_p("J9", "POTI_S1", FP_XH(3), SYM_CONN(3),
   "Stecker Reserve-Poti S1, JST XH 3-pol. wie Servokabel: 1 = GND, 2 = +5 V, 3 = Schleifer",
   "JST B3B-XH-A (stehend)")
_p("J10", "LED", FP_XH(2), SYM_CONN(2),
   "Stecker Link-LED (optional), JST XH 2-pol.: 1 = GND (Kathode), 2 = Anode (D10 ueber R5 1k)",
   "JST B2B-XH-A (stehend)")

_R = [
    ("R1", "10k", "Teiler SA: A7 -> +5 V", "Metallschicht 1/4 W (0207) stehend, 1 % oder 5 %"),
    ("R2", "10k", "Teiler SA: A7 -> GND (Mittelstellung = 2,5 V)", "Metallschicht 1/4 W (0207) stehend, 1 % oder 5 %"),
    ("R3", "10k", "Teiler SB: A6 -> +5 V", "Metallschicht 1/4 W (0207) stehend, 1 % oder 5 %"),
    ("R4", "10k", "Teiler SB: A6 -> GND (Mittelstellung = 2,5 V)", "Metallschicht 1/4 W (0207) stehend, 1 % oder 5 %"),
    ("R5", "1k", "Vorwiderstand Link-LED (D10 -> J10.2, ca. 3 mA)", "Metallschicht 1/4 W (0207) stehend, 1 % oder 5 %"),
    ("R6", "1k", "in Reihe J2 Pin 4 -> D1/TX: schuetzt den Pin, falls TX sendet (Debug, Upload) waehrend der Taster "
     "gehalten wird", "Metallschicht 1/4 W (0207) stehend, 1 % oder 5 %"),
]
for _ref, _val, _desc, _ord in _R:
    _p(_ref, _val, FP_R_V, "Device:R", "Widerstand %s, %s" % (_val, _desc), _ord)

_C = [
    ("C5", "10uF/16V", FP_CP5, "Device:C_Polarized", "Elko Eingang LF33 (+5 V)",
     "Elko 10 uF / 16 V radial, D 5 mm, RM 2"),
    ("C6", "10uF/16V", FP_CP5, "Device:C_Polarized",
     "Elko Ausgang LF33 (Datenblatt: 2..10 uF, ESR 0,1..10 Ohm)", "Elko 10 uF / 16 V radial, D 5 mm, RM 2"),
    ("C7", "100uF/16V", FP_CP6, "Device:C_Polarized", "Elko am Funkmodul (3,3 V RF, faengt Sendespitzen ab)",
     "Elko 100 uF / 16 V radial, D 6,3 mm, RM 2,5"),
    ("C8", "100nF", FP_C_KER, "Device:C", "Keramik direkt an der nRF-Buchse (VCC -> GND)",
     "Keramik 100 nF / 50 V, RM 2,5"),
]
for _ref, _val, _fp, _sym, _desc, _ord in _C:
    _p(_ref, _val, _fp, _sym, _desc, _ord)

for _i in range(1, 3):
    _p("H%d" % _i, "M3", FP_HOLE, "Mechanical:MountingHole",
       "Befestigungsloch M3 (3,2 mm, ohne Kupfer), optional, oben links / oben rechts",
       "M3-Schraube + Abstandshalter (nicht bei JLC bestellen)")

PARTS_BY_REF = {p["ref"]: p for p in PARTS}

# ---------------------------------------------------------------------------
# NETS
# ---------------------------------------------------------------------------
NETS = {}


def _c(net, *pins):
    lst = NETS.setdefault(net, [])
    for p in pins:
        ref, pad = p.split(".", 1)
        lst.append((ref, pad))


# Versorgung
_c("GND",
   "J1.2", "J2.1", "J3.1", "J4.1", "J5.1", "J6.1", "J7.1", "J8.1", "J9.1", "J10.1",
   "U1.4", "U1.29", "U2.1", "U3.2",
   "R2.2", "R4.2", "C5.2", "C6.2", "C7.2", "C8.2")
_c("VBAT", "J1.1", "D1.2")
_c("VIN", "D1.1", "U1.30")
_c("+5V", "U1.27", "J2.2", "J3.2", "J4.2", "J5.2", "J6.2", "J7.2", "J8.2", "J9.2", "U3.1", "C5.1",
   "R1.2", "R3.2")
_c("+3V3_RF", "U3.3", "C6.1", "C7.1", "C8.1", "U2.2")

# Analog: Potis, 3-Stufen-Schalter SA/SB (Teiler), Modellwahl
_c("A0_POTI_S1", "U1.19", "J9.3")
_c("A1_MODELL", "U1.20", "J8.3")
_c("A2_POTI_RX", "U1.21", "J6.3")
_c("A3_POTI_LX", "U1.22", "J3.3")
_c("A4_POTI_RY", "U1.23", "J7.3")
_c("A5_POTI_LY", "U1.24", "J4.3")
_c("A6_SCHALTER_SB", "U1.25", "J5.3", "R3.1", "R4.1")
_c("A7_SCHALTER_SA", "U1.26", "J2.3", "R1.1", "R2.1")

# Digital (gegen GND, interner Pull-up): 3-Stufen-Schalter SC/SD, Schulterschalter, LED
_c("SW_L1", "J2.4", "R6.1")
_c("D1_SW_L1", "R6.2", "U1.1")
_c("D2_SC1", "U1.5", "J2.5")
_c("D4_SC2", "U1.7", "J2.6")
_c("D5_SW_L2", "U1.8", "J2.7")
_c("D9_SD1", "U1.12", "J5.4")
_c("D3_SD2", "U1.6", "J5.5")
_c("D6_SW_R", "U1.9", "J5.6")
_c("D10_LED", "U1.13", "R5.1")
_c("LED_A", "R5.2", "J10.2")

# Funk nRF24 (Hardware-SPI des ATmega328P: D11 MOSI, D12 MISO, D13 SCK)
_c("D7_NRF_CE", "U1.10", "U2.3")
_c("D8_NRF_CSN", "U1.11", "U2.4")
_c("D11_NRF_MOSI", "U1.14", "U2.6")
_c("D12_NRF_MISO", "U1.15", "U2.7")
_c("D13_NRF_SCK", "U1.16", "U2.5")

# Bewusst unbeschaltet: Nano D0 (USB-Seriell RX), RESET, 3V3, AREF; nRF IRQ.
# D1/TX ist Eingang fuer den Taster (Serial nur im Debug-Build), siehe README.
NC = [("U1", str(n)) for n in (2, 3, 17, 18, 28)] + [("U2", "8")]

# Netze mit PWR_FLAG im Schaltplan (power_in-Pins ohne treibenden power_out)
ERC_PWR_FLAG_NETS = ["GND", "VIN"]

# ---------------------------------------------------------------------------
# Netzklassen (Bahnbreite mm). Abstaende 0,25 mm (JLCPCB kann 0,13)
# ---------------------------------------------------------------------------
NETCLASSES = {
    "Versorgung": {"width": 0.5, "clearance": 0.25, "nets": ["VBAT", "VIN", "+5V", "+3V3_RF"],
                   "note": "Akku, VIN, +5 V und 3,3 V RF (unter 0,3 A)"},
    "GND": {"width": 0.5, "clearance": 0.25, "nets": ["GND"], "note": "Masseflaechen oben und unten"},
}
_assigned = set(n for c in NETCLASSES.values() for n in c["nets"])
NETCLASSES["Signal"] = {"width": 0.3, "clearance": 0.25,
                        "nets": sorted(n for n in NETS if n not in _assigned),
                        "note": "Poti-, Schalter-, LED- und SPI-Signale"}

BOARD_RULES = {"layers": 2, "thickness_mm": 1.6, "copper_oz": 1, "min_annular_ring_mm": 0.3,
               "copper_to_edge_mm": 0.5, "silk_text_min_mm": 1.0, "width_mm": 45.0, "height_mm": 90.0}

# ---------------------------------------------------------------------------
# PIN_MAP: config.h-Name -> (Arduino-Pin, Nano-Pad, Ziel (ref, pad), Funktion)
# Analoge Eingaenge werden in main.cpp mit analogRead(n) gelesen: n = Analogkanal -> A<n>.
# ---------------------------------------------------------------------------
ANALOG_CHANNEL_NAMES = {"POTI_LX", "POTI_LY", "POTI_RX", "POTI_RY", "SWITCH_SA", "SWITCH_SB", "MODEL",
                        "POTI_S1"}
PIN_MAP = {
    "POTI_S1": ("A0", 19, ("J9", "3"), "Reserve-Poti S1, Schleifer"),
    "MODEL": ("A1", 20, ("J8", "3"), "Drehschalter Modellwahl, Schleifer der Widerstandskette"),
    "POTI_RX": ("A2", 21, ("J6", "3"), "Poti rechts X, Schleifer"),
    "POTI_LX": ("A3", 22, ("J3", "3"), "Poti links X, Schleifer"),
    "POTI_RY": ("A4", 23, ("J7", "3"), "Poti rechts Y, Schleifer"),
    "POTI_LY": ("A5", 24, ("J4", "3"), "Poti links Y, Schleifer"),
    "SWITCH_SB": ("A6", 25, ("J5", "3"), "3-Stufen SB rechts, Mittelkontakt (Teiler R3/R4)"),
    "SWITCH_SA": ("A7", 26, ("J2", "3"), "3-Stufen SA links, Mittelkontakt (Teiler R1/R2)"),
    "SWITCH_L1": ("D1", 1, ("R6", "2"), "Schulter-Taster links, Richtung 1 (Pull-up, ueber R6 an J2.4; TX nur im Debug)"),
    "SWITCH_SC1": ("D2", 5, ("J2", "5"), "3-Stufen SC links, Kontakt 1 (Pull-up)"),
    "SWITCH_SC2": ("D4", 7, ("J2", "6"), "3-Stufen SC links, Kontakt 2 (Pull-up)"),
    "SWITCH_L2": ("D5", 8, ("J2", "7"), "Schulter-Taster links, Richtung 2 (Pull-up)"),
    "SWITCH_SD1": ("D9", 12, ("J5", "4"), "3-Stufen SD rechts, Kontakt 1 (Pull-up)"),
    "SWITCH_SD2": ("D3", 6, ("J5", "5"), "3-Stufen SD rechts, Kontakt 2 (Pull-up)"),
    "SWITCH_R": ("D6", 9, ("J5", "6"), "Schulterschalter rechts (Pull-up)"),
    "LED_LINK": ("D10", 13, ("R5", "1"), "Link-LED ueber R5 1k an J10"),
    "CE": ("D7", 10, ("U2", "3"), "nRF CE"),
    "CSN": ("D8", 11, ("U2", "4"), "nRF CSN"),
}
# Feste SPI-Pins des ATmega328P (stehen nicht in config.h)
SPI_MAP = {"MOSI": ("D11", 14, ("U2", "6")), "MISO": ("D12", 15, ("U2", "7")), "SCK": ("D13", 16, ("U2", "5"))}

# ---------------------------------------------------------------------------
# CONNECTORS: Belegung laut README (Tabelle "Stecker"), unabhaengig getippt.
# Werte: Netz oder Arduino-Pin ("A0", "D7", ...) -> wird ueber NANO_PADS aufgeloest
# ---------------------------------------------------------------------------
CONNECTORS = {
    "J1": {1: "VBAT", 2: "GND"},
    "J2": {1: "GND", 2: "+5V", 3: "A7", 4: "SW_L1", 5: "D2", 6: "D4", 7: "D5"},
    "J3": {1: "GND", 2: "+5V", 3: "A3"},
    "J4": {1: "GND", 2: "+5V", 3: "A5"},
    "J5": {1: "GND", 2: "+5V", 3: "A6", 4: "D9", 5: "D3", 6: "D6"},
    "J6": {1: "GND", 2: "+5V", 3: "A2"},
    "J7": {1: "GND", 2: "+5V", 3: "A4"},
    "J8": {1: "GND", 2: "+5V", 3: "A1"},
    "J9": {1: "GND", 2: "+5V", 3: "A0"},
    "J10": {1: "GND", 2: "LED_A"},
    "U2": {1: "GND", 2: "+3V3_RF", 3: "D7", 4: "D8", 5: "D13", 6: "D11", 7: "D12", 8: None},
}

# PIN_FUNCTIONS: (ref, pad, Funktion, erwartetes Netz, Quelle)
PIN_FUNCTIONS = [
    ("U3", "1", "IN", "+5V", "ST LFxx Datenblatt / KiCad LF33_TO220: TO-220 Pin 1 = Eingang"),
    ("U3", "2", "GND", "GND", "LF33 TO-220: Pin 2 = GND (auch die Metallfahne)"),
    ("U3", "3", "OUT", "+3V3_RF", "LF33 TO-220: Pin 3 = Ausgang"),
    ("D1", "1", "Kathode", "VIN", "KiCad D_DO-41: Pad 1 = Kathode (Ring)"),
    ("D1", "2", "Anode", "VBAT", "KiCad D_DO-41: Pad 2 = Anode"),
    ("C5", "1", "+", "+5V", "KiCad CP_Radial: Pad 1 = Plus"),
    ("C6", "1", "+", "+3V3_RF", "KiCad CP_Radial: Pad 1 = Plus"),
    ("C7", "1", "+", "+3V3_RF", "KiCad CP_Radial: Pad 1 = Plus"),
    ("U1", "30", "VIN", "VIN", "Arduino Nano: VIN (6..20 V, Regler auf dem Nano)"),
    ("U1", "27", "+5V", "+5V", "Arduino Nano: 5V-Pin (Ausgang des Reglers bzw. USB)"),
    ("U2", "2", "VCC", "+3V3_RF", "nRF24L01: Pin 2 = VCC (1,9..3,6 V)"),
]

# DIVIDERS: (Netz des Mittelkontakts, Widerstand nach +5 V, Widerstand nach GND)
DIVIDERS = [
    ("A7_SCHALTER_SA", "R1", "R2"),
    ("A6_SCHALTER_SB", "R3", "R4"),
]

# Digital gelesene config.h-Namen: main.cpp muss sie mit INPUT_PULLUP setzen (kein Widerstand auf der Platine)
PULLUP_INPUTS = ["SWITCH_L1", "SWITCH_SC1", "SWITCH_SC2", "SWITCH_L2", "SWITCH_SD1", "SWITCH_SD2", "SWITCH_R"]


def pad_net_map():
    """(ref, pad) -> Netz. Bricht bei Doppelbelegung ab."""
    m = {}
    for net, pins in NETS.items():
        for rp in pins:
            if rp in m:
                raise ValueError("Pad %s.%s in zwei Netzen: %s und %s" % (rp[0], rp[1], m[rp], net))
            m[rp] = net
    return m
