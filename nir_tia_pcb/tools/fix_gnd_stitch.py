#!/usr/bin/env python3
"""Doszycie padów GND, których auto-router nie podłączył (przelotka + strefa).

Po co: strefa GND leży na B.Cu, a pady SMD (U1.4, U2.4, C5.2 …) są na F.Cu.
Freerouting czasem zostawia któryś z nich niepodłączony (zależnie od losowego
ziarna przebiegu). Zamiast powtarzać routing w nieskończoność, dokładamy
przelotkę w padzie i przeliczamy wypełnienie stref — to deterministyczne.

    source /home/user/kicad_env.sh
    python3 fix_gnd_stitch.py <plik.kicad_pcb>

Skrypt jest idempotentny: jeżeli pad ma już miedź GND w promieniu NEAR, nic nie robi.
"""
import sys

import pcbnew

NEAR = 1.0     # mm — bliżej niż to znaczy „już podłączony"
VIA_D = 0.60   # mm — średnica przelotki
VIA_DRILL = 0.30


def mm(v):
    return pcbnew.ToMM(v)


def main(path):
    board = pcbnew.LoadBoard(path)

    def mmp(p):
        return (mm(p.x), mm(p.y))

    # wszystkie punkty miedzi GND (ścieżki, przelotki, inne pady)
    pts = []
    for t in board.GetTracks():
        if t.GetNetname() != "GND":
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            pts.append(mmp(t.GetPosition()))
        else:
            pts.append(mmp(t.GetStart()))
            pts.append(mmp(t.GetEnd()))

    added = 0
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() != "GND":
                continue
            if pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue          # pady PTH łączy strefa na drugiej warstwie
            pos = mmp(pad.GetPosition())
            near = any((p[0] - pos[0]) ** 2 + (p[1] - pos[1]) ** 2 <= NEAR ** 2 for p in pts)
            if near:
                continue
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(pad.GetPosition())
            via.SetWidth(pcbnew.FromMM(VIA_D))
            via.SetDrill(pcbnew.FromMM(VIA_DRILL))
            via.SetNet(pad.GetNet())
            via.SetViaType(pcbnew.VIATYPE_THROUGH)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            board.Add(via)
            pts.append(pos)
            added += 1
            print("przelotka GND w %s.%s (%.3f, %.3f)" % (fp.GetReference(), pad.GetNumber(), pos[0], pos[1]))

    if added:
        filler = pcbnew.ZONE_FILLER(board)
        filler.Fill(board.Zones())
        print("wypełniono strefy")
    pcbnew.SaveBoard(path, board)
    print("gotowe: dodano %d przelotek" % added)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("użycie: fix_gnd_stitch.py <plik.kicad_pcb>")
    main(sys.argv[1])
