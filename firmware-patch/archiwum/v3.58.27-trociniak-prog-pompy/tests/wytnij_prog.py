#!/usr/bin/env python3
"""Wycina z main_centrala.cpp 3.58.27 blok TROCINIAK-PROG (parametr, zakresy, histereza, funkcja czysta).
Uzycie: wytnij_prog.py <main_centrala.cpp> <wyjscie.h>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
if 'const char* FIRMWARE_VERSION = "v3.58.27";' not in t:
    sys.exit('brak FIRMWARE_VERSION = "v3.58.27"')
p, k = "// --- TROCINIAK-PROG-POCZATEK ---", "// --- TROCINIAK-PROG-KONIEC ---\n"
if t.count(p) != 1 or t.count(k) != 1:
    sys.exit("blok TROCINIAK-PROG nie wystepuje dokladnie raz")
blok = t[t.index(p):t.index(k) + len(k)]
open(dst, "w", encoding="utf-8").write("// WYCINEK z main_centrala.cpp v3.58.27 - wygenerowany przez wytnij_prog.py.\ntypedef unsigned char byte;\n" + blok)
print("zapisano %s (%d linii)" % (dst, blok.count("\n")))
