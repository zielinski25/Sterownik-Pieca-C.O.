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
    fig, ax = plt.subplots(figsize=(9.4, 6.9))
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- korpus i wieko
    ax.add_patch(Rectangle((0, 0), 130, 92, fc="white", ec=DARK, lw=2.0))
    ax.add_patch(Rectangle((2, 1), 126, 90, fc="none", ec=DARK, lw=0.6))
    ax.add_patch(Rectangle((0, 92), 130, 6, fc=FILL, ec=DARK, lw=2.0))
    ax.text(65, 95, "POKRYWA UCHYLNA  (zawias z tylu, uszczelka, mikroprzelacznik)", ha="center", va="center",
            fontsize=8.0, color=DARK, weight="bold")

    # ---- komora probki
    ax.add_patch(Rectangle((16, 4), 90, 50, fc="#f6f8fc", ec=DARK, lw=0.9, ls=(0, (4, 3))))
    ax.add_patch(Rectangle((16, 4), 90, 50, fc="#f0e7cd", ec="none"))
    for i in range(32):
        cx = 21 + (i % 10) * 8.6
        cy = 8 + (i // 10) * 11.5
        ax.add_patch(Circle((cx, cy), 3.1, fc=GRAIN, ec="#a8905f", lw=0.5))
    ax.text(61, 30.0, "KUBEK fi 80 x 50 - ziarno do pelna", ha="center", va="center",
            fontsize=7.8, color="#6b5324", weight="bold")
    ax.add_patch(Rectangle((16, 1.5), 90, 2.5, fc="#cfd6e2", ec=DARK, lw=0.8))
    ax.text(61, 2.7, "dno matowe czarne", ha="center", va="center", fontsize=5.6, color=DARK)

    # ---- przeslona: szyba + PTFE
    ax.add_patch(Rectangle((36, 54), 50, 2.6, fc="#bfe4ee", ec=DARK, lw=1.3))
    ax.text(61, 52.0, "OKNO fi 50 - PTFE 0,25 mm + 2 x szkiełko 76x26x1 mm (od dolu)", ha="center", va="top",
            fontsize=6.4, color=ACC)

    # ---- BPW34 bez soczewki, 10 mm nad szyba (skala 1:1)
    ax.add_patch(Rectangle((55, 66.6), 12, 3.4, fc="#3b4a5f", ec=DARK, lw=1.1))
    ax.text(61, 68.3, "BPW34", ha="center", va="center", fontsize=5.8, color="white")
    ax.annotate("", xy=(50, 56.6), xytext=(50, 66.6),
                arrowprops=dict(arrowstyle="<->", color=ACC, lw=0.8, shrinkA=0, shrinkB=0))
    ax.text(48.5, 61.6, "10 mm", ha="right", va="center", fontsize=5.8, color=ACC, rotation=90)
    ax.text(70, 68.3, "bez soczewki", ha="left", va="center", fontsize=5.8, color=ACC)

    # ---- plytka optyki + diody
    ax.add_patch(Rectangle((18, 84), 92, 3, fc="#cfe0cf", ec=DARK, lw=1.2))
    for x0, x1 in ((30, 47), (85, 68)):
        ax.add_patch(Rectangle((x0, 79), 8, 5, fc="#8a3b3b", ec=DARK, lw=1.0))
        ax.annotate("", xy=(x1, 58.5), xytext=(x0 + 4, 79),
                    arrowprops=dict(arrowstyle="->", color="#b03030", lw=1.5))
    ax.text(20, 70, "LED / laser\n45 st.", ha="left", va="center", fontsize=6.2, color="#8a3b3b")
    ax.text(102, 70, "LED / laser\n45 st.", ha="right", va="center", fontsize=6.2, color="#8a3b3b")

    # ---- elektronika
    ax.add_patch(Rectangle((110, 10), 14, 76, fc="#e6e6e6", ec=DARK, lw=0.9))
    ax.text(117, 48, "PCB elektroniki (komora sucha)", ha="center", va="center",
            fontsize=6.2, rotation=90, color=DARK)
    ax.plot([110, 104], [82, 85.5], color=DARK, lw=2.2)
    ax.text(96, 86.5, "tasama", fontsize=5.4, color=DARK, ha="center")

    # ---- wymiary
    dim_h(ax, 0, 130, 104, "130 mm")
    dim_v(ax, 0, 98, -26, "98 mm")
    dim_v(ax, 4, 54, -13, "50", size=6.4)
    dim_v(ax, 54, 84, -13, "30", size=6.4)
    dim_h(ax, 36, 86, 47.5, "fi 50", size=6.0)

    ax.set_xlim(-36, 138)
    ax.set_ylim(-6, 110)
    ax.set_title("RYS. 1   Obudowa - przekroj z boku", fontsize=10.5, color=DARK, weight="bold", loc="left")
    fig.text(0.02, 0.015,
             "PTFE 1 mm lezy pod oknem, przylapany pierscieniem drukowanym - bez kleju i bez podgrzewania.\n"
             "Mikroprzelacznik w pokrywie odcina laser, gdy wieko jest otwarte (wymog EN 60825-1 dla klasy 3B).",
             fontsize=6.6, color="#444444")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT + "_rys1_bok.png", dpi=200, facecolor="white")
    plt.close(fig)


# ==================================================== RYS 2: widok z gory
def rys2():
    fig, ax = plt.subplots(figsize=(6.6, 6.6))
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Rectangle((0, 0), 130, 110, fc="white", ec=DARK, lw=2.0))
    ax.add_patch(Rectangle((16, 6), 90, 92, fc="#f6f8fc", ec=DARK, lw=0.9, ls=(0, (4, 3))))
    ax.add_patch(Rectangle((110, 6), 16, 98, fc="#e6e6e6", ec=DARK, lw=0.9))
    ax.text(118, 55, "elektronika", rotation=90, ha="center", va="center", fontsize=6.6, color=DARK)

    # otwor pomiarowy
    ax.add_patch(Circle((61, 55), 25, fc="#eef4fa", ec=ACC, lw=1.6))
    ax.add_patch(Circle((61, 55), 12, fc="#bfe4ee", ec=ACC, lw=1.0))
    ax.text(61, 55, "fi 12\nwidzi\nBPW34", ha="center", va="center", fontsize=5.6, color=DARK)

    # 4 kanaly na okregu R 34
    chans = ((-45, "Ch4\n1030-1050"), (45, "Ch1\n890"), (135, "Ch2\n940"), (225, "Ch3\n975"))
    for ang, lab in chans:
        a = np.deg2rad(ang)
        x, y = 61 + 34 * np.cos(a), 55 + 34 * np.sin(a)
        ax.add_patch(Circle((x, y), 4.6, fc="#8a3b3b", ec=DARK, lw=1.0))
        ax.annotate("", xy=(61 + 14 * np.cos(a), 55 + 14 * np.sin(a)), xytext=(x, y),
                    arrowprops=dict(arrowstyle="->", color="#b03030", lw=1.2,
                                    connectionstyle="arc3,rad=0.15"))
        ax.text(61 + 46 * np.cos(a), 55 + 46 * np.sin(a), lab, ha="center", va="center",
                fontsize=7.0, color="#8a3b3b", weight="bold")

    # przegrody
    for ang in (0, 90, 180, 270):
        a = np.deg2rad(ang)
        ax.plot([61 + 15 * np.cos(a), 61 + 44 * np.cos(a)],
                [55 + 15 * np.sin(a), 55 + 44 * np.sin(a)],
                color=DARK, lw=3.6, solid_capstyle="butt", alpha=0.8)
    ax.text(61, 9.5, "grube czarne przegrody miedzy kanalami (baffle)", ha="center",
            fontsize=6.4, color=DARK)

    ax.text(61, 114, "BPW34 + soczewka leza na osi otworu pomiarowego, nad nim", ha="center",
            fontsize=6.8, color=DARK)

    dim_h(ax, 0, 130, -8, "130 mm")
    dim_v(ax, 0, 110, -8, "110 mm")
    ax.annotate("", xy=(61, 55), xytext=(61 + 24, 55 - 24.5), arrowprops=dict(arrowstyle="<->", color=ACC, lw=0.8))
    ax.text(74, 43, "R 34", fontsize=6.2, color=ACC, ha="center")

    ax.set_xlim(-20, 145)
    ax.set_ylim(-20, 126)
    ax.set_title("RYS. 2   Rozmieszczenie kanali - widok z gory (bez pokrywy)",
                 fontsize=10.5, color=DARK, weight="bold", loc="left")
    fig.tight_layout()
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
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ax.set_aspect("equal")
    ax.axis("off")

    # probka
    ax.add_patch(Rectangle((0, 0), 96, 8, fc="#f0e7cd", ec="none"))
    for i in range(16):
        ax.add_patch(Circle((3 + i * 6, 4), 2.6, fc=GRAIN, ec="#a8905f", lw=0.4))
    ax.text(48, -5, "PROBKA (ziarno sypkie, warstwa >= 40 mm - rysunek w skali skroconej w pionie)",
            ha="center", fontsize=6.8, color="#6b5324")

    # przeslona: szyba 12 mm nad dnem warstwy (skala 1:1 w pionie)
    ax.add_patch(Rectangle((26, 8), 40, 1.4, fc="#bfe4ee", ec=DARK, lw=1.0))
    ax.text(70, 8.7, "PTFE 0,25 + 2 x szklo 1 mm", fontsize=5.8, color=DARK)

    # wiazka padajaca
    ax.plot([12, 30], [34, 12], color="#b03030", lw=1.6)
    ax.annotate("", xy=(30, 12), xytext=(27, 18),
                arrowprops=dict(arrowstyle="->", color="#b03030", lw=1.6))
    ax.text(9, 36, "LED  45 st.", fontsize=6.8, color="#b03030", ha="left")
    ax.text(66, 15.5, "odbicie lustrzane\n(idzie w bok, nie do detektora)",
            fontsize=5.6, color="#b03030", ha="left", va="center")

    # odbicie rozproszone - zbiega sie na detektorze
    for dx in (-5, -2.5, 0, 2.5, 5):
        ax.annotate("", xy=(45 + dx * 0.55, 22), xytext=(37, 9.4),
                    arrowprops=dict(arrowstyle="->", color="#c58a1a", lw=0.8))
    ax.text(24, 24, "rozproszone", fontsize=5.8, color="#a06f10", rotation=62)

    # detektor - bez soczewki, 10 mm nad szyba (skala 1:1 w pionie)
    ax.add_patch(Rectangle((41, 22), 8, 3.2, fc="#3b4a5f", ec=DARK, lw=1.0))
    ax.text(52, 23.6, "BPW34 (bez soczewki)", fontsize=6.2)
    ax.plot([45, 45], [12, 22], color=ACC, lw=0.7, ls=(0, (2, 2)))

    dim_v(ax, 9.4, 22, 62, "12,25 mm", size=6.0)
    ax.text(48, -13.0, "detektor widzi kat +-65 st. -> z 12,25 mm obejmuje plamke do fi 44 mm;\n"
                       "soczewka NIE pomaga (etendue) - patrz rozdz. 12 karty",
            ha="center", va="center", fontsize=6.4, color=DARK,
            bbox=dict(fc=FILL, ec=DARK, lw=0.7, pad=2.5))

    ax.set_xlim(-4, 96)
    ax.set_ylim(-19, 44)
    ax.set_title("RYS. 4   Geometria optyczna jednego kanalu", fontsize=10.5, color=DARK,
                 weight="bold", loc="left")
    fig.tight_layout()
    fig.savefig(OUT + "_rys4_optyka.png", dpi=200, facecolor="white")
    plt.close(fig)


for f in (rys1, rys2, rys3, rys4):
    f()
print("OK rysunki v2")
