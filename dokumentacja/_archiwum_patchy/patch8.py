# -*- coding: utf-8 -*-
import sys
src="symulacja_czujnik.py"; s=open(src,encoding="utf-8").read(); n=0
def rep(old,new,tag):
    global s,n
    if s.count(old)!=1: print("!!! %s : %d"%(tag,s.count(old))); sys.exit(1)
    s=s.replace(old,new); n+=1; print("OK: %s"%tag)

rep('''ETA = 0.05    # zbior: soczewka fi25 w odl. ~35 mm od plamki -> 5-6% polkuli''',
'''ETA = 0.00553  # zbior: samo BPW34 12 mm nad ziarnem; ray tracing MC, mc_optyka.py
               # (w tej liczbie JEST juz transmisja okna 0,92; wersja 1 miala 0,50,
               #  wersja 2 miala 0,05 "z soczewka" - obie bledne, patrz rozdz. 11)''',
    "ETA")

rep('''P("Sprawnosc zbioru (fi25 @ 35 mm)     = %.0f%%  <- byLi 50%% w wersji 1" % (ETA * 100))
P("Transmisja okna (2 x szklo)         = 92%%")
P("Czulosc BPW34 @975 nm               = %.3f A/W" % resp(975))
eta_tot = ETA * 0.92
I_PH = P_OPT * R975 * eta_tot * resp(975)
P("\\nI_foto = %.1f mW * %.3f * %.3f * %.3f = %.3f mA" % (P_OPT * 1e3, R975, eta_tot, resp(975), I_PH * 1e3))''',
'''P("Sprawnosc zbioru (BPW34, 12 mm)     = %.3f%% <- MC, 5%% bylo 9x za duzo" % (ETA * 100))
P("Transmisja okna (2 x szklo)         = wliczona w 0,553%%")
P("Czulosc BPW34 @975 nm               = %.3f A/W" % resp(975))
I_PH = P_OPT * R975 * ETA * resp(975)
P("\\nI_foto = %.1f mW * %.3f * %.5f * %.3f = %.1f uA" % (P_OPT * 1e3, R975, ETA, resp(975), I_PH * 1e6))''',
    "D1 liczby")

rep('''P("Wersja 1 zakladala I_foto rzedu 100 nA i Rf = 10...100 MOhm.")
P("Rzeczywistosc: %.2f mA -> na 10 MOhm daloby %.0f V. WZMACNIACZ BY SIE ZATKAL."
  % (I_PH * 1e3, I_PH * 1e7))
P("=> Rezystory 10 MOhm i 100 MOhm w BOM sa BLEDNE o 4 rzedy wielkosci.")
P("   To jest dokladnie ten 'byk', ktory powoduje kupowanie dwa razy.")''',
'''P("Wersja 1: I_foto 100 nA, Rf 10...100 MOhm. Wersja 2: I_foto 0,39 mA (5%% zbioru).")
P("Teraz: %.1f uA -> na 10 MOhm byloby %.1f V. WZMACNIACZ BY SIE ZATKAL."
  % (I_PH * 1e6, I_PH * 1e7))
P("=> Rezystory 10 MOhm i 100 MOhm w BOM sa BLEDNE o 5-6 rzedow wielkosci.")
P("   To jest dokladnie ten 'byk', ktory powoduje kupowanie dwa razy.")''',
    "D2 tekst")

rep('''P("%-6s %-10s %12s %14s" % ("kanal", "element", "I_foto", "Rf dla 1,0 V"))
for n, e, l, d in CH:
    # LED: sprzezenie do komory slabsze (szeroki kat) - 30% mocy lasera w plamce
    if n == "Ch3":
        p = P_OPT
    else:
        p = {"Ch1": 12e-3, "Ch2": 10e-3, "Ch4": 8e-3}[n]
    i_ = p * refl(l, 16.0) * eta_tot * resp(l)
    P("%-6s %-10s %10.2f mA %12.0f Ohm" % (n, e, i_ * 1e3, 1.0 / i_))
P("\\nZalecenie: Rf = 1 kOhm nominalnie, ZWORKA na 100 Ohm / 1 k / 10 k.")
P("Koszt 3 rezystorow: < 1 zl. To jest odpowiedz na 'zeby nie kupowac dwa razy'.")''',
'''P("%-5s %-10s %8s %10s %12s %10s" %
  ("kanal", "element", "P_opt", "I_foto", "Rf dla 1,0 V", "U @4,7k"))
POW = {"Ch1": 50e-3, "Ch2": 40e-3, "Ch3": 23e-3, "Ch4": 55e-3}
P("P_opt: Ch3 z noty LCU982561A przy 41,7 mA; Ch1/Ch2 deklaracje not LED;")
P("Ch4 policzone dla 300 mA z 5 V (rozdz. 11.4: 55 mW optycznie).")
for n_, e, l, d in CH:
    p_ = POW[n_]
    i_ = p_ * refl(l, 16.0) * ETA * resp(l)
    P("%-5s %-10s %7.0f mW %7.1f uA %10.0f Ohm %7.3f V"
      % (n_, e, p_ * 1e3, i_ * 1e6, 1.0 / i_, i_ * 4700))
P("")
P("RF = 4,7 kOhm dla wszystkich czterech kanalow (jedna wartosc, mniej bledow).")
P("Najgorszy egzemplarz lasera (10,9 mW) daje 22,3 uA -> 105 mV na 4,7 kOhm.")
P("ZWORKI: 1 kOhm (slaba dioda), 10 kOhm (tylko Ch3). Pady Cf: 0/10/22/47 pF.")
P("Czestotliwosc graniczna przy 4,7 kOhm i Cf 40 pF: %.0f kHz - zapas 6600x."
  % (1 / (2 * 3.14159265 * 4700 * 40e-12) / 1e3))''',
    "D3 tabela Rf")

rep('''P("Dlatego zostawiamy 4 kanaly i liczymy WI = R890/R975, a nie R1040/R975.")''',
'''P("Dlatego zostawiamy 4 kanaly i liczymy WI = R890/R975, a nie R1040/R975.")
P("")
P("SOCZEWKA: odrzucona. Ray tracing (mc_optyka.py, 400 000 promieni):")
P("  samo BPW34 12 mm nad ziarnem            0,553 % polkuli")
P("  + soczewka f = +42 mm, 10 mm nad ziarnem 0,477 % (0,86x - GORZEJ)")
P("  + soczewka f = +25 mm, przyssana         0,513 % (0,93x - tez gorzej)")
P("Powod: etendue. Soczewka zbiera -65 st. z plamki fi 30, ale obrazuje")
P("obszar, ktory jest wiekszy od detektora - swiatlo nie znika, tylko nie")
P("trafia. Zysk ma dopiero stozek skupiajacy fi 20 -> fi 3,2: 1,24x.")''',
    "G soczewka")

rep('''P("            + Ch4 0,12 + elektronika 0,50 = %.2f W" % Q)''',
'''P("            + Ch4 0,05 + elektronika 0,50 = %.2f W" % Q)''', "Q Ch4")

open(src,"w",encoding="utf-8").write(s)
print("--- %d ---"%n)
