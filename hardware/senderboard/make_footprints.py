# -*- coding: utf-8 -*-
"""
Erzeugt die eigenen Footprints (senderboard.pretty/) und die Bibliothekstabellen des Projekts.
Deterministisch (keine UUIDs, keine Zeitstempel).

    python make_footprints.py

Footprints:
  Arduino_Nano_Sockel              Steckplatz Arduino Nano, 2 x Buchsenleiste 1x15, Reihen 15,24 mm. Pads 1..30
                                   wie Module:Arduino_Nano. Unbenutzte Pins haben ovale Pads (2,2 x 1,3 mm),
                                   damit zwischen ihnen eine 0,5-mm-Bahn durchpasst.
  nRF24L01_PA_LNA_Buchse_2x04      Buchse 2x4 fuer nRF24L01+PA+LNA, Pads wie RF_Module:nRF24L01_Breakout
                                   (Pad 2 neben Pad 1 in +x, Modul in +x). KiCads PinSocket_2x04 ist dazu
                                   gespiegelt nummeriert und darf nicht verwendet werden.
  JST_XH_B#B-XH-A_...              Kopien der KiCad-Footprints mit Pads 1,8 x 2,0 mm (Restring 0,4 mm)

Koordinaten in mm, x nach rechts, y nach unten (KiCad).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import design  # noqa: E402

LIB = "senderboard"
LIB_DIR = os.path.join(HERE, LIB + ".pretty")


def _kicad_share():
    cands = [os.environ.get("KICAD10_SHARE", "")]
    la = os.environ.get("LOCALAPPDATA", "")
    if la:
        cands.append(os.path.join(la, "Programs", "KiCad", "10.0", "share", "kicad"))
    cands += [r"C:\Program Files\KiCad\10.0\share\kicad", "/usr/share/kicad",
              "/Applications/KiCad/KiCad.app/Contents/SharedSupport"]
    for c in cands:
        if c and os.path.isdir(os.path.join(c, "footprints")):
            return c
    sys.exit("KiCad-10-Bibliotheken nicht gefunden (KICAD10_SHARE setzen)")


KICAD_FP = os.path.join(_kicad_share(), "footprints")

PAD_CONN = 1.8       # Buchsenleiste Nano, beschaltete Pins: Restring 0,4 mm
PAD_DRILL = 1.0
PAD_NC = (2.2, 1.3)  # unbeschaltete Nano-Pins: oval, Restring quer 0,6 / laengs 0,15 mm
NRF_PAD = 1.6        # nRF-Buchse: Restring 0,3 mm, damit zwischen den Pins eine 0,3-mm-Bahn passt

SILK_W = 0.15
FAB_W = 0.1
CRT_W = 0.05


def f(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _stroke(w):
    return "\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type solid)\n\t\t)\n" % f(w)


def fp_line(x1, y1, x2, y2, layer, w):
    return ("\t(fp_line\n\t\t(start %s %s)\n\t\t(end %s %s)\n" % (f(x1), f(y1), f(x2), f(y2))
            + _stroke(w) + '\t\t(layer "%s")\n\t)\n' % layer)


def fp_rect(x1, y1, x2, y2, layer, w):
    return ("\t(fp_rect\n\t\t(start %s %s)\n\t\t(end %s %s)\n" % (f(x1), f(y1), f(x2), f(y2))
            + _stroke(w) + "\t\t(fill no)\n" + '\t\t(layer "%s")\n\t)\n' % layer)


def fp_poly(pts, layer, w, fill=True):
    xy = " ".join("(xy %s %s)" % (f(x), f(y)) for x, y in pts)
    return ("\t(fp_poly\n\t\t(pts %s)\n" % xy + _stroke(w)
            + "\t\t(fill %s)\n" % ("yes" if fill else "no") + '\t\t(layer "%s")\n\t)\n' % layer)


def _effects(size, th, justify=None):
    s = "\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n\t\t\t\t(thickness %s)\n\t\t\t)\n" % (f(size), f(size), f(th))
    if justify:
        s += "\t\t\t(justify %s)\n" % justify
    return s + "\t\t)\n"


def fp_text(txt, x, y, layer, size=1.0, th=0.15, rot=0, justify=None):
    return ('\t(fp_text user "%s"\n\t\t(at %s %s %s)\n\t\t(layer "%s")\n' % (txt, f(x), f(y), f(rot), layer)
            + _effects(size, th, justify) + "\t)\n")


def prop(name, val, x, y, layer, size=1.0, th=0.15, hide=False):
    return ('\t(property "%s" "%s"\n\t\t(at %s %s 0)\n\t\t(layer "%s")\n' % (name, val, f(x), f(y), layer)
            + ("\t\t(hide yes)\n" if hide else "") + _effects(size, th) + "\t)\n")


def pad_tht(num, shape, x, y, sx, sy, drill):
    return ('\t(pad "%s" thru_hole %s\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(drill %s)\n'
            '\t\t(layers "*.Cu" "*.Mask")\n\t\t(remove_unused_layers no)\n\t)\n'
            % (num, shape, f(x), f(y), f(sx), f(sy), f(drill)))


def model(path, ox, oy, oz=0.0, rot=0):
    """3D-Modell; Versatz in Footprint-Koordinaten (y nach unten), KiCad erwartet y nach oben."""
    return ('\t(model "${KICAD10_3DMODEL_DIR}/%s"\n\t\t(offset\n\t\t\t(xyz %s %s %s)\n\t\t)\n'
            "\t\t(scale\n\t\t\t(xyz 1 1 1)\n\t\t)\n\t\t(rotate\n\t\t\t(xyz 0 0 %s)\n\t\t)\n\t)\n"
            % (path, f(ox), f(-oy), f(oz), f(rot)))


def footprint(name, descr, tags, ref_xy, val_xy, body, models=""):
    s = '(footprint "%s"\n\t(version 20241229)\n\t(generator "senderboard_make_footprints")\n' % name
    s += '\t(generator_version "1.0")\n\t(layer "F.Cu")\n'
    s += '\t(descr "%s")\n\t(tags "%s")\n' % (descr, tags)
    # Referenz nur auf F.Fab (der Bestueckungsdruck setzt eigene, gut lesbare Texte)
    s += prop("Reference", "REF**", ref_xy[0], ref_xy[1], "F.Fab", 1.0, 0.15)
    s += prop("Value", name, val_xy[0], val_xy[1], "F.Fab", 1.0, 0.15)
    s += "\t(attr through_hole)\n\t(duplicate_pad_numbers_are_jumpers no)\n"
    s += body
    s += "\t(embedded_fonts no)\n"
    s += models
    s += ")\n"
    return s


def tri(x, y, d, size=0.8):
    """Gefuelltes Dreieck mit Spitze bei (x, y), zeigt in Richtung d (R, L, U, D)."""
    a, b = size, size * 0.6
    return {"R": [(x - a, y - b), (x - a, y + b), (x, y)], "L": [(x + a, y - b), (x + a, y + b), (x, y)],
            "D": [(x - b, y - a), (x + b, y - a), (x, y)], "U": [(x - b, y + a), (x + b, y + a), (x, y)]}[d]


# ---------------------------------------------------------------------------
# Arduino Nano (Ursprung = Pad 1, wie Module:Arduino_Nano)
# ---------------------------------------------------------------------------
NANO_ROW = 15.24
NANO_BODY = (-1.27, -3.81, 16.51, 39.37)      # Nano-Platine laut Module:Arduino_Nano (F.Fab)
NANO_USB = (3.81, 31.75, 11.43, 41.91)        # USB-Buchse (Mini-USB), ragt 2,54 mm ueber die Nano-Platine


def nano_pos(n):
    if n <= 15:
        return (0.0, (n - 1) * 2.54)
    return (NANO_ROW, (30 - n) * 2.54)


def make_nano():
    nc = {int(pad) for ref, pad in design.NC if ref == "U1"}
    b = ""
    x1, y1, x2, y2 = NANO_BODY
    b += fp_rect(x1, y1, x2, y2, "F.Fab", FAB_W)
    b += fp_rect(*NANO_USB, "F.Fab", FAB_W)
    b += fp_text("USB", (NANO_USB[0] + NANO_USB[2]) / 2, 37.5, "F.Fab", 1.0, 0.15)
    b += fp_text("${REFERENCE}", NANO_ROW / 2, 4.0, "F.Fab", 1.2, 0.18)
    for n in range(1, 31):
        x, y = nano_pos(n)
        lab = design.NANO_PADS[n].replace("~{RESET}", "RST")
        if n in nc:
            lab = "(" + lab + ")"
        left = n <= 15
        b += fp_text(lab, x + (2.0 if left else -2.0), y, "F.Fab", 0.7, 0.1, justify="left" if left else "right")
    # Silk: Umriss der Buchsenleisten, Pin-1-Dreieck, Ecken der Nano-Platine
    for x in (0.0, NANO_ROW):
        b += fp_rect(x - 1.35, -1.35, x + 1.35, 35.56 + 1.35, "F.SilkS", SILK_W)
    b += fp_poly(tri(-1.6, 0, "R", 0.7), "F.SilkS", SILK_W)
    # Courtyard: nur die beiden Leisten (unter dem Nano sind flache Bauteile erlaubt)
    for x in (0.0, NANO_ROW):
        b += fp_rect(x - 1.77, -1.77, x + 1.77, 35.56 + 1.77, "F.CrtYd", CRT_W)
    for n in range(1, 31):
        x, y = nano_pos(n)
        if n in nc:
            b += pad_tht(str(n), "oval", x, y, PAD_NC[0], PAD_NC[1], PAD_DRILL)
        else:
            b += pad_tht(str(n), "rect" if n == 1 else "circle", x, y, PAD_CONN, PAD_CONN, PAD_DRILL)
    descr = ("Steckplatz Arduino Nano, 2x Buchsenleiste 1x15, Reihen 15.24mm, RM 2.54. Pads wie Module:Arduino_Nano "
             "(1 = D1/TX, 15 = D12, 16 = D13, 30 = VIN). Unbenutzte Pins oval.")
    sock = "Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x15_P2.54mm_Vertical.step"
    models = model(sock, 0, 0) + model(sock, NANO_ROW, 0)
    # KiCad 10 liefert kein 3D-Modell des Nano mit: in der 3D-Ansicht erscheinen nur die Buchsenleisten
    return footprint("Arduino_Nano_Sockel", descr, "Arduino Nano socket", (NANO_ROW / 2, 6.0), (NANO_ROW / 2, 8.0),
                     b, models=models)


# ---------------------------------------------------------------------------
# nRF24L01+PA+LNA (Ursprung = Pad 1)
# ---------------------------------------------------------------------------
# Lage der Pads wie RF_Module:nRF24L01_Breakout. Modulumriss aus der FreeCAD-Skizze des Nutzers
# (hardware/Skizze_PCB.FCStd): 15 x 41 mm, Leiste quer mittig, Modul ragt 2,8 mm hinter Pad 1/2 hinaus.
NRF_X1, NRF_Y1, NRF_Y2 = -2.8, -3.77, 11.23
NRF_LEN = 41.0
NRF_SMA_L, NRF_SMA_W = 13.0, 8.0


def nrf_pos(n):
    return ((n - 1) % 2 * 2.54, (n - 1) // 2 * 2.54)


def make_nrf():
    x2 = NRF_X1 + NRF_LEN
    yc = (NRF_Y1 + NRF_Y2) / 2.0
    b = ""
    b += fp_rect(NRF_X1, NRF_Y1, x2, NRF_Y2, "F.Fab", FAB_W)
    b += fp_rect(x2, yc - NRF_SMA_W / 2, x2 + NRF_SMA_L, yc + NRF_SMA_W / 2, "F.Fab", FAB_W)
    b += fp_text("SMA", x2 + NRF_SMA_L / 2, yc, "F.Fab", 1.0, 0.15)
    b += fp_text("${REFERENCE}", 14.0, yc - 2.0, "F.Fab", 1.2, 0.18)
    b += fp_text("nRF24L01+PA+LNA (Draufsicht)", 20.0, yc + 1.0, "F.Fab", 1.0, 0.15)
    for n in range(1, 9):
        x, y = nrf_pos(n)
        b += fp_text(design.NRF_PINS[n - 1], x + (-1.2 if n % 2 else 1.2), y, "F.Fab", 0.6, 0.1,
                     justify="right" if n % 2 else "left")
    # Silk: Buchsenumriss und Pin-1-Dreieck (Modulumriss nur auf F.Fab, er wuerde Pads kreuzen)
    b += fp_rect(-1.35, -1.35, 2.54 + 1.35, 7.62 + 1.35, "F.SilkS", SILK_W)
    b += fp_poly(tri(-1.6, 0, "R", 0.7), "F.SilkS", SILK_W)
    b += fp_rect(-1.8, -1.8, 2.54 + 1.8, 7.62 + 1.8, "F.CrtYd", CRT_W)
    for n in range(1, 9):
        x, y = nrf_pos(n)
        b += pad_tht(str(n), "rect" if n == 1 else "circle", x, y, NRF_PAD, NRF_PAD, PAD_DRILL)
    descr = ("Buchse 2x4 RM 2.54 fuer nRF24L01+PA+LNA. Pads 1-8 = GND VCC CE CSN SCK MOSI MISO IRQ, "
             "Lage wie RF_Module:nRF24L01_Breakout (Pad 2 neben Pad 1 in +x, Modul in +x). "
             "Modulumriss 15 x 41 mm aus der Skizze.")
    # KiCad-Modell der 2x4-Buchse hat Spalte 2 bei x = -2,54: um 2,54 mm verschoben passt es auf die Pads
    models = model("Connector_PinSocket_2.54mm.3dshapes/PinSocket_2x04_P2.54mm_Vertical.step", 2.54, 0)
    return footprint("nRF24L01_PA_LNA_Buchse_2x04", descr, "nRF24L01 PA LNA socket 2x04",
                     (1.27, -3.0), (14.0, 9.0), b, models=models)


# ---------------------------------------------------------------------------
# Kopien von KiCad-Footprints mit groesseren Pads
# ---------------------------------------------------------------------------
def copy_fp(lib, name, repl, new_descr_suffix):
    path = os.path.join(KICAD_FP, lib + ".pretty", name + ".kicad_mod")
    with open(path, encoding="utf-8") as fh:
        txt = fh.read()
    n_total = 0
    for old, new in repl:
        txt, n = re.subn(re.escape(old), new, txt)
        n_total += n
    if not n_total:
        raise SystemExit("Pad-Ersetzung ohne Treffer: " + name)
    txt = re.sub(r'\(descr "([^"]*)"\)', lambda m: '(descr "%s %s")' % (m.group(1), new_descr_suffix), txt, count=1)
    txt = re.sub(r'\(generator "[^"]*"\)', '(generator "senderboard_make_footprints")', txt, count=1)
    return txt


def main():
    os.makedirs(LIB_DIR, exist_ok=True)
    out = {
        "Arduino_Nano_Sockel": make_nano(),
        "nRF24L01_PA_LNA_Buchse_2x04": make_nrf(),
    }
    for n in design.XH_SIZES:
        name = "JST_XH_B%dB-XH-A_1x%02d_P2.50mm_Vertical" % (n, n)
        out[name] = copy_fp("Connector_JST", name, [("(size 1.7 1.95)", "(size 1.8 2)"), ("(size 1.7 2)", "(size 1.8 2)")],
                            "- Kopie mit Pads 1.8x2.0 (Restring 0.4)")
    for f_ in os.listdir(LIB_DIR):
        if f_.endswith(".kicad_mod") and f_[:-10] not in out:
            os.remove(os.path.join(LIB_DIR, f_))
    for name, txt in sorted(out.items()):
        with open(os.path.join(LIB_DIR, name + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(txt)
    print("Footprints:", ", ".join(sorted(out)))
    write_lib_tables()


def write_lib_tables():
    fp_libs = sorted({p["footprint"].split(":")[0] for p in design.PARTS} - {LIB})
    sym_libs = sorted({p["symbol"].split(":")[0] for p in design.PARTS} | {"power"})
    fp_rows = ['\t(lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.pretty")'
               '(options "")(descr "Eigene Footprints Senderboard"))' % (LIB, LIB)]
    fp_rows += ['\t(lib (name "%s")(type "KiCad")(uri "${KICAD10_FOOTPRINT_DIR}/%s.pretty")(options "")(descr ""))'
                % (n, n) for n in fp_libs]
    sym_rows = ['\t(lib (name "%s")(type "KiCad")(uri "${KICAD10_SYMBOL_DIR}/%s.kicad_sym")(options "")(descr ""))'
                % (n, n) for n in sym_libs]
    for fn, head, rows in (("fp-lib-table", "fp_lib_table", fp_rows), ("sym-lib-table", "sym_lib_table", sym_rows)):
        with open(os.path.join(HERE, fn), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("(%s\n\t(version 7)\n" % head + "\n".join(rows) + "\n)\n")
    print("Bibliothekstabellen: fp-lib-table, sym-lib-table")


if __name__ == "__main__":
    main()
