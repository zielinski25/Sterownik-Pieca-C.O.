# -*- coding: utf-8 -*-
"""make_schematic.py — schemat do czytania (PDF), generowany z design.py.

Projekt nie ma pliku .kicad_sch — źródłem prawdy jest tools/design.py (sieci)
plus dokumentacja/SCHEMAT_TIA_C_O.md (opis). Ten skrypt rysuje:

  str. 1  tor lasera po zmianie (Q1/R15/R16) + interlock (K1, S1, S2, D5)
  str. 2  mapa wszystkich sieci: sieć -> piny (z design.py)
  str. 3  wyprowadzenia X1 (moduł 30-pin) — mapa wsuwania

Wyjście: reports/SCHEMAT_30PIN.pdf
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design

DPI = 300
MM = DPI / 25.4
A4 = (int(210 * MM), int(297 * MM))
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "reports", "SCHEMAT_30PIN.pdf")


def fnt(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    try:
        return ImageFont.truetype(p, int(sz * MM))
    except Exception:
        return ImageFont.load_default()


class Karta:
    def __init__(self):
        self.im = Image.new("RGB", A4, "white")
        self.d = ImageDraw.Draw(self.im)

    def pt(self, x, y):
        return (x * MM, y * MM)

    def tekst(self, x, y, t, sz=2.4, bold=False, kol="black"):
        self.d.text(self.pt(x, y), t, fill=kol, font=fnt(sz, bold))

    def linia(self, pts, kol="black", w=0.35):
        self.d.line([self.pt(x, y) for x, y in pts], fill=kol, width=max(1, int(w * MM)))

    def prost(self, x, y, w, h, kol="black", szer=0.35, fill=None):
        self.d.rectangle([self.pt(x, y), self.pt(x + w, y + h)], outline=kol,
                         width=max(1, int(szer * MM)), fill=fill)

    def kropka(self, x, y, r=0.6, kol="black"):
        self.d.ellipse([self.pt(x - r, y - r), self.pt(x + r, y + r)], fill=kol)

    def poly(self, pts, fill="black"):
        self.d.polygon([self.pt(x, y) for x, y in pts], fill=fill)

    def gnd(self, x, y):
        self.linia([(x, y), (x, y + 2.0)])
        self.linia([(x - 1.6, y + 2.0), (x + 1.6, y + 2.0)], w=0.5)
        self.linia([(x - 1.0, y + 2.9), (x + 1.0, y + 2.9)], w=0.5)
        self.linia([(x - 0.45, y + 3.8), (x + 0.45, y + 3.8)], w=0.5)
        self.tekst(x - 0.9, y + 4.3, "GND", 1.9)

    def rezystor(self, x, y, ozn, wart, pionowo=False):
        if pionowo:
            self.prost(x - 0.9, y, 1.8, 1.9)
            self.tekst(x + 1.4, y + 1.3, "%s  %s" % (ozn, wart), 2.0)
        else:
            self.prost(x, y - 0.9, 1.9, 1.8)
            self.tekst(x - 0.2, y - 3.3, "%s  %s" % (ozn, wart), 2.0)

    def mosfet(self, x, y, ozn):
        """klucz NMOS: bramka z lewej, dren góra, źródło dół"""
        self.d.ellipse([self.pt(x - 3.2, y - 3.4), self.pt(x + 3.2, y + 3.4)],
                       outline="black", width=max(1, int(0.3 * MM)))
        self.linia([(x - 1.6, y - 2.2), (x - 1.6, y + 2.2)], w=0.45)     # bramka
        self.linia([(x - 0.6, y - 2.2), (x - 0.6, y - 0.7)], w=0.45)
        self.linia([(x - 0.6, y - 0.4), (x - 0.6, y + 0.4)], w=0.45)
        self.linia([(x - 0.6, y + 0.7), (x - 0.6, y + 2.2)], w=0.45)
        self.linia([(x - 0.6, y - 1.45), (x + 1.2, y - 1.45)])           # dren
        self.linia([(x + 1.2, y - 1.45), (x + 1.2, y - 3.2)])
        self.linia([(x - 0.6, y + 1.45), (x + 1.2, y + 1.45)])           # źródło
        self.linia([(x + 1.2, y + 1.45), (x + 1.2, y + 3.2)])
        self.linia([(x - 0.1, y), (x + 0.9, y)])
        self.linia([(x - 1.6, y), (x - 2.6, y)])                          # wyprowadzenie bramki
        self.tekst(x + 4.6, y - 2.8, ozn + "  2N7002", 2.0, bold=True)

    def zapisz(self):
        return self.im


# =========================================================== STRONA 1: LASER
k = Karta()
k.tekst(14, 11, "SCHEMAT — tor lasera po zmianie (klucz 2N7002) i interlock", 4.4, bold=True)
k.tekst(14, 18, "Rysunek z netlisty projektu (tools/design.py). Nazwy pinów jak na płytce.", 2.2)

# ---------------------------------------------------------------- 1. TOR EN
k.tekst(14, 28, "1. Tor sygnałowy (EN) — tu doszedł klucz", 3.0, bold=True)

k.prost(14, 40, 22, 8)
k.tekst(15.4, 42.0, "X1.25  GPIO19", 2.2, bold=True)
k.tekst(15.4, 45.4, "moduł ESP32", 1.9)
k.linia([(36, 44), (46, 44)])
k.tekst(36.4, 40.2, "LASER_EN", 1.9)

k.prost(46, 43.0, 4.4, 2.0)
k.tekst(46.0, 38.2, "R15  100 Ω", 2.0, bold=True)
k.linia([(50.4, 44), (66.4, 44)])
k.tekst(51.0, 45.6, "LASER_G", 1.9)
k.kropka(62, 44, 0.45)

k.mosfet(70, 44, "Q1")

k.linia([(71.2, 40.6), (71.2, 34)])
k.linia([(71.2, 34), (104, 34)])
k.tekst(80, 35.4, "LASER_DRV", 1.9, bold=True)
k.linia([(104, 34), (104, 36)])
k.prost(104, 32, 20, 8)
k.tekst(105.4, 34.0, "X6.1", 2.2, bold=True)
k.tekst(105.4, 37.4, "złącze lasera", 1.9)

k.linia([(71.2, 47.4), (71.2, 52)])
k.gnd(71.2, 52)

k.linia([(62, 44), (62, 58)])
k.prost(61.1, 58, 1.8, 4.0)
k.tekst(63.4, 59.2, "R16  100 kΩ", 2.0, bold=True)
k.linia([(62, 62), (62, 66)])
k.gnd(62, 66)

k.tekst(14, 78, "Stan bezpieczny: GPIO19 = LOW albo reset — R16 ściąga bramkę do masy, klucz", 2.1)
k.tekst(14, 81.2, "zamknięty, dren (X6.1) „wisi”. Sterownik lasera nie dostaje masy.", 2.1)
k.tekst(14, 85.4, "GPIO19 = HIGH — klucz otwarty, X6.1 zwierany do masy. Bramka bierze µA,", 2.1)
k.tekst(14, 88.6, "więc pin GPIO19 nie dźwiga prądu lasera. To była cała poprawka.", 2.1)

# ------------------------------------------------------------- 2. INTERLOCK
k.tekst(14, 100, "2. Interlock — bez zmian, sprzętowy (nic tu nie dodano)", 3.0, bold=True)

# D5 nad cewką
k.linia([(34, 116), (34, 109), (37.4, 109)])
k.linia([(41.4, 109), (42, 109), (42, 116)])
k.poly([(37.4, 107.6), (37.4, 110.4), (40.2, 109)])
k.linia([(40.2, 107.6), (40.2, 110.4)], w=0.5)
k.tekst(43.4, 107.4, "D5  1N4148  (gaszenie cewki)", 1.9)

k.tekst(14, 118.4, "VCC5", 2.2, bold=True)
k.linia([(26, 120), (34, 120)])
k.prost(34, 116, 16, 8)
k.tekst(35.4, 117.8, "cewka K1", 2.1)
k.tekst(35.4, 121.4, "piny 2–5", 1.8)
k.linia([(50, 120), (58, 120)])
k.prost(58, 116, 14, 8)
k.tekst(59.4, 117.8, "S1  klapka", 2.1)
k.tekst(59.4, 121.4, "N.C.", 1.8)
k.linia([(72, 120), (80, 120)])
k.prost(80, 116, 14, 8)
k.tekst(81.4, 117.8, "S2  E-stop", 2.1)
k.tekst(81.4, 121.4, "N.C.", 1.8)
k.linia([(94, 120), (100, 120)])
k.gnd(100, 120)
k.tekst(50.6, 125.0, "INTERLOCK_LOOP", 1.8)
k.tekst(72.8, 125.0, "IL_SEG2", 1.8)

# ------------------------------------------------------- 3. STYK PRZEKAŹNIKA
k.tekst(14, 138, "3. Styk przekaźnika — powrót lasera", 3.0, bold=True)
k.prost(14, 146, 22, 8)
k.tekst(15.4, 148.0, "X6.2", 2.2, bold=True)
k.tekst(15.4, 151.4, "powrót lasera", 1.9)
k.linia([(36, 150), (46, 150)])
k.tekst(36.4, 146.2, "LASER_RET", 1.9)
k.prost(46, 146, 40, 8)
k.tekst(47.4, 147.8, "K1   styk:  COM → NO", 2.1, bold=True)
k.tekst(47.4, 151.4, "piny 1 (COM) i 3 (NO);  K1.4 nieużywany", 1.8)
k.linia([(86, 150), (96, 150)])
k.gnd(96, 150)

k.tekst(14, 162, "Klapka albo E-stop otwarte → cewka K1 bez zasilania → styk NO rozwarty →", 2.1)
k.tekst(14, 165.2, "powrót lasera odcięty, niezależnie od GPIO19 i klucza Q1.", 2.1)
k.tekst(14, 168.4, "Dlatego klucz NIE MOŻE stać w torze powrotu — tam nie ma żadnego elementu czynnego.", 2.1, bold=True)

# ------------------------------------------------------------ 4. ZŁĄCZE X6
k.tekst(14, 180, "4. Złącze X6 — co jest na którym pinie", 3.0, bold=True)
k.prost(14, 186, 9, 6, fill=(238, 238, 238))
k.prost(14, 194, 9, 6, fill=(238, 238, 238))
k.tekst(16.2, 188.0, "1", 2.2, bold=True)
k.tekst(16.2, 196.0, "2", 2.2, bold=True)
k.tekst(26, 188.0, "LASER_DRV — dren klucza Q1 (sygnał do sterownika lasera)", 2.1)
k.tekst(26, 196.0, "LASER_RET — powrót przez styk przekaźnika K1 do GND", 2.1)

# ------------------------------------------------------------------ UWAGI
k.tekst(14, 208, "Do zapamiętania", 3.0, bold=True)
k.tekst(14, 214, "• X6 to złącze 2-pinowe: sygnał + powrót. Samo nie podaje zasilania laserowi.", 2.1)
k.tekst(14, 217.4, "• Q1 w obudowie SOT-23: 1 = bramka, 2 = źródło, 3 = dren.", 2.1)
k.tekst(14, 220.8, "• Zewnętrzny sterownik z wejściem EN: Q1 jest poprawny TYLKO przy EN aktywnym NISKIM.", 2.1)
k.tekst(14, 224.2, "  Przy EN aktywnym WYSOKIM Q1 zwiera wejście do masy i laser nie zaświeci — Q1 do usunięcia.", 2.1)
k.tekst(14, 227.6, "• Bez R16 klucz „pływa” przy resecie — nie zostawiaj go pustego.", 2.1)
k.tekst(14, 233.4, "UWAGA: laser LCU982561A ma w środku monitor PD i wymaga sterownika prądowego", 2.1, bold=True)
k.tekst(14, 236.8, "(41,7 mA przy R_set 30 Ω). Na tej płytce sterownika NIE MA — X6 to wyjście sygnałowe.", 2.1, bold=True)
k.tekst(14, 240.2, "Trzy warianty rozwiązania: reports/STEROWNIK_LASERA_propozycja.pdf", 2.1, bold=True)
strony = [k.zapisz()]

# ================================================ STRONA 2: MAPA SIECI
import textwrap

k = Karta()
k.tekst(14, 11, "MAPA SIECI — komplet, z tools/design.py", 4.2, bold=True)
k.tekst(14, 18, "Sieć → piny. Pełna lista połączeń płytki (%d sieci, %d elementów)."
       % (len(design.NETS), len(design.COMPONENTS)), 2.2)

kol_x = [14, 79, 144]
SZER = 46
wpisy = []
for nazwa in sorted(design.NETS):
    linie = textwrap.wrap(", ".join(design.NETS[nazwa]), SZER) or [""]
    wpisy.append((nazwa, linie))

y = 26.0
i = 0
while i < len(wpisy):
    paczka = wpisy[i:i + 3]
    wys = 3.4 + 2.9 * max(len(l) for _, l in paczka) + 3.0
    if y + wys > 288:
        strony.append(k.zapisz())
        k = Karta()
        k.tekst(14, 11, "MAPA SIECI — ciąg dalszy", 4.2, bold=True)
        y = 26.0
    for kol, (nazwa, linie) in enumerate(paczka):
        x = kol_x[kol]
        k.tekst(x, y, nazwa, 2.0, bold=True)
        for j, ln in enumerate(linie):
            k.tekst(x, y + 3.6 + 2.9 * j, ln, 1.65)
    y += wys
    i += 3
strony.append(k.zapisz())

# ================================================ STRONA 3: X1 MAPOWANIE
k = Karta()
k.tekst(14, 11, "X1 — moduł 30-pin (2 × 15): co jest na którym padzie", 4.0, bold=True)
k.tekst(14, 17.5, "Numeracja od strony USB, rząd L = pady 1–15, rząd R = pady 16–30.", 2.2)

x1 = {}
for net, pins in design.NETS.items():
    for p in pins:
        if p.startswith("X1."):
            x1[int(p.split(".")[1])] = net

k.prost(14, 24, 88, 130)
k.tekst(16, 26, "PAD   SIEĆ (funkcja)", 2.2, bold=True)
k.tekst(60, 26, "PAD   SIEĆ (funkcja)", 2.2, bold=True)
for i in range(1, 16):
    yy = 31 + (i - 1) * 8.0
    net = x1.get(i, "— (niepodłączony)")
    k.tekst(16, yy, "%2d" % i, 2.2, bold=True)
    k.tekst(22, yy, net, 2.1)
    j = i + 15
    net2 = x1.get(j, "— (niepodłączony)")
    k.tekst(60, yy, "%2d" % j, 2.2, bold=True)
    k.tekst(66, yy, net2, 2.1)

k.tekst(14, 162, "Ważne dla wsuwania modułu:", 3.0, bold=True)
k.tekst(14, 168, "• Rząd R jest na płytce wystawiony DWA razy: w rozstawie 22,86 mm i 25,40 mm.", 2.1)
k.tekst(14, 171.4, "  Moduł 2 × 15 wchodzi w rząd L i JEDEN z rzędów R; drugi zostaje pusty.", 2.1)
k.tekst(14, 174.8, "• Twój moduł: 2 × 15, rozstaw 25,40 mm → wiersz y = 133,40 mm.", 2.1)
k.tekst(14, 178.2, "• Klucz lasera: GPIO19 = pad 25 → R15 → bramka Q1 → X6.1.", 2.1)
strony.append(k.zapisz())

strony[0].save(OUT, "PDF", resolution=DPI, save_all=True, append_images=strony[1:])
# dodatkowo PNG każdej strony (do szybkiego podglądu bez renderera PDF)
for i, im in enumerate(strony, 1):
    im.save(OUT.replace(".pdf", "_str%d.png" % i), "PNG")
print("zapisano:", OUT, "stron:", len(strony))
