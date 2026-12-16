# -*- coding: utf-8 -*-
"""
Prueft design.py und senderboard.kicad_pcb gegen die Quellen (Aufruf mit dem KiCad-Python):

    "C:/Users/braun/AppData/Local/Programs/KiCad/10.0/bin/python.exe" check_design.py

  1. Quellen: include/config.h (Arduino-Pins), src/main.cpp (analogRead/digitalRead auch ueber
     Hilfsfunktionen, RF24-Pins, INPUT_PULLUP an allen Schaltern), Symbol MCU_Module:Arduino_Nano_v3.x
     (Pinnamen) und die Steckertabelle in README.md werden geparst und mit design.py verglichen.
  2. Tabelle config.h-Name <-> Arduino-Pin <-> Nano-Pad <-> Netz <-> Steckerpin (README und Platine).
  3. Platine: jedes Pad hat das Netz aus design.py; Pinbelegung gepolter Teile (LF33, Diode, Elkos,
     XH-Pin 1, Klemme), nRF-Pads wie RF_Module:nRF24L01_Breakout, Lage von Modul und Nano.
  4. Mechanik gegen hardware/Skizze_PCB.FCStd: Aussenmass, Lage der nRF-Leiste (Abstaende zu den Kanten
     duerfen nicht groesser werden), Nano; Bauhoehen unter Modul/Nano und an der USB-Buchse, Restringe.
Rueckgabewert 1 bei Fehlern.
"""
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import design  # noqa: E402
import make_pcb as M  # noqa: E402
import make_sch  # noqa: E402

REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
CONFIG_H = os.path.join(REPO, "include", "config.h")
MAIN_CPP = os.path.join(REPO, "src", "main.cpp")
SKIZZE = os.path.join(REPO, "hardware", "Skizze_PCB.FCStd")
README = os.path.join(HERE, "README.md")

ERR = []


def fail(msg):
    ERR.append(msg)
    print("  FEHLER:", msg)


# ---------------------------------------------------------------------------
# Quellen
# ---------------------------------------------------------------------------
def parse_pins_h():
    txt = open(CONFIG_H, encoding="utf-8").read()
    txt = re.sub(r"//[^\n]*", "", txt)
    m = re.search(r"namespace\s+pins\s*\{(.*?)\}\s*//?\s*namespace pins|namespace\s+pins\s*\{(.*?)\n\s*\}", txt, re.S)
    block = (m.group(1) or m.group(2)) if m else txt
    return dict(re.findall(r"constexpr\s+uint8_t\s+(\w+)\s*=\s*(A?\d+)\s*;", block))


def arduino_pin(name, value):
    """config.h-Wert -> Arduino-Pinname. Zahlen bei analogRead-Pins sind Analogkanaele (0 -> A0)."""
    if value.startswith("A"):
        return value
    if name in design.ANALOG_CHANNEL_NAMES:
        return "A" + value
    return "D" + value


def parse_main_cpp():
    txt = open(MAIN_CPP, encoding="utf-8").read()
    txt = re.sub(r"//[^\n]*", "", txt)
    analog = set(re.findall(r"analogRead\(\s*pins::(\w+)\s*\)", txt))
    digital = set(re.findall(r"digitalRead\(\s*pins::(\w+)\s*\)", txt))
    # Hilfsfunktionen (readSwitch3Analog(pin), readButton(pin), ...): Parameter, die im Rumpf mit
    # analogRead/digitalRead gelesen werden, zaehlen fuer die pins::-Namen der Aufrufe
    for m in re.finditer(r"\b\w+\s+(\w+)\s*\(([^)]*uint8_t[^)]*)\)\s*\{", txt):
        name, params = m.group(1), m.group(2)
        body = txt[m.end():txt.find("\n}", m.end())]
        pnames = re.findall(r"uint8_t\s+(\w+)", params)
        kinds = {}
        for pn in pnames:
            if re.search(r"analogRead\(\s*%s\s*\)" % pn, body):
                kinds[pn] = analog
            elif re.search(r"digitalRead\(\s*%s\s*\)" % pn, body):
                kinds[pn] = digital
        for call in re.finditer(r"\b%s\(\s*([^)]*)\)" % name, txt):
            args = [a.strip() for a in call.group(1).split(",")]
            for pn, a in zip(pnames, args):
                if a.startswith("pins::") and pn in kinds:
                    kinds[pn].add(a[len("pins::"):])
    return {
        "analog": analog,
        "digital": digital,
        "pinmode": dict(re.findall(r"pinMode\(\s*pins::(\w+)\s*,\s*(\w+)\s*\)", txt)),
        "rf24": re.findall(r"RF24\s+\w+\(\s*pins::(\w+)\s*,\s*pins::(\w+)\s*\)", txt),
    }


def parse_readme_connectors():
    txt = open(README, encoding="utf-8").read()
    out = {}
    for line in txt.splitlines():
        m = re.match(r"\|\s*(J\d+|U2)\s*\|[^|]*\|[^|]*\|\s*(.+?)\s*\|\s*$", line)
        if not m:
            continue
        pins = {}
        for part in m.group(2).split("·"):
            pm = re.match(r"\s*(\d+)\s+(\S+)", part)
            if pm:
                pins[int(pm.group(1))] = None if pm.group(2) == "offen" else pm.group(2)
        out[m.group(1)] = pins
    return out


def parse_skizze():
    """Rechtecke der FreeCAD-Skizze: (x1, y1, x2, y2, Hilfsgeometrie) in Skizzenkoordinaten (y nach oben)."""
    with zipfile.ZipFile(SKIZZE) as z:
        root = ET.fromstring(z.read("Document.xml"))
    segs = []
    for o in root.find("ObjectData").findall("Object"):
        for p in o.find("Properties").findall("Property"):
            if p.get("name") != "Geometry":
                continue
            for g in p.find("GeometryList").findall("Geometry"):
                ls = g.find("LineSegment")
                if ls is None:
                    continue
                flags = "".join(e.get("geometryModeFlags", "") for e in g.iter() if e.get("geometryModeFlags"))
                construction = flags.endswith("10")
                segs.append(([float(ls.get(k)) for k in ("StartX", "StartY", "EndX", "EndY")], construction))
    rects = []
    for i in range(0, len(segs) - 3, 4):
        pts = [s[0] for s in segs[i:i + 4]]
        xs = [c for q in pts for c in (q[0], q[2])]
        ys = [c for q in pts for c in (q[1], q[3])]
        rects.append((min(xs), min(ys), max(xs), max(ys), segs[i][1]))
    return rects


def main():
    padnet = design.pad_net_map()
    # ------------------------------------------------------------------ 1. Quellen
    print("1. Quellen")
    pins = parse_pins_h()
    cpp = parse_main_cpp()
    print("   config.h: %s" % ", ".join("%s=%s" % kv for kv in pins.items()))
    if set(pins) != set(design.PIN_MAP):
        fail("config.h-Namen %s != design.PIN_MAP %s" % (sorted(pins), sorted(design.PIN_MAP)))
    if cpp["analog"] != design.ANALOG_CHANNEL_NAMES:
        fail("analogRead in main.cpp %s != design.ANALOG_CHANNEL_NAMES %s"
             % (sorted(cpp["analog"]), sorted(design.ANALOG_CHANNEL_NAMES)))
    print("   main.cpp: analogRead %s; digitalRead %s; RF24(%s)"
          % (", ".join(sorted(cpp["analog"])), ", ".join(sorted(cpp["digital"])),
             ", ".join("/".join(x) for x in cpp["rf24"])))
    if cpp["rf24"] != [("CE", "CSN")]:
        fail("RF24-Konstruktor in main.cpp nicht RF24(pins::CE, pins::CSN): %s" % cpp["rf24"])
    if cpp["digital"] != set(design.PULLUP_INPUTS):
        fail("digitalRead in main.cpp %s != design.PULLUP_INPUTS %s"
             % (sorted(cpp["digital"]), sorted(design.PULLUP_INPUTS)))
    for sw in sorted(cpp["digital"]):
        mode = cpp["pinmode"].get(sw, "INPUT (Standard)")
        if mode != "INPUT_PULLUP":
            fail("%s: pinMode %s, die Platine hat keinen Widerstand -> INPUT_PULLUP noetig" % (sw, mode))
        net = padnet[("U1", str(design.PIN_MAP[sw][1]))]
        for r, pd in design.NETS[net]:
            if not r.startswith("R"):
                continue
            other = padnet[(r, "2" if pd == "1" else "1")]
            if other in ("+5V", "GND"):
                fail("%s (%s): %s nach %s, aber Schalter wird mit Pull-up gelesen" % (sw, net, r, other))
            else:
                print("   %s: %s in Reihe (Schutz, anderes Ende %s)" % (sw, r, other))
    print("   digitalRead %s: pinMode INPUT_PULLUP, kein Widerstand auf der Platine OK" % ", ".join(sorted(cpp["digital"])))
    for net, r5, rg in design.DIVIDERS:
        pins_ = design.NETS[net]
        ok = (r5, "1") in pins_ and (rg, "1") in pins_ and (r5, "2") in design.NETS["+5V"] and (rg, "2") in design.NETS["GND"]
        if not ok:
            fail("Teiler %s: %s nach +5V und %s nach GND erwartet" % (net, r5, rg))
        if design.PARTS_BY_REF[r5]["value"] != design.PARTS_BY_REF[rg]["value"]:
            fail("Teiler %s: %s und %s ungleich (Mitte waere nicht 2,5 V)" % (net, r5, rg))
    print("   Teiler: %s" % "; ".join("%s = %s/%s" % d for d in design.DIVIDERS))
    if cpp["pinmode"].get("LED_LINK") != "OUTPUT":
        fail("LED_LINK nicht als OUTPUT gesetzt")
    # Nano-Pinnamen aus dem KiCad-Symbol
    node = make_sch.flatten("MCU_Module", "Arduino_Nano_v3.x")
    sym_pins = {int(pn["num"]): pn["name"] for pn in make_sch.sym_geometry(node)[0]}
    if sym_pins != design.NANO_PADS:
        fail("Pinnamen Symbol Arduino_Nano_v3.x != design.NANO_PADS")
    print("   Symbol MCU_Module:Arduino_Nano_v3.x: 30 Pinnamen %s design.NANO_PADS"
          % ("==" if sym_pins == design.NANO_PADS else "!="))
    readme = parse_readme_connectors()
    for ref, want in design.CONNECTORS.items():
        if readme.get(ref) != want:
            fail("Stecker %s: README %s != design.CONNECTORS %s" % (ref, readme.get(ref), want))
    print("   Steckertabelle README.md: %d Stecker, %s" % (len(readme), "gleich design.py" if all(
        readme.get(r) == w for r, w in design.CONNECTORS.items()) else "ABWEICHUNG"))

    # ------------------------------------------------------------------ 2. Tabelle
    print("\n2. config.h <-> Nano <-> Stecker")
    print("   %-9s %-5s %-4s %-6s %-15s %-8s %-8s %s" % ("config.h", "Wert", "Pin", "Nano", "Netz", "README",
                                                         "Platine", ""))
    rows = [(n, pins.get(n, "?")) for n in design.PIN_MAP] + [("(" + n + ")", "-") for n in design.SPI_MAP]
    for name, value in rows:
        if name.startswith("("):
            apin, pad, target = design.SPI_MAP[name[1:-1]]
        else:
            apin, pad, target, _ = design.PIN_MAP[name]
            if value == "?" or arduino_pin(name, value) != apin:
                fail("%s: config.h %s -> %s, design.PIN_MAP %s" % (name, value, arduino_pin(name, value)
                                                                  if value != "?" else "?", apin))
        ok = design.NANO_PADS[pad] == apin or design.NANO_PADS[pad].startswith(apin + "/")
        if not ok:
            fail("%s: Nano-Pad %d heisst %s, nicht %s" % (name, pad, design.NANO_PADS[pad], apin))
        net = padnet.get(("U1", str(pad)), "-")
        readme_pins = ["%s.%d" % (r, n) for r, ps in readme.items() for n, v in ps.items() if v == apin]
        board_pins = sorted("%s.%s" % rp for rp in design.NETS.get(net, []) if rp[0][0] in "JU" and rp[0] != "U1")
        if readme_pins != board_pins or target not in design.NETS.get(net, []):
            fail("%s: README %s, Platine %s, Ziel %s.%s" % ((name, readme_pins, board_pins) + target))
            ok = False
        print("   %-9s %-5s %-4s U1.%-3d %-15s %-8s %-8s %s" % (name, value, apin, pad, net, ",".join(readme_pins),
                                                             ",".join(board_pins), "OK" if ok else "FEHLER"))
    used = {str(v[1]) for v in design.PIN_MAP.values()} | {str(v[1]) for v in design.SPI_MAP.values()}
    for pad in range(1, 31):
        p = str(pad)
        if p in used or ("U1", p) in design.NC:
            continue
        if padnet.get(("U1", p)) not in ("GND", "+5V", "VIN"):
            fail("Nano-Pad %s weder benutzt noch als unbeschaltet markiert" % p)
    print("   Nano offen: %s" % ", ".join(design.NANO_PADS[int(p)].replace("~{RESET}", "RESET")
                                         for r, p in design.NC if r == "U1"))

    # ------------------------------------------------------------------ 3. Platine
    print("\n3. Platine")
    b = pcbnew.LoadBoard(M.PCB_FILE)
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    nbad = 0
    for fp in fps.values():
        for p in fp.Pads():
            key = (fp.GetReference(), p.GetNumber())
            if p.GetNumber() == "":
                continue
            want = padnet.get(key)
            got = p.GetNetname()
            if want is None:
                if key in design.NC and got.startswith("unconnected-"):
                    continue
                fail("Pad %s.%s hat Netz %s, design.py kennt es nicht" % (key + (got,)))
                nbad += 1
            elif want != got:
                fail("Pad %s.%s: Platine %s != design %s" % (key + (got, want)))
                nbad += 1
    print("   Pad-Netze == design.py: %s" % ("ja" if not nbad else "NEIN (%d)" % nbad))

    def pad(ref, num):
        return [p for p in fps[ref].Pads() if p.GetNumber() == num][0]

    def pos(ref, num):
        return M.unV(pad(ref, num).GetPosition())

    def shape(p):
        return {pcbnew.PAD_SHAPE_RECTANGLE: "eckig", pcbnew.PAD_SHAPE_ROUNDRECT: "eckig (abgerundet)",
                pcbnew.PAD_SHAPE_CIRCLE: "rund", pcbnew.PAD_SHAPE_OVAL: "oval"}.get(p.GetShape(), "?")

    print("   Pinbelegung gepolter Teile:")
    for ref, num, func, net, src in design.PIN_FUNCTIONS:
        p = pad(ref, num)
        ok = p.GetNetname() == net
        extra = ""
        if ref.startswith("C") or ref == "D1":
            # Pad 1 ist bei KiCad-Elkos (+) und Dioden (Kathode) eckig markiert
            if num == "1" and p.GetShape() not in (pcbnew.PAD_SHAPE_RECTANGLE, pcbnew.PAD_SHAPE_ROUNDRECT):
                ok = False
            extra = " Pad %s" % shape(p)
        print("     %-3s Pad %-2s = %-7s Netz %-8s %s%s  [%s]" % (ref, num, func, p.GetNetname(), "OK" if ok else
                                                                  "FEHLER", extra, src))
        if not ok:
            fail("%s Pad %s (%s) falsch" % (ref, num, func))
    # Alle XH-Stecker: Pin 1 = GND (eckiges Pad), 3-polige und 6-polige: Pin 2 = +5 V.
    # Liegende Stecker (Drehung 0/180): Pin 1 aussen an der Kante, Signal innen.
    # Stehende 6-polige (Drehung 90/270): alle Pins an der Kante, Pin 1 oben (links) bzw. unten (rechts).
    xh = sorted((r for r in fps if r.startswith("J") and r != "J1"), key=lambda r: int(r[1:]))
    for ref in xh:
        npins = len(list(fps[ref].Pads()))
        want = ("GND",) if npins == 2 else ("GND", "+5V")
        p1 = pad(ref, "1")
        if p1.GetShape() not in (pcbnew.PAD_SHAPE_ROUNDRECT, pcbnew.PAD_SHAPE_RECTANGLE):
            fail("%s Pin 1 nicht eckig" % ref)
        got = tuple(pad(ref, str(n)).GetNetname() for n in range(1, len(want) + 1))
        if got != want:
            fail("%s Pins %s statt %s" % (ref, "/".join(got), "/".join(want)))
        rot = M.PLACEMENT[ref][2] % 360
        x1, y1 = pos(ref, "1")
        xn, yn = pos(ref, str(npins))
        if rot in (0, 180):
            if abs(x1 - M.BOARD_W / 2) < abs(xn - M.BOARD_W / 2):
                fail("%s: Pin 1 liegt innen" % ref)
        else:
            left = x1 < M.BOARD_W / 2
            if abs(x1 - xn) > 1e-3 or (left and y1 > yn) or (not left and y1 < yn):
                fail("%s: stehender Stecker, Pin 1 muss %s liegen" % (ref, "oben" if left else "unten"))
    print("     XH-Stecker %s: Pin 1 eckig = GND, Pin 2 = +5 V (3- und 6-polig); liegend Pin 1 aussen, "
          "stehend Pin 1 oben (links) / unten (rechts) OK" % ", ".join(xh))
    nets = [pad("J1", n).GetNetname() for n in ("1", "2")]
    ok = nets == ["VBAT", "GND"] and pos("J1", "1")[0] < pos("J1", "2")[0]
    print("     J1 Schraubklemme: 1 (links) %s, 2 (rechts) %s -> %s" % (nets[0], nets[1], "OK" if ok else "FEHLER"))
    if not ok:
        fail("J1 Belegung")
    # nRF: Padlage relativ zu Pad 1 wie RF_Module:nRF24L01_Breakout (bis auf die Drehung)
    ref_fp = pcbnew.FootprintLoad(os.path.join(M.FP_DIR, "RF_Module.pretty"), "nRF24L01_Breakout")
    b.Add(ref_fp)
    ref_fp.SetOrientationDegrees(M.PLACEMENT["U2"][2])
    if "U2" in M.FLIPPED:
        ref_fp.Flip(ref_fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    rp = {p.GetNumber(): p.GetPosition() for p in ref_fp.Pads()}
    up = {p.GetNumber(): p.GetPosition() for p in fps["U2"].Pads()}
    same = all(abs((rp[n].x - rp["1"].x) - (up[n].x - up["1"].x)) < 1000 and
               abs((rp[n].y - rp["1"].y) - (up[n].y - up["1"].y)) < 1000 for n in rp)
    b.Remove(ref_fp)
    names = {str(i): pad("U2", str(i)).GetNetname() for i in range(1, 9)}
    side_ok = (fps["U2"].GetLayer() == pcbnew.B_Cu) == ("U2" in M.FLIPPED)
    print("     U2 nRF-Buchse: auf der %s, Padlage %s RF_Module:nRF24L01_Breakout (gleich gedreht%s)"
          % ("Unterseite" if fps["U2"].GetLayer() == pcbnew.B_Cu else "Oberseite", "==" if same else "!=",
             " und gespiegelt" if "U2" in M.FLIPPED else ""))
    if not side_ok:
        fail("nRF-Buchse auf der falschen Seite")
    print("        Pads 1-8: %s" % ", ".join("%s=%s" % (k, names[k]) for k in sorted(names, key=int)))
    if not same:
        fail("nRF-Padlage weicht von RF_Module:nRF24L01_Breakout ab")
    # Modul zeigt nach oben: im Breakout-Footprint liegt das Modul auf der Seite von Pad 2 (+x)
    p1, p2 = pos("U2", "1"), pos("U2", "2")
    up_ok = p2[1] < p1[1] and abs(p2[0] - p1[0]) < 1e-3
    print("        Modul zeigt nach %s (Pad 2 %s Pad 1)" % ("oben" if up_ok else "?", "ueber" if up_ok else "neben"))
    if not up_ok:
        fail("nRF-Modul zeigt nicht nach oben")
    # Nano: Pad 1 oben links, D12/D13 (USB-Ende) unten
    n1, n15, n16, n30 = pos("U1", "1"), pos("U1", "15"), pos("U1", "16"), pos("U1", "30")
    nano_ok = n1[0] < n30[0] and n15[1] > n1[1] and n16[1] > n30[1]
    print("     U1 Nano: Pad 1 (D1/TX) oben links, Pad 30 (VIN) oben rechts, USB-Ende unten -> %s"
          % ("OK" if nano_ok else "FEHLER"))
    if not nano_ok:
        fail("Nano-Ausrichtung")

    # ------------------------------------------------------------------ 4. Mechanik
    print("\n4. Mechanik (Skizze hardware/Skizze_PCB.FCStd)")
    rects = parse_skizze()
    outline = max((r for r in rects if not r[4]), key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    sx0, sy1 = outline[0], outline[3]

    def to_board(x, y):
        return (round(x - sx0, 3), round(sy1 - y, 3))

    w, h = outline[2] - outline[0], outline[3] - outline[1]
    print("   Aussenmass Skizze %.1f x %.1f mm, Platine %.1f x %.1f mm" % (w, h, M.BOARD_W, M.BOARD_H))
    if M.BOARD_W > w + 1e-6 or M.BOARD_H > h + 1e-6:
        fail("Platine groesser als in der Skizze")
    # nRF-Leiste: Rechteck 10 x 5 mm
    hdr = [r for r in rects if not r[4] and abs((r[2] - r[0]) - 10.0) < 0.01 and abs((r[3] - r[1]) - 5.0) < 0.01]
    if len(hdr) != 1:
        fail("nRF-Leiste in der Skizze nicht eindeutig gefunden (%d)" % len(hdr))
    else:
        hx, hy = to_board((hdr[0][0] + hdr[0][2]) / 2, (hdr[0][1] + hdr[0][3]) / 2)
        cx = sum(pos("U2", str(i))[0] for i in range(1, 9)) / 8
        cy = sum(pos("U2", str(i))[1] for i in range(1, 9)) / 8
        print("   nRF-Leiste Mitte: Skizze (%.2f / %.2f), Platine (%.2f / %.2f) mm von links oben" % (hx, hy, cx, cy))
        print("     Abstand zu links / rechts / oben: Skizze %.2f / %.2f / %.2f, Platine %.2f / %.2f / %.2f"
              % (hx, w - hx, hy, cx, M.BOARD_W - cx, cy))
        if abs(cx - hx) > 0.01 or abs(cy - hy) > 0.01:
            fail("nRF-Leiste nicht an der Stelle der Skizze")
        mod = [r for r in rects if r[4] and (r[3] - r[1]) > 30]
        if mod:
            mx1, my1 = to_board(mod[0][0], mod[0][3])
            mx2, my2 = to_board(mod[0][2], mod[0][1])
            print("   Modul laut Skizze: x %.2f .. %.2f, y %.2f .. %.2f (ragt %.2f mm ueber die Oberkante)"
                  % (mx1, mx2, my1, my2, -my1))
    nano = [r for r in rects if not r[4] and abs((r[2] - r[0]) - 18.0) < 0.5 and (r[3] - r[1]) > 40]
    if nano:
        nx1, ny1 = to_board(nano[0][0], nano[0][3])
        nx2, ny2 = to_board(nano[0][2], nano[0][1])
        bx1, by1, bx2, by2 = M.NANO_BODY
        print("   Nano: Skizze x %.2f .. %.2f, y %.2f .. %.2f; Platine x %.2f .. %.2f, y %.2f .. %.2f (USB unten)"
              % (nx1, nx2, ny1, ny2, bx1, bx2, by1, by2))
        if abs((nx1 + nx2) / 2 - (bx1 + bx2) / 2) > 0.5 or by1 < ny1 - 0.5 or by2 > M.BOARD_H:
            fail("Nano weicht von der Skizze ab")
    vin = [r for r in rects if not r[4] and abs((r[2] - r[0]) - 5.0) < 0.01 and abs((r[3] - r[1]) - 2.5) < 0.01]
    if vin:
        vx, vy = to_board((vin[0][0] + vin[0][2]) / 2, (vin[0][1] + vin[0][3]) / 2)
        jx = (pos("J1", "1")[0] + pos("J1", "2")[0]) / 2
        print("   V in: Skizze (%.1f / %.1f), J1 (%.1f / %.1f)" % (vx, vy, jx, pos("J1", "1")[1]))

    near = []
    for ref, fp in sorted(fps.items()):
        if ref == "U1":
            continue
        cy_ = fp.GetCourtyard(pcbnew.F_CrtYd)
        if cy_.OutlineCount() and M.rect_gap(M.bbox_mm(cy_), M.USB_ZONE) == 0.0:
            hh = M.part_height(design.PARTS_BY_REF[ref]["footprint"])
            near.append("%s (%.1f mm hoch)" % (ref, hh))
            if hh > 5.0:
                fail("%s ist %.1f mm hoch und steht an der USB-Buchse" % (ref, hh))
    print("   Bauteile an der USB-Buchse (+-4 mm seitlich): %s" % (", ".join(near) or "keine"))
    for name, body, side in (("Nano", M.NANO_BODY, "F"), ("nRF-Modul", M.NRF_BODY, M.NRF_SIDE)):
        under = []
        for ref, fp in sorted(fps.items()):
            if ref in ("U1", "U2") or ref.startswith("H") or (ref in M.FLIPPED) != (side == "B"):
                continue
            cy_ = fp.GetCourtyard(pcbnew.B_CrtYd if ref in M.FLIPPED else pcbnew.F_CrtYd)
            if cy_.OutlineCount() and M.rect_gap(M.bbox_mm(cy_), body) == 0.0:
                hh = M.part_height(design.PARTS_BY_REF[ref]["footprint"])
                under.append("%s %.1f" % (ref, hh))
                if hh > 6.0:
                    fail("%s (%.1f mm) unter dem %s" % (ref, hh, name))
        print("   unter dem %s (%s, Bauhoehe mm, max. 6): %s" % (name, "Unterseite" if side == "B" else "Oberseite",
                                                               ", ".join(under) or "-"))
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    length = {pcbnew.F_Cu: 0.0, pcbnew.B_Cu: 0.0}
    widths = {}
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            continue
        length[t.GetLayer()] += math.hypot((t.GetEnd().x - t.GetStart().x) / 1e6, (t.GetEnd().y - t.GetStart().y) / 1e6)
        widths.setdefault(t.GetNetname(), set()).add(round(t.GetWidth() / 1e6, 2))
    print("   Durchkontaktierungen: %d; Bahnen oben %.0f mm, unten %.0f mm"
          % (len(vias), length[pcbnew.F_Cu], length[pcbnew.B_Cu]))
    for cname, c in design.NETCLASSES.items():
        got = sorted({w_ for n in c["nets"] for w_ in widths.get(n, [])})
        print("   Bahnbreiten %-10s %s mm" % (cname, ", ".join("%g" % w_ for w_ in got) or "-"))
        if got and min(got) < c["width"] - 1e-6:
            fail("Netzklasse %s: Bahn schmaler als %g mm" % (cname, c["width"]))
    groups = {}
    for ref, fp in fps.items():
        for p in fp.Pads():
            if p.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
                continue
            dr = p.GetDrillSize().x / 1e6
            sz = p.GetSize(pcbnew.F_Cu)
            ring = (min(sz.x, sz.y) / 1e6 - dr) / 2
            if ring < 0.4 - 1e-6:
                groups.setdefault((ref, round(ring, 2)), []).append(p.GetNumber())
                if ring < design.BOARD_RULES["min_annular_ring_mm"] - 1e-6 and (ref, p.GetNumber()) not in design.NC:
                    fail("%s Pad %s: Restring %.2f mm" % (ref, p.GetNumber(), ring))
    print("   Restring < 0,4 mm: %s" % "; ".join("%s %s: %.2f mm" % (r, ",".join(sorted(ns, key=int)), rg)
                                                 for (r, rg), ns in sorted(groups.items())))
    print("     (Nano: ovale Pads nur an unbeschalteten Pins; nRF 0,3 mm wegen der Bahnen zwischen den Pins)")
    print()
    if ERR:
        print("FEHLER: %d" % len(ERR))
        return 1
    print("OK: design.py == config.h / main.cpp / README / Skizze, Platine == design.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
