# -*- coding: utf-8 -*-
"""finalize.py — domknięcie płytki NIR_TIA:
1) usuwa wiszące końcówki ścieżek (track_dangling),
2) usuwa przelotki pokrywające się z padami PTH (hole_to_hole),
3) (opcjonalnie) przelotki masy przy padach SMD GND (STITCH=1),
4) (opcjonalnie) strefa GND na B.Cu z wycięciami >= 3 mm wokół SUM1..SUM4 (ZONE=1).
"""
import os
import pcbnew

PCB = os.environ.get("PCB", "/tmp/pcbwork/NIR_TIA_DRAFT.kicad_pcb")
MM = pcbnew.FromMM
TOMM = pcbnew.ToMM
TOL = 0.12

b = pcbnew.LoadBoard(PCB)
STAGE = os.environ.get("STAGE", "all")

# Granice płytki liczymy PRZED jakimkolwiek b.Remove() — po usunięciu elementu
# obiekty SWIG płytki w KiCad 9 przestają być dostępne.
_e = b.GetBoardEdgesBoundingBox()
BX0, BY0 = TOMM(_e.GetLeft()), TOMM(_e.GetTop())
BX1, BY1 = TOMM(_e.GetRight()), TOMM(_e.GetBottom())

pads = []      # (netname, x, y, pad)
for fp in b.GetFootprints():
    for p in fp.Pads():
        sz = p.GetSize()
        pads.append((p.GetNetname(), TOMM(p.GetPosition().x),
                     TOMM(p.GetPosition().y), p.GetAttribute(),
                     TOMM(sz.x) / 2.0, TOMM(sz.y) / 2.0))


def pad_hit(net, x, y):
    for n, px, py, _a, hw, hh in pads:
        if n == net and abs(px - x) <= hw + 1e-6 and abs(py - y) <= hh + 1e-6:
            return True
    return False


# ---------- 1. wiszące końcówki ----------
def seg_ends():
    out = []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_TRACE_T:
            out.append((t, (TOMM(t.GetStart().x), TOMM(t.GetStart().y)),
                        (TOMM(t.GetEnd().x), TOMM(t.GetEnd().y))))
    return out


def connected(net, x, y, skip=None, layer=None):
    if pad_hit(net, x, y):
        return True
    for t in b.GetTracks():
        if t is skip:
            continue
        if t.GetNetname() != net:
            continue
        if layer is not None and t.Type() != pcbnew.PCB_VIA_T \
                and t.GetLayer() != layer:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            if abs(TOMM(t.GetPosition().x) - x) < TOL and abs(TOMM(t.GetPosition().y) - y) < TOL:
                return True
            continue
        for q in (t.GetStart(), t.GetEnd()):
            if abs(TOMM(q.x) - x) < TOL and abs(TOMM(q.y) - y) < TOL:
                return True
        # punkt leży na środku ścieżki (T-junction)
        if t.HitTest(pcbnew.VECTOR2I(MM(x), MM(y))):
            return True
    return False


removed = 0
for _ in range(400):
    hit = None
    for t, a, c in seg_ends():
        net = t.GetNetname()
        ly = t.GetLayer()
        ca = connected(net, a[0], a[1], skip=t, layer=ly)
        cc = connected(net, c[0], c[1], skip=t, layer=ly)
        if ca and cc:
            continue
        if not ca and not cc:
            continue           # odcinek całkiem odłączony – nie ruszamy
        hit = t
        break
    if hit is None:
        break
    b.Remove(hit)
    removed += 1
print(f"1) usunięto wiszących odcinków: {removed}")

# ---------- 2. przelotki na padach PTH ----------
pth = [(x, y) for n, x, y, a, hw, hh in pads
       if a == pcbnew.PAD_ATTRIB_PTH]
nvia = 0
for t in list(b.GetTracks()):
    if t.Type() != pcbnew.PCB_VIA_T:
        continue
    x, y = TOMM(t.GetPosition().x), TOMM(t.GetPosition().y)
    if any(abs(x - px) < 0.3 and abs(y - py) < 0.3 for px, py in pth):
        b.Remove(t)
        nvia += 1
print(f"2) usunięto przelotek na padach PTH: {nvia}")

pcbnew.SaveBoard(PCB, b)
# UWAGA: po b.Remove() wskaźniki SWIG do padów są unieważniane, dlatego pady
# trzymamy jako tuple (bez referencji do obiektów KiCad). Nie przeładowujemy płytki
# — LoadBoard po SaveBoard w KiCad 9 potrafi zwrócić SwigPyObject bez metod.

if STAGE == "1":
    print("zapisano", PCB, "(etap 1: usuwanie)")
    raise SystemExit(0)

# ---------- 3. przelotki masy przy padach SMD GND ----------
if os.environ.get("STITCH") == "1":
    VIA_D = 0.6
    pt = [(x, y) for n, x, y, a, hw, hh in pads if n != "GND"]
    pt += [(TOMM(t.GetPosition().x), TOMM(t.GetPosition().y))
           for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    added = 0
    for n, x, y, a, hw, hh in pads:
        if n != "GND" or a == pcbnew.PAD_ATTRIB_PTH:
            continue
        if any(t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"
               and abs(TOMM(t.GetPosition().x) - x) < 1.6
               and abs(TOMM(t.GetPosition().y) - y) < 1.6 for t in b.GetTracks()):
            continue
        best = None
        for dx, dy in ((0, -1.6), (0, 1.6), (-1.6, 0), (1.6, 0),
                       (-1.15, -1.15), (1.15, -1.15), (-1.15, 1.15), (1.15, 1.15)):
            vx, vy = x + dx, y + dy
            if not (BX0 + 2.0 < vx < BX1 - 2.0 and BY0 + 2.0 < vy < BY1 - 2.0):
                continue
            if any(abs(vx - qx) < 0.9 and abs(vy - qy) < 0.9 for qx, qy in pt):
                continue
            best = (vx, vy)
            break
        if best is None:
            continue
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(MM(best[0]), MM(best[1])))
        v.SetWidth(MM(VIA_D))
        v.SetDrill(MM(0.3))
        v.SetNet(b.FindNet("GND"))
        b.Add(v)
        pt.append(best)
        pt.append((best[0], best[1]))
        added += 1
    print(f"3) dodano przelotek masy: {added}")

# ---------- 4. strefa GND na B.Cu z wycięciami pod SUM ----------
if os.environ.get("ZONE") == "1":
    edge = b.GetBoardEdgesBoundingBox()
    x0, y0 = TOMM(edge.GetLeft()), TOMM(edge.GetTop())
    x1, y1 = TOMM(edge.GetRight()), TOMM(edge.GetBottom())
    m = 0.5
    zone = pcbnew.ZONE(b)
    zone.SetLayer(pcbnew.B_Cu)
    zone.SetNet(b.FindNet("GND"))
    zone.SetIsRuleArea(False)
    zone.SetLocalClearance(MM(0.25))
    zone.SetMinThickness(MM(0.25))
    zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    out = zone.Outline()
    out.NewOutline()
    for (px, py) in ((x0 + m, y0 + m), (x1 - m, y0 + m),
                     (x1 - m, y1 - m), (x0 + m, y1 - m)):
        out.Append(MM(px), MM(py))
    b.Add(zone)

    # Wszystkie pady GND łączymy ze strefą NA STAŁE (bez termiki). Powód: pady
    # w wąskich gardłach (S3, X1.20, X2.1) mają tylko jedną odnogę termiczną,
    # co daje błąd starved_thermal. Płytka jest lutowana ręcznie/na hot-air,
    # więc pełne połączenie jest pewniejsze i powtarzalne.
    # GND_SOLID=0 wymusza termikę (do testu porównawczego starved_thermal).
    if os.environ.get("GND_SOLID", "1") == "1":
        solid = 0
        for fp in b.GetFootprints():
            for pd in fp.Pads():
                if pd.GetNetname() == "GND":
                    pd.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
                    solid += 1
        print(f"4) pady GND ze strefą na stałe: {solid}")
    else:
        print("4) pady GND: TERMIKA (tryb porównawczy GND_SOLID=0)")

    # wycięcia: bbox miedzi każdej sieci SUM powiększony o 3 mm
    for name in ("SUM1", "SUM2", "SUM3", "SUM4"):
        xs, ys = [], []
        for t in b.GetTracks():
            if t.GetNetname() != name:
                continue
            for q in (t.GetStart(), t.GetEnd()):
                xs.append(TOMM(q.x))
                ys.append(TOMM(q.y))
        for n, x, y, a, hw, hh in pads:
            if n == name:
                xs.append(x)
                ys.append(y)
        if not xs:
            continue
        kx0, kx1 = min(xs) - 3.0, max(xs) + 3.0
        ky0, ky1 = min(ys) - 3.0, max(ys) + 3.0
        ka = pcbnew.ZONE(b)
        ka.SetIsRuleArea(True)
        ka.SetDoNotAllowCopperPour(True)
        ka.SetDoNotAllowTracks(False)
        ka.SetDoNotAllowVias(False)
        ka.SetDoNotAllowPads(False)
        ka.SetDoNotAllowFootprints(False)
        try:
            ka.SetLayerSet(pcbnew.LSET([pcbnew.B_Cu]))
        except TypeError:
            ka.SetLayer(pcbnew.B_Cu)
        o = ka.Outline()
        o.NewOutline()
        for (px, py) in ((kx0, ky0), (kx1, ky0), (kx1, ky1), (kx0, ky1)):
            o.Append(MM(px), MM(py))
        b.Add(ka)
        print(f"4) wycięcie GND pod {name}: "
              f"{kx1 - kx0:.1f} x {ky1 - ky0:.1f} mm")
    print("4) dodano strefę GND na B.Cu")

# ---------- 5. wypełnienie stref (GND + przelotki zszywania) ----------
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
print("5) wypełniono strefy miedzi")

pcbnew.SaveBoard(PCB, b)
print("zapisano", PCB)
