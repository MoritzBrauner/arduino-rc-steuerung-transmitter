# -*- coding: utf-8 -*-
"""
Leiterbahnen des Senderboards als Wegpunkte (von Hand festgelegt, kein Autorouter).
Wird von make_pcb.py geladen: define(m) ruft m.route(netz, punkt, punkt, ..., w=breite, layer="F"/"B").
Punkte: (x, y) in mm (Platinenkoordinaten) oder "Ref.Pad". "V" = Durchkontaktierung (Lagenwechsel).

Lagen: F = Oberseite (Standard), B = Unterseite. Auf der Unterseite liegen nur:
  - die drei linken Signale A0/A1/A2: unter dem Nano hindurch (kreuzen dort die SPI-Leitungen der Oberseite)
    und durch Luecken der linken Nano-Leiste zu den Steckern links
  - +5 V vom Nano nach rechts und unter dem Nano hindurch nach links (beidseits Lagenwechsel auf oben)
  - VIN von der Akku-Klemme unten rechts an der rechten Kante hoch zum Nano
  - das letzte Stueck SCK zur Buchse (SCK liegt am Nano rechts, an der Buchse zwischen CSN und MOSI)
"""


def define(m):
    r = m.route
    ny = m.nano_y
    XL, XR = m.XL, m.XR                                # 14.88 / 30.12 (Nano-Leisten)
    c1, c2, c3, c4 = (m.ncol(k) for k in (1, 2, 3, 4))  # 18.69 / 21.23 / 23.77 / 26.31 (nRF-Spalten)
    MID = m.NRF_CY                                     # 35.0: Luecke zwischen den Reihen der Buchse
    YS, YY, YX = m.Y_SW, m.Y_POTI_Y, m.Y_POTI_X        # 36.0 / 52.0 / 68.13
    SWL, LY = m.LANE_SWL, m.LANE_LY                    # 11.6 / 10.85 (Unterseite links)
    SWR, RY = m.LANE_SWR, m.LANE_RY                    # 33.0 / 35.8 (Oberseite rechts)
    EDGE_R = m.EDGE_R                                  # 44.1: VIN an der rechten Kante (unten)
    S5R = m.SPINE_5V_R                                 # 42.9: +5 V rechts (oben)
    EDGE_L = 1.4                                       # +5 V an der linken Kante (oben)
    G56 = m.ngap(5)                                    # 59.24: Luecke D2/D3 der linken Leiste
    P2L, P2R = m.XH_L + 2.5, m.XH_R - 2.5              # 6.7 / 38.3: Pin 2 (+5 V) der Poti-Stecker
    DY = 1.75                                          # +5 V knapp unter Pin 1 (GND) vorbei zu Pin 2
    SCK_X = 27.8

    # =====================================================================
    # Funk: SPI im Kanal unter dem Nano (Oberseite), Spuren von links nach rechts CE, CSN, MOSI, MISO, SCK
    # =====================================================================
    r("D7_NRF_CE", "U1.10", (c2, ny(10)), "U2.3")
    r("D8_NRF_CSN", "U1.11", ((c2 + c3) / 2, ny(11)), ((c2 + c3) / 2, MID), "U2.4")
    r("D11_NRF_MOSI", "U1.14", ((c3 + c4) / 2, ny(14)), ((c3 + c4) / 2, MID), "U2.6")
    r("D12_NRF_MISO", "U1.15", (c4, ny(15)), "U2.7")
    r("D13_NRF_SCK", "U1.16", (SCK_X, ny(16)), (SCK_X, 40.0), "V", (c3, 40.0), "U2.5")

    # =====================================================================
    # Versorgung
    # =====================================================================
    # Akku: J1.1 -> D1 (Anode); D1 (Kathode) -> unten an der rechten Kante hoch -> VIN des Nano (Pad 30)
    r("VBAT", "J1.1", (34.98, 82.44), "D1.2")
    r("VIN", "D1.1", (EDGE_R, 74.9), (EDGE_R, 46.5), (31.42, 46.5), "U1.30", layer="B")
    # +5 V vom Nano: unten nach rechts, Lagenwechsel, oben an der Kante entlang. Schalter: Pin 1 aussen.
    # Potis (Servo-Reihenfolge - + S): Pin 2 in der Mitte, Abzweig unter Pin 1 (GND) hindurch.
    r("+5V", "U1.27", (S5R, ny(27)), "V", layer="B")
    r("+5V", "J5.1", (S5R, YS), (S5R, YX + DY), (P2R, YX + DY), "J6.2")
    r("+5V", (S5R, YY + DY), (P2R, YY + DY), "J7.2")
    # +5 V nach links: unten durch die Luecke D2/D3 der linken Leiste, Lagenwechsel, oben an der Kante
    r("+5V", "U1.27", (XR - 3.81, G56), (12.9, G56), "V", (EDGE_L, G56), layer="B")
    r("+5V", (EDGE_L, G56), (EDGE_L, YX + DY), (P2L, YX + DY), "J3.2")
    r("+5V", (EDGE_L, G56), (EDGE_L, 14.0), "U3.1")                  # LF33: Pin 1 = Eingang
    r("+5V", (EDGE_L, YY + DY), (P2L, YY + DY), "J4.2")
    r("+5V", (EDGE_L, YS), "J2.1")
    r("+5V", (EDGE_L, 20.5), "C5.1")
    # 3,3 V RF: Regler -> C6 -> C7 -> C8 -> VCC der Buchse
    r("+3V3_RF", "U3.3", "C6.1", (9.08, 21.0), (8.6, 21.5), "C7.1", (8.6, 31.6), (13.7, 31.6), "C8.1", "U2.2")

    # =====================================================================
    # Links (Unterseite): Schalter L (A2), Poti LY (A1), Poti LX (A0)
    # =====================================================================
    r("A2_SCHALTER_L", "U1.21", (XR - 3.81, m.ngap(8)), (SWL, m.ngap(8)), "R1.1", (SWL, YS), "J2.2", layer="B")
    r("A1_POTI_LY", "U1.20", (XR - 3.91, 69.3), (LY, 69.3), (LY, YY), "J4.3", layer="B")
    r("A1_POTI_LY", "J4.3", "C2.1")
    r("A0_POTI_LX", "U1.19", (XR - 1.14, m.PLACEMENT["C1"][1]), "C1.1", "J3.3", layer="B")

    # =====================================================================
    # Rechts (Oberseite): Schalter R (A5), Poti RY (A4), Poti RX (A3)
    # =====================================================================
    r("A5_SCHALTER_R", "U1.24", (SWR, ny(24)), "R2.1", (SWR, YS), "J5.2")
    r("A4_POTI_RY", "U1.23", (RY, ny(23)), "C4.1", "J7.3")
    r("A3_POTI_RX", "U1.22", "J6.3", "C3.1")
