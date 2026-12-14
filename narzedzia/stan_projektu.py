#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KARTA STANU PROJEKTU — jedno polecenie, jeden odcisk palca.

Problem, który to rozwiązuje:
  Przez kilka dni obie strony spierały się o LICZBY (54/68, 38/45/46, 138/140/141),
  a nie o elektronikę. Każda runda to nowe bundle, nowe md5, nowe tabele —
  i każda strona liczyła co innego, bo liczyła z innego pliku albo inną metodą.

Rozwiązanie:
  Odcisk palca (fingerprint) całego stanu projektu. Obie strony uruchamiają
  TO SAMO polecenie na SWOIM pliku. Jeśli odciski są równe — nie ma o czym
  dyskutować, stany są identyczne. Jeśli różne — jest JEDNA liczba do porównania,
  nie dwadzieścia.

Użycie:
    python3 narzedzia/stan_projektu.py <katalog_z_design.py>

Przykład:
    python3 narzedzia/stan_projektu.py nir_tia_pcb/tools
"""

import hashlib
import importlib.util
import os
import sys

# Cztery pliki, których zmiana wymaga JAWNEGO ogłoszenia.
# Wszystko inne może się zmieniać bez dyskusji.
ZAMROZONE = [
    ("design.py", "źródło BOM i netlisty"),
    ("make_driver_proposal.py", "generator PDF"),
    ("../NIR_TIA_DRAFT_30PIN.kicad_pcb", "płytka"),
    ("../reports/STEROWNIK_LASERA_propozycja.pdf", "PDF propozycji"),
]


def md5(path):
    h = hashlib.md5()
    try:
        with open(path, "rb") as f:
            for blok in iter(lambda: f.read(65536), b""):
                h.update(blok)
        return h.hexdigest()
    except FileNotFoundError:
        return "BRAK-PLIKU"


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    katalog = sys.argv[1]
    design_path = os.path.join(katalog, "design.py")
    if not os.path.exists(design_path):
        print(f"Nie ma pliku: {design_path}")
        return 2

    spec = importlib.util.spec_from_file_location("design", design_path)
    try:
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
    except Exception as e:
        print(f"Import design.py NIEUDANY: {type(e).__name__}: {e}")
        return 3

    liczby = {
        "COMPONENTS": len(m.COMPONENTS),
        "PLACEMENT": len(m.PLACEMENT),
        "NETS": len(m.NETS),
        "NC_PINS": len(m.NC_PINS),
    }

    zamrozone = {}
    for nazwa, opis in ZAMROZONE:
        sciezka = os.path.normpath(os.path.join(katalog, nazwa))
        zamrozone[nazwa] = md5(sciezka)

    # Odcisk palca: liczby + md5 czterech zamrożonych plików.
    # Nic więcej — bo wszystko inne jest tekstem, a tekst się nie lutuje.
    material = "|".join(f"{k}={v}" for k, v in sorted(liczby.items()))
    material += "|" + "|".join(f"{k}={v}" for k, v in sorted(zamrozone.items()))
    odcisk = hashlib.sha256(material.encode()).hexdigest()

    print("=" * 62)
    print("  KARTA STANU PROJEKTU")
    print("=" * 62)
    print()
    print("  LICZBY (z importu design.py — nie z dokumentu, nie z pamięci)")
    for k, v in liczby.items():
        print(f"    {k:12s} {v}")
    print()
    print("  CZTERY ZAMROŻONE PLIKI (zmiana wymaga ogłoszenia)")
    for nazwa, opis in ZAMROZONE:
        print(f"    {zamrozone[nazwa]}  {nazwa}")
        print(f"    {'':34s}{opis}")
    print()
    print("  ODCISK PALCA STANU")
    print(f"    {odcisk}")
    print()
    print("  Jak używać: druga strona uruchamia to samo polecenie u siebie.")
    print("  Odcisk równy = stan identyczny = nie ma o czym dyskutować.")
    print("  Odcisk różny = różnica jest w liczbach albo w czterech plikach.")
    print("=" * 62)

    # Zapis do pliku — żeby obie strony miały ten sam artefakt w repo.
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports", "KARTA_STANU.txt")
    out = os.path.normpath(out)
    try:
        with open(out, "w", encoding="utf-8") as f:
            f.write(f"ODCISK {odcisk}\n")
            for k, v in liczby.items():
                f.write(f"{k} {v}\n")
            for k, v in zamrozone.items():
                f.write(f"MD5 {k} {v}\n")
        print(f"\n  zapisano: {out}")
    except Exception as e:
        print(f"\n  (nie zapisano karty: {e})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
