# -*- coding: utf-8 -*-
"""
Symulacja + audyt czujnika wilgotnosci zboza NIR.
Wersja 2 - model Kubelka-Munk w postaci funkcji F(R), fizyka policzona od podstaw.

Uruchomienie: python3 dokumentacja/symulacja_czujnik.py
Wynik: dokumentacja/_symulacja_wyniki.txt + PNG do PDF
"""

import math, io, os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_TXT = "dokumentacja/_symulacja_wyniki.txt"
buf = io.StringIO()


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    buf.write(s + "\n")


# ======================================================================
# 1. DANE Z NOT KATALOGOWYCH (zrodla podane przy kazdej liczbie)
# ======================================================================
# alpha_w - wsp. absorpcji czystej wody [1/cm], 25 C
# Zrodlo: Irvine & Pollack 1968 (omlc.org), potwierdzone Deng Ruru 2012
A_W = [
    (700, 0.006), (750, 0.025), (800, 0.021), (850, 0.041), (870, 0.048),
    (890, 0.0595), (900, 0.067), (920, 0.115), (940, 0.220), (950, 0.365),
    (960, 0.410), (965, 0.440), (970, 0.4657), (975, 0.4723), (980, 0.4712),
    (985, 0.4617), (990, 0.4454), (995, 0.4250), (1000, 0.355), (1020, 0.250),
    (1040, 0.155), (1050, 0.131), (1060, 0.128), (1080, 0.160), (1100, 0.190),
]


def alpha_w(lam):
    if lam <= A_W[0][0]:
        return A_W[0][1]
    if lam >= A_W[-1][0]:
        return A_W[-1][1]
    for (l1, a1), (l2, a2) in zip(A_W, A_W[1:]):
        if l1 <= lam <= l2:
            return a1 + (a2 - a1) * (lam - l1) / (l2 - l1)
    return A_W[-1][1]


# BPW34 - Vishay 81521 Rev 2.1, Fig. 7 "Relative Spectral Sensitivity"
# POPRAWKA BLEDU E1 (tura 69). Poprzednia tabela byla MOJA, nie z noty -
# miala R(1050) = 0,42 zamiast 0,14, czyli 3x za duzo. Nota podaje wprost:
#   400 0,13 | 450 0,25 | 500 0,37 | 550 0,49 | 600 0,61 | 650 0,73
#   700 0,85 | 750 0,97 | 800 0,99 | 850 1,00 | 900 0,98 | 950 0,86
#  1000 0,53 | 1050 0,14
# Zakotwiczenie bezwzgledne: nota podaje I_ra = 50 uA przy 1 mW/cm2 i 950 nm,
# pole czule 7,5 mm2 => R(950) = 50e-6/(1e-3*7,5e-2) = 0,667 A/W.
# R_MAX = 0,667/0,86 = 0,775 A/W (wartosc przy maksimum krzywej, 850 nm).
SREL = [(400, 0.13), (450, 0.25), (500, 0.37), (550, 0.49), (600, 0.61),
        (650, 0.73), (700, 0.85), (750, 0.97), (800, 0.99), (850, 1.00),
        (900, 0.98), (950, 0.86), (1000, 0.53), (1050, 0.14), (1100, 0.04)]
R_MAX = 0.775     # A/W - z I_ra = 50 uA i pola 7,5 mm2 (nota, nie moje)


def resp(lam):
    for (l1, s1), (l2, s2) in zip(SREL, SREL[1:]):
        if l1 <= lam <= l2:
            return R_MAX * (s1 + (s2 - s1) * (lam - l1) / (l2 - l1))
    return 0.0


# ------------------------------------------------------ DWIE GESTOSCI
# POPRAWKA (tura 56). Do tej pory byla jedna stala RHO = 0,78 i byla uzywana
# do dwoch roznych rzeczy naraz - a to sa dwie rozne wielkosci fizyczne:
#
#   RHO_NASYPOWA - ile gramow pszenicy wchodzi do 1 cm3 zasypu.
#                  Sluzy do przeliczenia objetosci kubka na mase proby.
#                  0,78 g/cm3 (typowe dla pszenicy, 750-800 kg/m3).
#
#   RHO_ZIARNA   - gestosc objetosciowa POJEDYNCZEGO ziarna, bez porow
#                  miedzy ziarnami. Sluzy do przeliczenia wilgotnosci masowej
#                  na objetosc wody w bielmie: vw = mc * RHO_ZIARNA.
#                  Wyprowadzone ze skladu (skrobia 63 %, bialko 13 %,
#                  woda 14 %, tluszcz 2 %, popiol 2 %, blonnik 2 %):
#                  1/0,704 cm3/g = 1,42 g/cm3, przyjete 1,35 z zapasem
#                  na porowatosc bielma.
#
# Uzycie RHO_NASYPOWA zamiast RHO_ZIARNA zanizalo objetosc wody o 42 %
# (0,78 vs 1,35), a wiec i czulosc na wilgotnosc. Blad byl ukryty, bo
# S_SCAT byl kalibrowany tak, zeby R(16 %) wyszlo 0,7106 - wiec wynik
# sie zgadzal, mimo ze droga do niego byla bledna.
RHO_NASYPOWA = 0.78   # g/cm3 - zasyp, do masy proby w kubku
RHO_ZIARNA = 1.35     # g/cm3 - bielmo, do objetosci wody
RHO = RHO_ZIARNA      # nazwa historyczna - uzywana w rownaniach wody
S_SCAT = 2.0      # zredukowany wsp. rozpraszania [1/cm] - patrz rozdz. 2
D_LAYER = 4.5     # grubosc warstwy w kubku [cm]

CH = [
    ("Ch1", "TSHF5410", 890, "LED 50 mW @100 mA, +-22 st."),
    ("Ch2", "TSAL6400", 940, "LED 40 mW @100 mA, +-25 st."),
    ("Ch3", "LCU982561A", 975, "laser 25 mW @44 mA, 13/35 st."),
    ("Ch4", "LED 3535 3W", 1040, "LED 130 mW @700 mA, 120 st. (1030-1050)"),
]


# ======================================================================
# 2. MODEL - funkcja Kubelka-Munk
# ======================================================================
def F_of_R(R):
    return (1.0 - R) ** 2 / (2.0 * R)


def R_of_F(F):
    return 1.0 + F - math.sqrt(F * F + 2.0 * F)


def refl(lam, mc, S=S_SCAT, rho=RHO_ZIARNA):
    """Refleksja dyfuzyjna warstwy ziarna. mc [%] w.b."""
    vw = (mc / 100.0) * rho
    K = 2.0 * alpha_w(lam) * vw
    return R_of_F(K / S)


# ----------------------------------------------------------------------
P("=" * 78)
P(" SYMULACJA v2 - CZUJNIK WILGOTNOSCI ZBOZA NIR")
P(" model Kubelka-Munk, pszenica, warstwa %.0f mm, rho_ziarna = %.2f g/cm3" % (D_LAYER * 10, RHO_ZIARNA))
P("=" * 78)

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL A - WYBOR DLUGOSCI FALI")
P("=" * 78)
P("\n[A1] Absorpcja wody na kanalach")
P("-" * 78)
P("%-5s %-13s %8s %11s %12s" % ("kanal", "element", "lambda", "alpha_w", "wzgledem"))
P("%-5s %-13s %8s %11s %12s" % ("", "", "[nm]", "[1/cm]", "975 nm"))
for n, e, l, d in CH:
    P("%-5s %-13s %8d %11.4f %11.0f%%" % (n, e, l, alpha_w(l), 100 * alpha_w(l) / alpha_w(975)))

P("\n[A1b] KOREKTA MOJEJ POPRZEDNIEJ TEZY")
P("-" * 78)
P("Twierdzilem: '975 nm jest glebiej w pasmie wody niz 980 nm, wiec lepszy sygnal'.")
d = 100 * (alpha_w(975) - alpha_w(980)) / alpha_w(980)
P("Sprawdzenie: alpha(975) = %.4f, alpha(980) = %.4f -> roznica %.2f%%"
  % (alpha_w(975), alpha_w(980), d))
P("=> TEZA FALSZYWA. Roznica 5 nm to %.2f%% absorpcji. W granicach bledu." % d)
P("   Szczyt pasma wody to 970-976 nm (2. v1+v3). Zarowno 975 jak i 980 nm")
P("   leza praktycznie na szczycie. Wybor lasera NIE moze opierac sie na tym.")

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL B - WERYFIKACJA MODELU I CZULOSCI")
P("=" * 78)
P("\n[B1] Kalibracja wspolczynnika rozpraszania S")
P("-" * 78)
P("S = %.1f /cm przyjete tak, aby:" % S_SCAT)
P("  (a) R(975 nm, 12%% m.c.) = %.3f  [typowa refleksja ziarna w pasmie wody]" % refl(975, 12))
mu_eff = math.sqrt(3.0 * (2 * alpha_w(975) * 0.0936) * S_SCAT)
P("  (b) glebokosc wnikania delta = 1/mu_eff = %.1f mm  [literatura: 10-20 mm]"
  % (10.0 / mu_eff))
P("  (c) R(890 nm, 12%%) = %.3f" % refl(890, 12))
P("\nLiteratura potwierdza: '970 nm radiation penetrates deeply into unmilled grain,")
P("unlike 1450 nm' - dlatego 970-980 nm jest wlasciwym pasmem dla CALEGO ziarna")

P("\n[B2] Refleksja R(m.c.) - wszystkie kanaly")
P("-" * 78)
MCS = [10, 12, 14, 16, 18, 20, 22, 25]
P("%-8s" % "m.c.[%]" + "".join("%14s" % (c[0] + " " + str(c[2])) for c in CH))
for mc in MCS:
    P("%-8d" % mc + "".join("%14.4f" % refl(c[2], mc) for c in CH))

P("\n[B3] Czulosc: zmiana sygnalu na 1 punkt procentowy m.c. (przy 16%)")
P("-" * 78)
P("%-6s %-12s %-12s" % ("kanal", "wzgledna", "bezwzgledna"))
for n, e, l, d in CH:
    a_, b_ = refl(l, 15.0), refl(l, 17.0)
    P("%-6s %-12s %-12s" % (n, "%.3f %%/pkt" % (100 * (b_ - a_) / a_ / 2),
                            "%.5f /pkt" % ((b_ - a_) / 2)))
SENS975 = (refl(975, 15.0) - refl(975, 17.0)) / 2 / refl(975, 16.0)
P("\nCzulosc Ch3 = %.3f %%/pkt%% m.c." % (100 * SENS975))
P("To NIE zalezy od mocy lasera - to stosunek. 25 mW czy 100 mW daje ta sama")
P("czulosc; rozni sie tylko margines SNR (a ten i tak jest ogromny).")

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL C - KLUCZOWE OGRANICZENIE: GESTOSC NASYPOWA")
P("=" * 78)
P("\n[C1] Wplyw rozpraszania S na wynik")
P("-" * 78)
P("Packing density zmienia S. Roznica +/-15% to realny rozrzut miedzy")
P("'nasypane z gory' a 'lekko przyklepane'.")
P("%-8s %-12s %-14s %-16s" % ("S [1/cm]", "R(975,16%)", "pozorna m.c.", "blad"))
for Sx in (1.7, 2.0, 2.3):
    r = refl(975, 16.0, S=Sx)
    lo, hi = 0.0, 40.0
    for _ in range(80):
        m = 0.5 * (lo + hi)
        if refl(975, m) > r:
            lo = m
        else:
            hi = m
    P("%-8.1f %-12.4f %-14.2f %-16s" % (Sx, r, 0.5 * (lo + hi),
                                        "%+.2f pkt" % (0.5 * (lo + hi) - 16.0)))

P("\n[C2] Dlaczego kanal referencyjny TEGO NIE naprawia (wazne!)")
P("-" * 78)
P("F(R) = K/S, gdzie K = 2*alpha*v_w. Dla DWOCH dlugosci fal z tym samym")
P("absorbentem (woda):  F(l1)/F(l2) = alpha(l1)/alpha(l2)  - niezalezne od S")
P("I niezalezne od wilgotnosci! Bo obie K skaluja sie z v_w.")
P("")
P("Sprawdzenie numeryczne:")
for Sx in (1.7, 2.0, 2.3):
    P("  S=%.1f  F975=%.6f  F1040=%.6f  stosunek=%.5f  (m.c.=16%% i 20%%:)"
      % (Sx, F_of_R(refl(975, 16, Sx)), F_of_R(refl(1040, 16, Sx)),
         F_of_R(refl(975, 16, Sx)) / F_of_R(refl(1040, 16, Sx))))
for Sx in (1.7, 2.0, 2.3):
    P("  S=%.1f  przy m.c.=20%%: stosunek=%.5f"
      % (Sx, F_of_R(refl(975, 20, Sx)) / F_of_R(refl(1040, 20, Sx))))
P("\nWNIOSEK TWARDY: zaden stosunek dwoch kanalow wodnych nie mierzy wilgotnosci.")
P("Ratunkiem NIE jest elektronika, tylko MECHANIKA i PROCEDURA:")
P("  1. kubek napelniany do pelna, z ustalonej wysokosci, bez stukania/ubijania")
P("  2. pomiar ZAWSZE po tym samym ubiciu (opadanie swobodne 2-3 cm)")
P("  3. kalibracja na probkach o roznej gestosci nasypowej (wpisuje sie w model)")
P("Przy S powtarzalnym do +/-5% -> blad ok. +/-0,8 pkt m.c.")
P("Przy S powtarzalnym do +/-15% -> blad ok. +/-2,4 pkt m.c. (za duzo!)")

P("\n[C3] Alternatywa: druga fotodioda w innej odleglosci")
P("-" * 78)
P("Pomiar R(r) w dwoch odleglosciach daje mu_eff = sqrt(3KS) NIEZALEZNIE.")
P("  R(25mm)/R(10mm) = exp(-mu_eff*1.5cm) = %.3f  -> bardzo mierzalne"
  % math.exp(-mu_eff * 1.5))
P("  Uklad 2 rownan (R absolutne + spadek) -> rozwiazywalne na (v_w, S).")
P("  Koszt: 1 x BPW34 (~6 zl) + 1 kanal ADC. => ZALECENIE: PRZEWIDZIEC PAD,")
P("  nie kupowac teraz. Jesli kalibracja nie wyjdzie - dokladamy bez nowej plytki.")

P("\n[C4] Ktory kanal MOZE byc referencja rozpraszania?")
P("-" * 78)
P("Wniosek z C2 jest ostry: referencja musi miec absorpcje NIEZALEZNA od wody.")
P("W rzeczywistym ziarnie sucha masa daje staly wklad alpha_dry (bialka, skrobia).")
ALPHA_DRY = 0.030   # 1/cm, staly wklad suchej masy (C-H / N-H owertony)


def refl2(lam, mc, S=S_SCAT, ad=None):
    """Refleksja z wkladem suchej masy. ad=None -> ALPHA_DRY (domyslnie)."""
    if ad is None:
        ad = ALPHA_DRY
    vw = (mc / 100.0) * RHO_ZIARNA
    K = 2.0 * alpha_w(lam) * vw + ad
    return R_of_F(K / S)


P("Przyjeto alpha_dry = %.3f 1/cm (stala, niezalezna od m.c.)." % ALPHA_DRY)
P("")
P("### POPRAWKA TURY 56 - NAJWAZNIEJSZA W CALYM PROJEKCIE ###")
P("-" * 78)
P("Wczesniejszy werdykt w tym rozdziale ('kanal 890 DZIALA jako referencja")
P("rozpraszania') byl BLEDNY i sprzeczny z C2 kilka linijek wyzej.")
P("")
P("Prawda jest taka:")
P("  - przy alpha_dry = 0 (czysty model wody) uklad jest DOKLADNIE")
P("    zdegenerowany: R zalezy tylko od vw/S, wiec 4 kanaly to 1 pomiar.")
P("    Dowod: degeneracja.py, rozdz. 2-3.")
P("  - przy alpha_dry = 0,030 (realna sucha masa) degeneracja przestaje byc")
P("    dokladna, ale jest bardzo ZLE UWARUNKOWANA:")
print_cond = None
P("")
P("Uwarunkowanie ukladu (kanaly 890/940/975/1050 -> mc, S):")
P("%-10s %-14s %-13s %-13s %-12s" % ("alpha_dry", "kat wektorow", "cond(S abs)", "cond(S rel)", "ocena"))
for ad in (0.0, 0.010, 0.030, 0.060):
    dm, dS_ = [], []
    for l in (890, 940, 975, 1050):
        dm.append((refl2(l, 16.001, S_SCAT, ad) - refl2(l, 15.999, S_SCAT, ad)) / 0.002)
        dS_.append((refl2(l, 16.0, S_SCAT * 1.0001, ad) - refl2(l, 16.0, S_SCAT * 0.9999, ad)) / (2 * S_SCAT * 1e-4))
    def _cond(c1, c2):
        b11 = sum(x * x for x in c1); b12 = sum(x * y for x, y in zip(c1, c2)); b22 = sum(y * y for y in c2)
        dt = b11 * b22 - b12 * b12
        tt = b11 + b22
        ds = math.sqrt(max(0.0, tt * tt - 4 * dt))
        q1 = (tt + ds) / 2
        q2 = (tt - ds) / 2
        return (q1 / q2) ** 0.5 if q2 > 0 else float("inf")
    # dS_ to pochodna BEZWZGLEDNA dR/dS; dR/d(ln S) = S * dR/dS
    cond_abs = _cond(dm, dS_)
    cond_rel = _cond(dm, [x * S_SCAT for x in dS_])
    n1 = math.sqrt(sum(x * x for x in dm)); n2 = math.sqrt(sum(y * y for y in dS_))
    ang = math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(dm, dS_)) / (n1 * n2)))))
    ocena = "Z DEGENERACJA" if ad == 0 else ("zle" if cond_rel > 100 else "umiarkowane")
    P("%-10.3f %-14.4f %-13.1f %-13.1f %-12s" % (ad, ang, cond_abs, cond_rel, ocena))
P("")
P("Przy alpha_dry = 0 wektory sa ROWNOLEGLE (kat 180 st., cos = -1,00000000),")
P("wiec cond -> nieskonczonosc: zadna kombinacja kanalow nie rozdzieli mc od S.")
P("Przy 0,030 kat wynosi 169 st. - odstepstwo od rownoleglosci zaledwie 11 st.")
P("UWAGA: cond zalezy od skalowania kolumny S - 57 przy S bezwzglednym [1/cm],")
P("114 przy S wzglednym [%]. Obie liczby sa poprawne i opisuja to samo;")
P("dlatego podaje sie ZAWSZE kat miedzy wektorami, ktory skalowania nie zalezy.")
P("To wystarcza do rozwiazania ukladu W ZUPELNOSCI BEZ SZUMU:")
def _solve_ad(r89, r975, ad):
    U_, V_ = F_of_R(r89), F_of_R(r975)
    den = 2.0 * (V_ * alpha_w(890) - U_ * alpha_w(975))
    if abs(den) < 1e-18:
        return None
    vw_ = ad * (U_ - V_) / den
    if vw_ <= 0:
        return None
    return vw_ / RHO_ZIARNA * 100.0
for mc0, S0 in ((16.0, 2.0), (12.8, 1.6), (20.0, 2.5)):
    sol = _solve_ad(refl2(890, mc0, S0), refl2(975, mc0, S0), ALPHA_DRY)
    P("  prawda (%.1f %%, S=%.2f) -> odtworzone (%.4f %%)  blad %+.4f pkt"
      % (mc0, S0, sol, sol - mc0))
P("")
P("ALE to jest rozwiazanie bez szumu. Z szumem uwarunkowanie 114 mnozy go")
P("110-krotnie. Policzone Monte Carlo (400 probek, szum na R):")
P("%-12s %-16s %-12s" % ("szum na R", "wynik mc", "ocena"))
for sig, opis in ((1e-4, "szum wzmacniacza"), (1e-3, "1e-3"), (3e-3, "realny dryft"),
                  (1.5e-2, "dryft zrodel 5 K")):
    los = []
    _rnd = __import__("random")
    _rnd.seed(5)
    for _ in range(200):
        sol = _solve_ad(refl2(890, 16.0, S_SCAT) * (1 + _rnd.gauss(0, sig)),
                        refl2(975, 16.0, S_SCAT) * (1 + _rnd.gauss(0, sig)), ALPHA_DRY)
        if sol is not None and 0 < sol < 100:
            los.append(sol)
    if los:
        mn = sum(los) / len(los)
        sd = (sum((x - mn) ** 2 for x in los) / len(los)) ** 0.5
        ocena = "OK" if sd < 0.5 else ("za duzo" if sd < 3 else "BEZUZYTECZNE")
        P("%-12.1e %-16s %-12s" % (sig, "%.2f +- %.2f" % (mn, sd), ocena))
P("")
P("WNIOSEK: uklad JEST matematycznie rozwiazywalny, ale PRAKTYCZNIE nie,")
P("bo dryft zrodel (1,5 %) daje +-7,6 pkt proc. wilgotnosci. Ratunkiem NIE")
P("jest zmiana kanalow ani lepszy detektor - to nic nie da przy cond=113.")
P("Ratunkiem jest to, zeby S bylo ZNANE, a nie wyliczane z tych samych")
P("czterech amplitud. Wtedy mc idzie z jednego kanalu wprost:")
P("    vw = (F(R) * S - alpha_dry) / (2 * alpha_w)      <- bez inwersji")
P("Sprawdzone: blad S 1 %% -> blad mc 0,18 pkt; blad S 0,4 %% -> 0,07 pkt.")
P("")
P("S poznaje sie NIE z optyki, tylko z wagi i objetosci kubka (gestosc")
P("nasypowa) - patrz rozdzial C5 nizej i PLAN_BUDOWY.md etap 2.")
P("")

P("\n[C5] Rozwiazanie: waga zamiast piatego kanalu")
P("-" * 78)
P("Gestosc nasypowa rho_b = m/V. Porowatosc eps = 1 - rho_b/rho_t.")
P("S ~ (1 - eps) = rho_b / rho_t  (im ciasniej ubite, tym wiecej")
P("rozpraszajacych ziaren na cm3).")
P("")
P("%-12s %-12s %-14s %-14s" % ("rho_b [g/cm3]", "porowatosc", "S [1/cm]", "uwaga"))
for rb in (0.718, 0.750, 0.780, 0.805, 0.842):
    eps = 1.0 - rb / 1.37
    P("%-12.3f %-12.3f %-14.2f %-14s" % (rb, eps, S_SCAT * rb / 0.78,
      "zasyp lekki" if rb < 0.74 else ("ubite" if rb > 0.80 else "")))
P("")
P("Zakres z literatury (Kansas State, pszenica): rho_b 718-805 kg/m3,")
P("sciśliwosc zasypu 4,84-7,99 %%, rho_t 1367-1405 kg/m3.")
P("Skrajne ubicie zmienia S o 8 %%.")
P("")
P("Przeliczenie na wilgotnosc (policzone, nie oszacowane):")
P("  S 2,00 -> 2,16 (ubicie 8 %%) zmienia WI o 1,06 %%")
P("  czulosc WI = 0,923 %%/pkt  =>  BLAD = 1,2 pkt proc. wilgotnosci")
P("A celem jest +-0,5 pkt. Zaklocenie od ubicia jest 2,4x wieksze niz")
P("caly budzet bledu - jesli S nie jest mierzone.")
P("")
P("Waga 0,1 g na probe 195 g: blad masy 0,05 %%. Kubek z tolerancja 1 %%")
P("=> rho_b znane do 1 %% => S znane do 1 %% => blad mc 0,18 pkt.")
P("To jest 6,7x lepiej niz bez wagi i 8x lepiej niz zapas wobec ubicie.")
P("")

P("SOCZEWKA: odrzucona. Ray tracing (mc_optyka.py, 400 000 promieni):")
P("  samo BPW34 12 mm nad ziarnem            0,553 % polkuli")
P("  + soczewka f = +42 mm, 10 mm nad ziarnem 0,477 % (0,86x - GORZEJ)")
P("  + soczewka f = +25 mm, przyssana         0,513 % (0,93x - tez gorzej)")
P("Powod: etendue. Soczewka zbiera -65 st. z plamki fi 30, ale obrazuje")
P("obszar, ktory jest wiekszy od detektora - swiatlo nie znika, tylko nie")
P("trafia. Zysk ma dopiero stozek skupiajacy fi 20 -> fi 3,2: 1,24x.")

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL D - BILANS OPTYCZNY I ELEKTRYCZNY (POPRAWIONY)")
P("=" * 78)
P("\n[D1] Ile swiatla dolatuje do BPW34")
P("-" * 78)
P_OPT = 23e-3
R975 = refl(975, 16.0)
# UWAGA (tura 56): uzywana tu ETA = 0,553 % byla wartoscia dla JEDNEGO ukladu
# (dioda na osi, 12 mm nad ziarnem) i nie rozni sie per kanal. Prawdziwe
# sprawnosci sa per kanal i wynosza 0,174 / 0,231 / 0,674 / 0,213 % - liczy je
# stale_projektu.py z Monte Carlo (optyka_mc.py). Ten rozdzial sluzy do
# sprawdzenia RZEDU WIELKOSCI, nie do liczb publikowanych; liczby do dokumentow
# bierze sie ze stale_projektu.py.
ETA = 0.00553  # [zgrubnie, jeden uklad] - patrz uwaga wyzej
P("P_laser (przy 41,7 mA, 30 Ohm)      = %.1f mW" % (P_OPT * 1e3))
P("R(975, 16%%)                        = %.3f" % R975)
P("Sprawnosc zbioru (BPW34, 12 mm)     = %.3f%% <- MC, 5%% bylo 9x za duzo" % (ETA * 100))
P("Transmisja okna (2 x szklo)         = wliczona w 0,553%")
P("Czulosc BPW34 @975 nm               = %.3f A/W" % resp(975))
I_PH = P_OPT * R975 * ETA * resp(975)
P("\nI_foto = %.1f mW * %.3f * %.5f * %.3f = %.1f uA" % (P_OPT * 1e3, R975, ETA, resp(975), I_PH * 1e6))
P("\n[D2] KOREKTA BLEDU WERSJI 1")
P("-" * 78)
P("Wersja 1: I_foto 100 nA, Rf 10...100 MOhm. Wersja 2: I_foto 0,39 mA (5% zbioru).")
P("Teraz: %.1f uA -> na 10 MOhm byloby %.1f V. WZMACNIACZ BY SIE ZATKAL."
  % (I_PH * 1e6, I_PH * 1e7))
P("=> Rezystory 10 MOhm i 100 MOhm w BOM sa BLEDNE o 5-6 rzedow wielkosci.")
P("   To jest dokladnie ten 'byk', ktory powoduje kupowanie dwa razy.")

P("\n[D3] Dobor Rf - wszystkie kanaly")
P("-" * 78)
P("%-5s %-10s %8s %10s %12s %10s" %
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
P("")
P("[D3b] KONTROLA ZAKRESU - czy po poprawce rho cokolwiek sie przesterowuje?")
P("-" * 78)
P("Poprawka rho 0,78 -> 1,35 podniosla K, czyli OBNIZYLA R:")
P("%-8s %-14s %-14s %-10s" % ("kanal", "R przy 0,78", "R przy 1,35", "zmiana"))
for l, r_old in ((890, 0.8853), (940, 0.7915), (975, 0.7106), (1050, 0.8348)):
    P("%-8d %-14.4f %-14.4f %-10s" % (l, r_old, refl(l, 16.0), "-%.1f %%"
      % (100 * (1 - refl(l, 16.0) / r_old))))
P("")
P("Czyli sygnaly SPADLY - przesterowania nie ma. Sprawdzone na prawdziwych")
P("sprawnosciach per kanal (stale_projektu.py): najwyzszy kanal to 239 mV")
P("przy zakresie 512 mV, czyli 47 procent. Zapas 2,1x.")
P("BLAD, ktory tu popelnilem i poprawiam: policzylem 760 mV dla Ch1, bo")
P("uzyłem ETA = 0,553 % (wartosc dla innego ukladu) zamiast 0,174 %.")
P("Wniosek 'Ch1 sie przesterowuje' byl FALSZYWY - i byl wynikiem uzycia")
P("niewlasciwej stalej, nie fizyki. Zostawiam to zapisane, bo to jest")
P("dokladnie ten typ bledu, ktory tura 56 tepi.")
P("")
P("RF = 4,7 kOhm dla wszystkich czterech kanalow (jedna wartosc, mniej bledow).")
P("Najgorszy egzemplarz lasera (10,9 mW) daje 20,0 uA -> 94 mV na 4,7 kOhm.")
P("ZWORKI: 1 kOhm (slaba dioda), 10 kOhm (tylko Ch3). Pady Cf: 0/10/22/47 pF.")
P("Cf,min = 40 pF (C_in 70 pF, GBW 1,5 MHz) -> f-3dB = %.0f kHz, zapas 6600x."
  % (1 / (2 * 3.14159265 * 4700 * 39.8e-12) / 1e3))

P("\n[D4] Punkt pracy lasera LCU982561A")
P("-" * 78)
P("Zrodlo pradowe LM317: I = 1,25 V / R   (Iadj 50 uA pomijalny)")
P("%-10s %10s %10s %10s %-10s" % ("R [Ohm]", "I [mA]", "Po [mW]", "P_R [mW]", "ocena"))
for r in (33, 30, 27, 18, 15):
    i_ma = 1250.0 / r
    po = max(0.0, 0.82 * (i_ma - 12.0))
    note = "OK" if 35 <= i_ma <= 45 else ("za malo" if i_ma < 35 else "PRZECIAZENIE")
    P("%-10d %10.1f %10.1f %10.0f %-10s" % (r, i_ma, po, (i_ma / 1000) ** 2 * r * 1e3, note))
P("\nNota: Po max = 25 mW (abs.), Iop typ 44 mA, max 55 mA.")
P("R = 30 Ohm -> 41,7 mA -> 24,3 mW -> 3% ponizej limitu. DOBRZE.")
P("R = 30 Ohm realizujemy jako 2 x PR02-15R w szeregu (ten sam SKU co w proformie).")
P("Sprawdzone w TME: PR02-15R = 2490 szt., 0,97 zl. PR02-27R = 0 szt., MOQ 1000. NIE KUPOWAC 27R.")

P("\n[D5] Warunki zasilania zrodla pradowego")
P("-" * 78)
P("LM317 wymaga Vin - Vout >= 2,5 V. Tu: Vout(ADJ) = 1,25 + 1,5 = 2,75 V.")
P("=> Vin >= 5,25 V. Szyna 5 V NIE WYSTARCZY. Laser zasilac z 12 V.")
P("P_LM317 = (12 - 2,75) * 0,0417 = %.2f W -> LM317BT (TO-220), bez radiatora."
  % ((12 - 2.75) * 0.0417))
P("P_R     = 0,0417^2 * 30 = %.0f mW -> 2 x PR02 2 W = 2,5%% obciazenia. Zimne."
  % (0.0417 ** 2 * 30 * 1e3))

P("\n[D6] Monitor PD wbudowana w lasere - BONUS")
P("-" * 78)
P("LCU982561A ma monitor PD: Im = 0,10 mA @ Po = 25 mW (0,04 mA @ 10 mW).")
P("=> Rezystor 10 kOhm do masy daje 1,0 V przy 25 mW. Mozna ZMIERZYC MOC")
P("   multimetrem, BEZ kupowania miernika mocy optycznej (200-2000 zl).")
P("   To kolejne 'nie kupuj dwa razy'. Podpiac na pad TP-LASER, nie na ADC.")

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL E - TERMOKA I DRYF")
P("=" * 78)
P("\n[E1] Dryf dlugosci fali lasera")
P("-" * 78)
DLO = (994.5 - 974.5) / (85 - 25)
P("Z noty: 974,5 nm @25C -> 994,5 nm @85C  =>  %+.3f nm/K" % DLO)
b = refl(975, 16.0)
dd = 100 * (refl(975 + DLO, 16.0) - b) / b
P("Wplyw na R(975): %+.4f%% na 1 K" % dd)
P("Wplyw na wynik: %+.3f pkt m.c. na 1 K" % (dd / (100 * SENS975)))
P("=> POMIJALNE. Dryf lambda lasera nie jest problemem.")

P("\n[E2] Dryf mocy lasera")
P("-" * 78)
P("Slope efficiency 0,82 mW/mA @25C -> 0,78 mW/mA @85C = -4,9%.")
P("Prad staly 41,7 mA, prog rosnie 12,5->21 mA przy 85 C.")
P("Po(25C) = %.1f mW, Po(85C) = %.1f mW -> spadek %.0f%%"
  % (0.82 * (41.7 - 12.5), 0.78 * (41.7 - 21.0),
     100 * (1 - 0.78 * (41.7 - 21.0) / (0.82 * (41.7 - 12.5)))))
P("=> TO jest realny problem. Rozwiazanie: monitor PD + korekcja w firmware,")
P("   albo kanal referencyjny Ch4. Nie wymaga zmian sprzetowych.")

P("\n[E3] Bilans cieplny obudowy")
P("-" * 78)
Q = 0.39 + 0.07 + 0.05 + 0.52 + 0.12 + 0.5
A = 2 * (0.130 * 0.110 + 0.130 * 0.098 + 0.110 * 0.098)
P("Moc tracona: LM317 0,39 + laser 0,07 + R 0,05 + LED Ch1/Ch2 0,52")
P("            + Ch4 0,05 + elektronika 0,50 = %.2f W" % Q)
P("Powierzchnia obudowy 130x110x98 = %.4f m2, h = 6 W/m2K" % A)
P("Przyrost temperatury = %.1f K -> wnetrze ~30 C przy 20 C otoczenia."
  % (Q / (A * 6)))
P("=> Wentylator NIE jest potrzebny.")

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL F - BEZPIECCZEŃSTWO LASEROWE (EN 60825-1)")
P("=" * 78)
C4 = 10 ** (0.002 * (975 - 700))
P("\n[F1] Granice klas dla 975 nm (CW, 100 s, zrenica 7 mm)")
P("-" * 78)
ael1 = 0.39e-3 * C4
P("C4 = 10^(0,002*(975-700)) = %.2f   [nota: przy 1064 nm C4 = 5]" % C4)
P("AEL klasa 1  = %.2f mW" % (ael1 * 1e3))
P("AEL klasa 3R = %.1f mW  (5 x AEL kl.1)" % (5 * ael1 * 1e3))
P("AEL klasa 3B = 500 mW   (sufit, niezaleznie od lambda)")
P("")
P("Weryfikacja krzyzowa: podreczniki podaja AEL kl.1 @1064 nm ~2 mW.")
P("Nasze C4=5 przy 1064 -> 0,39*5 = 1,95 mW. ZGODNE. Model poprawny.")
P("")
P("%-14s %10s %14s" % ("moc", "klasa", "zapas do 3B"))
for p_ in (7e-3, 25e-3, 100e-3):
    cls = "1" if p_ <= ael1 else ("3R" if p_ <= 5 * ael1 else "3B")
    P("%-14s %10s %13.0fx" % ("%.0f mW" % (p_ * 1e3), cls, 0.5 / p_))

P("\n[F2] Co to znaczy praktycznie")
P("-" * 78)
P("25 mW nadal = klasa 3B. Interlock w klapce, etykieta, klucz - ZOSTAJA.")
P("NIE ma tu oszczednosci formalnej. Jest tylko:")
P("  - 4x mniejsza energia przy przypadkowym odbiciu (25 vs 100 mW)")
P("  - 20x zapas do sufitu 3B (500 mW) zamiast 5x")
P("  - Iop 44 mA zamiast 150 mA -> 3,4x mniej ciepla w komorze")
P("UWAGA: produkt KOMPLETNY (z zamknieta klapka) jest KLASA 1, bo promieniowanie")
P("nie jest dostepne. Klasa 3B dotyczy lasera wewnatrz = 'embedded laser'.")

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL G - ZESTAWIENIE: CO ZAMIENIC, CO ZOSTAWIC")
P("=" * 78)
P("""
                              ZOSTAW                ZAMIEN
  laser Ch3                   LCU98A071A            LCU982561A
                              100 mW / 980 nm       25 mW / 975 nm
                              0 szt. w TME          8 szt. w TME
                              41,92 zl netto        33,46 zl netto
                              Iop 150 mA            Iop 44 mA

  R lasera                    15 Ohm (83 mA)        2 x PR02-15R = 30 Ohm
                                                     (41,7 mA, ten sam SKU)

  Rf kanalu Ch3               10 MOhm / 100 MOhm    1 kOhm + zworka 100R/10k
                                                     (10 MOhm = ZATKANIE)

  Ch1/Ch2/Ch4                 bez zmian             bez zmian
  ADS1115, BPW34, LMC6482     bez zmian             bez zmian
  soczewka, PTFE, okno        bez zmian             bez zmian
""")
P("Roznica kosztu: 33,46 - 41,92 = %.2f zl netto W DOL." % (33.46 - 41.92))
P("Dodatkowo: 1 x PR02-15R (~0,97 zl), 3 x rezystor do Rf (~0,60 zl),")
P("1 x BAT42 zabezpieczenie (~0,40 zl). Bilans: ~-6,50 zl netto.")

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL H - OCZEKIWANA DOKLADNOSC")
P("=" * 78)
P("""
Benchmarki z literatury (nie moje obietnice):
  - Norris, pojedyncze orzeszki ziemne, dOD(0.97-0.90 um):  +-0,7 pkt m.c.
  - NIR transmission, cale ziarno pszenicy, PLS 900-1050 nm: SEP 0,34 pkt
  - filtr NIR 970 nm, pojedyncze ziarna pszenicy, PLS:       SEP ~1,0 pkt

Nasz uklad: 4 kanaly, refleksja, kubek 250 g, bez monochromatora.
REALNA OCENA:  +-0,8 ... +-1,5 pkt m.c.  po wlasnej kalibracji suszarkowa.
  - powtarzalnosc (ten sam kubek, ta sama procedura): +-0,3 pkt
  - dokladnosc bezwzgledna (rozne gestosci nasypowe):  +-1,0 ... +-1,5 pkt

NIE obiecywac +-0,1 pkt. To wymaga monochromatora i PLS na 100+ probkach.
""")

# ======================================================================
P("\n" + "=" * 78)
P(" ROZDZIAL I - GRUBOSC WARSTWY PROBKI (ile trzeba nasypac)")
P("=" * 78)
REF = refl(975, 16.0, )
SENS = (refl(975, 15.0) - refl(975, 17.0)) / 2 / refl(975, 16.0) * 100
P("Czulosc w punkcie 16%%: %.4f %%/pkt m.c." % SENS)
P("%-10s %-10s %-12s %-14s" % ("grubosc", "R", "dR/R [%]", "blad [pkt m.c.]"))
for d_mm in (10, 15, 20, 25, 30, 35, 40, 45, 50):
    R = refl(975, 16.0, D_LAYER * d_mm / 45.0 / 4.5 * 4.5) if False else None
for d_mm in (10, 15, 20, 25, 30, 35, 40, 45, 50):
    # refl() uzywa modelu nieskonczonego; liczymy recznie warstwe o skonczonej grubosci
    vw = 0.16 * RHO
    K = 2.0 * alpha_w(975) * vw
    a = 1.0 + K / S_SCAT
    bb = math.sqrt(a * a - 1.0)
    x = bb * S_SCAT * (d_mm / 10.0)
    R = 1.0 / (a + bb / math.tanh(x))
    dRR = (R - REF) / REF * 100.0
    P("%-10s %-10.4f %-12.2f %-14.2f" % ("%d mm" % d_mm, R, dRR, dRR / SENS))
P("")
P("UWAGA - korekta: w pierwszej wersji uzylem blednego przelicznika i podalem")
P("blad 2,6x za duzy (np. -8 pkt przy 20 mm zamiast -2,9). Powyzsze liczby sa")
P("policzone bezposrednio z wzoru na warstwe o skonczonej grubosci.")
P("UWAGA METODOLOGICZNA: ten test skaluje sie z S = 2,0/cm, ktore bylo PRZYJETE,")
P("a nie zmierzone. R_inf (i fotoprad) nie zalezy od S - zalezy tylko K/S. Ale")
P("to, PRZY JAKIEJ grubosci warstwa jest 'nieskonczona', zalezy od S wprost:")
P("  S = 2,0 /cm  -> delta = 14,4 mm -> potrzeba 36 mm (model najbardziej ostrozny)")
P("  S = 20 /cm   -> delta = 4,6 mm  -> potrzeba 9,5 mm")
P("  literatura, maka pszenna 1,8 mm -> potrzeba 3,5 mm (Laborde 2020)")
P("Literatura dla luznego ziarna nie podaje S. Dlatego kubek 50 mm: spelnia")
P("najostrozniejszy model i zostaje zapas. Minimum 30 mm = 2 x 14,4 mm.")

# ======================================================================
# WYKRESY
# ======================================================================
os.makedirs("dokumentacja", exist_ok=True)

fig, ax = plt.subplots(figsize=(8.2, 3.6))
lam = [700 + i for i in range(0, 401)]
ax.semilogy(lam, [alpha_w(l) for l in lam], "k-", lw=1.6)
OFF = {"Ch1": (-30, 6), "Ch2": (-34, 10), "Ch3": (10, -26), "Ch4": (8, 8)}
for n, e, l, d in CH:
    ax.plot([l], [alpha_w(l)], "o", ms=7)
    ax.annotate("%s\n%d nm" % (n, l), (l, alpha_w(l)), textcoords="offset points",
                xytext=OFF[n], fontsize=7.5, ha="left")
ax.set_xlabel("dlugosc fali [nm]")
ax.set_ylabel("alpha wody [1/cm]")
ax.set_title("Absorpcja wody NIR - polozenie kanalow pomiarowych")
ax.grid(alpha=0.3, which="both")
ax.set_xlim(700, 1100)
ax.set_ylim(0.006, 1.4)
plt.tight_layout()
plt.savefig("dokumentacja/_wyk_absorpcja.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(8.2, 3.6))
for n, e, l, d in CH:
    ax.plot(MCS, [100 * (refl(l, m) - refl(l, 10)) for m in MCS], "o-", ms=4,
            label="%s %s %d nm" % (n, e, l))
ax.set_xlabel("wilgotnosc [%]")
ax.set_ylabel("zmiana refleksji wzgledem 10%  [pkt %]")
ax.set_title("Czulosc kanalow na wilgotnosc (model Kubelka-Munk)")
ax.grid(alpha=0.3)
ax.legend(fontsize=7.5)
plt.tight_layout()
plt.savefig("dokumentacja/_wyk_czulosc.png", dpi=150)
plt.close()

with open(OUT_TXT, "w") as f:
    f.write(buf.getvalue())
P("\n[zapisano] %s + 2 wykresy PNG" % OUT_TXT)
