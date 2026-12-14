# -*- coding: utf-8 -*-
"""Uruchamia kicad-cli DRC i wypisuje zwięzłe podsumowanie naruszeń."""
import json
import os
import subprocess
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = "/tmp/pcbwork/NIR_TIA_DRAFT.kicad_pcb"
KROOT = "/home/user/.cache/kroot"
OUT = "/tmp/drc.json"


def run():
    env = dict(os.environ)
    env["LD_LIBRARY_PATH"] = f"{KROOT}/usr/lib/x86_64-linux-gnu:{KROOT}/lib/x86_64-linux-gnu"
    env["XDG_CONFIG_HOME"] = "/home/user/.cache/xdg"
    r = subprocess.run(
        [f"{KROOT}/usr/bin/kicad-cli", "pcb", "drc", "--severity-all",
         "--format", "json", "-o", OUT, PCB],
        capture_output=True, text=True, env=env, timeout=900)
    return r


def main():
    verbose = "--all" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    r = run()
    if not os.path.exists(OUT):
        print("DRC nie utworzył raportu", r.stdout, r.stderr)
        return 1
    d = json.load(open(OUT))
    viol = d.get("violations", [])
    unconn = d.get("unconnected_items", [])
    groups = collections.Counter(v["type"] for v in viol)
    print(f"naruszenia: {len(viol)}   niepołączone: {len(unconn)}")
    for t, c in groups.most_common():
        print(f"  {c:4d}  {t}")
    if verbose or only:
        for v in viol:
            if only and v["type"] not in only:
                continue
            items = " | ".join(
                f"{i.get('description','')}@({i['pos']['x']:.2f},{i['pos']['y']:.2f})"
                for i in v["items"])
            print(f"- {v['type']}: {items}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
