# -*- coding: utf-8 -*-
"""
Bestueckungsdruck (Siebdruck oben) des Senderboards, wird von make_pcb.py aufgerufen.

- Referenzen (R1, C1, ...) auf bzw. neben den Bauteilen, Schrift 1,0 mm
- an jedem Stecker: Name mit Referenz und je Pin ein Zeichen (+ = +5 V, - = GND, S = Signal/Schleifer);
  Pin 1 ist das eckige Pad und hat zusaetzlich die Markierung des Footprints
- Akku-Klemme (Spannung, Plus), Richtung von Nano (USB) und Funkmodul, Titel und Datum
check() meldet Texte, die Pads beruehren, sich ueberlappen oder dem Platinenrand zu nahe kommen (Ziel: keine).
"""
import pcbnew

TXT = 1.0          # Schrifthoehe mm (>= 1,0 mm)
TH = 0.15          # Strichstaerke

# Zeichen je Pin
PIN_CHARS = {
    "J2": {1: "+", 2: "S"}, "J5": {1: "+", 2: "S"},
    "J3": {1: "-", 2: "+", 3: "S"}, "J4": {1: "-", 2: "+", 3: "S"},     # Potis wie Servokabel:
    "J6": {1: "-", 2: "+", 3: "S"}, "J7": {1: "-", 2: "+", 3: "S"},     # schwarz, rot, weiss
}
CONN_NAMES = {"J2": "J2 SCHALTER L", "J4": "J4 POTI LY", "J3": "J3 POTI LX",
              "J5": "J5 SCHALTER R", "J7": "J7 POTI RY", "J6": "J6 POTI RX"}

# Referenzen: feste Lage (x, y, Drehung). Bauteile ohne Eintrag: Referenz ausgeblendet.
REF_POS = {
    "R1": None, "R2": None, "D1": None,          # None = mittig auf dem Koerper
    "U3": (6.54, 10.3, 0),
    "C5": (3.6, 24.4, 0),
    "C6": (10.33, 16.9, 0),
    "C7": (14.45, 25.5, 0),
    "C8": (13.3, 35.0, 0),
    "C2": (4.4, 57.5, 0),
    "C1": (4.4, 74.61, 0),
    "C4": (40.6, 58.5, 0),
    "C3": (40.6, 73.3, 0),
}


def add_text(board, m, txt, x, y, size=TXT, rot=0, justify="center", layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(m.mm(size), m.mm(size)))
    t.SetTextThickness(m.mm(TH if size <= 1.2 else size * 0.15))
    t.SetPosition(m.V(x, y))
    t.SetTextAngleDegrees(rot)
    t.SetHorizJustify({"left": pcbnew.GR_TEXT_H_ALIGN_LEFT, "right": pcbnew.GR_TEXT_H_ALIGN_RIGHT,
                       "center": pcbnew.GR_TEXT_H_ALIGN_CENTER}[justify])
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    board.Add(t)
    return t


def add_poly(board, m, pts, layer=pcbnew.F_SilkS):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_POLY)
    s.SetPolyPoints([m.V(x, y) for x, y in pts])
    s.SetFilled(True)
    s.SetLayer(layer)
    s.SetWidth(m.mm(0.1))
    board.Add(s)


def references(board, m):
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        f = fp.Reference()
        if ref not in REF_POS:
            f.SetVisible(False)
            continue
        f.SetLayer(pcbnew.F_SilkS)
        f.SetVisible(True)
        f.SetTextSize(pcbnew.VECTOR2I(m.mm(TXT), m.mm(TXT)))
        f.SetTextThickness(m.mm(TH))
        f.SetKeepUpright(True)
        pos = REF_POS[ref]
        if pos is None:
            cy = fp.GetCourtyard(pcbnew.F_CrtYd)
            f.SetPosition(cy.BBox().Centre())
            f.SetTextAngleDegrees(0)
        else:
            f.SetPosition(m.V(pos[0], pos[1]))
            f.SetTextAngleDegrees(pos[2])
    # Kathodenzeichen "K" des DO-41-Footprints entfernen (Ring im Druck genuegt, Text stoesst an J1)
    d1 = board.FindFootprintByReference("D1")
    for g in list(d1.GraphicalItems()):
        if g.GetClass() == "PCB_TEXT" and g.GetLayer() == pcbnew.F_SilkS and g.GetText() == "K":
            d1.Remove(g)


def connectors(board, m):
    for ref, chars in PIN_CHARS.items():
        rot = m.PLACEMENT[ref][2]
        _, y = m.pad_pos(board, ref, "1")
        # Koerper reicht links (Drehung 0) 2,35 mm, rechts (Drehung 180) 3,4 mm ueber die Pinreihe nach oben
        y_pins = y - (3.5 if rot == 0 else 4.5)
        for num, ch in chars.items():
            x, _ = m.pad_pos(board, ref, str(num))
            add_text(board, m, ch, x, y_pins)
        if rot == 0:
            add_text(board, m, CONN_NAMES[ref], 0.6, y_pins - 1.8, justify="left")
        else:
            add_text(board, m, CONN_NAMES[ref], m.BOARD_W - 0.6, y_pins - 1.8, justify="right")
    # Akku-Klemme: Text senkrecht links neben D1/J1, Plus auf Hoehe der Pinreihe
    add_text(board, m, "J1 AKKU 6,5-12V", 32.7, 78.3, rot=90)
    add_text(board, m, "+", 32.7, 86.4)


def misc(board, m):
    # Nano: USB an der Unterkante (Pfeil), sichtbar beim Bestuecken
    x0 = m.BOARD_W / 2.0
    add_text(board, m, "USB", x0, 86.0)
    add_poly(board, m, [(x0 - 0.8, 87.0), (x0 + 0.8, 87.0), (x0, 88.2)])
    add_text(board, m, "NANO", x0, 45.8)
    # Funkmodul (unter dem Modul, beim Bestuecken sichtbar)
    add_text(board, m, "nRF24 PA+LNA", x0, 30.0)
    add_text(board, m, "Modul nach oben", x0, 28.0)
    add_poly(board, m, [(x0 - 0.8, 26.4), (x0 + 0.8, 26.4), (x0, 25.2)])
    # Titel oben rechts
    xt = (32.3 + m.BOARD_W) / 2.0
    add_text(board, m, "Senderboard", xt, 11.0)
    add_text(board, m, "MTX-47 Rev %s" % m.design.REV, xt, 12.9)
    add_text(board, m, m.design.DATE, xt, 14.8)


def check(board, m, margin=0.15):
    """Druck darf keine Pads beruehren, sich nicht ueberlappen und muss im Platinenumriss bleiben."""
    probs = []
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            pads.append((fp.GetReference() + "." + p.GetNumber(), p.GetBoundingBox()))
    items = []
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == "PCB_TEXT":
            items.append((d.GetText(), d.GetBoundingBox()))
    for fp in board.GetFootprints():
        f = fp.Reference()
        if f.IsVisible() and f.GetLayer() == pcbnew.F_SilkS:
            items.append(("Ref " + fp.GetReference(), f.GetBoundingBox()))
    mg = m.mm(margin)
    for name, bb in items:
        x1, y1 = bb.GetLeft() - mg, bb.GetTop() - mg
        x2, y2 = bb.GetRight() + mg, bb.GetBottom() + mg
        for pname, pb in pads:
            if pb.GetLeft() < x2 and pb.GetRight() > x1 and pb.GetTop() < y2 and pb.GetBottom() > y1:
                probs.append("Druck '%s' beruehrt Pad %s" % (name, pname))
        bx1, by1 = m.unV(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop()))
        bx2, by2 = m.unV(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
        if bx1 < 0.3 or by1 < 0.3 or bx2 > m.BOARD_W - 0.3 or by2 > m.BOARD_H - 0.3:
            probs.append("Druck '%s' zu nah am Rand" % name)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i][1].Intersects(items[j][1]):
                probs.append("Druck '%s' ueberlappt '%s'" % (items[i][0], items[j][0]))
    return probs


def add_silkscreen(board, m):
    references(board, m)
    connectors(board, m)
    misc(board, m)
    return check(board, m)
