# -*- coding: utf-8 -*-
"""make_driver_proposal.py — schematy PROPOZYCJI sterownika lasera (przed rysowaniem płytki).

Strony:
  1. Dlaczego sterownik musi być (fakty z noty + rachunek 1,25 V / 30 Ω)
  2. Wariant 1 — LM317 w trybie źródła prądowego (jak w PLAN_BUDOWY)
  3. Wariant 2 — wzmacniacz + MOSFET + TL431 (lepszy zapas napięcia)
  4. Wariant 3 — gotowy moduł zewnętrzny: co zrobić z Q1 (polaryzacja EN)
  5. Co wybrać — tabela skutków dla płytki i BOM

Wyjście: reports/STEROWNIK_LASERA_propozycja.pdf (+ PNG każdej strony)
"""
import os

from PIL import Image, ImageDraw, ImageFont

DPI = 300
MM = DPI / 25.4
A4 = (int(210 * MM), int(297 * MM))
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJ, "reports", "STEROWNIK_LASERA_propozycja.pdf")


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
        self.teksty = []          # (x, y, tekst, rozmiar_mm) -> warstwa tekstowa PDF

    def pt(self, x, y):
        return (x * MM, y * MM)

    def tekst(self, x, y, t, sz=2.2, bold=False, kol="black"):
        self.d.text(self.pt(x, y), t, fill=kol, font=fnt(sz, bold))
        self.teksty.append((x, y, t, sz))

    def linia(self, pts, kol="black", w=0.35):
        self.d.line([self.pt(x, y) for x, y in pts], fill=kol, width=max(1, int(w * MM)))

    def prost(self, x, y, w, h, kol="black", szer=0.35, fill=None):
        self.d.rectangle([self.pt(x, y), self.pt(x + w, y + h)], outline=kol,
                         width=max(1, int(szer * MM)), fill=fill)

    def kropka(self, x, y, r=0.5):
        self.d.ellipse([self.pt(x - r, y - r), self.pt(x + r, y + r)], fill="black")

    def gnd(self, x, y):
        self.linia([(x, y), (x, y + 1.8)])
        self.linia([(x - 1.5, y + 1.8), (x + 1.5, y + 1.8)], w=0.5)
        self.linia([(x - 0.95, y + 2.6), (x + 0.95, y + 2.6)], w=0.5)
        self.linia([(x - 0.4, y + 3.4), (x + 0.4, y + 3.4)], w=0.5)
        self.tekst(x - 0.85, y + 3.9, "GND", 1.7)

    def rezystor(self, x, y):
        self.prost(x, y - 0.9, 4.2, 1.8)

    def tabela(self, x, y, szer, kolumny, wiersze, sz=1.95, naglowek=True):
        """kolumny: lista szerokości; wiersze: lista list tekstów"""
        yy = y
        for i, row in enumerate(wiersze):
            cx = x
            for j, cell in enumerate(row):
                bold = naglowek and i == 0
                self.tekst(cx, yy, cell, sz, bold=bold)
                cx += kolumny[j]
            yy += 4.6
            if naglowek and i == 0:
                self.linia([(x, yy - 1.4), (x + szer, yy - 1.4)], w=0.25)
        return yy

    def zapisz(self):
        return self.im


strony = []
teksty_stron = []


def dodaj(k):
    """Zapisuje stronę i jej teksty (do warstwy tekstowej)."""
    teksty_stron.append(list(k.teksty))
    strony.append(k.zapisz())


# ============================================== 1. DLACZEGO STEROWNIK MUSI BYĆ
k = Karta()
k.tekst(14, 11, "Sterownik lasera — dlaczego musi być, zanim narysujemy płytkę", 4.0, bold=True)
k.tekst(14, 18, "Podstawa: nota LCU982561A Ver.02 (dane podane przez Ciebie) i dokumenty projektu.", 2.0)

k.tekst(14, 26, "1. Parametry lasera (nota) i co z nich wynika", 3.0, bold=True)
k.tabela(14, 32, 180, [30, 34, 116],
         [["Parametr", "Wartość (nota)", "Znaczenie dla projektu"],
          ["Ith (próg akcji)", "12 typ. / 20 max mA", "poniżej progu laser nie świeci, powyżej — prąd rośnie wykładniczo"],
          ["Iop przy 25 mW", "44 typ. / 55 max mA", "punkt pracy ustawiony na 41,7 mA — poniżej typowego, świadomie"],
          ["Vop", "1,5–2,0 V @ 10 mW", "nota; przy 41,7 mA Vf ≈ 1,49 V z krzywej Vf(I), nota str. 3 — ekstrapolacja 1,8–2,3 V WYCOFANA"],
          ["Sprawność (slope) η", "0,5 min / 0,8 typ mW/mA", "nota, str. 2 — Slope Efficiency (Po = 6,25–18,75 mW); maksimum nie podane"],
          ["Obudowa", "TO-18, okienko z soczewką", "dioda, nie moduł — nie ma w środku żadnej elektroniki zasilającej"],
          ["Monitor PD", "0,10 mA @ 25 mW", "w środku jest fotodioda monitorująca — do regulacji prądu"]])

k.tekst(14, 68, "2. Dlaczego to nie jest „goła dioda, którą wystarczy włączyć”", 3.0, bold=True)
k.tekst(14, 74, "Fotodioda monitorująca w środku obudowy istnieje po to, żeby sterownik porównywał światło", 2.0)
k.tekst(14, 77.4, "z zadaniem i korygował prąd. Bez sterownika jest nieużyteczna. A sama dioda bez ograniczenia", 2.0)
k.tekst(14, 80.8, "prądu przekracza próg 12–20 mA i ulega zniszczeniu — w milisekundach, nie w minutach.", 2.0)

k.tekst(14, 88, "3. Rachunek, który to potwierdza (i który sam podałeś)", 3.0, bold=True)
k.tekst(18, 94, "Rezystor nastawy 30 Ω, prąd zadany 41,7 mA", 2.1)
k.tekst(18, 98, "41,7 mA × 30 Ω = 1,251 V", 2.3, bold=True)
k.tekst(18, 102, "Czyli 30 Ω jest rezystorem NASTAWY źródła prądowego o napięciu odniesienia 1,25 V —", 2.0)
k.tekst(18, 105.4, "a nie ogranicznikiem w szereg. Gdyby był ogranicznikiem: (5 V − 2 V) / 30 Ω = 100 mA.", 2.0)
k.tekst(18, 108.8, "100 mA to prawie dwa razy więcej niż Iop max (55 mA) — dioda padłaby od razu.", 2.0)

k.tekst(14, 116, "4. Gdzie w projekcie jest ta sprzeczność", 3.0, bold=True)
k.tabela(14, 122, 180, [46, 134],
         [["Miejsce", "Co mówi"],
          ["dokumentacja/PLAN_BUDOWY.md", "„386 mW na LM317, laser 23 mW — zimny” → plan zakładał LM317 jako źródło prądowe"],
          ["dokumentacja/ETAP1_URUCHOMIENIE.md", "„prąd lasera 41,7 mA ±2 mA, rezystor nastawy 2 × 15 Ω = 30 Ω” → nastawa, nie ogranicznik"],
          ["dokumentacja/PROWENIENCJA_LICZB.md", "monitor PD 0,10 mA @ 25 mW; Ith 12/20 mA; Iop typ. 44 mA — nota przeczytana"],
          ["tools/design.py (BOM, netlista)", "ŻADNEGO sterownika — jest tylko X6: sygnał + powrót"],
          ["schemat str.1, sek. 4", "„X6 samo nie podaje zasilania laserowi” — prawda, ale to znaczy, że sterownik jest POZA płytką"],
          ["K1 SRD-05VDC (interlock)", "przyciąganie 75 % max (3,75 V), Operation 10 ms max, Release 5 ms max — Songle"]])

k.tekst(14, 158, "5. Wniosek", 3.0, bold=True)
k.tekst(14, 164, "Płytka w wersji af67f82 ma klucz 2N7002 w torze EN, ale nie ma sterownika prądowego.", 2.1, bold=True)
k.tekst(14, 167.8, "X6 bez zdefiniowanego sterownika jest złączem donikąd — dokładnie jak napisałeś.", 2.1, bold=True)
k.tekst(14, 173, "Twoje zdanie „goła dioda (41,7 mA)” było moim błędem. W tym samym repo jest zapis,", 2.0)
k.tekst(14, 176.4, "że fotodioda monitorująca jest w laserze (JAK_POPRAWIĆ_BŁĄD_POMIARU.md). Nie sprawdziłem tego", 2.0)
k.tekst(14, 179.8, "przed dodaniem Q1 — dlatego pytanie o sterownik jest teraz pytaniem pierwszym, nie ostatnim.", 2.0)

k.tekst(14, 188, "6. Architektura, którą trzeba wybrać (3 drogi)", 3.0, bold=True)
k.tabela(14, 194, 180, [16, 52, 112],
         [["", "Wariant", "Co to znaczy dla płytki"],
          ["1", "LM317 na płytce", "zgodne z PLAN_BUDOWY; 30 Ω daje 41,7 mA; zapas napięcia cienki — patrz str. 3"],
          ["2", "wzmacniacz + MOSFET", "lepszy zapas, można domknąć pętlę na monitor PD; +1 wzmacniacz, +TL431 — patrz str. 4"],
          ["3", "gotowy moduł zewnętrzny", "płytka tylko steruje; trzeba znać polaryzację EN — patrz str. 7"]])
k.tekst(14, 216, "Do dróg 1 i 2 dochodzi klucz włączający na GPIO19 (Q3, str. 2) — bez niego laser świeci od 5 V.", 2.1)
k.tekst(14, 222, "Dopóki nie wiadomo, która droga — nie rysuję płytki i nie robię Gerberów.", 2.2, bold=True)
dodaj(k)

# ============================================ 2. WEJŚCIE WŁĄCZAJĄCE (KLUCZ)
k = Karta()
k.tekst(14, 11, "Wejście włączające (klucz): Q3 wysterowuje Q4, a nie odniesienie", 4.0, bold=True)
k.tekst(14, 18, "Bez klucza warianty 1 i 2 włączały laser po samym podaniu 5 V. Poniżej: dlaczego wersja z v3", 2.0)
k.tekst(14, 21.4, "(Q3 szeregowo w torze odniesienia) nie mogła zostać i co jest zamiast niej.", 2.0)

k.tekst(14, 29, "1. Dwie uwagi z Twojego audytu — obie trafione", 3.0, bold=True)
k.tekst(18, 35, "Vgs Q3 w v3: źródło na 1,2475 V, bramka 3,3 V → Vgs = 3,3 − 1,2475 = 2,05 V. Nexperia Rev.06", 2.0)
k.tekst(18, 38.4, "podaje Rds(on) tylko dla Vgs 4,5 V i 10 V, a Vgs(th) = 1,0–2,5 V — przy 2,05 V to obszar", 2.0)
k.tekst(18, 41.8, "podprogowy: prąd 12,5 µA prawdopodobnie popłynie, ale nic nie jest gwarantowane.", 2.0)
k.tekst(18, 45.2, "Wycofuję to rozwiązanie.", 2.0, bold=True)

k.tekst(18, 51, "Twoja poprawka — Q3 low-side na katodzie TL431 — też nie przechodzi, z gorszym skutkiem:", 2.0)
k.tekst(18, 54.4, "przy wyłączonym TL431 dzielnik nie ma masy, więc węzeł NIE schodzi do 0 V. Przy R_feed 680 Ω:", 2.0)
k.tekst(22, 58.2, "I = 5 V / (0,68 kΩ + 1 kΩ + 1 kΩ) = 1,87 mA  →  węzeł = 5 − 2 × 1,87 = 1,26 V, nie 0 V", 2.1, bold=True)
k.tekst(22, 61.6, "→  1,26 V / 30 Ω = 42,0 mA: przy EN = LOW laser świeci pełnym prądem. Odpada.", 2.1, bold=True)
k.tekst(18, 67.6, "Czyli „wyłączony” dawałby pełne wysterowanie — dokładnie to, czego chcemy uniknąć.", 2.0)

k.tekst(14, 75, "2. Rozwiązanie: Q3 przy masie wysterowuje Q4 (P-MOSFET) na zasilaniu odniesienia", 3.0, bold=True)
k.tekst(18, 81, "Q3 zostaje przy masie: Vgs = 3,3 V, Rds(on) gwarantowany przez producenta. Kluczem jest Q4.", 2.0)
k.tekst(18, 84.4, "AO3401A: 60 mΩ max gwarantowane dla Vgs −4,5 V (AOSMD Rev.6.1). U nas Vgs = −5 V, czyli", 2.0)
k.tekst(18, 87.8, "między 60 mΩ (−4,5 V) i 50 mΩ (−10 V) — liczę 60 mΩ jako granicę górną, nie lepszy punkt.", 2.0)
k.tekst(18, 91.2, "Q4: źródło → +5 V, bramka → 100 kΩ → +5 V (domyślnie zamknięty), dren → R_feed → sieć.", 2.0)

# ---- rysunek: GPIO19 -> R15 -> Q3 -> bramka Q4
k.tekst(14, 111.0, "X1.25 (GPIO19)", 2.0, bold=True)
k.linia([(31.5, 112.4), (38, 112.4)])
k.rezystor(38, 112.4)
k.tekst(36.8, 108.0, "R15  100 Ω", 1.9, bold=True)
k.linia([(42.2, 112.4), (52, 112.4)])
k.kropka(46, 112.4, 0.4)
k.linia([(46, 112.4), (46, 115.6)])
k.prost(44.9, 115.6, 2.2, 4.2)
k.linia([(46, 119.8), (46, 122.6)])
k.gnd(46, 122.6)
k.tekst(47.8, 117.4, "R16  100 kΩ   (pull-down przy resecie)", 1.7)

k.linia([(52, 109.6), (52, 115.2)], w=0.5)
k.linia([(53.8, 108.8), (58.0, 108.8)], w=0.5)
k.linia([(53.8, 116.0), (58.0, 116.0)], w=0.5)
k.linia([(53.8, 108.8), (53.8, 116.0)], w=0.6)
k.linia([(57, 108.8), (57, 105.0), (76, 105.0)])
k.linia([(57, 116.0), (57, 119.4)])
k.gnd(57, 119.4)
k.tekst(59.4, 110.4, "Q3  2N7002", 2.0, bold=True)
k.tekst(59.4, 113.8, "(Vgs 3,3 V — pełne wysterowanie)", 1.7)

k.prost(76, 99, 26, 10)
k.tekst(77.4, 100.8, "Q4  AO3401", 2.0, bold=True)
k.tekst(77.4, 104.0, "(P-MOSFET)", 1.6)
k.tekst(77.4, 107.0, "źródło → +5 V, dren → R_feed", 1.5)
k.kropka(70, 105, 0.4)
k.linia([(70, 105), (70, 102.6)])
k.prost(68.9, 98.4, 2.2, 4.2)
k.linia([(70, 98.4), (70, 95.6)])
k.tekst(71.2, 96.6, "+5 V", 1.6, bold=True)
k.tekst(71.2, 101.2, "100 kΩ", 1.6)
k.linia([(102, 104), (108, 104), (108, 110)])
k.tekst(109.4, 108.6, "→ R_feed 680 Ω → sieć odniesienia (str. 4)", 1.7)

k.tekst(14, 130, "3. Stany", 3.0, bold=True)
k.tabela(14, 136, 180, [34, 36, 62, 48],
         [["GPIO19", "Q3", "Q4 / sieć odniesienia", "Laser"],
          ["HIGH (komenda)", "otwarty", "Q4 otwarty → 1,2475 V", "świeci 41,7 mA"],
          ["LOW", "zamknięty", "Q4 zamknięty → 0 V", "wyłączony"],
          ["Z (reset, rozruch)", "zamknięty (R16)", "Q4 zamknięty → 0 V", "wyłączony"]])

k.tekst(14, 162, "4. Wariant 1 (LM317) — ten sam klucz high-side na +5 V", 3.0, bold=True)
k.tekst(18, 168, "LM317 nie ma wyprowadzenia EN, więc Q3 + Q4 siedzą między +5 V a IN LM317.", 2.0)
k.tekst(18, 171.4, "Q4: źródło → +5 V, bramka → 100 kΩ → +5 V, dren → IN LM317; dren Q3 ściąga bramkę do masy.", 2.0)
k.tekst(18, 174.8, "Spadek na Q4 to 60 mΩ × 41,7 mA = 2,5 mV, ale to dodatkowy element w torze, który i tak", 2.0)
k.tekst(18, 178.2, "jest poza zalecanymi warunkami pracy LM317 (str. 3).", 2.0)

k.tekst(14, 186, "5. Co to zmienia w netliście i BOM", 3.0, bold=True)
k.tekst(18, 192, "• Q3 zajmuje miejsce i footprint dotychczasowego Q1 (bez nowego pola), R15 i R16 bez zmian,", 2.0)
k.tekst(18, 195.4, "• zmienia się sieć drenu: dziś Q1.3 → X6.1 (LASER_DRV), po zmianie Q1.3 → bramka Q4,", 2.0)
k.tekst(18, 198.8, "• nowe: Q4 AO3401A + 100 kΩ (pull-up bramki) + R_feed 680 Ω w wariancie 2,", 2.0)
k.tekst(18, 202.2, "• X6.1 przestaje być wejściem EN, a staje się wyjściem prądu lasera — X6 2 → 4 piny,", 2.0)
k.tekst(18, 205.6, "• wariant 3 (moduł): bez zmian — EN obsługuje Q1 dokładnie jak dotąd (przypadek 3b).", 2.0)
dodaj(k)

# ================================================== 3. WARIANT 1: LM317
k = Karta()
k.tekst(14, 11, "Wariant 1 — LM317 (ODRZUCONY 14.12: poza warunkami pracy)", 4.0, bold=True)
k.tekst(14, 18, "I = 1,25 V / R_set. Dla R = 30 Ω → 41,7 mA. Dokładnie ten punkt pracy jest w dokumentacji.", 2.0)
k.tekst(14, 21.6, "Klucz włączający: LM317 nie ma EN — potrzebny P-MOSFET w torze +5 V (patrz str. 2, pkt 2).", 2.0, bold=True)

# rysunek
k.tekst(14, 25.2, "K1 pracuje w POWROCIE (X6.2 → K1.1 → K1.3 → GND), nie w zasilaniu.", 1.8, bold=True)
k.tekst(14, 30, "+5 V  (VCC5 → Q4)", 2.0, bold=True)
k.linia([(34, 33), (44, 33)])
k.prost(44, 28, 24, 10)
k.tekst(45.6, 30.2, "LM317L", 2.2, bold=True)
k.tekst(45.6, 33.8, "IN", 1.9)
k.tekst(61.4, 33.8, "OUT", 1.9)
k.linia([(66, 33), (74, 33)])
k.rezystor(74, 33)
k.tekst(74.2, 28.6, "R_set 30 Ω", 2.0, bold=True)
k.tekst(74.2, 36.0, "(2 × 15 Ω)", 1.7)
k.linia([(78.2, 33), (86, 33)])
k.kropka(86, 33, 0.4)
k.linia([(86, 33), (86, 40)])
# laser
k.prost(78, 40, 16, 8)
k.tekst(79.4, 41.8, "laser", 2.0, bold=True)
k.tekst(79.4, 45.2, "LCU982561A", 1.7)
k.linia([(86, 48), (86, 54)])
k.gnd(86, 54)
k.tekst(95.6, 41.6, "anoda (góra) → ADJ", 1.7)
k.tekst(95.6, 45.0, "katoda (dół) → GND", 1.7)

k.tekst(14, 62, "Obliczenia", 3.0, bold=True)
k.tabela(14, 68, 180, [52, 40, 88],
         [["Wielkość", "Wartość", "Uwaga"],
          ["Prąd lasera", "41,7 mA", "1,25 V / 30 Ω; poniżej Iop typ. 44 mA — dobrze"],
          ["Moc w R_set", "52 mW", "2 × 15 Ω 0805 0,25 W wystarczy (PR02 2 W to przesada)"],
          ["Napięcie na laserze", "1,49 V (typ.)", "krzywa Vf(I), nota str. 3 przy 41,7 mA; ekstrapolacja 1,8–2,3 V wycofana"],
          ["Napięcie na R_set", "1,25 V", "odniesienie LM317"],
          ["Napięcie na OUT", "2,74 V", "= ADJ 1,49 V + 1,25 V; ADJ to napięcie na laserze"],
          ["Zapas do 5 V", "2,26 V", "wymagane V_I − V_O MIN 2,5 V → brakuje 0,24 V (TI LM317L Rev.G)"],
          ["Moc w LM317", "94 mW", "2,26 V × 41,7 mA — bez radiatora, TO-92 / SOT-223 wystarczy"]])

k.tekst(14, 112, "Ryzyko tego wariantu", 3.0, bold=True)
k.tekst(14, 118, "Nie „na granicy”: TI LM317L Rev.G podaje w zalecanych warunkach pracy V_I − V_O MIN 2,5 V", 2.0)
k.tekst(14, 121.4, "(dropout typ 2000 mV). Nasz zapas to 2,26 V — 0,24 V PONIŻEJ wymagania, nie 1,05 V; przy Vf 2,0 V jest 1,75 V.", 2.0)
k.tekst(18, 127, "a) zasilać laser z 6–9 V (osobne wejście albo przetwornica) — wtedy LM317 pracuje wg noty;", 2.0)
k.tekst(18, 130.4, "b) wariant 2: nadmiar nie znika — odkłada go Q2 (Vds 2,26 V, 94 mW); to spadek roboczy, nie dropout.", 2.0)

k.tekst(14, 138, "Co by doszło do płytki i BOM", 3.0, bold=True)
k.tekst(18, 144, "LM317L (SOT-223 lub TO-92), R_set 2 × 15 Ω 0805, C 100 nF na IN i 1 µF na ADJ,", 2.0)
k.tekst(18, 147.4, "dioda 1N4148 ANTYRÓWNOLEGLE do lasera: anoda do GND, katoda do węzła ADJ.", 2.0)
k.tekst(18, 150.8, "(Wersja „katodą do +5 V” jest zawsze zaporowa i niczego nie chroni.)", 1.9)
k.tekst(18, 156.6, "Złącze X6 trzeba rozszerzyć z 2 na 3–4 piny (zasilanie, powrót, monitor PD) — zmiana obudowy", 2.0)
k.tekst(18, 160.0, "mechanicznej złącza, nie tylko miedzi.", 2.0)
k.tekst(18, 164.2, "386 mW w PLAN_BUDOWY odpowiada ok. 12 V zasilania (przy 5 V jest 94 mW). VCC5 nie da się", 2.0)
k.tekst(18, 167.6, "podnieść — cewka K1 jest na 5 V, ADS1115 na 5 V. 6–9 V dla lasera MUSI być osobnym wejściem", 2.0)
k.tekst(18, 171.0, "→ nowe złącze i nowa płytka, nie zmiana „przy okazji”.", 2.0)
dodaj(k)

# ============================================ 4. WARIANT 2: SCHEMAT I LICZBY
k = Karta()
k.tekst(14, 11, "Wariant 2 — wzmacniacz + MOSFET: schemat i liczby", 4.0, bold=True)
k.tekst(14, 18, "Q4 (AO3401) zasila sieć odniesienia; Q3 z GPIO19 nim steruje. Pętla trzyma 41,7 mA na R_sense.", 2.0)
k.tekst(14, 21.4, "Liczby ze źródłem — zestawienie na str. 9. Interlock K1 pracuje w POWROCIE (X6.2 → K1), nie w zasilaniu.", 2.0, bold=True)

# ---- +5 V, laser, Q2, R_sense
k.tekst(14, 28.2, "+5 V  (VCC5 → Q4)", 2.0, bold=True)
k.linia([(44, 32), (96, 32)])
k.linia([(70, 32), (70, 34)])
k.prost(62, 34, 16, 8)
k.tekst(63.4, 35.8, "laser", 2.0, bold=True)
k.tekst(63.4, 39.0, "LCU982561A", 1.6)
k.tekst(80.0, 35.6, "anoda LD = wspólny pin", 1.5)
k.linia([(70, 42), (70, 44)])

# Q2 (dren góra, źródło dół, bramka z lewej)
k.tekst(74.0, 44.8, "Q2  2N7002", 2.0, bold=True)
k.linia([(67.4, 45), (72.6, 45)], w=0.5)
k.linia([(67.4, 53), (72.6, 53)], w=0.5)
k.linia([(68.6, 45), (68.6, 53)], w=0.6)
k.linia([(66.4, 47), (66.4, 51)], w=0.5)
k.linia([(70, 45), (70, 44)])
k.linia([(70, 53), (70, 56)])

# R_sense w dół do masy + WĘZEŁ POMIAROWY nad rezystorem
k.kropka(70, 56, 0.4)
k.tekst(71.8, 54.6, "węzeł pomiarowy (góra R_sense)", 1.5)
k.linia([(70, 56), (70, 58)])
k.prost(68.9, 58, 2.2, 4.2)
k.linia([(70, 62.2), (70, 65)])
k.gnd(70, 65)
k.tekst(71.8, 58.8, "R_sense  30 Ω", 2.0, bold=True)
k.tekst(71.8, 62.0, "(2 × 15 Ω)", 1.6)

# ---- U4A
k.prost(34, 44, 16, 10)
k.tekst(35.4, 45.6, "U4A", 2.0, bold=True)
k.tekst(35.4, 48.6, "LMC6482", 1.6)
k.tekst(35.4, 45.6, "−", 2.2)
k.tekst(42.4, 52.0, "+", 2.2)
k.linia([(50, 49), (54, 49)])
k.rezystor(54, 49)
k.tekst(54.0, 44.6, "100 Ω", 1.7)
k.linia([(58.2, 49), (64, 49), (64, 48), (66.4, 48)])

# sprzężenie zwrotne: węzeł pomiarowy -> wejście „−”
k.linia([(70, 56), (24, 56)])
k.linia([(24, 56), (24, 46.5), (34, 46.5)])

# ---- sieć odniesienia (dół-lewo)
k.tekst(14, 57.8, "+5 V (dren Q4)", 1.7, bold=True)
k.linia([(14, 63), (24, 63)])
k.rezystor(24, 63)
k.tekst(28.8, 58.4, "R_feed 680 Ω", 1.7)
k.linia([(28.2, 63), (34, 63)])
k.kropka(34, 63, 0.4)
k.linia([(34, 63), (34, 66)])
k.prost(26, 66, 16, 8)
k.tekst(27.4, 67.8, "TL431", 2.0, bold=True)
k.tekst(27.4, 71.0, "2,495 V", 1.6)
k.linia([(34, 74), (34, 77)])
k.gnd(34, 77)

k.linia([(34, 63), (44, 63)])
k.rezystor(44, 63)
k.tekst(44.0, 58.8, "1 kΩ", 1.7)
k.linia([(48.2, 63), (52, 63)])
k.kropka(52, 63, 0.4)
k.tekst(57.8, 58.8, "1,2475 V", 1.7, bold=True)
k.linia([(52, 63), (52, 66)])
k.prost(50.9, 66, 2.2, 4.2)
k.linia([(52, 70.2), (52, 73)])
k.gnd(52, 73)
k.tekst(53.8, 67.6, "1 kΩ", 1.7)
# węzeł 1,2475 V -> wejście „+” (skrzyżowanie z linią sprzężenia bez kropki = brak połączenia)
k.linia([(52, 63), (56, 63), (56, 58), (44, 58), (44, 54)])

k.tekst(14, 84, "Liczby (z zaznaczonym źródłem)", 3.0, bold=True)
k.tabela(14, 90, 180, [46, 38, 96],
         [["Wielkość", "Wartość", "Skąd"],
          ["Prąd lasera", "41,7 mA", "1,25 V / 30 Ω — rachunek (1,251 V)"],
          ["Spadek na R_sense", "1,251 V", "41,7 mA × 30 Ω; porównywane z 1,2475 V → różnica 3,5 mV"],
          ["Ika TL431", "2,44 mA", "R_feed 680 Ω; Imin 1 mA max → zapas +144 % (TI SLVS543S)"],
          ["Węzeł odniesienia", "1,2475 V", "2,495 V × 1 kΩ/(1 kΩ+1 kΩ) — dzielnik bez obciążenia"],
          ["Vds Q2 przy 41,7 mA", "2,26 V", "Kirchhoff: 5 − Vf 1,49 − 1,2475; pętla wytraca nadmiar na Q2"],
          ["Spadek na Q4", "≤ 3,5 mV", "85 mΩ max (125 °C) × 41,7 mA; AO3401A, AOSMD Rev.6.1 — 60 mΩ tylko w 25 °C"],
          ["Moc w Q2", "94 mW", "2,26 V × 41,7 mA — SOT-23 (~350 mW) OK"]])
k.tekst(14, 132, "Nadmiar napięcia nie znika — pętla prądowa odkłada go na Q2. Q2 NIE pracuje w nasyceniu:", 2.0)
k.tekst(14, 135.4, "0,221 V (5,3 Ω × 41,7 mA) to wartość przy pełnym otwarciu, czyli przypadek awarii, nie punkt pracy.", 2.0)
k.tekst(14, 138.8, "Przy Vf 2,0 V zostaje 1,75 V; przy 1,49 V (krzywa, nota str. 3) — 2,26 V. Poprawka z audytu v11.", 2.0)

k.tekst(14, 143, "Czego wariant 2 wymaga od płytki", 3.0, bold=True)
k.tekst(18, 149, "• U4 = TRZECI układ LMC6482AIN/NOPB (U4A = pętla; U4B nieużywany, wejścia do GND) — U1 i U2", 2.0)
k.tekst(18, 152.4, "  zajęte wszystkie 4 kanały TIA. Koszt: ~17 zł (TME), ~30 mm² płytki, 6 ścieżek,", 2.0)
k.tekst(18, 155.8, "• Q4 AO3401A + 100 kΩ (pull-up) + R_feed 680 Ω + TL431BIDBZR + 2 × 1 kΩ + 100 nF,", 2.0)
k.tekst(18, 159.2, "• R_sense 30 Ω (2 × 15 Ω) i Q2 2N7002 — ten sam typ, co w BOM; bramka przez 100 Ω,", 2.0)
k.tekst(18, 162.6, "• wejście „−” U4 to tor czuły (3,5 mV różnicy na 41,7 mA) — krótko i z ekranem masy,", 2.0)
k.tekst(18, 166.0, "• stabilność pętli liczyć na GBW min 1,0 MHz (nie 1,5 MHz typ.) z Ciss bramki Q2.", 2.0)
dodaj(k)

# ============================================ 5. UDAR PRZY ZAMYKANIU KLAPKI
k = Karta()
k.tekst(14, 11, "Udar przy zamykaniu klapki — 85–100 mA, nie jedna liczba", 4.0, bold=True)
k.tekst(14, 18, "W v4 tego tematu nie było wcale. Teraz jest — i od razu z poprawką: stosunek „6,8 × Po max”", 2.0)
k.tekst(14, 21.4, "był błędny (moc elektryczna dzielona przez moc optyczną). Poniżej wersja policzona poprawnie.", 2.0)

k.tekst(14, 29, "1. Skąd bierze się udar", 3.0, bold=True)
k.tekst(18, 35, "Przy otwartej klapce pętla nie ma sprzężenia (K1 rozwarty, prądu nie ma), więc U4 nasyca się", 2.0)
k.tekst(18, 38.4, "i podaje na bramkę Q2 pełne 5 V — Q2 całkowicie otwarty. W chwili zamknięcia klapki styk K1", 2.0)
k.tekst(18, 41.8, "zwiera obwód i pełne 5 V idzie przez Q2 i R_sense na laser, ZANIM pętla zdąży zareagować.", 2.0)
k.tekst(18, 45.2, "To nie jest awaria — to każde normalne zamknięcie klapki.", 2.0, bold=True)

k.tekst(14, 53, "2. Prąd udaru: 85–100 mA, bo Vf MIN nie istnieje w nocie", 3.0, bold=True)
k.tekst(18, 59, "W pętli: Rds Q2 (5,3 Ω max, Nexperia Rev.06 @ Vgs 4,5 V) + R_sense 30 Ω = 35,3 Ω.", 2.0)
k.tekst(18, 62.4, "Nota podaje Vr i Vop, ale w wierszu „Min” jest kreska — Vf minimalnego nie ma, więc jedna", 2.0)
k.tekst(18, 65.8, "liczba jest niemożliwa. Kierunek: Vf max daje NAJNIŻSZY prąd — 85 mA to dolna granica.", 2.0, bold=True)
k.tabela(14, 71, 180, [62, 30, 88],
         [["Założenie", "Prąd udaru", "Do Iop max (55 mA)"],
          ["Vf = 2,0 V (nota, gwarantowane MAX)", "85,0 mA", "1,55 ×"],
          ["Vf ≈ 1,55 V (krzywa, typowa)", "97,7 mA", "1,78 ×"],
          ["Vf ≈ 1,45 V (krzywa, typowa)", "100,6 mA", "1,83 ×"]])
k.tekst(14, 92, "(5 − 2,0)/35,3 = 85,0 mA; (5 − 1,55)/35,3 = 97,7 mA; (5 − 1,45)/35,3 = 100,6 mA.", 2.0)
k.tekst(14, 95.4, "Do dokumentu wchodzi ZAKRES: 85–100 mA = 1,55–1,83 × Iop max.", 2.0, bold=True)
k.tekst(18, 100.4, "Zastrzeżenie (moje): Vf rośnie z prądem, więc przy 100 mA jest wyższy niż 1,45 V. Podstawiając", 1.9)
k.tekst(18, 103.8, "nawet 2,2 V dostajemy (5 − 2,2)/35,3 = 79 mA — czyli zakres 85–100 mA jest zachowawczy.", 1.9)
k.tekst(18, 107.2, "Dla zabezpieczenia to dobrze: liczba jest górnym oszacowaniem, nie dolnym.", 1.9)

k.tekst(14, 115, "3. Z czym to porównać — poprawnie", 3.0, bold=True)
k.tekst(18, 121, "Prąd: 1,55–1,83 × Iop max (55 mA, nota). To jest twarde porównanie — prąd z prądem.", 2.0, bold=True)
k.tekst(18, 124.4, "55 mA to Iop max przy Po = 25 mW, NIE absolute maximum: w Absolute Maximum Ratings nota nie ma", 2.0)
k.tekst(18, 127.8, "prądu (tylko Po 25 mW, Vr 2 V, temperatury). Uszkodzenie wynika z Po > 25 mW → COD, nie z prądu.", 2.0)
k.tekst(18, 131.2, "Moc elektryczna w diodzie (85 mA × 2,0 V = 170 mW) to nie to samo, co Po max = 25 mW — nie dzielę ich.", 2.0)
k.tekst(18, 134.6, "Emisja: η z noty, str. 2 (0,5 min / 0,8 typ mW/mA); model Po = (I − Ith) × η, dwie granice:", 2.0, bold=True)
k.tekst(18, 138, "85 mA → 32,5–58,4 mW (1,3–2,3×); 101 mA → 40,5–71,2 mW (1,6–2,8×) → zakres 1,3–2,8 × Po max.", 2.0)

k.tekst(14, 143.5, "4. Poprawka — bez nowych elementów", 3.0, bold=True)
k.tekst(18, 147, "Warunek pracy: EN (GPIO19) podawane DOPIERO po potwierdzeniu zamknięcia K1.", 2.1, bold=True)
k.tekst(18, 150.4, "Firmware czyta LID_SW (X1.23); po zamknięciu klapki czeka ≥ 15 ms (K1: Operation 10 ms max,", 2.0)
k.tekst(18, 153.8, "Songle) i dopiero wtedy ustawia GPIO19 = HIGH. Zero nowych elementów, płytka bez zmian.", 2.0)
k.tekst(18, 157.2, "Alternatywa sprzętowa (niezależna od firmware): 100 nF bramka Q2 – GND i/lub 100 kΩ bramka Q2 –", 2.0)
k.tekst(18, 160.6, "GND — wydłuża załączanie, kosztuje 2 elementy, ale to zmiana płytki. Nie proponuję teraz.", 2.0)

k.tekst(14, 168.5, "5. Wariant 1 tego problemu nie ma", 3.0, bold=True)
k.tekst(18, 174, "LM317 w trybie źródła prądowego od pierwszego momentu ogranicza prąd do 1,25 V / 30 Ω = 41,7 mA.", 2.0)
k.tekst(18, 177.4, "Udar w zasadzie nie występuje (o ile LM317 pracuje w zalecanych warunkach — patrz str. 3).", 2.0)
k.tekst(18, 180.8, "To jedyny argument, który wariant 1 ma po swojej stronie — i dlatego go zapisuję.", 2.0, bold=True)
k.tekst(18, 186.5, "Czas: U4A wychodzi z nasycenia i z ograniczenia prądowego wyjścia (5 V / 100 Ω = 50 mA, LMC6482 daje", 2.0)
k.tekst(18, 189.9, "~20–30 mA typ.) — rząd µs–dziesiątków µs. Termicznie nieistotne. Przypadek obliczeniowy: str. 11.", 2.0, bold=True)
dodaj(k)

# ============================================ 6. WARIANT 2: PD, ADC, DIODA
k = Karta()
k.tekst(14, 11, "Wariant 2 — monitor PD, ADC i dioda zabezpieczająca", 4.0, bold=True)
k.tekst(14, 18, "Pinout: wspólny pin (3) = anoda LD = katoda PD — odczyt symboli z noty, str. 1 (1800 dpi) + karta TME „LDA = PDK”.", 2.0)
k.tekst(14, 21.4, "Wyprowadzenia: 1 = anoda PD, 2 = katoda LD, 3 = wspólny (anoda LD = katoda PD). Katoda PD jest na +5 V.", 2.0, bold=True)

k.tekst(14, 32, "+5 V  (wspólny pin: anoda LD = katoda PD)", 2.0, bold=True)
k.linia([(14, 35), (92, 35)])

# laser — anoda na +5 V, katoda do Q2
k.linia([(38, 35), (38, 38)])
k.prost(30, 38, 16, 8)
k.tekst(31.4, 39.8, "laser", 2.0, bold=True)
k.tekst(31.4, 43.0, "LCU982561A", 1.6)
k.linia([(38, 46), (38, 50)])
k.tekst(39.4, 47.0, "katoda LD → dren Q2", 1.6)

# PD — katoda = wspólny pin na +5 V, anoda przez 10 kΩ do GND
k.linia([(68, 35), (68, 38)])
k.prost(60, 38, 16, 8)
k.tekst(61.4, 39.8, "PD (w laserze)", 2.0, bold=True)
k.tekst(61.4, 43.0, "0,10 mA @ 25 mW", 1.5)
k.linia([(68, 46), (68, 48.4)])
k.kropka(68, 48.4, 0.4)
k.linia([(68, 48.4), (68, 50)])
k.prost(66.9, 50, 2.2, 4.2)
k.linia([(68, 54.2), (68, 55.6)])
k.gnd(68, 55.6)
k.tekst(70.0, 51.6, "10 kΩ", 1.7)
k.tekst(78.0, 45.0, "anoda PD: 1,0 V → TP1 (bez bufora — decyzja 14.12)", 1.7, bold=True)
k.tekst(14, 64, "Fotodioda pracuje zaporowo: katoda 5 V, anoda 1,0 V → 4,0 V zaporowo. 0,10 mA × 10 kΩ = 1,0 V.", 2.0)
k.tekst(14, 67.4, "W wariancie 1 wspólny pin siedzi na ADJ (= napięcie na laserze 1,8–2,3 V, NIE na OUT): katoda PD", 2.0)
k.tekst(14, 70.8, "1,8–2,3 V, anoda 1,0 V → zaporowo 0,8–1,3 V. Działa; punkt pracy PD przeliczyć osobno.", 2.0)
k.tekst(14, 74.2, "Vr 2 V z noty dotyczy LASERA, nie fotodiody (u porównywalnego Thorlabs L980P010: LD 2 V, PD 30 V).", 2.0)
k.tekst(14, 77.6, "Kontrola przed montażem: omomierzem anoda LD ↔ katoda PD ≈ 0 Ω w jedną stronę, złącze w drugą.", 2.0)


k.tekst(14, 86, "Monitor PD a ADC — „wolnego wejścia” nie ma", 3.0, bold=True)
k.tekst(18, 92, "ADS1115 ma 4 kanały i wszystkie są zajęte: AIN1 = U3.7, AIN2 = U3.8, AIN3 = U3.9, AIN4 = U3.10.", 2.0)
k.tekst(18, 95.4, "Opcje: (a) TP1 i multimetr przy uruchomieniu, (b) zrezygnować z kanału TIA, (c) multiplekser", 2.0)
k.tekst(18, 98.8, "przed ADS1115, (d) osobny ADC na I²C. Przełączanie „tylko gdy laser zgaszony” też wymaga (b)", 2.0)
k.tekst(18, 102.2, "albo (c) — ADS1115 nie ma dodatkowego wejścia. Decyzja projektowa, nie detal.", 2.0, bold=True)

k.tekst(14, 110, "Złącze X6 (wariant 2)", 3.0, bold=True)
k.tabela(14, 116, 180, [16, 44, 120],
         [["Pin", "Nazwa", "Co to jest"],
          ["1", "LASER_AN", "anoda LD = katoda PD (wspólny pin, +5 V przez Q4)"],
          ["2", "LASER_K", "katoda LD → dren Q2 (powrót przez K1 do GND)"],
          ["3", "PD_AN", "anoda PD → 10 kΩ → GND, węzeł 1,0 V → TP1"],
          ["4", "GND", "masa pomiarowa PD"]])

k.tekst(14, 143, "Dioda zabezpieczająca", 3.0, bold=True)
k.tekst(18, 149, "1N4148 ANTYRÓWNOLEGLE do lasera: anoda do katody LD (dół), katoda do wspólnego pinu (góra).", 2.0)
k.tekst(18, 152.4, "Wersja „katodą do +5 V” jest przy normalnej pracy zawsze zaporowa — niczego nie chroni.", 2.0)
dodaj(k)

# ==================================== 4. WARIANT 3: MODUŁ ZEWNĘTRZNY + Q1
k = Karta()
k.tekst(14, 11, "Wariant 3 — gotowy moduł zewnętrzny: co zrobić z Q1", 4.0, bold=True)
k.tekst(14, 18, "Zależy od polaryzacji wejścia EN w sterowniku. To nie jest szczegół — od tego zależy, czy laser w ogóle świeci.", 2.0)

k.tabela(14, 28, 180, [48, 56, 76],
         [["Przypadek", "Stan na płytce", "Skutek"],
          ["3a. EN aktywne WYSOKIM", "nie da się usunięciem Q1", "trzeba przełożyć sieć — niżej"],
          ["3b. EN aktywne NISKIM", "Q1 zostaje, jak jest", "poprawnie: GPIO19 = HIGH → X6.1 do masy"],
          ["3c. nie wiadomo / różne", "zwora 3-pad: „prosto” / „przez Q1”", "jedna płytka obsłuży oba; koszt: 1 zwora, 2 miedzie"]])

k.tekst(14, 48, "3a — jak to naprawdę musi wyglądać", 3.0, bold=True)
k.tekst(14, 54, "Dziś w netliście: LASER_EN = X1.25 + R15.1 (to jest prąd BRAMKI), a X6.1 wisi na Q1.3.", 2.0)
k.tekst(14, 57.4, "Usunięcie Q1 nie podaje więc nic na X6.1 — zostaje gołe pole. Poprawnie:", 2.0)
k.tekst(18, 63, "X1.25 (GPIO19) → R15 100 Ω → X6.1,   oraz   R16 100 kΩ z X6.1 do GND (pull-down,", 2.1, bold=True)
k.tekst(18, 66.4, "żeby przy resecie EN był niski),   Q1 usunięty.", 2.1, bold=True)
k.tekst(18, 70.6, "To jest NOWA NETLISTA i nowy reroute dwóch odcinków — nie zwora i nie „mała zmiana”.", 2.0)

k.tekst(14, 78, "Uwaga o prądzie przy pull-upie", 3.0, bold=True)
k.tekst(14, 84, "Jeśli wejście EN modułu ma pull-up 1 kΩ do 5 V, to przy otwartym Q1 płynie 5 mA", 2.0)
k.tekst(14, 87.4, "przez dren do masy. 2N7002 to wytrzyma, ale 5 mA × 8 kanałów to nie jest „za darmo”.", 2.0)
k.tekst(14, 90.8, "Przy pull-upie 10 kΩ — 0,5 mA, bez znaczenia. Trzeba znać wartość z noty modułu.", 2.0)

k.tekst(14, 98, "Czego wymagam od Ciebie, żeby skończyć temat", 3.0, bold=True)
k.tabela(14, 104, 180, [14, 166],
         [["#", "Pytanie"],
          ["1", "Sterownik: gotowy moduł (jaki dokładnie, link/nota) czy budowany na płytce?"],
          ["2", "Jeśli moduł: wejście EN aktywne wysokim czy niskim? Jaki pull-up na wejściu?"],
          ["3", "Jeśli na płytce: wariant 1 (LM317, zgodny z PLAN_BUDOWY, ale cienki zapas) czy 2 (wzmacniacz + MOSFET)?"],
          ["4", "Zasilanie lasera: tylko 5 V z płytki, czy osobne 6–9 V?"],
          ["5", "Monitor PD: (a) jak jest wyprowadzony — 3 czy 4 końcówki, wspólna katoda? (b) na TP1, na ADC czy niepodłączony?"]])

k.tekst(14, 134, "Co się wtedy stanie z płytką", 3.0, bold=True)
k.tabela(14, 140, 180, [30, 150],
         [["Wybór", "Zmiana"],
          ["3a", "nowa netlista: GPIO19 → R15 → X6.1 + R16 pull-down; Q1 out; reroute; DRC"],
          ["3b", "nic — płytka af67f82 zostaje bez zmian"],
          ["3c", "zwora 3-pad przy X6, nowe DRC — mała zmiana"],
          ["1", "LM317 + Q4 + R_set + kondensatory + dioda; X6 2→4 piny; spory reroute"],
          ["2", "TRZECI LMC6482 + TL431B + 2 × 1 kΩ + 100 nF + Q2 + Q4 + 2 × 100 kΩ + R_feed 680 Ω; X6 2→4 piny"]])
k.tekst(14, 176, "Wniosek: każdy wariant poza 3b to nowa rewizja płytki. 3b jest jedynym, który nie rusza projektu.", 2.1, bold=True)
dodaj(k)

# ================================================== 8. DECYZJA (14.12.2026)
k = Karta()
k.tekst(14, 11, "Decyzja z 14.12.2026: wariant 2", 4.0, bold=True)
k.tekst(14, 18, "Twoje odpowiedzi na pytania 1–5 i to, co z nich wynika dla płytki. Od tego miejsca przestaję", 2.0)
k.tekst(14, 21.4, "opisywać alternatywy, a zaczynam jedną konfigurację.", 2.0)

k.tabela(14, 28, 180, [46, 44, 90],
         [["Pytanie", "Twoja odpowiedź", "Skutek"],
          ["1. Sterownik", "na płytce", "moduły odpadają — nie mają not producenta"],
          ["2. EN modułu", "nie dotyczy", "wariant 3 zamknięty (iC-WK: EOL)"],
          ["3. Wariant", "2 (LMC6482 + MOSFET + TL431B)", "wariant 1 odrzucony — poza warunkami pracy LM317"],
          ["4. Zasilanie lasera", "5 V z płytki", "bez nowego wejścia; nadmiar odkłada Q2 (Vds 2,26 V, 94 mW)"],
          ["5. Monitor PD", "TP1, nie ADC", "4/4 kanały ADS1115 zostają dla TIA"],
          ["X6", "4 piny", "LASER_AN, LASER_K, PD_AN, GND"]])

k.tekst(14, 68, "Konfiguracja, która z tego wychodzi", 3.0, bold=True)
k.tekst(18, 74, "• prąd lasera 41,7 mA: R_sense 30 Ω (2 × 15 Ω), odniesienie 1,2475 V z TL431BIDBZR + 1 kΩ/1 kΩ,", 2.0)
k.tekst(18, 77.4, "• R_feed 680 Ω → Ika 2,44 mA (próg 1 mA max, TI SLVS543S) — NIE zwiększać dzielnika,", 2.0)
k.tekst(18, 80.8, "• wykonawczy Q2 = 2N7002 (bramka przez 100 Ω), klucz Q3 = 2N7002 w miejscu dotychczasowego Q1,", 2.0)
k.tekst(18, 84.2, "• Q4 = AO3401A (klucz high-side na zasilaniu sieci odniesienia; 60 mΩ max @ −4,5 V),", 2.0)
k.tekst(18, 87.6, "• U4 = TRZECI LMC6482AIN/NOPB: U4A pętla, U4B nieużywany (wejścia do GND),", 2.0)
k.tekst(18, 91.0, "• monitor PD → TP1 bez bufora (10 kΩ, 1,0 V; multimetr 10 MΩ obciąża ~0,1 %),", 2.0)
k.tekst(18, 94.4, "• interlock w POWROCIE: X6.2 → K1.1 (COM) → K1.3 (NO) → dren Q2 → R_sense 30 Ω → GND;", 2.0)
k.tekst(18, 97.8, "• U4 zasilany z VCC5 bezwarunkowo (K1 go nie odcina); EN ≥ 15 ms po zamknięciu K1.", 2.0)

k.tekst(14, 106, "Czego już nie robimy", 3.0, bold=True)
k.tekst(18, 112, "• wariant 1 (LM317): odrzucony — przy 5 V zapas 1,45–1,95 V jest poniżej V_I − V_O MIN 2,5 V (TI Rev.G),", 2.0)
k.tekst(18, 115.4, "• wariant 3 (moduł): odrzucony — brak noty producenta, a iC-WK jest wycofywany (EOL),", 2.0)
k.tekst(18, 118.8, "• PD na ADC: odrzucone — 4/4 kanały ADS1115 zajęte przez TIA; ewentualny MUX to osobna decyzja.", 2.0)

k.tekst(14, 126, "Co jeszcze musi być potwierdzone przed Gerberami", 3.0, bold=True)
k.tekst(18, 132, "1. Vop przy 25 mW — zmierzyć na egzemplarzu przy 41,7 mA (nota ma tylko 1,5–2,0 V @ 10 mW).", 2.0)
k.tekst(18, 135.4, "   Do pomiaru punkt pracy zostaje 41,7 mA; Vop 2,0 V (max z noty) przyjęty jako projektowy.", 2.0)
k.tekst(18, 138.8, "2. Pinout: 1 = anoda PD, 2 = katoda LD, 3 = wspólny — potwierdzić omomierzem na egzemplarzu.", 2.0)
k.tekst(18, 141.4, "3. R_feed — bilans zamknięty: R_feed 3,684² × 680 = 9,23 mW + TL431 2,495 × 2,436 = 6,08 mW +", 2.0)
k.tekst(18, 144.6, "   dzielnik 2,495 × 1,2475 = 3,11 mW, suma 18,42 mW = 5 V × 3,684 mA (kontrola z szyny). OK.", 2.0)
k.tekst(18, 149.4, "4. Twoje „tak” na Gerbery. Bez tego nie puszczam produkcji — zgodnie z Twoim „nie daję tak”.", 2.0, bold=True)

k.tekst(14, 154, "Następny krok z mojej strony", 3.0, bold=True)
k.tekst(18, 160, "Schemat wariantu 2 z wartościami i numerami pinów (na bazie tej konfiguracji), potem rewizja płytki", 2.0)
k.tekst(18, 163.4, "af67f82 → nowa wersja 30-pin: Q3 na miejscu Q1, Q4 + R_feed + TL431B + U4 + R_sense w rejonie X6,", 2.0)
k.tekst(18, 166.8, "X6 2 → 4 piny, DRC 0/0, reroute. Gerbery dopiero po Twoim „tak” na ten schemat.", 2.0)
k.tekst(14, 176, "BOM płytki af67f82: design.py ma COMPONENTS = 54, PLACEMENT = 54, NETS = 38, NC_PINS = 15", 2.0)
k.tekst(14, 179.4, "(16 R + 9 C + 9 X + 5 D + 4 S + 3 U + 6 R_LED/R_LID/R_OK/R_BLOKADA + K1 + Q1 = 54). Tej liczby nie zmieniam.", 2.0)
k.tekst(14, 186, "Płytka af67f82 pozostaje nietknięta: md5 2d12ac47b8e2094cfcd63983ffb554cc.", 2.0, bold=True)
dodaj(k)

# ==================================== 8. ZAŁĄCZNIK: SKĄD KAŻDA LICZBA
k = Karta()
k.tekst(14, 11, "Załącznik — źródło każdej liczby", 4.0, bold=True)
k.tekst(14, 18, "Zasada: żadna liczba bez źródła. Poniżej wszystkie, które są w tym dokumencie.", 2.0)
k.tabela(14, 24, 180, [54, 42, 84],
         [["Liczba", "Wartość", "Źródło"],
          ["Ith / Iop lasera", "12/20 mA; 44 typ. / 55 max", "nota LCU982561A Ver.02 (dane użytkownika)"],
          ["Vop lasera", "1,5–2,0 V @ 10 mW", "nota LCU982561A Ver.02"],
          ["Vop @ 25 mW", "1,8–2,3 V", "EKSTRAPOLACJA — nie ma jej w nocie; zmierzyć"],
          ["Monitor PD", "0,10 mA @ 25 mW", "nota LCU982561A Ver.02"],
          ["Pinout PD", "wspólny pin: LDA = PDK", "karta TME (dystrybutor) — potwierdzić omomierzem"],
          ["Rezystor nastawy", "30 Ω → 41,7 mA", "rachunek 1,25 V / 30 Ω = 1,251 V (własny)"],
          ["TL431 Vref / Ika", "2,495 V; 1–100 mA zalecane", "TI SLVS543S (typ. 0,4 / max 1 mA)"],
          ["2N7002 Rds(on)", "3,8 typ. / 5,3 max @ 4,5 V", "Nexperia Rev.06 (2,8/5,0 @ 10 V)"],
          ["2N7002 Rds(on)", "3,2 typ. / 7,5 max @ 5 V", "Diodes DS11303 Rev.40 (13,5 max @ 125 °C)"],
          ["2N7002 Vgs(th)", "1,0–2,5 V", "Nexperia Rev.06"],
          ["AO3401 Rds(on)", "60 mΩ @ −4,5 V; 85 mΩ @ −2,5 V", "AOSMD Rev.6.1"],
          ["LMC6482 GBW", "1,5 typ. / 1,0 MHz MIN", "TI — stabilność liczyć na 1,0 MHz"],
          ["LMC6482 Vos", "0,75 mV max (grade A)", "TI — /30 Ω = 0,06 %, nieistotne"],
          ["LM317L zapas", "V_I − V_O min 2,5 V; dropout 2,0 V typ.", "TI LM317L Rev.G (Recommended Operating)"],
          ["K1 SRD-05VDC", "10 ms / 5 ms; przyciąganie 75 %", "Songle: Operation 10 ms max, Release 5 ms max"],
          ["Po max lasera", "25 mW (moc OPTYCZNA)", "nota LCU982561A Ver.02 — nie porównywać z mocą elektryczną"],
          ["Sprawność (slope) η", "0,5 min / 0,8 typ mW/mA", "nota LCU982561A Ver.02, str. 2 — Slope Efficiency (Po = 6,25–18,75 mW)"],
          ["Po przy udarze", "32,5–71,2 mW = 1,3–2,8 × Po max", "(I − Ith) × η; Ith 12/20 mA, η 0,5/0,8 mW/mA — nota str. 2"],
          ["TL431 gradacja", "B = 0,5 %; A = 1 %; blank = 2 %", "TI SLVS543S, Device Comparison Table"],
          ["TL431 Imin", "0,4 typ. / 1 max mA", "TI SLVS543S — dlatego R_feed = 680 Ω"],
          ["R_feed", "680 Ω → Ika 2,44 mA", "3,68 mA − 1,25 mA; zapas nad Imin +144 %"]])
k.tekst(14, 132, "Wycofane po audycie (były bez pokrycia)", 3.0, bold=True)
k.tekst(18, 138, "• „2N7002 Rds(on) 1,6 Ω @ 5 V” — nie istnieje w żadnej z dwóch not. Udar liczony na 5,3 Ω", 2.0)
k.tekst(18, 141.4, "  daje 87,6 mA (2,1 × Iop), na 13,5 Ω — 71,1 mA; wcześniejsze 97,8 mA było zawyżone.", 2.0)
k.tekst(18, 146, "• „upływ Q3 1 µA × 100 kΩ = 0,1 V = 8 %” — Idss max 1 µA dotyczy Vds = 48 V; u nas Vds ≈ 1,25 V.", 2.0)
k.tekst(18, 149.4, "• „LM317 na granicy dropoutu” — 2,5 V to warunek pracy z noty, nie granica: wariant 1 jest POZA nim.", 2.0)
k.tekst(18, 152.8, "• „sprawność 0,50–0,57 mW/mA” (moja) — to Po/I, inna wielkość; nota podaje η = 0,5 min / 0,8 typ, str. 2.", 2.0)
k.tekst(14, 161, "Czego nadal nie ma w żadnym źródle", 3.0, bold=True)
k.tekst(18, 167, "Vop przy 25 mW (ekstrapolacja z 10 mW) oraz pinout monitora PD (dane dystrybutora).", 2.0, bold=True)
k.tekst(18, 170.4, "Pierwsze mierzy się na egzemplarzu przy 41,7 mA, drugie omomierzem przed projektem płytki.", 2.0)
dodaj(k)

# ============================== 10. DOSTĘPNOŚĆ (TME, 14.12.2026)
k = Karta()
k.tekst(14, 11, "Dostępność i ceny — TME, stan na 14.12.2026 (dane Twoje, nie przeze mnie sprawdzane)", 3.6, bold=True)
k.tekst(14, 18, "Internetu używam tylko tam, gdzie potwierdza notę — ceny i dostępność są Twoje. Zapisuję je,", 2.0)
k.tekst(14, 21.4, "bo zmieniają rekomendację: wariant 2 jest w całości w jednym koszyku.", 2.0)

k.tabela(14, 28, 180, [56, 52, 30, 42],
         [["Element", "Symbol do zamówienia", "Cena netto", "Stan"],
          ["TL431 ±0,5 %", "TL431BIDBZR", "1,36 zł", "733 szt."],
          ["LMC6482 (3. układ)", "LMC6482AIN/NOPB", "≈ 17 zł", "259 szt."],
          ["P-MOSFET Q4", "AO3401A", "1,32 zł", "71 886 szt."],
          ["N-MOSFET Q2/Q3", "2N7002 (onsemi)", "0,93 zł", "750 szt."]])

k.tekst(14, 56, "Uwaga do Q4: AO3401 BEZ litery „A” ma 0 szt. i minimum 3000 — zamawiać AO3401A.", 2.0, bold=True)
k.tekst(14, 59.4, "Reszta BOM (BPW34S, TSHF5410, TSAL6400, SRD-05VDC, SKHHALA010, ADS1115, pasywne) — też w TME.", 2.0)

k.tekst(14, 67, "Sterownik scalony iC-WK", 3.0, bold=True)
k.tekst(18, 73, "W TME nie ma. W Polsce: Semicon Warszawa (iC-WKM M-type, 12 szt., 23,60 zł) i RS (IC-WKL SO8, 16,67 zł).", 2.0)
k.tekst(18, 76.4, "iC-WK jest wycofywany (EOL) — to dodatkowy argument za wariantem 2, niezależny od elektroniki.", 2.0)
k.tekst(18, 79.8, "Zastrzeżenie: pinout WKM jest inny niż WK (1 CI, 2 GND, 3 AGND, 4 MDK, 5 MDA, 6 VCCA, 7 VCC, 8 LDA)", 2.0)
k.tekst(18, 83.2, "i WKM NIE MA wyprowadzenia LDK — zgodnie z Twoją uwagą, bez noty WKM tego nie rekomenduję.", 2.0)

k.tekst(14, 92, "Dwie poprawki do koszyka po audycie v11 (awaria, nie praca normalna)", 3.0, bold=True)
k.tekst(18, 98, "• 2N7002: brać Nexperia (ID 300 mA), NIE onsemi (115 mA) — przy zwarcie Q2 płynie 109,7 mA = 95 % limitu,", 2.0)
k.tekst(18, 101.4, "  czyli bez zapasu. Najtańszy w TME (0,93 zł, onsemi) jest tu złym wyborem. Q3 może być onsemi.", 2.0)
k.tekst(18, 104.8, "• R_sense 2 × 15 Ω: 2512 (0,5 W) jako zapas; w awarii „zwarcie Q2” wychodzi 181 mW na rezystor,", 2.0)
k.tekst(18, 108.2, "  więc 0805 (125 mW) nie wystarcza, a 1206 (250 mW) daje 72 % — wystarcza, ale bez zapasu.", 2.0)

k.tekst(14, 91, "Wniosek zakupowy (jeśli wariant 2)", 3.0, bold=True)
k.tabela(14, 97, 180, [70, 26, 84],
         [["Pozycja", "Szt.", "Uwaga"],
          ["LMC6482AIN/NOPB", "1", "trzeci układ — U4A + U4B"],
          ["TL431BIDBZR", "1", "gradacja B, ±0,5 % — jawnie, nie „TL431”"],
          ["AO3401A", "1", "klucz Q4; bez „A” nie zamawiać"],
          ["2N7002", "1", "Q2 wykonawczy (Q3 = dotychczasowy Q1 z BOM)"],
          ["R_feed 680 Ω", "1", "NIE zwiększać dzielnika 1 kΩ/1 kΩ"]])
dodaj(k)


# ================================================== 11. AUDYT v11
k = Karta()
k.tekst(14, 11, "Audyt v11 — zwarcie lasera, prąd przejściowy i temperatura", 4.0, bold=True)
k.tekst(14, 18, "Piąty przebieg (v12): Ty zamykasz punkt B, ja poprawiam Vf, spadek na Q4 i przypadek awarii.", 2.0)
k.tekst(14, 21.4, "Poniżej tylko to, co zmieniło się w projekcie — bez powtarzania tego, co się zgadza.", 2.0)

k.tekst(14, 29, "1. Punkt pracy, udar i przypadek obliczeniowy — trzy różne rzeczy", 3.0, bold=True)
k.tekst(18, 35, "Punkt pracy: 41,58 mA = 1,2475 V / 30 Ω; Po = (41,58 − 12) × 0,8 = 23,7 mW = 0,95 × 25 mW.", 2.0)
k.tekst(18, 38.4, "η 0,8 i Ith 12 mA to wartości TYP z noty str. 2 (η: 0,5 min / 0,8 typ; Ith: 12 typ / 20 max).", 1.9)
k.tekst(18, 41.8, "Przepięcie przy zamknięciu K1: 99,4 mA = (5 − 1,49) / 35,3 Ω — trwa µs, bo U4A wychodzi z nasycenia", 2.0)
k.tekst(18, 45.2, "i z ograniczenia prądowego wyjścia (~20–30 mA typ.; 5 V / 100 Ω = 50 mA). Die ma stałą ms → termicznie nic.", 2.0)
k.tekst(18, 48.6, "Przypadek obliczeniowy — JEDNA awaria: zwarcie Q2 → 109,7 mA. Zwarcie lasera przy zdrowej pętli daje 41,58 mA.", 2.0, bold=True)

k.tekst(14, 56, "2. Zwarcie Q2 — jedyna awaria, która grzeje rezystory", 3.0, bold=True)
k.tabela(14, 62, 180, [52, 42, 40, 46],
         [["Element", "Obciążenie w awarii", "Limit", "Werdykt"],
          ["R_sense 2 × 15 Ω 0805", "181 mW na szt.", "125 mW", "145 % — przerwany"],
          ["R_sense 2 × 15 Ω 1206", "181 mW na szt.", "250 mW", "72 % — wystarcza"],
          ["R_sense 2 × 15 Ω 2512", "181 mW na szt.", "500 mW", "36 % — zapas (wybrane)"],
          ["ID Q2 — Nexperia", "109,7 mA", "300 mA", "OK"],
          ["ID Q2 — onsemi", "109,7 mA", "115 mA", "95 % — bez zapasu"],
          ["Po lasera w tej awarii", "78 mW = 3,1 × 25 mW", "25 mW", "COD — ginie laser"]])

k.tekst(18, 108.5, "Samouzgadnianie: I = (5 − Vf)/30, Vf = 1,491 + 0,0033 × (I − 44 mA) → I = 109,7 mA, Vf = 1,708 V;", 1.9)
k.tekst(18, 112, "R_sense: I² × 30 Ω = 361 mW razem, 181 mW na rezystor. Twój rachunek sprawdzony — zgadza się.", 1.9)

k.tekst(14, 120, "3. Monitor PD nie jest w pętli — i ten dokument tego nie twierdzi", 3.0, bold=True)
k.tekst(18, 126, "W pętli mierzony jest spadek na R_sense (prąd), nie światło. Na str. 2 tabela wariantów mówi", 2.0)
k.tekst(18, 129.4, "„można domknąć pętlę na monitor PD” — to możliwość, nie stan obecny. Nie ma zdania, które by to", 2.0)
k.tekst(18, 132.8, "twierdziło o konfiguracji, którą wybrałeś. Koszt tego jest policzalny: przy 85 °C Ith 17,2 mA i η 0,778", 2.0)
k.tekst(18, 136.2, "(Twoje odczyty z wykresów noty str. 4) Po = (41,58 − 17,2) × 0,778 = 18,9 mW, czyli −20 % wobec 23,7 mW.", 2.0)
k.tekst(18, 139.6, "Pętla na R_sense tego nie skoryguje; pętla na PD tak. Nadzór wymaga komparatora — ADS1115 ma 4/4 zajęte.", 1.9)

k.tekst(14, 148, "4. Gdzie siedzi K1 i co zasila U4 (Twoje pytanie 8)", 3.0, bold=True)
k.tekst(18, 154, "K1 jest w POWROCIE: X6.2 → K1.1 (COM) → K1.3 (NO) → dren Q2 → R_sense 30 Ω → GND.", 2.0, bold=True)
k.tekst(18, 157.4, "design.py:152 LASER_RET = [X6.2, K1.1]; GND zawiera K1.3 — styk NC (K1.4) nieużywany.", 1.9)
k.tekst(18, 160.8, "U4 zasilany z VCC5 BEZWARUNKOWO — K1 go nie odcina (design.py:111: VCC5 → U1.8, U2.8, K1.2 cewki…).", 1.9)
k.tekst(18, 164.2, "Skutek: przy otwartym K1 pętla nie ma prądu → U4A nasycony → Q2 otwarty. Po zamknięciu K1 prąd", 2.0)
k.tekst(18, 167.6, "skacze do 99,4 mA i w µs spada do 41,58 mA. Kondensator na bramce Q2 tego nie skróci — spowolniłby", 2.0)
k.tekst(18, 171, "pętlę: dodatkowy biegun na bramce zmniejsza zapas fazy. Nie dodaję — powód to zapas fazy, nie GBW.", 2.0, bold=True)

k.tekst(14, 179, "5. Co poprawiłem w tym wydaniu", 3.0, bold=True)
k.tekst(18, 185, "• str. 1 i 3: Vf = 1,49 V z krzywej (nota str. 3) także w wariancie 1 — ekstrapolacja 1,8–2,3 V wycofana.", 2.0)
k.tekst(18, 188.4, "• str. 3: zapas LM317 2,26 V wobec 2,5 V wymaganych — brakuje 0,24 V, nie 1,05 V; odrzucenie zostaje.", 2.0)
k.tekst(18, 191.8, "• str. 4: spadek na Q4 ≤ 3,5 mV (85 mΩ w 125 °C), nie 2,5 mV — 60 mΩ obowiązuje tylko w 25 °C.", 2.0)
k.tekst(18, 195.2, "• str. 5 i 11: czas przepięcia od wyjścia U4A z nasycenia/limitu prądowego, nie od GBW wzmacniacza.", 2.0)
k.tekst(18, 198.6, "• str. 10 i 11: przypadek obliczeniowy = zwarcie Q2 (109,7 mA, 181 mW); 2512 to zapas, 1206 by wystarczył.", 2.0)

k.tekst(14, 207, "6. Do Twojej decyzji (nic nie wpisuję bez Twojego słowa)", 3.0, bold=True)
k.tekst(18, 213, "R_sense 2512 (zapas) i 2N7002 Nexperia w BOM? Nadzór PD — komparator LM393 wg Twojej odpowiedzi 3?", 2.0, bold=True)

k.tekst(14, 223, "Proveniencja: PDF powstaje z nir_tia_pcb/tools/make_driver_proposal.py — plik jest w gicie (134 pliki);", 1.9, bold=True)
k.tekst(14, 226.4, "commit + md5 generatora: reports/WERYFIKACJA_GENERATORA.md; odtworzenie: tools/build_pdf.sh.", 1.9)
dodaj(k)

TMP_IMG = OUT.replace(".pdf", "_obrazy.pdf")
TMP_TXT = OUT.replace(".pdf", "_tekst.pdf")
strony[0].save(TMP_IMG, "PDF", resolution=DPI, save_all=True, append_images=strony[1:])
for i, im in enumerate(strony, 1):
    im.save(OUT.replace(".pdf", "_str%d.png" % i), "PNG")

# ---- warstwa tekstowa (niewidoczna), żeby PDF był przeszukiwalny ----
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from pypdf import PdfReader, PdfWriter

pdfmetrics.registerFont(TTFont("DejaVuSans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
src = PdfReader(TMP_IMG)
w, h = float(src.pages[0].mediabox.width), float(src.pages[0].mediabox.height)
MMPT = 72.0 / 25.4
c = rl_canvas.Canvas(TMP_TXT, pagesize=(w, h))
for karta in teksty_stron:
    c.setFont("DejaVuSans", 6)
    for (x, y, t, sz) in karta:
        if not t:
            continue
        tobj = c.beginText(x * MMPT, h - (y + 0.78 * sz) * MMPT)
        tobj.setTextRenderMode(3)              # 3 = tekst niewidoczny
        tobj.setFont("DejaVuSans", max(1.0, sz * MMPT))
        tobj.textLine(t)
        c.drawText(tobj)
    c.showPage()
c.save()

out = PdfWriter(clone_from=TMP_IMG)
over = PdfReader(TMP_TXT)
for i, page in enumerate(out.pages):
    page.merge_page(over.pages[i])
out.add_metadata({
    "/Title": "Sterownik lasera — propozycja (5 wariantów, wersja po recenzji)",
    "/Subject": "LCU982561A: źródło prądowe 41,7 mA, klucz włączający na GPIO19",
    "/CreationDate": "D:20261210120000+01'00'",
    "/ModDate": "D:20261210120000+01'00'",
})
with open(OUT, "wb") as f:
    out.write(f)
os.remove(TMP_IMG)
os.remove(TMP_TXT)
print("zapisano:", OUT, "stron:", len(strony))
