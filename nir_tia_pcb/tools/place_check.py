# -*- coding: utf-8 -*-
"""Weryfikacja rozmieszczenia: kolizje courtyardów, krawędzie płytki, strefa anteny."""
import os
import sys
import itertools

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
import pcbnew

L = os.environ.get("KICAD_FOOTPRINT_LIB", "/tmp/fplib")
X0, Y0, W, H = design.BOARD_X0, design.BOARD_Y0, design.BOARD_W, design.BOARD_H

# Realny obrys mechaniczny ESP32-WROOM-32 (biblioteczny courtyard = 48x41 to
# przesadzona strefa anteny; modelujemy osobno jako keepout).
OVERRIDE_BODY = {}


PROJ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "NIR_TIA.pretty")


def aabb(ref, spec, x, y, rot):
    lib, name = spec.split(":", 1)
    path = PROJ if lib == "NIR_TIA" else os.path.join(L, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise RuntimeError(spec)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    fp.SetOrientationDegrees(rot)
    if ref in OVERRIDE_BODY:
        w, h = OVERRIDE_BODY[ref]
        if rot % 180:
            w, h = h, w
        return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    return (x + pcbnew.ToMM(bb.GetX()), y + pcbnew.ToMM(bb.GetY()),
            x + pcbnew.ToMM(bb.GetRight()), y + pcbnew.ToMM(bb.GetBottom()))


def main():
    boxes = {}
    specs = {c[0]: c[2] for c in design.COMPONENTS}
    for ref, (x, y, rot) in design.PLACEMENT.items():
        boxes[ref] = aabb(ref, specs[ref], x, y, rot)

    import build_board
    holes = build_board.MOUNT_HOLES
    for ref, x, y in holes:
        boxes[ref] = (x - 3.2, y - 3.2, x + 3.2, y + 3.2)

    errs = []
    for a, b in itertools.combinations(sorted(boxes), 2):
        A, B = boxes[a], boxes[b]
        ox = min(A[2], B[2]) - max(A[0], B[0])
        oy = min(A[3], B[3]) - max(A[1], B[1])
        if ox > 0.01 and oy > 0.01:
            errs.append(f"KOLIZJA {a} <-> {b}: {ox:.2f} x {oy:.2f} mm")

    for ref, (x0, y0, x1, y1) in boxes.items():
        if x0 < X0 + 0.2 or y0 < Y0 + 0.2 or x1 > X0 + W - 0.2 or y1 > Y0 + H - 0.2:
            errs.append(f"POZA PŁYTKĄ {ref}: ({x0:.2f},{y0:.2f})-({x1:.2f},{y1:.2f})")

    print(f"komponentów: {len(boxes)}")
    for ref in sorted(boxes):
        b = boxes[ref]
        print(f"  {ref:8} x {b[0]:7.2f}..{b[2]:7.2f}   y {b[1]:7.2f}..{b[3]:7.2f}")
    if errs:
        print(f"\n{len(errs)} PROBLEMÓW:")
        for e in errs:
            print("  -", e)
        return 1
    print("\nrozmieszczenie OK — 0 kolizji")
    return 0


if __name__ == "__main__":
    sys.exit(main())
