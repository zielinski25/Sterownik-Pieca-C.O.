# -*- coding: utf-8 -*-
"""Generuje naprawioną netlistę KiCad: dokumentacja/netlist_TIA.kicad_net"""
import os
import sys
import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "..", "dokumentacja", "netlist_TIA.kicad_net")


def emit():
    L = []
    L.append("(export (version D)")
    L.append('  (design')
    L.append('    (source "NIR_TIA.kicad_sch")')
    L.append(f'    (date "{datetime.date.today().isoformat()}")')
    L.append('    (tool "kicad" 6.0)')
    L.append("  )")
    L.append("  (components")
    for ref, val, fp, desc in design.COMPONENTS:
        L.append(f'    (comp (ref "{ref}")')
        L.append(f'      (value "{val}")')
        L.append(f'      (footprint "{fp}")')
        L.append(f'      (description "{desc}")')
        L.append("    )")
    L.append("  )")
    L.append("  (nets")
    # net 0 — piny celowo niepodłączone
    L.append('    (net (code "0") (name "")')
    for pin in sorted(design.NC_PINS):
        r, n = pin.split(".")
        L.append(f'      (node (ref "{r}") (pin "{n}"))')
    L.append("    )")
    for code, (name, pins) in enumerate(design.NETS.items(), start=1):
        L.append(f'    (net (code "{code}") (name "{name}")')
        for pin in pins:
            r, n = pin.split(".")
            L.append(f'      (node (ref "{r}") (pin "{n}"))')
        L.append("    )")
    L.append("  )")
    L.append(")")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    errs = design.validate()
    if errs:
        print("MODEL NIESPÓJNY:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(emit())
    print(f"zapisano {os.path.normpath(OUT)}")
    print(f"komponentów={len(design.COMPONENTS)} sieci={len(design.NETS)} "
          f"węzłów={sum(len(v) for v in design.NETS.values())}")
