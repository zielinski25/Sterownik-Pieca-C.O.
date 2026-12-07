# -*- coding: utf-8 -*-
import sys
src = "make_pdf.py"
s = open(src, encoding="utf-8").read()
n = 0

def rep(old, new, tag):
    global s, n
    if s.count(old) != 1:
        print("!!! %s : wystapien = %d" % (tag, s.count(old)))
        sys.exit(1)
    s = s.replace(old, new)
    n += 1
    print("OK: %s" % tag)

# ---- BPW34: akapit o stabilnosci - dopisac liczby dla 4,7 kOhm
rep('''    "Przy Rf = 1 kOhm (nasz nominal) kompensacja nie jest krytyczna: f3dB = sqrt(GBW/(2pi x Rf x Ci)) "
    "wychodzi powyzej GBW wzmacniacza, czyli pasmo ogranicza LMC6482, nie dioda.",
    "ALE przy Rf = 10 kOhm (zworka doboru) potrzebny jest Cf >= 27 pF, a nie 2,2 pF. Dlatego dajemy "
    "dwa miejsca: Cf = 2,2 pF (C0G) na stale i drugi rownolegly pad na 27-33 pF wlaczany zworka razem z Rf.",''',
'''    "Przy Rf = 4,7 kOhm (nowy nominal) Cf,min = sqrt(Cin/(2pi x Rf x GBW)) = 40 pF, a pasmo f-3dB = "
    "sqrt(GBW/(2pi x Rf x Cin)) = 852 kHz. To 852 kHz przy potrzebnych 128 SPS - zapas 6600x.",
    "Przy Rf = 1 kOhm wystarczy Cf = 0 pF (pasmo ogranicza wzmacniacz), przy 10 kOhm trzeba 27 pF, "
    "przy 22 kOhm 18 pF. Dlatego na plytce sa CZTERY pady Cf: 0 / 10 / 22 / 47 pF (C0G), wybor zworka.",''',
    "BPW34 stabilnosc - nowe Rf")

# ---- Ch4 naped: 300 mA z 5 V
rep('["Ch4", "LED 3W 3535", "1030-1050 nm", "120-130 mW", "60-120 st.", "65-300 mA", "referencja dluga"],',
    '["Ch4", "LED 3W 3535", "1030-1050 nm", "55 mW przy 300 mA", "60-120 st.", "300 mA", "referencja dluga"],',
    "Ch4 tabela kanalow")

rep('["Ch4", "LED 3W 3535 1040 nm", "700 mA", "130 mW (karta sklepu)"],',
    '["Ch4", "LED 3W 3535 1040 nm", "300 mA", "55 mW (karta sklepu, 300/700)"],',
    "Ch4 krok1 budzetu")

# ---- rozdz. 11: opis kluczy
rep('["IRLZ44N / IRL540N", "MOSFET logiczny, 100 V, Rds 0,05 Ohm", "klucz Ch4 - 700 mA ponad mozliwosci BC337"],',
    '["IRLZ44N / IRL540N", "MOSFET logiczny, 100 V, Rds 0,028 Ohm", "klucz Ch4 (300 mA) - 14 mW strat"],',
    "MOSFET Ch4")

rep('["BC337-40", "NPN, 800 mA, hFE 250-630", "klucz LED Ch1/Ch2 (impuls pradowy)"],',
    '["BC337-40", "NPN, 800 mA, hFE 100-630", "klucz LED Ch1/Ch2 - 5 V, Rc 36 Ohm, Rb 270 Ohm"],',
    "BC337 wiersz")

rep('["PR01-10R (10 Ohm, 1 W)", "1 W", "rezystor nastawczy napedu LED Ch1/Ch2"],',
    '["PR01-10R x4 (10 Ohm, 1 W)", "4 rownolegle = 2,5 Ohm", "rezystor napedu Ch4 (300 mA, 0,23 W)"],\n'
    '    ["PR01-36R x1 (36 Ohm, 1 W)", "1 W, 0,36 W pracy", "rezystor napedu Ch1/Ch2 (100 mA)"],\n'
    '    ["RLB0912 (koralik ferrytowy)", "-", "szeregowo z baza kluczy - tlumi dzwonienie"],',
    "rezystory napedu")

open(src, "w", encoding="utf-8").write(s)
print("--- %d blokow ---" % n)
