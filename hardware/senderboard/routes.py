# -*- coding: utf-8 -*-
"""
Leiterbahnen des Senderboards Rev B als Wegpunkte (von Hand festgelegt, kein Autorouter).
Wird von make_pcb.py geladen: define(m) ruft m.route(netz, punkt, punkt, ..., w=breite, layer="F"/"B").
Punkte: (x, y) in mm (Platinenkoordinaten) oder "Ref.Pad". "V" = Durchkontaktierung (Lagenwechsel).

Lagen: F = Oberseite (Standard), B = Unterseite. Die Konstanten (Spuren, Baender) stehen in make_pcb.py,
die Herleitung der Reihenfolge in entwurf_rev_b.md.

Unterseite:
  - rechte Nano-Leiste -> links: +5 V, A7 (SA), A5 (LY), A3 (LX), A1 (Modell), A0 (S1) laufen vom Pad
    nach links unter den Nano, senkrecht hoch (UNDER_X), ueber die Nano-Oberkante nach links (BAND_Y)
    und in der linken Kantenspur (LANE_L_B) runter zu Pin 3 der Stecker. SA geht hoch zu J2 Pin 3.
  - +5 V zusaetzlich vom Band nach rechts, Lagenwechsel bei VIA_5V_R, oben an der rechten Kante runter.
  - D9: Nano-Pad 12 -> unter dem Nano nach rechts, durch die Luecke AREF/A0 der rechten Leiste, in der
    rechten Spur hoch zu J5 Pin 4.
  - D3/D6: von den Vias ueber dem Nano quer nach rechts (D3_Y/D6_Y), an der rechten Kante runter zu
    J5 Pin 5 / Pin 6.
  - VIN: D1 -> rechte Kante hoch -> quer (VIN_Y) -> Via -> oben auf x 30,12 runter zu Nano Pad 30.
  - das SPI-Kreuzungsfeld unter der nRF-Buchse (die gespiegelte Buchse dreht die Pinfolge um).
Oberseite: SPI im Kanal, D3/D6 zwischen den Leisten hoch, +5 V beide Kanten mit Stichen, rechte Poti-Signale,
  linke Digitalsignale J2 -> Nano (D1 ueber R6), D10 -> R5 -> J10, Teiler R1..R4, 3,3 V RF.
"""


def define(m):
    r = m.route
    ny = m.nano_y
    XL, XR = m.XL, m.XR                                # 14.88 / 30.12 (Nano-Leisten)
    MID = m.NRF_CY                                     # 35.0: Luecke zwischen den Reihen der Buchse
    UX, BY = m.UNDER_X, m.BAND_Y
    LB, LT, RT = m.LANE_L_B, m.LANE_L_T, m.LANE_R_T
    EDGE_L, EDGE_R = m.EDGE_L, m.EDGE_R                # 1.5 / 44.1
    DY = 1.75                                          # +5 V knapp unter Pin 1 (GND) vorbei zu Pin 2
    P2L, P2R = m.XH_L + 2.5, m.XH_R - 2.5              # 6.7 / 38.3: Pin 2 (+5 V) der liegenden Stecker
    GAP_AREF_A0 = round((ny(19) + 0.9 + ny(18) - 0.65) / 2, 3)   # 77.145: Mitte der Luecke Pad 19 (rund) / 18 (oval)

    # =====================================================================
    # Funk: SPI. Oben im Kanal unter dem Nano in Nano-Pinfolge hoch (SPI_DOWN), unter der gespiegelten
    # Buchse Kreuzungsfeld auf der Unterseite (SPI_ROW), an der Zielspalte wieder hoch (SPI_UP).
    # =====================================================================
    def spi(net, key, nano_pad, nrf_pad, slot=False):
        xd, xu, yr = m.SPI_DOWN[key], m.SPI_UP[key], m.SPI_ROW[key]
        pts = ["U1.%d" % nano_pad, (xd, ny(nano_pad)), (xd, yr), "V", (xu, yr), "V"]
        if slot:                                   # obere Reihe: durch die Luecke der unteren Reihe, dann schraeg
            pts.append((xu, MID))
        pts.append("U2.%d" % nrf_pad)
        r(net, *pts)

    spi("D7_NRF_CE", "CE", 10, 3)
    spi("D8_NRF_CSN", "CSN", 11, 4, slot=True)
    spi("D11_NRF_MOSI", "MOSI", 14, 6, slot=True)
    spi("D12_NRF_MISO", "MISO", 15, 7)
    spi("D13_NRF_SCK", "SCK", 16, 5)

    # =====================================================================
    # Versorgung
    # =====================================================================
    # Akku: J1.1 -> D1 (Anode); D1 (Kathode) -> rechte Kante hoch (unten) -> quer ueber dem Nano -> oben runter
    r("VBAT", "J1.1", (34.98, 82.44), "D1.2")
    r("VIN", "D1.1", (EDGE_R, 74.9), (EDGE_R, m.VIN_Y), (XR, m.VIN_Y), "V", "U1.30", layer="B")
    # +5 V vom Nano: unten nach links unter dem Nano, senkrecht hoch, Band nach links und nach rechts
    # (unter den nRF-Pads nach rechts an der Buchse vorbei: zwischen den Buchsenspalten passt keine 0,5-mm-Bahn)
    r("+5V", "U1.27", (UX["+5V"], ny(27)), (UX["+5V"], m.V5_JOG_Y), (m.V5_JOG_X, m.V5_JOG_Y),
      (m.V5_JOG_X, BY["+5V"]), (m.BAND_L_X, BY["+5V"]), (m.BAND_L_X, m.BAND_L_Y), (m.VIA_5V_L, m.BAND_L_Y), "V",
      (EDGE_L, m.BAND_L_Y), layer="B")
    r("+5V", (m.V5_JOG_X, BY["+5V"]), (m.VIA_5V_R, BY["+5V"]), "V", (EDGE_R, BY["+5V"]), layer="B")
    # links (oben): Kante runter, Stiche zu Pin 2 der Stecker; hoch zum Regler
    r("+5V", (EDGE_L, m.BAND_L_Y), (EDGE_L, m.Y_S1 + DY), (P2L, m.Y_S1 + DY), "J9.2")
    r("+5V", (EDGE_L, m.Y_ECKE_L + 2.5), "J2.2")
    r("+5V", (EDGE_L, m.Y_LY + DY), (P2L, m.Y_LY + DY), "J4.2")
    r("+5V", (EDGE_L, m.Y_LX + DY), (P2L, m.Y_LX + DY), "J3.2")
    r("+5V", (EDGE_L, m.Y_MODELL + DY), (P2L, m.Y_MODELL + DY), "J8.2")
    r("+5V", (EDGE_L, m.BAND_L_Y), (EDGE_L, 14.0), "U3.1")                 # LF33: Pin 1 = Eingang
    r("+5V", (EDGE_L, 20.5), "C5.1")
    r("+5V", "R1.2", (m.PLACEMENT["R1"][0] - 2.54, m.BAND_L_Y), layer="B")  # Teiler SA nach +5 V
    # rechts (oben): Kante runter, Stiche zu Pin 2 der Stecker
    r("+5V", (EDGE_R, BY["+5V"]), (EDGE_R, m.Y_RX + DY), (P2R, m.Y_RX + DY), "J6.2")
    r("+5V", (EDGE_R, m.Y_ECKE_R - 2.5), "J5.2")
    r("+5V", (EDGE_R, m.Y_RY + DY), (P2R, m.Y_RY + DY), "J7.2")
    r("+5V", "R3.2", (m.PLACEMENT["R3"][0] + 2.54, 49.9), (EDGE_R, 49.9))   # Teiler SB nach +5 V (zwischen J5 und J7)
    # 3,3 V RF: Regler -> C6 -> C7 -> C8 -> VCC der Buchse
    r("+3V3_RF", "U3.3", "C6.1", (9.08, 21.0), (8.6, 21.5), "C7.1", (8.6, m.PLACEMENT["C8"][1]), "C8.1", "U2.2")

    # =====================================================================
    # Rechte Leiste -> links (Unterseite): unter dem Nano hoch, Band nach links, Kantenspur runter
    # =====================================================================
    def to_left(net, pad, key, lane_x, y_conn, target):
        r(net, "U1.%d" % pad, (UX[key], ny(pad)), (UX[key], BY[key]), (lane_x, BY[key]), (lane_x, y_conn), target,
          layer="B")

    # SA: Band hoch zu J2 Pin 3, Teiler R1/R2 daneben
    r("A7_SCHALTER_SA", "U1.26", (UX["A7"], ny(26)), (UX["A7"], BY["A7"]), (m.SA_X, BY["A7"]), (m.SA_X, m.Y_ECKE_L + 5.0),
      "J2.3", layer="B")
    r("A7_SCHALTER_SA", "J2.3", (7.6, m.Y_ECKE_L + 5.0), (7.6, 34.9), (m.PLACEMENT["R1"][0], 34.9), "R1.1")
    r("A7_SCHALTER_SA", (m.PLACEMENT["R1"][0], 34.9), "R2.1")
    # GND rechts: R4 Pad 2 und die Pin-1-Pads der rechten Stecker haengen oben zwischen den +5-V-Stichen in
    # abgeschnuerten Flaechenresten -> unten durchverbinden (R4.2 -> J5.1 -> J7.1 -> J6.1)
    r("GND", "R4.2", (m.XH_R - 5.3, m.Y_ECKE_R), "J5.1", "J7.1", "J6.1", (m.XH_R, 80.0), "J1.2", layer="B")
    # GND des Kreuzungsfelds: die Flaeche unter der nRF-Buchse ist von +5 V (Band, Jog, Abgang) und D9
    # eingeschlossen -> nRF-GND ueber eine Via und C8 Pad 2 (oben) an die Hauptflaeche
    r("GND", "U2.1", (27.7, 36.6), "V", (27.7, m.PLACEMENT["C8"][1] - 2.54), "C8.2", layer="B")
    # GND von Nano-Pad 29 (zwischen VIN und RESET eingeklemmt): kurzer Stummel nach links in die Masseflaeche
    # rechts unter dem Kreuzungsfeld; die haengt zwischen +5-V-Jog, D9 und den Via-Zeilen -> Naehvia an die
    # Oberseite neben R4
    r("GND", "U1.29", (28.6, ny(29)), layer="B")
    r("GND", (34.0, 35.2), "V", (34.0, 36.4), layer="B")
    # (R2 Pad 2 haengt ueber die Masseflaeche der Unterseite und die nRF-GND-Via an GND)
    to_left("A5_POTI_LY", 24, "A5", LB["A5"], m.Y_LY, "J4.3")
    to_left("A3_POTI_LX", 22, "A3", LB["A3"], m.Y_LX, "J3.3")
    to_left("A1_MODELL", 20, "A1", LB["A1"], m.Y_MODELL, "J8.3")
    to_left("A0_POTI_S1", 19, "A0", LB["A0"], m.Y_S1, "J9.3")

    # =====================================================================
    # Linke Leiste <- J2 (Oberseite): Pins 4, 5, 6 in der Kantenspur runter zu D2, D4, D5
    # =====================================================================
    r("SW_L1", "J2.4", (8.3, m.Y_ECKE_L + 7.5), "R6.1")
    r("D1_SW_L1", "R6.2", (LT["D1"], m.PLACEMENT["R6"][1] + 0.5), (LT["D1"], ny(1)), "U1.1")
    r("D2_SC1", "J2.5", (LT["D2"], m.Y_ECKE_L + 10.0), (LT["D2"], ny(5)), "U1.5")
    r("D4_SC2", "J2.6", (LT["D4"], m.Y_ECKE_L + 12.5), (LT["D4"], ny(7)), "U1.7")
    r("D5_SW_L2", "J2.7", (LT["D5"], m.Y_ECKE_L + 15.0), (LT["D5"], ny(8)), "U1.8")

    # =====================================================================
    # Rechte Seite (Oberseite): Poti-Signale vom Nano in Spuren zu den Steckern, SB zu J5 Pin 3 mit Teiler
    # =====================================================================
    r("A6_SCHALTER_SB", "U1.25", (RT["A6"], ny(25)), (RT["A6"], m.Y_ECKE_R - 5.0), "J5.3")
    r("A6_SCHALTER_SB", "R4.1", (m.PLACEMENT["R4"][0], m.Y_ECKE_R - 5.0))
    r("A6_SCHALTER_SB", "R3.1", (34.9, 46.5), (34.9, m.Y_ECKE_R - 5.0))
    r("A4_POTI_RY", "U1.23", (RT["A4"], ny(23)), (RT["A4"], m.Y_RY), "J7.3")
    r("A2_POTI_RX", "U1.21", (RT["A2"], ny(21)), (RT["A2"], m.Y_RX), "J6.3")

    # =====================================================================
    # Linke Leiste -> J5 (rechts): D9 unten durch die rechte Leiste, D3/D6 oben herum
    # =====================================================================
    r("D9_SD1", "U1.12", (16.1, 77.0), (28.8, 77.0), (29.5, GAP_AREF_A0), (m.LANE_R_B_D9, GAP_AREF_A0),
      (m.LANE_R_B_D9, m.Y_ECKE_R - 7.5), "J5.4", layer="B")
    r("D3_SD2", "U1.6", (m.D3_X, ny(6)), (m.D3_X, m.D3_Y), "V", (m.D3_XR, m.D3_Y), (m.D3_XR, m.Y_ECKE_R - 10.0), "J5.5")
    r("D6_SW_R", "U1.9", (m.D6_X, ny(9)), (m.D6_X, m.D6_Y), "V", (m.D6_XR, m.D6_Y), (m.D6_XR, m.Y_ECKE_R - 12.5), "J5.6")

    # =====================================================================
    # Link-LED: D10 -> R5 -> J10 Pin 2 (Oberseite)
    # =====================================================================
    r("D10_LED", "U1.13", (m.D10_X, ny(13) + 0.9), (m.D10_X, m.PLACEMENT["R5"][1]), "R5.1")
    r("LED_A", "R5.2", (m.PLACEMENT["R5"][0] - 2.54, m.Y_LED - 1.5), (m.XH_L + 2.5, m.Y_LED - 1.5), "J10.2")
