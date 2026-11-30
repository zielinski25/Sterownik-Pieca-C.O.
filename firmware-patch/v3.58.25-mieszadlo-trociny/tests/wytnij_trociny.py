#!/usr/bin/env python3
"""Wycina z main_centrala.cpp 3.58.25 blok MIESZADLO-TROCINY-PRACA (prog, histereza, funkcja czysta).
Uzycie: wytnij_trociny.py <main_centrala.cpp> <wyjscie.h>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
if 'const char* FIRMWARE_VERSION = "v3.58.25";' not in t:
    sys.exit('brak FIRMWARE_VERSION = "v3.58.25"')
p, k = "// --- MIESZADLO-TROCINY-PRACA-POCZATEK ---", "// --- MIESZADLO-TROCINY-PRACA-KONIEC ---\n"
if t.count(p) != 1 or t.count(k) != 1:
    sys.exit("blok MIESZADLO-TROCINY-PRACA nie wystepuje dokladnie raz")
blok = t[t.index(p):t.index(k) + len(k)]
open(dst, "w", encoding="utf-8").write("// WYCINEK z main_centrala.cpp v3.58.25 - wygenerowany przez wytnij_trociny.py.\n" + blok)
print("zapisano %s (%d linii)" % (dst, blok.count("\n")))
