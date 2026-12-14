# -*- coding: utf-8 -*-
"""post_fix_laser.py — miejscowa korekta po routingu automatycznym (klucz lasera).

Powód: freerouting poprowadził GND po F.Cu wzdłuż krawędzi płytki (y=169,61),
co łamie prześwit do krawędzi 0,5 mm. Zamiast tego masa idzie krótkim odcinkiem
do przelotki i dalej strefą GND na B.Cu. Dodatkowo usuwany jest 0,099 mm
odcinek RESET_BTN, który DRC wskazał jako wiszący (duplikat narożnika).

Uwaga KiCad 9: po b.Remove() wskaźniki SWIG płytki są nieważne, dlatego praca
jest dwuetapowa (STAGE=1 usuwa, STAGE=2 dodaje i wypełnia strefy).
"""
import os
import pcbnew

PCB = os.environ.get("PCB", "/tmp/laser/NIR_TIA_DRAFT.kicad_pcb")
STAGE = os.environ.get("STAGE", "1")
mm = pcbnew.ToMM


def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def same(a, x, y, tol=0.02):
    return abs(mm(a.x) - x) < tol and abs(mm(a.y) - y) < tol


DO_USUNIECIA = [
    ((158.62, 169.61), (155.22, 169.61)),
    ((159.43, 168.80), (158.62, 169.61)),
    ((159.43, 168.80), (157.66, 167.04)),
    ((157.66, 167.04), (157.66, 166.95)),
    ((155.22, 169.61), (151.84, 166.22)),
    ((151.84, 166.22), (151.84, 164.20)),
    ((151.84, 164.20), (155.04, 161.00)),
]

if STAGE == "1":
    b = pcbnew.LoadBoard(PCB)
    # WAŻNE (KiCad 9): listę obiektów zbieramy RAZ, przed jakimkolwiek Remove().
    wszystkie = [t for t in b.GetTracks()]
    do_usuniecia = []
    for t in wszystkie:
        if t.Type() != pcbnew.PCB_TRACE_T:
            continue
        s, e = t.GetStart(), t.GetEnd()
        if t.GetNetname() == "GND":
            for (ax, ay), (bx, by) in DO_USUNIECIA:
                if (same(s, ax, ay) and same(e, bx, by)) or (same(s, bx, by) and same(e, ax, ay)):
                    do_usuniecia.append(t)
                    break
        elif t.GetNetname() == "RESET_BTN":
            if (same(s, 165.25, 132.125) and same(e, 165.32, 132.195)) or \
               (same(s, 165.32, 132.195) and same(e, 165.25, 132.125)):
                do_usuniecia.append(t)
    for t in do_usuniecia:
        b.Remove(t)
    pcbnew.SaveBoard(PCB, b)
    print("etap 1: usunięto torów:", len(do_usuniecia))

else:
    b = pcbnew.LoadBoard(PCB)
    net_gnd = None
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == "GND":
                net_gnd = p.GetNetCode()
                break
        if net_gnd:
            break
    print("netcode GND =", net_gnd)

    def tor(x1, y1, x2, y2, net, w=0.20, layer=pcbnew.F_Cu):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(P(x1, y1))
        t.SetEnd(P(x2, y2))
        t.SetWidth(pcbnew.FromMM(w))
        t.SetLayer(layer)
        t.SetNetCode(net)
        b.Add(t)

    tor(157.66, 166.95, 157.66, 167.90, net_gnd)     # źródło Q1
    tor(157.66, 167.90, 159.00, 167.90, net_gnd)
    tor(159.00, 167.90, 159.43, 168.80, net_gnd)     # do padu R16.2
    tor(159.43, 168.80, 160.60, 168.80, net_gnd)     # do przelotki

    via = pcbnew.PCB_VIA(b)
    via.SetPosition(P(160.60, 168.80))
    via.SetWidth(pcbnew.FromMM(0.6))
    via.SetDrill(pcbnew.FromMM(0.3))
    via.SetNetCode(net_gnd)
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    b.Add(via)
    print("etap 2: dodano 4 tory GND + przelotkę (160,60 / 168,80)")

    filler = pcbnew.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    pcbnew.SaveBoard(PCB, b)
    print("zapisano:", PCB)
