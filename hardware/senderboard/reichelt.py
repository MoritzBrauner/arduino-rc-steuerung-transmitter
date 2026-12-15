# -*- coding: utf-8 -*-
"""
Reichelt-Bestellnummern fuer das Senderboard, von Hand auf reichelt.de recherchiert.

make_fertigung.py erzeugt daraus fertigung/reichelt_warenkorb.csv. Die Mengen kommen aus design.PARTS
(Referenzen x Stueck je Bauteil), nur die Kabelseite steht hier direkt.
Preise und Lieferbarkeit gelten fuer STAND. Vor dem Bestellen im Warenkorb pruefen.
Rev B: Die 6-poligen XH-Teile (JST XH6P ST / JST XH6P BU) und der 1k-Widerstand sind noch nicht auf
reichelt.de nachgesehen (Lieferbarkeit "pruefen").
"""

STAND = "11.12.2026"

# Artikel-Nr. bei Reichelt -> (Beschreibung, Einzelpreis EUR inkl. MwSt., Lieferbarkeit)
ARTIKEL = {
    "MPE 094-1-010": ("Buchsenleiste 2,54 mm, 1x10, gerade, 8,5 mm hoch", 0.44, "ab Lager"),
    "MPE 094-1-005": ("Buchsenleiste 2,54 mm, 1x05, gerade, 8,5 mm hoch", 0.29, "ab Lager"),
    "MPE 094-2-008": ("Buchsenleiste 2,54 mm, 2x04, gerade, 8,5 mm hoch", 0.34, "ab Lager"),
    "LF33ABV": ("LDO-Spannungsregler 3,3 V, 0,5 A, 1 %, TO-220 (ST)", 0.57, "ab Lager"),
    "MKDS 1,5 2 5,08": ("Phoenix Leiterplattenklemme MKDS 1,5/2-5,08, 2-polig", 0.98, "ab Lager"),
    "JST XH2P ST": ("JST XH Stiftleiste gerade, 1x2 (B2B-XH-A)", 0.17, "ab Lager"),
    "JST XH3P ST": ("JST XH Stiftleiste gerade, 1x3 (B3B-XH-A)", 0.21, "ab Lager"),
    "JST XH6P ST": ("JST XH Stiftleiste gerade, 1x6 (B6B-XH-A)", 0.30, "pruefen"),
    "1N 5817": ("Schottkydiode 20 V, 1 A, DO-41", 0.05, "ab Lager"),
    "X7R-2,5 100N KOM": ("Vielschicht-Kerko 100 nF, 100 V, X7R, RM 2,5", 0.05, "ab Lager"),
    "RD1C106M05011180": ("Elko radial 10 µF, 16 V, 105 °C, 5 x 11 mm, RM 2", 0.05, "ab Lager"),
    "KA-A 100U 16": ("Elko radial 100 µF, 16 V, 85 °C, 6,3 x 7 mm, RM 2,5", 0.21, "ab Lager"),
    "METALL 10,0K": ("Metallschichtwiderstand 10,0 kOhm, 0207, 1 %", 0.07, "ab Lager"),
    "METALL 1,00K": ("Metallschichtwiderstand 1,00 kOhm, 0207, 1 %", 0.07, "pruefen"),
    "JST XH2P BU": ("JST XH Buchsengehaeuse 1x2 (XHP-2), Kabelseite", 0.05, "ab Lager"),
    "JST XH3P BU": ("JST XH Buchsengehaeuse 1x3 (XHP-3), Kabelseite", 0.09, "ab Lager"),
    "JST XH6P BU": ("JST XH Buchsengehaeuse 1x6 (XHP-6), Kabelseite", 0.12, "pruefen"),
    "JST XH1 CKS": ("JST XH Crimpkontakt (SXH-001T-P0.6), 28-22 AWG", 0.04, "ab Lager"),
}

# Referenz -> [(Artikel-Nr., Stueck je Bauteil)]
BAUTEIL = {
    # je Nano-Reihe 1x10 + 1x05 stumpf aneinander = 15 Kontakte, nichts zu kuerzen
    "U1": [("MPE 094-1-010", 2), ("MPE 094-1-005", 2)],
    "U2": [("MPE 094-2-008", 1)],
    "U3": [("LF33ABV", 1)],
    "J1": [("MKDS 1,5 2 5,08", 1)],
    "J2": [("JST XH6P ST", 1)], "J5": [("JST XH6P ST", 1)],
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
    "R5": [("METALL 1,00K", 1)],
}

# Kabelseite: (Artikel-Nr., Bedarf, Bestellmenge, Zweck)
KABEL = [
    ("JST XH6P BU", 2, 2, "Kabel Gehaeuseecken J2, J5"),
    ("JST XH3P BU", 6, 6, "Kabel Potis J3, J4, J6, J7, Drehschalter J8, Reserve-Poti J9"),
    ("JST XH2P BU", 1, 1, "Kabel LED J10"),
    ("JST XH1 CKS", 32, 40, "Kabel: 2 x 6 + 6 x 3 + 1 x 2 = 32 Kontakte, 8 Reserve fuer Fehlversuche"),
]

# Nicht in der Liste: Befestigung (haengt vom Gehaeuse ab), Nano und Funkmodul (vorhanden),
# Schalter, Drehschalter und die 5 x 1k am Drehschalter
NICHT_BESTELLT = {"H1": "Befestigungsloch (Schrauben/Abstandshalter je nach Gehaeuse)"}
NICHT_BESTELLT["H2"] = NICHT_BESTELLT["H1"]
