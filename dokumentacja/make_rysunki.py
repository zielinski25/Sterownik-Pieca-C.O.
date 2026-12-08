# -*- coding: utf-8 -*-
"""Rysunki techniczne obudowy czujnika NIR - wersja 2 (czytelna)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
import numpy as np

OUT = "dokumentacja/"
DARK = "#16233a"
ACC = "#0a6e8c"
FILL = "#e8eef6"
GRAIN = "#c9b184"


def dim_h(ax, x1, x2, y, text, size=7.2):
    ax.annotate("", xy=(x1, y), xytext=(x2, y),
                arrowprops=dict(arrowstyle="<->", color=ACC, lw=0.9, shrinkA=0, shrinkB=0))
    ax.text((x1 + x2) / 2, y, " " + text + " ", ha="center", va="center", fontsize=size, color=ACC,
            bbox=dict(fc="white", ec="none", pad=1))


def dim_v(ax, y1, y2, x, text, size=7.2):
    ax.annotate("", xy=(x, y1), xytext=(x, y2),
                arrowprops=dict(arrowstyle="<->", color=ACC, lw=0.9, shrinkA=0, shrinkB=0))
    ax.text(x, (y1 + y2) / 2, " " + text + " ", ha="center", va="center", fontsize=size, color=ACC,
            rotation=90, bbox=dict(fc="white", ec="none", pad=1))


# ==================================================== RYS 1: przekroj z boku
def rys1():
    """Przekroj z boku: obudowa + kubek w skali, stos optyczny jako DETAL B.

    Uklad wspolrzednych rysunku: y = 0 to dno komory, y = 50 wierzch kubka.
    Stos optyczny (14 mm) jest ZA MALY, zeby go narysowac w tej skali -
    dlatego jest powiekszony w ramce i opisany wymiarami. Pelny przekroj
    stosu: rys. 4.
    """
    fig, ax = plt.subplots(figsize=(10.2, 6.6))
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- korpus i wieko
    ax.add_patch(Rectangle((0, 0), 130, 92, fc="white", ec=DARK, lw=2.0))
    ax.add_patch(Rectangle((2, 1), 126, 90, fc="none", ec=DARK, lw=0.6))
    ax.add_patch(Rectangle((0, 92), 130, 6, fc=FILL, ec=DARK, lw=2.0))
    ax.text(65, 95, "POKRYWA UCHYLNA  (zawias z tylu, uszczelka, mikroprzelacznik)",
            ha="center", va="center", fontsize=7.6, color=DARK, weight="bold")

    # ---- kubek fi 80 x 50 z ziarnem
    ax.add_patch(Rectangle((16, 3), 90, 50, fc="#f0e7cd", ec=DARK, lw=0.9, ls=(0, (4, 3))))
    for i in range(30):
        cx = 21 + (i % 10) * 8.6
        cy = 8 + (i // 10) * 11.0
        ax.add_patch(Circle((cx, cy), 3.1, fc=GRAIN, ec="#a8905f", lw=0.5))
    ax.text(61, 30.0, "KUBEK fi 80 x 50 - ziarno do pelna (~200 g)",
            ha="center", va="center", fontsize=7.4, color="#6b5324", weight="bold")
    ax.add_patch(Rectangle((16, 1.5), 90, 2.5, fc="#cfd6e2", ec=DARK, lw=0.8))
    ax.text(61, 2.7, "dno matowe czarne", ha="center", va="center", fontsize=5.4, color=DARK)

    # ---- okno na wierzchu kubka (plaszczyzna ziarno -> okno)
    ax.plot([16, 106], [53, 53], color=ACC, lw=0.6, ls=(0, (2, 2)))
    ax.add_patch(Rectangle((34, 53), 54, 2.0, fc="#bfe4ee", ec=ACC, lw=1.2))
    ax.annotate("OKNO fi 40\nfolia PTFE 0,25\n+ 2 x szkolko 1 mm",
                xy=(34, 54.0), xytext=(-14, 46.0), fontsize=5.8, color=DARK,
                ha="right", va="center", linespacing=1.5,
                arrowprops=dict(arrowstyle="-", color=ACC, lw=0.7))

    # ---- plytka optyki z diodami (widok z boku: dwie skrajne diody)
    ax.add_patch(Rectangle((20, 84), 88, 3, fc="#cfe0cf", ec=DARK, lw=1.2))
    for x0 in (36.0, 96.0):
        ax.add_patch(Rectangle((x0 - 2.5, 78), 5, 6.0, fc="#8a3b3b", ec=DARK, lw=0.9))


    # ---- BPW34 na osi (tu: schematycznie, duzy)
    ax.add_patch(Rectangle((55, 64), 12, 3.4, fc="#3b4a5f", ec=DARK, lw=1.1))
    ax.text(61, 65.7, "BPW34", ha="center", va="center", fontsize=5.6, color="white")
    ax.text(69.5, 67.6, "BPW34 na osi\nbez soczewki", ha="left", va="center",
            fontsize=5.6, color="#3b4a5f", linespacing=1.5)

    # ---- wiazki (schematyczne, katy niezachowane - patrz DETAL B)
    for x0 in (36.0, 96.0):
        ax.annotate("", xy=(61 + (x0 - 61) * 0.18, 55.0), xytext=(x0, 78),
                    arrowprops=dict(arrowstyle="->", color="#b03030", lw=1.4))
        ax.annotate("", xy=(61 + (x0 - 61) * 0.06, 64.0), xytext=(61 + (x0 - 61) * 0.30, 55.5),
                    arrowprops=dict(arrowstyle="->", color="#c58a1a", lw=0.9))


    # ---- wskaznik DETALU B (strefa optyki) - po lewej, poza korpusem
    ax.annotate("DETAL B\n(rys. 4)", xy=(38, 60), xytext=(-14, 66),
                fontsize=6.2, color="#b03030", weight="bold", ha="right", va="center",
                arrowprops=dict(arrowstyle="->", color="#b03030", lw=0.8))

    # ---- elektronika
    ax.add_patch(Rectangle((110, 10), 14, 76, fc="#e6e6e6", ec=DARK, lw=0.9))
    ax.text(117, 48, "PCB elektroniki (komora sucha)", ha="center", va="center",
            fontsize=6.0, rotation=90, color=DARK)
    ax.plot([108, 104], [82, 85], color=DARK, lw=2.0)
    ax.text(101, 86.4, "tasama", fontsize=5.0, color=DARK, ha="center")

    # ---- wymiary
    dim_h(ax, 0, 130, 103, "130 mm")
    dim_v(ax, 0, 98, -46, "98 mm")
    dim_h(ax, 16, 106, -10, "fi 80 (kubek)", size=5.8)

    ax.set_xlim(-40, 140)
    ax.set_ylim(-42, 106)
    ax.set_title("RYS. 1   Obudowa - przekroj z boku (skala 1:1)", fontsize=10.5,
                 color=DARK, weight="bold", loc="left")
    fig.text(0.02, 0.012,
             "Folia PTFE 0,25 mm lezy pod oknem, przylapana pierscieniem drukowanym - bez kleju i bez podgrzewania.\n"
             "POPRAWKA (tura 57): poprzednie wersje rysunku i dokumentu 01 podawaly 'PTFE 1 mm' - sprzeczne z budzetem\n"
             "optycznym liczonym dla 0,109 mm (transmisja 42,5 %). Przy 1 mm byloby 4-16 %. Wlasciwa jest FOLIA 0,25 mm.\n"
             "Stos optyczny (14 mm) jest za maly na te skale - pelne wymiary i katy: rys. 4, DETAL B.\n"
             "Wysokosc kubka 50 mm, srednica fi 80 mm. Warstwy od gory: ziarno z=0, okno z=10, BPW34 z=12,25, diody z=14.\n"
             "Mikroprzelacznik w pokrywie odcina laser, gdy wieko jest otwarte (wymog EN 60825-1 dla klasy 3B).",
             fontsize=6.0, color="#444444", linespacing=1.5)
    fig.tight_layout(rect=(0, 0.10, 1, 1))
    fig.savefig(OUT + "_rys1_bok.png", dpi=200, facecolor="white")
    plt.close(fig)


# ==================================================== RYS 2: widok z gory
def rys2():
    """Plan + detal optyki w powiekszeniu (dwie osie)."""
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(11.4, 7.4),
                                   gridspec_kw={"width_ratios": [1.15, 1.0]})

    # ------------------------------------------------ PANEL A: plan
    ax = axL
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 130, 110, fc="white", ec=DARK, lw=2.0))
    ax.add_patch(Rectangle((16, 6), 90, 92, fc="#f6f8fc", ec=DARK, lw=0.9, ls=(0, (4, 3))))
    ax.add_patch(Rectangle((110, 6), 16, 98, fc="#e6e6e6", ec=DARK, lw=0.9))
    ax.text(118, 55, "elektronika", rotation=90, ha="center", va="center",
            fontsize=6.6, color=DARK)

    cx, cy = 61, 55
    ax.add_patch(Circle((cx, cy), 20, fc="#eef4fa", ec=ACC, lw=1.4))
    ax.add_patch(Circle((cx, cy), 10, fc="none", ec=ACC, lw=0.7, ls=":"))
    for ang, lab in ((-45, "Ch4"), (45, "Ch1"), (135, "Ch2"), (225, "Ch3")):
        a = np.deg2rad(ang)
        ax.add_patch(Circle((cx + 10 * np.cos(a), cy + 10 * np.sin(a)), 2.2,
                            fc="#8a3b3b", ec=DARK, lw=0.8))
    ax.add_patch(Rectangle((cx - 1.4, cy - 1.4), 2.8, 2.8, fc="#3b4a5f", ec=DARK, lw=0.6))
    # przegrody na zewnatrz pierscienia
    for ang in (0, 90, 180, 270):
        a = np.deg2rad(ang)
        ax.plot([cx + 12.5 * np.cos(a), cx + 23 * np.cos(a)],
                [cy + 12.5 * np.sin(a), cy + 23 * np.sin(a)],
                color=DARK, lw=3.0, solid_capstyle="butt", alpha=0.85)

    # znacznik detalu
    ax.add_patch(Circle((cx, cy), 27, fc="none", ec="#b03030", lw=0.9, ls=(0, (5, 3))))
    ax.text(cx, cy - 30.5, "DETAL A", ha="center", fontsize=6.6,
            color="#b03030", weight="bold")

    ax.annotate("", xy=(cx + 20, cy - 6), xytext=(cx + 34, cy - 22),
                arrowprops=dict(arrowstyle="-", color=DARK, lw=0.6))
    ax.text(cx + 35, cy - 24, "okno fi 40\n(R 20)", fontsize=5.8, color=DARK, ha="left")

    dim_h(ax, 0, 130, -8, "130 mm")
    dim_v(ax, 0, 110, -8, "110 mm")
    ax.set_xlim(-20, 145)
    ax.set_ylim(-32, 124)
    ax.set_title("A. Plan komory (skala 1:1)", fontsize=9.5, color=DARK,
                 weight="bold", loc="left")

    # ------------------------------------------------ PANEL B: detal A
    ax = axR
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Circle((0, 0), 20, fc="#eef4fa", ec=ACC, lw=1.6))
    ax.add_patch(Circle((0, 0), 10, fc="none", ec=ACC, lw=0.7, ls=":"))
    ax.add_patch(Circle((0, 0), 22.6, fc="none", ec="#b03030", lw=0.8, ls=(0, (1, 3))))
    # detektor 2,74 x 2,74 mm (A_DET = 1,36931 polowka boku, pole 7,5 mm2 z noty)
    ax.add_patch(Rectangle((-1.36931, -1.36931), 2.73862, 2.73862, fc="#3b4a5f", ec=DARK, lw=0.8))

    # etykiety kanalow NA ZEWNATRZ okregu, z linia odniesienia do diody
    LB = ((45, "Ch1  890 nm"), (135, "Ch2  940 nm"),
          (225, "Ch3  975 nm"), (-45, "Ch4  1030-1050 nm"))
    for ang, lab in LB:
        a = np.deg2rad(ang)
        x, y = 10 * np.cos(a), 10 * np.sin(a)
        ax.add_patch(Circle((x, y), 2.0, fc="#8a3b3b", ec=DARK, lw=0.9))
        ax.annotate("", xy=(2.6 * np.cos(a), 2.6 * np.sin(a)), xytext=(x, y),
                    arrowprops=dict(arrowstyle="->", color="#b03030", lw=1.1))
        xe, ye = 24.5 * np.cos(a), 24.5 * np.sin(a)
        ax.annotate(lab, xy=(x, y), xytext=(xe, ye),
                    fontsize=6.8, color="#8a3b3b", weight="bold",
                    ha="left" if np.cos(a) > 0 else "right", va="center",
                    arrowprops=dict(arrowstyle="-", color="#8a3b3b", lw=0.5,
                                    shrinkA=0, shrinkB=3))

    # przegrody
    for ang in (0, 90, 180, 270):
        a = np.deg2rad(ang)
        ax.plot([12.5 * np.cos(a), 23 * np.cos(a)], [12.5 * np.sin(a), 23 * np.sin(a)],
                color=DARK, lw=4.0, solid_capstyle="butt", alpha=0.85)

    # krotki wskaznik detektora
    ax.annotate("BPW34", xy=(1.4, -1.4), xytext=(15.0, -14.0), fontsize=6.2,
                color="#3b4a5f", weight="bold", ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color="#3b4a5f", lw=0.6,
                                shrinkA=0, shrinkB=1))

    # LEGENDA WYMIAROW pod rysunkiem - zamiast wskaznikow na geometrii
    ax.text(0, -40.0,
            "R 10 mm - pierscien diod (4 szt.)\n"
            "R 20 mm - okno fi 40 mm\n"
            "2,74 x 2,74 mm - detektor BPW34 (pole 7,5 mm2 z noty)\n"
            "diody 4 mm nad oknem -> kat 35,5 st.\n"
            "przegrody (baffle) na zewnatrz R 10",
            ha="center", va="top", fontsize=6.4, color=DARK, linespacing=1.55,
            bbox=dict(fc=FILL, ec=DARK, lw=0.6, pad=3.0))

    ax.set_xlim(-40, 40)
    ax.set_ylim(-52, 30)
    ax.set_title("B. DETAL A - skala 1:1, widok z gory", fontsize=9.5, color=DARK,
                 weight="bold", loc="left")

    fig.suptitle("RYS. 2   Rozmieszczenie kanali - widok z gory (bez pokrywy)",
                 fontsize=11.0, color=DARK, weight="bold", x=0.01, ha="left", y=0.985)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(OUT + "_rys2_gora.png", dpi=200, facecolor="white")
    plt.close(fig)


# ==================================================== RYS 3: panel
def rys3():
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 130, 74, fc="white", ec=DARK, lw=2.0))
    ax.add_patch(Rectangle((48, 74), 34, 5, fc="#d8dee8", ec=DARK, lw=1.2))

    ax.add_patch(Rectangle((10, 42), 52, 22, fc="#1d2a38", ec=DARK, lw=1.4))
    ax.text(36, 56, "17,4 %", ha="center", va="center", fontsize=15, color="#8ef0c0", family="monospace")
    ax.text(36, 46, "PSZENICA   temp. 21,3 C", ha="center", va="center", fontsize=5.6, color="#8ef0c0")

    for i, lab in enumerate(("MENU", "ZBOZE", "POMIAR", "ZERO")):
        ax.add_patch(Rectangle((70 + i * 14, 46), 12, 12, fc=FILL, ec=DARK, lw=1.0))
        ax.text(76 + i * 14, 52, lab, ha="center", va="center", fontsize=5.2, color=DARK)

    ax.add_patch(Circle((120, 22), 3.4, fc="#2fa36b", ec=DARK, lw=1.0))
    ax.text(120, 15, "gotowy", ha="center", fontsize=5.6, color=DARK)

    ax.add_patch(Rectangle((10, 12), 16, 11, fc="#e6e6e6", ec=DARK, lw=1.0))
    ax.text(18, 17.5, "12 V", ha="center", va="center", fontsize=6.4, color=DARK)

    ax.add_patch(Polygon([[56, 10], [70, 32], [42, 32]], closed=True, fc="#f6e7a6", ec="#a08a2a", lw=1.3))
    ax.text(56, 24, "!", ha="center", va="center", fontsize=14, color="#7a6510", weight="bold")
    ax.text(56, 5, "LASER 975 nm kl. 3B wewnatrz - nie otwierac", ha="center", fontsize=5.2, color="#7a6510")

    dim_h(ax, 0, 130, -8, "130 mm")
    dim_v(ax, 0, 79, -8, "79 mm")
    ax.set_xlim(-20, 145)
    ax.set_ylim(-16, 86)
    ax.set_title("RYS. 3   Panel przedni - co widzi uzytkownik", fontsize=10.5, color=DARK,
                 weight="bold", loc="left")
    fig.tight_layout()
    fig.savefig(OUT + "_rys3_przod.png", dpi=200, facecolor="white")
    plt.close(fig)


# ==================================================== RYS 4: optyka
def rys4():
    """Przekroj pionowy, SKALA 1:1 w obu osiach.

    Geometria z optyka_mc.py (zrodlo prawdy):
      ziarno                 z = 0        (powierzchnia)
      plaszczyzna okna       z = 10,0     (Z_WIN)
      detektor BPW34         z = 12,25    (H_DET)
      dioda (pierscien)      z = 14,0     (Z_DIOD), x = +10
      kat padania            atan(10/14) = 35,5 st. od pionu
    """
    fig, ax = plt.subplots(figsize=(9.8, 5.6))
    ax.set_aspect("equal")
    ax.axis("off")

    Z_WIN, H_DET, Z_DIOD, X_D = 10.0, 12.25, 14.0, 10.0
    R_WIN = 20.0

    # ---- ziarno (powierzchnia z = 0)
    ax.add_patch(Rectangle((-26, -6.0), 52, 6.0, fc="#f0e7cd", ec="none"))
    for i in range(18):
        ax.add_patch(Circle((-24.5 + i * 2.9, -2.6), 1.4, fc=GRAIN,
                            ec="#a8905f", lw=0.4))
    ax.plot([-26, 26], [0, 0], color="#6b5324", lw=0.8)
    ax.text(0, -7.6, "PROBKA - ziarno sypkie, powierzchnia z = 0",
            ha="center", fontsize=6.8, color="#6b5324")

    # ---- okno: GORNA powierzchnia szyby = plaszczyzna z = 10 (Z_WIN).
    # Szklo 2 x 1 mm lezy PONIZEJ tej plaszczyzny (8..10), zeby detektor
    # na z = 12,25 byl 2,25 mm nad szyba, a nie w niej.
    ax.add_patch(Rectangle((-R_WIN, Z_WIN - 2.0), 2 * R_WIN, 2.0,
                           fc="#bfe4ee", ec=ACC, lw=1.1, alpha=0.85))
    ax.text(-R_WIN - 0.8, Z_WIN - 1.0, "okno fi 40\n(2 x szklo 1 mm)",
            fontsize=6.0, color=ACC, ha="right", va="center")
    ax.plot([-R_WIN, R_WIN], [Z_WIN, Z_WIN], color=ACC, lw=0.5, ls=(0, (2, 2)))

    # ---- detektor na osi, z = 12.25
    ax.add_patch(Rectangle((-1.36931, H_DET), 2.73862, 2.73862, fc="#3b4a5f", ec=DARK, lw=0.9))
    ax.annotate("BPW34\n(na osi)", xy=(1.36931, H_DET + 1.3), xytext=(6.0, H_DET + 5.2),
                fontsize=6.4, color="#3b4a5f", weight="bold", ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color="#3b4a5f", lw=0.6))

    # ---- dioda na pierscieniu R = 10, z = 14
    ax.add_patch(Rectangle((X_D - 2.0, Z_DIOD), 4.0, 2.2, fc="#8a3b3b", ec=DARK, lw=0.9))
    ax.text(X_D + 2.6, Z_DIOD + 1.1, "LED / laser\n(Ch1-Ch4)", fontsize=6.4,
            color="#8a3b3b", weight="bold", ha="left", va="center")

    # ---- wiazka padajaca: dioda -> plamka na ziarnie
    ax.plot([X_D, 0], [Z_DIOD, 0], color="#b03030", lw=1.7)
    ax.annotate("", xy=(0.9, 0.0), xytext=(0.9 + (X_D - 0.9) * 0.22, Z_DIOD * 0.22),
                arrowprops=dict(arrowstyle="->", color="#b03030", lw=1.7))

    # ---- kat padania od pionu (luk miedzy osia a wiazka)
    th = np.degrees(np.arctan2(X_D, Z_DIOD))
    arc = np.linspace(0, th, 50)
    ax.plot(7.0 * np.sin(np.deg2rad(arc)), 7.0 * np.cos(np.deg2rad(arc)),
            color=ACC, lw=1.0)
    ax.text(4.6, 6.6, "35,5 st.", fontsize=6.6, color=ACC, weight="bold", ha="right")

    # ---- odbicie lustrzane: kontynuacja pod tym samym katem, w strone -x
    ax.plot([0, -12.0], [0, Z_DIOD * 1.2], color="#b03030", lw=1.0, ls=(0, (4, 3)))
    ax.text(-12.6, Z_DIOD * 1.2 + 0.4, "odbicie lustrzane\n(35,5 st. - mija detektor)",
            fontsize=5.8, color="#b03030", ha="right", va="bottom")

    # ---- swiatlo rozproszone: z plamki do detektora (stozek)
    for dx in (-3.4, -1.7, 0, 1.7, 3.4):
        ax.annotate("", xy=(dx * 0.42, H_DET),
                    xytext=(dx, 0.15),
                    arrowprops=dict(arrowstyle="->", color="#c58a1a", lw=0.9))
    ax.text(-7.2, 4.2, "rozproszone\n(zbiera je BPW34)", fontsize=5.8,
            color="#a06f10", ha="right", va="center")

    # ---- wymiary pionowe (po prawej, z dala od optyki)
    dim_v(ax, 0.0, Z_WIN, 23.5, "10 mm", size=6.2)
    dim_v(ax, 0.0, H_DET, 27.0, "12,25 mm", size=6.2)
    dim_v(ax, 0.0, Z_DIOD, 30.5, "14 mm", size=6.2)
    # odstep dioda - plaszczyzna okna (4 mm, tak jak w optyka_mc.py)
    ax.annotate("", xy=(X_D + 5.0, Z_WIN), xytext=(X_D + 5.0, Z_DIOD),
                arrowprops=dict(arrowstyle="<->", color="#8a3b3b", lw=0.9))
    ax.text(X_D + 5.6, (Z_WIN + Z_DIOD) / 2, "4 mm", fontsize=6.0,
            color="#8a3b3b", va="center", ha="left", weight="bold")
    # odstep detektor - szyba (2,25 mm) - istotny przy montazu
    ax.annotate("", xy=(-X_D - 5.0, Z_WIN), xytext=(-X_D - 5.0, H_DET),
                arrowprops=dict(arrowstyle="<->", color="#3b4a5f", lw=0.8))
    ax.text(-X_D - 5.6, (Z_WIN + H_DET) / 2, "2,25 mm", fontsize=5.8,
            color="#3b4a5f", va="center", ha="right")

    ax.text(-26, 19.6,
            "Kat 35,5 st. = atan(10 / 14). Odbicie lustrzane idzie pod tym samym katem\n"
            "i mija detektor na osi. Detektor widzi +-65 st., wiec zbiera swiatlo\n"
            "rozproszone z plamki - to jest sygnal. Soczewka NIE pomaga (etendue).",
            ha="left", va="top", fontsize=6.2, color=DARK, linespacing=1.5,
            bbox=dict(fc=FILL, ec=DARK, lw=0.6, pad=2.6))

    ax.set_xlim(-22, 33)
    ax.set_ylim(-9.5, 24.0)
    ax.set_title("RYS. 4   Geometria optyczna jednego kanalu - przekroj, SKALA 1:1",
                 fontsize=10.5, color=DARK, weight="bold", loc="left")
    fig.tight_layout()
    fig.savefig(OUT + "_rys4_optyka.png", dpi=200, facecolor="white")
    plt.close(fig)


for f in (rys1, rys2, rys3, rys4):
    f()
print("OK rysunki v2")
