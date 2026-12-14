# -*- coding: utf-8 -*-
"""PRZYMIARKA 1:1 — wersja POPRAWIONA (v2).

Poprawki względem make_template.py z 486220b:
  1. Ostatnie kółko było zadrukowywane numerem ("19"/"15") w tym samym kolorze
     -> nóżka nie miała w co trafić. Teraz numer ostatniego kółka jest
     NA ZEWNĄTRZ obrysu, a kółko zostaje czyste.
  2. Kółko 1,70 mm -> 2,20 mm (nóżka 0,8 mm ma zapas na rozchylenie).
  3. Numeracja: kółka 1 i 2 dostają małe cyfry NAD kółkiem, nie w środku.
  4. Rysunek A i B mają WŁASNE bloki z wyraźnym "X" rozdzielającym.
  5. Każdy rząd ma 3 kółka zapasu po prawej, żeby rozróżnić 19/20 i 15/16.
  6. Pasek kontrolny 50 mm z tickami co 10 mm — bez zmian (był poprawny).

Wydruk A4 @ 300 DPI, skala 1:1.
"""
import os
from PIL import Image, ImageDraw, ImageFont

DPI = 300
MM = DPI / 25.4
A4 = (int(210 * MM), int(297 * MM))


def font(sz, bold=False):
    base = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    try:
        return ImageFont.truetype(base, int(sz * MM))
    except Exception:
        return ImageFont.load_default()


im = Image.new("RGB", A4, "white")
d = ImageDraw.Draw(im)
f_title = font(4.6, True)
f_h = font(3.6, True)
f_t = font(2.5)
f_s = font(2.1)
f_xs = font(1.7)

KOLOR = (25, 25, 25)
KOLOR_B = (12, 85, 175)
ROZM_KOLKA = 2.20 / 2   # promien w mm


def mmpt(x, y):
    return (x * MM, y * MM)


# ---------- naglowek ----------
d.text(mmpt(14, 9), "PRZYMIARKA 1:1 — która płytka pasuje do Twojego modułu ESP32?",
       fill="black", font=f_title)
d.text(mmpt(14, 17), "Wydrukuj w 100% (bez „dopasuj do strony”). Połóż moduł — każda nóżka musi trafić w kółko.",
       fill="black", font=f_t)

# ---------- pasek kontrolny 50 mm ----------
d.line([mmpt(14, 25), mmpt(64, 25)], fill="black", width=int(0.35 * MM))
for i in range(6):
    d.line([mmpt(14 + i * 10, 23.5), mmpt(14 + i * 10, 26.5)], fill="black", width=int(0.35 * MM))
d.text(mmpt(66, 23.5), "ten pasek = dokładnie 50 mm (zmierz linijką)", fill="black", font=f_xs)


def rysunek(y0, n, tytul, opis, kolor, etykieta):
    """Rysuje 3 rzedy po n kolek + 3 kolka zapasu. Zwraca y nastepnego bloku."""
    d.text(mmpt(14, y0), tytul, fill="black", font=f_h)
    d.text(mmpt(14, y0 + 5.0), opis, fill="black", font=f_s)

    top = y0 + 11.0
    col = 30.0
    n_zapas = 3

    for dy, lab in [(0.0, "rząd 1 (od USB)"),
                    (22.86, "rząd 2 — odstęp 22,86 mm"),
                    (25.40, "rząd 2 — odstęp 25,40 mm")]:
        for i in range(n + n_zapas):
            cx, cy = col + i * 2.54, top + dy
            # kólko zapasu rysujemy kreska przerywana (inny styl)
            zapas = i >= n
            if zapas:
                # krotki łuk zamiast pelnego koleczka - sygnal "zapas"
                d.arc([(cx - ROZM_KOLKA) * MM, (cy - ROZM_KOLKA) * MM,
                       (cx + ROZM_KOLKA) * MM, (cy + ROZM_KOLKA) * MM],
                      0, 180, fill=(150, 150, 150), width=int(0.25 * MM))
            else:
                d.ellipse([(cx - ROZM_KOLKA) * MM, (cy - ROZM_KOLKA) * MM,
                           (cx + ROZM_KOLKA) * MM, (cy + ROZM_KOLKA) * MM],
                          outline=kolor, width=int(0.3 * MM))
        # numeracja NA ZEWNATRZ, nad kolkiem — nigdy w srodku
        d.text(mmpt(col - 1.0, top + dy - 4.2), "1", fill=kolor, font=f_xs)
        d.text(mmpt(col + 2.54 - 0.6, top + dy - 4.2), "2", fill=kolor, font=f_xs)
        d.text(mmpt(col + (n - 1) * 2.54 - 1.2, top + dy - 4.2), str(n), fill=kolor, font=f_xs)
        if n != 19:
            d.text(mmpt(col + (n - 1) * 2.54 - 1.2, top + dy + 1.6), str(n), fill=kolor, font=f_xs)
        # podpis rzedu po prawej, za kolkiem zapasu
        d.text(mmpt(col + (n + n_zapas) * 2.54 + 2.0, top + dy - 1.0), lab, fill=kolor, font=f_xs)

    d.text(mmpt(col + (n + n_zapas) * 2.54 + 2.0, top + 3.0),
           "%d otworów + 3 zapasu" % n, fill=kolor, font=f_xs)

    return top + 25.40 + 7.0


# ---------- RYSUNEK A ----------
y = rysunek(33, 19, "RYSUNEK A — moduł 38-pin (DevKitC): 19 padów w rzędzie",
            "Jeśli WSZYSTKIE 19 nóżek trafia w czyste kółka — moduł ma 19 padów (38 pinów).",
            KOLOR, "A")

# separator
d.line([mmpt(14, y + 1), mmpt(196, y + 1)], fill=(160, 160, 160), width=int(0.4 * MM))
d.text(mmpt(90, y + 2.5), "▲ RYSUNEK A  /  RYSUNEK B ▼", fill=(110, 110, 110), font=f_xs)

# ---------- RYSUNEK B ----------
y2 = rysunek(y + 10, 15, "RYSUNEK B — moduł 30-pin (DevKit V1): 15 padów w rzędzie",
             "Jeśli WSZYSTKIE 15 nóżek trafia w czyste kółka — moduł ma 15 padów (30 pinów).",
             KOLOR_B, "B")

# ---------- co dalej ----------
foot = y2 + 4
d.line([mmpt(14, foot), mmpt(196, foot)], fill=(160, 160, 160), width=int(0.4 * MM))
d.text(mmpt(14, foot + 4), "Co dalej:", fill="black", font=f_h)
d.text(mmpt(20, foot + 11), "A pasuje  →  płytka uniwersalna af06c46 (obsłuży 22,86 i 25,40 mm)",
       fill="black", font=f_s)
d.text(mmpt(20, foot + 15), "B pasuje  →  płytka 30-pin d67c047 (też oba rozstawy)",
       fill="black", font=f_s)
d.text(mmpt(20, foot + 19), "żaden nie pasuje  →  napisz „20”, zrobię nowy footprint",
       fill="black", font=f_s)
d.text(mmpt(14, foot + 27),
       "Skala 1:1, obrys modułu pominięty — liczą się tylko otwory. Raster 2,54 mm. "
       "Kółka zapasu (półokręgi) pokazują, gdzie skończyłby się rząd 20/16.",
       fill=(95, 95, 95), font=f_xs)

outdir = os.path.dirname(os.path.abspath(__file__))
pdf = os.path.join(outdir, "PRZYMIARKA_modul_1do1_v2.pdf")
png = os.path.join(outdir, "PRZYMIARKA_modul_1do1_v2.png")
im.save(png, "PNG")
im.save(pdf, "PDF", resolution=DPI)
print("zapisano:", pdf, png, im.size)
