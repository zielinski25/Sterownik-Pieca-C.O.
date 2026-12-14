# -*- coding: utf-8 -*-
"""render_rejon.py — szybki podgląd 2D fragmentu płytki (bez Gerberów).

Rysuje: F.Cu (czerwony), B.Cu (niebieski), pady (złote), sitodruk (szary),
obrys (żółty) oraz podpisy footprintów. Wyjście: PNG w podanej skali.
"""
import sys
import pcbnew
from PIL import Image, ImageDraw, ImageFont

PCB = sys.argv[1]
OUT = sys.argv[2]
X0, X1, Y0, Y1 = (float(v) for v in sys.argv[3:7])
SCALE = float(sys.argv[7]) if len(sys.argv) > 7 else 24.0

mm = pcbnew.ToMM
b = pcbnew.LoadBoard(PCB)
W = int((X1 - X0) * SCALE)
H = int((Y1 - Y0) * SCALE)
im = Image.new("RGB", (W + 1, H + 1), (18, 20, 26))
d = ImageDraw.Draw(im, "RGBA")


def P(x, y):
    return ((x - X0) * SCALE, (y - Y0) * SCALE)


try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
except Exception:
    F = ImageFont.load_default()

# --- strefy (GND na B.Cu) jako tło
for z in b.Zones():
    if z.GetNetname() != "GND":
        continue
    for i in range(z.Outline().OutlineCount()):
        pts = [P(mm(z.Outline().COutline(i).CPoint(j).x), mm(z.Outline().COutline(i).CPoint(j).y))
               for j in range(z.Outline().COutline(i).PointCount())]
        if len(pts) > 2:
            d.polygon(pts, fill=(30, 70, 110, 255))

# --- ścieżki
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T:
        s, e = t.GetStart(), t.GetEnd()
        kol = (255, 90, 90, 255) if t.GetLayer() == pcbnew.F_Cu else (90, 130, 255, 255)
        d.line([P(mm(s.x), mm(s.y)), P(mm(e.x), mm(e.y))], fill=kol, width=max(1, int(mm(t.GetWidth()) * SCALE)))
    elif t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition()
        cx, cy = P(mm(p.x), mm(p.y))
        r = mm(t.GetWidth()) / 2 * SCALE
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(220, 220, 220, 255), outline=(120, 120, 120, 255))

# --- pady
for f in b.GetFootprints():
    for p in f.Pads():
        pos = p.GetPosition()
        sz = p.GetSize()
        cx, cy = P(mm(pos.x), mm(pos.y))
        w = mm(sz.x) * SCALE
        h = mm(sz.y) * SCALE
        d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(235, 190, 70, 255))
        if p.GetDrillSize().x > 0:
            r = mm(p.GetDrillSize().x) / 2 * SCALE
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(18, 20, 26, 255))

# --- obrys
for g in b.GetDrawings():
    if g.GetLayerName() == "Edge.Cuts":
        try:
            d.line([P(mm(g.GetStart().x), mm(g.GetStart().y)), P(mm(g.GetEnd().x), mm(g.GetEnd().y))],
                   fill=(250, 230, 60, 255), width=2)
        except Exception:
            pass

# --- podpisy
for f in b.GetFootprints():
    pos = f.GetPosition()
    x, y = P(mm(pos.x), mm(pos.y))
    lab = f.GetReference()
    if lab.startswith(("Q1", "R15", "R16", "X6")):
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(255, 255, 255, 255))
    d.text((x - 6 * len(lab) / 2, y - 30), lab, fill=(255, 255, 255, 255), font=F)

im.save(OUT)
print("zapisano:", OUT, im.size)
