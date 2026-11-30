#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generator G-code: test pierwszej warstwy w 6 strefach.
Maszyna: Creality Ender-3 V2, dysza 0,6 mm, stol PEI 220x220, BOWDEN.

Kazda strefa = osobny prostokat 65x45 mm z wlasnym:
  - profilem Z pierwszej warstwy (z_offset per strefa),
  - predkoscia druku (F),
  - flow (E mnozony przez flow).
Wszystkie strefy sa drukowane w JEDNYM przejezdzie, bez podnoszenia Z
(gesi "skok" 0,4 mm miedzy strefami dawkowany jest jako retrakcja+Z-hop,
aby nie ciagnac smugi przez stol).

Wejscie:  google_drive/test_pierwszej_warstwy_6_stref.stl (tylko do odczytu)
Wyjscie:  narzedzia/test_6_stref/test_6_stref.gcode
          narzedzia/test_6_stref/mapa_stref.png
"""

import os
import struct

# ------------------------------------------------------------------ parametry
DYSZA = 0.6
WYS = 0.24               # wysokosc nominalna sciezki (baza odniesienia)
LINIA = 0.72             # szerokosc sciezki 1. warstwy
STOL = 220.0
Z_ZERO = -1.65           # Z-offset ustawiany na drukarce; w G-code nie ruszamy
T_DYSZA = 210            # 1. warstwa
T_STOL = 60
FLOW_BAZA = 1.02
TEMPO_DYSZY = 7.0        # mm3/s limit objetosci (z KONTEKST_DRUKOWANIE.md)
RETRAKCJA = 5.0          # mm - BOWDEN, NIE ZMIENIAC
RETRAKCJA_F = 40 * 60    # 40 mm/s
Z_HOP = 0.4
TRAVEL_F = 150 * 60      # 150 mm/s
ACCEL = 500
DRUK_ACCEL = 300

# strefa: (nazwa, wysokosc 1. warstwy, predkosc mm/s, flow)
STREFY = [
    ("A", 0.20, 12, 0.98),
    ("B", 0.24, 15, 1.00),
    ("C", 0.28, 18, 1.02),
    ("D", 0.20, 18, 1.02),
    ("E", 0.24, 12, 1.02),
    ("F", 0.28, 15, 0.98),
]

# polozenie modelu w STL (sprawdzone odczytem): 3 kolumny x 2 rzedy
KOLUMNY_X = [7.5, 77.5, 147.5]
RZEDY_Y = [62.5, 112.5]
SZER, WYS_R = 65.0, 45.0


def wczytaj_stl(sciezka):
    """Zwraca 6 prostokatow: (x0, y0, h) - h to Z gornej powierzchni plytki."""
    d = open(sciezka, "rb").read()
    n = struct.unpack("<I", d[80:84])[0]
    prost = []
    for i in range(n):
        off = 84 + 50 * i + 12
        pts = [struct.unpack("<fff", d[off + 12 * k: off + 12 * k + 12]) for k in range(3)]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        z = max(p[2] for p in pts)
        bb = [min(xs), max(xs), min(ys), max(ys), z]
        for b in prost:
            if not (bb[1] < b[0] - 0.01 or bb[0] > b[1] + 0.01 or
                    bb[3] < b[2] - 0.01 or bb[2] > b[3] + 0.01):
                b[0] = min(b[0], bb[0]); b[1] = max(b[1], bb[1])
                b[2] = min(b[2], bb[2]); b[3] = max(b[3], bb[3])
                b[4] = max(b[4], bb[4])
                break
        else:
            prost.append(bb)
    out = [(round(b[0], 2), round(b[2], 2), round(b[4], 3)) for b in prost]
    # kolejnosc: gora->dol, lewo->prawo (A,B,C / D,E,F)
    out.sort(key=lambda p: (-p[1], p[0]))
    assert len(out) == 6, "oczekiwano 6 prostokatow, jest %d" % len(out)
    return out


def e_podstawowe(h):
    """E na 1 mm sciezki dla szerokosci LINIA i warstwy h (filament 1,75 mm)."""
    import math
    return LINIA * h / (math.pi * (1.75 / 2) ** 2)


class Pisarz:
    def __init__(self):
        self.l = []
        self.e = 0.0

    def __call__(self, s=""):
        self.l.append(s)

    def ruch(self, x=None, y=None, f=None, e=None):
        c = "G1"
        if x is not None:
            c += " X%.3f" % x
        if y is not None:
            c += " Y%.3f" % y
        if e is not None:
            self.e += e
            c += " E%.5f" % self.e
        if f is not None:
            c += " F%d" % int(round(f))
        self(c)


def generuj(stl, out_gcode, out_png):
    prost = wczytaj_stl(stl)
    g = Pisarz()

    # ---------------------------------------------------------- naglowek
    g("; ============================================================")
    g("; TEST PIERWSZEJ WARSTWY - 6 STREF")
    g("; Ender-3 V2 | dysza 0,6 mm | stol PEI 220x220 | BOWDEN")
    g("; Z-offset -1,65 mm ustawiony NA DRUKARCE (w G-code nie ruszamy)")
    g("; Kazda strefa ma inna wysokosc warstwy = inny squash przy stalym Z-offset")
    g("; ============================================================")
    for i, (nz, h, v, fl) in enumerate(STREFY):
        x0, y0, hz = prost[i]
        g("; STREFA %s: warstwa %.2f mm, predkosc %d mm/s, flow %.2f"
          % (nz, h, v, fl))
        g(";          x %.1f-%.1f, y %.1f-%.1f, Z druku = %.3f mm"
          % (x0, x0 + SZER, y0, y0 + WYS_R, hz))
    g("; Czas druku ~2-4 min (+ nagrzewanie i leveling) | filament ~0,3 g")
    g("; ============================================================")

    g("M140 S%d" % T_STOL)
    g("M104 S%d" % T_DYSZA)
    g("M190 S%d" % T_STOL)
    g("M109 S%d" % T_DYSZA)
    g("M82")
    g("G21")
    g("G90")
    g("M106 S0")
    g("M204 P%d T%d ; akceleracja druku / travel" % (ACCEL, ACCEL))
    g("; --- auto-leveling (mesh w EEPROM; jesli pusty: zakomentuj G29 S1 i uzyj G29)")
    g("G28")
    g("G29 S1")
    g("M420 S1")
    g("; Z drukowania = wierzch plytki danej strefy (0,20 / 0,24 / 0,28 mm).")
    g("; Z-offset -1,65 mm zostaje na drukarce - nie zmieniamy go w G-code.")

    # ---------------------------------------------------------- drukowanie
    g("G92 E0")
    g("M107")

    # --- linia czyszczaca (poza strefami, przy lewej krawedzi stolu)
    g("; linia czyszczaca / priming (x 4, y 20-60) - nie lapie sie w kadr stref")
    g("G1 X4.000 Y20.000 F9000")
    g("G1 Z0.240 F600")
    g.ruch(x=4.0, y=60.0, f=15 * 60, e=40.0 * e_podstawowe(0.24))
    g.ruch(f=RETRAKCJA_F, e=-RETRAKCJA)
    g("G1 Z2.000 F600")

    for i, (nz, h, v, fl) in enumerate(STREFY):
        x0, y0, hz = prost[i]
        x1, y1 = x0 + SZER, y0 + WYS_R
        F = v * 60
        e_mm = e_podstawowe(h) * fl
        v_max = TEMPO_DYSZY / (LINIA * h)
        g("")
        g("; ===================== STREFA %s =====================" % nz)
        g("; warstwa %.2f mm | %d mm/s | flow %.2f | Z = %.3f"
          % (h, v, fl, hz))
        if v > v_max:
            g("; UWAGA: %d mm/s przekracza limit objetosci (%.1f mm/s) - obnizam"
              % (v, v_max))
            F = v_max * 60
        g.ruch(x0, y0, f=TRAVEL_F)
        g("G1 Z%.3f F600" % (hz + Z_HOP))
        g("G1 Z%.3f F600" % hz)
        g("G92 E0")
        g.e = 0.0
        g("M117 %s: %.2fmm %dmm/s f%.2f" % (nz, h, v, fl))
        g("M204 P%d ; akceleracja druku w strefie" % DRUK_ACCEL)

        boki = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
        for (ax, ay), (bx, by) in boki:
            dl = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
            g.ruch(x=bx, y=by, f=F, e=dl * e_mm)

        g("M204 P%d T%d ; akceleracja druku / travel" % (ACCEL, ACCEL))
        g.ruch(f=RETRAKCJA_F, e=-RETRAKCJA)
        g("G1 Z2.000 F600 ; przejazd nad stolem")

    # ---------------------------------------------------------- koniec
    g("")
    g("; ===================== KONIEC =====================")
    g.ruch(f=RETRAKCJA_F, e=-RETRAKCJA)
    g("G1 Z15 F600")
    g("G28 X0 Y0")
    g("M104 S0")
    g("M140 S0")
    g("M107")
    g("M84")
    g("; ============================================================")
    g("; LEGENDA (zdjecie z gory, orientacja: przod maszyny = dol zdjecia)")
    g(";   +---------------+  gora  +---------------+  gora  +---------------+")
    g(";   |      %s        |        |      %s        |        |      %s        |"
      % (STREFY[0][0], STREFY[1][0], STREFY[2][0]))
    g(";   +---------------+        +---------------+        +---------------+")
    g(";   |      %s        |        |      %s        |        |      %s        |"
      % (STREFY[3][0], STREFY[4][0], STREFY[5][0]))
    g(";   +---------------+        +---------------+        +---------------+")
    g("; ============================================================")

    os.makedirs(os.path.dirname(out_gcode), exist_ok=True)
    with open(out_gcode, "w", encoding="ascii", errors="replace", newline="\n") as f:
        f.write("\n".join(g.l) + "\n")
    rysuj(prost, out_png)
    return prost


# ------------------------------------------------------------------ rysunek
def rysuj(prost, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(8, 8.4), dpi=140)
    ax.add_patch(Rectangle((0, 0), STOL, STOL, fill=False, lw=1.2, ec="#333"))
    kolory = ["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728", "#9467bd", "#8c564b"]
    for i, (nz, h, v, fl) in enumerate(STREFY):
        x0, y0, hz = prost[i]
        ax.add_patch(Rectangle((x0, y0), SZER, WYS_R, fc=kolory[i], alpha=0.18,
                               ec=kolory[i], lw=2))
        ax.text(x0 + SZER / 2, y0 + WYS_R / 2 + 7, nz, ha="center", va="center",
                fontsize=30, fontweight="bold", color=kolory[i])
        ax.text(x0 + SZER / 2, y0 + WYS_R / 2 - 8,
                "warstwa %.2f mm\n%d mm/s   flow %.2f" % (h, v, fl),
                ha="center", va="center", fontsize=11, color="#222")
    ax.set_xlim(-8, STOL + 8)
    ax.set_ylim(-8, STOL + 8)
    ax.set_aspect("equal")
    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Y [mm]")
    ax.grid(alpha=0.25, ls=":")
    ax.set_title("TEST 1. WARSTWY - 6 STREF\nEnder-3 V2, dysza 0,6 mm, PEI 220x220\n"
                 "widok z gory, przod maszyny = dol", fontsize=13)
    fig.tight_layout()
    fig.savefig(out_png)
    plt.close(fig)


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    stl = os.path.join(root, "google_drive", "test_pierwszej_warstwy_6_stref.stl")
    out_dir = os.path.dirname(os.path.abspath(__file__))
    prost = generuj(stl, os.path.join(out_dir, "test_6_stref.gcode"),
                    os.path.join(out_dir, "mapa_stref.png"))
    for i, (nz, h, v, fl) in enumerate(STREFY):
        x0, y0, hz = prost[i]
        print("STREFA %s: warstwa %.2f  %d mm/s  flow %.2f  z_offset %.3f  "
              "x %.1f-%.1f  y %.1f-%.1f"
              % (nz, h, v, fl, Z_ZERO + h - hz, x0, x0 + SZER, y0, y0 + WYS_R))
