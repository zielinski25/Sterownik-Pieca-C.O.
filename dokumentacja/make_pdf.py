# -*- coding: utf-8 -*-
"""Generator: karta katalogowa kluczowych elementow czujnika NIR (PDF)."""
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stale_projektu as S      # JEDNO ZRODLO LICZB - nie pisz ich literalami

F = "/usr/share/fonts/truetype/dejavu/"
OUT = "dokumentacja/00_KARTA_KATALOGOWA_elementy_czujnika_NIR.pdf"

NAVY = (20, 45, 80)
GREY = (90, 90, 90)
LIGHT = (232, 238, 246)
ACC = (0, 110, 140)


class PDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("DejaVu", "", 7.5)
        self.set_text_color(*GREY)
        self.cell(0, 6, "Czujnik wilgotnosci ziarna - karta katalogowa elementow (NIR 890-1050 nm)  |  wer. 8", 0, 0, "L")
        self.cell(0, 6, "str. %d" % self.page_no(), 0, 1, "R")
        self.set_draw_color(*LIGHT)
        self.line(10, 15, 200, 15)

    def footer(self):
        # Numer wersji jest TYLKO tutaj - zeby nie bylo dwoch sprzecznych.
        self.set_y(-13)
        self.set_font("DejaVu", "", 7.2)
        self.set_text_color(115, 122, 133)
        self.cell(0, 5, "%d" % self.page_no(), 0, 0, "R",
                  new_x=XPos.RIGHT, new_y=YPos.TOP)



pdf = PDF(format="A4")
pdf.set_auto_page_break(True, margin=16)
pdf.add_font("DejaVu", "", F + "DejaVuSans.ttf")
pdf.add_font("DejaVu", "B", F + "DejaVuSans-Bold.ttf")
pdf.set_margins(12, 16, 12)


def h1(t):
    pdf.ln(2)
    pdf.set_font("DejaVu", "B", 14)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(0, 7, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_draw_color(*ACC)
    pdf.set_line_width(0.5)
    y = pdf.get_y() + 0.8
    pdf.line(12, y, 198, y)
    pdf.set_line_width(0.2)
    pdf.ln(3)


def h2(t):
    pdf.ln(1.5)
    pdf.set_font("DejaVu", "B", 10.5)
    pdf.set_text_color(*ACC)
    pdf.multi_cell(0, 5.4, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(1)


def p(t, size=9, h=4.6):
    pdf.set_font("DejaVu", "", size)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, h, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1)


def bullet(items, size=9):
    pdf.set_font("DejaVu", "", size)
    for it in items:
        x = pdf.get_x()
        pdf.cell(4, 4.4, "-")
        pdf.multi_cell(0, 4.4, it, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_x(x + 3)
    pdf.ln(1.5)


def table(rows, widths, head=True, size=8.2, fill=True):
    pdf.set_font("DejaVu", "", size)
    pdf.set_draw_color(200, 205, 212)
    for i, r in enumerate(rows):
        if pdf.get_y() > 262:
            pdf.add_page()
        if i == 0 and head:
            pdf.set_font("DejaVu", "B", size)
            pdf.set_fill_color(*LIGHT)
        else:
            pdf.set_font("DejaVu", "", size)
            pdf.set_fill_color(*((250, 250, 252) if (i % 2 == 0 and fill) else (255, 255, 255)))
        # wysokosc wiersza z zawijaniem
        hh = 4.6
        nlines = 1
        for txt, w in zip(r, widths):
            n = pdf.multi_cell(w, hh, str(txt), dry_run=True, output="LINES")
            nlines = max(nlines, len(n))
        need = hh * nlines + 1.2
        if pdf.get_y() + need > 275:
            pdf.add_page()
        y0 = pdf.get_y()
        x = pdf.get_x()
        for txt, w in zip(r, widths):
            pdf.multi_cell(w, hh, str(txt), border=1, fill=True, align="L", new_x=XPos.LEFT, new_y=YPos.TOP)
            pdf.set_xy(x + w, y0)
            x += w
        pdf.set_xy(12, y0 + need)
    pdf.ln(2)


def box(t, style="info"):
    """Ramka z opisem poprawki. style: info / bad / good"""
    kol = {"info": (60, 90, 140), "bad": (160, 60, 50), "good": (40, 130, 70)}[style]
    tlo = {"info": (240, 247, 250), "bad": (253, 240, 238), "good": (232, 246, 234)}[style]
    pdf.set_fill_color(*tlo)
    pdf.set_draw_color(*kol)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("DejaVu", "", 8.4)
    pdf.multi_cell(0, 4.2, t, border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)


# ------------------------------------------------------------------ OKLADKA
pdf.add_page()
pdf.set_fill_color(*NAVY)
pdf.rect(0, 0, 210, 72, "F")
pdf.set_y(26)
pdf.set_font("DejaVu", "B", 21)
pdf.set_text_color(255, 255, 255)
pdf.multi_cell(0, 9, "CZUJNIK WILGOTNOSCI ZIARNA", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("DejaVu", "", 12)
pdf.multi_cell(0, 7, "KARTA KATALOGOWA ELEMENTOW", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("DejaVu", "", 9.5)
pdf.multi_cell(0, 6, "noty producentow + parametry przyjete do obliczen", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.set_y(84)
pdf.set_text_color(*NAVY)
pdf.set_font("DejaVu", "B", 11)
pdf.multi_cell(0, 6, "Co jest w tym dokumencie", align="L")
pdf.ln(1)
p("Zbior parametrow wyciagnietych z oryginalnych not katalogowych (datasheet) wszystkich "
  "elementow optycznych i elektronicznych czujnika 4-kanalowego NIR (890 / 940 / 980 / 1030-1050 nm). "
  "Kazda tabela ma w naglowku zrodlo. Na koncu - lista linkow, z ktorych pobrano dane.")

pdf.ln(1)
pdf.set_font("DejaVu", "B", 10)
pdf.set_text_color(*NAVY)
pdf.multi_cell(0, 5.4, "Jak z tego korzystac", "L")
pdf.ln(1)
bullet([
    "Rozdzialy 1-2: przeglad kanalow - to jest serce czujnika, tutaj porownujesz pasma.",
    "Rozdzialy 3-8: noty element po elemencie - parametry, ktore trzeba znac przy lutowaniu i kalibracji.",
    "Rozdzial 9-10: materialy pasywne (PTFE, szyba) i soczewka - ta ostatnia ODRZUCONA po ray tracingu.",
    "Rozdzial 12: obliczenia budzetu optycznego - dlaczego kanal 4 wymaga 5-10x wiecej swiatla.",
    "Rozdzial 13: zrodla - linki do PDF-ow producentow (do pobrania recznie, jesli potrzebne).",
])

pdf.ln(2)
pdf.set_fill_color(245, 246, 250)
pdf.set_draw_color(*ACC)
pdf.set_font("DejaVu", "B", 9)
pdf.multi_cell(0, 5, "UWAGA o danych: parametry diody 3 W 1030-1050 nm pochodza od dwoch roznych zrodel "
                     "(karta sprzedawcy na Allegro i nota chipu GMKJ) i NIE sa identyczne - rozbieznosci "
                     "opisano w rozdziale 6. Wszystkie pozostale elementy maja jednoznaczne noty producenta.", border=1, fill=True)

# ------------------------------------------------------------------ 1. TABELA ZBIORCZA
pdf.add_page()
h1("1. Wszystkie kanaly w jednej tabeli")
p("Cztery kanaly pracuja naprzemiennie (multipleksowane), kazdy przez wlasny rezystor transimpedancyjny. "
  "Kanaly 1-2 to diody 5 mm, kanal 3 to laser w obudowie TO-18, kanal 4 to dioda mocy 3 W na podlozu PCB.", 9)
table([
    ["Kanal", "Element", "Lambda", "Moc / strumien", "Kat", "Naped", "Rola"],
    ["Ch1", "TSHF5410", "890 nm", "53 mW (100 mA)", "+-27 st.", "100 mA", "referencja krotka"],
    ["Ch2", "TSAL6400", "940 nm", "40 mW (100 mA)", "+-25 st.", "100 mA", "referencja + slaby water"],
    ["Ch3", "LCU982561A", "975 nm", "25 mW CW", "13 / 35 st.", "42 mA", "GLOWNY water band"],
    ["Ch4", "LED 3W 3535", "1030-1050 nm", "55 mW przy 300 mA", "60-120 st.", "300 mA", "referencja dluga"],
], [16, 30, 24, 34, 20, 26, 34], size=8.0)

h2("Dlaczego wlasnie te cztery pasma")
bullet([
    "975 nm - szczyt drugiego owertonu rozciagania O-H (pasmo wody 970-976 nm). Najsilniejsza absorpcja wody "
    "osiegalna tanim krzemowym detektorem - BPW34 konczy sie na 1100 nm.",
    "890 nm - absorpcja wody to tylko 13% szczytu. To NIE jest 'kanal bez wody', ale wystarczajaco malo, "
    "zeby sluzyl jako referencja ROZPRASZANIA (patrz rozdzial 12a).",
    "940 nm - absorpcja 47% szczytu. Kanal pomocniczy, nie referencja.",
    "1030-1050 nm - 33% szczytu, druga strona piku wody. Sluzy do korekcji dryfu mocy zrodel, "
    "a NIE do normalizacji wilgotnosci (patrz rozdzial 12a - to wazne).",
    "Wszystkie pasma mieszcza sie w czulosci BPW34 (izolowana warstwa krzemu 430-1100 nm) - dlatego nie "
    "kupujemy InGaAs (10-30x drozszy).",
])

# ------------------------------------------------------------------ 2. BPW34
pdf.add_page()
h1("2. Detektor: BPW34 (Vishay) - wspolny dla wszystkich kanali")
p("Zrodlo: Vishay Semiconductors, dokument nr 81521, 'BPW34, BPW34S - Silicon PIN Photodiode'.", 8.5)
p("POPRAWKA wer. 8 (kontrola spojnosci): poprzednia wersja tej tabeli podawala kat "
  "widzenia 'z 12 mm widzi fi 56 mm'. Arytmetyka tego nie potwierdza: przy polkacie "
  "65 st. plamka to 2 x 12 x tg 65 st. = 51,5 mm, a fi 56 mm wymagaloby kata 66,8 st. "
  "Dodatkowo wysokosc detektora to 12,25 mm (stos PTFE 0,25 + szklo 2 x 1 + powietrze "
  "10 mm), nie 12,0 mm - poprawione w calym rozdziale. Wniosek sie nie zmienia: "
  "detektor widzi cala plamke.", 8.0)
table([
    ["Parametr", "Wartosc", "Uwaga praktyczna"],
    ["Powierzchnia czula", "7,5 mm2 (2,65 x 2,65 mm)", "maly chip, ale soczewka NIE pomaga - patrz rozdz. 10 i 12"],
    ["Zakres widmowy (10%)", "430 - 1100 nm", "1030-1050 nm na samej krawedzi - sygnal slaby, ale jest"],
    ["Pik czulosci", "900 nm", "kanaly 890/940 nm pracuja w optimum"],
    ["Czulosc odwrotna", "50 uA przy 1 mW/cm2, 950 nm, 5 V", "wzorcowa liczba do szacowania pradow"],
    ["Kat polczulosci", "+-65 st.", "kat +-65 st. - z 12,25 mm widzi fi 52,5 mm (2 x 12,25 x tg 65 st.)"],
    ["Pojemnosc diody", "25 pF przy 3 V / 70 pF przy 0 V", "my pracujemy przy 0 V, wiec liczy sie 70 pF"],
    ["Prad ciemny", "2 nA typ. (30 nA max) przy 10 V", "dryf z temperatura: 2 nA/25 C -> 20 nA/60 C (Fig.1)"],
    ["NEP", "4 x 10^-14 W/sqrt(Hz)", "poziom szumu - dla naszych sygnalow bez znaczenia"],
    ["Napiecie pracy", "do 60 V (u nas 0 V, tryb fotowoltaiczny)", "0 V = najlepsza liniowosc i najmniejszy prad ciemny"],
    ["Temperatura", "-40 do +100 C", "wspolczynnik prad swiatla +0,1 %/K (Fig.2) - do kompensacji"],
    ["Obudowa", "5,4 x 4,3 x 3,2 mm, wyprowadzenia", "mierzyc od strony plaskiej (okienko)"],
], [42, 52, 92], size=8.0)

h2("Wnioski dla projektu")
bullet([
    "BPW34 pracuje u nas bez polaryzacji (0 V) - prad ciemny spada do ~2 nA, a liniowosc jest najlepsza.",
    "Uwaga na interpretacje: '50 uA przy 1 mW/cm2' to prad PRZY POLARYZACJI 5 V. W trybie fotowoltaicznym "
    "(0 V) nota podaje prad zwarcia 47 uA - czyli prawie tyle samo. Do szacunkow mozna uzywac 50 uA.",
    "Uwaga: nota podaje 25 pF, ale to przy polaryzacji 3 V. My pracujemy przy 0 V, wiec realnie jest 70 pF. "
    "Do obliczen stabilnosci trzeba brac 70 pF - kto wezmie 25 pF, ten zaprojektuje uklad, ktory dzwoni.",
    "Dla Rf = 4,7 kOhm i Cin = 70 pF wychodzi Cf,min = 60,7 pF (wzor TI; uproszczony "
    "sqrt daje 44,4 pF, ale jest przyblizeniem dolnym). Przyjmuje sie 220 pF, "
    "co daje pasmo f-3dB = 1/(2pi x Rf x Cf) = 154 kHz. To 1200x wiecej niz potrzebne "
    "128 SPS (7,8 ms na probke), a jednoczesnie tnie szum 5,5x. POPRAWKA: poprzednia "
    "wersja podawala '852 kHz' - to byla pomylka, bo 852 kHz to sqrt(GBW/(2pi Rf Cin)), "
    "czyli gorna granica, powyzej ktorej wzmacniacz NIE jest w stanie pracowac, a nie "
    "pasmo ukladu. Pasmo ukladu zCf = 220 pF to 154 kHz.",
    "Na plytce sa CZTERY pady Cf: 0 / 10 / 22 / 47 pF (C0G) rownolegle do 220 pF "
    "zworka. Uzasadnienie: 220 pF jest dobrane pod Rf 4,7 kOhm, ale jesli po pomiarze "
    "na stole okaze sie, ze Rf trzeba zmienic (np. na 1 kOhm przy mocniejszym zrodle), "
    "pady pozwalaja dobrac kompensacje bez zamawiania plytki drugi raz.",
])

# ------------------------------------------------------------------ 3-4. diody 5mm
pdf.add_page()
h1("3. Ch1 - TSHF5410, 890 nm (Vishay, dok. 91000)")
table([
    ["Parametr", "Wartosc", "Warunek"],
    ["Pik dlugosci fali", "890 nm (+-20 nm)", "-"],
    ["Szerokosc widmowa", "40 nm", "IF = 100 mA"],
    ["Kat polczulosci", "+-27 st. (54 st. calkowicie)", "PCN-OPT-1275-2023: bylo +-22"],
    ["Strumien promieniowania", "50 mW", "IF = 100 mA, tp = 20 ms"],
    ["Intensywnosc prom.", "45 / 70 / 135 mW/sr (min/typ/max)", "IF = 100 mA"],
    ["Napiecie przewodzenia", "1,4 V typ. / 1,6 V max", "IF = 100 mA"],
    ["Prad znamionowy", "100 mA (impuls 200 mA, szczyt 1,5 A)", "tp = 20 ms"],
    ["Czas narastania", "30 ns", "szerokopasmowa, do modulacji kHz"],
], [46, 62, 78], size=8.0)

h1("4. Ch2 - TSAL6400, 940 nm (Vishay, dok. 81011, Rev. 2.1)")
table([
    ["Parametr", "Wartosc", "Warunek"],
    ["Pik dlugosci fali", "940 nm", "-"],
    ["Szerokosc widmowa", "30 nm", "IF = 100 mA"],
    ["Kat polczulosci", "+-25 st. (50 st. calkowicie)", "-"],
    ["Strumien promieniowania", "40 mW", "IF = 100 mA, tp = 20 ms"],
    ["Intensywnosc prom.", "25 / 50 / 125 mW/sr (min/typ/max)", "IF = 100 mA"],
    ["Napiecie przewodzenia", "1,35 V typ. / 1,6 V max", "IF = 100 mA"],
    ["Prad znamionowy", "100 mA (impuls 1 A, tp = 100 us)", "-"],
    ["Wspolczynnik temperaturowy mocy", "-0,6 %/K", "IF = 20 mA"],
], [46, 62, 78], size=8.0)
p("Uwaga: TSAL6400 ma w notach dwie wersje (Rev. 1.9 i 2.1) rozniace sie wartoscia Ie (40 vs 50 mW/sr) - "
  "roznica nie ma znaczenia, bo i tak pracujemy w trybie stosunku sygnalow.", 8.5)

# ------------------------------------------------------------------ 5. laser
pdf.add_page()
h1("5. Ch3 - LCU982561A, laser 975 nm 25 mW (Laser Components, Ver. 02)")
p("Zrodlo: nota Laser Components 'LCU98xx SERIES LASER DIODE', Ver. 02, dokument TME 105ab120...pdf. "
  "Poprzednio planowany LCU98A071A (100 mW, 980 nm) zostal ZAMIENIONY - uzasadnienie nizej.", 8.5)
table([
    ["Parametr", "Wartosc", "Uwaga"],
    ["Dlugosc fali", "975 nm typ. (965-990 nm)", "dryf +0,33 nm/K - przy 60 C to 986 nm"],
    ["Moc wyjsciowa", "25 mW (CW)", "klasa 3B - obudowa MUSI byc zamknieta"],
    ["Prad progowy", "12 mA typ. / 20 mA max", "niski prog - dobrze, bo mniej grzania"],
    ["Prad pracy", "44 mA typ. / 55 mA max przy 25 mW", "u nas 41,7 mA -> ok. 24 mW"],
    ["Napiecie", "1,5 V typ. (max 2,0 V) przy 10 mW", "przy 41,7 mA ok. 1,50 V (Fig.: 45 mA -> 1,51 V)"],
    ["Sprawnosc (slope)", "0,82 mW/mA typ. (min 0,50)", "41,7 - 12 = 29,7 mA x 0,82 = 24,3 mW"],
    ["Rozbieznosc wiazki", "13 st. (rown.) / 35 st. (prostop.)", "FWHM; plamka eliptyczna"],
    ["Fotodioda monitorujaca", "0,10 mA przy 25 mW (0,04 mA przy 10 mW)", "daje 1,0 V na 10 kOhm - tani pomiar mocy"],
    ["Obudowa", "TO-18 (fi 5,6 mm), okienko plaskie z soczewka", "3 piny, obudowa = masa (pin 3)"],
    ["Temperatura pracy (obudowa)", "-10 do +60 C", "UWAGA: max 60 C, nie 70 C jak poprzedni"],
    ["Temperatura skladowania", "-40 do +85 C", "-"],
], [44, 58, 84], size=8.0)

h2("5a. Dlaczego zamiana 100 mW / 980 nm na 25 mW / 975 nm")
table([
    ["Kryterium", "LCU98A071A (stary)", "LCU982561A (nowy)", "Wniosek"],
    ["Stan w TME", "0 szt. (oferta miedzynar.)", "8 szt. od reki", "nowy natychmiast"],
    ["Cena netto", "41,92 zl", "33,46 zl", "-8,46 zl"],
    ["Prad pracy", "150 mA (u nas 83 mA)", "44 mA (u nas 41,7 mA)", "3,4x mniej ciepla"],
    ["Cieplo w komorze", "0,22 W", "0,07 W", "3x mniej"],
    ["Zapas do sufitu klasy 3B", "5x", "20x", "bezpieczniej"],
    ["Dlugosc fali", "980 nm", "975 nm", "oba na szczycie - bez roznicy"],
], [36, 38, 38, 74], size=7.6)
p("UWAGA - sprostowanie wczesniejszego twierdzenia: 975 nm NIE jest 'glebiej w pasmie wody' niz 980 nm "
  "w sposob, ktory poprawia sygnal. Roznica wspolczynnika absorpcji to 0,23% (0,4723 vs 0,4712 1/cm). "
  "Szczyt pasma lezy przy 970-976 nm i obie dlugosci sa praktycznie na nim. Zamiana jest sluszna "
  "z powodu dostepnosci, ceny i pradu - NIE z powodu lepszego pasma.", 8.5)

h2("Bezpieczenstwo (wazne)")
table([
    ["Klasa", "Granica AEL (CW, 100 s)", "Nasze 25 mW"],
    ["1", "1,38 mW", "18x powyzej"],
    ["3R", "6,9 mW (5 x klasa 1)", "3,6x powyzej"],
    ["3B", "500 mW", "20x ponizej"],
], [26, 62, 98], size=8.0)
p("Granice policzone dla 975 nm: C4 = 10^(0,002 x (975-700)) = 3,55; AEL kl.1 = 0,39 mW x C4. "
  "Kontrola: przy 1064 nm C4 = 5 i AEL = 1,95 mW - zgodne z podrecznikami. 25 mW to nadal KLASA 3B.", 8.5)
bullet([
    "975 nm to swiatlo niewidzialne - uszkadza siatkowke bez odruchu powieki.",
    "Nigdy nie patrzec w okienko diody, takze przez kamere telefonu (kamery CMOS widza 975 nm!).",
    "Wymogi klasy 3B, ktore ZOSTAJA: klucz sterujacy, zdalny interlock, wskaznik emisji, droga do "
    "zatrzymania wiazki, etykieta ostrzegawcza.",
    "Interlock: mikroprzelacznik SS-5GL pod pokrywa. W firmware warunek: pokrywa zamknieta AND pomiar aktywny.",
    "Produkt KOMPLETNY z zamknieta pokrywa jest klasy 1 (promieniowanie niedostepne). Etykieta wewnetrzna "
    "przy laserze jest wymagana - istotna przy serwisie.",
    "Zamiana na 25 mW daje 4x mniejsza energie przy przypadkowym odbiciu i 20x zapas do sufitu klasy 3B, "
    "ale NIE zwalnia z zadnego z powyzszych wymogow.",
])

# ------------------------------------------------------------------ 6. LED 3W
pdf.add_page()
h1("6. Ch4 - dioda mocy 3 W, 3535, 1030-1050 nm")
p("Ten element nie ma jednej noty producenta. Sa dwa zrodla i trzeba je znac osobno:", 8.5)
h2("6a. Karta sprzedawcy (Allegro, eM-eL_pl, oferta 12895153657)")
table([
    ["Parametr", "Wartosc"],
    ["Pasmo", "1030 - 1050 nm"],
    ["Moc", "3 W (chip)"],
    ["Strumien promieniowania", "120 - 130 mW"],
    ["Napiecie pracy", "1,6 - 1,8 V"],
    ["Prad", "700 mA (max)"],
    ["Kat swiecenia", "60 stopni"],
    ["Obudowa", "3535 na podlozu PCB (MCPCB)"],
], [62, 124], size=8.0)
h2("6b. Nota chipu (GMKJ, model GT-3535R1030-1CC0-GH42)")
table([
    ["Parametr", "Wartosc"],
    ["Pasmo", "1030 - 1050 nm"],
    ["Napiecie", "1,40 - 1,60 V"],
    ["Prad", "700 mA"],
    ["Strumien promieniowania", "200 - 400 mW"],
    ["Kat swiecenia", "120 stopni"],
    ["Material", "ceramika, zlote druciki, zywotnosc 50 000 h"],
    ["Temperatura pracy", "-30 do +75 C"],
], [62, 124], size=8.0)
p("ROZBIEZNOSC: strumien 120-130 mW (sklep) vs 200-400 mW (chip), kat 60 st. (sklep) vs 120 st. (chip). "
  "Do obliczen przyjmujemy wartosc GORSZA (120 mW, 60 st.), bo taka dostaniemy w najgorszym razie. "
  "W praktyce oznacza to tylko tyle, ze kanal 4 potrzebuje wiekszego pradu napedu - patrz rozdzial 12.", 8.5)

# ------------------------------------------------------------------ 7. LMC6482
pdf.add_page()
h1("7. Wzmacniacz transimpedancyjny: LMC6482AIN (Texas Instruments)")
p("Zrodlo: TI, dokument SNOS674 (LMC6482 Rev. G), obudowa PDIP-8.", 8.5)
table([
    ["Parametr", "Wartosc", "Dlaczego to wazne"],
    ["Prad wejsciowy (Ib)", "20 fA typ. (4 pA max)", "przy Rf = 1 MOhm daje offset 4 uV - pomijalny"],
    ["Napiecie niezrownowazenia", "0,11 mV typ. / 0,75 mV max", "to jest nasz glowne zrodlo bledu zera"],
    ["Dryf offsetu", "1 uV/K", "przy +/-10 K to 10 uV - bez znaczenia przy sygnale 30 mV"],
    ["Pasmo (GBW)", "1,5 MHz typ. @ 15 V (1,0 MHz @ 3 V)", "przy Rf = 1 kOhm i Cd = 25 pF wzmacniacz jest stabilny bez kompensacji"],
    ["Napiecie zasilania", "3 - 15,5 V", "zasilamy z 5 V (albo 9-12 V dla wiekszego zapasu)"],
    ["Wejscie/wyjscie", "rail-to-rail (In, Out)", "wyjscie 0-5 V wpina sie wprost w ADS1115"],
    ["Szum napieciowy", "37 nV/sqrt(Hz)", "szum pradowy 0,03 pA/sqrt(Hz) - maly"],
    ["Pobor pradu", "0,5 mA na wzmacniacz", "caly czujnik to kilka mA"],
    ["Obudowa", "PDIP-8 (DIP), 8 pinow", "mozna wlozyc w podstawke - latwa wymiana"],
], [50, 60, 76], size=8.0)
p("Wazne: LMC6482 jest DWOJNY - jeden scalak obsluguje 2 kanaly. Potrzebujemy 2 sztuki na 4 kanaly "
  "(drugi wzmacniacz w kazdym moze sluzyc jako bufor Vref lub driver LED).", 8.5)

# ------------------------------------------------------------------ 8. ADS1115
pdf.add_page()
h1("8. Przetwornik: ADS1115 (TI, 16 bit, I2C)")
p("Zrodlo: TI SBAS444E (Rev. E, grudzien 2024), modul na plytce z PGA i stabilizatorem.", 8.5)
table([
    ["Parametr", "Wartosc", "Uwaga"],
    ["Rozdzielczosc", "16 bitow (bez brakujacych kodow)", "65536 poziomow"],
    ["Kanaly", "4 single-ended / 2 roznicowe", "u nas 4 single-ended, po jednym na kanal"],
    ["Szybkosc", "8 - 860 SPS (domyslnie 128)", "my: 128 SPS w zupelnosci wystarcza"],
    ["Zakres PGA", "+-0,256 V do +-6,144 V", "1 LSB = 7,8 uV przy +-0,256 V"],
    ["Napiecie zasilania", "2,0 - 5,5 V", "zasilamy z 3,3 V ESP32"],
    ["Adres I2C", "0x48 (ADDR do GND)", "0x49/0x4A/0x4B dla kolejnych modulow"],
    ["Prad", "150 uA (praca) / 0,5 uA (power-down)", "mozna usypiac miedzy pomiarami"],
    ["Wejscie max", "GND-0,3 V do VDD+0,3 V", "NIE podawac 5 V na wejscie przy VDD = 3,3 V"],
], [46, 56, 84], size=8.0)

h2("Dobor wzmocnienia (PGA) do naszych sygnalow")
table([
    ["PGA", "Zakres", "1 LSB", "Kiedy uzywac"],
    ["+-0,256 V", "+-256 mV", "7,8 uV", "gdy sygnal < 200 mV - po korekcie Rf"],
    ["+-0,512 V", "+-512 mV", "15,6 uV", "kanaly z Rf = 1 kOhm przy slabszym swietle"],
    ["+-1,024 V", "+-1,024 V", "31,2 uV", "domyslnie dla wszystkich, najbezpieczniej"],
    ["+-2,048 V", "+-2,048 V", "62,5 uV", "gdy sygnal > 1 V (za duze Rf)"],
], [26, 30, 26, 104], size=8.0)
p("Praktyka: zaczynamy od +-1,024 V dla wszystkich kanali, a po pierwszych pomiarach przelaczamy kazdy kanal "
  "na zakres, w ktorym sygnal zajmuje 50-90% skali. To daje 13-15 efektywnych bitow.", 8.5)
p("UWAGA: napiecie na wejsciu ADS1115 nie moze przekroczyc VDD + 0,3 V = 3,6 V przy VDD = 3,3 V. "
  "PGA +-1,024 V obetnie wszystko powyzej 1,024 V, ale obciecie to nie jest zabezpieczenie - "
  "dlatego dioda-klemra BAT85S na wyjsciu TIA zostaje.", 8.5)
p("SPRAWDZENIE TORU SYGNALOWEGO (wer. 4, po korekcie plamek): przy wlasnym Rf na "
  "kazdy kanal mieści sie w swoim zakresie PGA - Ch1 1,60 V na +-2,048 V (78% skali), "
  "Ch2 1,04 V na +-2,048 V (51%), Ch3 0,33 V na +-0,512 V (63%), Ch4 0,19 V na "
  "+-0,256 V (74%). Zakres dobiera firmware automatycznie, wiec jeden Rf wystarcza. "
  "Najwiekszy zapas na offset wzmacniacza (+-4,5 mV) jest na Ch4: 53 mV, czyli 12x "
  "wiecej niz trzeba.", 8.5)

# ------------------------------------------------------------------ 9. PTFE
pdf.add_page()
h1("9. Biala referencja: PTFE (teflon) 4 mm + folia 0,1-0,25 mm")
p("PTFE spiekane jest standardem swiata jako bialy wzorzec odbicia rozproszonego - to ten sam material, "
  "z ktorego robi sie Spectralon (Labsphere). Dane porownawcze producentow:", 8.5)
table([
    ["Material", "Odbicie 400-1500 nm", "Uwaga"],
    ["PTFE spiekane (Spectralon)", "> 99 %", "wzorze laboratoryjny, certyfikowany"],
    ["PTFE spiekane bez certyfikatu", "97 - 99 %", "to wlasnie kupujemy (arkusz 4 mm)"],
    ["Siarczan baru (BaSO4)", "95 - 98 %", "tani, ale higroskopijny - NIE uzywac przy zbozu"],
    ["Bialy papier / karton", "80 - 90 %, nierowno", "nie powtarzalny - odrzucone"],
], [58, 46, 82], size=8.0)
p("Zastosowanie u nas: (1) krazek 4 mm jako 'zero' czyli 100% odbicia - referencja przed kazda seria pomiarowa; "
  "(2) cienka folia jako rozpraszacz (diffuser) na drodze wiazki, mocowana pierscieniem - bez kleju, bo klej "
  "zmienia odbicie i z czasem zolknie.", 8.5)
pdf.set_fill_color(252, 232, 232)
pdf.set_draw_color(180, 30, 30)
pdf.set_font("DejaVu", "B", 8.6)
pdf.multi_cell(0, 4.8,
    "WER. 4 - GRUBOSC ROZPRASZACZA: 0,1-0,25 mm, NIE 1 mm.\n"
    "Zmierzone transmisje PTFE: 0,109 mm -> 42,5 %; 0,259 mm -> 28,2 %; "
    "0,522 mm -> 17,9 %; 1,057 mm -> 9,0 %. Arkusz 1 mm przepuszcza wiec tylko 9 % - "
    "na Ch3 zostaje 1,7 uA z 87,5 uA i kanal przestaje byc uzyteczny. Folia "
    "0,1-0,25 mm daje 28-42 %, czyli 22-33 uA na Ch3.\n"
    "Jesli folia ma tylko rozpraszac wiazke laserowa, to i tak trzeba ja zostawic - "
    "ale wtedy trzeba PRZELICZYC Rf dla Ch3. Rachunek: dokument 03, rozdz. 8.4.",
    border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
h2("Zasady obchodzenia sie z PTFE (potwierdzone w praktyce)")
bullet([
    "Tylko material bialy, nie srutowany, nie barwiony, bez rowkow po cieciu laserowym.",
    "Nie kleic, nie podgrzewac, nie prasowac na goraco - zmienia strukture i odbicie.",
    "Czyscic miekkim pedzelkiem i sprzezone powietrze; tluste plamy zmywac tylko woda z mydlem.",
    "Przechowywac w zamknietym pojemniku (kurz na PTFE to najczestsza przyczyna dryfu zera).",
])

# ------------------------------------------------------------------ 10. soczewka - USUNIETA
h1("10. Soczewka - SPRAWDZONA RAY TRACINGIEM I ODRZUCONA")
p("Poprzednia wersja karty miala soczewke akrylowa fi 25 mm, f = +42 mm (AstroMedia) "
  "jako element zbierajacy swiatlo, z szacunkiem sprawnosci 5%. Ten szacunek byl "
  "zgadywany. Zostal sprawdzony ray tracingiem Monte Carlo (dokumentacja/mc_optyka.py) "
  "i okazal sie 10x zawyzony, a sama soczewka - szkodliwa. Wartosci w tabeli sa "
  "policzone dla plamki fi 30 mm (zalozenie wer. 3) i sluza tylko do POROWNANIA "
  "wariantow miedzy soba. Absolutne sprawnosci dla realnych plamek sa w rozdz. 12.", 8.5)
table([
    ["Wariant", "Zbior [% polkuli]", "Wzgledem samego BPW34"],
    ["samo BPW34, 12,25 mm nad ziarnem", "0,553", "1,00 (odniesienie)"],
    ["+ soczewka f = +42, 10 mm nad ziarnem", "0,477", "0,86"],
    ["+ soczewka f = +25, przy szybie", "0,513", "0,93"],
    ["+ stozek skupiajacy fi 20 -> fi 3,2", "0,689", "1,24"],
    ["+ light guide 8 x 8 x 4 mm", "0,607", "1,10"],
], [74, 46, 52], size=8.0)
p("Dlaczego soczewka nie dziala: plamka na ziarnie ma od fi 9,7 do fi 41,6 mm "
  "na roznych kanalach (rozdz. 12), a detektor 2,65 mm. Zaden z tych przypadkow "
  "nie zmienia wniosku: zeby soczewka "
  "pomogla, musialaby zobrazowac plamke w skali 1:4 do 1:16 - czyli lezec "
  "42 mm od ziarna (swoja ogniskowa) i miec srednice wieksza od plamki. Nasza lezy "
  "10 mm od ziarna, praktycznie na nim, wiec kazdy punkt plamki rozlewa sie po "
  "calej powierzchni soczewki, a detektor 2 mm za nia lapie waski wycinek. To jest "
  "podstawowa zasada etendue: soczewka nie zwieksza strumienia, jesli nie zbiera "
  "wiekszego kata.", 8.5)
pdf.set_fill_color(232, 246, 234)
pdf.set_draw_color(40, 140, 70)
pdf.set_font("DejaVu", "B", 8.8)
pdf.multi_cell(0, 4.8,
    "DECYZJA: soczewka wypada z projektu i z listy zakupowej (-7,99 zl soczewka, "
    "-12,48 zl oprawka). BPW34 montujemy bezposrednio nad oknem, 12,25 mm nad ziarnem, "
    "na osi. Zysk uboczny: cztery kanaly leca pod 45 stopniami i soczewka na osi i tak "
    "zbierala je niesymetrycznie.", border=1, fill=True,
    new_x=XPos.LMARGIN, new_y=YPos.NEXT)

# ------------------------------------------------------------------ 11. pozostale
pdf.add_page()
h1("11. Elementy napedu i zabezpieczen")
table([
    ["Element", "Parametr kluczowy", "Funkcja w ukladzie"],
    ["BC337-40", "NPN, 800 mA, hFE 100-630", "klucz LED Ch1/Ch2 - 5 V, Rc 36 Ohm, Rb 270 Ohm"],
    ["IRLZ44N / IRL540N", "MOSFET logiczny, 100 V, Rds 0,028 Ohm", "klucz Ch4 (300 mA) - 14 mW strat"],
    ["BC547B", "NPN, 100 mA, hFE 200-450", "klucz pomocniczy / sygnalizacja"],
    ["LM317BT", "stabilizator pradowy 1,25 V / R, TO-220", "zrodlo pradowe lasera Ch3 - patrz 11a"],
    ["PR02-15R x2 (15 Ohm, 2 W)", "szeregowo = 30 Ohm", "nastawa pradu lasera: 41,7 mA"],
    ["PR02-22R x2 (22 Ohm, 2 W)", "rownolegle = 11 Ohm, 4 W", "rezystor napedu Ch4 z 5 V (300 mA, 1,0 W)"],
    ["PR01-36R x1 (36 Ohm, 1 W)", "1 W, 0,36 W pracy", "rezystor napedu Ch1/Ch2 (100 mA)"],
    ["RLB0912 (koralik ferrytowy)", "-", "szeregowo z baza kluczy - tlumi dzwonienie"],
    ["BAT85S", "dioda Schottky 30 V / 200 mA", "klamra na wyjsciu TIA - chroni ADS1115 przed przesterowaniem"],
    ["BAT42", "dioda Schottky 30 V / 200 mA (1 szt.)", "2 x w szeregu z laserem, przeciwnej polaryzacji - patrz 11a"],
    ["P-MOSFET AO3401A", "P-kanal, 30 V, 4 A, SOT-23 (1 szt.)", "biegun dodatni zasilania - odwrotna polaryzacja kabla"],
    ["1N4007", "1000 V / 1 A", "zabezpieczenie zasilania"],
    ["L7805ACV", "5 V / 1 A", "stabilizator logiki i wzmacniaczy"],
    ["SS-5GL", "mikroprzelacznik dzwigniowy", "kontrola zamkniecia pokrywy (interlock lasera)"],
    ["DS18B20 (wersja hermetyczna)", "1-Wire, -55..+125 C, +-0,5 C, 12 bit", "temperatura ziarna - patrz 11b"],
    ["R 4,7 kOhm (podciagajacy 1-Wire)", "0,25 W", "wymagany przez DS18B20, bez niego brak odczytu"],
], [40, 62, 84], size=8.0)

h2("11b. Temperatura ziarna - DS18B20 (NOWE w wer. 8b)")
p("DLACZEGO TO DOSZLO: audyt 8.12.2026 wykazal, ze temperatura ziarna nie byla "
  "w projekcie mierzona w ogole. To nie jest przeoczenie kosmetyczne - literatura "
  "mowi, ze ziarno o temperaturze innej niz kalibracyjna daje wynik obarczony "
  "bledem wiekszym niz cala reszta budzetu.", 8.5)
table([
    ["Zrodlo", "Co mowi", "Konsekwencja u nas"],
    ["USDA Handbook 44, 5.57", "zakres min. 10-30 C; poza nim NIE WOLNO pokazywac wyniku",
     "blokada wyniku poza zakresem w firmware"],
    ["Purdue Extension GQ-14", "ziarno >32 C - mierniki nie maja zadnej dokladnosci",
     "powyzej 30 C: ostrzezenie, nie liczba"],
    ["Purdue Extension GQ-14", "gorace ziarno zanizane o 1-2 pkt, az ostygnie",
     "kazdy pomiar wymaga temperatury w zbieranych danych"],
], [50, 68, 68], size=8.0)
p("Czego NIE wiemy: wspolczynnika korekcji temperaturowej dla NASZEGO ukladu "
  "(refleksja 45 mm, 4 kanaly). Nie ma go w zadnej nocie - trzeba wyznaczyc "
  "doswiadczalnie: te same probki w 15 C i 25 C, w etapie kalibracji. "
  "DS18B20 jest po to, zeby te dane w ogole dalo sie zebrac - tak samo jak waga "
  "nie koryguje nasypu, tylko go mierzy.", 8.5)
table([
    ["Parametr DS18B20", "Wartosc", "Zrodlo"],
    ["zakres", "-55 ... +125 C", "nota Maxim 19-7487 Rev. 4"],
    ["dokladnosc", "+-0,5 C w -10..+85 C", "nota"],
    ["rozdzielczosc", "12 bit = 0,0625 C", "nota"],
    ["interfejs", "1-Wire, 1 pin + masa, R 4,7 kOhm", "nota"],
    ["pobor pradu", "~1 uA w spoczynku", "nota"],
    ["obudowa", "MUSI byc hermetyczna (sonda stalowa)", "bo siedzi w ziarnie"],
], [52, 70, 64], size=8.0)
p("MIEJSCE MONTAZU: w ziarnie, ~20 mm gleboko, przy sciance kubka po stronie "
  "przeciwnej do Ch3 - z dala od okna i od diod, zeby nie mierzyl nagrzanej szyby. "
  "Sonda fi 6 mm w kubku fi 80 mm to <1 % przekroju, ale jej objetosc trzeba "
  "odjac przy liczeniu gestosci nasypowej.", 8.5)
box("KOSZT: 8-12 zl (sonda hermetyczna) + 0,05 zl (rezystor). To najmniejszy "
    "koszt w projekcie po diodach BAT42. Za te kwote zamykamy luke, ktora "
    "w literaturze jest opisana jako 'duzy wplyw' i ktora normy USDA wprost "
    "zakazuja ignorowac.", "good")

h2("11a. Zrodlo pradowe lasera - warunki, ktore trzeba spelnic")
p("Schemat POPRAWIONY (wersja 3): 12 V -> LM317 IN; LM317 OUT -> R_nastawczy -> "
  "laser (anoda) -> masa; ADJ podlaczony MIEDZY R a laser. Wtedy LM317 trzyma "
  "1,25 V na rezystorze, a nie na laserze - i prad wynosi I = 1,25 V / 30 Ohm = "
  "41,7 mA niezaleznie od napiecia przewodzenia diody.", 8.5)
p("UWAGA: poprzednia wersja miala 'OUT -> laser -> R -> masa'. To jest blad "
  "elektryczny: LM317 utrzymywalby 1,25 V na laserze, ktory przy 41,7 mA potrzebuje "
  "1,52 V - dioda nigdy by sie nie zalaczyla. Rezystor MUSI byc miedzy OUT i ADJ, "
  "a laser miedzy OUT+ADJ a masa. Poprawione 7.12.2026.", 8.5)
p("Warunki z not LM317 (ST DS0433, TI SLVS044Z, onsemi LM317/D):", 8.5)
table([
    ["Warunek", "Wartosc z noty", "Sprawdzenie dla naszego ukladu"],
    ["Minimalny prad obciazenia", "3,5 mA typ. / 10 mA max", "41,7 mA - z zapasem 4x, OK"],
    ["Minimalny spadek Vin-Vout", "3 V zalecane (2,5 V min.)", "12 V - 2,75 V = 9,25 V, OK"],
    ["Prad pinu ADJ", "50 uA typ. / 100 uA max", "plynie przez R = 30 Ohm -> 3 mV bledu, pomijalny"],
    ["Tolerancja Vref", "1,20 - 1,30 V", "prad 38,5 - 43,3 mA (a nie 41,7) - patrz nizej"],
], [56, 52, 78], size=8.0)
p("Wniosek z ostatniego wiersza: Vref ma rozrzut +-4%, wiec prad lasera bedzie miedzy 38,5 i 43,3 mA, "
  "a moc miedzy 21,7 i 25,7 mW (przy eta 0,82 typ.). Gorna wartosc przekracza 25 mW z noty o 3%. "
  "Ale to jest liczone dla mocy TYPOWEJ - przy egzemplarzu z eta 0,5 mW/mA nawet 43,3 mA da "
  "tylko 11,7 mW. Czyli rozrzut pradu jest drugorzedny wobec rozrzutu sprawnosci diody (2,2x). "
  "Dlatego ALBO dobieramy R "
  "pomiarowo (trymer 22-33 Ohm albo selekcja rezystora), ALBO - lepiej - uzywamy monitor PD do pomiaru "
  "rzeczywistej mocy i zapisujemy wynik w kalibracji. Drugie jest darmowe.", 8.5)
p("Rezystor nastawczy: 41,7 mA przez 30 Ohm = 52 mW. Dwa rezystory PR02 (2 W kazdy) pracuja przy 1,3% "
  "obciazenia - nie grzeja sie i nie dryfuja. Zwykly rezystor 0,25 W tez by wystarczyl mocowo, ale "
  "PR02 ma 250 ppm/K i 500 V izolacji - jest po prostu lepszy.", 8.5)
p("Kondensator na wyjsciu LM317: 1 uF tantalowy lub 25 uF elektrolit (zalecenie noty). Bez niego uklad "
  "moze dzwonic. UWAGA (poprawione w 3. turze): dioda od OUT do IN NIE chroni lasera, "
  "bo laser jest polaczony szeregowo i przy wylaczeniu prad nie ma dokad plynac. "
  "Dioda chroni tylko sam LM317. Laserowi trzeba dwoch diod BAT42 w szeregu, "
  "przeciwnie do kierunku przewodzenia - wtedy indukcyjnosci kabla maja gdzie "
  "oddac energie. To 0,40 zl i jedna pozycja wiecej w BOM.", 8.5)

# ------------------------------------------------------------------ 12. budzet optyczny
pdf.add_page()
h1("12. Budzet optyczny - policzony od podstaw")
p("Ten rozdzial byl poprawiany CZTERY razy i kazdym razem zawieral blad. Wersja 1: "
  "fotoprad 1-4 nA i Rf 10-100 MOhm (blad o 5-6 rzedow wielkosci). Wersja 2: sprawnosc "
  "zbioru 5% (zawyzenie 10x, sprawdzone ray tracingiem - rozdz. 10). Wersja 3: poprawne "
  "Monte Carlo, ale plamka fi 30 mm dla wszystkich kanalow - a taka plamka nie istnieje "
  "(rozdz. 9 dokumentu 03). Wersja 4: realne katy wiazek z not, ale droga swiatla "
  "12,00 mm zamiast 12,25 mm i osobny Rf na kanal, ktory okazal sie niepotrzebny. "
  "Wersja 5, ponizej, uzywa geometrii policzonej warstwa po warstwie i jednego Rf. "
  "Model optyczny: Kubelka-Munk, szczegoly w dokumentach 02 i 03.", 8.5)

h2("Krok 1 - ile swiatla wychodzi ze zrodla (przy naszej nastawie)")
table([
    ["Kanal", "Element", "Prad napedu", "Moc optyczna"],
    ["Ch1", "TSHF5410 890 nm", "100 mA", "50 mW"],
    ["Ch2", "TSAL6400 940 nm", "100 mA", "40 mW"],
    ["Ch3", "LCU982561A 975 nm", "41,7 mA", "24,3 mW"],
    ["Ch4", "LED 3W 3535 1040 nm", "300 mA", "55 mW (karta sklepu, 300/700)"],
], [20, 62, 40, 64], size=8.0)

h2("Krok 2 - ile wraca do fotodiody (WER. 6 - PO POPRAWCE OPTYKI)")
box("UWAGA: ten krok zostal PRZELICZONY OD ZERA w turze 55. Poprzednia "
    "wersja (sprawnosc 0,932 %, fotoprad 69 uA) opierala sie na wzorze, "
    "ktory zaklada ROWNOMMIERNE oswietlenie plamki. Dioda swieci kosinusowo, "
    "wiec poprawny wzor to eta = rho*T*A/(3*pi*h^2), czyli 3x mniej. "
    "Dodatkowo stary rachunek zakladal diode NA OSI detektora, a obudowa "
    "(dokument 01) ma diody na okregu - i to na okregu R = 33-34 mm, ktory "
    "traci 89 % swiatla na ramce okna.\n\n"
    "Po przebudowie (pierscien R = 10 mm, okno fi 40 mm) fotoprady sa "
    "82,1 / 63,8 / 87,5 / 13,7 uA - po poprawce gestosci ziarna (tura 56) "
    "z 1,5 rzedu wielkosci zapasu SNR. Szczegoly: dokument 03 rozdz. 9.3.",
    "bad")
table([
    ["Kanal", "Dioda", "Kat", "Sprawnosc", "Moc", "Fotoprad", "U @ 4,7k"],
    ["Ch1", "TSHF5410 890 nm", "+-27 st.", S.sprawnosc("Ch1"), "53,0 mW", S.I("Ch1"), S.U("Ch1")],
    ["Ch2", "TSAL6400 940 nm", "+-25 st.", S.sprawnosc("Ch2"), "40,0 mW", S.I("Ch2"), S.U("Ch2")],
    ["Ch3", "LCU982561A 975 nm", "13/35 st.", S.sprawnosc("Ch3"), "23,0 mW", S.I("Ch3"), S.U("Ch3")],
    ["Ch4", "LED 3W 1050 nm", "+-60 st.", S.sprawnosc("Ch4"), "55,0 mW", S.I("Ch4"), S.U("Ch4")],
], [16, 46, 22, 26, 22, 24, 22], size=8.0)
p("Dlaczego Ch3 ma najwieksza sprawnosc: wiazka lasera jest waska (13 x 35 st.), "
  "wiec swiatlo pada blisko detektora i nie ucieka na ramke okna. Diody LED "
  "o szerokich wiazkach placa za to nizsza sprawnoscia - ale i tak maja "
  "wieksza moc calkowita, wiec fotoprady wychodza podobne.", 8.4)
p("Sprawdzenie metoda: trzy niezalezne rachunki (Monte Carlo foton po fotonie, "
  "calka po siatce punktow ziarna, analityka dla przypadku osiowego) zgadzaja "
  "sie do 1,2 %. Kontrola samego silnika: dla zrodla na osi Monte Carlo daje "
  "0,4904 %, a wzor zamkniety 0,4965 % - roznica 1,2 %, czyli mniej niz blad "
  "statystyczny. Wszystko w dokumentacja/optyka_mc.py.", 8.4)

h2("Krok 3 - dobor rezystora sprzezenia")
p("JEDEN rezystor sprzezenia 4,7 kOhm na wszystkie cztery kanaly. Rozne "
  "poziomy sygnalu zalatwia przelaczanie zakresu PGA w ADS1115. Po poprawce "
  "optyki wystarcza JEDEN zakres +-0,512 V dla wszystkich kanalow - sygnaly "
  "zajmuja 25-51 % skali.", 8.4)
table([
    ["Kanal", "Fotoprad", "Rf", "Napiecie", "% skali +-0,512 V", "SNR (1 %)"],
    ["Ch1 890 nm", S.I("Ch1"), "4,7 kOhm", S.U("Ch1"), S.proc_FS("Ch1"), S.snr("Ch1")],
    ["Ch2 940 nm", S.I("Ch2"), "4,7 kOhm", S.U("Ch2"), S.proc_FS("Ch2"), S.snr("Ch2")],
    ["Ch3 975 nm", S.I("Ch3"), "4,7 kOhm", S.U("Ch3"), S.proc_FS("Ch3"), S.snr("Ch3")],
    ["Ch4 1050 nm", S.I("Ch4"), "4,7 kOhm", S.U("Ch4"), S.proc_FS("Ch4"), S.snr("Ch4")],
], [30, 26, 24, 26, 42, 24], size=8.0)
p("Zapas 25-51 % skali zostawia miejsce na rozrzut mocy diod (+-20 % wedlug "
  "not) i na wzorzec PTFE, ktory jest ok. 1,4x jasniejszy od ziarna. Najgorszy "
  "kanal (Ch4) ma SNR 24, czyli 27,6 dB - nadal zapas nad bledem "
  "probkowania ziarna (1,2 pkt proc. wilgotnosci), ale Ch4 jest "
  "najslabszym ogniwem toru i nie nadaje sie na wzorzec mocy lasera.", 8.4)
p("Dlaczego NIE 10 ani 100 MOhm: najwiekszy fotoprad to 82,1 uA (Ch1). Na "
  "10 MOhm daloby to 556 V, na 100 MOhm 5,6 kV. Wzmacniacz bylby zatkany przy "
  "pierwszym pomiarze. Rezystory 10 MOhm i 100 MOhm nie sa potrzebne.", 8.4)
p("Kondensator kompensacyjny: dla Rf 4,7 kOhm i C_in = 70 pF wymagane "
  "Cf,min = 60,7 pF (wzor z rozdz. 2). Przyjmuje 220 pF - daje pasmo 154 kHz, "
  "czyli i tak 1200x wiecej niz potrzeba (ADC probkuje 128 razy na sekunde), "
  "a tnie szum 4,9x.", 8.4)

h2("Krok 4 - stabilnosc wzmacniacza (krok, ktorego wczesniej nie bylo)")
p("Wzmacniacz transimpedancyjny z BPW34 (C = 70 pF przy 0 V) wymaga kondensatora "
  "kompensacyjnego, inaczej dzwoni. Warunek: Cf >= sqrt(C_in / (2 pi Rf GBW)). Dla LMC6482 "
  "(GBW ~1,2 MHz — szacunek dla zasilania 5 V; noty TI: 1,0 MHz @ 3 V, 1,5 MHz @ 15 V) i Rf = 4,7 kOhm wychodzi Cf,min = 60,7 pF ze wzoru TI "
  "(dokladniejszy) albo 44,4 pF z uproszczonego sqrt(Ct/(2pi Rf GBW)). Wiazacy jest "
  "wzor TI, wiec przyjmuje sie 220 pF na "
  "wszystkich kanalach, co daje pasmo 154-301 kHz - nadal 1200-2300x wiecej niz potrzeba "
  "(ADC probkuje 128 razy na sekunde), a tnie szum 4,9x.", 8.5)
table([
    ["Rf", "Cf,min", "Cf przyjete", "Pasmo f-3dB", "Uwaga"],
    ["4,7 kOhm (jeden, wspolny)", "60,7 pF", "220 pF", "154 kHz", "3,6x zapasu, wszystkie 4 kanaly"],
], [40, 28, 28, 32, 44], size=8.0)
p("Na plytce jest JEDEN rezystor Rf i JEDEN kondensator Cf. To prostsze "
  "niz wer. 3 (cztery pary) i odporniejsze na pomylke przy montazu.", 8.5)
p("Na plytce: cztery pady C0G 0 / 10 / 22 / 47 pF plus 220 pF na stale. To 0,60 zl "
  "i ochrona przed zamawianiem plytki drugi raz. Wczesniej w karcie bylo 'Cf = 2,2 pF', "
  "co jest 18x za malo dla Rf = 4,7 kOhm - kondensator 2,2 pF dawalby dzwonienie na "
  "kazdym zboczu sygnalu.", 8.5)

# ------------------------------------------------------------------ 12a. gestosc nasypowa
h1("12a. Ograniczenie, ktorego nie da sie obejsc elektronika")
p("To najwazniejszy rozdzial w calej karcie. Rozproszenie swiatla w ziarnie zalezy od tego, jak gesto "
  "ziarno lezy w kubku. Roznica miedzy 'nasypane z gory' a 'lekko przyklepane' to realnie +-15%.", 8.5)
table([
    ["Gestosc nasypowa (S)", "R przy 975 nm, 16% m.c.", "Wynik, jaki pokaze czujnik", "Blad"],
    ["1,7 /cm (luzno)", "0,616", "18,8% m.c.", "+2,8 pkt"],
    ["2,0 /cm (wzorzec)", "0,639", "16,0% m.c.", "0,0 pkt"],
    ["2,3 /cm (ubite)", "0,658", "13,9% m.c.", "-2,1 pkt"],
], [40, 46, 52, 30], size=8.0)
h2("Dlaczego kanal referencyjny tego nie naprawia")
pdf.set_font("DejaVu", "", 8.5)
for t in ["F(R) = K / S, gdzie K = 2 x alpha_wody x v_woda.",
          "Dla dwoch dlugosci fal pochlanianych przez TEN SAM absorbent (wode):",
          "        F(975) / F(1040) = alpha(975) / alpha(1040) = 3,047  (stala!)",
          "S sie skraca, ale alpha tez - zostaje liczba niezalezna od S i od wilgotnosci.",
          "Sprawdzone numerycznie dla S = 1,7 / 2,0 / 2,3 i m.c. = 16% / 20%: za kazdym razem 3,04710."]:
    pdf.multi_cell(0, 4.6, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(2)
p("WNIOSEK: zaden stosunek dwoch kanalow wodnych nie mierzy wilgotnosci. Ratunkiem nie jest elektronika, "
  "tylko procedura i - docelowo - druga fotodioda.", 8.5)
h2("Co dziala: wskaznik WI = R(890) / R(975)")
p("Ziarno ma tez sucha mase (bialka, skrobia), ktora absorbuje niezaleznie od wody. "
  "Model z tym wkladem (alpha_dry = 0,03 1/cm) daje wskaznik WI = R(890)/R(975) "
  "rosnacy monotonicznie z wilgotnoscia. Do tury 56 stal tu wniosek, ze to "
  "wystarcza, zeby uzyc Ch1 jako referencji rozpraszania. Ten wniosek jest "
  "BLEDNY - ponizej jest poprawka i dowod.", 8.5)

box("POPRAWKA (tura 56) - TU BYL NAJGORSZY BLAD W CALEJ DOKUMENTACJI.\n\n"
    "Stalo tu: 'WI rosnie monotonicznie z wilgotnoscia, a jego czulosc na "
    "ubicie jest 4,4x mniejsza niz na wilgotnosc, dlatego Ch1 (890 nm) "
    "nadaje sie na referencje rozpraszania'.\n\n"
    "DLACZEGO TO JEST BLEDNE: stosunek sygnalu do zaklocenia to nie to samo, "
    "co niezaleznosc. WI ZALEZY od S (policzone: S 1,6 -> WI 1,3118, "
    "S 2,4 -> WI 1,2499). Jesli WI zalezy od S, to nie jest referencja S - "
    "jest jeszcze jednym pomiarem tej samej kombinacji.\n\n"
    "Prawdziwa liczba: 4,21x, nie 4,4x (drobnica, ale falszywa).\n\n"
    "CO GORSZA, przy zalozeniu bez suchej masy (alpha_dry = 0) uklad jest "
    "DOKLADNIE zdegenerowany: probka 12,8 % przy S = 1,6 daje identyczny "
    "wektor czterech refleksji co probka 20 % przy S = 2,5 (dokument 05, "
    "rozdz. 1). Sucha masa ratuje uklad przed dokladna degeneracja, ale "
    "zostawia uwarunkowanie 114 - szum jest mnozony 110x, a sam dryft zrodel "
    "daje +-7,6 pkt proc. wilgotnosci.", "bad")

table([
    ["Zaklocenie / sygnal", "Zmiana WI", "Stosunek"],
    ["Gestosc nasypowa S 1,7 -> 2,3", "3,52%", "1x"],
    ["Wilgotnosc 10% -> 25% m.c.", "14,81%", "4,21x"],
], [76, 40, 40], size=8.0)
p("Powyzsza tabela jest poprawna liczbowo i nadal mylaca: 4,21x mowi tylko, "
  "ze sygnal jest wiekszy od zaklocenia. Nie mowi, ze da sie je ROZDZIELIC. "
  "Zeby rozdzielic, potrzebna jest druga zmienna niezalezna - a nie ma jej "
  "ani w czterech kanalach, ani w ich stosunkach.", 8.5)

bullet([
    "WI = R(890)/R(975) NIE jest referencja rozpraszania - zalezy od S.",
    "Ch1 (890 nm, absorpcja wody 13% szczytu) jest najslabiej czuly na wode, "
    "ale to nie czyni go referencja upakowania.",
    "Ch4 sluzy do korekcji DRYFU MOCY zrodel (monitor), nie do normalizacji wilgotnosci.",
    "Procedura: kubek napelniac z ustalonej wysokosci 2-3 cm, nie stukac, nie ubic, zgarniac linialem.",
    "NOWE (tura 56): zwazyc probe i zmierzyc objetosc kubka -> gestosc nasypowa "
    "jest DRUGA zmienna niezalezna. Bez tego kalibracja da falszywie dobry wynik "
    "na zbiorze treningowym i rozsypie sie w terenie.",
])

# ------------------------------------------------------------------ 12b. oczekiwana dokladnosc
h1("12b. Oczekiwana dokladnosc - bez obiecywania")
table([
    ["Uklad odniesienia (literatura)", "Proba", "Dokladnosc"],
    ["dOD 970-900 nm, filtr", "pojedyncze orzeszki ziemne", "0,7 pkt m.c."],
    ["Transmisja NIR + PLS 900-1050 nm", "cale ziarno pszenicy", "0,34 pkt m.c."],
    ["Filtr 970 nm + PLS", "pojedyncze ziarna pszenicy", "~1,0 pkt m.c."],
    ["NASZ: 4 kanaly, refleksja, kubek ok. 200 g", "srednia z ok. 200 g ziarna", "patrz nizej"],
], [70, 56, 60], size=8.0)
table([
    ["Skladnik bledu", "Wielkosc", "Czy da sie zmniejszyc"],
    ["Gestosc nasypowa / ubicie", "+-3,7 pkt (bylo 1,0-2,5)", "TAK - WAGA + objetosc kubka"],
    ["Niejednorodnosc probki", "+-0,5 pkt", "TAK - wieksza probka, mieszanie"],
    ["Dryf mocy zrodel", "+-0,2 pkt", "TAK - korekcja z monitor PD"],
    ["Dryf temperatury", "+-0,1 pkt", "NIE - pomijalny"],
    ["Szum i rozdzielczosc ADS1115", "+-0,02 pkt", "NIE - pomijalny"],
    ["Blad wzorca suszarkowego", "+-0,2 pkt", "NIE - granica odniesienia"],
], [62, 46, 78], size=8.0)
p("REALNA OCENA (poprawiona w turze 56): +-0,31 pkt proc. Z WAGA i kompensacja "
  "dryftu zrodel; bez wagi +-0,8 do +-3,7 pkt, bo upakowanie wchodzi w wynik "
  "jako wilgotnosc. Powtarzalnosc przy tej samej procedurze ok. +-0,3 pkt. "
  "Nie obiecywac +-0,1 pkt - to wymaga monochromatora i PLS na ponad 100 probkach. "
  "Dla decyzji o dosuszeniu +-0,5 pkt jest w pelni wystarczajace: norma handlowa "
  "dla pszenicy to 14,5%, a suszarnia pracuje z tolerancja +-0,5 pkt.", 8.5)

# ------------------------------------------------------------------ 12c. grubosc warstwy
h1("12c. Grubosc warstwy ziarna - ile naprawde trzeba nasypac")
p("W poprzedniej wersji bylo 'warstwa >= 40 mm = optycznie nieskonczona'. To bylo prawda "
  "liczbowa, ale z niewlasciwego powodu: wynikalo z PRZYJETEGO wspolczynnika rozpraszania "
  "S = 2,0/cm, a nie z pomiaru. Literatura jest inna i trzeba ja znac:", 8.5)
table([
    ["Zrodlo", "Glebokosc wnikania", "Wymagana warstwa (3x)", "Dotyczy"],
    ["Laborde 2020, maka pszenna", "1,80 mm", "5,4 mm", "proszek 5-20 um"],
    ["Podreczniki NIR, proszek", "1-3 mm", "3-10 mm", "proszek, tablet"],
    ["Model Kubelka-Munk, S = 2,0/cm", "14,4 mm", "43 mm", "LUZNE ziarno 3-4 mm"],
], [76, 34, 36, 52], size=8.0)
p("Dlaczego az taka roznica: maka to czastki 5-20 um, ktore rozpraszaja bardzo mocno "
  "(krotka droga, plytkie wnikane). Luzne ziarno to kule 3-4 mm z 40% objetosci powietrza "
  "miedzy nimi - rozpraszanie jest slabsze, a swiatlo idzie glebiej. Model dla luznego "
  "ziarna nie jest w literaturze opublikowany, wiec S przyjalem ostroznie.", 8.5)
box_green = ("WNIOSEK: kubek 50 mm spelnia OBA warunki z zapasem (43 mm i 5,4 mm). "
             "Minimum sensowne to 30 mm. Warstwa 20 mm jest niedopuszczalna. "
             "Dobra wiadomoscia: fotoprad NIE zalezy od S - refleksja R_inf zalezy tylko "
             "od stosunku K/S - wiec sprawnosc zbioru i fotoprad zostaja bez zmian.")
pdf.set_font("DejaVu", "", 8.5)
pdf.set_fill_color(228, 244, 234)
pdf.multi_cell(0, 4.6, box_green, border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(2)


# ------------------------------------------------------------------ 13. zrodla
pdf.add_page()
h1("13. Zrodla danych (noty i opracowania)")
pdf.set_font("DejaVu", "", 7.4)
srcs = [
    "BPW34 (Vishay 81521): https://www.vishay.com/docs/81521/bpw34.pdf",
    "TSHF5410 (Vishay 91000): https://docs.rs-online.com/6910/0900766b80dea0d9.pdf",
    "TSAL6400 (Vishay 81011 Rev.2.1): https://www.vishay.com/docs/81011/tsal6400.pdf",
    "LCU982561A (Laser Components Ver.02): https://www.tme.eu/Document/105ab120321df155c55089fb75f910ae/LCU982561A.pdf",
    "LCU98A071A (Laser Components Ver.03, poprzedni): https://www.tme.eu/Document/cf2888a414c48d92c06a91d978b655ff/lcu98a071a-d-h-laser-diode.pdf",
    "alpha_w wody (Irvine & Pollack 1968): https://omlc.org/spectra/water/data/irvine68.txt",
    "alpha_w 970-995 nm (Deng Ruru 2012): https://www.ygxb.ac.cn/rc-pub/front/front-article/download/10656868/",
    "Penuelas 1993, WI = R890/R975: https://doi.org/10.1080/01431169308954010",
    "LM317 (ST DS0433): https://www.st.com/resource/en/datasheet/lm217.pdf",
    "LM317 (TI SLVS044Z): https://www.ti.com/lit/ds/symlink/lm317.pdf",
    "PR01/02/03 rezystory mocy (Vishay 28729): https://www.vishay.com/docs/28729/pr010203.pdf",
    "GMKJ GT-3535R1030 (chip 3W 1030-1050): made-in-china.com, Shenzhen Guangmai Electronics",
    "Dioda 3W 1030-1050 nm (oferta): https://allegro.pl/oferta/dioda-led-3w-smd-3535-ir-1030-1050-nm-pcb-12895153657",
    "Monte Carlo optyki (wlasny skrypt): dokumentacja/mc_optyka.py (400 000 promieni)",
    "Etendue / zasada zachowania - Wolfram: https://scienceworld.wolfram.com/physics/Etendue.html",
    "LMC6482 (TI Rev.G): https://static.chipdip.ru/lib/660/DOC047660210.pdf",
    "LMC6482 (TI karta produktu): https://www.ti.com/product/LMC6482",
    "ADS1115 (TI SBAS444E): https://www.ti.com/lit/ds/symlink/ads1115.pdf",
    "USP <1119> NIR spectrophotometry: http://ftp.uspbpep.com/v29240/usp29nf24s0_c1119.html",
    "USP <1856> NIR theory (grubosc probki): https://trungtamthuoc.com/pdf/near-infrared-spectroscopy-theory-and-practice.pdf",
    "NIR - grubosc probki, 'infinite thickness': https://analyticaltoxicology.com/en/near-infrared-nir-spectroscopy/",
    "Optimisation of sample presentation (Foss, 1998): ResearchGate 13574801",
    "A REVIEW OF FT-IR DIFFUSE REFLECTION SAMPLING: https://mmrc.caltech.edu/FTIR/Literature/",
    "NIST HB44 5.56(a) - wilgotnosciomierze (min. probka 100 g): https://www.nist.gov/system/files/documents/2017/12/07/5-56a-18-hb44-final.pdf",
    "NIST HB44 5.57 - analizatory NIR: https://www.nist.gov/system/files/documents/2025/12/30/5-57-26-HB44-20251210.pdf",
    "Czujnik NIR pszenica (okno 20 mm, 45 st.): https://pmc.ncbi.nlm.nih.gov/articles/PMC9120668",
    "Czujnik ryz 1450 nm (sonda 3D): https://www.mdpi.com/2076-3417/9/8/1654",
    "Czujnik gleby NIR (6 LED 45 st., 15 mm): https://cawr.cau.edu.cn/",
    "Politechnika Koszalinska - czujnik wilgotnosci ziarna NIR: https://ir.ptir.org/artykuly/pl/115/IR(115)_2564_pl.pdf",
    "PTFE bialy wzorzec (Thunder Optics): https://thunderoptics.fr/product/white-reference/",
    "Spectralon 99% (Edmund): https://www.govolition.com/product/V41-13-512",
    "EN 60825-1 - etykiety i interlocki: https://www.lasermet.com/blog/laser-warning-labels-requirements/",
    "Forum: matowy PLA do optyki: https://forum.microlist.org/t/3d-printing-materials-suitable-for-optical-components/1454",
    "Forum: baffle '3 odbicia' (stray light): http://www.photomacrography.net/forum/viewtopic.php?t=31752",
    "Forum: PETG-CF matowy, gwinty jako baffle: https://www.cloudynights.com/forums/topic/704315/",
    "Forum: przeciek swiatla miedzy LED - czarna folia: https://www.elektroda.pl/rtvforum/topic2727725.html",
]
for s in srcs:
    pdf.multi_cell(0, 4.0, s, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(0.4)

pdf.output(OUT)
print("OK ->", OUT)
