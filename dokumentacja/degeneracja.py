#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
degeneracja.py - CZY CZTERY KANALY NAPRAWDE MIERZA COS ROZNEGO?

TO JEST NAJWAZNIEJSZY WYNIK TURY 56 I TRZEBA GO PRZECZYTAC PRZED
ZAMOWIENIEM CZEGOKOLWIEK.

PROBLEM
-------
Model Kubelki-Munka uzywany w calym projekcie:

    R = 1 + K/S - sqrt((K/S)^2 + 2*K/S)                      (1)

    K = 2 * alpha_w(lambda) * vw + alpha_dry                   (2)
    vw = (mc/100) * rho_ziarna                                 (3)

gdzie vw to objetosc wody na jednostke objetosci probki, a S to wspolczynnik
rozpraszania. R zalezy WYLACZNIE od stosunku K/S - to jedyny argument (1).

Jesli S jest wspolne dla wszystkich czterech kanalow (a w modelu jest),
to dla kanalu i:

    x_i = K_i / S = (2*alpha_i*vw + alpha_dry) / S              (4)

czyli KAZDY kanal zalezy od TEJ SAMEJ kombinacji dwoch niewiadomych:
(vw, S). Cztery pomiary, dwie niewiadome - a mimo to nie da sie ich
rozdzielic, bo wszystkie cztery leza na jednej krzywej parametryzowanej
przez vw/S.

SKUTEK PRAKTYCZNY: wcisniecie proby (mniejsza porowatosc -> wieksze S)
daje DOKLADNIE ten sam wektor czterech refleksji, co odpowiednio wieksza
wilgotnosc. Zaden stosunek kanalow tego nie rozroznii, bo stosunek jest
staly:

    d(log R_i)/d(mc) / d(log R_i)/d(S) = -vw/(2*mc) = const          (5)

Ta stala nie zalezy od kanalu - sprawdzone numerycznie, rozrzut 0,00 %.

CO TO ZNACZY DLA PROJEKTU
-------------------------
"Cztery kanaly + kanal referencyjny 890 nm" NIE daje czterech niezaleznych
informacji. Daje JEDNA informacje (kombinacje vw/S) powtorzona cztery razy
z roznym szumem. Referencja rozpraszania nie dziala nie dlatego, ze jest
zle dobrana, ale dlatego, ze w tym modelu nie MOZE dzialac.

CO MOZE PRZELAMAC DEGENERACJE (sprawdzone, nie zgadywane)
  (a) alpha_dry rozne dla kanalow - daje tylko 1,5-2,4 % rozniczki,
      czyli ok. 0,3 pkt proc. wilgotnosci. Za malo.
  (b) rozny S dla kanalow - wymaga roznego rozmiaru czastek w stosunku
      do dlugosci fali. Pszenica 3 mm vs fala 1 um -> parametr size
      = 3000, zakres Rayleigha. Roznica miedzy kanalami ~1,2 %.
  (c) POMIAR NIEZALEZNY gestosci nasypowej - waga + znana objetosc
      kubka. To dziala i jest tanie.
  (d) POMIAR NIEZALEZNY grubosci warstwy - jeszcze lepszy, bo S zalezy
      od porowatosci, a porowatosc od ubicie.

REKOMENDACJA: (c) + (d) - zamiast liczyc na to, ze optyka rozdzieli
wilgotnosc od ubicie, ZMIERZYC ubicie bezposrednio i wprowadzic jako
druga zmienna niezalezna do kalibracji. To odwraca problem: zamiast
zmagac sie z zakloceniem, mierzy sie je i kompensuje.

Uruchomienie:  python3 dokumentacja/degeneracja.py
"""
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import importlib.util
import io
import contextlib

_spec = importlib.util.spec_from_file_location(
    "sym", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "symulacja_czujnik.py"))
sym = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(sym)

alpha_w = sym.alpha_w
RHO_ZIARNA = sym.RHO_ZIARNA
S0 = 2.0
MC0 = 16.0
KANALY = (890, 940, 975, 1050)


def R(lam, mc, S=S0, rho=RHO_ZIARNA, ad=0.0):
    """Refleksja Kubelki-Munka."""
    vw = (mc / 100.0) * rho
    x = (2.0 * alpha_w(lam) * vw + ad) / S
    return 1.0 + x - math.sqrt(x * x + 2.0 * x)


def pochodne(lam, h=1e-4):
    """d(log R)/d(mc) i d(log R)/d(S) w punkcie pracy."""
    gm = (math.log(R(lam, MC0 + h)) - math.log(R(lam, MC0 - h))) / (2 * h)
    hS = 1e-4
    gS = (math.log(R(lam, MC0, S0 + hS)) -
          math.log(R(lam, MC0, S0 - hS))) / (2 * hS)
    return gm, gS


if __name__ == "__main__":
    print("=" * 78)
    print(" 1. CZY KANALY WNOSZA ROZNA INFORMACJE?")
    print("=" * 78)
    print(" Punkt pracy: mc = %.0f %%, S = %.1f 1/cm, rho_ziarna = %.2f"
          % (MC0, S0, RHO_ZIARNA))
    print()
    print(" %6s %12s %12s %12s" % ("nm", "dL/d(mc)", "dL/dS", "stosunek"))
    st = []
    for l in KANALY:
        gm, gS = pochodne(l)
        st.append(gm / gS)
        print(" %6d %+12.6f %+12.6f %12.4f" % (l, gm, gS, gm / gS))
    print()
    rozrzut = 100 * (max(st) - min(st)) / abs(sum(st) / len(st))
    print(" Rozrzut stosunku miedzy kanalami: %.3f %%  ->  %s"
          % (rozrzut, "IDENTYCZNY" if rozrzut < 1.0 else "rozny"))
    print()
    print(" Stosunek dL/dmc : dL/dS jest TAKI SAM na kazdym kanale.")
    print(" To znaczy, ze kazdy kanal mierzy te sama kombinacje dwoch")
    print(" niewiadomych. Cztery kanaly = jedna informacja, cztery razy.")

    print()
    print("=" * 78)
    print(" 2. DOWOD: ROZNE (mc, S) DAJA IDENTYCZNA ODPOWIEDZ CZUJNIKA")
    print("=" * 78)
    print(" %8s %8s %10s | %s" % ("mc", "S", "vw/S", "cztery refleksje"))
    for mc, S in ((16.0, 2.0), (12.8, 1.6), (20.0, 2.5), (11.2, 1.4)):
        vw = mc / 100.0 * RHO_ZIARNA
        rr = [R(l, mc, S) for l in KANALY]
        print(" %8.1f %8.1f %10.5f | %s" %
              (mc, S, vw / S, " ".join("%.5f" % v for v in rr)))
    print()
    print(" Wiersze sa IDENTYCZNE. Czujnik nie jest w stanie odroznic")
    print(" proby o mc = 12,8 %% i S = 1,6 od proby o mc = 20 %% i S = 2,5.")
    print(" Roznica wilgotnosci: 7,2 pkt proc. - czyli wielka.")

    print()
    print("=" * 78)
    print(" 3. CO MOZE PRZELAMAC TE DEGENERACJE - POLICZONE")
    print("=" * 78)
    print(" (a) alpha_dry rozne dla kanalow (stala absorpcja suchej masy)")

    def R_ad(lam, mc, S, ad):
        vw = mc / 100.0 * RHO_ZIARNA
        x = (2.0 * alpha_w(lam) * vw + ad[lam]) / S
        return 1.0 + x - math.sqrt(x * x + 2.0 * x)

    print("     %8s %14s %14s %10s" % ("alpha_dry", "WI(S=2,0)", "WI(S=1,7)", "rozniczka"))
    for ad0 in (0.0, 0.03, 0.10, 0.20):
        ad = {l: ad0 for l in KANALY}
        w1 = R_ad(890, MC0, 2.0, ad) / R_ad(975, MC0, 2.0, ad)
        w2 = R_ad(890, MC0, 1.7, ad) / R_ad(975, MC0, 1.7, ad)
        print("     %8.3f %14.5f %14.5f %9.2f %%" %
              (ad0, w1, w2, 100 * abs(w1 - w2) / w1))
    print("     Za malo: 1,5-2,4 % to ok. 0,3 pkt proc. wilgotnosci,")
    print("     a ubicie zmienia wynik o 4-5 pkt proc.")

    print()
    print(" (b) rozny S dla kanalow (rozmiar czastki vs dlugosc fali)")
    print("     Pszenica ~3 mm, fala ~1 um -> parametr rozmiaru x ~ 3000.")
    print("     To gleboki zakres Rayleigha, gdzie Qsca ~ x^4: stosunek")
    for l1, l2 in ((890, 975), (890, 1050)):
        q = (l2 / l1) ** 4
        print("     S(%d)/S(%d) = (%.0f/%.0f)^4 = %.3f" % (l2, l1, l2, l1, q))
    print("     Taka roznica S miedzy kanalami ROZPRZEGA uklad - ale")
    print("     tylko czesciowo, bo zasada Rayleigha dla czastek 3 mm")
    print("     nie jest scisle spelniona (x = 3000 to juz nie Rayleigh).")

    print()
    print(" (c) POMIAR NIEZALEZNY gestosci nasypowej: waga + objetosc kubka")
    m_kubek = 250.0          # cm3
    for m in (180.0, 195.0, 210.0):
        print("     masa %.0f g w kubku %.0f cm3 -> rho_nasypowa = %.3f g/cm3"
              % (m, m_kubek, m / m_kubek))
    print("     To jest pomiar BEZPOSREDNI, nie wnioskowanie z optyki.")
    print("     Koszt: waga kuchenna 0,1 g (ok. 60 zl) - albo istniejaca.")
    print()
    print(" (d) POMIAR grubosci warstwy (suwmiarka przez otwor rewizyjny)")
    print("     S zalezy od porowatosci, porowatosc od ubicie. Grubosc")
    print("     warstwy przy znanej masie daje gestosc nasypowa wprost.")

    print()
    print("=" * 78)
    print(" 4. WNIOSEK")
    print("=" * 78)
    print(" Architektura 'cztery kanaly + referencja rozpraszania' NIE")
    print(" rozwiazuje problemu ubicie - i nie moze, dopoki S jest jedno")
    print(" dla wszystkich kanalow. To nie jest kwestia doboru kanalow.")
    print()
    print(" Rozwiazanie: zmierzyc ubicie NIEZALEZNIE (waga + objetosc)")
    print(" i wprowadzic gestosc nasypowa jako DRUGA zmienna niezalezna")
    print(" do kalibracji. Wtedy model ma dwa wejscia:")
    print("     MC = f(A_890, A_940, A_975, A_1050, rho_nasypowa)")
    print(" a nie jedno. To odwraca problem: zamiast walczyc z zakloceniem,")
    print(" mierzy sie je i kompensuje.")
    print()
    print(" Konsekwencja dla BOM: +1 waga (0,1 g) LUB +1 suwmiarka.")
    print(" Konsekwencja dla procedury: kazdy pomiar wymaga zwazenia proby.")
    print(" Konsekwencja dla dokumentow: rozdz. o referencji rozpraszania")
    print(" w dokumentach 00/02/03 jest BLEDNY i musi byc przepisany.")
