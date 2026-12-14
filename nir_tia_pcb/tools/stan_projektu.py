#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Odcisk palca stanu projektu — jedna liczba zamiast dwudziestu.

Data (4 liczby + 4 md5) jest ta sama u obu stron; odcisk zależy od KANONICZNEJ
POSTACI TEKSTU, dlatego ten tekst jest wypisywany w całości — bez niego odcisk
nie jest porównywalny między narzędziami (patrz raport, sekcja o 1.9).

Użycie:
  python3 stan_projektu.py <katalog_z_design.py> [--commit <sha>]

  --commit <sha>  md5 czterech plików liczone z commita (git archive | tar -xO),
                  nie z dysku — jedyna metoda odporna na nieaktualny checkout.
"""
import hashlib, importlib.util, os, subprocess, sys

FROZEN = [
    ("design.py", "nir_tia_pcb/tools/design.py"),
    ("make_driver_proposal.py", "nir_tia_pcb/tools/make_driver_proposal.py"),
    ("kicad_pcb", "nir_tia_pcb/NIR_TIA_DRAFT_30PIN.kicad_pcb"),
    ("PDF", "nir_tia_pcb/reports/STEROWNIK_LASERA_propozycja.pdf"),
]


def md5_disk(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_git(commit, path):
    """md5 treści pliku z commita — przez tar -xO, żeby pominąć nagłówki archiwum."""
    a = subprocess.run(["git", "archive", commit, path], capture_output=True)
    if a.returncode != 0:
        return "BRAK"
    t = subprocess.run(["tar", "-xO"], input=a.stdout, capture_output=True)
    if t.returncode != 0:
        return "BRAK"
    return hashlib.md5(t.stdout).hexdigest()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    tools_dir = sys.argv[1]
    commit = None
    if "--commit" in sys.argv:
        commit = sys.argv[sys.argv.index("--commit") + 1]

    design_path = os.path.join(tools_dir, "design.py")
    spec = importlib.util.spec_from_file_location("design", design_path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    counts = [
        ("COMPONENTS", len(m.COMPONENTS)),
        ("PLACEMENT", len(m.PLACEMENT)),
        ("NETS", len(m.NETS)),
        ("NC_PINS", len(m.NC_PINS)),
    ]
    md5s = []
    for label, rel in FROZEN:
        if commit:
            md5s.append((md5_git(commit, rel), label))
        else:
            md5s.append((md5_disk(rel) if os.path.exists(rel) else "BRAK", label))

    canon = "\n".join("%s %d" % kv for kv in counts) + "\n" + \
            "\n".join("%s  %s" % mv for mv in md5s) + "\n"
    fp = hashlib.sha256(canon.encode("utf-8")).hexdigest()

    print("· ".join("%s %d" % kv for kv in counts))
    for h, label in md5s:
        print("%s  %s" % (h, label))
    print("--- kanoniczna postac tekstu (to jest haszowane, sha256) ---")
    print(canon, end="")
    print("--- ODCISK PALCA STANU ---")
    print(fp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
