# -*- coding: utf-8 -*-
"""
Arkusz przymiarki 1:1 (A4) — wydruk, połóż moduł ESP32, sprawdź który rysunek pasuje.

ZASADA ŻELAZNA: żaden napis nie może leżeć na kółku ani go dotykać.
Numery pinów stoją POZA pasem kółek (1 z lewej, ostatni z prawej), a cyfra
wskazująca „gdyby rząd miał 20 padów" jest nad szarymi kółkami pomocniczymi.

Skrypt SAM SIEBIE SPRAWDZA po narysowaniu: detektor z sheet_check.py liczy kółka
na gotowym obrazie dwiema metodami (pierścienie + plamy) i porównuje z liczbą padów.
Bez zgodności nie zapisuje PDF i kończy się kodem 1.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, "/home/user/repo/nir_tia_pcb/tools")
import sheet_check as sc

DPI = 300
MM = DPI / 25.4
A4 = (int(210 * MM), int(297 * MM))
OUT_PDF = "/home/user/repo/dokumentacja/PRZYMIARKA_modul_1do1.pdf"
OUT_PNG = "/home/user/repo/dokumentacja/PRZYMIARKA_modul_1do1.png"

KOL_A = (25, 25, 25)
KOL_B = (12, 85, 175)
KOL_SZARY = (185, 185, 185)      # jaśniejsze niż próg tuszu (160) — detektor je pomija


def fnt(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    try:
        return ImageFont.truetype(p, int(sz * MM))
    except Exception:
        return ImageFont.load_default()


def pt(x, y):
    return (x * MM, y * MM)


im = Image.new("RGB", A4, "white")
d = ImageDraw.Draw(im)
f_title, f_h, f_t, f_s, f_xs = fnt(4.6, True), fnt(4.0, True), fnt(2.6), fnt(2.2), fnt(1.8)

d.text(pt(14, 11), "PRZYMIARKA 1:1 — która płytka pasuje do Twojego modułu ESP32?", fill="black", font=f_title)
d.text(pt(14, 18), "Wydrukuj w 100% (bez opcji „dopasuj do strony”). Połóż moduł na rysunku — "
                   "piny muszą trafić w kółka.", fill="black", font=f_t)

# --- pasek skali 50 mm
BAR_Y, BAR_X = 25.0, 14.0
d.line([pt(BAR_X, BAR_Y), pt(BAR_X + 50, BAR_Y)], fill="black", width=int(0.4 * MM))
for i in range(11):
    d.line([pt(BAR_X + i * 5, BAR_Y - 1.5), pt(BAR_X + i * 5, BAR_Y + 1.5)], fill="black",
           width=int(0.35 * MM))
    if i % 2 == 0:
        d.text(pt(BAR_X + i * 5 - 0.9, BAR_Y + 2.0), str(i // 2 * 10), fill="black", font=f_xs)
d.text(pt(BAR_X + 55, BAR_Y - 1.2), "pasek = 50 mm (sprawdź linijką; jeśli inny — wydruk nie jest 1:1)",
       fill="black", font=f_xs)


def rysuj_rzad(n, y, col, kolor, opis, x_ref):
    """rysuje rząd n otworów. Napisy WYŁĄCZNIE poza pasem kółek."""
    r = 0.85                  # otwór 1,70 mm (czarny, ciągły)
    r_tol = 1.10              # zapas 2,20 mm (jasnoszary, kreskowany — nie zlewa się)

    def kolko(cx, promien, kolor_obrysu, grubosc, kreska=False):
        box = [(cx - promien) * MM, (y - promien) * MM, (cx + promien) * MM, (y + promien) * MM]
        if kreska:
            for a in range(0, 360, 24):
                d.arc(box, a, a + 14, fill=kolor_obrysu, width=int(grubosc * MM))
        else:
            d.ellipse(box, outline=kolor_obrysu, width=int(grubosc * MM))

    for i in range(n):
        cx = col + i * 2.54
        kolko(cx, r_tol, KOL_SZARY, 0.16, kreska=True)
        kolko(cx, r, kolor, 0.32)

    # osobne szare kółka: gdzie wypadłby pin n+1, n+2, n+3
    for k in (1, 2, 3):
        kolko(col + (n - 1 + k) * 2.54, r, KOL_SZARY, 0.22, kreska=True)
    d.text(pt(col + n * 2.54 - 0.85, y - 3.0), str(n + 1), fill=(150, 150, 150), font=f_xs)

    d.text(pt(col - 3.8, y - 0.95), "1", fill=kolor, font=f_xs)
    d.text(pt(col + (n + 2) * 2.54 + 2.0, y - 0.95), str(n), fill=kolor, font=f_xs)
    d.text(pt(x_ref, y - 0.95), opis, fill=kolor, font=f_xs)


def blok(y0, n, tytul, opis, kolor, linie):
    d.text(pt(14, y0), tytul, fill="black", font=f_h)
    d.text(pt(14, y0 + 5.4), opis, fill="black", font=f_s)
    d.text(pt(14, y0 + 9.0), "czarne kółko = otwór 1,70 mm · kreskowana obwódka = zapas 2,20 mm · "
                             "kreskowane kółka dalej = miejsce pinu %d (i %d, %d), gdyby rząd był dłuższy" % (n + 1, n + 2, n + 3),
           fill=(120, 120, 120), font=f_xs)
    col = 32.0
    x_ref = col + (n + 5) * 2.54 + 3.0
    punkty = [[], [], []]
    for idx, (dy, lab) in enumerate(linie):
        y = y0 + 15.0 + dy
        rysuj_rzad(n, y, col, kolor, lab, x_ref)
        punkty[idx] = [(col + i * 2.54, y) for i in range(n)]
    return punkty


# --- A: 19 padów
pA = blok(36, 19, "RYSUNEK A — moduł 38-pin (DevKitC): 19 padów w rzędzie",
          "Jeśli piny modułu trafiają w te kółka — moduł ma 19 padów (38 pinów).", KOL_A,
          [(0.0, "rząd 1 (od USB)"), (22.86, "rząd 2 — odstęp 22,86 mm"),
           (25.40, "rząd 2 — odstęp 25,40 mm (drugi wariant)")])
ysA = [36 + 15.0 + dy for dy, _ in [(0.0, 0), (22.86, 0), (25.40, 0)]]
y_koniec_A = max(ysA) + 1.5

d.line([pt(14, y_koniec_A + 4), pt(196, y_koniec_A + 4)], fill=KOL_SZARY, width=int(0.3 * MM))

# --- B: 15 padów
y0B = y_koniec_A + 10
pB = blok(y0B, 15, "RYSUNEK B — moduł 30-pin (DevKit V1): 15 padów w rzędzie",
          "Jeśli piny modułu trafiają w te kółka — moduł ma 15 padów (30 pinów).", KOL_B,
          [(0.0, "rząd 1 (od USB)"), (22.86, "rząd 2 — odstęp 22,86 mm"),
           (25.40, "rząd 2 — odstęp 25,40 mm (drugi wariant)")])
ysB = [y0B + 15.0 + dy for dy, _ in [(0.0, 0), (22.86, 0), (25.40, 0)]]

foot = max(ysB) + 12
d.text(pt(14, foot), "Co dalej:", fill="black", font=f_h)
d.text(pt(14, foot + 6), "A pasuje → płytka uniwersalna af06c46 (obsłuży 22,86 i 25,40 mm)", fill="black", font=f_s)
d.text(pt(14, foot + 9.6), "B pasuje → płytka 30-pin d67c047 (też oba rozstawy)", fill="black", font=f_s)
d.text(pt(14, foot + 13.2), "żaden nie pasuje (np. 20 padów) → napisz „20”, powstanie nowy footprint",
       fill="black", font=f_s)
d.text(pt(14, foot + 19), "Skala 1:1, raster 2,54 mm, odstępy rzędów 22,86 i 25,40 mm. "
                          "Bez drukarki: zmierz linijką długość rzędu — 19 padów = 45,72 mm, "
                          "15 padów = 35,56 mm, 20 padów = 48,26 mm.",
       fill=(95, 95, 95), font=f_xs)

# ---------------------------------------------------------------- SAMOKONTROLA
arr = np.array(im)
grupy = []
for i, lab in enumerate(["A rząd 1", "A rząd 2 (22,86)", "A rząd 2 (25,40)"]):
    grupy.append(dict(nazwa=lab, n=19, kolor=KOL_A, punkty=pA[i]))
for i, lab in enumerate(["B rząd 1", "B rząd 2 (22,86)", "B rząd 2 (25,40)"]):
    grupy.append(dict(nazwa=lab, n=15, kolor=KOL_B, punkty=pB[i]))

ok, raport = sc.sprawdz(arr, grupy)

# kontrola paska 50 mm — po środkach skrajnych kresek (nie po szerokości tuszu)
maska_ciemna = sc.maska_ciemna(arr)
dlugosc, kresek = sc.pomiar_paska(maska_ciemna, (BAR_Y - 0.95) * MM, 10, 80)
pasek_ok = abs(dlugosc - 50.0) < 0.15 and kresek == 11
ok = ok and pasek_ok

print("=== SAMOKONTROLA ARKUSZA ===")
print(raport)
print("pasek skali: %.2f mm, kresek %d (wymagane 50,00 ±0,15 mm i 11 kresek) -> %s"
      % (dlugosc, kresek, "OK" if pasek_ok else "BŁĄD"))

if not ok:
    im.save(OUT_PNG.replace(".png", "_BLAD.png"), "PNG")
    print("\nARKUSZ ODRZUCONY — nie zapisuję PDF. Obraz do diagnozy: %s" % OUT_PNG)
    sys.exit(1)

im.save(OUT_PNG, "PNG")
im.save(OUT_PDF, "PDF", resolution=DPI)
print("\nZapisano (po kontroli): %s\n                      %s" % (OUT_PDF, OUT_PNG))
