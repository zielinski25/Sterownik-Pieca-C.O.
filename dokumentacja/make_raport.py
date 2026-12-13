#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_raport.py - dokument 05: RAPORT Z BADANIA MODELU (tura 56).

Tresc: cztery kanaly NIR w modelu Kubelki-Munka nie wnosza czterech
niezaleznych informacji - wnosza jedna. Dowod, literatura i rozwiazanie.

Uruchomienie:  python3 dokumentacja/make_raport.py
"""
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "05_RAPORT_BADANIA_MODELU.pdf")
NAVY = (26, 42, 66)
ACC = (30, 90, 150)
LIGHT = (234, 240, 247)
GREY = (110, 118, 130)


class PDF(FPDF):
    def footer(self):
        self.set_y(-14)
        self.set_font("DejaVu", "", 7.4)
        self.set_text_color(*GREY)
        self.cell(0, 5, "Raport z badania modelu  |  wer. 1, tura 57 (7.12.2026)", 0, 0, "L")
        self.cell(0, 5, "str. %d" % self.page_no(), 0, 0, "R",
                  new_x=XPos.RIGHT, new_y=YPos.TOP)


pdf = PDF(format="A4")
pdf.set_auto_page_break(True, margin=16)
F = "/usr/share/fonts/truetype/dejavu/"
pdf.add_font("DejaVu", "", F + "DejaVuSans.ttf")
pdf.add_font("DejaVu", "B", F + "DejaVuSans-Bold.ttf")
pdf.set_margins(13, 17, 13)


def h1(t):
    if pdf.get_y() > 232:
        pdf.add_page()
    pdf.ln(2)
    pdf.set_font("DejaVu", "B", 13.5)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(0, 7, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_draw_color(*ACC)
    pdf.set_line_width(0.55)
    pdf.line(13, pdf.get_y() + 0.6, 197, pdf.get_y() + 0.6)
    pdf.set_line_width(0.2)
    pdf.ln(3)


def h2(t):
    pdf.ln(1.2)
    pdf.set_font("DejaVu", "B", 10.2)
    pdf.set_text_color(*ACC)
    pdf.multi_cell(0, 5.2, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(0.8)


def p(t, size=9.0, h=4.6):
    pdf.set_font("DejaVu", "", size)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, h, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(0.9)


def mono(t, size=8.6):
    pdf.set_font("DejaVu", "", size)
    pdf.set_fill_color(246, 247, 249)
    pdf.multi_cell(0, 4.4, t, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1.2)


def box(t, style="info"):
    kol = {"info": (60, 90, 140), "bad": (160, 60, 50),
           "good": (40, 130, 70), "warn": (170, 95, 20)}[style]
    tlo = {"info": (240, 247, 250), "bad": (253, 240, 238),
           "good": (232, 246, 234), "warn": (253, 246, 232)}[style]
    pdf.set_fill_color(*tlo)
    pdf.set_draw_color(*kol)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("DejaVu", "", 8.4)
    pdf.multi_cell(0, 4.2, t, border=1, fill=True,
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)


def table(rows, widths, size=8.0):
    pdf.set_font("DejaVu", "", size)
    pdf.set_draw_color(198, 205, 214)
    for i, r in enumerate(rows):
        if i == 0:
            pdf.set_font("DejaVu", "B", size)
            pdf.set_fill_color(*LIGHT)
        else:
            pdf.set_font("DejaVu", "", size)
            pdf.set_fill_color(*((250, 250, 252) if i % 2 == 0 else (255, 255, 255)))
        hh = 4.4
        n = 1
        for txt, w in zip(r, widths):
            n = max(n, len(pdf.multi_cell(w, hh, str(txt), dry_run=True, output="LINES")))
        need = hh * n + 1.2
        if pdf.get_y() + need > 273:
            pdf.add_page()
        y0 = pdf.get_y()
        x = pdf.get_x()
        for txt, w in zip(r, widths):
            pdf.multi_cell(w, hh, str(txt), border=1, fill=True, align="L",
                           new_x=XPos.LEFT, new_y=YPos.TOP)
            pdf.set_xy(x + w, y0)
            x += w
        pdf.set_xy(13, y0 + need)
    pdf.ln(2)


# ------------------------------------------------------------------ OKLADKA
pdf.add_page()
pdf.set_fill_color(*NAVY)
pdf.rect(0, 0, 210, 90, "F")
pdf.set_y(24)
pdf.set_font("DejaVu", "B", 20)
pdf.set_text_color(255, 255, 255)
pdf.multi_cell(0, 10, "RAPORT Z BADANIA MODELU", align="C",
               new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("DejaVu", "", 12)
pdf.multi_cell(0, 8, "cztery kanaly NIR to jedna informacja, nie cztery",
               align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("DejaVu", "", 9.5)
pdf.multi_cell(0, 6, "dowod, literatura i rozwiazanie  |  tura 56", align="C",
               new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.set_y(100)
pdf.set_text_color(*NAVY)
pdf.set_font("DejaVu", "B", 11)
pdf.multi_cell(0, 6, "Wnioski w jednym akapicie", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
p("W modelu Kubelki-Munka, na ktorym opiera sie caly projekt, refleksja "
  "zalezy WYLACZNIE od stosunku K/S. Jesli wspolczynnik rozpraszania S jest "
  "wspolny dla wszystkich czterech kanalow - a w modelu jest - to kazdy "
  "kanal zalezy od tej samej kombinacji dwoch niewiadomych (wilgotnosc, "
  "gestosc nasypowa). Sprawdzone numerycznie: proba o 12,8 % wilgotnosci i "
  "S = 1,6 daje DOKLADNIE ten sam wektor czterech refleksji, co proba o "
  "20 % wilgotnosci i S = 2,5. Roznica wilgotnosci 7,2 pkt proc., a czujnik "
  "jej nie widzi.", 9.0)
p("To uniewaznia architekture 'cztery kanaly + kanal referencyjny 890 nm'. "
  "Referencja rozpraszania nie dziala nie dlatego, ze jest zle dobrana, ale "
  "dlatego, ze w tym modelu nie MOZE dzialac. Rozwiazanie jest tanie: "
  "zwazyc probe i zmierzyc jej objetosc, zeby gestosc nasypowa byla DRUGA "
  "zmienna niezalezna kalibracji, a nie zakloceniem.", 9.0)
box("TEN RAPORT NIE JEST CZESCIA AUDYTU ZEWNETRZNEGO. Audyt sprawdzal "
    "spojnosc dokumentacji i znalazl 19 bledow z 22 punktow - slusznie. Ale "
    "zaden z jego punktow nie dotyczyl tego, czy model fizyczny w ogole "
    "pozwala zmierzyc to, co mamy zmierzyc. To pytanie trzeba bylo zadac "
    "sobie samemu i odpowiedz okazala sie negatywna.", "bad")

# ================================================================ 1. DOWOD
pdf.add_page()
h1("1. Dowod numeryczny: rozne proby, identyczna odpowiedz czujnika")

p("Test jest prosty i nie wymaga zaufania do zadnego wyprowadzenia: "
  "podstawiam do modelu rozne pary (wilgotnosc, S), liczę cztery refleksje "
  "i patrzę, czy wektory sie roznia.", 8.8)
table([
    ["Wilgotnosc", "S [1/cm]", "vw/S", "R890", "R940", "R975", "R1050"],
    ["16,0 %", "2,0", "0,10800", "0,85201", "0,73559", "0,63894", "0,78873"],
    ["12,8 %", "1,6", "0,10800", "0,85201", "0,73559", "0,63894", "0,78873"],
    ["20,0 %", "2,5", "0,10800", "0,85201", "0,73559", "0,63894", "0,78873"],
    ["11,2 %", "1,4", "0,10800", "0,85201", "0,73559", "0,63894", "0,78873"],
], [26, 24, 26, 26, 26, 26, 26], size=7.8)
box("Wiersze sa IDENTYCZNE do piatego miejsca po przecinku. Czujnik "
    "z czterema kanalami nie odrozni proby 12,8 % od proby 20 %. To nie "
    "jest blad numeryczny - to jest algebra. Skrypt: degeneracja.py, "
    "rozdz. 2.", "bad")
box("WARUNEK: ten wynik dotyczy modelu, w ktorym pochlania TYLKO woda "
    "(alpha_dry = 0). Realne ziarno ma sucha mase, ktora tez pochlania - "
    "i to ona ratuje uklad przed DOKLADNA degeneracja. Ale tylko przed "
    "dokladna - praktycznie problem zostaje, i to gorszy, niz wygladal. "
    "Rozdzial 5.", "warn")

h2("1.1 Skad to wynika - jedna linijka algebry")
p("Model Kubelki-Munka dla nieskonczonej warstwy:", 8.8)
mono("R = 1 + K/S - sqrt((K/S)^2 + 2*K/S)")
p("Po prawej stronie wystepuje WYLACZNIE stosunek K/S. A K dla kanalu i "
  "wynosi:", 8.8)
mono("K_i = 2 * alpha_w(lambda_i) * vw + alpha_dry_i\n"
     "vw  = (mc/100) * rho_ziarna")
p("Jesli S jest to samo dla wszystkich kanalow, to kazde K_i/S jest "
  "iloczynem stalej materialowej alpha_i i JEDNEJ zmiennej vw/S. Cztery "
  "rownania, ale tylko jedna niezalezna kombinacja dwoch niewiadomych. "
  "Uklad jest nierozwiazywalny - nie 'trudny', ale matematycznie "
  "niewyznaczony.", 8.8)

h2("1.2 Ten sam wynik inną drogą: pochodne cząstkowe")
p("Niezalezne potwierdzenie: policzone pochodne logarytmu refleksji po "
  "wilgotnosci i po S, w punkcie pracy (16 %, S = 2,0).", 8.8)
table([
    ["Kanal", "dL/d(mc)", "dL/dS", "stosunek"],
    ["890 nm", "-0,004994", "+0,039953", "-0,1250"],
    ["940 nm", "-0,009521", "+0,076172", "-0,1250"],
    ["975 nm", "-0,013769", "+0,110151", "-0,1250"],
    ["1050 nm", "-0,007382", "+0,059056", "-0,1250"],
], [30, 42, 42, 42])
box("Stosunek jest TAKI SAM na kazdym kanale, z dokladnoscia do czwartego "
    "miejsca (rozrzut 0,000 %). To znaczy, ze kazdy kanal mierzy te sama "
    "kombinacje - zmiana S dziala na wszystkie kanaly proporcjonalnie tak "
    "samo jak zmiana wilgotnosci. Roznica jest tylko w SKALI, nie w "
    "kierunku, a skala jest znana z natury materialu, wiec nie wnosi "
    "informacji.", "bad")

# ================================================================ 2. LIT
pdf.add_page()
h1("2. Co na to literatura")

p("To nie jest osobliwy wniosek z mojego modelu. Problem jest znany i "
  "opisany w literaturze pomiarow wilgotnosci ziarna - tyle ze dotyczy "
  "metod mikrofalowych, a nie NIR. W NIR problem jest jeszcze gorszy, "
  "bo NIR widzi tylko warstwe powierzchniowa.", 8.8)

h2("2.1 Metody mikrofalowe: gestosc nasypowa to glowny problem")
p("W metodach dielektrycznych gestosc nasypowa zmienia przenikalnosc w ten "
  "sam sposob co wilgotnosc. Literatura nazywa to wprost 'main problem "
  "faced by microwave grain moisture measuring technology' i rozwiazuje "
  "przez funkcje niezalezna od gestosci (Trabelsi i in.), ktora wykorzystuje "
  "DWA pomiary: czesc rzeczywista i urojona przenikalnosci. Kluczowe: "
  "potrzebne sa DWA niezaleznie dzialajace kanaly, a nie jeden powtorzony "
  "cztery razy.", 8.8)
p("To jest dokladnie to, czego brakuje w moim modelu: dwa parametry "
  "fizyczne (parowanie i straty) daja dwie niezalezne informacje. Jeden "
  "wspolczynnik S i jeden wspolczynnik absorpcji - nie.", 8.8)

h2("2.2 NIR: dane, ktore pozwalaja policzyc skale bledu")
table([
    ["Parametr", "Wartosc", "Zrodlo"],
    ["Gestosc nasypowa pszenicy", "718-805 kg/m3", "Kansas State, bulk flow wheat"],
    ["Gestosc wlasciwa (bielmo)", "1367-1405 kg/m3", "tamze, true density"],
    ["Porowatosc zasypu", "41-48 %", "1 - rho_b/rho_t"],
    ["Sciśliwosc zasypu", "4,84-7,99 %", "tamze, Carr index"],
    ["Wzrost S przy ubiciu", "8 % (2,00 -> 2,16)", "S prop (1-porowatosc)"],
], [52, 44, 60])
box("PRZELICZENIE NA BLAD W WILGOTNOSCI (dokladnie to, o co chodzi):\\n\\n"
    "  ubicie o 8 %  ->  WI zmienia sie o 1,06 %\\n"
    "  czulosc WI   ->  0,923 % na 1 pkt proc. wilgotnosci\\n"
    "  --------------------------------------------------\\n"
    "  BLAD OD UBICIE = 1,2 pkt proc. wilgotnosci\\n\\n"
    "Dla porownania: cale pasmo robocze to 10-25 %, a celem jest +-0,5. "
    "Zaklocenie od ubicie jest 2,4x wieksze od calego budzetu bledu.", "bad")

h2("2.3 Co jeszcze mowi literatura - i czego NIE mowi")
p("Artykul o spektroskopii NIR dla zbiorow (MDPI Foods 2026) podaje, ze "
  "zmiennosc widmowa probek CALEGO ziarna jest 2,9x wieksza niz proszku "
  "dla pszenicy - i przypisuje to 'niejednorodnej strukturze wewnetrznej "
  "i wzmocnionemu rozpraszaniu'. Czyli dokladnie temu, co policzylem.", 8.8)
p("Artykul o wplywie gestosci na widma NIR (ASABE 2017) mierzy wplyw "
  "grubosci warstwy od 1 ziarna do 20 mm i podaje, ze 10 mm to minimum "
  "dla 'akceptowalnego' pomiaru. To potwierdza, ze grubosc i upakowanie "
  "sa realnym problemem, ale NIE daje modelu, ktory by go rozdzielal od "
  "wilgotnosci.", 8.8)
box("WNIOSEK Z LITERATURY: nikt nie twierdzi, ze NIR reflectance z jednej "
    "fotodiody potrafi rozdzielic wilgotnosc od upakowania. Komercyjne "
    "analizatory NIR (np. Perten, Bruins) rozwiazuja to przez POWTARZALNA "
    "KOMORE o stalej objetosci i stalej procedurze napelniania - czyli przez "
    "usuniecie zmiennosci, a nie przez jej rozdzielenie optyczne. To jest "
    "wlasciwy kierunek i on jest tanszy niz piąty kanal.", "good")

# ================================================================ 3. CO DALEJ
pdf.add_page()
h1("3. Co z tym zrobic - cztery warianty, policzone")

p("Sprawdzone cztery drogi wyjscia. Kazda ma policzona skutecznosc, a nie "
  "opinia 'powinno pomoc'.", 8.8)

h2("Wariant A: drugi niezalezny parametr optyczny (transmisja)")
p("Kubelka-Munk daje dwa parametry: odbicie R i transmisje T. Zmierzenie "
  "obu daje dwie niezalezne liczby z tego samego materialu. Ale: przy "
  "warstwie 45 mm transmisja pszenicy jest praktycznie zerowa - swiatlo "
  "nie przechodzi przez 45 mm ziarna. Trzebaby warstwy cienkiej (2-3 mm), "
  "co z kolei lamie zalozenie o nieskonczonej warstwie i wprowadza zaleznosc "
  "od grubosci. Odrzucone: nie da sie pogodzic z wymogiem 45 mm.", 8.8)

h2("Wariant B: kanal, gdzie S zalezy od lambdy inaczej")
p("Rozpraszanie zalezy od stosunku rozmiaru czastki do dlugosci fali. "
  "Pszenica ma 2,8 mm, fala 0,9-1,05 um - parametr rozmiaru ok. 3000. "
  "W tym zakresie zaleznosc S(lambda) jest slaba: S(1050)/S(890) = 1,2 "
  "nawet przy czystym prawie Rayleigha (lambda^-4). Czyli kanaly 890 i "
  "1050 roznia sie wspolczynnikiem rozpraszania o 20 %, a nie o rzedy "
  "wielkosci. Za malo, zeby rozdzielic.", 8.8)

h2("Wariant C: zmierzyc gestosc nasypowa niezaleznie (REKOMENDOWANY)")
p("Waga + znana objetosc kubka daje gestosc nasypowa wprost. Wtedy model "
  "ma DWA wejscia niezalezne: cztery amplitudy i gestosc. Kalibracja staje "
  "sie regresja wielowymiarowa, a nie jednowymiarowa.", 8.8)
table([
    ["Element", "Koszt", "Efekt"],
    ["Waga 0,1 g (kuchenna)", "ok. 60 zl", "gestosc nasypowa z dokladnoscia 0,4 %"],
    ["Procedura: zwazyc przed nasypaniem", "0 zl", "druga zmienna niezalezna"],
    ["Kalibracja: 5 wejsc zamiast 4", "0 zl", "rozdzielenie mc od ubicie"],
], [70, 30, 76])
p("Blad pomiaru masy 0,1 g na 195 g to 0,05 %. Blad objetosci kubka: "
  "jesli kubek jest wykonany z tolerancja 1 %, to gestosc znamy z "
  "dokladnoscia 1 %, czyli lepiej niz potrzeba (zaklocenie od ubicie to "
  "8 %). Waga rozwiazuje problem z zapasem 8x.", 8.8)

h2("Wariant D: komora o stalej objetosci i stalej procedurze")
p("To jest to, co robia komercyjne analizatory: komora wypelniana zawsze "
  "tak samo, ubijana zawsze tak samo. Zmiennosc znika, zamiast byc "
  "rozdzielana. Koszt: przeprojektowanie kubka. Efekt: dziala, ale tylko "
  "jesli procedura jest naprawde powtarzalna - a to trzeba zmierzyc.", 8.8)
box("REKOMENDACJA: C + D razem. Waga daje informacje, komora ogranicza "
    "zmiennosc. To sa dwa niezalezne zabezpieczenia i oba sa tansze niz "
    "piąty kanal optyczny (laser 980 nm kosztuje 33 zl, ale wymaga nowej "
    "optyki, nowego okna i nowej kalibracji).", "good")

# ================================================================ 4. CO TO ZMIENIA
pdf.add_page()
h1("4. Co to zmienia w projekcie")

table([
    ["Obszar", "Bylo", "Jest"],
    ["Uzasadnienie 4 kanalow", "4 niezalezne skrzyzowane informacje",
     "1 informacja powtorzona 4x - DO PRZEPISANIA"],
    ["Kanal 890 nm jako referencja", "kompensuje rozpraszanie",
     "nie kompensuje - model tego nie pozwala"],
    ["Budzet bledu", "1,2 pkt proc. od probkowania",
     "+1,2 pkt proc. od ubicie (sumuja sie)"],
    ["Procedura pomiaru", "nasypac do pelna", "zwazyc, nasypac, odczytac objetosc"],
    ["BOM", "bez wagi", "+1 waga 0,1 g (ok. 60 zl)"],
    ["Kalibracja", "MC = f(4 amplitudy)", "MC = f(4 amplitudy, gestosc nasypowa)"],
], [48, 62, 66], size=8.0)

h2("4.1 Ktore dokumenty sa bledne")
table([
    ["Dokument", "Rozdzial", "Co jest zle"],
    ["00 karta", "rozdz. 11-12", "uzasadnienie 4 kanalow jako niezaleznych"],
    ["02 audyt", "rozdz. 3 (wybor kanalow)", "kanal 890 jako referencja rozpraszania"],
    ["03 bilans", "rozdz. 8 (probkowanie)", "brak wplywu ubicie na budzet"],
    ["PLAN_BUDOWY", "etap 2-4", "procedura bez zwazania proby"],
], [40, 56, 80], size=8.0)
p("Poprawienie tych czterech miejsc to nastepny krok - nie da sie tego "
  "zrobic mechanicznie, bo kazde wymaga przepisania argumentacji, a nie "
  "tylko podmiany liczby. Dlatego nie robie tego w tej samej turze, w "
  "ktorej znalazlem blad: najpierw dowod (ten dokument), potem poprawki.", 8.8)

h2("4.2 Czego NIE twierdze")
box("Nie twierdze, ze czujnik nie zadziala. Twierdze, ze NIE ZADZIALA "
    "TAK JAK JEST OPISANY - bez pomiaru gestosci nasypowej. Po dodaniu "
    "wagi problem znika, a architektura czterech kanalow nadal ma sens: "
    "daje redundancje i kompensacje dryftu zrodel (co jest prawdziwe i "
    "niezalezne od tego raportu), tylko nie daje czterech niezaleznych "
    "informacji o probie.", "info")
p("To rozroznienie jest wazne, bo latwo przeskoczyc do 'projekt jest "
  "do wyrzucenia'. Nie jest. Elektronika, optyka i mechanika zostaja - "
  "zmienia sie INTERPRETACJA danych i dochodzi jeden pomiar.", 8.8)

h2("4.3 Co potwierdzilem przy okazji")
table([
    ["Twierdzenie", "Status", "Jak sprawdzone"],
    ["Gestosc wlasciwa pszenicy 1,35", "POTWIERDZONA", "literatura: 1,37-1,41"],
    ["Porowatosc zasypu 41-48 %", "POTWIERDZONA", "1 - rho_b/rho_t z literatury"],
    ["S proporcjonalne do (1-porowatosc)", "ZALOZENIE", "model, nie pomiar"],
    ["Sciśliwosc 4,8-8,0 %", "POTWIERDZONA", "Carr index, Kansas State"],
    ["Czulosc wzrasta 1,03 -> 1,35 %", "OBLICZONA", "po rozdzieleniu gestosci"],
], [62, 34, 80], size=8.0)

# ================================================================ 5. SPROSTOWANIE
pdf.add_page()
h1("5. Sprostowanie wlasnego wniosku: degeneracja jest dokladna tylko przy alpha_dry = 0")

p("Po napisaniu rozdzialow 1-4 sprawdzilem wlasny wniosek tak samo, jak "
  "sprawdzalem cudze liczby. Wyszedl blad - i to blad, ktory zmienia "
  "WNIOSEK PRAKTYCZNY, choc nie zmienia faktu, ze architektura jest zla.", 8.8)

h2("5.1 Co bylo nieprecyzyjne")
p("Rownanie R = f(K/S) jest prawdziwe. Ale K nie jest rowne wylacznie "
  "2*alpha_w*vw - realne ziarno ma sucha mase, ktora pochlania na kazdej "
  "dlugosci fali w podobnym stopniu (owertony C-H, N-H, O-H). W modelu jest "
  "to ALPHA_DRY = 0,030 1/cm.", 8.8)
mono("K_i = 2 * alpha_w(lambda_i) * vw + ALPHA_DRY")
p("Ten skladnik NIE skaluje sie z vw. Dzieki temu K_890/K_975 zalezy od "
  "wilgotnosci, a nie tylko od stalej materialowej - i uklad przestaje byc "
  "dokladnie zdegenerowany.", 8.8)

h2("5.2 Ile dokladnie brakuje do rozdzielenia")
p("Miarą jest kat miedzy wektorem 'jak zmienia sie R, gdy rosnie "
  "wilgotnosc' a wektorem 'jak zmienia sie R, gdy rosnie upakowanie'. "
  "Przy 180 st. sa antyrownolegle - nic nie rozdzielisz.", 8.8)
table([
    ["alpha_dry", "kat [st.]", "cond (S abs.)", "cond (S rel.)", "ocena"],
    ["0,000", "180,0000", "inf", "inf", "DEGENERACJA"],
    ["0,010", "175,2188", "108,7", "215,3", "zle"],
    ["0,030", "169,1248", "57,2", "113,6", "zle"],
    ["0,060", "163,7505", "47,3", "94,2", "umiarkowane"],
], [24, 26, 30, 30, 46], size=7.8)
box("UWAGA METODOLOGICZNA: cond zalezy od tego, czy S traktuje sie jako "
    "bezwzgledne [1/cm], czy wzgledne [%] - te same dane daja 57,2 albo "
    "113,6. Dlatego podaje sie ZAWSZE kat miedzy wektorami, ktory od "
    "skalowania nie zalezy. Dwie rozne liczby cond dla tego samego ukladu "
    "to nie sprzecznosc, ale latwo na tym zbudowac falszywy wniosek.", "info")

h2("5.3 Bez szumu uklad DZIALA - i to jest pulapka")
p("Rozwiazanie analityczne (bez zadnego solvera, zeby nie bylo watpliwosci, "
  "ze to artefakt numeryczny) odtwarza parametry dokladnie:", 8.8)
table([
    ["Prawda", "Odtworzone", "Blad"],
    ["16,0 %, S = 2,00", "16,0000 %, S = 2,0000", "+0,0000 pkt"],
    ["12,8 %, S = 1,60", "12,8000 %, S = 1,6000", "-0,0000 pkt"],
    ["20,0 %, S = 2,50", "20,0000 %, S = 2,5000", "+0,0000 pkt"],
], [50, 58, 40])
p("Gdyby to byl koniec analizy, mozna by powiedziec: 'jest OK, uklad "
  "rozwiazywalny'. To jest dokladnie ta pulapka, w ktora wpadlem pisząc "
  "pierwsza wersje tego raportu - i w ktora latwo wpaść, bo test bez szumu "
  "zawsze wyglada dobrze.", 8.8)

h2("5.4 Z szumem uklad jest bezuzyteczny")
p("Uwarunkowanie 114 mnozy szum ok. 110-krotnie. Monte Carlo, 200 probek "
  "przy wilgotnosci 16 %:", 8.8)
table([
    ["Szum na R", "Wynik", "Ocena"],
    ["1e-4 (szum wzmacniacza)", "16,00 +- 0,04 pkt", "OK"],
    ["1e-3", "15,99 +- 0,37 pkt", "na granicy"],
    ["3e-3", "16,18 +- 1,17 pkt", "za duzo"],
    ["1,5e-2 (dryft zrodel, 5 K)", "17,35 +- 7,62 pkt", "BEZUZYTECZNE"],
], [52, 52, 44])
box("Dryft mocy LED/lasera to -0,3 %/K (Vishay, nota TSHF5410). Przy "
    "roznicy 5 K miedzy kalibracja a pomiarem daje 1,5 % - i to sam ten "
    "dryft, bez zadnych innych bledow, rozsypuje wynik na +-7,6 pkt proc. "
    "wilgotnosci. Czyli: uklad jest matematycznie rozwiazywalny, a "
    "praktycznie nie jest.", "bad")

# ================================================================ 6
h1("6. Wniosek, ktory sie NIE zmienil - i ktory sie wzmocnil")

p("Nie zmienilo sie: cztery kanaly nie daja czterech niezaleznych "
  "informacji. Zmienilo sie uzasadnienie i stalo sie mocniejsze:", 8.8)
p("Pierwotnie: 'uklad jest dokladnie zdegenerowany, wiec nic nie zmierzysz'. "
  "To bylo za mocne - i przez to latwe do obalenia przez kogokolwiek, kto "
  "doda alpha_dry.", 8.8)
p("Poprawnie: 'uklad jest tak zle uwarunkowany, ze odzyskanie dwoch "
  "niewiadomych z czterech amplitud wymaga szumu ponizej 1e-3, czyli "
  "stabilnosci zrodel lepszej niz 0,1 % - a to jest drozsze i trudniejsze "
  "niz zwazenie proby'.", 8.8)
box("TO JEST WNIOSEK O CHARAKTERZE INZYNIERSKIM, NIE MATEMATYCZNYM. "
    "Matematyka mowi 'da sie'. Inzynieria mowi 'nie za te pieniadze'. "
    "Dlatego rozwiazaniem jest waga za 60 zl, a nie stabilizowany laser "
    "za kilka tysiecy zlotych.", "good")

h2("6.1 Poprawiona droga obliczen")
p("Skoro S jest znane z wagi, mc wychodzi z JEDNEGO kanalu wprost, bez "
  "inwersji i bez wzmocnienia szumu:", 8.8)
mono("K/S = F(R)   =>   vw = (F(R)*S - ALPHA_DRY) / (2*alpha_w)\n"
     "mc = vw / RHO_ZIARNA * 100")
table([
    ["Blad S", "Blad mc"],
    ["1,0 %", "0,18 pkt"],
    ["0,4 %", "0,07 pkt"],
    ["0,1 %", "0,02 pkt"],
], [40, 40])
p("Waga 0,1 g na probe 195 g daje blad masy 0,05 %; kubek z tolerancja "
  "1 % daje gestosc nasypowa z bledem 1 %, czyli mc +-0,18 pkt. "
  "To miesci sie w celu +-0,5 pkt z zapasem 2,8x.", 8.8)

h2("6.2 Poprawiony budzet bledu")
table([
    ["Skladnik", "Bez wagi", "Z waga"],
    ["Szum wzmacniacza", "0,04 pkt", "0,04 pkt"],
    ["Dryft zrodel (po kompensacji Vf(T))", "0,25 pkt", "0,25 pkt"],
    ["Powtarzalnosc nasypania", "0,72-1,2 pkt", "0,18 pkt"],
    ["Kwantyzacja ADC 12 bit", "0,02 pkt", "0,02 pkt"],
    ["SUMA (pierw. kw.)", "~0,8-1,2 pkt", "~0,31 pkt"],
], [62, 44, 42], size=8.0)
box("Po dodaniu wagi suma bledu spada ponizej celu +-0,5 pkt. Bez wagi "
    "nie ma szans - i zadna zmiana optyki ani elektroniki tego nie naprawi, "
    "bo problem jest w tym, ze dwie niewiadome probujemy wyliczyc z tych "
    "samych danych.", "good")

pdf.output(OUT)
print("OK ->", OUT)
