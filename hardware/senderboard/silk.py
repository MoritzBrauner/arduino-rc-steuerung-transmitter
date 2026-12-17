# -*- coding: utf-8 -*-
"""
Bestueckungsdruck (Siebdruck oben) des Senderboards, wird von make_pcb.py aufgerufen.

- Referenzen (R1, C5, ...) auf bzw. neben den Bauteilen, Schrift 1,0 mm
- an jedem Stecker: Name mit Referenz und je Pin ein Zeichen (+ = +5 V, - = GND, S = Signal/Schleifer,
  bei den Eckensteckern A/B = 3-Stufen analog, 1/2 = 3-Stufen digital, T = Taster (links beide Richtungen),
  K = Kippschalter;
  LED: K = Kathode, A = Anode). Pin 1 ist das eckige Pad und hat zusaetzlich die Markierung des Footprints.
  Liegende Stecker: Zeichen ueber der Pinreihe. Stehende Stecker (J2, J5): Zeichen neben jedem Pin,
  Name darueber.
- Akku-Klemme (Spannung, Plus), Richtung von Nano (USB) und Funkmodul, Titel und Datum
check() meldet Texte, die Pads beruehren (Abstand < 0,1 mm wie die Siebdruck-Regel des DRC), sich ueberlappen
oder dem Platinenrand zu nahe kommen (Ziel: keine).
"""
import pcbnew

TXT = 1.0          # Schrifthoehe mm (>= 1,0 mm)
TH = 0.15          # Strichstaerke

# Zeichen je Pin
PIN_CHARS = {
    "J2": {1: "-", 2: "+", 3: "A", 4: "T", 5: "1", 6: "2", 7: "T"},
    "J5": {1: "-", 2: "+", 3: "B", 4: "1", 5: "2", 6: "K"},
    "J3": {1: "-", 2: "+", 3: "S"}, "J4": {1: "-", 2: "+", 3: "S"},     # Potis wie Servokabel:
    "J6": {1: "-", 2: "+", 3: "S"}, "J7": {1: "-", 2: "+", 3: "S"},     # schwarz, rot, weiss
    "J8": {1: "-", 2: "+", 3: "S"}, "J9": {1: "-", 2: "+", 3: "S"},
    "J10": {1: "K", 2: "A"},
}
CONN_NAMES = {"J2": "J2 L", "J5": "J5 ECKE R",      # links kurz: neben dem Namen sitzt C7
              "J4": "LY", "J3": "LX", "J8": "MW", "J9": "S1", "J10": "LED",
              "J7": "RY", "J6": "RX"}     # liegende: kurz, in der Zeichenzeile neben S (Referenz im Bestueckungsplan)

# Referenzen: feste Lage (x, y, Drehung). Bauteile ohne Eintrag: Referenz ausgeblendet.
REF_POS = {
    "D1": None,                                  # None = mittig auf dem Koerper
    "U3": (6.54, 9.2, 0),
    "C5": (3.6, 24.4, 0),
    "C6": (13.85, 19.0, 0),
    "C7": (14.45, 25.5, 0),
    "C8": (29.2, 27.0, 0),
    # R1-R4 (alle 10k, untereinander tauschbar) und R6 ohne Referenz: kein Platz neben den Eckensteckern
    "R5": (11.4, 84.3, 0),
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
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)            # von unten lesbar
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
        rot = m.PLACEMENT[ref][2] % 360
        x1, y1 = m.pad_pos(board, ref, "1")
        left = x1 < m.BOARD_W / 2
        if rot in (0, 180):
            # Zeichen zwischen dem eigenen Koerper (Oberkante y-2,46 bzw. y-3,51) und dem Stecker darueber
            y_pins = y1 - (3.2 if rot == 0 else 4.2)
            for num, ch in chars.items():
                x, _ = m.pad_pos(board, ref, str(num))
                add_text(board, m, ch, x, y_pins)
            # Name kurz in der Zeichenzeile, innen neben dem Signal-Pin (die Stecker stehen dicht untereinander);
            # beim 2-poligen J10 aussen neben Pin 1 (innen sitzt R5)
            # rechts: aussen neben Pin 1 (innen sitzt R3); links: innen neben S (aussen stoeren die Pin-1-Marken)
            xs, _ = m.pad_pos(board, ref, str(len(chars)))
            if not left:
                add_text(board, m, CONN_NAMES[ref], m.BOARD_W - 0.6, y_pins, justify="right")
            elif len(chars) == 2:
                add_text(board, m, CONN_NAMES[ref], 0.6, y_pins - 2.2, justify="left")   # J10: innen sitzt R5
            else:
                add_text(board, m, CONN_NAMES[ref], xs + 1.2, y_pins, justify="left")
        else:
            # stehend: Zeichen um 90 Grad gedreht neben der Pinreihe (zur Platinenmitte, zwischen Koerper und
            # Teilerwiderstaenden ist nur 1,35 mm Platz), Name darueber
            x_chars = x1 + 3.25 if left else x1 - 3.5
            ys = []
            for num, ch in chars.items():
                _, y = m.pad_pos(board, ref, str(num))
                add_text(board, m, ch, x_chars, y, rot=90)
                ys.append(y)
            y_name = min(ys) - 3.7
            if left:
                add_text(board, m, CONN_NAMES[ref], 0.6, y_name, justify="left")
            else:
                add_text(board, m, CONN_NAMES[ref], m.BOARD_W - 0.6, y_name, justify="right")
    # Akku-Klemme: Text senkrecht links neben D1/J1, Plus auf Hoehe der Pinreihe
    add_text(board, m, "J1 AKKU 6,5-12V", 32.7, 78.3, rot=90)
    add_text(board, m, "+", 32.7, 86.4)


def misc(board, m):
    # Nano: USB an der Unterkante (Pfeil), sichtbar beim Bestuecken
    x0 = m.BOARD_W / 2.0
    add_text(board, m, "USB", x0, 86.0)
    add_poly(board, m, [(x0 - 0.8, 87.0), (x0 + 0.8, 87.0), (x0, 88.2)])
    add_text(board, m, "NANO", x0, 45.8)
    # Funkmodul: Buchse und Modul sitzen auf der Unterseite, Antenne zeigt nach oben
    xm = 22.5
    add_text(board, m, "nRF24 auf Unterseite", xm, 23.0)
    add_text(board, m, "Antenne nach oben", xm, 21.0)
    add_poly(board, m, [(xm - 0.8, 19.7), (xm + 0.8, 19.7), (xm, 18.5)])
    add_text(board, m, "nRF24 Buchse", 22.5, 40.5, layer=pcbnew.B_SilkS)   # unten, spiegelverkehrt (kurz: R6 links)
    # Titel oben rechts
    xt = (32.3 + m.BOARD_W) / 2.0
    add_text(board, m, "Senderboard", xt, 11.0)
    add_text(board, m, "MTX-47 Rev %s" % m.design.REV, xt, 12.9)
    add_text(board, m, m.design.DATE, xt, 14.8)


def check(board, m, margin=0.1):
    """Druck darf keine Pads beruehren, sich nicht ueberlappen und muss im Platinenumriss bleiben."""
    probs = []
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            pads.append((fp.GetReference() + "." + p.GetNumber(), p.GetBoundingBox()))
    def glyph_box(t):
        # Umriss der Schrift selbst (das Textfeld ist hoeher als die Zeichen, bei gedrehten Zeichen
        # also breiter als noetig)
        ps = pcbnew.SHAPE_POLY_SET()
        t.TransformTextToPolySet(ps, 0, m.mm(0.01), pcbnew.ERROR_INSIDE)
        return ps.BBox() if ps.OutlineCount() else t.GetBoundingBox()

    items = []
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == "PCB_TEXT":
            items.append((d.GetText(), glyph_box(d)))
    for fp in board.GetFootprints():
        f = fp.Reference()
        if f.IsVisible() and f.GetLayer() == pcbnew.F_SilkS:
            items.append(("Ref " + fp.GetReference(), glyph_box(f)))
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
