# -*- coding: utf-8 -*-
"""
Erzeugt das Layout (senderboard.kicad_pcb) aus design.py. Alle Leiterbahnen sind in routes.py von Hand
als Wegpunkte festgelegt (kein Autorouter), damit das Layout aufgeraeumt und nachvollziehbar bleibt.
Aufruf mit dem KiCad-Python:

    "C:/Users/braun/AppData/Local/Programs/KiCad/10.0/bin/python.exe" make_pcb.py [--drc]

Koordinaten: Platinenkoordinaten in mm, Ursprung = linke obere Ecke, x nach rechts, y nach unten
(wie im KiCad-Editor, Platine liegt bei (OX, OY) auf dem Blatt). Rotation in Grad gegen den Uhrzeigersinn.

Aufbau (Draufsicht, wie hardware/PCB_Skizze.png), Rev B:
  - 45 x 90 mm. nRF-Buchse fest an der Stelle aus der Skizze (Mitte 22,5 / 35,0 mm von links oben);
    das Modul steht nach oben, SMA und Modulende ragen ueber die Oberkante.
  - Arduino Nano senkrecht darunter, USB an der Unterkante.
  - Links von oben: 3,3-V-Regler, Eckenstecker J2 (stehend), Teiler R1/R2, Poti LY J4, Poti LX J3,
    Modellwahl J8, Reserve-Poti J9, LED J10 (unten links, R5 daneben).
    Rechts von oben: Eckenstecker J5 (stehend), Teiler R3/R4, Poti RY J7, Poti RX J6, unten die
    Akku-Klemme J1 mit Verpolschutz D1.
  - Der Nano ist fast voll belegt, die Luecken der linken Leiste sind als Durchgang weg. Deshalb:
    Unterseite: alle Signale der rechten Leiste, die nach links muessen (+5 V, A7, A5, A3, A1, A0),
      laufen unter dem Nano nach links (x 16,4 .. 19,4 senkrecht), um die Nano-Oberkante herum
      (Querbaender y 31,5 .. 44,4) in die linke Kantenspur (x 10,6 .. 12,4) zu den Steckern.
      Ausserdem D9 (durch die Luecke AREF/A0 der rechten Leiste) und die Querbaender von D3/D6
      oberhalb des Nano zur rechten Kante, VIN an der rechten Kante hoch, ein Stueck SCK.
    Oberseite: SPI im Kanal unter dem Nano, D3/D6 zwischen den Leisten hoch, +5 V an beiden Kanten,
      rechte Poti-Signale (x 31,7 .. 32,9), linke Digitalsignale (x 11,8 .. 13,0), 3,3 V RF.
    Reihenfolge der Spuren ist durch Kreuzungsfreiheit festgelegt (siehe entwurf_rev_b.md).
    Beide Lagen sonst Masseflaeche.
"""
import json
import math
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import design  # noqa: E402

KICAD_SHARE = os.path.normpath(os.path.join(os.path.dirname(sys.executable), "..", "share", "kicad"))
if not os.path.isdir(KICAD_SHARE):
    KICAD_SHARE = "/Applications/KiCad/KiCad.app/Contents/SharedSupport"
FP_DIR = os.path.join(KICAD_SHARE, "footprints")
LOCAL_FP = os.path.join(HERE, "senderboard.pretty")
PCB_FILE = os.path.join(HERE, "senderboard.kicad_pcb")
KICAD_CLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
if not os.path.exists(KICAD_CLI):
    KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
WORK = os.path.join(os.environ.get("TEMP", os.environ.get("TMPDIR", HERE)), "senderboard_pcb")

OX, OY = 50.0, 40.0           # Lage der Platine auf dem Blatt (nur kosmetisch)
EDGE_W = 0.1

# ---------------------------------------------------------------------------
# Grundmasse (Skizze: hardware/Skizze_PCB.FCStd, Skizzen-Ursprung = Mitte der nRF-Leiste)
# ---------------------------------------------------------------------------
P = 2.54
BOARD_W = design.BOARD_RULES["width_mm"]      # 45
BOARD_H = design.BOARD_RULES["height_mm"]     # 90

# nRF-Buchse: Mitte der 2x4-Leiste wie in der Skizze 35,0 mm unter der Oberkante, waagerecht mittig.
# Rev B: Buchse auf der UNTERSEITE (das Modul passt oben nicht ins Gehaeuse), Modul unter der Platine,
# Antenne weiter nach oben ueber die Oberkante. Footprint um 90 Grad gedreht und links/rechts gespiegelt
# (FLIPPED): Pad 1 rechts unten (26.31, 36.27), Pads 7/8 links (18.69). Reihen wie bisher.
NRF_CX, NRF_CY = BOARD_W / 2.0, 35.0
NRF_X, NRF_Y = round(NRF_CX - 1.5 * P, 3), round(NRF_CY + P / 2, 3)    # linke Spalte = (18.69, 36.27)
FLIPPED = {"U2"}                       # Footprints auf der Unterseite (links/rechts um Pad 1 gespiegelt)


def ncol(k):
    """x der k-ten Spalte der nRF-Buchse von links (k = 1..4). Gespiegelt: Pads 7/8, 5/6, 3/4, 1/2."""
    return round(NRF_X + (k - 1) * P, 3)


NROW_LO, NROW_HI = NRF_Y, round(NRF_Y - P, 3)   # untere Reihe (ungerade Pads), obere Reihe (gerade Pads)

# Nano: Skizze x -9..9 / y -9..-53 -> Platine 13,5..31,5 / 44..88. Pad 1 (D1/TX) oben links.
NANO_X, NANO_Y = round(BOARD_W / 2.0 - 7.62, 3), 47.81       # Pad 1 = (14.88, 47.81)
XL, XR = NANO_X, round(NANO_X + 15.24, 3)                    # linke / rechte Leiste (14.88 / 30.12)


def nano_y(n):
    """y des Nano-Pads n (1..15 links von oben, 16..30 rechts von unten)."""
    return round(NANO_Y + ((n - 1) if n <= 15 else (30 - n)) * P, 3)


def ngap(n):
    """y-Mitte der Luecke zwischen Pad n und n+1 der linken Leiste."""
    return round(NANO_Y + (n - 0.5) * P, 3)


# Koerper fuer die Hoehenpruefung (Bauteile darunter < 6 mm)
NANO_BODY = (NANO_X - 1.27, NANO_Y - 3.81, NANO_X + 16.51, NANO_Y + 39.37)
# Modulumriss: Skizze (Leiste quer mittig) vereinigt mit der Lage wie bei RF_Module:nRF24L01_Breakout
# (Leiste seitlich versetzt). Solange das echte Modul nicht nachgemessen ist, gilt die Vereinigung.
# Gilt fuer die Unterseite (dort sitzt das Modul); oben darf unter diesem Umriss alles stehen.
NRF_BODY = (NRF_X - 3.77, NRF_Y - 39.4, NRF_X + 13.35, NRF_Y + 2.81)
NRF_SIDE = "B"
# Zugang zur USB-Buchse an der Unterkante: hier keine hohen Bauteile (Stecker und Finger brauchen Platz)
USB_ZONE = (NANO_X + 3.81 - 4.0, BOARD_H - 6.0, NANO_X + 11.43 + 4.0, BOARD_H)
HOLES = {"H1": (3.5, 3.5), "H2": (BOARD_W - 3.5, 3.5)}   # unten links J10, unten rechts J1
HOLE_KEEPOUT_R = 3.2          # Kupfer- und Bauteilfreiheit um M3 (Schraubenkopf 5,5 mm)

# ---------------------------------------------------------------------------
# PLACEMENT: ref -> (x, y, rot). Ursprung der Bibliotheks-Footprints = Pad 1.
# ---------------------------------------------------------------------------
XH_L, XH_R = 4.2, BOARD_W - 4.2       # Pin 1 der liegenden XH-Stecker (aussen), Signal innen; Pinreihe der stehenden
Y_ECKE_L, Y_ECKE_R = 31.0, 46.0       # Pin 1 von J2 (oben, 7-polig: 31,0 .. 46,0) und J5 (unten, 6-polig: 46,0 .. 33,5)
Y_LY, Y_LX, Y_MODELL, Y_S1, Y_LED = 53.5, 61.0, 68.5, 76.0, 86.0   # linke liegende Stecker
Y_RY, Y_RX = 53.8, 62.0                                             # rechte liegende Stecker (tiefer als links: Platz fuer den Druck)

# Unterseite unter dem Nano: senkrechte Spuren (x) und Querbaender ueber dem Nano (y), rechte Leiste -> links.
# Flacher Nano-Pin = weiter rechts = hoeheres Band = weiter links in der Kantenspur = oberer Stecker.
UNDER_X = {"+5V": 19.5, "A7": 18.8, "A5": 18.2, "A3": 17.6, "A1": 17.0, "A0": 16.4}
BAND_Y = {"+5V": 31.5, "A7": 41.2, "A5": 42.0, "A3": 42.8, "A1": 43.6, "A0": 44.4}
LANE_L_B = {"A5": 10.6, "A3": 11.2, "A1": 11.8, "A0": 12.4}        # linke Kantenspur, Unterseite (zu Pin 3)
LANE_L_T = {"D1": 12.4, "D2": 11.8, "D4": 11.2, "D5": 10.6}        # linke Kantenspur, Oberseite (J2 -> Nano)
SA_X = 7.4                                                          # SA von J2 Pin 3 runter zum Band (Unterseite)
BAND_L_Y, BAND_L_X = 29.3, 12.5          # +5-V-Band links von x 12,5 hoeher (J2 Pin 1 sitzt jetzt bei y 31)                                                    # GND von R2 zum Nano-Pad 4 (Oberseite)
LANE_R_T = {"A6": 31.7, "A4": 32.3, "A2": 32.9}                    # rechte Spur, Oberseite (Nano -> Stecker)
LANE_R_B_D9 = 31.7                                                  # rechte Spur, Unterseite (D9 hoch zu J5)
D3_X, D6_X = 16.6, 17.4               # Oberseite zwischen den Nano-Leisten hoch, links an der nRF-Buchse vorbei
# SPI: Die gespiegelte Buchse hat die Pinfolge umgekehrt zur Nano-Pinfolge. Deshalb laufen die fuenf
# Leitungen oben in der Reihenfolge der Nano-Pins hoch (SPI_DOWN, tieferer Pin = weiter rechts), wechseln
# unter der Buchse in einem Kreuzungsfeld auf die Unterseite (je Signal eine Zeile SPI_ROW), und gehen
# an der Zielspalte (SPI_UP) wieder nach oben zum Pad; CSN und MOSI (obere Reihe) durch die Luecken
# zwischen den Pads der unteren Reihe.
SPI_DOWN = {"CE": 24.9, "CSN": 25.8, "MOSI": 26.6, "MISO": 27.5, "SCK": 28.4}   # Lochabstand der Vias >= 0,5
SPI_UP = {"MISO": 18.69, "MOSI": 19.96, "SCK": 21.23, "CSN": 22.5, "CE": 23.77}
SPI_ROW = {"MISO": 38.4, "MOSI": 39.5, "SCK": 40.6, "CSN": 41.7, "CE": 42.8}
D3_Y, D6_Y = 29.2, 30.1               # Querbaender ueber dem Nano (Unterseite) zur rechten Kante
D3_XR, D6_XR = 43.4, 42.6             # rechte Kante runter zu J5 Pin 5 / Pin 6
VIN_Y = 28.2                          # VIN quer ueber dem Nano (Unterseite), dann oben auf x 30,12 runter
EDGE_R = BOARD_W - 0.9                # 44.1: VIN unten an der rechten Kante, +5 V oben
EDGE_L = 1.5                          # +5 V an der linken Kante (oben)
VIA_5V_L, VIA_5V_R = 1.7, 41.3        # Lagenwechsel des +5-V-Bandes links / rechts
V5_JOG_Y, V5_JOG_X = 45.5, 30.0       # +5 V: unter dem SPI-Kreuzungsfeld nach rechts, an der Buchse vorbei hoch zum Band
D10_X = 13.3                          # D10 links neben der Nano-Leiste runter zu R5

PLACEMENT = {
    "U1": (NANO_X, NANO_Y, 0),
    "U2": (ncol(4), NRF_Y, 90),           # Pad 1 rechts; wird auf die Unterseite gespiegelt (FLIPPED)
    # --- links ---
    "J2": (XH_L, Y_ECKE_L, 270),          # stehend, Pin 1 oben, Koerper zur Kante
    "R1": (11.6, 33.3, 180),              # Pad 1 (SA) rechts, Pad 2 (+5 V) links (hoch zum Band)
    "R2": (11.6, 36.5, 180),              # Pad 1 (SA) rechts, Pad 2 (GND) links (Masseflaeche unten)
    "R6": (9.4, 39.6, 0),                 # 1k in Reihe: Pad 1 (J2.4) links, Pad 2 (D1) rechts
    "J4": (XH_L, Y_LY, 0),
    "J3": (XH_L, Y_LX, 0),
    "J8": (XH_L, Y_MODELL, 0),
    "J9": (XH_L, Y_S1, 0),
    "J10": (XH_L, Y_LED, 0),
    "R5": (11.4, 81.6, 180),              # Pad 1 (D10) rechts, Pad 2 (LED) links
    # --- rechts ---
    "J5": (XH_R, Y_ECKE_R, 90),           # stehend, Pin 1 unten, Koerper zur Kante
    "R4": (33.5, 42.5, 270),              # unter der SB-Bahn, stehend: Pad 1 (SB) oben, Pad 2 (GND) unten
    "R3": (33.5, 47.7, 0),                # darunter liegend: Pad 1 (SB) links, Pad 2 (+5 V) rechts (zur Kante)
    "J7": (XH_R, Y_RY, 180),
    "J6": (XH_R, Y_RX, 180),
    # --- 3,3 V fuer das Funkmodul (oben links) ---
    "U3": (4.0, 14.0, 0),                 # LF33 TO-220 stehend: 1 IN, 2 GND, 3 OUT; Fahne zur Oberkante
    "C5": (2.6, 20.5, 0),
    "C6": (9.08, 19.0, 0),
    "C7": (8.6, 25.5, 0),
    "C8": (ncol(4), 27.8, 90),            # ueber VCC der Buchse (Pad 2 rechts oben), Pad 2 (GND) oben
    # --- Einspeisung (unten rechts wie in der Skizze) ---
    "D1": (42.6, 76.4, 180),              # Kathode rechts (VIN), Anode links (an J1.1)
    "J1": (36.54, 84.0, 0),               # Kabel von unten, Pin 1 (+) links, Pin 2 (GND) rechts
    # --- Befestigung ---
    "H1": HOLES["H1"] + (0,), "H2": HOLES["H2"] + (0,),
}

# Bauhoehen (mm) fuer die Hoehenpruefungen
HEIGHT = {"P2.54mm_Vertical": 9.0, "Resistor_THT": 2.5, "C_Rect": 5.0, "CP_Radial_D5": 11.0, "CP_Radial_D6": 11.0, "TO-220": 19.0,
          "D_DO-41": 2.7, "JST_XH": 9.8, "TerminalBlock": 10.0, "MountingHole": 0.0, "Arduino_Nano": 8.5,
          "nRF24L01": 8.5}


def part_height(fpid):
    for k, h in HEIGHT.items():
        if k in fpid:
            return h
    return 20.0


# ---------------------------------------------------------------------------
# Hilfen
# ---------------------------------------------------------------------------
def mm(v):
    return int(round(v * 1e6))


def V(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


def unV(v):
    return (round(v.x / 1e6 - OX, 4), round(v.y / 1e6 - OY, 4))


def load_fp(fpid):
    lib, name = fpid.split(":", 1)
    path = LOCAL_FP if lib == "senderboard" else os.path.join(FP_DIR, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise RuntimeError("Footprint fehlt: " + fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def chain(pts):
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in pts:
        ch.Append(V(x, y))
    ch.SetClosed(True)
    return ch


def rect_pts(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def circle_pts(cx, cy, r, n=32):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def symbol_info():
    """Datasheet-Feld und Pinnamen der Schaltplansymbole (Feldgleichheit Schaltplan/Platine, NC-Netznamen)."""
    import make_sch
    info = {}
    for part in design.PARTS:
        lib, name = part["symbol"].split(":", 1)
        node = make_sch.flatten(lib, name)
        pins, _ = make_sch.sym_geometry(node)
        info[part["ref"]] = (make_sch.lib_prop(node, "Datasheet"), {pn["num"]: pn["name"] for pn in pins})
    return info


def nc_netname(ref, padnum, pinname):
    return "unconnected-(%s-%s-Pad%s)" % (ref, pinname.replace("/", "{slash}"), padnum)


# ---------------------------------------------------------------------------
# Platine
# ---------------------------------------------------------------------------
def build_board():
    board = pcbnew.NewBoard(PCB_FILE)
    board.SetCopperLayerCount(2)
    netmap = {}
    syminfo = symbol_info()
    for name in sorted(design.NETS):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netmap[name] = ni
    padnet = design.pad_net_map()
    for ref, num in design.NC:
        name = nc_netname(ref, num, syminfo[ref][1][num])
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netmap[name] = ni
        padnet[(ref, num)] = name
    for part in design.PARTS:
        ref = part["ref"]
        fp = load_fp(part["footprint"])
        fp.SetReference(ref)
        fp.SetValue(part["value"])
        for fld in fp.GetFields():
            if fld.GetName() == "Datasheet":
                fld.SetText(syminfo[ref][0])
            elif fld.GetName() == "Description":
                fld.SetText(part["description"])
        board.Add(fp)
        x, y, rot = PLACEMENT[ref]
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        if ref in FLIPPED:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)   # auf die Unterseite, um Pad 1 gespiegelt
        for pad in fp.Pads():
            net = padnet.get((ref, pad.GetNumber()))
            if net:
                pad.SetNet(netmap[net])
        # Referenz und Wert nur auf F.Fab (eigener Bestueckungsdruck in silkscreen())
        fp.Reference().SetLayer(pcbnew.F_Fab)
        fp.Value().SetLayer(pcbnew.F_Fab)
        fp.Value().SetVisible(False)
    tb = board.GetTitleBlock()
    tb.SetTitle(design.TITLE)
    tb.SetRevision(design.REV)
    tb.SetDate(design.DATE)
    tb.SetCompany("arduino-rc-steuerung - Sender HPI MTX-47")
    tb.SetComment(0, "Erzeugt mit make_pcb.py aus design.py - Aenderungen von Hand werden ueberschrieben")
    tb.SetComment(1, "Druckvorlage: in Originalgroesse (100 %) drucken, Kontrollmass 50 mm nachmessen")
    # Kontrollmass 50 mm auf F.Fab unter der Platine (nur fuer die 1:1-Druckvorlage, nicht in den Gerbern)
    yb = BOARD_H + 4.0
    for (x1, y1, x2, y2) in ((0, yb, 50, yb), (0, yb - 1, 0, yb + 1), (50, yb - 1, 50, yb + 1)):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(x1, y1))
        s.SetEnd(V(x2, y2))
        s.SetLayer(pcbnew.F_Fab)
        s.SetWidth(mm(0.2))
        board.Add(s)
    t = pcbnew.PCB_TEXT(board)
    t.SetText("Kontrollmass 50 mm - Ausdruck in 100 % (ohne Seitenanpassung)")
    t.SetLayer(pcbnew.F_Fab)
    t.SetTextSize(pcbnew.VECTOR2I(mm(1.5), mm(1.5)))
    t.SetTextThickness(mm(0.2))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    t.SetPosition(V(52.0, yb))
    board.Add(t)
    e = EDGE_W / 2.0
    corners = [(e, e), (BOARD_W - e, e), (BOARD_W - e, BOARD_H - e), (e, BOARD_H - e)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*corners[i]))
        s.SetEnd(V(*corners[(i + 1) % 4]))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(EDGE_W))
        board.Add(s)
    return board, netmap


def setup_rules(board):
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(mm(design.BOARD_RULES["thickness_mm"]))
    ds.m_MinClearance = mm(0.2)
    ds.m_TrackMinWidth = mm(0.25)
    ds.m_ViasMinSize = mm(0.6)
    ds.m_ViasMinAnnularWidth = mm(0.15)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_HoleToHoleMin = mm(0.5)
    ds.m_HoleClearance = mm(0.25)
    ds.m_CopperEdgeClearance = mm(design.BOARD_RULES["copper_to_edge_mm"])
    ds.m_MinSilkTextHeight = mm(1.0)
    ds.m_MinSilkTextThickness = mm(0.15)
    ds.m_SilkClearance = mm(0.1)
    ds.m_SolderMaskExpansion = mm(0.05)
    ds.m_SolderMaskMinWidth = mm(0.0)
    ds.m_MinResolvedSpokes = 1
    ds.SetAuxOrigin(V(0.0, BOARD_H))          # Positionsdatei: Ursprung linke untere Platinenecke
    ns = ds.m_NetSettings
    default = ns.GetDefaultNetclass()
    default.SetTrackWidth(mm(0.3))
    default.SetClearance(mm(0.25))
    default.SetViaDiameter(mm(0.8))
    default.SetViaDrill(mm(0.4))
    for cname in sorted(design.NETCLASSES):
        c = design.NETCLASSES[cname]
        nc = pcbnew.NETCLASS(cname)
        nc.SetTrackWidth(mm(c["width"]))
        nc.SetClearance(mm(c["clearance"]))
        nc.SetViaDiameter(mm(0.8))
        nc.SetViaDrill(mm(0.4))
        nc.SetDescription(c["note"])
        ns.SetNetclass(cname, nc)
        for net in c["nets"]:
            ns.SetNetclassPatternAssignment(net, cname)
    ns.RecomputeEffectiveNetclasses()
    tw = ds.m_TrackWidthList
    tw.clear()
    tw.append(0)
    for w in (0.3, 0.5, 0.8, 1.5):
        tw.append(mm(w))


def add_rule_area(board, name, pts, layers=("F", "B"), tracks=True, vias=True, pads=False, pour=True,
                  footprints=False):
    zone = pcbnew.ZONE(board)
    zone.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    for ly in layers:
        ls.AddLayer(pcbnew.F_Cu if ly == "F" else pcbnew.B_Cu)
    zone.SetLayerSet(ls)
    zone.SetZoneName(name)
    zone.SetDoNotAllowTracks(tracks)
    zone.SetDoNotAllowVias(vias)
    zone.SetDoNotAllowPads(pads)
    zone.SetDoNotAllowZoneFills(pour)
    zone.SetDoNotAllowFootprints(footprints)
    zone.Outline().RemoveAllContours()
    zone.Outline().AddOutline(chain(pts))
    board.Add(zone)
    return zone


def add_keepouts(board):
    for ref, (x, y) in sorted(HOLES.items()):
        add_rule_area(board, "Sperre " + ref, circle_pts(x, y, HOLE_KEEPOUT_R, 48))


def add_gnd_zone(board, netmap, layer, prio=0):
    zone = pcbnew.ZONE(board)
    zone.SetLayer(layer)
    zone.SetNet(netmap["GND"])
    zone.SetZoneName("GND oben" if layer == pcbnew.F_Cu else "GND unten")
    zone.SetAssignedPriority(prio)
    zone.Outline().RemoveAllContours()
    zone.Outline().AddOutline(chain(rect_pts(0, 0, BOARD_W, BOARD_H)))
    zone.SetMinThickness(mm(0.3))
    zone.SetLocalClearance(mm(0.3))
    zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    zone.SetThermalReliefGap(mm(0.4))
    zone.SetThermalReliefSpokeWidth(mm(0.5))
    zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(zone)
    return zone


def fill_zones(board):
    board.BuildConnectivity()
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    board.BuildConnectivity()


def pad_pos(board, ref, num):
    fp = board.FindFootprintByReference(ref)
    for pad in fp.Pads():
        if pad.GetNumber() == num:
            return unV(pad.GetPosition())
    raise KeyError("%s.%s" % (ref, num))


# ---------------------------------------------------------------------------
# Leiterbahnen: Wegpunkte. Punkte sind (x, y) oder "ref.pad"; "V" = Durchkontaktierung (Lagenwechsel).
# ---------------------------------------------------------------------------
def net_width(net):
    for c in design.NETCLASSES.values():
        if net in c["nets"]:
            return c["width"]
    return 0.3


ROUTES = []


def route(net, *pts, w=None, layer="F"):
    ROUTES.append((net, w or net_width(net), layer, list(pts)))


def build_routes(board, netmap):
    n_via = 0
    for net, w, layer, pts in ROUTES:
        ly = pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu
        prev = None
        for p in pts:
            if p == "V":
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(V(*prev))
                v.SetWidth(mm(0.8))
                v.SetDrill(mm(0.4))
                v.SetNet(netmap[net])
                board.Add(v)
                n_via += 1
                ly = pcbnew.B_Cu if ly == pcbnew.F_Cu else pcbnew.F_Cu
                continue
            q = pad_pos(board, *p.split(".")) if isinstance(p, str) else p
            if prev is not None and q != prev:
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(V(*prev))
                t.SetEnd(V(*q))
                t.SetWidth(mm(w))
                t.SetLayer(ly)
                t.SetNet(netmap[net])
                board.Add(t)
            prev = q
    return n_via


# ---------------------------------------------------------------------------
# Pruefungen der Platzierung
# ---------------------------------------------------------------------------
def bbox_mm(poly):
    bb = poly.BBox()
    return (bb.GetLeft() / 1e6 - OX, bb.GetTop() / 1e6 - OY, bb.GetRight() / 1e6 - OX, bb.GetBottom() / 1e6 - OY)


def rect_gap(a, b):
    dx = max(b[0] - a[2], a[0] - b[2], 0.0)
    dy = max(b[1] - a[3], a[1] - b[3], 0.0)
    return math.hypot(dx, dy)


def check_placement(board):
    probs = []
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    polys = {r: fp.GetCourtyard(pcbnew.B_CrtYd if r in FLIPPED else pcbnew.F_CrtYd) for r, fp in fps.items()}
    refs = sorted(polys)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            pa, pb = polys[a], polys[b]
            if not pa.OutlineCount() or not pb.OutlineCount():
                continue
            t = pa.CloneDropTriangulation()
            t.BooleanIntersection(pb)
            if t.OutlineCount() and t.Area() > 1e10:
                probs.append("Courtyard-Ueberlappung %s / %s" % (a, b))
    for ref in refs:
        if ref.startswith("H") or not polys[ref].OutlineCount():
            continue
        r = bbox_mm(polys[ref])
        h = part_height(design.PARTS_BY_REF[ref]["footprint"])
        for name, body, side in (("Nano", NANO_BODY, "F"), ("nRF-Modul", NRF_BODY, NRF_SIDE)):
            if ref in ("U1", "U2") or (ref in FLIPPED) != (side == "B"):
                continue
            inside = rect_gap(r, body) == 0.0
            if inside and h > 6.0:
                probs.append("%s (%.0f mm hoch) liegt unter dem %s" % (ref, h, name))
        # USB-Buchse: seitlich 4 mm frei fuer den Stecker, dort nur Bauteile < 5 mm
        if rect_gap(r, USB_ZONE) == 0.0 and h > 5.0 and ref != "U1":
            probs.append("%s (%.0f mm hoch) zu nah an der USB-Buchse" % (ref, h))
        for hr, (hx, hy) in HOLES.items():
            if hr != ref and polys[ref].Collide(V(hx, hy), mm(HOLE_KEEPOUT_R)):
                probs.append("%s im Freiraum von %s" % (ref, hr))
    return probs


def run_drc(path_out, parity=False):
    args = [KICAD_CLI, "pcb", "drc", "--severity-all", "--format", "json", "-o", path_out]
    if parity:
        args.append("--schematic-parity")
    subprocess.run(args + [PCB_FILE], capture_output=True, text=True)
    with open(path_out, encoding="utf-8") as fh:
        return json.load(fh)


def debug_png(board, path):
    """Schnellansicht fuer die Entwicklung: Pads, Courtyards, Bahnen (oben rot, unten blau)."""
    from PIL import Image, ImageDraw
    S = 16.0
    img = Image.new("RGB", (int(BOARD_W * S) + 20, int(BOARD_H * S) + 20), (255, 255, 255))
    d = ImageDraw.Draw(img, "RGBA")

    def T(x, y):
        return (10 + x * S, 10 + y * S)

    def poly(ps, **kw):
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            pts = [T(*unV(o.CPoint(k))) for k in range(o.PointCount())]
            if len(pts) > 2:
                d.polygon(pts, **kw)
    d.rectangle([T(0, 0), T(BOARD_W, BOARD_H)], outline=(0, 0, 0))
    for r in (NANO_BODY, NRF_BODY):
        d.rectangle([T(r[0], r[1]), T(r[2], r[3])], outline=(160, 160, 160))
    for fp in board.GetFootprints():
        poly(fp.GetCourtyard(pcbnew.F_CrtYd), outline=(0, 150, 0))
        for pad in fp.Pads():
            ps = pcbnew.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(ps, pcbnew.F_Cu, 0, mm(0.01), pcbnew.ERROR_INSIDE)
            poly(ps, fill=(200, 160, 60, 255))
        x, y = unV(fp.GetPosition())
        d.text(T(x + 0.5, y - 1.5), fp.GetReference(), fill=(0, 0, 0))
    def silk_item(it):
        ps = pcbnew.SHAPE_POLY_SET()
        if it.GetClass() in ("PCB_TEXT", "PCB_FIELD"):
            it.TransformTextToPolySet(ps, 0, mm(0.01), pcbnew.ERROR_INSIDE)
        else:
            it.TransformShapeToPolygon(ps, pcbnew.F_SilkS, 0, mm(0.01), pcbnew.ERROR_INSIDE)
        poly(ps, fill=(120, 0, 160, 255))
    for fp in board.GetFootprints():
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS:
                silk_item(g)
        if fp.Reference().IsVisible() and fp.Reference().GetLayer() == pcbnew.F_SilkS:
            silk_item(fp.Reference())
    for g in board.GetDrawings():
        if g.GetLayer() == pcbnew.F_SilkS:
            silk_item(g)
    for t in board.GetTracks():
        col = (220, 0, 0, 160) if t.GetLayer() == pcbnew.F_Cu else (0, 0, 220, 160)
        if t.GetClass() == "PCB_VIA":
            x, y = unV(t.GetPosition())
            d.ellipse([T(x - 0.4, y - 0.4), T(x + 0.4, y + 0.4)], fill=(0, 0, 0))
        else:
            d.line([T(*unV(t.GetStart())), T(*unV(t.GetEnd()))], fill=col, width=max(1, int(t.GetWidth() / 1e6 * S)))
    img.save(path)


def main():
    os.makedirs(WORK, exist_ok=True)
    pcbnew.KIID.SeedGenerator(20261210)
    board, netmap = build_board()
    setup_rules(board)
    add_keepouts(board)
    import routes  # noqa: F401  (fuellt ROUTES)
    routes.define(sys.modules[__name__])
    n_via = build_routes(board, netmap)
    add_gnd_zone(board, netmap, pcbnew.B_Cu)
    add_gnd_zone(board, netmap, pcbnew.F_Cu)
    for msg in check_placement(board):
        print("PLATZIERUNG:", msg)
    import silk
    for msg in silk.add_silkscreen(board, sys.modules[__name__]):
        print("DRUCK:", msg)
    pcbnew.SaveBoard(PCB_FILE, board)
    board = pcbnew.LoadBoard(PCB_FILE)
    fill_zones(board)
    pcbnew.SaveBoard(PCB_FILE, board)
    debug_png(board, os.path.join(WORK, "debug.png"))
    print("Vias (Signal/Versorgung):", n_via)
    if "--drc" in sys.argv:
        drc = run_drc(os.path.join(WORK, "drc.json"))
        for v in drc["violations"]:
            its = "; ".join("%s @(%.2f,%.2f)" % (i["description"][:60], i["pos"]["x"] - OX, i["pos"]["y"] - OY)
                            for i in v["items"])
            print("DRC %s %s: %s" % (v["severity"], v["type"], its))
        print("DRC: %d Verletzungen, %d nicht verbunden" % (len(drc["violations"]), len(drc["unconnected_items"])))
        for u in drc["unconnected_items"]:
            print("  offen:", "; ".join("%s @(%.2f,%.2f)" % (i["description"][:50], i["pos"]["x"] - OX,
                                                             i["pos"]["y"] - OY) for i in u["items"]))
    print("geschrieben:", PCB_FILE)


if __name__ == "__main__":
    main()
