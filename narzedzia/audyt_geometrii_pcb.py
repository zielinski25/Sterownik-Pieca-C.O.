#!/usr/bin/env python3
"""Read-only geometry audit of a KiCad board's footprint courtyards.

Uses the repository's small KiCad S-expression reader; it does not invoke
pcbnew and never changes the input board.
"""
from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "nir_tia_pcb" / "tools"))
from sexpr import parse  # noqa: E402


def atom(value):
    if isinstance(value, tuple) and len(value) == 2 and value[0] == "str":
        return value[1]
    return value


def children(node, name):
    return [item for item in node if isinstance(item, list) and item and atom(item[0]) == name]


def child(node, name):
    return next(iter(children(node, name)), None)


def property_value(footprint, name):
    for item in children(footprint, "property"):
        if len(item) > 2 and atom(item[1]) == name:
            return atom(item[2])
    return None


def xy_at(node):
    item = child(node, "at")
    return float(atom(item[1])), float(atom(item[2])), float(atom(item[3])) if len(item) > 3 else 0.0


def transform(x, y, origin):
    angle = math.radians(origin[2])
    return (origin[0] + x * math.cos(angle) - y * math.sin(angle),
            origin[1] + x * math.sin(angle) + y * math.cos(angle))


def layer_of(node):
    item = child(node, "layer")
    return atom(item[1]) if item else None


def stroke_width(node):
    stroke = child(node, "stroke")
    width = child(stroke, "width") if stroke else None
    return float(atom(width[1])) if width else 0.0


def union(boxes):
    return (min(box[0] for box in boxes), min(box[1] for box in boxes),
            max(box[2] for box in boxes), max(box[3] for box in boxes))


def courtyard_boxes(footprint):
    origin = xy_at(footprint)
    raw, with_stroke = [], []
    unsupported = []
    for graphic in footprint[1:]:
        if not isinstance(graphic, list) or not graphic or layer_of(graphic) != "F.CrtYd":
            continue
        kind = atom(graphic[0])
        width = stroke_width(graphic)
        if kind in ("fp_line", "fp_rect"):
            start, end = child(graphic, "start"), child(graphic, "end")
            points = [transform(float(atom(start[1])), float(atom(start[2])), origin),
                      transform(float(atom(end[1])), float(atom(end[2])), origin)]
            box = (min(point[0] for point in points), min(point[1] for point in points),
                   max(point[0] for point in points), max(point[1] for point in points))
        elif kind == "fp_circle":
            center, end = child(graphic, "center"), child(graphic, "end")
            cx, cy = transform(float(atom(center[1])), float(atom(center[2])), origin)
            ex, ey = transform(float(atom(end[1])), float(atom(end[2])), origin)
            radius = math.hypot(ex - cx, ey - cy)
            box = (cx - radius, cy - radius, cx + radius, cy + radius)
        else:
            unsupported.append(kind)
            continue
        raw.append(box)
        with_stroke.append((box[0] - width / 2, box[1] - width / 2,
                            box[2] + width / 2, box[3] + width / 2))
    if unsupported:
        raise ValueError(f"Unsupported F.CrtYd primitives: {sorted(set(unsupported))}")
    if not raw:
        return None, None
    return union(raw), union(with_stroke)


def fmt(box):
    return tuple(round(value, 5) for value in box)


def main(path):
    raw_bytes = Path(path).read_bytes()
    board = parse(raw_bytes.decode("utf-8"))
    footprints = children(board, "footprint")
    by_ref = {property_value(footprint, "Reference"): footprint for footprint in footprints}
    raw, stroked = {}, {}
    for ref, footprint in by_ref.items():
        plain, with_stroke = courtyard_boxes(footprint)
        if plain is not None:
            raw[ref], stroked[ref] = plain, with_stroke

    print("input_md5", hashlib.md5(raw_bytes).hexdigest())
    print("footprints", len(footprints), "F.CrtYd", len(raw),
          "missing", sorted(set(by_ref) - set(raw)))
    for ref in ("D2", "MH1", "R13", "S1"):
        print(ref, "raw", fmt(raw[ref]), "stroke", fmt(stroked[ref]))
    print("R13-S1_gap_raw", round(raw["S1"][1] - raw["R13"][3], 5),
          "with_stroke", round(stroked["S1"][1] - stroked["R13"][3], 5))
    raw_overlap = max(0.0, min(raw["D2"][3], raw["MH1"][3]) - max(raw["D2"][1], raw["MH1"][1]))
    stroke_overlap = max(0.0, min(stroked["D2"][3], stroked["MH1"][3]) - max(stroked["D2"][1], stroked["MH1"][1]))
    print("D2-MH1_courtyard_y_overlap_raw", round(raw_overlap, 5),
          "with_stroke", round(stroke_overlap, 5))

    edge_points = []
    for graphic in children(board, "gr_line"):
        if layer_of(graphic) == "Edge.Cuts":
            for name in ("start", "end"):
                point = child(graphic, name)
                edge_points.append((float(atom(point[1])), float(atom(point[2]))))
    edge_box = (min(point[0] for point in edge_points), min(point[1] for point in edge_points),
                max(point[0] for point in edge_points), max(point[1] for point in edge_points))
    print("Edge.Cuts_bbox", fmt(edge_box))

    d2, mh1 = by_ref["D2"], by_ref["MH1"]
    pad = next(item for item in children(d2, "pad") if atom(item[1]) == "1")
    pad_at, size = child(pad, "at"), child(pad, "size")
    pad_center = transform(float(atom(pad_at[1])), float(atom(pad_at[2])), xy_at(d2))
    pad_x, pad_y = float(atom(size[1])), float(atom(size[2]))
    ratio = float(atom(child(pad, "roundrect_rratio")[1]))
    corner_radius = min(pad_x, pad_y) * ratio

    hole = next(item for item in children(mh1, "pad") if child(item, "drill"))
    hole_at, drill_node = child(hole, "at"), child(hole, "drill")
    hole_center = transform(float(atom(hole_at[1])), float(atom(hole_at[2])), xy_at(mh1))
    drill = float(atom(drill_node[1]))
    dx, dy = hole_center[0] - pad_center[0], hole_center[1] - pad_center[1]
    center_distance = math.hypot(dx, dy)
    inner_x, inner_y = pad_x / 2 - corner_radius, pad_y / 2 - corner_radius
    to_pad_boundary = math.hypot(max(abs(dx) - inner_x, 0.0),
                                 max(abs(dy) - inner_y, 0.0)) - corner_radius
    edge_clearance = to_pad_boundary - drill / 2
    print("D2_pad1_world", fmt(pad_center), "size", (pad_x, pad_y),
          "rratio", ratio, "corner_r", round(corner_radius, 5))
    print("MH1_hole_world", fmt(hole_center), "drill", drill,
          "delta", (round(dx, 5), round(dy, 5)),
          "center_dist", round(center_distance, 5),
          "roundrect_edge_clearance", round(edge_clearance, 5))
    outside = max(0.0, edge_box[0] - stroked["MH1"][0])
    print("MH1_courtyard_xmin", round(stroked["MH1"][0], 5),
          "board_xmin", edge_box[0], "outside", round(outside, 5))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {Path(sys.argv[0]).name} BOARD.kicad_pcb")
    main(sys.argv[1])
