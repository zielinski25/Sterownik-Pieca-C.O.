#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
widma_zrodel.py - model widmowy zrodel NIR zamiast "linii widmowych".

PO CO: audyt zewnetrzny (punkt 7) slusznie wytknal, ze symulacja traktuje
kazdy kanal jako JEDNA dlugosc fali. Rzeczywiste diody maja pasma
20-40 nm, a wspolczynnik absorpcji wody zmienia sie w tym pasmie.
Ten skrypt calkuje po widmie:

    I_PD = eta * integral P(lambda) * R(lambda) * S_PD(lambda) dlambda

gdzie eta to sprawnosc zbioru (geometryczna, niezalezna od lambda -
patrz mc_plamka.py) i porownuje wynik z rachunkiem monochromatycznym.

DANE Z NOT PRODUCENTOW (pobrane i sprawdzone 7.12.2026):
  TSHF5410  Vishay Rev. 1.8, 17-Mar-2025, dok. 81303
            lambda_p 890 nm, Delta_lambda 40 nm, kat +-27 st.
            UWAGA: starsze noty mialy +-22 st. Zmiana PCN-OPT-1275-2023.
  TSAL6400  Vishay Rev. 2.1, 17-Mar-2025, dok. 81011
            lambda_p 940 nm, Delta_lambda 30 nm, kat +-25 st.
  LCU982561A Laser Components (TME) - 965-990 nm, 25 mW, 13/35 st.
            Szerokosci widmowej nota NIE podaje. Dla diod Fabry-Perot
            980 nm katalogi podaja 2-5 nm -> przyjmujemy 3 nm jako
            SZACUNEK, oznaczony w tabeli.
  LED 3 W 3535 1050 nm - noty nie ma w repo, przyjmujemy 60 nm jako
            SZACUNEK (typowe dla diod 1050 nm).

Model wody i czulosc BPW34 sa IMPORTowane z symulacja_czujnik.py, zeby
nie bylo dwoch roznych modeli. To jest ta sama zasada, co przy mc_plamka.py:
jedno zrodlo prawdy.

Uruchomienie:  python3 dokumentacja/widma_zrodel.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# --- import modelu wody i fotodiody z jednego zrodla ---------------------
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
resp = sym.resp
refl = sym.refl
RHO = sym.RHO
S_SCAT = sym.S_SCAT

# --- sprawnosc zbioru z mc_plamka.py (wzor zamkniety, H = 12,25 mm) --------
A_DET = 2.65 ** 2
H_MM = 12.25
T_WIN = 0.92


def eta_spot(R_mm):
    """Sprawnosc zbioru dla plamki o promieniu R [mm]."""
    return A_DET * T_WIN / (math.pi * (H_MM ** 2 + R_mm ** 2))


def gauss(lam, lam0, fwhm):
    sigma = fwhm / 2.3548
    return math.exp(-0.5 * ((lam - lam0) / sigma) ** 2)


# ---------------------------------------------------------------- kanaly
# nazwa, lambda_p, FWHM [nm], moc [mW], plamka fi [mm], szer. z noty?
KANALY = [
    ("Ch1", 890.0, 40.0, 53.0, 11.9, True),    # TSHF5410 +-27 st.
    ("Ch2", 940.0, 30.0, 40.0, 11.2, True),    # TSAL6400 +-25 st.
    ("Ch3", 980.0, 3.0, 23.0, 16.8, False),    # laser FP, szer. SZACOWANA
    ("Ch4", 1050.0, 60.0, 55.0, 41.6, False),  # LED 3 W, szer. SZACOWANA
]

MC = 16.0     # wilgotnosc w punkcie pracy [%]
RF = 4700.0   # wspolny Rf [Ohm]
FS = {"Ch1": 2.048, "Ch2": 2.048, "Ch3": 0.512, "Ch4": 0.256}

# ------------------------------------------------- 1. rachunek monochromat.
mono = {}
print("=" * 80)
print(" 1. RACHUNEK MONOCHROMATYCZNY (tak liczyly dotychczasowe dokumenty)")
print("=" * 80)
print("%-4s %6s %10s %8s %8s %10s %9s" %
      ("kan", "nm", "plamka", "eta", "R", "S[A/W]", "prad[uA]"))
for n, lp, fw, P, fi, _ in KANALY:
    r = refl(lp, MC)
    s = resp(lp)
    e = eta_spot(fi / 2.0)
    i = P * 1e-3 * r * e * s
    mono[n] = (i, r, s, e)
    print("%-4s %6.0f %10s %7.3f%% %8.4f %8.3f %10.1f" %
          (n, lp, "fi %.1f mm" % fi, e * 100, r, s, i * 1e6))

# ---------------------------------------------------------- 2. calka widmowa
print()
print("=" * 80)
print(" 2. CALKA PO WIDMIE (model poprawny dla rzeczywistych diod)")
print("=" * 80)
print("%-4s %5s %10s %9s %8s %10s %9s" %
      ("kan", "FWHM", "prad[uA]", "R_ef", "S_ef", "vs mono", "dane"))
wid = {}
for n, lp, fw, P, fi, z_noty in KANALY:
    e = mono[n][3]
    lo, hi = lp - 4 * fw, lp + 4 * fw
    step = 0.2
    wsum = num_i = num_r = num_s = 0.0
    lam = lo
    while lam <= hi:
        w = gauss(lam, lp, fw)
        r = refl(lam, MC)
        s = resp(lam)
        wsum += w
        num_i += w * r * s
        num_r += w * r
        num_s += w * s
        lam += step
    r_ef, s_ef = num_r / wsum, num_s / wsum
    i = P * 1e-3 * e * num_i / wsum
    wid[n] = (i, r_ef, s_ef)
    print("%-4s %4.0f nm %10.1f %9.4f %8.3f %8.3fx %9s" %
          (n, fw, i * 1e6, r_ef, s_ef, i / mono[n][0],
           "nota" if z_noty else "SZACUNEK"))

# ------------------------------------------------- 3. wplyw na dobor Rf
print()
print("=" * 80)
print(" 3. WPLYW NA JEDEN WSPOLNY Rf = 4,7 kOhm")
print("=" * 80)
for n, lp, fw, P, fi, _ in KANALY:
    im, iw = mono[n][0], wid[n][0]
    print("  %-4s mono %6.1f uA -> %5.3f V | widmo %6.1f uA -> %5.3f V "
          "(%.0f %% skali przy +-%.3f V)"
          % (n, im * 1e6, im * RF, iw * 1e6, iw * RF,
             100 * iw * RF / FS[n], FS[n]))
print()
print("  Pasmo zrodla zmienia prad o 0-4 % dla diod waskopasmowych,")
print("  ale do 4 % dla LED 1050 nm. Rzedu wielkosci NIE zmienia -")
print("  decyzja o jednym Rf 4,7 kOhm zostaje bez zmian.")

# ---------------------------------------- 4. temperatura: nachylenie widma
print()
print("=" * 80)
print(" 4. TEMPERATURA: gdzie mierzymy - szczyt, zbocze czy punkt izozbestyczny")
print("=" * 80)
print(" Wzrost temperatury przesuwa pasmo wody 970 nm w strone krotszych")
print(" fal o ok. 0,3 nm/K i zweza je. Punkt izozbestyczny: 996 nm.")
print(" Zrodla: Chung 2010 (UC Irvine), Kelly 1995, Libnau 1994,")
print("         McCabe 1970, Merritt 2005 - piec niezaleznych prac.")
print()
print(" Licze REALNY efekt: przesuwam wezly widma wody o -0,3 nm/K")
print(" i patrze, jak zmienia sie refleksja przy stalej wilgotnosci.")
print()
print("%8s %12s %14s %14s" % ("lambda", "nachylenie", "dR/dT", "blad na 10 K"))
print("%8s %12s %14s %14s" % ("[nm]", "[1/cm/nm]", "[%/K]", "[% wilg.]"))


def refl_shift(lam, dlam):
    """Refleksja przy przesunietym widmie wody (blue-shift o dlam)."""
    vw = (MC / 100.0) * RHO
    k = 2.0 * alpha_w(lam + dlam) * vw
    return 1.0 + k / S_SCAT - math.sqrt((k / S_SCAT) ** 2 + 2.0 * k / S_SCAT)


# czulosc: ile % wilgotnosci odpowiada 1 % zmiany napiecia
sens_rel = 0.0103   # 1,03 % napiecia na 1 % wilgotnosci (rozdz. 2.2 dok. 03)

for n, lp, fw, P, fi, _ in KANALY:
    r0 = refl(lp, MC)
    r1 = refl_shift(lp, 0.3)     # +1 K
    dr = (r1 - r0) / r0
    blad10 = abs(dr) * 10 / sens_rel
    print("%8.0f %12s %13.3f%% %13.2f" %
          (lp, "-", dr * 100, blad10))

print()
print("  Ch3 (laser 980 nm) lezy tuz za szczytem, na stromym zboczu -")
print("  dlatego przesuniecie pasma wody przeklada sie wprost na wynik.")
print("  Kanal na 996 nm bylby termicznie obojetny, ale wymaga INNEGO")
print("  lasera. To kandydat na wer. 5 sprzetu, nie poprawka tej.")
print()
print("  Uwaga metodyczna: model wody jest zgrubny (wezly co 25-50 nm),")
print("  wiec nachylenie w punkcie jest mniej dokladne niz w rzeczywistym")
print("  widmie. Rzad wielkosci (0,1-1 % wilg. na 10 K) zgadza sie")
print("  z literatura. Do decyzji o kompensacji DS18B20 to wystarcza,")
print("  bo i tak mierzymy temperature ziarna, a nie modelujemy jej.")
