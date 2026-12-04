#!/usr/bin/env python3
"""Wycina z main_centrala.cpp 3.58.30: krokKlapyStopnie/krokSyberkaStopnie, servo(), servoKrokAuto() oraz caly blok
regulatora zdarzeniowego (stale, stan, zdNachylenie, zdPoprawka, regulatorZdarzeniowy, JSON, Telegram) 1:1.
Uzycie: wytnij_regulator.py <main_centrala.cpp> <wyjscie.h>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
if not any(('const char* FIRMWARE_VERSION = "v3.58.%d";' % v) in t for v in (30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42)):
    sys.exit('brak FIRMWARE_VERSION = "v3.58.30"..."v3.58.41"')
kroki = t[t.index("static inline int krokKlapyStopnie("):t.index("byte temperatura_zadana_serwo = 0;")]
i = t.index("void servo() {")
j = t.index("String regulatorZdarzeniowyTelegram() {")
j = t.index("\n}\n", j) + 3
blok = t[i:j]
n_zlec = 4 if any(("FIRMWARE_VERSION = \"v3.58.%d\"" % v) in t for v in (30, 31, 32, 33)) else 8   # [3.58.34] +4 w regulatorPiKrok()
if blok.count("zlecServoRuch(") != n_zlec: sys.exit("servoKrokAuto()+regulatorPiKrok(): oczekiwano %d wywolan zlecServoRuch" % n_zlec)
if blok.count("void regulatorZdarzeniowy() {") != 1: sys.exit("brak regulatorZdarzeniowy()")
open(dst, "w", encoding="utf-8").write("// WYCINEK z main_centrala.cpp v3.58.30 - wygenerowany przez wytnij_regulator.py.\n" + kroki + "\n" + blok)
print("zapisano %s (%d linii)" % (dst, blok.count("\n") + kroki.count("\n")))
