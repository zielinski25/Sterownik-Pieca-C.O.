# -*- coding: utf-8 -*-
"""
Buduje płytkę NIR-TIA: obrys 80x60, footprinty (biblioteka oficjalna KiCad 9 +
projektowa NIR_TIA), przypisanie sieci, reguły DRC.

Wyjście: /tmp/pcbwork/NIR_TIA_DRAFT.kicad_pcb  (roboczy)
Routing: route_pcb.py, strefy i DRC: finalize.py
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)                     # nir_tia_pcb/
WORK = os.environ.get("PCBWORK", "/tmp/pcbwork")
os.makedirs(WORK, exist_ok=True)
PCB = os.path.join(WORK, "NIR_TIA_DRAFT.kicad_pcb")
FPLIB = os.environ.get("KICAD_FOOTPRINT_LIB", "/tmp/fplib")
PROJLIB = os.path.join(PROJ, "NIR_TIA.pretty")

# --- reguły ze zlecenia -----------------------------------------------------
MIN_TRACK = 0.15   # uniwersalny X1: freerouting schodzi do 0,15 mm na VCC5
MIN_CLEAR = 0.2
MIN_DRILL = 0.3
MIN_ANNULAR = 0.12
VIA_DIA = 0.6
VIA_DRILL = 0.3
EDGE_CLEAR = 0.5


def mm(v):
    return pcbnew.FromMM(v)


def mmv(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


# ---------------------------------------------------------------------------
# biblioteka projektowa: ESP32-WROOM-32 z realnym obrysem mechanicznym
# ---------------------------------------------------------------------------
def make_project_lib():
    """Biblioteczny footprint ESP32-WROOM-32 ma courtyard 48x41 mm oraz strefę
    zakazu miedzi tej samej wielkości (obszar anteny). Na płytce 80x60 to
    uniemożliwia rozmieszczenie, a przy antenie wystającej poza krawędź płytki
    strefa zakazu nie jest potrzebna na laminacie. Tworzymy kopię z realnym
    obrysem 18 x 25.5 mm i bez przesadnej strefy zakazu."""
    import sexpr
    os.makedirs(PROJLIB, exist_ok=True)
    dst = os.path.join(PROJLIB, "ESP32-WROOM-32.kicad_mod")
    src = os.path.join(FPLIB, "RF_Module.pretty", "ESP32-WROOM-32.kicad_mod")
    tree = sexpr.parse(open(src, encoding="utf-8").read())

    keep = [tree[0]]
    for child in tree[1:]:
        if not isinstance(child, list):
            keep.append(child)
            continue
        head = child[0] if child else ""
        if head == "zone":
            continue                      # strefa zakazu anteny (48x41)
        if sexpr.has_atom(child, "F.CrtYd"):
            continue
        if head in ("fp_line", "fp_arc", "fp_poly", "fp_circle", "fp_text") \
                and sexpr.has_atom(child, "F.SilkS"):
            # rysunek anteny (ponad obrysem 25.5 mm) — antena wystaje poza
            # krawędź płytki, więc ten fragment nadruku nie ma sensu
            continue                      # przesadny courtyard biblioteczny
        keep.append(child)
    keep.insert(2, ["fp_rect", ["start", "-9", "-12.75"],
                    ["end", "9", "12.75"],
                    ["stroke", ["width", "0.05"], ["type", "solid"]],
                    ["fill", "none"], ["layer", '"F.CrtYd"']])
    open(dst, "w", encoding="utf-8").write(sexpr.dump(keep) + "\n")
    print("zapisano", dst)


def write_fp_lib_table():
    tbl = os.path.join(WORK, "fp-lib-table")
    libs = ["Resistor_SMD", "Capacitor_SMD", "Package_SO", "OptoDevice",
            "Relay_THT", "Connector_PinHeader_2.54mm", "LED_THT",
            "RF_Module", "Button_Switch_THT", "MountingHole"]
    lines = ["(fp_lib_table", "\t(version 7)"]
    for lib in libs:
        lines.append(
            '\t(lib (name "%s")(type "KiCad")'
            '(uri "${KICAD9_FOOTPRINT_DIR}/%s.pretty")(options "")(descr ""))'
            % (lib, lib))
    lines.append('\t(lib (name "NIR_TIA")(type "KiCad")'
                 '(uri "%s")(options "")(descr "projektowe"))' % PROJLIB)
    lines.append(")")
    with open(tbl, "w") as f:
        f.write("\n".join(lines) + "\n")


# ---------------------------------------------------------------------------
def setup_board():
    b = pcbnew.CreateEmptyBoard()
    b.SetCopperLayerCount(2)
    ds = b.GetDesignSettings()
    ds.m_MinClearance = mm(MIN_CLEAR)
    ds.m_TrackMinWidth = mm(MIN_TRACK)
    ds.m_ViasMinSize = mm(VIA_DIA)
    ds.m_MinThroughDrill = mm(MIN_DRILL)
    ds.m_ViasMinAnnularWidth = mm(MIN_ANNULAR)
    ds.m_HoleClearance = mm(0.25)
    ds.m_HoleToHoleMin = mm(0.25)
    ds.m_CopperEdgeClearance = mm(EDGE_CLEAR)
    ds.m_SilkClearance = mm(0.0)
    ds.m_MinTextHeight = mm(0.8)
    ds.m_MinTextWidth = mm(0.8)
    ds.m_MinTextThickness = mm(0.08)

    nc = b.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(MIN_CLEAR))
    nc.SetTrackWidth(mm(0.20))
    nc.SetViaDiameter(mm(VIA_DIA))
    nc.SetViaDrill(mm(VIA_DRILL))
    return b


def add_edge_cuts(b):
    x0, y0 = design.BOARD_X0, design.BOARD_Y0
    x1, y1 = x0 + design.BOARD_W, y0 + design.BOARD_H
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(mmv(*pts[i]))
        s.SetEnd(mmv(*pts[(i + 1) % 4]))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        b.Add(s)


_mh = 3.4
MOUNT_HOLES = [("MH1", design.BOARD_X0 + _mh, design.BOARD_Y0 + _mh),
               ("MH2", design.BOARD_X0 + design.BOARD_W - _mh, design.BOARD_Y0 + _mh),
               ("MH3", design.BOARD_X0 + _mh, design.BOARD_Y0 + design.BOARD_H - _mh),
               ("MH4", design.BOARD_X0 + design.BOARD_W - _mh, design.BOARD_Y0 + design.BOARD_H - _mh)]


def add_mounting_holes(b):
    for ref, x, y in MOUNT_HOLES:
        fp = pcbnew.FootprintLoad(os.path.join(FPLIB, "MountingHole.pretty"),
                                  "MountingHole_3.2mm_M3")
        fp.SetPosition(mmv(x, y))
        fp.SetReference(ref)
        fp.SetValue("MountingHole")
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        b.Add(fp)


_FPCACHE = {}


def load_footprint(ref, spec):
    """Footprinty ładujemy raz i klonujemy — wielokrotne FootprintLoad()
    w jednym procesie powoduje dławienie pamięci i zawieszenie KiCad 9."""
    key = spec
    if key not in _FPCACHE:
        if spec.startswith("NIR_TIA:"):
            fp = pcbnew.FootprintLoad(PROJLIB, spec.split(":", 1)[1])
        else:
            lib, name = spec.split(":")
            fp = pcbnew.FootprintLoad(os.path.join(FPLIB, lib + ".pretty"), name)
        if fp is None:
            raise RuntimeError(f"brak footprintu {spec}")
        _FPCACHE[key] = fp
        return fp
    return _FPCACHE[key].Duplicate()


def place_components(b):
    for ref, val, spec, desc in design.COMPONENTS:
        fp = load_footprint(ref, spec)
        x, y, rot = design.PLACEMENT[ref]
        fp.SetPosition(mmv(x, y))
        fp.SetOrientationDegrees(rot)
        fp.SetReference(ref)
        fp.SetValue(val)
        # RefDes na warstwie F.Fab (jak w praktyce produkcyjnej), wartość ukryta
        fp.Reference().SetLayer(pcbnew.F_Fab)
        fp.Reference().SetTextSize(mmv(1.0, 1.0))
        fp.Reference().SetTextThickness(mm(0.15))
        fp.Reference().SetPosition(mmv(x, y + 3.0))
        fp.Value().SetVisible(False)
        b.Add(fp)


def assign_nets(b):
    netinfo = {}
    for name in design.NETS:
        ni = pcbnew.NETINFO_ITEM(b, name)
        b.Add(ni)
        netinfo[name] = ni

    assign = {}
    for name, pins in design.NETS.items():
        for p in pins:
            assign[p] = name

    missing = []
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        if ref.startswith("MH"):
            continue
        for pad in fp.Pads():
            d = pad.GetDrillSize()
            if 0 < d.x < mm(MIN_DRILL):
                pad.SetDrillSize(pcbnew.VECTOR2I(mm(MIN_DRILL), mm(MIN_DRILL)))
            key = f"{ref}.{pad.GetNumber()}"
            if key in assign:
                pad.SetNet(netinfo[assign[key]])
            elif key in design.NC_PINS:
                pass
            else:
                missing.append(key)
    return netinfo, missing


def main():
    make_project_lib()
    write_fp_lib_table()
    b = setup_board()
    add_edge_cuts(b)
    place_components(b)
    add_mounting_holes(b)
    netinfo, missing = assign_nets(b)

    if missing:
        print("PINY BEZ SIECI:")
        for m in sorted(set(missing)):
            print("   ", m)

    pcbnew.SaveBoard(PCB, b)
    print(f"footprintów: {len(b.GetFootprints())} (w tym 4 otwory montażowe)")
    print(f"sieci: {len(netinfo)}")
    print(f"zapisano: {PCB}")


if __name__ == "__main__":
    main()
