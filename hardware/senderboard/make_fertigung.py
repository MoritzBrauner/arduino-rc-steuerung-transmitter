# -*- coding: utf-8 -*-
"""
Fertigungs- und Ansichtsdaten aus senderboard.kicad_pcb (nach make_pcb.py). Aufruf mit dem KiCad-Python:

    "C:/Users/braun/AppData/Local/Programs/KiCad/10.0/bin/python.exe" make_fertigung.py

Erzeugt:
  fertigung/drc_bericht.json            DRC aller Schweregrade inkl. Schaltplan-Paritaet (kicad-cli)
  fertigung/gerber/                     Gerber (Protel-Endungen) + Excellon-Bohrdaten (PTH/NPTH getrennt)
  fertigung/senderboard_gerber.zip     dieselben Dateien zum Hochladen bei JLCPCB
  fertigung/stueckliste.csv             Stueckliste (deutsch, mit Bestellhinweisen, ";"-getrennt, UTF-8)
  fertigung/reichelt_warenkorb.csv      Bestellliste Reichelt: Artikel-Nr. + Menge (aus reichelt.py + design.py),
                                        Platine, Kabelseite und Bedienelemente im Gehaeuse
  fertigung/mouser_warenkorb.csv        dieselbe Liste fuer Mouser (aus mouser.py), fuer das Mouser-BOM-Tool
  fertigung/positionen.csv              Bauteilpositionen (mm, Oberseite)
  fertigung/druckvorlage_1zu1.pdf       Platinenkante, Pad-Umrisse, Bauteilumrisse und Beschriftung 1:1 auf A4
                                        (nur Linien, keine Kupferflaechen -> wenig Tinte) fuer den Papiertest
  render/3d_oben.png, render/3d_unten.png   3D-Ansichten
  render/bestueckungsplan.png           Bestueckungsplan mit Referenzen, Pin 1 und Polaritaet
Datums- und Zeitstempel in Gerber-, Bohr- und Job-Dateien werden auf das Revisionsdatum gesetzt, damit ein
erneuter Lauf byte-gleiche Dateien liefert.
"""
import collections
import csv
import json
import os
import re
import subprocess
import sys
import zipfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import design  # noqa: E402
import mouser  # noqa: E402
import reichelt  # noqa: E402

PCB = os.path.join(HERE, "senderboard.kicad_pcb")
FERT = os.path.join(HERE, "fertigung")
GERBER = os.path.join(FERT, "gerber")
RENDER = os.path.join(HERE, "render")
KICAD_CLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
if not os.path.exists(KICAD_CLI):
    KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
OX, OY = 50.0, 40.0
FIX_DATE = design.DATE

GERBER_LAGEN = ["F.Cu", "B.Cu", "F.Mask", "B.Mask", "F.Silkscreen", "B.Silkscreen", "Edge.Cuts"]


def cli(*args, ok=(0,)):
    r = subprocess.run([KICAD_CLI] + list(args), capture_output=True, text=True)
    if r.returncode not in ok:
        sys.stderr.write(r.stdout + r.stderr)
        raise SystemExit("kicad-cli fehlgeschlagen: " + " ".join(args[:3]))
    return r


def clean_dir(path):
    os.makedirs(path, exist_ok=True)
    for f in os.listdir(path):
        fp = os.path.join(path, f)
        if os.path.isfile(fp):
            os.remove(fp)


# ---------------------------------------------------------------------------
def drc():
    out = os.path.join(FERT, "drc_bericht.json")
    cli("pcb", "drc", "--severity-all", "--schematic-parity", "--exit-code-violations", "--format", "json",
        "-o", out, PCB, ok=(0, 5))
    with open(out, encoding="utf-8") as fh:
        d = json.load(fh)
    # Zeitstempel im Bericht festsetzen (byte-gleiche Wiederholung)
    d["date"] = FIX_DATE
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(d, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    par = d.get("schematic_parity", [])
    cnt = collections.Counter(v["severity"] for v in d["violations"] + par)
    print("DRC: %d Fehler, %d Warnungen, %d nicht verbunden, %d Paritaetsmeldungen"
          % (cnt.get("error", 0), cnt.get("warning", 0), len(d["unconnected_items"]), len(par)))
    for v in d["violations"] + par:
        print("   %s %s: %s" % (v["severity"], v["type"], v["description"]))
    return cnt.get("error", 0), len(d["unconnected_items"]), len(par)


def normalize_dates(path):
    """Erzeugungsdatum in Gerber/Bohr/Job-Dateien durch das Revisionsdatum ersetzen."""
    with open(path, encoding="utf-8", errors="surrogateescape", newline="") as fh:
        txt = fh.read()
    txt = re.sub(r"(%TF\.CreationDate,)[^*]*\*%", r"\g<1>" + FIX_DATE + "T00:00:00+00:00*%", txt)
    txt = re.sub(r"(G04 Created by KiCad \([^)]*\) date )[^*\r\n]*", r"\g<1>" + FIX_DATE + " 00:00:00", txt)
    txt = re.sub(r"(; DRILL file .*? date )[^\r\n]*", r"\g<1>" + FIX_DATE + "T00:00:00", txt)
    txt = re.sub(r'("CreationDate":\s*")[^"]*(")', r"\g<1>" + FIX_DATE + r"T00:00:00+00:00\g<2>", txt)
    txt = re.sub(r"(;FORMAT=.*\n)?(; #@! TF\.CreationDate,)[^\r\n]*", lambda m: (m.group(1) or "") + m.group(2)
                 + FIX_DATE + "T00:00:00+00:00", txt)
    with open(path, "w", encoding="utf-8", errors="surrogateescape", newline="") as fh:
        fh.write(txt)


def normalize_pdf(path):
    """Erzeugungszeit im PDF auf das Revisionsdatum setzen. Gleiche Laenge: Querverweise bleiben gueltig."""
    with open(path, "rb") as fh:
        b = fh.read()
    stamp = ("/CreationDate (D:" + FIX_DATE.replace("-", ":") + ":00:00:00)").encode()
    b = re.sub(rb"/CreationDate \(D:\d{4}:\d\d:\d\d:\d\d:\d\d:\d\d\)", stamp, b)
    with open(path, "wb") as fh:
        fh.write(b)


def gerber():
    clean_dir(GERBER)
    cli("pcb", "export", "gerbers", "--layers", ",".join(GERBER_LAGEN), "--subtract-soldermask",
        "-o", GERBER + os.sep, PCB)
    cli("pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm",
        "--generate-map", "--map-format", "pdf", "-o", GERBER + os.sep, PCB)
    for f in os.listdir(GERBER):
        if f.endswith(".pdf"):
            normalize_pdf(os.path.join(GERBER, f))
        else:
            normalize_dates(os.path.join(GERBER, f))
    z = os.path.join(FERT, "senderboard_gerber.zip")
    files = sorted(f for f in os.listdir(GERBER) if not f.endswith(".pdf"))
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            zi = zipfile.ZipInfo(f, date_time=tuple(int(x) for x in FIX_DATE.split("-")) + (0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            with open(os.path.join(GERBER, f), "rb") as fh:
                zf.writestr(zi, fh.read())
    print("Gerber/Bohrdaten: %d Dateien -> fertigung/senderboard_gerber.zip" % len(files))


def positions():
    out = os.path.join(FERT, "positionen.csv")
    # Ursprung = linke untere Platinenecke (Hilfsursprung aus make_pcb.py), y nach oben
    cli("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "front", "--use-drill-file-origin",
        "-o", out, PCB)
    print("Positionen -> fertigung/positionen.csv")


def bom():
    """Stueckliste aus design.py, gleiche Werte + Footprints zusammengefasst."""
    out = os.path.join(FERT, "stueckliste.csv")

    def rkey(p):
        pre = "".join(c for c in p["ref"] if c.isalpha())
        return ("UJDCRH".find(pre[0]) if pre[0] in "UJDCRH" else 9, pre, int("".join(c for c in p["ref"] if c.isdigit())))

    def bauform(fp):
        name = fp.split(":")[1]
        m = re.match(r"R_Axial_DIN0207_.*_P([\d.]+)mm_Horizontal", name)
        return ("0207 liegend, Lochabstand %s mm" % m.group(1).replace(".", ",")) if m else name

    # gleiche Werte und gleicher Bestellhinweis = gleiches Kaufteil (Widerstaende auch bei anderem Lochabstand)
    groups = collections.OrderedDict()
    for p in sorted(design.PARTS, key=rkey):
        key = (p["value"], p["order"])
        groups.setdefault(key, []).append(p)
    rows = []
    for (val, order), parts in groups.items():
        descs = []
        for p in parts:
            if p["description"] not in descs:
                descs.append(p["description"])
        desc = descs[0] if len(descs) == 1 else " | ".join("%s: %s" % (p["ref"], p["description"]) for p in parts)
        forms = []
        for p in parts:
            if bauform(p["footprint"]) not in forms:
                forms.append(bauform(p["footprint"]))
        if len(forms) > 1:
            forms = ["%s (%s)" % (f_, " ".join(p["ref"] for p in parts if bauform(p["footprint"]) == f_))
                     for f_ in forms]
        rows.append([len(parts), " ".join(p["ref"] for p in parts), val.replace("uF", " µF").replace("nF", " nF"),
                     desc, " / ".join(forms), order, reichelt_text(parts)])
    extra = [
        ["1", "-", "JST XHP-7", "Kabelseite Gehaeuseecke links J2: Gehaeuse XHP-7 + 7 Crimpkontakte SXH-001T-P0.6 "
         "(oder fertig konfektionierte XH-Kabel); 1 schwarz (GND), 2 rot (+5 V), 3 SA, 4+7 Taster, 5+6 SC", "-",
         "JST XHP-7 + SXH-001T-P0.6"],
        ["1", "-", "JST XHP-6", "Kabelseite Gehaeuseecke rechts J5: Gehaeuse XHP-6 + 6 Crimpkontakte SXH-001T-P0.6; "
         "1 schwarz (GND), 2 rot (+5 V), 3 SB, 4+5 SD, 6 Schulter", "-", "JST XHP-6 + SXH-001T-P0.6"],
        ["6", "-", "JST XHP-3", "Kabelseite Potis J3, J4, J6, J7, Drehschalter J8, Reserve-Poti J9: Gehaeuse XHP-3 + "
         "3 Crimpkontakte SXH-001T-P0.6; Reihenfolge wie Servokabel: Pin 1 schwarz (GND), Pin 2 rot (+5 V), "
         "Pin 3 weiss (Schleifer)", "-", "JST XHP-3 + SXH-001T-P0.6"],
        ["1", "-", "JST XHP-2", "Kabelseite LED J10: Gehaeuse XHP-2 + 2 Crimpkontakte; Pin 1 Kathode (GND), "
         "Pin 2 Anode", "-", "JST XHP-2 + SXH-001T-P0.6"],
        ["2", "-", "Abstandshalter M3", "Befestigung H1-H2 (optional), mind. 5 mm hoch (Loetstellen unten)", "-",
         "M3-Abstandsbolzen + Schrauben, Kopf max. 6 mm (oder Nylon)"],
    ]
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(["Pos", "Menge", "Referenzen", "Wert", "Beschreibung", "Bauform", "Bestellhinweis",
                    "Reichelt Art.-Nr."])
        for i, r in enumerate(rows, 1):
            w.writerow([i] + r)
        for r in extra:
            art = {"JST XHP-2": "JST XH2P BU", "JST XHP-3": "JST XH3P BU", "JST XHP-6": "JST XH6P BU",
                   "JST XHP-7": "JST XH7P BU"}.get(r[2])
            w.writerow(["+"] + r + ["%sx %s + Kontakte JST XH1 CKS" % (r[0], art) if art else "-"])
    # Gegenprobe: jede Referenz genau einmal
    seen = []
    for r in rows:
        seen += r[1].split()
    if sorted(seen) != sorted(p["ref"] for p in design.PARTS):
        raise SystemExit("Stueckliste unvollstaendig")
    print("Stueckliste: %d Positionen, %d Teile -> fertigung/stueckliste.csv" % (len(rows), len(seen)))


def druckvorlage():
    out = os.path.join(FERT, "druckvorlage_1zu1.pdf")
    # Ohne F.Cu: Die Masseflaeche auf der Oberseite wuerde fast die ganze Platine schwarz drucken.
    # Pads erscheinen stattdessen als Umriss mit Pad-Nummer auf F.Fab, dazu Kante und Beschriftung.
    cli("pcb", "export", "pdf", "--layers", "Edge.Cuts,F.Fab,F.Silkscreen", "--black-and-white",
        "--mode-single", "--sketch-pads-on-fab-layers", "--scale", "1", "--include-border-title", "-o", out, PCB)
    normalize_pdf(out)
    print("Druckvorlage 1:1 -> fertigung/druckvorlage_1zu1.pdf")


def renders():
    os.makedirs(RENDER, exist_ok=True)
    for side, name in (("top", "3d_oben.png"), ("bottom", "3d_unten.png")):
        cli("pcb", "render", "--side", side, "--quality", "high", "-w", "1500", "-h", "2000", "--zoom", "0.9",
            "--background", "opaque", "-o", os.path.join(RENDER, name), PCB)
    print("3D-Ansichten -> render/3d_oben.png, render/3d_unten.png")


def bestueckungsplan():
    from PIL import Image, ImageDraw
    b = pcbnew.LoadBoard(PCB)
    S = 24.0
    W, H = design.BOARD_RULES["width_mm"], design.BOARD_RULES["height_mm"]

    img = Image.new("RGB", (int((W + 4) * S), int((H + 4) * S)), (255, 255, 255))
    d = ImageDraw.Draw(img, "RGBA")

    def T(v):
        return ((v.x / 1e6 - OX + 2) * S, (v.y / 1e6 - OY + 2) * S)

    def polyset(ps, **kw):
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            pts = [T(o.CPoint(k)) for k in range(o.PointCount())]
            if len(pts) > 2:
                d.polygon(pts, **kw)
            for h in range(ps.HoleCount(i)):
                ho = ps.Hole(i, h)
                hp = [T(ho.CPoint(k)) for k in range(ho.PointCount())]
                if len(hp) > 2:
                    d.polygon(hp, fill=(255, 255, 255))

    def item_poly(it, layer):
        ps = pcbnew.SHAPE_POLY_SET()
        if it.GetClass() in ("PCB_TEXT", "PCB_FIELD"):
            it.TransformTextToPolySet(ps, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
        else:
            it.TransformShapeToPolygon(ps, layer, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
        return ps

    # Leiterbahnen blass (Orientierung), Pads, Bauteilumrisse (Fab), Siebdruck dunkelgrau
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            continue
        col = (235, 200, 200) if t.GetLayer() == pcbnew.F_Cu else (200, 210, 240)
        d.line([T(t.GetStart()), T(t.GetEnd())], fill=col, width=max(1, int(t.GetWidth() / 1e6 * S)))
    for fp in b.GetFootprints():
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_Fab and g.GetClass() == "PCB_SHAPE":
                polyset(item_poly(g, pcbnew.F_Fab), outline=(110, 110, 110, 255))
        for p in fp.Pads():
            col = (205, 160, 60, 255)
            polyset(item_poly(p, pcbnew.F_Cu), fill=col)
    for fp in b.GetFootprints():
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS:
                polyset(item_poly(g, pcbnew.F_SilkS), fill=(60, 60, 60, 255))
    for g in b.GetDrawings():
        if g.GetLayer() == pcbnew.F_SilkS:
            polyset(item_poly(g, pcbnew.F_SilkS), fill=(60, 60, 60, 255))
        if g.GetLayer() == pcbnew.Edge_Cuts:
            d.line([T(g.GetStart()), T(g.GetEnd())], fill=(0, 0, 0), width=3)
    # Referenzen gross und rot, mittig auf dem Bauteil (auch Stecker, U1, U2)
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        if ref.startswith("H"):
            continue
        f = pcbnew.PCB_TEXT(b)
        f.SetText(ref)
        f.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.6), pcbnew.FromMM(1.6)))
        f.SetTextThickness(pcbnew.FromMM(0.3))
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
        pos = bb.Centre()
        if ref == "U1":
            pos = pcbnew.VECTOR2I(pcbnew.FromMM(OX + 22.5), pcbnew.FromMM(OY + 60.0))
        if ref == "U2":   # Buchse auf der Unterseite: Referenz oben zwischen Hinweistext und Pads
            pos = pcbnew.VECTOR2I(pcbnew.FromMM(OX + 22.5), pcbnew.FromMM(OY + 30.5))
        f.SetPosition(pos)
        if bb.GetHeight() > bb.GetWidth() * 1.3 and ref not in ("U1", "U2"):
            f.SetTextAngleDegrees(90)
        polyset(item_poly(f, pcbnew.F_Fab), fill=(210, 0, 0, 255))
    img.save(os.path.join(RENDER, "bestueckungsplan.png"))
    print("Bestueckungsplan -> render/bestueckungsplan.png")


def reichelt_text(parts):
    """Reichelt-Artikel fuer eine Stuecklistenzeile, z. B. '2x MPE 094-1-010 + 2x MPE 094-1-005'."""
    qty = collections.OrderedDict()
    for p in parts:
        for art, n in reichelt.BAUTEIL.get(p["ref"], []):
            qty[art] = qty.get(art, 0) + n
    return " + ".join("%dx %s" % (n, a) for a, n in qty.items()) if qty else "-"


def eur(x):
    return ("%.2f" % x).replace(".", ",")


def shop_csv(shop, name, filename):
    """Bestellliste fuer einen Shop (Modul wie reichelt.py): je Artikel-Nr. eine Zeile, Mengen aus den
    Referenzen in design.PARTS."""
    out = os.path.join(FERT, filename)
    refs = [p["ref"] for p in design.PARTS]
    fehlt = [r for r in refs if r not in shop.BAUTEIL and r not in shop.NICHT_BESTELLT]
    fremd = [r for r in shop.BAUTEIL if r not in refs]
    unbekannt = sorted(({a for lst in shop.BAUTEIL.values() for a, _ in lst} |
                        {a for a, _, _, _ in shop.KABEL} |
                        {a for a, _, _, _ in shop.BEDIENELEMENTE}) - set(shop.ARTIKEL))
    if fehlt or fremd or unbekannt:
        raise SystemExit("%s.py passt nicht zu design.py: ohne Artikel %s, unbekannte Referenzen %s, "
                         "Artikel ohne Daten %s" % (shop.__name__, fehlt, fremd, unbekannt))
    qty, use = collections.OrderedDict(), {}
    for ref in sorted(shop.BAUTEIL, key=refs.index):
        for art, n in shop.BAUTEIL[ref]:
            qty[art] = qty.get(art, 0) + n
            use.setdefault(art, []).append(ref if n == 1 else "%s (%dx)" % (ref, n))
    rows = [(a, n, n, " ".join(use[a])) for a, n in qty.items()]
    rows += [(a, bestellt, bedarf, zweck) for a, bedarf, bestellt, zweck in shop.KABEL]
    rows += [(a, bestellt, bedarf, "Gehaeuse: " + zweck) for a, bedarf, bestellt, zweck in shop.BEDIENELEMENTE]
    # gleicher Artikel aus mehreren Gruppen (z. B. 1k fuer R5 und die Kette): eine Zeile, Mengen zusammen
    merged = collections.OrderedDict()
    for a, n, bedarf, zweck in rows:
        if a in merged:
            m_n, m_bedarf, m_zweck = merged[a]
            merged[a] = (max(m_n + n - min(m_n, n), m_bedarf + bedarf), m_bedarf + bedarf, m_zweck + " | " + zweck)
        else:
            merged[a] = (n, bedarf, zweck)
    # Preisstaffeln: Mindestmenge je Artikel (z. B. Widerstaende ab 10 Stueck guenstiger als 4 einzeln)
    for a, mind in getattr(shop, "MINDESTMENGE", {}).items():
        if a in merged and merged[a][0] < mind:
            n, bedarf, zweck = merged[a]
            merged[a] = (mind, bedarf, zweck + " (Preisstaffel ab %d)" % mind)
    rows = [(a, n, bedarf, zweck) for a, (n, bedarf, zweck) in merged.items()]
    total = 0.0
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(["Artikelnummer", "Menge", "Bedarf", "Verwendung", "Beschreibung",
                    "Einzelpreis EUR (Stand %s)" % shop.STAND, "Summe EUR",
                    "Lieferbarkeit (Stand %s)" % shop.STAND])
        for art, n, bedarf, zweck in rows:
            desc, price, avail = shop.ARTIKEL[art]
            total += n * price
            w.writerow([art, n, bedarf, zweck, desc, eur(price), eur(n * price), avail])
    print("%s: %d Artikel, %d Teile, ca. %s EUR (Stand %s, ohne Versand) -> fertigung/%s"
          % (name, len(rows), sum(r[1] for r in rows), eur(total), shop.STAND, filename))


def reichelt_csv():
    shop_csv(reichelt, "Reichelt", "reichelt_warenkorb.csv")


def mouser_csv():
    shop_csv(mouser, "Mouser", "mouser_warenkorb.csv")


def main():
    os.makedirs(FERT, exist_ok=True)
    err, unc, par = drc()
    if err or unc or par:
        print("ACHTUNG: DRC nicht sauber - vor dem Bestellen klaeren!")
    gerber()
    positions()
    bom()
    reichelt_csv()
    mouser_csv()
    druckvorlage()
    renders()
    bestueckungsplan()


if __name__ == "__main__":
    main()
