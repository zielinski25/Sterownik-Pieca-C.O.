# -*- coding: utf-8 -*-
"""add_gnd.py — krok 1: przelotki masy przy padach SMD GND; krok 2: strefa GND na B.Cu
z wycięciami >= 3 mm wokół węzłów SUM1..SUM4. Każdy krok jest osobno weryfikowany DRC."""
import os
import sys
import pcbnew

PCB = os.environ.get("PCB", "/tmp/pcbwork/NIR_TIA_DRAFT.kicad_pcb")
MM, TOMM = pcbnew.FromMM, pcbnew.ToMM
step = sys.argv[1] if len(sys.argv) > 1 else "stitch"

b = pcbnew.LoadBoard(PCB)
print("board:", type(b).__name__, "tracks:", len(list(b.GetTracks())))

pads = [(p.GetNetname(), TOMM(p.GetPosition().x), TOMM(p.GetPosition().y), p)
        for fp in b.GetFootprints() for p in fp.Pads()]

if step == "stitch":
    # przeszkody: pady i ścieżki innych sieci (jako punkty/odcinki)
    p_pads = [(x, y) for n, x, y, p in pads if n != "GND"]
    segs = []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            if t.GetNetname() != "GND":
                p_pads.append((TOMM(t.GetPosition().x), TOMM(t.GetPosition().y)))
            continue
        if t.GetNetname() != "GND":
            segs.append(((TOMM(t.GetStart().x), TOMM(t.GetStart().y)),
                         (TOMM(t.GetEnd().x), TOMM(t.GetEnd().y))))
    gnd_vias = [(TOMM(t.GetPosition().x), TOMM(t.GetPosition().y))
                for t in b.GetTracks()
                if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"]

    def d_seg(px, py, a, c):
        ax, ay = a
        cx, cy = c
        dx, dy = cx - ax, cy - ay
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
        qx, qy = ax + t * dx, ay + t * dy
        return ((px - qx) ** 2 + (py - qy) ** 2) ** 0.5

    def free(x, y, need=0.85):
        if not (3.0 < x < 77.0 and 3.0 < y < 57.0):
            return False
        for qx, qy in p_pads:
            if abs(x - qx) < need + 0.6 and abs(y - qy) < need + 0.6:
                return False
        for a, c in segs:
            if d_seg(x, y, a, c) < need + 0.1:
                return False
        for qx, qy in gnd_vias:
            if abs(x - qx) < 1.0 and abs(y - qy) < 1.0:
                return False
        return True

    added = 0
    for n, x, y, p in pads:
        if n != "GND" or p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            continue
        if any(abs(x - vx) < 2.2 and abs(y - vy) < 2.2 for vx, vy in gnd_vias):
            continue
        best = None
        for r in (1.2, 1.5, 1.8, 2.1, 2.4):
            for k in range(24):
                import math
                a = 2 * math.pi * k / 24
                vx, vy = x + r * math.cos(a), y + r * math.sin(a)
                if free(vx, vy):
                    best = (round(vx, 2), round(vy, 2))
                    break
            if best:
                break
        if not best:
            continue
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(MM(best[0]), MM(best[1])))
        v.SetWidth(MM(0.6))
        v.SetDrill(MM(0.3))
        v.SetNet(b.FindNet("GND"))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        b.Add(v)
        gnd_vias.append(best)
        p_pads.append(best)
        added += 1
    print("przelotki masy dodane:", added)

elif step == "zone":
    edge = b.GetBoardEdgesBoundingBox()
    x0, y0 = TOMM(edge.GetLeft()), TOMM(edge.GetTop())
    x1, y1 = TOMM(edge.GetRight()), TOMM(edge.GetBottom())
    m = 0.6
    z = pcbnew.ZONE(b)
    z.SetLayer(pcbnew.B_Cu)
    z.SetNet(b.FindNet("GND"))
    z.SetLocalClearance(MM(0.25))
    z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    o = z.Outline()
    o.NewOutline()
    for px, py in ((x0 + m, y0 + m), (x1 - m, y0 + m),
                   (x1 - m, y1 - m), (x0 + m, y1 - m)):
        o.Append(MM(px), MM(py))
    b.Add(z)
    print(f"strefa GND na B.Cu: {x1 - x0 - 2 * m:.1f} x {y1 - y0 - 2 * m:.1f} mm")

    for name in ("SUM1", "SUM2", "SUM3", "SUM4"):
        xs, ys = [], []
        for t in b.GetTracks():
            if t.GetNetname() != name:
                continue
            for q in (t.GetStart(), t.GetEnd()):
                xs.append(TOMM(q.x))
                ys.append(TOMM(q.y))
        for n, x, y, p in pads:
            if n == name:
                xs.append(x)
                ys.append(y)
        if not xs:
            continue
        kx0, kx1 = max(x0 + 1, min(xs) - 3.0), min(x1 - 1, max(xs) + 3.0)
        ky0, ky1 = max(y0 + 1, min(ys) - 3.0), min(y1 - 1, max(ys) + 3.0)
        ka = pcbnew.ZONE(b)
        ka.SetIsRuleArea(True)
        # wycinamy wyłącznie miedź strefy — ścieżki i przelotki są dozwolone
        ka.SetDoNotAllowCopperPour(True)
        ka.SetDoNotAllowTracks(False)
        ka.SetDoNotAllowVias(False)
        ka.SetDoNotAllowPads(False)
        ka.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.B_Cu)
        ka.SetLayerSet(ls)
        ko = ka.Outline()
        ko.NewOutline()
        for px, py in ((kx0, ky0), (kx1, ky0), (kx1, ky1), (kx0, ky1)):
            ko.Append(MM(px), MM(py))
        b.Add(ka)
        print(f"  wycięcie pod {name}: {kx1 - kx0:.1f} x {ky1 - ky0:.1f} mm")

pcbnew.SaveBoard(PCB, b)
print("zapisano")
