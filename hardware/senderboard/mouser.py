# -*- coding: utf-8 -*-
"""
Mouser-Bestellnummern fuer das Senderboard, von Hand auf mouser.de recherchiert. Zweitquelle zu reichelt.py
(Reichelt hatte im Dezember 2026 Lieferprobleme).

Gleicher Aufbau wie reichelt.py: make_fertigung.py erzeugt daraus fertigung/mouser_warenkorb.csv. Die Mengen der
Platinenteile kommen aus design.PARTS, Kabelseite und Bedienelemente stehen hier direkt.
Preise sind Stueckpreise an der Staffel der Bestellmenge, inkl. MwSt. (mouser.de, Lieferort Deutschland).

Mouser-Warenkorb: "Bestellen" -> "BOM-Tool" -> CSV hochladen; Spalten "Mouser-Nr." und "Menge" zuordnen.
Versandkostenfrei ab 75 EUR (FedEx), sonst ca. 20 EUR. Mouser meldete am 17.12.2026 selbst "Verzoegerungen beim
Versand" wegen hoher Bestellmengen.
"""

STAND = "17.12.2026"

# Mouser-Nr. -> (Beschreibung, Stueckpreis EUR bei Bestellmenge, Lieferbarkeit)
ARTIKEL = {
    "200-SSW11501TS": ("Samtec SSW-115-01-T-S, Buchsenleiste 2,54 mm, 1x15, gerade, 8,5 mm hoch", 1.40, "1.080 ab Lager"),
    "200-SSW10401TD": ("Samtec SSW-104-01-T-D, Buchsenleiste 2,54 mm, 2x04, gerade", 0.773, "2.997 ab Lager"),
    "511-LF33ABV": ("ST LF33ABV, LDO 3,3 V / 0,5 A, TO-220", 1.30, "2.043 ab Lager"),
    "863-1N5817G": ("onsemi 1N5817G, Schottkydiode 20 V / 1 A, DO-41", 0.595, "13.698 ab Lager"),
    "651-1715721": ("Phoenix Contact 1715721, MKDS 1,5/2-5,08 Leiterplattenklemme 2-polig", 1.03, "8.401 ab Lager"),
    "306-B7BXHALFSNP": ("JST B7B-XH-A(LF)(SN), XH Stiftleiste gerade 1x7", 0.249, "5.468 ab Lager"),
    "306-B6BXHALFSN": ("JST B6B-XH-A(LF)(SN), XH Stiftleiste gerade 1x6", 0.204, "102.352 ab Lager"),
    "306-B3BXHALFSNP": ("JST B3B-XH-A(LF)(SN), XH Stiftleiste gerade 1x3", 0.115, "12.784 ab Lager"),
    "306-B2BXHALFSNP": ("JST B2B-XH-A(LF)(SN), XH Stiftleiste gerade 1x2", 0.089, "223.011 ab Lager"),
    "603-MFR-25FBF52-10K": ("Yageo MFR-25FBF52-10K, Metallschicht 10 kOhm, 0207, 1 % (Staffel ab 10)", 0.037, "55.217 ab Lager"),
    "603-MFR-25FBF52-1K": ("Yageo MFR-25FBF52-1K, Metallschicht 1 kOhm, 0207, 1 % (Staffel ab 10)", 0.037, "82.431 ab Lager"),
    "667-EEU-FR1C101": ("Panasonic EEU-FR1C101, Elko 100 uF / 16 V, 105 C, 5 x 11 mm, RM 2 "
                        "(statt 10 uF: gleiche Bauform, LF33 vertraegt mehr; 10 uF / 5x11 war bei Mouser nicht pruefbar)",
                        0.337, "4.495 ab Lager"),
    "667-EEU-FC1C101": ("Panasonic EEU-FC1C101, Elko 100 uF / 16 V, 105 C, 6,3 x 11 mm, RM 2,5", 0.408, "6.450 ab Lager"),
    "810-FG18X7R1H104KNT6": ("TDK FG18X7R1H104KNT06, Kerko 100 nF / 50 V, X7R, RM 2,5", 0.231, "20.953 ab Lager"),
    # Kabelseite
    "306-XHP-7": ("JST XHP-7, XH Buchsengehaeuse 1x7", 0.098, "3.655 ab Lager"),
    "306-XHP-6": ("JST XHP-6, XH Buchsengehaeuse 1x6", 0.089, "138.285 ab Lager"),
    "306-XHP-3": ("JST XHP-3, XH Buchsengehaeuse 1x3", 0.089, "204.753 ab Lager"),
    "306-XHP-2": ("JST XHP-2, XH Buchsengehaeuse 1x2", 0.089, "381.963 ab Lager"),
    "306-SXH-001T-P0.6": ("JST SXH-001T-P0.6, XH Crimpkontakt 22-28 AWG (Staffel ab 25)", 0.036, "579.599 ab Lager"),
    # Bedienelemente im Gehaeuse
    "612-100-C1111": ("E-Switch 100SP3T1B1M1QEH, Kippschalter SPDT EIN-AUS-EIN, Loetoesen, Hebel 10,4 mm, "
                      "Gewinde 1/4-40 (Bohrung 6,4 mm)", 4.39, "235 ab Lager"),
    "612-100-D1111": ("E-Switch 100SP4T1B1M1QEH, Kippschalter SPDT (EIN)-AUS-(EIN) gefedert, Loetoesen, Hebel 10,4 mm, "
                      "Gewinde 1/4-40 (Bohrung 6,4 mm)", 3.76, "280 ab Lager"),
    "10SM129": ("Lorlin CK1029, Drehschalter 1 Pol x 12 Stellungen, Loetoesen, 30 Grad", 5.53,
                "0 ab Lager, 46 erwartet ab 27.01.2027 (Alternative ab Lager: Grayhill 56P30-01A12N, 706-56P30-01A12N, 32,57 EUR)"),
    "604-WP7113GD": ("Kingbright WP7113GD, LED 5 mm gruen diffus, 30 mcd (innen ausreichend)", 0.204, "20.692 ab Lager"),
}

# Referenz -> [(Mouser-Nr., Stueck je Bauteil)]
BAUTEIL = {
    "U1": [("200-SSW11501TS", 2)],
    "U2": [("200-SSW10401TD", 1)],
    "U3": [("511-LF33ABV", 1)],
    "J1": [("651-1715721", 1)],
    "J2": [("306-B7BXHALFSNP", 1)], "J5": [("306-B6BXHALFSN", 1)],
    "J3": [("306-B3BXHALFSNP", 1)], "J4": [("306-B3BXHALFSNP", 1)],
    "J6": [("306-B3BXHALFSNP", 1)], "J7": [("306-B3BXHALFSNP", 1)],
    "J8": [("306-B3BXHALFSNP", 1)], "J9": [("306-B3BXHALFSNP", 1)],
    "J10": [("306-B2BXHALFSNP", 1)],
    "D1": [("863-1N5817G", 1)],
    "C8": [("810-FG18X7R1H104KNT6", 1)],
    "C5": [("667-EEU-FR1C101", 1)], "C6": [("667-EEU-FR1C101", 1)],
    "C7": [("667-EEU-FC1C101", 1)],
    "R1": [("603-MFR-25FBF52-10K", 1)], "R2": [("603-MFR-25FBF52-10K", 1)],
    "R3": [("603-MFR-25FBF52-10K", 1)], "R4": [("603-MFR-25FBF52-10K", 1)],
    "R5": [("603-MFR-25FBF52-1K", 1)], "R6": [("603-MFR-25FBF52-1K", 1)],
}

# Mindestmengen fuer die Preisstaffel: (Mouser-Nr., Bestellmenge mindestens)
MINDESTMENGE = {"603-MFR-25FBF52-10K": 10, "603-MFR-25FBF52-1K": 10, "306-SXH-001T-P0.6": 25}

# Kabelseite: (Mouser-Nr., Bedarf, Bestellmenge, Zweck)
KABEL = [
    ("306-XHP-7", 1, 1, "Kabel Gehaeuseecke links J2"),
    ("306-XHP-6", 1, 1, "Kabel Gehaeuseecke rechts J5"),
    ("306-XHP-3", 6, 6, "Kabel Potis J3, J4, J6, J7, Drehschalter J8, Reserve-Poti J9"),
    ("306-XHP-2", 1, 1, "Kabel LED J10"),
    ("306-SXH-001T-P0.6", 33, 40, "Kabel: 7 + 6 + 6 x 3 + 2 = 33 Kontakte, 7 Reserve fuer Fehlversuche"),
]

# Bedienelemente im Gehaeuse: (Mouser-Nr., Bedarf, Bestellmenge, Zweck)
BEDIENELEMENTE = [
    ("612-100-C1111", 4, 4, "3-Stufen-Schalter SA, SB (analog) und SC, SD (digital), EIN-AUS-EIN"),
    ("612-100-D1111", 1, 1, "Schulter-Taster links, gefedert, beide Richtungen (J2 Pin 4 und 7)"),
    ("10SM129", 1, 1, "Drehschalter Modellwahl J8, 12 Stellungen"),
    ("603-MFR-25FBF52-1K", 11, 13, "Widerstandskette 11 x 1k am Drehschalter (2 Reserve)"),
    ("604-WP7113GD", 1, 2, "Link-LED J10 (1 Reserve)"),
]

# Nicht in der Liste: wie in reichelt.py (Nano, Funkmodul, Schulterschalter rechts, Stickpotis vorhanden;
# Reserve-Poti anderweitig, Knoepfe 3D-Druck, Litze vorhanden)
NICHT_BESTELLT = {"H1": "Befestigungsloch (Schrauben/Abstandshalter je nach Gehaeuse)"}
NICHT_BESTELLT["H2"] = NICHT_BESTELLT["H1"]
