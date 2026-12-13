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
          ["Vop", "1,5–2,0 V", "spadek na diodzie; resztę napięcia musi wziąć element aktywny"],
          ["Sprawność (slope)", "0,5–0,8 mW/mA", "25 mW wymaga ~41 mA — zgadza się z Iop"],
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
          ["schemat str.1, sek. 4", "„X6 samo nie podaje zasilania laserowi” — prawda, ale to znaczy, że sterownik jest POZA płytką"]])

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
          ["3", "gotowy moduł zewnętrzny", "płytka tylko steruje; trzeba znać polaryzację EN — patrz str. 5"]])
k.tekst(14, 216, "Do dróg 1 i 2 dochodzi klucz włączający na GPIO19 (Q3, str. 2) — bez niego laser świeci od 5 V.", 2.1)
k.tekst(14, 222, "Dopóki nie wiadomo, która droga — nie rysuję płytki i nie robię Gerberów.", 2.2, bold=True)
dodaj(k)

# ============================================ 2. WEJŚCIE WŁĄCZAJĄCE (KLUCZ)
k = Karta()
k.tekst(14, 11, "Wejście włączające (klucz) — czego brakowało w wariantach 1 i 2", 4.0, bold=True)
k.tekst(14, 18, "Warianty 1 i 2 opisywały źródło prądowe, a nie sterownik z wejściem włączającym. Po podaniu", 2.0)
k.tekst(14, 21.4, "5 V laser dostawał 41,7 mA bez żadnej komendy — ten sam zarzut, który sam stawiam dla 3a.", 2.0)
k.tekst(14, 24.8, "Płytka af67f82 celowo trzyma bramkę Q1 na masie (R16), żeby przy resecie ESP32 laser był wyłączony.", 2.0)

k.tekst(14, 33, "1. Q1 nie znika — przenosi się z toru sygnału na tor włączenia", 3.0, bold=True)
k.tekst(18, 39, "Elementy zostają te same: 2N7002 + 100 Ω + 100 kΩ. Zmienia się tylko węzeł drenu.", 2.1)
k.tekst(18, 42.4, "GPIO19 = HIGH → laser może świecić. GPIO19 = LOW albo reset (Z) → laser wyłączony.", 2.1)

# --- wejście + R15 + R16 + Q3
k.tekst(14, 60.0, "X1.25 (GPIO19)", 2.0, bold=True)
k.linia([(31.5, 61.2), (40, 61.2)])
k.rezystor(40, 61.2)
k.tekst(38.6, 56.6, "R15  100 Ω", 1.9, bold=True)
k.linia([(44.2, 61.2), (57, 61.2)])
k.kropka(50, 61.2, 0.4)
k.linia([(50, 61.2), (50, 65.0)])
k.prost(48.9, 65.0, 2.2, 4.2)
k.linia([(50, 69.2), (50, 72.0)])
k.gnd(50, 72.0)
k.tekst(52.4, 67.0, "R16  100 kΩ   (pull-down: przy resecie Q3 zamknięty, laser wyłączony)", 1.7)

k.linia([(57, 58.4), (57, 64.0)], w=0.5)          # bramka
k.linia([(58.8, 57.6), (63.0, 57.6)], w=0.5)      # dren
k.linia([(58.8, 64.8), (63.0, 64.8)], w=0.5)      # źródło
k.linia([(58.8, 57.6), (58.8, 64.8)], w=0.6)      # kanał
k.linia([(62, 57.6), (62, 52.0)])
k.kropka(62, 52.0, 0.5)
k.tekst(63.6, 51.0, "węzeł EN", 1.9, bold=True)
k.linia([(62, 64.8), (62, 68.0)])
k.gnd(62, 68.0)
k.tekst(64.4, 59.4, "Q3  2N7002", 2.0, bold=True)
k.tekst(64.4, 62.8, "(ten sam element i footprint, co dotychczasowy Q1)", 1.7)

k.tekst(14, 80, "2. Gdzie wpiąć węzeł EN", 3.0, bold=True)
k.tekst(18, 86, "Wariant 2 (rekomendacja): Q3 szeregowo w torze odniesienia 1,2475 V", 2.1, bold=True)
k.tekst(18, 89.4, "Świeci tylko wtedy, gdy odniesienie dojdzie do wejścia „+”. Gdy Q3 zamknięty, 100 kΩ", 2.0)
k.tekst(18, 92.8, "ściąga „+” do 0 V → wyjście U4 = 0 → Q2 zamknięty → prąd lasera 0 mA.", 2.0)

# odniesienie 1,2475 V (TL431 2,495 V + dzielnik 1 kΩ/1 kΩ), Q3 szeregowo, pull-down 100 kΩ
k.prost(14, 100, 16, 8)
k.tekst(15.4, 101.8, "TL431", 2.0, bold=True)
k.tekst(15.4, 105.2, "2,495 V", 1.7)
k.linia([(30, 104), (34, 104)])
k.rezystor(34, 104)
k.tekst(34.6, 99.6, "1 kΩ", 1.7)
k.linia([(38.2, 104), (42, 104)])
k.kropka(42, 104, 0.4)
k.tekst(43.4, 100.4, "1,2475 V", 1.7, bold=True)
# druga 1 kΩ w dół do masy
k.linia([(42, 104), (42, 108)])
k.prost(40.9, 108, 2.2, 4.2)
k.linia([(42, 112.2), (42, 115)])
k.gnd(42, 115)
k.tekst(43.2, 109.4, "1 kΩ", 1.7)

# Q3 w szereg — symbol zastępczy (prostokąt), bramka od dołu = węzeł EN
k.linia([(42, 104), (56, 104)])
k.prost(56, 100, 13, 8)
k.tekst(57.6, 101.8, "Q3", 2.0, bold=True)
k.tekst(57.6, 105.0, "2N7002", 1.6)
k.linia([(62.5, 100), (62.5, 95.6)])
k.tekst(64.0, 97.0, "bramka ← węzeł EN", 1.7, bold=True)
k.linia([(69, 104), (74, 104)])
k.prost(74, 100, 20, 8)
k.tekst(75.4, 101.8, "U4A  „+”", 2.0, bold=True)
k.tekst(75.4, 105.0, "wejście odniesienia", 1.6)
k.kropka(71, 104, 0.4)
k.linia([(71, 104), (71, 108.4)])
k.prost(69.9, 108.4, 2.2, 4.2)
k.linia([(71, 112.6), (71, 115.4)])
k.gnd(71, 115.4)
k.tekst(73.0, 109.2, "100 kΩ  (drugi: ściąga „+” do 0 V, gdy Q3 zamknięty)", 1.7)

k.tekst(18, 122, "Błąd od obciążenia dzielnika: 1,2475 V × 100k/(100,5k) = 1,2413 V → 41,38 mA zamiast", 2.0)
k.tekst(18, 125.4, "41,58 mA, czyli −0,2 mA (−0,5 %). Do przyjęcia, ale trzeba o tym wiedzieć.", 2.0)

k.tekst(18, 133, "Wariant 1: LM317 nie ma wyprowadzenia EN — klucz musi siedzieć w zasilaniu (high-side)", 2.1, bold=True)
k.tekst(18, 136.4, "P-MOSFET Q4 (np. AO3401) między +5 V a IN LM317; bramka przez 100 kΩ do +5 V", 2.0)
k.tekst(18, 139.8, "(domyślnie zamknięty), a dren Q3 ściąga bramkę do masy, żeby go otworzyć.", 2.0)
k.tekst(18, 145.6, "Koszt: +1 tranzystor P-MOSFET i +1 rezystor 100 kΩ, a spadek na Q4 dodatkowo", 2.0)
k.tekst(18, 149.0, "zmniejsza i tak cienki zapas 1,45–1,95 V — kolejny argument za wariantem 2.", 2.0)

k.tekst(14, 158, "3. Tabela stanów", 3.0, bold=True)
k.tabela(14, 164, 180, [34, 42, 56, 48],
         [["GPIO19", "Q3", "węzeł EN", "Laser"],
          ["HIGH (komenda)", "otwarty", "1,2475 V na „+” U4", "świeci 41,7 mA"],
          ["LOW", "zamknięty", "0 V", "wyłączony"],
          ["Z (reset, rozruch)", "zamknięty (R16)", "0 V", "wyłączony"]])

k.tekst(14, 188, "4. Dlaczego nie „dren Q3 → bramka Q2”", 3.0, bold=True)
k.tekst(18, 194, "Ta wersja daje odwrotną polaryzację: GPIO19 = HIGH zwiera bramkę Q2 do masy → laser", 2.0)
k.tekst(18, 197.4, "WYŁĄCZONY, a przy resecie (GPIO19 = Z, R16 trzyma bramkę Q3 na masie) Q3 jest otwarty,", 2.0)
k.tekst(18, 200.8, "więc pętla U4 sama wysteruje Q2 → laser WŁĄCZONY. Dokładnie odwrotnie niż chcemy.", 2.0)
k.tekst(18, 204.2, "Dlatego dren Q3 odcina samo ODNIESIENIE, a nie wyjście wzmacniacza.", 2.0)

k.tekst(14, 212, "5. Co to zmienia w netliście i BOM", 3.0, bold=True)
k.tekst(18, 218, "• Q3 zajmuje miejsce i footprint dotychczasowego Q1 — bez nowego pola, bez przesuwania,", 2.0)
k.tekst(18, 221.4, "• zmienia się tylko sieć drenu: dziś Q1.3 → X6.1 (LASER_DRV), po zmianie Q1.3 → węzeł EN,", 2.0)
k.tekst(18, 224.8, "• X6.1 przestaje być wejściem EN, a staje się wyjściem prądu lasera (anoda) — X6 2 → 4 piny,", 2.0)
k.tekst(18, 228.2, "• wariant 2: +1 rezystor 100 kΩ (pull-down na „+” U4); wariant 1: +P-MOSFET i +100 kΩ,", 2.0)
k.tekst(18, 231.6, "• wariant 3 (moduł): bez zmian — EN obsługuje Q1 dokładnie jak dotąd (przypadek 3b).", 2.0)
dodaj(k)

# ================================================== 3. WARIANT 1: LM317
k = Karta()
k.tekst(14, 11, "Wariant 1 — LM317 jako źródło prądowe (zgodny z PLAN_BUDOWY)", 4.0, bold=True)
k.tekst(14, 18, "I = 1,25 V / R_set. Dla R = 30 Ω → 41,7 mA. Dokładnie ten punkt pracy jest w dokumentacji.", 2.0)
k.tekst(14, 21.6, "Klucz włączający: LM317 nie ma EN — potrzebny P-MOSFET w torze +5 V (patrz str. 2, pkt 2).", 2.0, bold=True)

# rysunek
k.tekst(14, 30, "+5 V  (po styku K1)", 2.2, bold=True)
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
          ["Napięcie na laserze", "1,8–2,3 V", "PRZY 25 mW; 1,5–2,0 V z noty dotyczy 10 mW"],
          ["Napięcie na R_set", "1,25 V", "odniesienie LM317"],
          ["Razem na wyjściu", "2,75–3,25 V", "—"],
          ["Zapas do 5 V (25 mW)", "1,45–1,95 V", "PONIŻEJ dropoutu LM317 (ok. 2–2,5 V) — ten wariant nie utrzyma 41,7 mA z 5 V"],
          ["Moc w LM317", "73–94 mW", "bez radiatora, obudowa TO-92 / SOT-223 wystarczy"]])

k.tekst(14, 112, "Ryzyko tego wariantu", 3.0, bold=True)
k.tekst(14, 118, "Przy 5 V zapas jest na granicy dropoutu LM317. Objaw: prąd nie osiąga zadanych 41,7 mA", 2.0)
k.tekst(14, 121.4, "albo przestaje być stabilny przy nagrzaniu. Dwa wyjścia:", 2.0)
k.tekst(18, 127, "a) zasilać laser z 6–9 V (osobne wejście albo przetwornica) — wtedy LM317 ma zapas;", 2.0)
k.tekst(18, 130.4, "b) wybrać wariant 2 (wzmacniacz + MOSFET), gdzie dropout jest rzędu 0,3–0,5 V.", 2.0)

k.tekst(14, 138, "Co by doszło do płytki i BOM", 3.0, bold=True)
k.tekst(18, 144, "LM317L (SOT-223 lub TO-92), R_set 2 × 15 Ω 0805, C 100 nF na IN i 1 µF na ADJ,", 2.0)
k.tekst(18, 147.4, "dioda 1N4148 ANTYRÓWNOLEGLE do lasera: anoda do GND, katoda do węzła ADJ.", 2.0)
k.tekst(18, 150.8, "(Wersja „katodą do +5 V” jest zawsze zaporowa i niczego nie chroni.)", 1.9)
k.tekst(18, 156.6, "Złącze X6 trzeba rozszerzyć z 2 na 3–4 piny (zasilanie, powrót, monitor PD) — zmiana obudowy", 2.0)
k.tekst(18, 160.0, "mechanicznej złącza, nie tylko miedzi.", 2.0)
k.tekst(18, 164.2, "386 mW w PLAN_BUDOWY odpowiada ok. 12 V zasilania (przy 5 V jest 73–94 mW). VCC5 nie da się", 2.0)
k.tekst(18, 167.6, "podnieść — cewka K1 jest na 5 V, ADS1115 na 5 V. 6–9 V dla lasera MUSI być osobnym wejściem", 2.0)
k.tekst(18, 171.0, "→ nowe złącze i nowa płytka, nie zmiana „przy okazji”.", 2.0)
dodaj(k)

# ============================================ 3. WARIANT 2: WZMACNIACZ + MOSFET
k = Karta()
k.tekst(14, 11, "Wariant 2 — wzmacniacz + MOSFET (lepszy zapas, pętla na monitor PD)", 4.0, bold=True)
k.tekst(14, 18, "Zasilanie 5 V wystarcza: dropout rzędu 0,3–0,5 V. Punkt pracy nadal 41,7 mA (R_sense 30 Ω).", 2.0)
k.tekst(14, 21.6, "Klucz: Q3 szeregowo w torze odniesienia „+” U4 (patrz str. 2, pkt 2) — bez niego pętla rusza po 5 V.", 2.0, bold=True)

k.tekst(14, 30, "+5 V  (po styku K1)", 2.2, bold=True)
k.linia([(36, 33), (84, 33)])

# laser (pionowo)
k.linia([(68, 33), (68, 36)])
k.prost(60, 36, 16, 8)
k.tekst(61.4, 37.8, "laser", 2.0, bold=True)
k.tekst(61.4, 41.2, "LCU982561A", 1.7)
k.linia([(68, 44), (68, 46)])

# Q2 — element wykonawczy (dren góra, źródło dół, bramka z lewej)
k.tekst(79.0, 45.2, "Q2  2N7002", 2.0, bold=True)
k.linia([(65.4, 46), (70.6, 46)], w=0.5)
k.linia([(65.4, 54), (70.6, 54)], w=0.5)
k.linia([(66.6, 46), (66.6, 54)], w=0.6)
k.linia([(64.4, 48), (64.4, 52)], w=0.5)
k.linia([(68, 46), (68, 44)])
k.linia([(68, 54), (68, 58)])

# R_sense -> GND
k.rezystor(66, 60)
k.tekst(71.0, 58.6, "R_sense  30 Ω", 2.0, bold=True)
k.tekst(71.0, 61.8, "(2 × 15 Ω)", 1.7)
k.linia([(68, 61.8), (68, 66)])
k.gnd(68, 66)

# węzeł pomiarowy prądu
k.kropka(68, 62.6, 0.4)
k.linia([(68, 62.6), (30, 62.6), (30, 45), (34, 45)])

# wzmacniacz
k.prost(34, 42, 16, 10)
k.tekst(35.4, 43.8, "U4A", 2.0, bold=True)
k.tekst(35.4, 46.8, "LMC6482", 1.7)
k.tekst(36.4, 44.4, "−", 2.2)
k.tekst(36.4, 48.6, "+", 2.2)
k.linia([(50, 47), (54, 47)])
k.rezystor(54, 47)
k.tekst(54.0, 42.8, "100 Ω", 1.8)
k.linia([(58.2, 47), (62, 47), (62, 50), (64.4, 50)])

# odniesienie 1,25 V — magistrala x = 32 (pomiar prądu idzie po x = 30, nie krzyżują się)
k.linia([(32, 47), (34, 47)])
k.linia([(32, 47), (32, 69), (40, 69), (40, 74)])
k.tekst(32.6, 56.0, "odniesienie 1,2475 V (przez Q3 — str. 2)", 1.7, bold=True)

k.prost(14, 70, 16, 8)
k.tekst(15.4, 71.8, "TL431", 2.0, bold=True)
k.tekst(15.4, 75.2, "2,495 V", 1.7)
k.linia([(30, 74), (32, 74)])
k.rezystor(32, 74)
k.tekst(32.0, 66.4, "1 kΩ", 1.8)
k.linia([(36.2, 74), (40, 74)])
k.kropka(40, 74, 0.4)
k.rezystor(42, 74)
k.tekst(42.0, 66.4, "1 kΩ", 1.8)
k.linia([(46.2, 74), (50, 74)])
k.gnd(50, 74)

# kondensator na odniesieniu
k.linia([(40, 74), (40, 80)])
k.linia([(38.8, 80), (41.2, 80)], w=0.5)
k.linia([(38.8, 81.4), (41.2, 81.4)], w=0.5)
k.linia([(40, 81.4), (40, 84)])
k.gnd(40, 84)
k.tekst(42.4, 80.0, "100 nF", 1.7)

k.tekst(14, 92, "Monitor PD (fotodioda w laserze)", 2.4, bold=True)
k.linia([(14, 99), (14, 104), (18, 104)])
k.prost(18, 100, 18, 8)
k.tekst(19.4, 101.8, "PD w laserze", 1.9, bold=True)
k.tekst(19.4, 105.0, "0,10 mA @ 25 mW", 1.6)
k.linia([(36, 104), (42, 104)])
k.rezystor(42, 104)
k.tekst(42.0, 99.6, "10 kΩ", 1.8)
k.linia([(46.2, 104), (50, 104)])
k.gnd(50, 104)
k.kropka(40, 104, 0.4)
k.tekst(52, 102.6, "1,0 V przy 25 mW → bufor U4B → TP1 (pomiar zewnętrzny)", 1.8)

k.tekst(14, 110, "Zalety i wady", 3.0, bold=True)
k.tabela(14, 116, 180, [88, 92],
         [["Zaleta", "Wada"],
          ["dropout 0,3–0,5 V — 5 V wystarcza z zapasem", "więcej elementów: U4, TL431, Q2, 3 rezystory"],
          ["pętla na monitor PD koryguje starzenie i temperaturę", "pętla wymaga nastawy przy pierwszym uruchomieniu"],
          ["Q2 może być ten sam 2N7002, co w BOM", "U4 to NOWA pozycja BOM — patrz niżej"],
          ["dzielnik 1 kΩ / 1 kΩ: Ika 1,25 mA (minimum 1 mA)", "trzeba sprawdzić stabilność z Ciss Q2"]])
k.tekst(14, 142, "Dwa warunki, które muszą być spełnione (z recenzji 2026-12-10)", 2.6, bold=True)
k.tekst(18, 148, "1. Wzmacniacz: LMC6482 jest podwójny, a U1 i U2 mają zajęte wszystkie 4 kanały TIA.", 2.0)
k.tekst(18, 151.4, "   Potrzebny jest NOWY układ (U4) — nowa pozycja BOM, nowe miejsce i ścieżki.", 2.0)
k.tekst(18, 156, "2. TL431 wymaga Ika ≥ 1 mA. Przy 10 kΩ / 10 kΩ było 0,125 mA — za mało.", 2.0)
k.tekst(18, 159.4, "   1 kΩ / 1 kΩ daje 1,25 mA i to samo napięcie 1,2475 V.", 2.0)

k.tekst(14, 168, "Monitor PD a ADC — „wolnego wejścia” nie ma", 3.0, bold=True)
k.tekst(18, 174, "ADS1115 ma dokładnie 4 kanały i wszystkie są zajęte: AIN1 = U3.7, AIN2 = U3.8, AIN3 = U3.9,", 2.0)
k.tekst(18, 177.4, "AIN4 = U3.10. Zdanie „lub wolne wejście ADC” usuwam — było nieprawdziwe.", 2.0)
k.tekst(18, 182, "Realne opcje: (a) TP1 i pomiar multimetrem przy uruchomieniu, (b) zrezygnować z jednego", 2.0)
k.tekst(18, 185.4, "kanału TIA, (c) multiplekser przed ADS1115, (d) osobny ADC na tej samej magistrali I²C.", 2.0)
k.tekst(18, 188.8, "Przełączanie MUX-em „tylko gdy laser zgaszony” (kalibracja dryftu) też wymaga (c) albo (b) —", 2.0)
k.tekst(18, 192.2, "ADS1115 nie ma dodatkowego wejścia. To decyzja projektowa, nie detal.", 2.0, bold=True)

k.tekst(18, 199, "Pinout monitor PD: nota LCU982561A, którą mam, go NIE PODAJE. TO-18 z monitor PD bywa", 2.0)
k.tekst(18, 202.4, "3-końcówkowy (wspólna katoda z laserem) albo 4-końcówkowy. Schemat wyżej zakłada wspólną", 2.0)
k.tekst(18, 205.8, "katodę na GND. Przed płytką trzeba to potwierdzić z noty albo omomierzem na egzemplarzu.", 2.0)

k.tekst(14, 214, "Dioda zabezpieczająca", 3.0, bold=True)
k.tekst(18, 220, "1N4148 ANTYRÓWNOLEGLE do lasera: anoda do GND, katoda do węzła z laserem (góra).", 2.0)
k.tekst(18, 223.4, "Wersja „katodą do +5 V” jest przy normalnej pracy zawsze zaporowa — niczego nie chroni.", 2.0)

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
          ["1", "LM317 + R_set + kondensatory + dioda; X6 2→4 piny; spory reroute w rejonie X6"],
          ["2", "nowy U4 (brak w BOM) + TL431 + 2 × 1 kΩ + R_sense + 100 nF + Q2; X6 2→4 piny"]])
k.tekst(14, 176, "Wniosek: każdy wariant poza 3b to nowa rewizja płytki. 3b jest jedynym, który nie rusza projektu.", 2.1, bold=True)
dodaj(k)

# ==================================================== 5. CO WYBRAĆ — DECYZJA
k = Karta()
k.tekst(14, 11, "Rekomendacja i stan projektu", 4.0, bold=True)

k.tekst(14, 22, "Moja rekomendacja", 3.0, bold=True)
k.tekst(14, 28, "Wariant 2 (wzmacniacz + MOSFET) — jeśli sterownik ma być na płytce.", 2.2, bold=True)
k.tekst(14, 32.4, "Wymaga NOWEGO wzmacniacza (U4) — LMC6482 jest podwójny, a U1 i U2 mają zajęte 4 kanały TIA.", 2.0, bold=True)
k.tekst(14, 35.8, "Powód wyboru: 5 V wystarcza z zapasem (dropout 0,3–0,5 V), a monitor PD daje możliwość", 2.0)
k.tekst(14, 39.2, "korekty starzenia i temperatury — to jest dokładnie ten 0,74 pkt błędu, o którym mówi", 2.0)
k.tekst(14, 42.6, "JAK_POPRAWIĆ_BŁĄD_POMIARU.md. LM317 (wariant 1) przy 5 V ma zapas 1,45–1,95 V,", 2.0)
k.tekst(14, 46.0, "czyli PONIŻEJ dropoutu — nie oddaję tego do produkcji.", 2.0)

k.tekst(14, 54, "Jeśli wybierzesz gotowy moduł (wariant 3)", 3.0, bold=True)
k.tekst(14, 60, "Podaj polaryzację EN: przy EN aktywnym NISKIM (3b) nie ruszam niczego — to jedyna", 2.0)
k.tekst(14, 63.4, "ścieżka bez nowej rewizji płytki. Przy EN aktywnym WYSOKIM (3a) trzeba przełożyć sieć,", 2.0)
k.tekst(14, 66.8, "a nie „wyjąć Q1” — inaczej X6.1 zostaje wiszący albo na stałe zwarty do masy.", 2.0)

k.tekst(14, 74, "Czego NIE robię do Twojej decyzji", 3.0, bold=True)
k.tekst(18, 80, "• nie generuję Gerberów — zgodnie z Twoim „nie daję tak”,", 2.1)
k.tekst(18, 83.4, "• nie zmieniam płytki af67f82 (zostaje w repo jako stan bieżący),", 2.1)
k.tekst(18, 86.8, "• nie dopisuję sterownika ani wzmacniacza do BOM,", 2.1)
k.tekst(18, 90.2, "• nie twierdzę, że „klucz nie przeszkadza” — to zależy od polaryzacji EN,", 2.1)
k.tekst(14, 96.0, "Każdy wariant poza 3b dostaje klucz Q3 na GPIO19 (str. 2) — bez niego laser włącza się", 2.1, bold=True)
k.tekst(14, 99.4, "w chwili podania 5 V, bez komendy.", 2.1, bold=True)

k.tekst(14, 106, "Poprawione w dokumentacji razem z tą propozycją", 3.0, bold=True)
k.tabela(14, 112, 180, [60, 120],
         [["Miejsce", "Poprawka"],
          ["schemat str.1, sek. 4", "„klucz nie przeszkadza” → zależy od polaryzacji EN"],
          ["WARIANT_30PIN.md §10", "laser ma monitor PD i wymaga sterownika prądowego"],
          ["PROPOZYCJA_sterownik.md", "fakty, rachunek 1,25 V/30 Ω, warianty, pytania"],
          ["3a (ta wersja)", "usunięte „wyjąć Q1 / zwora” → przełożenie sieci"],
          ["wariant 2 (ta wersja)", "nowy U4, dzielnik 1 kΩ/1 kΩ, stabilność z Ciss Q2"],
          ["warianty 1 i 2 (ta wersja)", "dopisany klucz Q3 na GPIO19 — str. 2"],
          ["wariant 2, monitor PD", "usunięte „wolne wejście ADC” (4/4 kanały zajęte)"],
          ["pytanie 5", "rozszerzone o pinout monitora PD"]])

k.tekst(14, 158, "Jednym zdaniem", 3.0, bold=True)
k.tekst(14, 164, "Płytka jest dobra, ale niekompletna — brakuje na niej tego, co realnie włącza laser.", 2.2, bold=True)
k.tekst(14, 168.4, "Wybór należy do Ciebie: LM317, wzmacniacz, czy zakupiony moduł. Po odpowiedzi rysuję", 2.0)
k.tekst(14, 171.8, "schemat z wartościami, potem płytkę, na końcu — po „tak” — Gerbery.", 2.0)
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
