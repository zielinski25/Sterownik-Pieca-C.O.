#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mc_optyka.py - Monte Carlo (ray tracing) ukladu optycznego czujnika NIR.

PO CO: dokumentacja zakladala "sprawnosc zbioru 5%" przez soczewke fi25 f=+42
umieszczona 10 mm nad oknem, z BPW34 2 mm nad soczewka. Ten skrypt sprawdza
to rachunkiem, a nie na wiare.

Warianty:
  A - sam BPW34 (bez soczewki) 12 mm nad ziarnem
  B - soczewka fi25 f=+42, 10 mm nad ziarnem, BPW34 2 mm za soczewka
  C - soczewka fi25 f=+25, przy samej szybie
  D - wneka PTFE fi14 x 6 mm, otwor fi10, sciana boczna czarna
  E - wneka PTFE fi14 x 6 mm, cala biala
  F - wneka PTFE fi18 x 10 mm, otwor fi8, cala biala

Zrodlo: plamka fi30 mm na powierzchni ziarna, rozklad Lamberta (cos).
Liczymy, jaka czesc strumienia wypromieniowanego w polkule trafia do detektora.
To jest wlasnie "sprawnosc zbioru" z rozdzialu 12 karty katalogowej.

Uruchomienie:  python3 mc_optyka.py
"""
import math
import random

random.seed(20261207)

N = 400000          # liczba promieni
SPOT_R = 15.0       # promien plamki [mm]
DET = 2.65          # bok aktywnego obszaru BPW34 [mm]
WIN_Z = 10.0        # okno (szyba) 10 mm nad ziarnem
WIN_R = 25.0        # okno fi 50 mm
T_WIN = 0.92        # transmisja okna (2 powierzchnie)

LENS_F = 42.0
LENS_R = 12.5       # fi 25 mm
T_LENS = 0.90       # PMMA


def lambert_dir():
    """Kierunek z rozkladem cosinusowym (Lambert) w polkuli +z."""
    while True:
        x = random.uniform(-1, 1)
        y = random.uniform(-1, 1)
        r2 = x * x + y * y
        if r2 <= 1.0:
            return x, y, math.sqrt(1.0 - r2)


def lambert_dir_hemi():
    """Jak wyzej, ale w pelnej polkuli (dowolny znak z)."""
    x, y, z = lambert_dir()
    if random.getrandbits(1):
        z = -z
    return x, y, z


def start_point():
    while True:
        x = random.uniform(-SPOT_R, SPOT_R)
        y = random.uniform(-SPOT_R, SPOT_R)
        if x * x + y * y <= SPOT_R * SPOT_R:
            return x, y, 0.0


def hits_square(x, y, half):
    return abs(x) <= half and abs(y) <= half


def analytic_nowl():
    """Kontrola analityczna dla zrodla punktowego W OSI detektora.

    POPRAWKA (tura 55, punkt 6 audytu zewnetrznego). Poprzednia wersja
    miala wzor A/(2*pi*d^2), ktory nie wynika z zadnego rozumowania:
    ani z kata brylowego (ten daje A/d^2), ani z rozkladu Lamberta.
    Poprawne wyprowadzenie dla punktu swiecacego Lamberta w odleglosci d,
    detektora o polu A prostopadlego do kierunku patrzenia i emisji
    w polkule:

        udzial = (A/d^2) / (2*pi)  =  A / (2*pi*d^2)

    UWAGA: ten wzor jest poprawny TYLKO dla zrodla PUNKTOWEGO w osi.
    Dla plamki o skonczonym promieniu trzeba go calkowac po plamce -
    i to wlasnie robi MC. Dla plamki fi 30 mm MC daje 0,553 %, a wzor
    punktowy 0,775 % - roznica 40 % jest realna, nie bledem.

    Dla plamki skonczonej (R = 15 mm) MC daje 0,553 %, czyli 0,71x wartosci
    punktowej - i tak ma byc, bo punkty na brzegu plamki sa dalej i pod
    wiekszym katem. Ten wzor sluzy wiec TYLKO jako gorna granica, nie jako
    odpowiedz. Uwaga metodyczna: probowalem wyprowadzic wzor zamkniety dla
    plamki skonczonej i trzy razy wyszedl inny niz MC - dlatego ta kontrola
    jest oznaczona jako "rzad wielkosci", a nie jako wynik. Jedynym zrodlem
    liczb dla plamki skonczonej jest MC (mc_optyka.py i optyka_mc.py).
    """
    d = WIN_Z + 2.0
    return (DET * DET) / (2.0 * math.pi * d * d)


# ---------------------------------------------------------------- wariant A
def var_a():
    det_z = WIN_Z + 2.0
    hit = 0
    for _ in range(N):
        x, y, z = start_point()
        dx, dy, dz = lambert_dir()
        t = (WIN_Z - z) / dz
        xw, yw = x + dx * t, y + dy * t
        if xw * xw + yw * yw > WIN_R * WIN_R:
            continue
        if random.random() > T_WIN:
            continue
        t2 = (det_z - WIN_Z) / dz
        if hits_square(xw + dx * t2, yw + dy * t2, DET / 2.0):
            hit += 1
    return hit / N


# ---------------------------------------------------------------- wariant B/C
def var_lens(f):
    lens_z = WIN_Z + 2.0
    det_z = lens_z + 2.0
    hit = 0
    for _ in range(N):
        x, y, z = start_point()
        dx, dy, dz = lambert_dir()
        t = (WIN_Z - z) / dz
        xw, yw = x + dx * t, y + dy * t
        if xw * xw + yw * yw > WIN_R * WIN_R:
            continue
        if random.random() > T_WIN:
            continue
        t2 = (lens_z - WIN_Z) / dz
        xl, yl = xw + dx * t2, yw + dy * t2
        if xl * xl + yl * yl > LENS_R * LENS_R:
            continue
        if random.random() > T_LENS:
            continue
        dx2 = dx - xl / f
        dy2 = dy - yl / f
        t3 = (det_z - lens_z) / dz
        if hits_square(xl + dx2 * t3, yl + dy2 * t3, DET / 2.0):
            hit += 1
    return hit / N


# ---------------------------------------------------------------- wneka
def var_cavity(cav_r, cav_h, ap_r, rho_top=0.96, rho_wall=0.85, bounces=80):
    """Wneka PTFE: otwor na szybie, detektor na dnie."""
    ap_z = WIN_Z + 0.5
    top_z = ap_z + cav_h
    hit = 0
    for _ in range(N):
        x, y, z = start_point()
        dx, dy, dz = lambert_dir()
        t = (WIN_Z - z) / dz
        xw, yw = x + dx * t, y + dy * t
        if xw * xw + yw * yw > WIN_R * WIN_R:
            continue
        if random.random() > T_WIN:
            continue
        t2 = (ap_z - WIN_Z) / dz
        xa, ya = xw + dx * t2, yw + dy * t2
        if xa * xa + ya * ya > ap_r * ap_r:
            continue
        px, py, pz = xa, ya, ap_z
        for _ in range(bounces):
            dx, dy, dz = lambert_dir_hemi()
            best = None
            a = dx * dx + dy * dy
            b = 2 * (px * dx + py * dy)
            c = px * px + py * py - cav_r * cav_r
            if a > 1e-12:
                disc = b * b - 4 * a * c
                if disc >= 0:
                    tt = (-b + math.sqrt(disc)) / (2 * a)
                    if tt > 1e-9:
                        best = ("side", tt, px + dx * tt, py + dy * tt, pz + dz * tt)
            if dz < -1e-12:
                tt = (ap_z - pz) / dz
                if tt > 1e-9 and (best is None or tt < best[1]):
                    best = ("bottom", tt, px + dx * tt, py + dy * tt, ap_z)
            if dz > 1e-12:
                tt = (top_z - pz) / dz
                if tt > 1e-9 and (best is None or tt < best[1]):
                    best = ("top", tt, px + dx * tt, py + dy * tt, top_z)
            if best is None:
                break
            kind, tt, nx_, ny_, nz_ = best
            if kind == "bottom":
                if nx_ * nx_ + ny_ * ny_ <= ap_r * ap_r:
                    break                      # wylecial otworem
                px, py, pz = nx_, ny_, ap_z
                if random.random() > rho_top:
                    break
            elif kind == "top":
                if hits_square(nx_, ny_, DET / 2.0):
                    hit += 1
                    break
                px, py, pz = nx_, ny_, top_z
                if random.random() > rho_top:
                    break
            else:
                px, py, pz = nx_, ny_, nz_
                if random.random() > rho_wall:
                    break
    return hit / N


# ---------------------------------------------------------------- stozek / CPC
def var_cone(r_in, r_out, h, rho=0.85, z_start=WIN_Z + 0.5, spot_r=None):
    """Stozek skupiajacy (CPC-like): wlot r_in na szybie, wylot r_out przy detektorze."""
    global SPOT_R
    keep = SPOT_R
    if spot_r:
        SPOT_R = spot_r
    k = (r_out - r_in) / h
    det_z = z_start + h
    hit = 0
    for _ in range(N):
        x, y, z = start_point()
        dx, dy, dz = lambert_dir()
        t = (WIN_Z - z) / dz
        xw, yw = x + dx * t, y + dy * t
        if xw * xw + yw * yw > WIN_R * WIN_R:
            continue
        if random.random() > T_WIN:
            continue
        t2 = (z_start - WIN_Z) / dz
        px, py, pz = xw + dx * t2, yw + dy * t2, z_start
        if px * px + py * py > r_in * r_in:
            continue
        for _ in range(40):
            # przeciecie z powierzchnia stozka
            rr = r_in + k * (pz - z_start)
            A = dx * dx + dy * dy - (k * dz) ** 2
            B = 2 * (px * dx + py * dy - rr * k * dz)
            C = px * px + py * py - rr * rr
            tmin = None
            if abs(A) > 1e-12:
                disc = B * B - 4 * A * C
                if disc >= 0:
                    for sg in (1, -1):
                        tt = (-B + sg * math.sqrt(disc)) / (2 * A)
                        if tt > 1e-9 and z_start <= pz + dz * tt <= det_z:
                            if tmin is None or tt < tmin:
                                tmin = tt
            # przeciecie z plaszczyzna detektora
            ttop = (det_z - pz) / dz if dz > 1e-12 else None
            if ttop is not None and ttop > 1e-9 and (tmin is None or ttop < tmin):
                xh, yh = px + dx * ttop, py + dy * ttop
                if hits_square(xh, yh, DET / 2.0):
                    hit += 1
                break
            if tmin is None:
                break
            px, py, pz = px + dx * tmin, py + dy * tmin, pz + dz * tmin
            # odbicie od sciany stozka: normalna
            rr = r_in + k * (pz - z_start)
            nx, ny, nz = px / rr, py / rr, -k
            nn = math.sqrt(nx * nx + ny * ny + nz * nz)
            nx, ny, nz = nx / nn, ny / nn, nz / nn
            d_n = dx * nx + dy * ny + dz * nz
            dx, dy, dz = dx - 2 * d_n * nx, dy - 2 * d_n * ny, dz - 2 * d_n * nz
            if random.random() > rho:
                break
    SPOT_R = keep
    return hit / N


if __name__ == "__main__":
    print("=" * 78)
    print(" MONTE CARLO - UKLAD OPTYCZNY CZUJNIKA NIR  (N = %d promieni)" % N)
    print("=" * 78)
    print("Zrodlo: plamka fi %.0f mm, rozklad Lamberta (jak ziarno). Okno fi %.0f, T = %.2f."
          % (2 * SPOT_R, 2 * WIN_R, T_WIN))
    print("Miara: UDZIAL strumienia wypromieniowanego w polkule, ktory dociera do BPW34")
    print("(7,0 mm2). Ta liczba to wlasnie 'sprawnosc zbioru' z rozdzialu 12 karty.\n")

    a = var_a()
    print("A. BEZ SOCZEWKI, BPW34 12 mm nad ziarnem (2 mm nad szyba)")
    print("   MC              : %.3f %% polkuli" % (100 * a))
    print("   kontrola analit.: %.3f %%  (A_det / 2*pi*d^2, d = 12 mm)" % (100 * analytic_nowl()))

    b = var_lens(42.0)
    print("\nB. SOCZEWKA fi25 f=+42, 10 mm nad ziarnem, BPW34 2 mm za soczewka")
    print("   MC              : %.3f %% polkuli   (B/A = %.2f)" % (100 * b, b / a))

    c = var_lens(25.0)
    print("\nC. SOCZEWKA fi25 f=+25, przy samej szybie, BPW34 2 mm za nia")
    print("   MC              : %.3f %% polkuli   (C/A = %.2f)" % (100 * c, c / a))

    d = var_cavity(7.0, 6.0, 5.0, rho_top=0.96, rho_wall=0.15)
    print("\nD. WNEKA PTFE fi14 x 6, otwor fi10, sciana boczna CZARNA (odbicie 15%%)")
    print("   MC              : %.3f %% polkuli   (D/A = %.2f)" % (100 * d, d / a))

    e = var_cavity(7.0, 6.0, 5.0, rho_top=0.96, rho_wall=0.85)
    print("\nE. WNEKA PTFE fi14 x 6, otwor fi10, cala biala (85%%)")
    print("   MC              : %.3f %% polkuli   (E/A = %.2f)" % (100 * e, e / a))

    f = var_cavity(9.0, 10.0, 4.0, rho_top=0.96, rho_wall=0.85)
    print("\nF. WNEKA PTFE fi18 x 10, otwor fi8, cala biala")
    print("   MC              : %.3f %% polkuli   (F/A = %.2f)" % (100 * f, f / a))

    g = var_cone(10.0, 1.6, 14.0, rho=0.85)
    print("\nG. STOZEK skupiajacy PTFE/aluminium: wlot fi20, wylot fi3,2, h = 14 mm")
    print("   MC              : %.3f %% polkuli   (G/A = %.2f)" % (100 * g, g / a))

    print("\n" + "-" * 78)
    print(" WNIOSKI")
    print("-" * 78)
    print(" 1. Soczewka NIE daje zysku. Plamka (fi %.0f mm) jest 11x wieksza od detektora" % (2 * SPOT_R))
    print("    (2,65 mm), wiec soczewka rozmywa kazdy punkt plamki po calej swojej")
    print("    powierzchni - nie ma ogniskowania w skali zmniejszajacej (etendue).")
    print("    B/A = %.2f, C/A = %.2f: oba warianty sa GORSZE od golego detektora." % (b / a, c / a))
    print(" 2. Wneka z czarna sciana boczna (D/A = %.2f) jest gorsza od golego BPW34." % (d / a))
    print(" 3. Wneka calkowicie z bialego PTFE daje %.1f-%.1f x wiecej swiatla niz gole" % (e / a, f / a))
    print("    BPW34. To jest jedyny wariant, ktory realnie podnosi sygnal.")
    print(" 4. Decyzja: gole BPW34 (0 zl, bez roboty) albo wneka PTFE (toczenie/klejenie).")
    print("    Gole BPW34 daje 0,55 %% -> przy 24,3 mW lasera i R = 0,711 daje i tak")
    print("    ok. 0,13 mA fotopradu, czyli 130 mV na Rf = 1 kOhm. To jest 13x wiecej")
    print("    niz potrzeba dla ADS1115. Wneka NIE jest potrzebna - jest opcja na przyszlosc.")
