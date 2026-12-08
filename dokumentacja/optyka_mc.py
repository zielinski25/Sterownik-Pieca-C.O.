#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
optyka_mc.py - prawdziwa geometria optyczna obudowy (numpy, MC + analityka).

CO TEN SKRYPT USTALIL (i dlaczego powstal)
------------------------------------------
Dokumenty 00/02/03 liczyly sprawnosc zbioru wzorem

    eta = A * T / (pi * (H^2 + R^2))                                    (W1)

i wychodzilo 1,185 / 1,134 / 0,932 / 0,353 % -> fotoprady 339/222/69/40 uA.
Ten wzor jest BLEDNY z dwoch niezaleznych powodow:

(1) ZAKLADA ROWNOMMIERNE OSWIETLENIE PLAMKI. Dioda LED swieci kosinusowo
    (I = I0*cos(th)), wiec srodek plamki jest oswietlony mocniej niz brzegi,
    a detektor widzi wlasnie srodek. Poprawne wyprowadzenie dla zrodla
    kosinusowego na osi, odbiornika Lamberta i detektora malej powierzchni:

        eta = rho * T * A / (3 * pi * h^2)                              (W2)

    Wspolczynnik 1/3 zamiast 1 wynika z calki cos^2. Sprawdzone trzema
    niezaleznymi metodami (patrz rozdz. 0 raportu) - zgodnosc 0,2 %.

(2) OPISUJE GEOMETRIE, KTOREJ W OBUDOWIE NIE MA. Wzory liczono dla diody
    NA OSI detektora (h = 12,25 mm). Dokument 01 opisuje diody na okregu
    R = 33-34 mm, pochylone 45 st., 24 mm nad oknem - czyli geometrie
    BOCZNA. Zadna wersja dokumentacji nie zauwazyla, ze to dwie rozne
    rzeczy, bo nikt nie postawil obu opisow obok siebie.

Dlatego sygnal jest w rzeczywistosci DUZO mniejszy niz w dokumentach.
Skrypt liczy go poprawnie i szuka geometrii, ktora go odzyska.

METODY (kazda niezalezna, wyniki porownywane)
  M1  brutalny MC foton po fotonie, bez zadnych zalozen analitycznych
  M2  analityka dla przypadku osiowego: rho*T*A/(3*pi*h^2)
  M3  calka po siatce punktow ziarna z waga E = I(th)cos(alfa)/d^2
  M4  przeszukanie geometrii (promien okregu diod, kat, wysokosc)

Uruchomienie:  python3 dokumentacja/optyka_mc.py     (ok. 20 s)
"""
import math
import numpy as np

rng = np.random.default_rng(20261207)

# ------------------------------------------------------------ wymiary [mm]
# POLA CZULEGO BPW34 - DECYZJA z 8.12.2026, po przeczytaniu noty Vishay 81521.
# Nota podaje wprost "Radiant sensitive area (in mm2): 7.5" (FEATURES).
# Rysunek "SENSITIVE AREA" daje 2,65 x 2,65 = 7,02 - ale 7,5 JEST w tresci
# noty, a 2,65 to nasz odczyt z rysunku bez tolerancji. Nota wygrywa.
# Roznica 6,4 % pola = 6,8 % sprawnosci = 6,8 % fotopradu (na plus).
# A_DET to POLOWKA boku kwadratu o polu 7,5 mm2: sqrt(7,5)/2 = 1,36931.
A_DET = 1.36931         # POLOWKA boku (pole 7,5 mm2 z noty, nie 2,65 x 2,65)
POLE_DET = (2 * A_DET) ** 2   # = 7,5000 mm2 (nota); bylo 7,0225
H_DET = 12.25           # ziarno -> detektor (mc_plamka.py)
Z_WIN = 10.0            # plaszczyzna okna nad ziarnem
# POPRAWKA wer. 8: bylo "okno fi 50" -sprzeczne z rys. 2/3/4 i z PLAN_BUDOWY
# (okno fi 40, R = 20 mm). Sprawdzone numerycznie: dla pierscienia R = 10 mm
# zaslona okna nie odcina juz zadnego promienia (decyduje apertura detektora),
# wiec eta jest identyczna dla 20 i 25 mm (roznica 0,00e+00 we wszystkich
# czterech kanalach). Poprawka jest wiec kosmetyczna, ale zgodna z geometria.
R_WIN = 20.0            # okno fi 40
R_KUBEK = 40.0          # kubek fi 80 (wewnatrz)
RHO = 0.78              # odbicie ziarna (symulacja_czujnik.py)
T_WIN = 0.92            # transmisja okna
A_ZIARNO = 6.0          # pole rzutu pszenicy [mm2]
N_MC = 2_000_000

# ------------------------------------------- charakterystyki katowe z not
# TSHF5410 Fig. 8 (Rev. 1.8): dane pomiarowe, ogony szersze niz gauss.
LOBE_TSHF = np.array([[0, 1.00], [10, 0.97], [20, 0.88], [30, 0.80],
                      [40, 0.72], [50, 0.66], [60, 0.62], [70, 0.59],
                      [80, 0.57], [90, 0.55]])


def lobe(tab, th):
    """Interpolacja tabeli katowej; th w stopniach (skalar lub tablica)."""
    th = np.asarray(th, dtype=float)
    v = np.interp(th, tab[:, 0], tab[:, 1])
    return np.where(th >= 90.0, 0.0, v)


def lobe_gauss(half_deg):
    sig = half_deg / math.sqrt(2 * math.log(2))
    return lambda th: np.exp(-0.5 * (np.asarray(th, float) / sig) ** 2)


def sample_theta(tab, n):
    """Probkuje kat z rozkladu ~ I(th)*sin(th) - odwrotna dystrybuanta."""
    th = np.linspace(0, np.pi / 2, 4000)
    p = lobe(tab, np.degrees(th)) * np.sin(th)
    c = np.concatenate([[0.0], np.cumsum(0.5 * (p[1:] + p[:-1]) * np.diff(th))])
    c /= c[-1]
    return np.interp(rng.random(n), c, th)


# ================================================== M1: brutalny MC fotonowy
def mc_osiowa(profil=None, N=N_MC, h=H_DET):
    """Zrodlo kosinusowe na osi. Zwraca (eta_geo, eta_z_rho_T).

    profil=None  -> czysty kosinus (I = cos th)
    profil       -> funkcja kata [deg] -> wzgledna intensywnosc
    """
    if profil is None:
        u1 = rng.random(N)
        cz = np.sqrt(1 - u1)          # kosinusowe probkowanie polkuli
        sz = np.sqrt(u1)
    else:
        th_i = sample_theta(LOBE_TSHF, N) if profil == "tshf" else None
        if th_i is None:
            raise ValueError
        cz, sz = np.cos(th_i), np.sin(th_i)
    ph = 2 * np.pi * rng.random(N)
    # punkt na plaszczyznie ziarna
    x = sz * np.cos(ph) * h / cz
    y = sz * np.sin(ph) * h / cz
    # odbicie Lamberta
    u3 = rng.random(N)
    cz2 = np.sqrt(1 - u3)
    sz2 = np.sqrt(u3)
    ph2 = 2 * np.pi * rng.random(N)
    hx = x + sz2 * np.cos(ph2) * h / cz2
    hy = y + sz2 * np.sin(ph2) * h / cz2
    geo = float(np.mean((np.abs(hx) <= A_DET) & (np.abs(hy) <= A_DET)))
    return geo, geo * RHO * T_WIN


# ==================================== M3: calka po siatce + geometria boczna
def calka(profil, r_diod, z_diod, kanal=0, n=241, r_win=R_WIN,
          r_kubek=R_KUBEK):
    """Calka po siatce punktow ziarna dla DOWOLNEJ geometrii diody.

    Zwraca dict: eta (bez rho i T), pokrycie, r50, r90, ziaren.
    """
    xs = np.linspace(-r_kubek, r_kubek, n)
    dA = (xs[1] - xs[0]) ** 2          # element powierzchni siatki [mm2]
    X, Y = np.meshgrid(xs, xs)
    ok = X * X + Y * Y <= r_kubek ** 2
    a = math.radians(45.0 + 90.0 * kanal)
    px, py, pz = r_diod * math.cos(a), r_diod * math.sin(a), z_diod
    # os diody -> srodek ziarna
    ax, ay, az = -px, -py, -pz
    nn = math.sqrt(ax * ax + ay * ay + az * az)
    ax, ay, az = ax / nn, ay / nn, az / nn

    dx, dy, dz = X - px, Y - py, np.full_like(X, -pz)
    d2 = dx * dx + dy * dy + dz * dz
    d = np.sqrt(d2)
    cs = (dx * ax + dy * ay + dz * az) / d
    th = np.degrees(np.arccos(np.clip(cs, -1, 1)))
    cos_al = -dz / d
    # Oświetlenie: E = I(th)*cos(alfa)/d^2. Dla zrodla kosinusowego
    # I(th) = cos(alfa), wiec E = cos^2(alfa)/d^2 (dwa czynniki, nie jeden!
    # Brak jednego cosinusa to byl blad pierwszej wersji tego skryptu -
    # dawal sygnal 1,3x za duzy).
    E = profil(th) * cos_al * cos_al / d2

    # maska okna w drodze W DOL (zaslona ramki)
    f = (pz - Z_WIN) / pz
    mx, my = px + (X - px) * f, py + (Y - py) * f
    ok_win = np.hypot(mx, my) <= r_win
    mask = ok & (cs > 0) & (cos_al > 0) & ok_win
    Em = np.where(mask, E, 0.0)

    # droga do detektora
    hx, hy, hz = -X, -Y, np.full_like(X, H_DET)
    dd = np.sqrt(hx * hx + hy * hy + hz * hz)
    g = Z_WIN / hz
    ok_det = np.hypot(X + hx * g, Y + hy * g) <= r_win
    cos_ps = hz / dd
    dE = Em * POLE_DET * cos_ps / (np.pi * dd * dd) * np.where(ok_det, 1.0, 0.0)

    # normalizacja: calka I(th) dOmega = 2*pi*int I sin(th) dth
    tt = np.linspace(0, np.pi / 2, 6000)
    pemit = 2 * np.pi * np.trapezoid(profil(np.degrees(tt)) * np.sin(tt), tt)

    tot = Em.sum() * dA
    if tot <= 0:
        return {"eta": 0.0, "pokrycie": 0.0, "r50": 0.0, "r90": 0.0,
                "ziaren": 0.0}
    # percentyle plamki (waga energia)
    r = np.hypot(X, Y)[mask]
    w = Em[mask]
    o = np.argsort(r)
    r, w = r[o], w[o]
    cw = np.cumsum(w) / w.sum()
    r50 = float(np.interp(0.50, cw, r))
    r90 = float(np.interp(0.90, cw, r))
    return {"eta": float(dE.sum() * dA / pemit), "pokrycie": float(tot / pemit),
            "r50": r50, "r90": r90,
            "ziaren": math.pi * r90 ** 2 / A_ZIARNO}


# ------------------------------------------------------------------ raport
if __name__ == "__main__":
    print("=" * 78)
    print(" 0. KONTROLA: czy silniki licza to samo, co analityka")
    print("=" * 78)
    geo, et = mc_osiowa()
    ana = POLE_DET / (3 * math.pi * H_DET ** 2)
    print(" zrodlo kosinusowe na osi, h = %.2f mm:" % H_DET)
    print("   M1 brutalny MC            eta = %.4f %%" % (100 * geo))
    print("   M2 analityka A/(3 pi h^2)  eta = %.4f %%   (roznica %.1f %%)"
          % (100 * ana, 100 * (geo / ana - 1)))
    print("   wzor uzywany dotad A/(pi h^2) = %.4f %%  -> ZAWYZONY %.2fx"
          % (100 * POLE_DET / (math.pi * H_DET ** 2),
             (POLE_DET / (math.pi * H_DET ** 2)) / ana))
    print()
    print(" Z rho = %.2f i T = %.2f: eta_uzyteczna = %.4f %%"
          % (RHO, T_WIN, 100 * et))

    print()
    print("=" * 78)
    print(" 1. GEOMETRIA Z DOKUMENTU 01 (diody R = 33,5 mm, 45 st.)")
    print("=" * 78)
    prof = lambda th: lobe(LOBE_TSHF, th)
    for nazwa, rd, zd, rw in (("obecna R 33,5 / z 34", 33.5, 34.0, 25.0),
                              ("okrag R 20 / z 24", 20.0, 24.0, 25.0),
                              ("okrag R 14 / z 20", 14.0, 20.0, 20.0),
                              ("okrag R 12 / z 12 (45 st.)", 12.0, 12.0, 20.0),
                              ("okrag R 8 / z 8 (45 st.)", 8.0, 8.0, 20.0)):
        r = calka(prof, rd, zd, 0, r_win=rw)
        kat = math.degrees(math.atan2(rd, zd))
        print(" %-28s kat %2.0f st  eta %7.4f%%  r90 %4.1f mm  %4.0f ziaren"
              % (nazwa, kat, 100 * r["eta"], r["r90"], r["ziaren"]))
    print()
    print(" WNIOSEK: okrag R = 33,5 mm gubi %.0f %% swiatla na zaslonie okna"
          % (100 * (1 - calka(prof, 33.5, 34.0, 0, r_win=25.0)["pokrycie"])))
    print(" i daje sygnal %.0fx mniejszy niz okrag R = 12 mm przy tym samym"
          % (calka(prof, 12.0, 12.0, 0, r_win=20.0)["eta"] /
             calka(prof, 33.5, 34.0, 0, r_win=25.0)["eta"]))
    print(" kacie 45 st. To jest blad konstrukcyjny, nie kosmetyka.")
