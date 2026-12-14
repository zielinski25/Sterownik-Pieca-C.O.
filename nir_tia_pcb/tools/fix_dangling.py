#!/usr/bin/env python3
"""Naprawa „wiszących" końcówek ścieżek po freeroutingu — wersja oparta na DRC.

Po co: auto-router zostawia czasem odcinek, który zatrzymuje się 0,4 mm przed
padem (typowe przy X1, gdzie rząd pinów jest wystawiony dwukrotnie — router
dociąga ścieżkę do jednego rzędu i „zapomina" o drugim). DRC zgłasza to jako
`[track_dangling]`, ale **nie** jako unconnected, więc pipeline tego nie łapie.

Zasada: nie zgadujemy, tylko bierzemy listę z raportu DRC i naprawiamy dokładnie
te końcówki, które DRC wskazał.

    source /home/user/kicad_env.sh
    python3 fix_dangling.py <plik.kicad_pcb> <raport_drc.txt>

Dla każdej wskazanej końcówki:
  0) odcinek krótszy niż 0,15 mm to zawsze resztka — usuwamy go,
  1) jeżeli w promieniu SNAP_MAX jest pad tej samej sieci — przedłuż ścieżkę
     do środka tego padu (naprawa przez połączenie, nie przez kasowanie),
  2) w przeciwnym razie — zgłoś i zostaw.

Skrypt jest idempotentny: na naprawionej płytce nie zmienia nic.
"""
import re
import sys

import pcbnew

SNAP_MAX = 1.60   # mm — maksymalna przerwa do padu, którą dociągamy
STUB_MAX = 0.15   # mm — tak krótki odcinek to zawsze resztka (usuwamy)
HIT = 0.06        # mm — tolerancja dopasowania końcówki do wpisu z DRC


def mm(v):
    return pcbnew.ToMM(v)


def key(pt):
    return (round(mm(pt.x), 3), round(mm(pt.y), 3))


def parse_drc(path):
    """Zwraca [(net, (x, y))] dla wpisów [track_dangling]."""
    out = []
    txt = open(path, encoding="utf-8", errors="replace").read()
    blocks = re.split(r"\n(?=\[)", txt)
    for b in blocks:
        if not b.startswith("[track_dangling]"):
            continue
        m = re.search(r"@\(([\d.]+) mm, ([\d.]+) mm\): Track \[([^\]]+)\]", b)
        if m:
            out.append((m.group(3), (float(m.group(1)), float(m.group(2)))))
    return out


def main(pcb_path, drc_path):
    board = pcbnew.LoadBoard(pcb_path)
    traces = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]

    pads = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            rect = (mm(bb.GetX()), mm(bb.GetY()),
                    mm(bb.GetX() + bb.GetWidth()), mm(bb.GetY() + bb.GetHeight()))
            pads.append((pad.GetNetname(), key(pad.GetPosition()), fp.GetReference(),
                         pad.GetNumber(), rect))

    todo = parse_drc(drc_path)
    if not todo:
        print("brak wpisów [track_dangling] w raporcie — nic do zrobienia")
    fixed = removed = 0
    for net, pos in todo:
        cand = None
        for t in traces:
            if t.GetNetname() != net:
                continue
            for i, p in enumerate((t.GetStart(), t.GetEnd())):
                q = key(p)
                if abs(q[0] - pos[0]) <= HIT and abs(q[1] - pos[1]) <= HIT:
                    cand = (t, i)
                    break
            if cand:
                break
        if not cand:
            print("NIE ZNALEZIONO ścieżki %s @(%.3f,%.3f)" % (net, pos[0], pos[1]))
            continue
        t, idx = cand

        # 0) bardzo krótka resztka — usuwamy, sieć i tak idzie drugą ścieżką
        #    (przedłużanie takiego odcinka potrafi wejść w strefę GND)
        if mm(t.GetLength()) <= STUB_MAX:
            print("usunięto resztkę %s %.3f mm @(%.3f,%.3f)"
                  % (net, mm(t.GetLength()), pos[0], pos[1]))
            board.Remove(t)
            removed += 1
            continue

        # 1) dociągnięcie do najbliższego padu tej samej sieci
        best = None
        for pnet, pp, ref, num, _rect in pads:
            if pnet != net:
                continue
            d = ((pp[0] - pos[0]) ** 2 + (pp[1] - pos[1]) ** 2) ** 0.5
            if d <= SNAP_MAX and (best is None or d < best[0]):
                best = (d, pp, ref, num)
        if best:
            # cel: 0,40 mm W GŁĄB miedzi padu (nie środek) — mniej wchodzi w strefę GND
            pc, ref, num = best[1], best[2], best[3]
            half = 0.85
            for pnet, _pp, r2, n2, rect in pads:
                if r2 == ref and n2 == num:
                    half = min(rect[2] - rect[0], rect[3] - rect[1]) / 2
                    break
            dx, dy = pos[0] - pc[0], pos[1] - pc[1]
            L = (dx * dx + dy * dy) ** 0.5 or 1.0
            back = max(half - 0.40, 0.0)
            tx, ty = pc[0] + dx / L * back, pc[1] + dy / L * back
            new = pcbnew.VECTOR2I(pcbnew.FromMM(round(tx, 3)), pcbnew.FromMM(round(ty, 3)))
            if idx == 0:
                t.SetStart(new)
            else:
                t.SetEnd(new)
            fixed += 1
            print("wydłużono %s -> %s.%s (przerwa %.3f mm)" % (net, best[2], best[3], best[0]))
            continue

        # 2) usunięcie resztki
        if mm(t.GetLength()) <= STUB_MAX:
            print("usunięto resztkę %s %.3f mm @(%.3f,%.3f)"
                  % (net, mm(t.GetLength()), pos[0], pos[1]))
            board.Remove(t)
            removed += 1
        else:
            print("ZOSTAWIONO %s %.3f mm @(%.3f,%.3f) — brak padu w zasięgu %.1f mm"
                  % (net, mm(t.GetLength()), pos[0], pos[1], SNAP_MAX))

    pcbnew.SaveBoard(pcb_path, board)
    print("gotowe: naprawiono %d, usunięto %d" % (fixed, removed))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("użycie: fix_dangling.py <plik.kicad_pcb> <raport_drc.txt>")
    main(sys.argv[1], sys.argv[2])
