# -*- coding: utf-8 -*-
"""
Reichelt-Bestellnummern fuer das Senderboard, von Hand auf reichelt.de recherchiert.

make_fertigung.py erzeugt daraus fertigung/reichelt_warenkorb.csv. Die Mengen kommen aus design.PARTS
(Referenzen x Stueck je Bauteil), nur die Kabelseite steht hier direkt.
Preise und Lieferbarkeit gelten fuer STAND. Vor dem Bestellen im Warenkorb pruefen.
BEDIENELEMENTE ist die Kabelseite des Gehaeuses (Schalter, Drehschalter, Poti, Knoepfe, LED, Litze);
die Mengen stehen dort direkt.
"""

STAND = "15.12.2026"

# Artikel-Nr. bei Reichelt -> (Beschreibung, Einzelpreis EUR inkl. MwSt., Lieferbarkeit)
ARTIKEL = {
    "MPE 094-1-010": ("Buchsenleiste 2,54 mm, 1x10, gerade, 8,5 mm hoch", 0.44, "ab Lager"),
    "MPE 094-1-005": ("Buchsenleiste 2,54 mm, 1x05, gerade, 8,5 mm hoch", 0.29, "ab Lager"),
    "MPE 094-2-008": ("Buchsenleiste 2,54 mm, 2x04, gerade, 8,5 mm hoch", 0.34, "ab Lager"),
    "LF33ABV": ("LDO-Spannungsregler 3,3 V, 0,5 A, 1 %, TO-220 (ST)", 0.57, "ab Lager"),
    "MKDS 1,5 2 5,08": ("Phoenix Leiterplattenklemme MKDS 1,5/2-5,08, 2-polig", 0.98, "ab Lager"),
    "JST XH2P ST": ("JST XH Stiftleiste gerade, 1x2 (B2B-XH-A)", 0.17, "ab Lager"),
    "JST XH3P ST": ("JST XH Stiftleiste gerade, 1x3 (B3B-XH-A)", 0.21, "ab Lager"),
    "JST XH6P ST": ("JST XH Stiftleiste gerade, 1x6 (B6B-XH-A)", 0.27, "ab Lager"),
    "JST XH7P ST": ("JST XH Stiftleiste gerade, 1x7 (B7B-XH-A)", 0.30, "ab Lager"),
    "1N 5817": ("Schottkydiode 20 V, 1 A, DO-41", 0.05, "ab Lager"),
    "X7R-2,5 100N KOM": ("Vielschicht-Kerko 100 nF, 100 V, X7R, RM 2,5", 0.05, "ab Lager"),
    "RD1C106M05011180": ("Elko radial 10 µF, 16 V, 105 °C, 5 x 11 mm, RM 2", 0.05, "ab Lager"),
    "KA-A 100U 16": ("Elko radial 100 µF, 16 V, 85 °C, 6,3 x 7 mm, RM 2,5", 0.21, "ab Lager"),
    "METALL 10,0K": ("Metallschichtwiderstand 10,0 kOhm, 0207, 1 %", 0.07, "ab Lager"),
    "METALL 1,00K": ("Metallschichtwiderstand 1,00 kOhm, 0207, 1 %", 0.08, "ab Lager"),
    "JST XH2P BU": ("JST XH Buchsengehaeuse 1x2 (XHP-2), Kabelseite", 0.05, "ab Lager"),
    "JST XH3P BU": ("JST XH Buchsengehaeuse 1x3 (XHP-3), Kabelseite", 0.09, "ab Lager"),
    "JST XH6P BU": ("JST XH Buchsengehaeuse 1x6 (XHP-6), Kabelseite", 0.15, "begrenzte Stueckzahl"),
    "JST XH7P BU": ("JST XH Buchsengehaeuse 1x7 (XHP-7), Kabelseite", 0.19, "ab Lager"),
    # Bedienelemente (Kabelseite im Gehaeuse)
    "MS 500C": ("Miniatur-Kippschalter 1x EIN-AUS-EIN, 6 A / 125 V, Bohrung 6,2 mm (M6x0,75), Loetanschluss", 2.99, "ab Lager"),
    "MS 500E": ("Miniatur-Kippschalter 1x (EIN)-AUS-(EIN) gefedert, 6 A / 125 V, Bohrung 6,2 mm", 3.49, "ab Lager"),
    "DS 1": ("Stufen-Drehschalter Lorlin, 1 Pol x 12 Stellungen, Loetoesen, Achse 6 mm, Raste verstellbar", 3.28, "ab Lager"),
    "PO6M-LIN 10K": ("Drehpotentiometer 10 kOhm linear, Achse 6 mm, Mono", 2.15, "lieferbar ab 21.12.2026"),
    "PO6M-LIN 4,7K": ("Drehpotentiometer 4,7 kOhm linear, Achse 6 mm, Mono (Ersatz fuer 10k)", 3.60, "ab Lager"),
    "KNEBEL 20-6 SW": ("Knebelknopf mit Markierung, D 20 mm, Achse 6 mm, schwarz", 2.70, "ab Lager"),
    "KNOPF 14M-6 SW": ("Potentiometerknopf mit Markierung, D 14 mm, Achse 6 mm, schwarz", 2.80, "ab Lager"),
    "5634G3C-KSA-A": ("LED 5 mm gruen, 1100 mcd, 90 Grad, klar", 0.14, "ab Lager"),
    "LITZE SW": ("Kupferlitze 0,14 mm2, 10 m, schwarz", 1.99, "ab Lager"),
    "LITZE RT": ("Kupferlitze 0,14 mm2, 10 m, rot", 1.99, "ab Lager"),
    "LITZE WS": ("Kupferlitze 0,14 mm2, 10 m, weiss", 1.99, "ab Lager"),
    "LITZE GE": ("Kupferlitze 0,14 mm2, 10 m, gelb", 1.99, "ab Lager"),
    "LITZE GN": ("Kupferlitze 0,14 mm2, 10 m, gruen", 1.99, "ab Lager"),
    "LITZE BL": ("Kupferlitze 0,14 mm2, 10 m, blau", 1.99, "ab Lager"),
    "JST XH1 CKS": ("JST XH Crimpkontakt (SXH-001T-P0.6), 28-22 AWG", 0.04, "ab Lager"),
}

# Referenz -> [(Artikel-Nr., Stueck je Bauteil)]
BAUTEIL = {
    # je Nano-Reihe 1x10 + 1x05 stumpf aneinander = 15 Kontakte, nichts zu kuerzen
    "U1": [("MPE 094-1-010", 2), ("MPE 094-1-005", 2)],
    "U2": [("MPE 094-2-008", 1)],
    "U3": [("LF33ABV", 1)],
    "J1": [("MKDS 1,5 2 5,08", 1)],
    "J2": [("JST XH7P ST", 1)], "J5": [("JST XH6P ST", 1)],
    "J3": [("JST XH3P ST", 1)], "J4": [("JST XH3P ST", 1)],
    "J6": [("JST XH3P ST", 1)], "J7": [("JST XH3P ST", 1)],
    "J8": [("JST XH3P ST", 1)], "J9": [("JST XH3P ST", 1)],
    "J10": [("JST XH2P ST", 1)],
    "D1": [("1N 5817", 1)],
    "C8": [("X7R-2,5 100N KOM", 1)],
    "C5": [("RD1C106M05011180", 1)], "C6": [("RD1C106M05011180", 1)],
    "C7": [("KA-A 100U 16", 1)],
    "R1": [("METALL 10,0K", 1)], "R2": [("METALL 10,0K", 1)],
    "R3": [("METALL 10,0K", 1)], "R4": [("METALL 10,0K", 1)],
    "R5": [("METALL 1,00K", 1)], "R6": [("METALL 1,00K", 1)],
}

# Kabelseite: (Artikel-Nr., Bedarf, Bestellmenge, Zweck)
KABEL = [
    ("JST XH7P BU", 1, 1, "Kabel Gehaeuseecke links J2"),
    ("JST XH6P BU", 1, 1, "Kabel Gehaeuseecke rechts J5"),
    ("JST XH3P BU", 6, 6, "Kabel Potis J3, J4, J6, J7, Drehschalter J8, Reserve-Poti J9"),
    ("JST XH2P BU", 1, 1, "Kabel LED J10"),
    ("JST XH1 CKS", 33, 40, "Kabel: 7 + 6 + 6 x 3 + 2 = 33 Kontakte, 7 Reserve fuer Fehlversuche"),
]

# Bedienelemente im Gehaeuse: (Artikel-Nr., Bedarf, Bestellmenge, Zweck). Nicht aus design.PARTS.
BEDIENELEMENTE = [
    ("MS 500C", 4, 4, "3-Stufen-Schalter SA, SB (analog) und SC, SD (digital), EIN-AUS-EIN"),
    ("MS 500E", 1, 1, "Schulter-Taster links, gefedert, beide Richtungen (J2 Pin 4 und 7)"),
    ("DS 1", 1, 1, "Drehschalter Modellwahl J8, 12 Stellungen"),
    ("METALL 1,00K", 11, 12, "Widerstandskette 11 x 1k am Drehschalter (1 Reserve; ab 10 Stueck guenstiger)"),
    ("PO6M-LIN 10K", 1, 1, "Reserve-Poti S1 (bei Lieferfrist: PO6M-LIN 4,7K nehmen, gleicher Code)"),
    ("KNEBEL 20-6 SW", 1, 1, "Zeigerknopf fuer den Drehschalter"),
    ("KNOPF 14M-6 SW", 1, 1, "Knopf fuer das Reserve-Poti"),
    ("5634G3C-KSA-A", 1, 2, "Link-LED J10 (1 Reserve)"),
    ("LITZE SW", 1, 1, "Kabel GND (schwarz), 10 m"),
    ("LITZE RT", 1, 1, "Kabel +5 V (rot), 10 m"),
    ("LITZE WS", 1, 1, "Kabel Signal / Schleifer (weiss), 10 m"),
    ("LITZE GE", 1, 1, "Kabel SC1/SD1 (gelb), 10 m"),
    ("LITZE GN", 1, 1, "Kabel SC2/SD2 (gruen), 10 m"),
    ("LITZE BL", 1, 1, "Kabel Schulterschalter (blau), 10 m"),
]

# Nicht in der Liste: Befestigung (haengt vom Gehaeuse ab), Nano und Funkmodul (vorhanden),
# Schulterschalter rechts (vorhanden), Stickpotis (im Gehaeuse), Schrumpfschlauch
NICHT_BESTELLT = {"H1": "Befestigungsloch (Schrauben/Abstandshalter je nach Gehaeuse)"}
NICHT_BESTELLT["H2"] = NICHT_BESTELLT["H1"]
