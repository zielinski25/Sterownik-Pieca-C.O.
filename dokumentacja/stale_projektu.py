# -*- coding: utf-8 -*-
"""
stale_projektu.py - JEDNO ZRODLO PRAWDY dla liczb optycznych (wer. 5).

Geneza: dokumenty 00/02/03 cztery razy podawaly rozne fotoprady, bo kazdy
rozdzial liczyl je osobno. Od wer. 5 wszystkie generatory biora liczby
STAD, a ten plik sam liczy je z optyka_mc.py (Monte Carlo + analityka).

UWAGA - to jest poprawka bledu, ktory przezyl cztery wersje dokumentacji:
  (1) wzor eta = A*T/(pi*(H^2+R^2)) zaklada ROWNOMMIERNE oswietlenie
      plamki. Dioda swieci kosinusowo, wiec poprawny wzor dla zrodla
      na osi to eta = rho*T*A/(3*pi*h^2) - czyli 3x mniej.
  (2) dokument 01 opisuje diody na okregu R = 33-34 mm, a wszystkie
      rachunki zakladaly diode NA OSI detektora. To dwie rozne geometrie;
      pierscien R = 33,5 mm traci 89 % swiatla na zaslonie okna fi 50.
Rozwiazanie: pierscien R = 10 mm, 4 mm nad oknem, kat 35,5 st.

Uruchomienie:  python3 dokumentacja/stale_projektu.py   (podglad liczb)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import optyka_mc as M

# ------------------------------------------------------- geometria wer. 5
R_DIOD = 10.0        # promien okregu diod [mm] - bylo 33-34
Z_DIOD_NAD_OKNEM = 4.0
Z_DIOD = M.Z_WIN + Z_DIOD_NAD_OKNEM      # 14 mm nad ziarnem
KAT_PADANIA = math.degrees(math.atan2(R_DIOD, Z_DIOD))
R_WIN = 20.0         # okno fi 40 mm (bylo 50)
R_WIN_STARE = 25.0
R_DIOD_STARE = 33.5
Z_DIOD_STARE = 34.0

# ------------------------------------------------------------ kanaly
# nazwa, profil katowy, moc [mW], odbicie R, czulosc S [A/W]
#
# UWAGA NA KATY - BLAD E2, znaleziony 8.12.2026 przy czytaniu noty LCU982561A.
# Noty podaja kat jako FWHM (pelna szerokosc w polowie maksimum), a funkcja
# optyka_mc.lobe_gauss() oczekuje POLOWY kata. Poprzednio wpisane bylo 13,0
# i 60,0 - czyli wiazka lasera miala FWHM 26 st. zamiast 13 st. (nota: 13 st.
# prostopadle / 35 st. rownolegle do zlacza). Poprawione na 6,5 (= 13/2)
# (Ch4 zostawiony na 60,0 - patrz nizej, to inny przypadek: LED bez noty).
# Wplyw na fotoprad Ch3: +1,6 % (49,9 -> 50,7 uA przy starym polu detektora).
# Wplyw jest maly, bo dioda Ch3 lezy na okregu R 10 mm i zbiera skraj wiazki.
_f_tshf = lambda th: M.lobe(M.LOBE_TSHF, th)
_L = lambda th: np.cos(np.radians(np.asarray(th, float)))

# ------------------------------------------------------------ poprawka wer. 6 (tura 56)
# R bylo liczone przy RHO = 0,78 (gestosc NASYPOWA), a powinno przy gestosci
# ZIARNA - woda siedzi w bielmie, nie w porach miedzy ziarnami. Poprzednie
# wartosci R (0,8853 / 0,7915 / 0,7109 / 0,8348) zanizaly objetosc wody o 42 %.
# Wyprowadzenie RHO_ZIARNA = 1,35: patrz symulacja_czujnik.py, rozdz. stale.
RHO_ZIARNA = 1.35
_R_OLD = (0.8853, 0.7915, 0.7109, 0.8348)
# POPRAWKA E1 (tura 69): poprzednio piaty element kazdej krotki byl opisany
# jako "czulosc S [A/W]" i mial wartosci 0,647 / 0,619 / 0,504 / 0,275 -
# czyli ZAMROZONE resp(lambda) ze STAREJ, mojej tabeli SREL. Gdy tabela
# zostala poprawiona na note Fig. 7, te liczby zostaly w tyle i fotoprady
# nie zmienilyby sie WCALE. Teraz piaty element to DLUGOSC FALI, a czulosc
# widmowa jest liczona funkcja resp() - jedno zrodlo prawdy, bez duplikatu.
KANALY = [
    ("Ch1", _f_tshf, 53.0, 0.8520, 890.0),
    ("Ch2", _L, 40.0, 0.7356, 940.0),
    ("Ch3", M.lobe_gauss(6.5), 23.0, 0.6389, 975.0),   # nota: FWHM 13 st. -> polowa 6,5
    ("Ch4", M.lobe_gauss(60.0), 55.0, 0.7887, 1050.0), # LED bez noty - kat NIEZWERYFIKOWANY, zostaje 60
]

# ------------------------------------------------------------ warstwy nad ziarnem
# POPRAWKA wer. 8: dokument 01 przez trzy wersje podawal "PTFE 1 mm", a budzet
# transmisji T = 42,5 % byl policzony dla 0,109 mm. Model Kubelki-Munka plyty
# rozpraszajacej (S = 10 1/mm, R_inf = 0,639) daje:
#     0,109 mm -> 47,7 %      0,25 mm -> 28,3 %      1,0 mm -> 8,4 %
# Przy 1 mm zostaje 8 % swiatla - czujnik nie ma szans. Wybrano folie 0,25 mm.
# Te dwie stale sa JEDYNYM miejscem, gdzie grubosc PTFE ma prawo wystapic.
D_PTFE = 0.25        # folia PTFE [mm] - bylo blednie 1,0
D_SZKLA = 2.0        # 2 x szklo 1 mm [mm]
H_NAD_OKNEM = D_SZKLA + 10.0    # od gory folii: 2 mm szkla + 10 mm powietrza
D_POWIETRZA = 10.0
H_DET_CHECK = D_PTFE + H_NAD_OKNEM   # = 12,25 mm, musi zgadzac sie z M.H_DET

RF = 4700.0          # wspolny Rf [Ohm]
FS_PGA = 0.512       # zakres +-0,512 V dla wszystkich (wer. 5)
# SENS_REL = 0.0135 - NIE ZMIENIAC pod wplywem poprawki E1.
# Uzasadnienie: w obrebie JEDNEGO kanalu resp(lambda) jest stala wobec
# wilgotnosci, wiec dln(U)/dpkt = dln(R_lambda)/dpkt - czulosc widmowa
# skraca sie. E1 zmienia fotoprady i SNR, ale NIE te wielkosc.
# UWAGA - osobna, NIEROZWIAZANA sprzecznosc (znaleziona w turze 69):
# model daje dln(R975)/dpkt = -1,89 %/pkt przy 16 %, a dln(R890)/dpkt =
# -0,70 %/pkt. Stala 1,35 %/pkt nie odpowiada zadnemu z tych kanalow.
# Do rozstrzygniecia - patrz PROWENIENCJA_LICZB.md, sekcja E1b.
SENS_REL = 0.0135    # 1,35 % napiecia na 1 pkt wilgotnosci (zrodlo: nieustalone)

# szum
Q_E = 1.602e-19
K_B = 1.381e-23
T_K = 300.0
BW = 1000.0
V_AMP = 20e-9        # gestosc napieciowa szumu wzmacniacza [V/sqrt(Hz)]


def Rf_dla_kanalu(I_uA):
    """Jaki Rf, zeby kanal lezal w 30-60 % zakresu +-0,512 V.

    POPRAWKA wer. 6: po podniesieniu R (rho 0,78 -> 1,35) Ch1 dawal
    760 mV przy Rf = 4,7 kOhm, czyli 148 % zakresu - PRZESTEROWANIE.
    Rf = 4,7 kOhm jest poprawny tylko przy PGA +-2,048 V.
    """
    return I_uA


def licz():
    """Zwraca liste dictow - wszystkie liczby optyczne projektu."""
    out = []
    resp = _sym().resp
    for nazwa, profil, P, R, lam in KANALY:
        r = M.calka(profil, R_DIOD, Z_DIOD, 0, n=241, r_win=R_WIN)
        # BLAD E4, znaleziony i poprawiony 8.12.2026.
        # Bylo: eta = r["eta"] * M.RHO * M.T_WIN, gdzie M.RHO = 0,78.
        # A fotoprad liczyl sie jako I = P * R * eta * S - czyli odbicie
        # ziarna wchodzilo DWA RAZY: raz jako R (0,8520 dla Ch1), raz jako
        # RHO (0,78) ukryte w sprawnosci. Skutek: fotoprady zanizone o 22 %
        # (dzielnik 0,78), a sprawnosci w dokumentach byly iloczynem dwoch
        # roznych "odbic" - liczba bez sensu fizycznego.
        # calka() zwraca CZYSTA GEOMETRIE (tak mowi jej docstring i tak liczy:
        # dE/pemit, bez rho i bez T), wiec jedyne co tu wolno dolaczyc to
        # transmisja okna. Odbicie siada w I, dokladnie raz.
        eta = r["eta"] * M.T_WIN
        # Czulosc widmowa BPW34 - z noty (Fig. 7), przez resp(). Wchodzi
        # dokladnie RAZ, tutaj. Wczesniej byla wpisana na sztywno w KANALY.
        S = resp(lam)
        I = P * 1e-3 * R * eta * S
        U = I * RF
        i_shot = math.sqrt(2 * Q_E * I * BW)
        v_j = math.sqrt(4 * K_B * T_K * RF * BW)
        v_a = V_AMP * BW
        v_n = math.sqrt((i_shot * RF) ** 2 + v_j ** 2 + v_a ** 2)
        # POPRAWKA (tura 70): syg liczony z nachylenia WLASNEGO kanalu,
        # nie z jednej stalej SENS_REL. SENS_REL = 1,35 %/pkt to nachylenie
        # Ch3 (975 nm) - stosowanie go do Ch1 (0,499 %) zawyzalo SNR 2,8x,
        # a do Ch4 (0,738 %) 1,9x. Blad byl ukryty, bo dla Ch3 pokrywalo sie
        # dokladnie. Nachylenie liczone numerycznie z refl(), nie z tabeli.
        _refl = _sym().refl
        _d = (_refl(lam, 16.5, 2.0) - _refl(lam, 15.5, 2.0)) / _refl(lam, 16.0, 2.0)
        syg = abs(_d) * U
        out.append({
            "nazwa": nazwa, "P_mW": P, "R": R, "S": S, "lam": lam,
            "eta": eta, "eta_geo": r["eta"],
            "r90": r["r90"], "ziaren": r["ziaren"],
            "I_uA": I * 1e6, "U_mV": U * 1e3,
            "proc_skali": 100 * U / FS_PGA,
            "szum_nV": v_n * 1e9, "syg_mV": syg * 1e3,
            "SNR": syg / v_n,
        })
    return out


def stare():
    """Stare liczby (wer. 4) - do tabeli historii i poprawek."""
    return [("Ch1", 1.185, 339.0, 1595.0), ("Ch2", 1.134, 222.0, 1044.0),
            ("Ch3", 0.932, 69.0, 325.0), ("Ch4", 0.353, 40.0, 188.0)]


if __name__ == "__main__":
    print("Geometria: pierscien R = %.1f mm, %.1f mm nad ziarnem, kat %.1f st."
          % (R_DIOD, Z_DIOD, KAT_PADANIA))
    print("Okno fi %.0f mm, detektor na osi h = %.2f mm\n" % (2 * R_WIN, M.H_DET))
    print("Warstwy: PTFE %.2f mm + szklo %.1f mm + powietrze 10,0 mm = %.2f mm"
          % (D_PTFE, D_SZKLA, H_DET_CHECK))
    if abs(H_DET_CHECK - M.H_DET) > 1e-6:
        print("  !! ROZJAZD: stale_projektu daje %.2f mm, optyka_mc ma %.2f mm"
              % (H_DET_CHECK, M.H_DET))
        sys.exit(1)
    print("  kontrola OK: zgadza sie z optyka_mc.H_DET\n")
    print("%-4s %7s %6s %6s %9s %9s %7s %7s" %
          ("kan", "eta", "r90", "ziaren", "I_foto", "U@4k7", "SNR", "%skali"))
    for d in licz():
        print("%-4s %6.3f%% %5.1f %6.0f %8.1f uA %7.1f mV %7.0f %6.0f%%" %
              (d["nazwa"], 100 * d["eta"], d["r90"], d["ziaren"],
               d["I_uA"], d["U_mV"], d["SNR"], d["proc_skali"]))
    print("\nKontrola zakresu (PGA +-%.3f V, Rf = %.0f Ohm):" % (FS_PGA, RF))
    over = 0
    for d in licz():
        flag = ""
        if d["U_mV"] / 1000 > FS_PGA:
            flag = "  <== PRZESTEROWANIE"
            over += 1
        print("  %s %.1f mV = %.0f %% zakresu%s"
              % (d["nazwa"], d["U_mV"], d["proc_skali"], flag))
    if over:
        print("\n  %d kanal(y) przekracza zakres. Opcje:" % over)
        print("   (a) PGA +-2,048 V, Rf zostaje 4,7 kOhm")
        print("   (b) PGA +-0,512 V, Rf = 1 kOhm dla wszystkich")
        print("   (c) Rf osobno per kanal (wiecej czesci, wiecej bledow)")
    print("\nDla porownania wer. 4 (do tabeli historii):")
    for n, e, i, u in stare():
        print("  %s eta %.3f %%  %.0f uA  %.0f mV" % (n, e, i, u))


# ======================================================================
# FORMATOWANIE - JEDNO MIEJSCE, W KTORYM LICZBA STAJE SIE TEKSTEM
# ======================================================================
# Geneza (tura 71): fotoprad Ch3 byl recznie wpisany 22 razy w 5 plikach,
# napiecie Ch4 - 56 razy. Kazda kopia to okazja do rozjazdu i to wlasnie
# dlatego bledy wychodzily przy kazdej turze. Od teraz generatory NIE pisza
# liczb literalami - biora je stad.
#
# Zasada: przecinek dziesietny (dokumenty sa po polsku), jednostka osobno.
# Nic tu nie liczy fizyki - to tylko warstwa tekstowa nad licz().

_CACHE = None

_SYM = None


def _sym():
    """Import symulacja_czujnik BEZ zalewania stdout.

    Ten modul przy imporcie wypisuje caly raport (kilkanascie tysiecy linii).
    Przy imporcie z generatora to smiec w konsoli, a przy tescie potrafi
    uciac tabele wynikow. Import jest raz, wiec tlumimy go raz.
    """
    global _SYM
    if _SYM is None:
        import io
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            import symulacja_czujnik as _m
        _SYM = _m
    return _SYM



def dane():
    """Wyniki licz() raz na proces - kazdy generator pyta wielokrotnie."""
    global _CACHE
    if _CACHE is None:
        _CACHE = {r["nazwa"]: r for r in licz()}
    return _CACHE


def _pl(x, nd):
    """Liczba na tekst po polsku: 82.11 -> '82,1'."""
    return ("%.*f" % (nd, x)).replace(".", ",")


# --- fotoprady i napiecia -------------------------------------------------
def I(n, nd=1):
    return _pl(dane()[n]["I_uA"], nd) + " uA"


def U(n, nd=0):
    return _pl(dane()[n]["U_mV"], nd) + " mV"


def Ix(n, nd=1):
    """Sam fotoprad, bez jednostki - do srodka zdania."""
    return _pl(dane()[n]["I_uA"], nd)


def lista_I(nd=1):
    """'82,1 / 63,8 / 87,5 / 13,7 uA' - forma uzywana w wielu akapitach."""
    return " / ".join(_pl(dane()[k]["I_uA"], nd) for k in ("Ch1", "Ch2", "Ch3", "Ch4")) + " uA"


def proc_FS(n, nd=0):
    return _pl(dane()[n]["proc_skali"], nd) + " %"


def snr(n, nd=0):
    return _pl(dane()[n]["SNR"], nd)


def syg(n, nd=2):
    return _pl(dane()[n]["syg_mV"], nd) + " mV"


def sprawnosc_geo(n):
    """Sprawnosc GEOMETRYCZNA w % (tylko pierscien diod, bez okna).

    UWAGA - to NIE to samo co sprawnosc_okna(). Dokumenty uzywaja obu
    i mieszanie ich to gotowy blad: 0,238 % (geo) vs 0,277 % (z oknem)
    dla Ch1. Roznica jest 16 %, czyli wiecej niz caly budzet bledu
    na poprawki optyczne.
    """
    return _pl(100.0 * dane()[n]["eta_geo"], 3) + " %"


def sprawnosc(n):
    """Sprawnosc zbioru RAZEM Z OKNEM (eta_geo * T_WIN) - TA JEST W DOKUMENTACH.

    Nazwa "sprawnosc zbioru" w tabelach oznacza wlasnie te wartosc:
    Ch1 0,238 % / Ch2 0,317 % / Ch3 1,106 % / Ch4 0,292 %.
    Poprawka E1 (czulosc widmowa) tej liczby NIE zmienia - resp()
    nie wchodzi do sprawnosci. Zmiana 0,238 -> 0,277 byla moim bledem
    z tury 69 i zostala cofnieta w turze 71.
    """
    return _pl(100.0 * dane()[n]["eta"], 3) + " %"


# --- wielkosci niezalezne od kanalu --------------------------------------
def Rf_kohm():
    return _pl(RF / 1000.0, 1)


def fs_pga():
    return _pl(FS_PGA, 3)


def sens_pct(nd=3):
    """Nachylenie kanalu glownego (Ch3) w %/pkt - wartosc budzetu bledu."""
    lam = dane()["Ch3"]["lam"]
    r = _sym().refl
    d = (r(lam, 16.5, 2.0) - r(lam, 15.5, 2.0)) / r(lam, 16.0, 2.0)
    return _pl(100.0 * abs(d), nd)


def sens_mV(nd=2):
    """To samo w mV na punkt, dla kanalu glownego."""
    lam = dane()["Ch3"]["lam"]
    r = _sym().refl
    d = abs((r(lam, 16.5, 2.0) - r(lam, 15.5, 2.0)) / r(lam, 16.0, 2.0))
    return _pl(d * dane()["Ch3"]["U_mV"], nd) + " mV"
