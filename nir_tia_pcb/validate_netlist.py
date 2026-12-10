#!/usr/bin/env python3
"""Validate safety-critical electrical topology in the checked-in source netlist."""
from __future__ import annotations

import re
from pathlib import Path

NETLIST = Path(__file__).resolve().parents[1] / "dokumentacja/netlist_TIA.kicad_net"
text = NETLIST.read_text(encoding="utf-8")


def net_blocks(source: str):
    """Return (net name, contents) for top-level net blocks, respecting strings."""
    marker = re.compile(r'\(net\s+\(code\s+\d+\)\s+\(name\s+"((?:\\.|[^"\\])*)"\)')
    for match in marker.finditer(source):
        start = match.start()
        depth = 0
        quoted = escaped = comment = False
        for end in range(start, len(source)):
            char = source[end]
            if comment:
                if char == "\n":
                    comment = False
            elif quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == ";":
                comment = True
            elif char == '"':
                quoted = True
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    yield match.group(1), source[start:end + 1]
                    break
        else:
            raise ValueError(f"Niezamknięty blok sieci przy pozycji {start}")


assignments: dict[tuple[str, str], set[str]] = {}
for name, block in net_blocks(text):
    for ref, pin in re.findall(r'\(node\s+\(ref\s+([^ )]+)\)\s+\(pin\s+([^ )]+)\)\)', block):
        assignments.setdefault((ref, pin), set()).add(name)

errors: list[str] = []
for (ref, pin), nets in assignments.items():
    if len(nets) != 1:
        errors.append(f"{ref}.{pin}: przypisano do wielu sieci: {sorted(nets)}")

# No resistor may be bypassed by assigning both terminals to one net.
resistors = sorted({ref for ref, _ in assignments if ref.startswith("R")})
for ref in resistors:
    first, second = assignments.get((ref, "1")), assignments.get((ref, "2"))
    if first is None or second is None:
        errors.append(f"{ref}: brak przypisania jednego z padów 1/2")
    elif first == second:
        errors.append(f"{ref}: pady 1 i 2 są zwarte w netliście ({next(iter(first))})")

required = {
    ("S1", "1"): "INTERLOCK_LOOP",
    ("S4", "1"): "LID_SW",
    ("X1", "11"): "LID_SW",
    ("R_LID", "1"): "VDD3V3",
    ("R_LID", "2"): "LID_SW",
    ("X6", "2"): "INTERLOCK_LOOP",
    ("R11", "2"): "VDD3V3",
    ("R12", "2"): "VDD3V3",
}
for node, expected in required.items():
    actual = assignments.get(node, set())
    if actual != {expected}:
        errors.append(f"{node[0]}.{node[1]}: oczekiwano {expected}, jest {sorted(actual)}")

if errors:
    raise SystemExit("Błędy topologii netlisty:\n- " + "\n- ".join(errors))

print(f"Netlista OK: {len(assignments)} przypisań padów; rezystory bez zwartych końców; S1/S4 oraz pull-upy sprawdzone.")
