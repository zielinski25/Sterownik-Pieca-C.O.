#!/usr/bin/env python3
"""Wycina z main_centrala.cpp 3.58.29 funkcje servo() (AUTO) oraz krokKlapyStopnie()/krokSyberkaStopnie() 1:1.
Uzycie: wytnij_servo.py <main_centrala.cpp> <wyjscie.h>"""
import sys, re
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
if 'const char* FIRMWARE_VERSION = "v3.58.29";' not in t:
    sys.exit('brak FIRMWARE_VERSION = "v3.58.29"')
def funkcja(naglowek):
    i = t.index(naglowek)
    j = t.index("\n}\n", i) + 3
    return t[i:j]
servo = funkcja("void servo() {")
kroki = t[t.index("static inline int krokKlapyStopnie("):t.index("byte temperatura_zadana_serwo = 0;")]
if servo.count("zlecServoRuch(") != 4: sys.exit("servo(): oczekiwano 4 wywolan zlecServoRuch")
open(dst, "w", encoding="utf-8").write("// WYCINEK z main_centrala.cpp v3.58.29 - wygenerowany przez wytnij_servo.py.\n" + kroki + "\n" + servo)
print("zapisano %s (servo %d linii, kroki %d linii)" % (dst, servo.count("\n"), kroki.count("\n")))
