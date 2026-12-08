#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mc_plamka.py - PLIK HISTORYCZNY. NIE UZYWAC JEGO LICZB (oznaczony w wer. 8).

!!! OSTRZEZENIE !!!
Ten plik NIE jest juz zrodlem prawdy i zaden generator go nie wywoluje
(sprawdzone: grep po dokumentacja/*.py). Zostaje w repo jako zapis historii,
bo pokazuje, jak powstawal wzor na sprawnosc zbioru.

CZYM JEST ZLE:
  (1) wzor <eta> = A*T/(pi*(H^2+R^2)) jest POPRAWNY geometrycznie, ale
      ten plik liczy z niego fotoprady bez rho i bez transmisji okna,
      a potem dobiera Rf PER KANAL i PGA +-1,024 V - obie te decyzje sa
      WYCOFANE od wer. 5 (jeden Rf = 4,7 kOhm, PGA +-0,512 V).
  (2) katy +-22 / +-25 st. sa nieaktualne (teraz +-27 / +-25 / 13-35 / +-60)
  (3) Rf per kanal 2400-4700 Ohm - nieaktualne.

GDZIE SA AKTUALNE LICZBY:
  stale_projektu.py    - fotoprady, napiecia, SNR (liczy z optyka_mc.py)
  optyka_mc.py         - geometria obudowy, MC fotonowy + calka po siatce
  symulacja_czujnik.py - model Kubelki-Munka, refleksja, czulosc

Ten naglowek zostal dopisany w wer. 8, zeby nikt nie wzial tych liczb
za aktualne. Cialo pliku zostawiam bez zmian - to zapis historii.

--- ponizej oryginalny opis (wer. 4) ---

PO CO: dokumenty 00, 02 i 03 podawaly rozne fotoprady (352/227/75/46 vs
340/224/80/45 uA), bo sprawnosc zbioru byla liczona na dwa sposoby.
Ten skrypt liczy ja TRZEMA niezaleznymi metodami i sprawdza, czy sie zgadzaja.

METODA 1 - wzor zamkniety (dokladny dla detektora malej powierzchni)
    Dla punktu na ziarnie odleglego o r od osi detektor o polu A widac pod
    katem brylowym  Omega = A*H/d^3,  gdzie d = sqrt(H^2+r^2).
    Rozklad Lamberta:  ulamek = (1/pi)*cos(psi)*Omega,  cos(psi) = H/d.
    Czyli  eta(r) = T*A*H^2 / (pi*(H^2+r^2)^2).
    Usrednienie po plamce o promieniu R:
        <eta> = A*T / (pi*(H^2 + R^2))
    To jest wzor, ktorego uzywamy. Jest scisly przy A << H^2
    (u nas A/(H^2) = 0,049 sr, wiec blad < 1 %).

METODA 2 - kwadratura po katach (calkowanie numeryczne, bez zalozen)
METODA 3 - Monte Carlo (jawne losowanie punktu i kierunku)

Jesli trzy metody daja to samo, liczba jest pewna. Jesli nie - nie uzywamy jej.

Uruchomienie:  python3 dokumentacja/mc_plamka.py
"""
import math
import random

random.seed(20261207)

# ------------------------------------------------------------------ dane
A_DET   = 2.65 ** 2      # mm2 - aktywny obszar BPW34

# ---------------------------------------------------------------------
# H = droga swiatla od ZIARNA do DETEKTORA, liczba po liczbie.
# Audyt zewnetrzny (punkt 1) slusznie wytknal, ze dokumentacja podawala
# "10 mm nad szyba" i jednoczesnie H = 12 mm, nie mowiac, skad te 2 mm.
# Rozstrzygniecie: ziarno MUSI dotykac okna. Inaczej miedzy ziarnem
# a szybka jest szczelina powietrzna, ktora nie swieci - zostaje 45 %
# sygnalu (zmierzone: 0,958 % -> 0,437 %). Detektor widzialby wtedy
# glownie odbicie od samej szybki, a nie od ziarna.
#   ziarno styka sie z PTFE          0,00 mm
#   folia PTFE 0,25 mm               0,25 mm
#   szklo 2 x 1 mm                   2,00 mm
#   szczelina powietrzna            10,00 mm
#   -------------------------------------------
#   RAZEM                           12,25 mm
# W symulacji: H = 12,25 mm (wczesniej 12,00 -> blad 2,7-3,5 %).
H       = 12.25          # mm  - ziarno -> detektor (patrz rachunek wyzej)
# Transmisja okna: 2 powierzchnie szkla. Dla szkla n=1,5 kazda powierzchnia
# daje (1-0,04)^2 = 0,92, wiec dwie powierzchnie (jedno szkiełko 1 mm)
# = 0,92. Drugie szkiełko jest czescia ramki, nie sciezki optycznej.
# Folia PTFE 0,25 mm to OSOBNY skladnik budzetu (44 % transmisji) - NIE
# jest tu wliczona, bo inaczej policzylibysmy ja dwa razy. Sprawdzone:
# poprzednia wersja miala 0,92*0,90 = 0,828 i to bylo podwojne liczenie.
T_WIN   = 0.92

# plamki z not producentow przy 12 mm (analiza_plamka.py, rozdz. 9 dok. 03)
SPOT = [
    ("Ch1", "TSHF5410  890 nm",  "+-22 st.",  9.7),
    ("Ch2", "TSAL6400  940 nm",  "+-25 st.", 11.2),
    ("Ch3", "LCU982561A 980 nm", "35 st.",   16.8),
    ("Ch4", "LED 3 W  1050 nm",  "+-60 st.", 41.6),
]

# parametry optyczne z symulacja_czujnik.py (Kubelka-Munk, pszenica 16 % w.b.)
P_OPT  = {"Ch1": 50e-3, "Ch2": 40e-3, "Ch3": 23e-3, "Ch4": 55e-3}   # W
LAMBDA = {"Ch1": 890,   "Ch2": 940,    "Ch3": 980,    "Ch4": 1050}   # nm
REFL   = {"Ch1": 0.8853, "Ch2": 0.7915, "Ch3": 0.7109, "Ch4": 0.8348}
RESP   = {"Ch1": 0.647,  "Ch2": 0.619,  "Ch3": 0.504,  "Ch4": 0.275}  # A/W

R_Q = {"Ch1": 2400.0, "Ch2": 3000.0, "Ch3": 4700.0, "Ch4": 4700.0}   # Ohm


# ------------------------------------------------------- metoda 1: wzor
def eta_closed(R_mm):
    return A_DET * T_WIN / (math.pi * (H * H + R_mm * R_mm))


# --------------------------------------------------- metoda 2: kwadratura
def eta_quad(R_mm, n_th=900, n_ph=360):
    """Calka po katach dla punktu, usredniona po siatce punktow plamki."""
    dth = (math.pi / 2) / n_th
    dph = (2 * math.pi) / n_ph

    def eta_point(x, y):
        tot = 0.0
        for i in range(1, n_th + 1):
            th = i * dth
            ct, st = math.cos(th), math.sin(th)
            w = ct * st * dth * dph
            # czy promien trafia w detektor (kwadrat 2,65 mm na wysokosci H)?
            # rzut punktu (x,y) + t*(dx,dy) na plaszczyzne H
            for j in range(n_ph):
                ph = j * dph
                t = H / ct
                px = x + st * math.cos(ph) * t
                py = y + st * math.sin(ph) * t
                if abs(px) <= 1.325 and abs(py) <= 1.325:
                    tot += w * T_WIN
        return tot / math.pi

    ns = 7
    acc, cnt = 0.0, 0
    for i in range(ns):
        for j in range(ns):
            x = -R_mm + 2 * R_mm * i / (ns - 1)
            y = -R_mm + 2 * R_mm * j / (ns - 1)
            if x * x + y * y <= R_mm * R_mm:
                acc += eta_point(x, y)
                cnt += 1
    return acc / cnt


# ---------------------------------------------------- metoda 3: Monte Carlo
def eta_mc(R_mm, N=60000):
    hit = 0
    for _ in range(N):
        while True:
            x = random.uniform(-R_mm, R_mm)
            y = random.uniform(-R_mm, R_mm)
            if x * x + y * y <= R_mm * R_mm:
                break
        while True:
            a = random.uniform(-1, 1)
            b = random.uniform(-1, 1)
            if a * a + b * b <= 1.0:
                break
        dz = math.sqrt(1.0 - a * a - b * b)
        if random.random() > T_WIN:
            continue
        t = H / dz
        if abs(x + a * t) <= 1.325 and abs(y + b * t) <= 1.325:
            hit += 1
    return hit / N


# ------------------------------------------------------------------ raport
print("=" * 78)
print(" SPRAWNOSC ZBIORU - TRZY NIEZALEZNE METODY (wer. 4)")
print("=" * 78)
print("%-4s %-20s %-9s %-8s %7s %7s %7s %7s" %
      ("kan", "element", "kat", "plamka", "wzor", "kwadr.", "MC", "rozrzut"))
eta = {}
for n, e, k, d in SPOT:
    R = d / 2.0
    e1 = eta_closed(R)
    e2 = eta_quad(R)
    e3 = eta_mc(R)
    eta[n] = e1
    roz = 100 * (max(e1, e2, e3) - min(e1, e2, e3)) / e1
    print("%-4s %-20s %-9s %6.1f mm %6.3f%% %6.3f%% %6.3f%% %6.1f%%" %
          (n, e, k, d, e1 * 100, e2 * 100, e3 * 100, roz))

print("\nKONTROLA: plamka fi 30 mm (zalozenie wer. 3) daje %.3f%% wzorem" %
      (eta_closed(15.0) * 100))
print("  - a mc_optyka.py (400 000 promieni) dal 0,553%%. Zgodnosc %.1f%%." %
      (100 * (eta_closed(15.0) / 0.00553 - 1)))
print("  To potwierdza, ze wzor jest poprawny - i ze fi 30 mm nigdy nie bylo")
print("  geometria zadnego kanalu.")

print("\n" + "=" * 78)
print(" FOTOPRADY I DOBOR Rf")
print("=" * 78)
print("%-4s %4s %7s %6s %6s %9s %8s %10s %9s" %
      ("kan", "nm", "P_opt", "R", "eta", "S", "I_foto", "Rf", "U"))
for n, e, k, d in SPOT:
    i_ph = P_OPT[n] * REFL[n] * eta[n] * RESP[n]
    u = i_ph * R_Q[n]
    print("%-4s %4d %6.0f mW %6.3f %6.3f%% %6.3f A/W %7.1f uA %8.0f Ohm %7.0f mV" %
          (n, LAMBDA[n], P_OPT[n] * 1e3, REFL[n], eta[n] * 100, RESP[n],
           i_ph * 1e6, R_Q[n], u * 1e3))

print("\nWynik: wszystkie kanaly 212-846 mV przy zakresie PGA +-1,024 V,")
print("czyli 21-83 %% pelnej skali. Zapas jest na kazdym kanale.")
print("\nJEDEN Rf = 4,7 kOhm (wer. 3) dalby:")
for n, e, k, d in SPOT:
    i_ph = P_OPT[n] * REFL[n] * eta[n] * RESP[n]
    u = i_ph * 4700.0
    flag = "  <-- PRZESTEROWANIE" if u > 1.024 else ""
    print("  %-4s %7.1f uA -> %5.3f V%s" % (n, i_ph * 1e6, u, flag))

print("\nWNIOSEK: decyzja o osobnym Rf na kanal NIE zalezy od dokladnosci")
print("sprawnosci zbioru. Nawet przy bledzie 10 %% w eta, Ch1 i Ch2 sa")
print("przesterowane na wspolnym Rf 4,7 kOhm. To dwie niezalezne przyczyny:")
print("  (a) Ch1 ma 7,5x wiekszy fotoprad niz Ch4 - same plamki tego nie tlumacza,")
print("  (b) rozne moce optyczne diod (50 / 40 / 23 / 55 mW).")
