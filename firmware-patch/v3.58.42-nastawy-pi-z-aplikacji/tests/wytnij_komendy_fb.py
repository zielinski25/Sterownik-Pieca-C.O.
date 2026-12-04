#!/usr/bin/env python3
"""[3.58.38] Wycina 1:1 z main_centrala.cpp cala funkcje checkFirebaseCommands() (od 'void checkFirebaseCommands() {'
do pierwszego '}' w kolumnie 0) oraz linie straznikow z wczytajUstawienia() (trybRegSerw / wyprzedzenieServo).
Uzycie: wytnij_komendy_fb.py <main_centrala.cpp> <wyjscie.h>. Atrapy Firebase/WiFi/logow dostarcza test_komendy_fb.cpp."""
import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
if not any(("static const char* FIRMWARE_VERSION = \"v3.58.%d\";" % v) in t for v in (38, 39, 40, 41, 42)):
    sys.exit('brak FIRMWARE_VERSION = "v3.58.38".."v3.58.40"')
i = t.index("void checkFirebaseCommands() {")
j = t.index("\n}\n", i) + 3
fn = t[i:j]
# straznik trybu regulatora po restarcie — ta sama linia co w pliku
k = t.index("  if (trybRegSerw > 2) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;")
straz = t[k:t.index("\n", k)]
k2 = t.index("  if (wyprzedzenieServo > WYPRZEDZENIE_SERVO_MAX) wyprzedzenieServo = WYPRZEDZENIE_SERVO_DOMYSLNE;")
straz2 = t[k2:t.index("\n", k2)]
out = ("// WYCINEK z main_centrala.cpp v3.58.38 - wygenerowany przez wytnij_komendy_fb.py.\n"
       + fn + "\n"
       + "static void straznikiPoRestarcie() {\n" + straz + "\n" + straz2 + "\n}\n")
open(dst, "w", encoding="utf-8").write(out)
print("OK: checkFirebaseCommands() %d B (%d linii) + strazniki wczytajUstawienia -> %s" % (len(fn), fn.count("\n"), dst))
