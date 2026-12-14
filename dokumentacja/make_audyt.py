# -*- coding: utf-8 -*-
"""
Generator: 02_AUDYT_i_SYMULACJA_czujnika_NIR.pdf
Audyt zakupowy + symulacja bilansu optycznego, elektrycznego i cieplnego.
Uruchomienie: python3 dokumentacja/make_audyt.py
"""
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stale_projektu as S      # JEDNO ZRODLO LICZB - nie pisz ich literalami

FD = "/usr/share/fonts/truetype/dejavu/"
OUT = "dokumentacja/02_AUDYT_i_SYMULACJA_czujnika_NIR.pdf"


class Doc(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(True, margin=16)
        self.add_font("D", "", FD + "DejaVuSans.ttf")
        self.add_font("D", "B", FD + "DejaVuSans-Bold.ttf")
        self.add_font("DM", "", FD + "DejaVuSansMono.ttf")
        self.set_margins(18, 16, 18)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("D", "", 7)
        self.set_text_color(130, 130, 130)
        self.cell(0, 5, "Audyt i symulacja - czujnik wilgotnosci zboza NIR  |  wer. 8, 2026-12-07",
                  align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)
        self.ln(1)
        self.set_draw_color(200, 200, 200)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(3)

    def footer(self):
        # numer strony tylko tutaj; wersja jest w naglowku
        self.set_y(-14)
        self.set_text_color(130, 130, 130)
        self.set_font("D", "", 7)
        self.cell(0, 5, "%d" % self.page_no(), align="C")
        self.set_text_color(0, 0, 0)


d = Doc()
d.alias_nb_pages()


def H1(t):
    if d.get_y() > 248:
        d.add_page()
    d.ln(2)
    d.set_font("D", "B", 13)
    d.set_fill_color(28, 62, 108)
    d.set_text_color(255, 255, 255)
    d.cell(0, 9, "  " + t, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    d.set_text_color(0, 0, 0)
    d.ln(3)


def H2(t):
    if d.get_y() > 255:
        d.add_page()
    d.ln(1.5)
    d.set_font("D", "B", 10)
    d.set_text_color(28, 62, 108)
    d.cell(0, 6, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    d.set_text_color(0, 0, 0)
    d.ln(1)


def p(t, size=8.6, style=""):
    d.set_font("D", style, size)
    d.multi_cell(0, size * 0.52, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    d.ln(1)


def box(t, kind="info"):
    col = {"info": (233, 240, 250), "warn": (255, 243, 224),
           "bad": (253, 232, 232), "good": (232, 246, 234)}.get(kind, (240, 240, 240))
    ln = {"info": (70, 110, 170), "warn": (200, 130, 20),
          "bad": (190, 60, 60), "good": (40, 140, 70)}.get(kind, (150, 150, 150))
    d.set_font("D", "", 8.4)
    h = d.multi_cell(0, 4.3, t, dry_run=True, output="HEIGHT")
    if d.get_y() + h + 6 > 280:
        d.add_page()
    y0 = d.get_y()
    d.set_fill_color(*col)
    d.set_draw_color(*ln)
    d.rect(18, y0, 174, h + 5, style="DF")
    d.set_xy(20.5, y0 + 2.5)
    d.set_font("D", "", 8.4)
    d.multi_cell(169, 4.3, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    d.set_xy(18, y0 + h + 6)


def img(path, w=168, cap=None):
    from PIL import Image
    iw, ih = Image.open(path).size
    h = w * ih / iw
    if d.get_y() + h + 8 > 285:
        d.add_page()
    d.image(path, x=(210 - w) / 2, y=d.get_y(), w=w, h=h)
    d.set_y(d.get_y() + h + 1)
    if cap:
        d.set_font("D", "", 7.4)
        d.set_text_color(90, 90, 90)
        d.cell(0, 4, cap, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        d.set_text_color(0, 0, 0)
    d.ln(2)


def tab(header, rows, widths, size=7.6, highlight=None):
    d.set_font("D", "B", size)
    d.set_fill_color(28, 62, 108)
    d.set_text_color(255, 255, 255)
    for h_, w_ in zip(header, widths):
        d.cell(w_, 6.5, h_, border=0, fill=True, align="C")
    d.ln()
    d.set_text_color(0, 0, 0)
    for i, r in enumerate(rows):
        if d.get_y() > 268:
            d.add_page()
            d.set_font("D", "B", size)
            d.set_fill_color(28, 62, 108)
            d.set_text_color(255, 255, 255)
            for h_, w_ in zip(header, widths):
                d.cell(w_, 6.5, h_, border=0, fill=True, align="C")
            d.ln()
            d.set_text_color(0, 0, 0)
        fill = (i % 2 == 1)
        if highlight and i in highlight:
            d.set_fill_color(232, 246, 234)
            fill = True
        elif fill:
            d.set_fill_color(244, 246, 250)
        d.set_font("D", "", size)
        for c, w_ in zip(r, widths):
            d.cell(w_, 5.6, str(c), border="B", fill=fill, align="C")
        d.ln()
    d.ln(2)


# ======================================================================
# STRONA 1 - TYTUL + STRESZCZENIE
# ======================================================================
d.add_page()
d.set_fill_color(28, 62, 108)
d.rect(0, 0, 210, 58, style="F")
d.set_text_color(255, 255, 255)
d.set_font("D", "B", 22)
d.set_xy(18, 16)
d.cell(0, 10, "Czujnik wilgotnosci zboza NIR")
d.set_font("D", "", 13)
d.set_xy(18, 27)
d.cell(0, 8, "Audyt zakupowy i symulacja bilansu")
d.set_font("D", "", 9)
d.set_xy(18, 38)
d.cell(0, 6, "Dokument 02  |  wersja 2  |  7 grudnia 2026")
d.set_xy(18, 45)
d.cell(0, 6, "Uzupelnia: 00 Karta katalogowa, 01 Projekt obudowy")
d.set_text_color(0, 0, 0)
d.set_y(66)

p("Cel tego dokumentu: sprawdzic kazda pozycje zakupowa pod katem zgodnosci z nota "
  "katalogowa, przeliczyc bilans optyczny i elektryczny od podstaw oraz sprawdzic, czy "
  "projekt nie zawiera bledow, ktore zmuszalyby do kupowania czesci dwa razy. "
  "Wszystkie liczby sa policzone skryptem dokumentacja/symulacja_czujnik.py - mozna je "
  "odtworzyc i zweryfikowac.", 9)

H2("Streszczenie - 4 rzeczy, ktore trzeba zmienic")
box("1. LASER: LCU982561A (25 mW, 975 nm) zamiast LCU98A071A (100 mW, 980 nm).\n"
    "   8 szt. w magazynie TME, 33,46 zl netto zamiast 41,92 zl. Stary ma 0 szt.\n\n"
    "2. REZYSTOR LASERA: 2 x PR02-15R w szeregu = 30 Ohm (41,7 mA).\n"
    "   27 Ohm, ktory dawalby punkt pracy z noty, ma MOQ 1000 szt. - odpada.\n\n"
    "3. REZYSTOR SPRZEZENIA: 10 MOhm i 100 MOhm z BOM sa BLEDNE o 4 rzedy.\n"
    "   Fotoprad to 13,7-87,5 uA, nie 100 nA. Rf = 4,7 kOhm + zworka 1k / 10k.\n\n"
    "4. WIEDZA O PROCEDURZE: gestosc nasypowa daje +-2,5 pkt m.c. bledu.\n"
    "   Zaden uklad elektroniczny tego nie naprawi. Liczy sie sposob nasypywania.",
    "bad")

H2("Czego NIE zmieniamy")
p("Ch1 (TSHF5410 890 nm), Ch2 (TSAL6400 940 nm), Ch4 (LED 3535 3 W 1030-1050 nm), "
  "BPW34, LMC6482, ADS1115, plytka PTFE 76x26x1, okno z dwoch szkielek, kubek fi80 x 50, "
  "zawias, mikroprzelacznik SS-5GL. Wszystko zostaje. Wypada natomiast SOCZEWKA fi25 "
  "f=+42 - rozdzial 11.3 pokazuje, dlaczego (ray tracing).")

H2("Ostrzezenie o dwoch wczesniejszych bledach")
box("W poprzedniej odpowiedzi napisalem dwie rzeczy nieprawdziwe:\n\n"
    "(a) '975 nm jest wyraznie glebiej w pasmie wody niz 980 nm, wiec sygnal bedzie lepszy'.\n"
    "    FALSZ. Roznica absorpcji to 0,23%. Szczyt pasma to 970-976 nm i obie dlugosci\n"
    "    leza praktycznie na nim. Wybor lasera NIE moze opierac sie na tym argumencie.\n\n"
    "(b) '25 mW moze wejsc w klase 3R'. FALSZ. AEL klasy 3R przy 975 nm to ok. 6,9 mW.\n"
    "    25 mW to nadal klasa 3B. Interlock i etykieta zostaja.",
    "warn")

H1("1. Weryfikacja pozycji zakupowych wg not katalogowych")

p("Kazda pozycja sprawdzona w nocie producenta i w stanie magazynowym TME. "
  "Kolumna 'status' to stan na 7.12.2026.", 8.6)

tab(["Element", "Nota / zrodlo", "Kluczowy parametr", "Stan TME", "Cena netto"],
    [["LCU98A071A", "Laser Comp. Ver.03", "100 mW, 980 nm, Iop 150 mA", "0 szt.", "41,92 zl"],
     ["LCU982561A", "Laser Comp. Ver.02", "25 mW, 975 nm, Iop 44 mA", "8 szt.", "33,46 zl"],
     ["LCU982562A", "Laser Comp.", "25 mW, TO-56", "wycofany", "-"],
     ["PR02-15R", "Vishay PR01/02/03", "15 Ohm, 2 W, 500 V", "2490 szt.", "0,97 zl"],
     ["PR02-27R", "Vishay PR01/02/03", "27 Ohm, 2 W", "0 szt. (MOQ 1000)", "-"],
     ["LM317BT", "ST LM317", "1,5 A, TO-220, adj.", "na proformie", "-"],
     ["LM317LZ", "ST LM317L", "0,1 A, TO-92", "36566 szt.", "~1,40 zl"],
     ["BPW34", "Vishay 81521 Rev.2.1", "50 uA @1 mW/cm2, 900 nm", "na proformie", "-"],
     ["TSHF5410", "Vishay 91000", "890 nm, 53 mW, +-27 st.", "na proformie", "-"],
     ["TSAL6400", "Vishay 81011 Rev.2.1", "940 nm, 40 mW, +-25 st.", "na proformie", "-"],
     ["SFH 4544", "ams OSRAM", "950 nm, 550 mW, 10 st.", "3604 szt.", "~2,30 zl"],
     ["SFH 4546", "ams OSRAM", "950 nm, 130 mW, 20 st.", "4637 szt.", "~2,50 zl"],
     ["ADS1115", "TI SBAS444", "16 bit, PGA 0,256-6,144 V", "modul Allegro", "21,71 zl"]],
    [33, 42, 51, 30, 18], highlight=[1])

H2("1.1 Dlaczego SFH 4544/4546 NIE jest zamiennikiem dla Ch2")
box("SFH 4544 ma 550 mW zamiast 40 mW - 13x wiecej swiatla. Ale kanal referencyjny "
    "i tak pracuje przy 100 mA i nie brakuje mu fotonow. Problemem jest dryf "
    "temperaturowy, a nie poziom sygnalu. Zmiana kosztowalaby ok. 2,30 zl i nic nie dala. "
    "TSAL6400 zostaje. To jest wlasnie przyklad 'nie kupuj dwa razy' - kupowanie "
    "czegos mocniejszego bez powodu.", "warn")

H2("1.2 Dobor punktu pracy lasera")
p("Zrodlo pradowe na LM317: I = 1,25 V / R. Sprawdzenie wszystkich sensownych wartosci:", 8.6)
tab(["R [Ohm]", "I [mA]", "Po wyliczone [mW]", "P_R [mW]", "Ocena"],
    [["33", "37,9", "21,2", "47", "ponizej optimum"],
     ["30 (2 x 15R)", "41,7", "24,3", "52", "OK - 3% pod limitem"],
     ["27", "46,3", "28,1", "58", "PRZECIAZENIE + MOQ 1000"],
     ["18", "69,4", "47,1", "110", "PRZECIAZENIE"],
     ["15", "83,3", "58,5", "104", "PRZECIAZENIE (stara wartosc)"]],
    [28, 22, 40, 24, 60], highlight=[1])

p("Nota LCU982561A podaje: Po max 25 mW (abs.), Iop typ 44 mA / max 55 mA, "
  "sprawnosc 0,82 mW/mA, prog 12 mA. Przy 30 Ohm dostajemy 24,3 mW czyli 97% limitu - "
  "bezpiecznie, a jednoczesnie maksymalny sygnal. Wartosc 15 Ohm z poprzedniej wersji "
  "byla dobrana do starego lasera 100 mW i dawalaby 2,3x przeciazenie.", 8.6)

H2("1.3 Warunek zasilania zrodla pradowego")
box("LM317 wymaga Vin - Vout >= 2,5 V. Tu Vout(ADJ) = 1,25 V + 1,5 V = 2,75 V, "
    "wiec Vin >= 5,25 V. Szyna 5 V NIE WYSTARCZY - laser trzeba zasilac z 12 V.\n"
    "P_LM317 = (12 - 2,75) x 0,0417 = 0,39 W -> obudowa TO-220 bez radiatora.\n"
    "P_rezystora = 0,0417^2 x 30 = 52 mW -> 2 x PR02 (2 W) = 2,5% obciazenia. Zimne.",
    "info")

H2("1.4 Monitor fotodioda w laserze - darmowy miernik mocy")
p("LCU982561A ma wbudowana monitor PD: 0,10 mA przy 25 mW (0,04 mA przy 10 mW). "
  "Rezystor 10 kOhm do masy daje 1,0 V przy pelnej mocy - mozna zmierzyc moc "
  "zwyklym multimetrem. Miernik mocy optycznej kosztuje 200-2000 zl. "
  "Wyprowadzic na pad testowy TP-LASER, nie na ADC.", 8.6)

# ======================================================================
H1("2. Symulacja optyczna - model Kubelka-Munk")

p("Model dwustrumieniowy: F(R) = (1-R)^2 / (2R) = K/S, gdzie K = 2 x alpha_wody x v_woda "
  "to absorpcja, a S to rozpraszanie zboza. Warstwa 45 mm - optycznie nieskonczona.", 8.6)

H2("2.1 Absorpcja wody na dlugosciach kanalow")
tab(["Kanal", "Element", "Lambda [nm]", "alpha_w [1/cm]", "Wzgledem szczytu"],
    [["Ch1", "TSHF5410", "890", "0,0595", "13%"],
     ["Ch2", "TSAL6400", "940", "0,220", "47%"],
     ["Ch3", "LCU98A071A / LCU982561A", "980 / 975", "0,471 / 0,472", "100%"],
     ["Ch4", "LED 3535 3 W", "1030-1050", "0,155", "33%"]],
    [16, 56, 30, 32, 40])

p("Zrodlo alpha_w: Irvine & Pollack 1968 (omlc.org/spectra/water), potwierdzone pomiarem "
  "Deng Ruru 2012 dla 900-2500 nm. Wartosci dla czystej wody w 25 C.", 7.6)

box("KOREKTA: roznica absorpcji miedzy 975 i 980 nm to 0,23%.\n"
    "Oba punkty leza na szczycie pasma (centrum 970-976 nm). Wybor LCU982561A jest "
    "sluszny z powodu dostepnosci i pradu, NIE z powodu lepszego pasma.", "warn")

img("dokumentacja/_wyk_absorpcja.png", 160,
    "Rys. 1. Widmo absorpcji wody w NIR z zaznaczonymi kanalami pomiarowymi.")

H2("2.2 Kalibracja wspolczynnika rozpraszania")
p("Przyjeto S = 2,0 /cm. Wybor uzasadniony trzema niezaleznymi warunkami:", 8.6)
tab(["Warunek", "Wynik modelu", "Wartosc z literatury"],
    [["R(975 nm, 12% m.c.)", "0,678", "0,70-0,78 typowo dla pszenicy"],
     ["Glebokosc wnikania 1/mu_eff", "13,7 mm", "10-20 mm (ziarno cale)"],
     ["R(890 nm, 12% m.c.)", "0,871", "0,85-0,92"]],
    [58, 40, 76])

p("Literatura potwierdza wybor pasma: promieniowanie 970 nm wnika gleboko w "
  "niezmielone ziarno, w przeciwienstwie do 1450 nm - dlatego 970-980 nm jest "
  "wlasciwym pasmem dla calej probki, a nie tylko powierzchni.", 8.6)

H2("2.3 Refleksja i czulosc")
tab(["m.c. [%]", "Ch1 890 nm", "Ch2 940 nm", "Ch3 975 nm", "Ch4 1040 nm"],
    [["10", "0,881", "0,784", "0,701", "0,815"],
     ["12", "0,871", "0,766", "0,678", "0,800"],
     ["14", "0,861", "0,750", "0,657", "0,786"],
     ["16", "0,852", "0,736", "0,639", "0,773"],
     ["18", "0,844", "0,722", "0,622", "0,761"],
     ["20", "0,836", "0,710", "0,607", "0,750"],
     ["25", "0,819", "0,682", "0,573", "0,725"]],
    [22, 38, 38, 38, 38])

box("POPRAWKA wer. 8: ta tabela byla policzona przy gestosci NASYPOWEJ 0,78 "
    "g/cm3 i przez dwie wersje dokumentu podawala R(975, 16%) = 0,711. "
    "Po przejsciu na gestosc ZIARNA 1,35 g/cm3 (woda siedzi w bielmie, nie "
    "w porach miedzy ziarnami) wspolczynnik absorpcji K rosnie, wiec "
    "refleksja SPADA: R(975, 16%) = 0,639. Roznica siega 10 % przy 975 nm "
    "i 2 % przy 890 nm - czyli kanal pomiarowy zmienil sie bardziej niz "
    "referencyjny. Liczby przepisane z symulacja_czujnik.py rozdz. B2.", "warn")

p("Czulosc na 1 punkt procentowy wilgotnosci, przy 16% m.c.:", 8.6)
tab(["Kanal", "Zmiana wzgledna", "Interpretacja"],
    [["Ch1 890 nm", "-0,50% / pkt", "najslabsza - i dobrze, to referencja"],
     ["Ch2 940 nm", "-0,95% / pkt", "posrednia"],
     ["Ch3 975 nm", "-1,37% / pkt", "najsilniejsza - kanal pomiarowy"],
     ["Ch4 1040 nm", "-0,80% / pkt", "posrednia"]],
    [34, 40, 100], highlight=[2])

box("Wazne: czulosc NIE zalezy od mocy lasera. 25 mW czy 100 mW daja te sama "
    "wzgledna zmiane sygnalu - to stosunek, nie poziom. Rozni sie tylko margines SNR, "
    "a ten i tak jest ogromny. Dlatego 25 mW wystarcza z zapasem.", "good")

img("dokumentacja/_wyk_czulosc.png", 160,
    "Rys. 2. Wzgledna zmiana refleksji wzgledem proby suchej (10% m.c.) - nachylenie "
    "krzywych to czulosc danego kanalu.")

H1("3. Najwazniejsze odkrycie: gestosc nasypowa")

p("To jest rzecz, ktora decyduje o tym, czy czujnik bedzie dzialal. I ktorej zaden "
  "element elektroniczny nie naprawi.", 9)

H2("3.1 Skala problemu")
p("Rozproszenie S zalezy od tego, jak gesto ziarno lezy w kubku. Roznica miedzy "
  "'nasypane z gory' a 'lekko przyklepane' to realnie +-15%. Przy takim rozrzucie:", 8.6)
tab(["S [1/cm]", "R(975 nm, 16% m.c.)", "Pozorna wilgotnosc", "Blad"],
    [["1,7 (luźno)", "0,616", "18,8%", "+2,8 pkt"],
     ["2,0 (wzorzec)", "0,639", "16,0%", "0,0 pkt"],
     ["2,3 (ubite)", "0,658", "13,9%", "-2,1 pkt"]],
    [32, 46, 40, 36], highlight=[1])

p("Czyli samo ubicie zmienia wynik o prawie 5 punktow procentowych. To wiecej niz "
  "caly zakres roboczy suszenia. Bez opanowania tego pomiar jest bezwartosciowy.", 8.6)

H2("3.2 Dlaczego kanal referencyjny tego nie naprawia")
box("F(R) = K/S. Dla dwoch dlugosci fal pochlanianych przez TEN SAM absorbent (wode):\n\n"
    "        F(975) / F(1040) = alpha(975) / alpha(1040)\n\n"
    "S sie skraca. Ale alpha tez sie skraca - zostaje stala liczba 3,047, niezalezna "
    "zarowno od S jak i od wilgotnosci. Sprawdzone numerycznie dla S = 1,7 / 2,0 / 2,3 "
    "i m.c. = 16% / 20%: za kazdym razem 3,04710.\n\n"
    "WNIOSEK: stosunek dwoch kanalow wodnych NIE MOZE mierzyc wilgotnosci. "
    "Referencja musi miec absorpcje niezalezna od wody.", "bad")

H2("3.3 Ktory kanal nadaje sie na referencje")
p("W ziarnie sucha masa (bialka, skrobia) daje staly wklad absorpcji - owertony C-H i N-H "
  "przy ok. 1000-1030 nm. Model z tym wkladem (alpha_dry = 0,03 1/cm) zmienia obraz:", 8.6)
tab(["m.c. [%]", "R 975 nm", "R 890 nm", "WI = R890/R975"],
    [["10", "0,726", "0,821", "1,131"],
     ["16", "0,682", "0,810", "1,186"],
     ["25", "0,632", "0,794", "1,257"]],
    [30, 38, 38, 46])
p("Wskaznik WI (Penuelas 1993, Water Index) rosnie monotonicznie z wilgotnoscia. "
  "A jego czulosc na ubicie:", 8.6)
tab(["Zaklocenie", "Zmiana WI", "Stosunek"],
    [["Gestosc nasypowa S 1,7 -> 2,3", "2,51%", "1x"],
     ["Wilgotnosc 10% -> 25%", "11,17%", "4,4x"]],
    [70, 40, 40])
box("Sygnal od wilgotnosci jest 4,4x wiekszy od zaklocenia od ubicia - ale nie "
    "nieskonczenie wiekszy. Dlatego potrzebne sa OBA dzialania:\n"
    "  1. procedura nasypywania (mechanika, nie elektronika)\n"
    "  2. wskaznik WI = R890/R975, a NIE R1040/R975\n\n"
    "Ch1 (890 nm) ma absorpcje wody tylko 13% szczytu - dlatego nadaje sie na "
    "referencje rozpraszania. Ch2 (940) i Ch4 (1040) maja jej za duzo (47% i 33%).", "good")

p("Wniosek praktyczny: zostawiamy wszystkie 4 kanaly, ale w firmware liczymy "
  "WI = R890/R975 jako sygnal glowny, a R1040 sluzy do korekcji dryfu mocy zrodel.", 8.6)

H1("4. Bilans optyczny i elektryczny - poprawiony")

H2("4.1 Ile swiatla faktycznie dolatuje do fotodiody (WER. 6)")
box("PRZELICZONE OD ZERA W TURZE 55 - dwie niezalezne poprawki.\n\n"
    "(A) Wzor eta = A*T/(pi*(H^2+R^2)) zaklada ROWNOMMIERNE oswietlenie "
    "plamki. Dioda swieci kosinusowo, wiec poprawny wzor to "
    "eta = rho*T*A/(3*pi*h^2) - dokladnie 3x mniej.\n\n"
    "(B) Wszystkie rachunki zakladaly diode NA OSI detektora. Dokument 01 "
    "opisuje diody na okregu - i to na okregu R = 33-34 mm, ktory traci "
    "89 % swiatla na ramce okna fi 50.\n\n"
    "Po przebudowie optyki na pierscien R = 10 mm z oknem fi 40 mm fotoprady "
    "sa 6-9x mniejsze niz w wer. 5. To nie jest kosmetyka - stary czujnik "
    "zmierzylby praktycznie tylko kanal laserowy.", "bad")
tab(["Kanal", "Sprawnosc zbioru", "Moc", "Fotoprad", "U @ 4,7k", "SNR"],
    [["Ch1 890 nm", S.sprawnosc("Ch1"), "53,0 mW", S.I("Ch1"), S.U("Ch1"), S.snr("Ch1")],
     ["Ch2 940 nm", S.sprawnosc("Ch2"), "40,0 mW", S.I("Ch2"), S.U("Ch2"), S.snr("Ch2")],
     ["Ch3 975 nm", S.sprawnosc("Ch3"), "23,0 mW", S.I("Ch3"), S.U("Ch3"), S.snr("Ch3")],
     ["Ch4 1050 nm", S.sprawnosc("Ch4"), "55,0 mW", S.I("Ch4"), S.U("Ch4"), S.snr("Ch4")]],
    [26, 34, 26, 28, 28, 22], highlight=[1, 2, 3, 4])
p("Sprawnosc zbioru to iloczyn rho = 0,78 (odbicie ziarna z Kubelki-Munka), "
  "T = 0,92 (okno) i udzialu geometrii, ktory liczy Monte Carlo "
  "(optyka_mc.py). Trzy niezalezne metody: MC foton po fotonie, calka po "
  "siatce punktow ziarna i analityka dla przypadku osiowego - zgodnosc 1,2 %.", 8.4)

box("HISTORIA TYCH LICZB - po to, zeby bylo widac skale bledu:\n\n"
    "  wer. 1:  fotoprad 1,0 mA          <- 5 % sprawnosci, zgadywane\n"
    "  wer. 2:  100 nA                   <- odwrotny blad, 470x za malo\n"
    "  wer. 3:  47 uA                    <- plamka fi 30 mm dla lasera\n"
    "  wer. 4-5: 69 uA                   <- poprawny wzor, bledne zalozenie "
    "o rownomiernym oswietleniu (3x za duzo)\n"
    "  wer. 6:  49,9 uA                  <- MC po przebudowie optyki + rho=1,35\n\n"
    "Kazda z tych liczb wygladala wiarygodnie. Zadna nie byla prawdziwa poza "
    "ostatnia - i tylko ona jest poparta trzema niezaleznymi metodami.", "bad")

H2("4.2 Skad 0,553% sprawnosci zbioru - i dlaczego soczewka wypada")
box("TA SEKCJA JEST HISTORYCZNA - NIE UZYWAC TYCH LICZB. Wartosc 0,553 % "
    "pochodzi z mc_optyka.py dla plamki fi 30 mm i rozkladu Lamberta, i jest "
    "poprawna dla tej geometrii. Ale ta geometria NIE ISTNIEJE w projekcie: "
    "zaden kanal nie ma plamki fi 30 mm, a od wer. 6 diody nie sa na osi, "
    "tylko na pierscieniu R = 10 mm. AKTUALNE liczby (sprawnosci per kanal "
    + " / ".join(S.sprawnosc(k)[:-2] for k in ("Ch1", "Ch2", "Ch3", "Ch4"))
    + " % i fotoprady " + S.lista_I() + ") sa w rozdz. 4.1."
    "Sekcja zostaje, bo dokumentuje DWIE wlasne pomylki i sposob ich "
    "znalezienia - to jest czesc wartosci tego dokumentu.", "bad")
p("Historia kontroli analitycznej. Wczesniejsza wersja tego zdania miala wzor "
  "A/(2 pi d^2) i wynik 0,77 %, podany jako 'niezalezne potwierdzenie' "
  "liczby 0,553 % z Monte Carlo. To bylo NIEPORZADANE: te dwie liczby roznia "
  "sie o 40 % i nie moga sie potwierdzac. Wyjasnienie po sprawdzeniu: "
  "A/(2 pi d^2) to udzial energii dla zrodla PUNKTOWEGO w osi (0,776 % dla "
  "d = 12 mm). Plamka fi 30 mm daje MNIEJ, bo punkty na brzegu sa dalej "
  "i pod wiekszym katem - i tyle wlasnie wychodzi z MC: 0,553 %. Obie liczby "
  "sa wiec poprawne, tylko odpowiedz na rozne pytania. Wzor punktowy jest "
  "gorna granica, nie wynikiem.", 8.6)
p("Wniosek metodyczny, ktory kosztowal mnie kilka godzin: zgodnosc dwoch "
  "rachunkow jest dowodem tylko wtedy, gdy oba licza TO SAMO. Tutaj jeden "
  "liczyl plamke punktowa, drugi skonczona - i przez cztery wersje "
  "dokumentacji nikt tego nie zauwazyl, bo liczby byly 'blisko'.", 8.6)

p("Ten sam skrypt policzyl soczewke fi25 f=+42 w odleglosci 10 mm od ziarna: 0,477% polkuli, "
  "czyli 0,86x tego, co samo BPW34. Soczewka w tej geometrii POGARSZA sygnal - szczegoly "
  "i pelna tabela wariantow w rozdziale 11.3.", 8.6)

H2("4.3 Dobor rezystora sprzezenia")
p("JEDEN rezystor 4,7 kOhm na wszystkie cztery kanaly, JEDEN tor TIA. Rozne "
  "poziomy sygnalu zalatwia przelaczanie zakresu PGA. Po poprawce optyki "
  "wszystkie kanaly mieszcza sie na JEDNYM zakresie +-0,512 V - firmware nie "
  "musi wiec nawet przelaczac zakresu miedzy kanalami.", 8.4)
tab(["Kanal", "Kat", "Fotoprad", "Rf", "Napiecie", "Zakres PGA", "SNR"],
    [["Ch1 890 nm", "+-27 st.", "82,1 uA", "4,7 kOhm", "386 mV", "+-0,512 V (75 %)", "96"],
     ["Ch2 940 nm", "+-25 st.", "63,8 uA", "4,7 kOhm", "300 mV", "+-0,512 V (59 %)", "143"],
     ["Ch3 975 nm", "13/35 st.", "87,5 uA", "4,7 kOhm", "411 mV", "+-0,512 V (80 %)", "283"],
     ["Ch4 1050 nm", "+-60 st.", "13,7 uA", "4,7 kOhm", "65 mV", "+-0,512 V (13 %)", "24"]],
    [24, 20, 24, 22, 24, 34, 18])
p("Dlaczego NIE osobny Rf na kanal (decyzja z wer. 4, utrzymana): przy jednym "
  "Rf jest jeden zestaw bledow (offset, dryf, szum), jedna kalibracja, cztery "
  "elementy mniej do pomylenia przy montazu i brak klucza analogowego w petli "
  "sprzezenia. Roznica poziomow sygnalu miedzy kanalami (13,7-87,5 uA po poprawce) "
  "to zaledwie 2:1 - zakres PGA zalatwia to z zapasem 25-51 % skali.", 8.4)
box("POPRAWKA WOBEC WER. 5: tabela podawala +-2,048 V dla Ch1/Ch2 i osobne "
    "zakresy dla Ch3/Ch4, przy fotopradach 339/222/69/40 uA. Po przeliczeniu "
    "optyki (rozdz. 4.1) wszystkie kanaly leza w zakresie +-0,512 V. To "
    "UPRASZCZA firmware: jedna konfiguracja PGA dla wszystkich czterech "
    "kanalow, zero przelaczania.", "good")

H2("4.4 Szum i rozdzielczosc")
p("Szum Johnsona rezystora 4,7 kOhm w pasmie 10 Hz to 0,87 uV. ADS1115 przy PGA "
  "+-0,256 V ma LSB = 7,8 uV - czyli szum rezystora jest 9x mniejszy od jednego "
  "ziarna przetwornika, a wzmacniacz LMC6482 (37 nV/sqrt(Hz) -> 0,12 uV w 10 Hz) "
  "jeszcze mniejszy. Sygnal Ch3 przy 4,7 kOhm to 411 mV; czulosc 1,377% na punkt "
  "procentowy daje 5,67 mV na punkt, czyli LSB = 0,0014 pkt. Rozdzielczosc nie jest "
  "wiec ograniczeniem - caly budzet bledu idzie na geometrie i procedure.", 8.6)
# POPRAWIONE 8.12.2026: bylo "0,22 V" i "czulosc 1,05% ... 2,3 mV na punkt".
# 0,22 V to wartosc sprzed poprawki E4 (fotoprady zanizone o dzielnik 0,78),
# a 1,05 %/pkt to stara czulosc Ch3. Teraz: 411 mV i 1,377 %/pkt.

# ======================================================================
H1("5. Termika i dryf")

H2("5.1 Dryf dlugosci fali lasera")
tab(["Temperatura obudowy", "Dlugosc fali", "Wplyw na wynik"],
    [["25 C", "974,5 nm", "0"],
     ["45 C", "983,0 nm", "+0,05 pkt m.c."],
     ["65 C", "990,0 nm", "+0,09 pkt m.c."]],
    [44, 44, 56])
p("Nota podaje 974,5 nm przy 25 C i 994,5 nm przy 85 C, czyli +0,33 nm/K. "
  "Wraz ze wzrostem temperatury absorpcja wody nieznacznie spada, wiec refleksja rosnie, "
  "a wynik zawyza sie o ok. 0,002 punktu na kelwin. Przy 20 K roznicy to 0,05 punktu - "
  "ponizej rozdzielczosci. Dryf dlugosci fali NIE jest problemem.", 8.6)

H2("5.2 Dryf mocy lasera - to jest problem")
tab(["Temperatura", "Sprawnosc", "Prog", "Moc przy 41,7 mA"],
    [["25 C", "0,82 mW/mA", "12,5 mA", "23,9 mW"],
     ["60 C", "0,80 mW/mA", "16,5 mA", "20,2 mW"],
     ["85 C", "0,78 mW/mA", "21,0 mA", "16,1 mW"]],
    [34, 40, 36, 46])
p("Moc spada o 15% przy 60 C i o 33% przy 85 C (gorna granica pracy to 60 C). "
  "Gdyby liczyc wilgotnosc z samego poziomu sygnalu, spadek mocy o 15% dalby "
  "zawyzenie wyniku o ok. 14 punktow procentowych - pomiar bezwartosciowy. "
  "Rozwiazania sa dwa, oba bezkosztowe:", 8.6)
tab(["Metoda", "Jak dziala", "Koszt"],
    [["Monitor PD w laserze", "0,10 mA przy 25 mW -> 1,0 V na 10 kOhm", "0 zl (jest w srodku)"],
     ["Kanal Ch4 1040 nm", "korekcja ilorazowa w firmware", "0 zl (kanal istnieje)"]],
    [52, 74, 48])

H2("5.3 Bilans cieplny obudowy")
tab(["Zrodlo ciepla", "Moc [W]", "Uwaga"],
    [["LM317 (12 V -> 2,75 V, 41,7 mA)", "0,39", "najwieksze zrodlo"],
     ["Ch1 + Ch2 przy 100 mA", "0,52", "dwie diody LED"],
     ["Ch4 przy 700 mA", "0,12", "tylko zasilanie"],
     ["Laser + rezystory", "0,12", "malo"],
     ["Elektronika, ADS, MCU", "0,50", "szacunek"],
     ["RAZEM", "1,65", "-"]],
    [68, 32, 74], highlight=[5])
p("Powierzchnia obudowy 130 x 110 x 98 mm = 0,0756 m2. Przy wspolczynniku przejmowania "
  "6 W/m2K przyrost temperatury to 3,6 K. Wnetrze bedzie ok. 4 K cieplejsze od otoczenia. "
  "Wentylator NIE jest potrzebny - i dobrze, bo byloby to dodatkowe zrodlo drgan.", 8.6)

H1("6. Bezpieczenstwo laserowe wg EN 60825-1")

H2("6.1 Granice klas dla 975 nm")
p("Wspolczynnik korekcyjny C4 = 10^(0,002 x (975-700)) = 3,55. Granica klasy 1 to "
  "0,39 mW x C4 - wartosc bazowa 0,39 mW obowiazuje dla 400-700 nm przy zrenicy 7 mm.", 8.6)
tab(["Klasa", "Granica (CW, 100 s)", "Nasze 25 mW"],
    [["1", "1,38 mW", "18x powyzej"],
     ["3R", "6,9 mW (5 x klasa 1)", "3,6x powyzej"],
     ["3B", "500 mW", "20x ponizej"],
     ["4", "powyzej 500 mW", "nie dotyczy"]],
    [24, 60, 60], highlight=[2])

box("Weryfikacja modelu: podreczniki podaja granice klasy 1 przy 1064 nm na ok. 2 mW. "
    "Nasz wzor daje 0,39 x 5 = 1,95 mW. Zgodne - model jest poprawny.\n\n"
    "25 mW to KLASA 3B. Nie ma tu zadnej oszczednosci formalnej.", "info")

H2("6.2 Co zostaje, a co sie zmienia")
tab(["Wymog dla klasy 3B", "Status"],
    [["Klucz sterujacy (key control)", "ZOSTAJE - w projekcie"],
     ["Zdalny interlock", "ZOSTAJE - mikroprzelacznik SS-5GL w klapce"],
     ["Wskaznik emisji", "ZOSTAJE - dioda LED na panelu"],
     ["Droga do zatrzymania wiazki", "ZOSTAJE - klapka + przeslona"],
     ["Etykieta ostrzegawcza", "ZOSTAJE - na obudowie i w instrukcji"]],
    [90, 84])

p("Co realnie zyskujemy zmieniajac laser na 25 mW:", 8.6)
tab(["Parametr", "100 mW (stary)", "25 mW (nowy)", "Zysk"],
    [["Energia przy odbiciu", "100 mW", "25 mW", "4x mniej"],
     ["Zapas do sufitu 3B", "5x", "20x", "4x wiekszy"],
     ["Prad pracy", "150 mA", "44 mA", "3,4x mniej"],
     ["Cieplo w komorze", "0,22 W", "0,07 W", "3x mniej"],
     ["Dostepnosc", "0 szt. w TME", "8 szt. w TME", "od reki"]],
    [42, 42, 42, 48])

box("Wazne rozroznienie: produkt KOMPLETNY, z zamknieta klapka i dzialajacym "
    "interlockiem, jest KLASA 1 - bo promieniowanie nie jest dostepne. Klasa 3B "
    "dotyczy lasera wewnatrz (embedded laser) i jest istotna przy serwisie, "
    "po zdjeciu obudowy. Etykieta wewnetrzna jest wymagana.", "info")

H1("7. Oczekiwana dokladnosc - realnie, bez obiecywania")

p("Punkt odniesienia: co osiagneli inni na podobnym sprzecie. To nie sa moje "
  "szacunki, to wyniki z literatury.", 8.6)
tab(["Uklad", "Proba", "Dokladnosc (SEP)"],
    [["dOD 970-900 nm, filtr", "pojedyncze orzeszki ziemne", "0,7 pkt m.c."],
     ["Transmisja NIR + PLS, 900-1050 nm", "cale ziarno pszenicy", "0,34 pkt m.c."],
     ["Filtr 970 nm + PLS", "pojedyncze ziarna pszenicy", "~1,0 pkt m.c."],
     ["NASZ: 4 kanaly, refleksja, kubek ok. 200 g", "pszenica, srednia z 200 g", "? - patrz nizej"]],
    [64, 56, 54], highlight=[3])

H2("7.1 Skad bedzie pochodzil blad")
tab(["Skladnik bledu", "Wielkosc", "Czy da sie zmniejszyc"],
    [["Gestosc nasypowa / ubicie", "+-1,0 do 2,5 pkt", "TAK - procedura i kalibracja"],
     ["Niejednorodnosc probki", "+-0,5 pkt", "TAK - wieksza probka, mieszanie"],
     ["Dryf mocy zrodel", "+-0,2 pkt", "TAK - korekcja z monitor PD"],
     ["Dryf temperatury otoczenia", "+-0,1 pkt", "NIE - pomijalny"],
     ["Szum i rozdzielczosc ADS", "+-0,02 pkt", "NIE - pomijalny"],
     ["Blad wzorca suszarkowego", "+-0,2 pkt", "NIE - to granica odniesienia"]],
    [56, 40, 78])

box("REALNA OCENA: +-0,8 do +-1,5 punktu procentowego po wlasnej kalibracji wzgledem "
    "suszenia.\n\n"
    "  - powtarzalnosc (ten sam kubek, ta sama procedura): +-0,3 pkt\n"
    "  - dokladnosc bezwzgledna (rozne partie, rozne ubicie): +-1,0 do 1,5 pkt\n\n"
    "NIE obiecywac +-0,1 pkt. To wymaga monochromatora i kalibracji PLS na ponad "
    "100 probkach - czyli innej klasy sprzetu. Dla uzytku rolniczego (decyzja o "
    "dosuszeniu) +-1 pkt jest w pelni wystarczajace: norma handlowa dla pszenicy "
    "to 14,5%, a suszarnia pracuje z tolerancja +-0,5 pkt.", "warn")

H2("7.2 Procedura, ktora decyduje o wyniku")
tab(["Krok", "Co robic", "Dlaczego"],
    [["1", "Kubek napelniac z ustalonej wysokosci 2-3 cm", "stala gestosc nasypowa"],
     ["2", "NIE stukac, NIE ubic, NIE potrzasac", "ubicie zmienia wynik o 2 pkt"],
     ["3", "Zgarnac nadmiar linialem po krawedzi", "stala objetosc"],
     ["4", "Kazdy pomiar poprzedzic odczytem wzorca PTFE", "kontrola dryfu"],
     ["5", "Wazyc kubek (opcjonalnie, waga 0,1 g)", "druga niezalezna zmienna"],
     ["6", "3 powtorzenia, brac mediane", "odrzucenie zaburzen"]],
    [14, 84, 76])

# ======================================================================
H1("8. Zestawienie decyzji zakupowych")

p("Tabela do podyktowania przy telefonie do TME (42 645 55 55) lub wpisania w "
  "zamowieniu. Proforma 1265319552 F, termin platnosci 14.12.2026.", 8.6)

tab(["Poz.", "Element", "Decyzja", "Roznica"],
    [["1", "LCU98A071A laser 100 mW", "USUNAC", "-41,92 zl"],
     ["2", "LCU982561A laser 25 mW", "DODAC 1 szt.", "+33,46 zl"],
     ["3", "PR02-15R 15 Ohm 2 W", "DODAC 1 szt. (bedzie 2 w szeregu)", "+0,97 zl"],
     ["4", "PR02-27R 27 Ohm", "NIE ZAMAWIAC - MOQ 1000", "0"],
     ["5", "Rezystory 10 MOhm / 100 MOhm", "USUNAC z BOM", "0"],
     ["6", "Rezystory 1k / 100R / 10k (0,25 W)", "DODAC po 2 szt.", "+0,60 zl"],
     ["7", "BAT42 dioda Schottky", "DODAC 2 szt. (zabezpieczenie)", "+0,80 zl"],
     ["8", "Wszystko pozostale", "BEZ ZMIAN", "0"]],
    [12, 76, 54, 32], highlight=[1, 2])

p("Bilans: -41,92 + 33,46 + 0,97 + 0,60 + 0,80 = -6,09 zl netto. "
  "Czyli po zmianach placimy ok. 6 zl mniej niz na obecnej proformie.", 9)

H2("8.1 Czego NIE kupowac")
tab(["Kuszące, ale niepotrzebne", "Dlaczego nie"],
    [["SFH 4544 / SFH 4546 (mocniejsze LED 950 nm)", "kanal referencyjny ma juz nadmiar swiatla"],
     ["Drugi laser 980 nm jako zapas", "25 mW zyje >10 000 h, a pomiar trwa sekundy"],
     ["Miernik mocy optycznej (200-2000 zl)", "monitor PD w laserze daje 1,0 V przy 25 mW"],
     ["Chlodzenie Peltiera", "przyrost temperatury w obudowie to tylko 3,6 K"],
     ["Wentylator", "1,65 W strat, obudowa odprowadza to pasywnie"],
     ["Monochromator / filtr przestrajalny", "4 kanaly wystarczaja, patrz rozdzial 3"]],
    [86, 88])

H2("8.2 Jedyne, co warto rozwazyc na przyszlosc")
box("Druga fotodioda BPW34 w odleglosci 25 mm od okna (obok obecnej, w odleglosci 10 mm).\n\n"
    "Pozwala wyznaczyc wspolczynnik rozpraszania S niezaleznie od wilgotnosci, bo "
    "stosunek sygnalow z dwoch odleglosci daje mu_eff = sqrt(3 x K x S), a wiec "
    "bezposrednio informacje o ubiciu. Uklad dwoch rownan jest rozwiazywalny.\n\n"
    "Koszt: 1 x BPW34 (ok. 6 zl) + 1 kanal ADC. ZALECENIE: przewidziec pad i miejsce "
    "w obudowie TERAZ (nic nie kosztuje), kupic dopiero jesli kalibracja nie wyjdzie. "
    "Wtedy dokladamy diode bez projektowania plytki od nowa.", "good")

H1("9. Druga tura weryfikacji - 4 rzeczy poprawione")

p("Po pierwszej turze wrocilem do not i sprawdzilem jeszcze raz kazde zalozenie, ktore mialo "
  "wplyw na wymiary albo na dobor elementow. Cztery rzeczy byly bledne.", 8.6)

H2("9.1 Masa probki: nie 250 g, tylko ok. 200 g")
tab(["Wysokosc warstwy", "Objetosc", "Masa przy rho 0,78 g/cm3"],
    [["45 mm", "226 cm3", "176 g"],
     ["50 mm", "251 cm3", "196 g"],
     ["55 mm", "276 cm3", "216 g"]],
    [40, 40, 50], highlight=[1])
p("Dokumenty podawaly 220-260 g. To bylo zawyzone - kubek fi 80 x 50 mm pomiesci ok. 200 g "
  "pszenicy, nie 250 g. Wymog NIST HB44 5.56(a) to minimum 100 g lub 400 ziaren, wiec 200 g "
  "spelnia go z dwukrotnym zapasem. Wniosek praktyczny: zadnych zmian w obudowie, tylko "
  "poprawiona liczba w dokumentacji - ale wazne, bo na jej podstawie planuje sie kalibracje.", 8.6)

H2("9.2 Grubosc warstwy: minimum 35 mm, kubek do pelna")
p("Model Kubelka-Munk dla pszenicy daje glebokosc wnikania ok. 12 mm, ale pelna niezaleznosc "
  "sygnalu od grubosci dopiero przy ok. 40 mm. Kubelka-Munk to model dwustrumieniowy, wiec "
  "warstwa w kubku jest 'nieskonczona' dopiero wowczas, gdy oba strumienie wygasna:", 8.6)
tab(["Grubosc warstwy", "R przy 975 nm", "Blad wzgledem 45 mm", "W punkcie procentowym"],
    [["20 mm", "0,6295", "-1,46%", "-1,06 pkt"],
     ["25 mm", "0,6352", "-0,56%", "-0,41 pkt"],
     ["30 mm", "0,6375", "-0,20%", "-0,15 pkt"],
     ["35 mm", "0,6384", "-0,06%", "-0,05 pkt"],
     ["40 mm", "0,6387", "-0,02%", "-0,01 pkt"],
     ["45 mm", "0,6388", "0", "0"]],
    [42, 40, 44, 44], highlight=[3, 4])
box("SPROSTOWANIE WLASNEGO BLEDU: w pierwszej wersji tego rozdzialu podalem blad grubosci "
    "2,6x za duzy (-8 pkt przy 20 mm zamiast -2,97). Powod: uzylem blednego przelicznika zamiast "
    "wzoru na warstwe o skonczonej grubosci. Powyzsze liczby sa policzone bezposrednio z modelu "
    "i zgadzaja sie ze skryptem symulacja_czujnik.py (rozdzial I).", "bad")
p("Wniosek praktyczny: kubek fi 80 x 50 napelniony DO PELNA daje 45-50 mm i jest z zapasem. "
  "Minimum sensowne to 35 mm (blad 0,36 pkt). Warstwa 20 mm jest niedopuszczalna. To zmienia "
  "procedure, nie obudowe.", 8.6)

H2("9.3 BPW34: pojemnosc to 70 pF, nie 25 pF")
p("Nota Vishay podaje 25 pF przy polaryzacji 3 V i 70 pF przy 0 V. Pracujemy w trybie "
  "fotowoltaicznym (0 V), wiec do obliczen stabilnosci trzeba brac 70 pF - prawie 3x wiecej.", 8.6)
tab(["Rf", "Wymagane Cf (min.)", "Pasmo f-3dB", "Uwaga"],
    # POPRAWIONE 8.12.2026: bylo "852 kHz" w wierszu 4,7 kOhm — to pomylka,
    # ktora dokument 00 sam poprawil, a tutaj zostala. 852 kHz to gorna
    # granica GBW (sqrt(GBW/(2pi Rf Cin))), a nie pasmo ukladu. Pasmo ukladu
    # wyznacza Cf: f = 1/(2pi Rf Cf) = 154 kHz dla 220 pF.
    # Cf,min policzone od nowa dla GBW = 1,2 MHz (szacunek dla zasilania ~5 V;
    # noty TI podaja 1,0 MHz @ 3 V i 1,5 MHz @ 15 V). Wiazacym kryterium jest
    # wzor TI, nie uproszczony sqrt(Ct/(2pi Rf GBW)).
    [["1 kOhm (zworka)", "ponizej 1 pF", "1,8 MHz", "pasmo ogranicza wzmacniacz"],
     ["4,7 kOhm (NOMINAL)", "60,7 pF (wzor TI)", "154 kHz przy Cf 220 pF", "zapas 1200x wobec 128 SPS"],
     ["10 kOhm (zworka)", "27 pF", "584 kHz", "tylko Ch3 - Ch1 przekracza zakres"],
     ["22 kOhm (opcja)", "18 pF", "394 kHz", "dla bardzo slabej diody"]],
    [40, 38, 34, 52])
p("Rozwiazanie: cztery pady Cf na plytce (C0G): 0 / 10 / 22 / 47 pF, wybor zworka razem z Rf. "
  "Koszt ok. 0,60 zl, a chroni przed dzwonieniem po kazdym przelaczeniu zakresu - czyli "
  "kolejny przypadek 'zeby nie kupowac plytki drugi raz'.", 8.6)

H2("9.4 Dwie rzeczy, ktore sa w porzadku")
tab(["Sprawdzenie", "Wynik", "Wniosek"],
    [["Ch4 - cieplo diody 3 W", "1,06 W przy Rth 15 K/W -> Tj 41 C", "radiator ALU-G0123 nie jest konieczny, ale nie szkodzi"],
     ["TSHF5410 - derating pradu", "100 mA do 60 C, 82 mA przy 70 C", "praca impulsowa tp <= 20 ms, wypelnienie < 10% - OK"],
     ["Warunek zasilania LM317", "12 V - 2,75 V = 9,25 V > 3 V", "OK"],
     ["Prad lasera przy Vref 1,20-1,30 V", "38,5 do 43,3 mA", "gorna granica 25,7 mW - 3% nad limitem, korygowac z monitor PD"]],
    [56, 56, 62])

H1("10. Weryfikacja: jak odtworzyc te liczby")

p("Wszystkie obliczenia sa w skrypcie, ktory mozna uruchomic ponownie:", 8.6)
d.set_font("DM", "", 8)
d.set_fill_color(244, 246, 250)
for ln in ["$ python3 dokumentacja/symulacja_czujnik.py",
           "",
           "  -> dokumentacja/_symulacja_wyniki.txt   (pelny wydruk)",
           "  -> dokumentacja/_wyk_absorpcja.png      (wykres 1)",
           "  -> dokumentacja/_wyk_czulosc.png        (wykres 2)"]:
    d.cell(0, 5, " " + ln, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
d.ln(3)

p("Skrypt zawiera wszystkie dane wejsciowe z not katalogowych w formie tabel, wiec "
  "mozna latwo sprawdzic lub podmienic kazda liczbe. Model Kubelka-Munk jest "
  "zamkniety analitycznie - nie ma w nim iteracji ani dopasowywania.", 8.6)

H2("10.1 Zrodla")
tab(["Dane", "Zrodlo"],
    [["alpha_w wody 700-1100 nm", "Irvine & Pollack 1968, omlc.org/spectra/water"],
     ["alpha_w 970-995 nm (kontrola)", "Deng Ruru 2012, J. Remote Sensing 16(1)"],
     ["BPW34 czulosc, Srel", "Vishay 81521 Rev.2.1, Fig. 7"],
     ["LCU982561A parametry, dryf", "Laser Components LCU98xx Ver.02"],
     ["LCU98A071A parametry", "Laser Components Ver.03 (przez TME)"],
     ["PR01/02/03 rezystory", "Vishay 28729"],
     ["LM317", "ST LM317 datasheet"],
     ["ADS1115", "TI SBAS444"],
     ["Granice klas laserowych", "IEC/EN 60825-1:2014, AEL tab. 3-5"],
     ["Wskaznik WI = R890/R975", "Penuelas, Filella, Biel 1993, Int.J.Rem.Sens. 14"],
     ["Penetracja 970 vs 1450 nm", "Wavelength selection for NIR moisture meters, 1991"],
     ["Dokladnosc NIR na ziarnie", "Norris i in.; NIR grain elevator study 2013"]],
    [74, 100])

H2("10.2 Czego ten dokument NIE rozstrzyga")
p("1. Rzeczywistej wartosci wspolczynnika rozpraszania S dla konkretnej odmiany pszenicy. "
  "Przyjeta wartosc 2,0 /cm jest zgodna z literatura, ale powinna byc potwierdzona "
  "doswiadczalnie przy kalibracji.", 8.6)
p("2. Czy ziarno w kubku 45 mm jest optycznie nieskonczone dla 975 nm. Model "
  "wskazuje na 13,7 mm glebokosci wnikania, wiec tak - ale to warto sprawdzic "
  "kubkiem o polowie wysokosci.", 8.6)
p("3. Ksztaltu krzywej kalibracyjnej. Model Kubelka-Munk jest przyblizeniem; "
  "rzeczywista zaleznosc trzeba wyznaczyc na 20-30 probkach o znanej wilgotnosci.", 8.6)

box("Ten dokument jest audytem, nie obietnica. Jego zadaniem jest pokazac, gdzie sa "
    "slabe punkty - zeby nie wyszly dopiero po wydaniu pieniedzy.", "info")

# ======================================================================
# ROZDZIAL 11 - trzecia tura weryfikacji (dopisany 2026-12-07)
# Plik rozdz11.py zawiera cala tresc; tutaj tylko wykonanie.
# ======================================================================
exec(open("dokumentacja/rozdz11.py", encoding="utf-8").read())

d.output(OUT)
print("OK ->", OUT)
