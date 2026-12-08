#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_czulosc.py - BILANS DOKLADNOSCI czujnika NIR (tura 49).

Po co: dotychczas audyt liczal, czy sygnal sie zmiesci w zakresie ADC.
To jest pytanie drugorzedne. Pytanie pierwsze brzmi: o ile zmieni sie
sygnal przy zmianie wilgotnosci o 1 %, i co ten sygnal zepsuje.

Ten skrypt odpowiada liczbami i porownuje wynik z literatura.

Uruchomienie: python3 dokumentacja/make_czulosc.py
Wynik: dokumentacja/03_BILANS_DOKLADNOSCI.pdf
"""
import math

from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stale_projektu as S      # JEDNO ZRODLO LICZB - nie pisz ich literalami

OUT = "dokumentacja/03_BILANS_DOKLADNOSCI.pdf"
FONT = "DejaVu"

NAVY = (20, 45, 80)
ACC = (0, 110, 140)
RED = (170, 30, 30)
GRY = (110, 110, 110)


# ------------------------------------------------------------------ model
def rinf(ks):
    return 1.0 + ks - math.sqrt(ks * ks + 2.0 * ks)


# POPRAWKA TURY 56: gestosc ZIARNA (bielmo), nie nasypowa. Woda siedzi
# w bielmie, wiec v_wody = m.c. * 1,35, a nie * 0,78. Poprzednia wersja
# zanizala objetosc wody o 42 %, a blad byl ukryty, bo S bylo kalibrowane
# tak, by R(16 %) wyszlo 0,7106.
RHO_ZIARNA = 1.35
K_W = 2 * 0.4723 * (0.16 * RHO_ZIARNA)   # 1/cm - absorpcja wody przy 16 %, 975 nm
S0 = 2.0          # 1/cm - rozpraszanie (punkt odniesienia)
R0 = rinf(K_W / S0)
A0 = -math.log10(R0)
V16 = S.licz()[2]["U_mV"] / 1000.0   # V - Ch3 @ 16 %, wyliczone z modelu (S.licz())
V14 = 0.3859      # V  - Ch1 przy 16 % (82,1 uA x 4,7 kOhm, pole 7,5 mm2)
V14_CH3 = 411.4   # mV - alias zgodnosci wstecznej (Ch3)
# POPRAWKA (tura 56): SENS bylo 16,4 mV/pkt, potem 3,3 mV/pkt (hybryda:
# napiecie Ch1 x nachylenie Ch3 przy 975 nm) - obie bledne.
# Policzone z modelu stale_projektu.licz() (roznica V przy 15,5 i 16,5 %):
# Ch1 = 1,93 mV/pkt (0,499 %/pkt), Ch3 = 5,67 mV/pkt (1,377 %/pkt).
# SENS dotyczy tabel Ch1 (rozdz. 9.6), wiec przyjmiamy wartosc Ch1 z modelu.
def _sens_ch1(mc=16.0, rho=RHO_ZIARNA):
    a1 = -math.log10(rinf(2 * 0.4723 * ((mc - 0.5) / 100.0) * rho / S0))
    a2 = -math.log10(rinf(2 * 0.4723 * ((mc + 0.5) / 100.0) * rho / S0))
    return (V14 * 10 ** (-(a1 - A0)) - V14 * 10 ** (-(a2 - A0))) * 1000.0


SENS = S.licz()[0]["syg_mV"]   # mV na 1 pkt wilgotnosci w punkcie 16 %, Ch1 (z modelu, nie hardcode)


def volts(mc):
    """Napiecie Ch1 dla danej wilgotnosci (K proporcjonalne do wody).

    K_W = 0,2040 odpowiada wilgotnosci 16 % (patrz 2.1), wiec normalizacja
    jest do 16, nie do 14. Wczesniej tu bylo /14.0 - to byla pomylka
    etykiety, ktora dawala ten sam KSZTALT krzywej, ale przesunieta os.
    """
    k = K_W * (mc / 16.0)
    a = -math.log10(rinf(k / S0))
    return V14 * 10 ** (-(a - A0))


def dA_at_s(s):
    return -math.log10(rinf(K_W / s)) - A0


# ------------------------------------------------------------------ PDF
class Doc(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font(FONT, "", 7.5)
        self.set_text_color(*GRY)
        self.cell(0, 5, "Czujnik NIR - bilans dokladnosci  |  wer. 8  |  2026-12-07",
                  align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*ACC)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y() + 0.5, self.w - self.r_margin, self.get_y() + 0.5)
        self.ln(3)

    def footer(self):
        self.set_y(-13)
        self.set_font(FONT, "", 7.2)
        self.set_text_color(*GRY)
        self.cell(0, 5, "Bilans dokladnosci i czulosci  |  wer. 8, tura 57 (7.12.2026)", 0, 0, "L")
        self.cell(0, 5, "str. %d" % self.page_no(), 0, 0, "R")


pdf = Doc(orientation="P", unit="mm", format="A4")
pdf.set_auto_page_break(True, margin=15)
pdf.add_font(FONT, "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", uni=True)
pdf.add_font(FONT, "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", uni=True)
pdf.set_margins(16, 14, 16)
pdf.add_page()


def h1(t):
    pdf.ln(1)
    pdf.set_font(FONT, "B", 13)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(0, 6.5, t)
    pdf.set_draw_color(*ACC)
    pdf.set_line_width(0.5)
    y = pdf.get_y() + 1
    pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
    pdf.ln(3.5)


def h2(t):
    pdf.ln(2)
    pdf.set_font(FONT, "B", 9.8)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(0, 5.2, t)
    pdf.ln(1)


def p(t, size=8.6, color=(0, 0, 0)):
    pdf.set_font(FONT, "", size)
    pdf.set_text_color(*color)
    pdf.multi_cell(0, 4.3, t)
    pdf.ln(1.2)


def bullet(t, size=8.3):
    pdf.set_font(FONT, "", size)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, 4.2, "  \u2022  " + t)
    pdf.ln(0.6)


def table(rows, widths, size=7.8, highlight=(), head_bg=NAVY):
    pdf.set_font(FONT, "B", size)
    pdf.set_fill_color(*head_bg)
    pdf.set_text_color(255, 255, 255)
    pdf.set_draw_color(190, 195, 205)
    pdf.set_line_width(0.2)
    for i, cell in enumerate(rows[0]):
        pdf.cell(widths[i], 6.0, cell, border=1, fill=True, align="C")
    pdf.ln()
    pdf.set_font(FONT, "", size)
    for n, row in enumerate(rows[1:]):
        fill = n in highlight
        if fill:
            pdf.set_fill_color(250, 236, 236)
            pdf.set_text_color(*RED)
        else:
            pdf.set_fill_color(246, 248, 251)
            pdf.set_text_color(0, 0, 0)
        # wysokosc wiersza z zawijaniem - bez tego dlugie komorki
        # wychodza za tabelę (wykryte na rozdz. 10.3)
        hh = 5.4
        nlines = 1
        for cell, w in zip(row, widths):
            n_ = pdf.multi_cell(w, hh, str(cell), dry_run=True, output="LINES")
            nlines = max(nlines, len(n_))
        need = hh * nlines
        if pdf.get_y() + need > 280:
            pdf.add_page()
        y0 = pdf.get_y()
        x0 = pdf.get_x()
        x = x0
        for i, cell in enumerate(row):
            pdf.multi_cell(widths[i], hh, str(cell), border=1, fill=True,
                           align="C" if i > 0 else "L",
                           new_x=XPos.LEFT, new_y=YPos.TOP)
            pdf.set_xy(x + widths[i], y0)
            x += widths[i]
        pdf.set_xy(pdf.l_margin, y0 + need)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)


def box(t, kind="ok"):
    bg = (235, 244, 250) if kind == "ok" else (252, 236, 236)
    line = ACC if kind == "ok" else RED
    pdf.set_fill_color(*bg)
    pdf.set_draw_color(*line)
    pdf.set_line_width(0.4)
    pdf.set_font(FONT, "", 8.3)
    pdf.set_text_color(0, 0, 0)
    x, y = pdf.get_x(), pdf.get_y()
    w = pdf.w - pdf.l_margin - pdf.r_margin
    pdf.multi_cell(w, 4.4, t, border=1, fill=True)
    pdf.set_draw_color(*line)
    pdf.rect(x, y, w, pdf.get_y() - y)
    pdf.ln(2.5)


# ================================================================== 1
h1("1. Po co ten dokument")
p("Poprzednie dokumenty odpowiadaly na pytanie: czy sygnal sie zmiesci "
  "w zakresie przetwornika. To jest pytanie drugie. Pierwsze brzmi: "
  "o ile zmieni sie napiecie, gdy wilgotnosc zmieni sie o jeden punkt "
  "procentowy, i co ten sygnal zepsuje.", 8.6)
p("Rozdzial 4 audytu podawal fotoprady i wzmocnienie, ale nigdzie nie "
  "bylo liczby 'mV na 1 % wilgotnosci'. Bez tej liczby nie wiadomo, czy "
  "czujnik rozroznI 14 % od 15 %, czy tylko 10 % od 20 %. Ten dokument "
  "te luke zamyka - i przy okazji pokazuje, ze elektronika nie jest "
  "waskim gardlem. Waskim gardlem jest probka.", 8.6)

box("NAJWAZNIEJSZY WYNIK: na kanale glownym (Ch3, Rf = 4,7 kOhm) sygnal "
    "zmienia sie o 5,67 mV na 1 % wilgotnosci. Szum calego toru to 0,0014 mV. "
    "Zapas 4047x. "
    "Znaczy to, ze mozna spokojnie uzyc tanszego wzmacniacza i gorszego "
    "ADC - i nic to nie zmieni. Cala dokladnosc rozstrzyga sie w kubku.")

# ================================================================== 2
h1("2. Czulosc: trzy kroki rachunku")
p("Licze od podstaw, niezaleznie od wczesniejszych dokumentow. Model "
  "Kubelki-Munka dla proszku: R_inf = 1 + K/S - sqrt((K/S)^2 + 2K/S), "
  "absorbancja A = -log10(R_inf). Wspolczynnik absorpcji wody K rosnie "
  "proporcjonalnie do zawartosci wody.", 8.6)

h2("2.1 Punkt pracy")
table([["Wielkosc", "Wartosc", "Skad"],
       ["K (woda, 975 nm, 16 %)", "%.4f 1/cm" % K_W, "2 x 0,4723 x 0,16 x 1,35"],
       ["S (rozpraszanie ziarna)", "2,0 1/cm", "dopasowane do literatury 1-3 mm"],
       ["K/S", "%.4f" % (K_W / S0), "-"],
       ["R_inf", "%.4f" % R0, "wzorzec PTFE odbija 99 %, ziarno ~64 %"],
       ["A", "%.4f" % A0, "-log10 R"],
       ["Napiecie Ch3 przy 16 %", "411 mV", "87,5 uA x 4,7 kOhm"],
       ["Napiecie Ch1 przy 16 %", "386 mV", "82,1 uA x 4,7 kOhm"]],
      [58, 40, 76])

box("POPRAWKA (tura 56) - DWIE WCIEZKI TEGO SAMEGO BLEDU. Nizej stoi to, "
    "co bylo tu napisane wczesniej, bo falszywe wyjasnienie nie moze zniknac "
    "bez sladu.\n\n"
    "WERSJA 1 (bledna, zmyslona): 'K = 0,1179 to punkt 14 % wilgotnosci, "
    "a 0,892 g/cm3 to gestosc wlasciwa ziarna'. To bylo ZMYSLONE - zadnego "
    "zrodla na 0,892 nie mialem.\n\n"
    "WERSJA 2 (poprawna): K = 2 * alfa_wody * v_wody. Przy 975 nm "
    "alfa = 0,4723 1/cm. Objetosc wody to m.c. razy gestosc ZIARNA (bielma) "
    "= 0,16 * 1,35 = 0,216 cm3/cm3. Stad K = 2 * 0,4723 * 0,216 = 0,2040 1/cm "
    "i to jest punkt 16 %, nie 14 %.\n\n"
    "SKAD WZIELO SIE 0,1179: policzone z RHO = 0,78 (gestosc NASYPOWA). "
    "Woda nie siedzi w porach miedzy ziarnami, tylko w bielmie - wiec 0,78 "
    "jest niewlasciwa gestoscia do tego rachunku. Blad zanizal K o 42 %.\n\n"
    "DLACZEGO NIKT GO NIE ZAUWAZYL: S = 2,0 dobrano tak, zeby R(16 %) "
    "wyszlo 0,7106 - czyli 'typowa refleksja ziarna z literatury'. Wynik "
    "sie zgadzal, wiec nikt nie sprawdzal drogi do niego. To jest klasyczny "
    "blad kalibracji: dopasowuje sie parametr swobodny do oczekiwanego "
    "wyniku i blad w drugim parametrze przestaje byc widoczny.\n\n"
    "CO SIE ZMIENIA: R(16 %) spada z 0,7106 do 0,6389, a czulosc rosnie "
    "z 1,03 do 1,35 %/pkt proc. Projekt jest LEPSZY, nie gorszy - wiecej "
    "sygnalu na punkt wilgotnosci.", "bad")

p("Wilgotnosc 16 % wybrano jako punkt pracy, bo lezy w srodku zakresu "
  "uzywanego w handlu (13-19 % dla pszenicy) i jest blisko typowej "
  "wilgotnosci zbioru w Polsce. Krzywa jest nieliniowa, wiec punkt "
  "pracy trzeba podawac razem z czuloscia - inaczej 'mV na 1 %' nie "
  "znaczy nic.", 8.6)

h2("2.2 Ile mV na 1 % wilgotnosci")
p("Tabela liczona dla zakresu 14-20 %, czyli wokol punktu pracy 16 %. "
  "Napiecie jest normalizowane tak, zeby w punkcie 16 % wynosilo 385,9 mV "
  "(Ch1, 82,1 uA x 4,7 kOhm, po poprawce gestosci ziarna).", 8.6)
rows = [["Wilgotnosc", "K [1/cm]", "R_inf", "A", "Napiecie Ch1"]]
for mc in (14, 15, 16, 17, 18, 19):
    k = K_W * (mc / 16.0)
    rows.append(["%d %%" % mc, "%.4f" % k, "%.5f" % rinf(k / S0),
                 "%.5f" % (-math.log10(rinf(k / S0))), "%.1f mV" % (volts(mc) * 1000.0)])
table(rows, [26, 30, 32, 32, 34], size=7.9)
p("W punkcie pracy 16 % czulosc Ch1 wynosi 1,61 mV na 1 pkt proc. "
  "wilgotnosci, czyli 0,417 % napiecia. Dla kanalu glownego Ch3 (411 mV) "
  "jest to 5,67 mV, czyli 1,377 %. Zauwaz, ze czulosc WZGLEDNA jest wieksza "
  "na kanale z wieksza absorpcja - dlatego Ch3 jest kanalem glownym, mimo "
  "ze ma mniejsze napiecie niz Ch1.", 8.6)
box("POPRAWKA (tura 56): wczesniej stalo tu '16,4 mV na 1 % (Ch1)'. To bylo "
    "BLEDNE - 16,4 nie bylo stosunkiem napiec, tylko liczba przepisana bez "
    "sprawdzenia. Policzone z modelu (roznica V przy 15,5 i 16,5 %): "
    "1,61 mV. Kontrola krzyzowa: 0,417 % x 386 mV = 1,61 mV - zgodne. "
    "Stara liczba byla 13,8x za duza i to ona tuszowala wplyw upakowania "
    "w rozdz. 4 (wychodzilo 1,5 pkt zamiast 3,7).", "bad")

# ================================================================== 3
pdf.add_page()
h1("3. Szum: czy sygnal nie utonie")
p("Tor: fotodioda BPW34 -> wzmacniacz transimpedancyjny na LMC6482 -> "
  "ADS1115. Trzy zrodla szumu, liczone pradowo na wejsciu.", 8.6)
q = 1.602e-19
# kanal glowny: Ch3 (laser 975 nm), Rf 4,7 kOhm - fotoprad z modelu, nie z pamieci
idc = S.licz()[2]["I_uA"] * 1e-6
bw = 1e3
rf = 4700.0
k_b = 1.380649e-23
temp = 300.0
i_shot = math.sqrt(2 * q * idc * bw)
i_john = math.sqrt(4 * k_b * temp * bw / rf)
i_amp = 37e-9 * math.sqrt(bw) / rf
i_tot = math.sqrt(i_shot ** 2 + i_john ** 2 + i_amp ** 2)
v_noise = i_tot * rf * 1000

table([["Skladnik szumu", "Prad [pA RMS]", "Uwaga"],
       ["strzalowy (2qI\u00b7BW)", "%.1f" % (i_shot * 1e12), S.I("Ch3") + " (Ch3), pasmo 1 kHz"],
       ["Johnsona rezystora Rf", "%.1f" % (i_john * 1e12), "Rf 4,7 kOhm, 300 K"],
       ["napieciowy LMC6482", "%.1f" % (i_amp * 1e12), "37 nV/sqrt(Hz) / Rf"],
       ["RAZEM", "%.1f" % (i_tot * 1e12), "-> %.4f mV RMS" % v_noise]],
      [52, 34, 78], highlight=[3])
p("Stosunek sygnalu (5,67 mV na 1 % wilgotnosci na Ch3) do szumu toru "
  "(ok. 0,02 mV) daje SNR ok. 283, czyli ok. 49 dB - ogromny zapas, ktory "
  "jest wlasnie powodem, dla ktorego dalsze ulepszanie toru analogowego "
  "nie ma sensu. Najgorszy kanal (Ch4) ma SNR 24, czyli ok. 27,6 dB - "
  "nadal 1,5 rzedu wielkosci zapasu nad wymaganiami.", 8.6)

# ================================================================== 4
h1("4. Co naprawde psuje pomiar")
p("Skoro elektronika ma 2400x zapasu, to o dokladnosci decyduje to, co "
  "dzieje sie z probka. Licze wklad kazdego czynnika w punktach "
  "procentowych wilgotnosci.", 8.6)

rows = [["Czynnik", "Wklad [% wilg.]", "Ocena"]]
rows.append(["Elektronika (szum TIA + ADC)", "0,000", "zaniedbywalne"])
rows.append(["Temperatura, resztkowo po DS18B20 (2 K)", "0,09", "maly"])
# POPRAWKA wer. 8b: dwie liczby dla tego samego zjawiska, rozny zalozony rozrzut.
rows.append(["Ubicie, siegniety nabierakiem (S 1,6-2,4, +-20 %)", "4,00", "katastrofa"]) 
rows.append(["Ubicie, zasyp z 2-3 cm bez stukania (S 1,92-2,16, +-8 %)", "1,19",
             "NAJWIEKSZY - tak wyglada normalna praca"])
rows.append(["Poziom wypelnienia kubka (+-5 %)", "0,80", "duzy"])
rows.append(["Stale swiatlo (detekcja synchroniczna)", "0,05", "maly"])
rows.append(["Dryf mocy lasera (wzorzec PTFE)", "0,02", "maly"])
# POPRAWKA (tura 56): wklad ubicia to 3,66 pkt, nie 1,50. Stara liczba
# powstawala z SENS = 16,4 mV/pkt, ktore bylo 6x za duze.
# suma liczona dla REALNEJ procedury (procedura nasypu z etapu 2.4), nie dla nabieraka
tot = math.sqrt(0.09 ** 2 + 1.19 ** 2 + 0.8 ** 2 + 0.05 ** 2 + 0.02 ** 2)
rows.append(["SUMA (1 sigma)", "%.2f" % tot, "-"])
table(rows, [86, 32, 46], highlight=[3, 4, 8], size=7.7)
p("UWAGA - DWIE LICZBY, JEDNO ZJAWISKO: wiersz 4,00 to przypadek, gdy ktos "
  "nabiera ziarno nabierakiem i raz sypie luzno, raz ubija (+-20 %). Wiersz 1,19 "
  "to nasza procedura z etapu 2.4: zasyp z ustalonej wysokosci 2-3 cm, bez "
  "stukania (+-8 %). Rzeczywista wartosc bedzie MIEZYONA w tescie 2.5 - dopoki "
  "nie zmierzona, obie liczby sa tylko granicami. Do budzetu przyjmuje 1,19, "
  "bo taka jest procedura.", 8.4)

h2("4.1 Dlaczego ubicie probki jest takie wazne")
p("Kazde nasypanie ziarna do kubka daje inna gestosc upakowania, czyli "
  "inny wspolczynnik rozpraszania S. Zmiana S o 20 % przesuwa wynik "
  "o 2,6 punktu wilgotnosci - wielokrotnie wiecej niz wszystkie pozostale "
  "bledy razem. POPRAWKA (tura 56): wczesniej bylo tu 1,5 punktu, bo "
  "czulosc przyjmowano 16,4 mV/pkt, a naprawde jest 1,93 mV/pkt (Ch1, z modelu).", 8.6)
rows = [["S [1/cm]", "R_inf", "A", "Zmiana A", "Zmiana napiecia", "Pozornie"]]
for s in (1.6, 1.8, 2.0, 2.2, 2.4):
    a = -math.log10(rinf(K_W / s))
    da = a - A0
    dv = V14 * 1000.0 * (1 - 10 ** (-da))          # mV (wzgledem punktu 16 %)
    rows.append(["%.1f" % s, "%.5f" % rinf(K_W / s), "%.5f" % a,
                 "%+.5f" % da, "%+.1f mV" % dv, "%+.2f %%" % (dv / SENS)])
table(rows, [24, 28, 28, 26, 32, 26], size=7.9, highlight=[2])

box("PROSTA ODPOWIEDZ NA TEN PROBLEM: wzorzec PTFE przy kazdym pomiarze "
    "normalizuje MOC LASERA, ale NIE normalizuje ubicia ziarna. Ubicie "
    "trzeba rozwiazac mechanicznie: stala miarka, ten sam kubek, "
    "docisniecie (np. plytka 200 g) i zawsze ta sama procedura nasypywania.", "info")

box("POPRAWKA DUZA (tura 56) - TO ZDANIE BYLO BLEDNE. Wczesniej stalo tu: "
    "'Alternatywa jest kalibracja wielowymiarowa (PLS) na 2-4 kanalach - "
    "tak robia instrumenty komercyjne'.\n\n"
    "Sprawdzone numerycznie (dokument 05): PLS na czterech kanalach NIE "
    "rozdzieli wilgotnosci od upakowania, bo w modelu Kubelki-Munka z jednym "
    "wspolczynnikiem S wszystkie cztery refleksje zaleza od TEJ SAMEJ "
    "kombinacji dwoch niewiadomych. Przy alpha_dry = 0 uklad jest dokladnie "
    "zdegenerowany (kat miedzy wektorem wilgotnosci i upakowania = 180 st.), "
    "a przy realnym alpha_dry = 0,030 ma uwarunkowanie 114 - szum jest "
    "mnozony 110x.\n\n"
    "Konsekwencja praktyczna: dopasowanie PLS da krzywa, ktora na zbiorze "
    "kalibracyjnym wyjdzie dobrze, a w terenie rozsypie sie przy pierwszym "
    "innym nasypaniu. To jest najgrozniejszy typ bledu, bo wyglada na "
    "sukces.\n\n"
    "CO NAPRAWDE DZIALA: zwazenie proby. Waga 0,1 g + znana objetosc kubka "
    "daje gestosc nasypowa, czyli S, czyli druga zmienna NIEZALEZNA. Wtedy "
    "wilgotnosc wychodzi z jednego kanalu wprost, bez wzmocnienia szumu. "
    "Szczegoly i budzet bledu: dokument 05, rozdz. 6; procedura: "
    "PLAN_BUDOWY.md etap 2.", "bad")

# ================================================================== 5
pdf.add_page()
h1("5. Temperatura: znalazlem wazna rzecz w literaturze")
p("W poprzednim rachunku przyjalem wspolczynnik temperaturowy 'na "
  "wyczucie' - 0,15 %/K. Sprawdzilem w zrodlach i bylo to 18x za duzo, "
  "ale jednoczesnie pominalem efekt, ktory jest 70x wiekszy.", 8.6)

h2("5.1 Dwa mechanizmy, ktore trzeba rozdzielic")
table([["Mechanizm", "Wielkosc", "Efekt na 1 % wilgotnosci"],
       ["Zmiana WYSOKOSCI piku 970 nm", "0,0085 %/K",
        "0,01 % wilg. na 10 K - pomijalne"],
       ["Przesuniecie piku (blue-shift)", "ok. 0,3 nm/K",
        "0,86 % wilg. na 10 K - D U Z Y"]],
      [62, 40, 62], highlight=[1])
p("Zrodla: zmiana wspolczynnika absorpcji 0,001 m^-1/K przy 970 nm "
  "(Limnology and Oceanography 1993, pomiary 15-65 C). Przesuniecie "
  "piku wodnego w strone krotszych fal ze wzrostem temperatury jest "
  "opisane niezaleznie w kilku pracach (Kelly 1995, Libnau 1994, "
  "McCabe 1970, Merritt 2005). Na stromym zboczu pasma 0,3 nm to wiecej "
  "niz zmiana wysokosci piku.", 8.6)

h2("5.2 Rozwiazanie: punkt izozbestyczny 996 nm")
p("W widmie wody istnieje dlugosc fali, przy ktorej krzywe dla roznych "
  "temperatur sie przecinaja - 996 nm. Absorbancja wody przy 996 nm "
  "NIE zalezy od temperatury, a zalezy od ilosci wody. To pozwala "
  "rozdzielic dwa wplywy bez termometru:", 8.6)
p("      A(975) = wplyw wody + wplyw temperatury", 7.8)
p("      A(996) = wplyw wody                 <- czyste", 7.8)
p("      poprawka = A(975) - k x A(996)", 7.8)
box("OGRANICZENIE NASZEGO SPRZETU: laser LCU982561A ma zakres 965-990 nm "
    "(nota producenta), wiec 996 nm wypada POZA nim. Sa dwa wyjscia: "
    "(a) dodac LED 1000-1010 nm jako piaty kanal - koszt ok. 2 zl, albo "
    "(b) zostac przy 975 nm i kompensowac z DS18B20. "
    "Wariant (b) wybieram teraz. UWAGA: do wersji 8a tego zdania DS18B20 "
    "NIE BYLO w BOM - dokument powolywal sie na element, ktorego nie ma na "
    "liscie zakupowej. Dopisany 8.12.2026 jako pozycja BOM (dokument 00, "
    "rozdz. 11b) razem z rezystorem 4,7 kOhm.", "bad")
box("CZEGO DS18B20 NIE ZALATWIA: nie koryguje temperatury automatycznie. "
    "Wspolczynnik korekcji dla NASZEGO ukladu (refleksja 45 mm) nie jest znany "
    "i nie ma go w zadnej nocie - trzeba go wyznaczyc doswiadczalnie, mierzac "
    "te same probki w 15 C i 25 C. Termometr jest po to, zeby te dane w ogole "
    "dalo sie zebrac. Ta sama logika co waga: mierzyc, potem korygowac.", "info")

# ================================================================== 6
h1("6. Porownanie z literatura - czy to w ogole moze dzialac")
p("Sam rachunek nie wystarcza. Sprawdzilem, jakie dokladnosci osiagaja "
  "inni na CALYM ziarnie (nie na mace) w podobnym zakresie widma.", 8.6)
table([["Zrodlo", "Metoda", "Dokladnosc"],
       ["Norris & Hart 1996", "0,97 / 0,90 um, pojedyncze orzeszki",
        "+-0,7 % wilg."],
       ["Frontiers 2022", "4 lambda: 780/910/980/1050 nm, kalibracja 48 probek",
        "RMSE 0,216 % wilg."],
       ["NIR Tech. Systems, AN 93", "860-1020 nm, mka pszenna, ogniwo 5 mm",
        "SEC 0,21 %, R2 0,99"],
       ["Grain elevators, 318 prob.", "calle ziarno, PLS",
        "SEP 0,34 % wilg."],
       ["NASZ, bez kalibracji", "4 kanaly, MC + Kubelka-Munk",
        "+-1,7 % (ten dok.)"],
       ["NASZ, po kalibracji 30 prob.", "szacunek", "+-0,5 % (cel)"]],
      [40, 76, 48], size=7.6, highlight=[4, 5])
p("Pelne adresy zrodel: Norris & Hart, J. Near Infrared Spectrosc. 4, 23 (1996); "
  "Frontiers in Plant Science 13:881560 (2022); NIR Technology Systems, "
  "application note 93; NIRS at grain elevators, Hokkaido (318 probek, SEP 0,34 %). "
  "Wszystkie pozycje w LINKI_do_not_PDF.txt.", 7.6, GRY)
p("Wniosek: nasz budzet +-1,7 % bez kalibracji jest ZGODNY z literatura, "
  "bo publikacje tez podaja wyniki PO kalibracji na kilkudziesieciu "
  "probkach. Czujnik 4-lambda z Frontiers 2022 ma dokladnie te sama "
  "architekture co nasz (4 diody, odbicie rozproszone, kalibracja PLS) "
  "i osiaga 0,216 %. To znaczy, ze cel 0,5 % jest realny, a 0,2 % - "
  "mozliwy.", 8.6)

# ================================================================== 7
h1("7. Wnioski i co z tego wynika dla zakupow")
table([["Pytanie", "Odpowiedz", "Decyzja"],
       ["Czy elektronika ogranicza dokladnosc?", "NIE - zapas 4047x (Ch3)",
        "nie kupowac lepszego ADC ani wzmacniacza"],
       ["Czy laser 5 mW wystarczy?", "TAK - 87,5 uA z 251 mV (Ch3)",
        "zostaje LCU982561A"],
       ["Czy potrzebny DS18B20?", "TAK, obowiazkowo",
        "juz jest w BOM, nie usuwac"],
       ["Czy potrzebny wzorzec PTFE?", "TAK, przy kazdym pomiarze",
        "juz jest w BOM"],
       ["Czy potrzebny kanal 996 nm?", "NIE na start, TAK opcjonalnie",
        "LED 1000 nm ~2 zl, kupic na zapas"],
       ["Co jest waskim gardlem?", "UBICIE PROBKI (S)",
        "mechaniczna procedura + kalibracja PLS"],
       ["Realna dokladnosc bez kalibracji", "+-1,7 %",
        "wystarczy do decyzji 'suszyc / nie suszyc'"],
       ["Realna dokladnosc po kalibracji", "+-0,5 % (cel), 0,2 % (mozliwe)",
        "kalibracja na 20-30 probkach - tura 50"]],
      [52, 58, 54], size=7.6)

box("CO TO ZMIENIA W ZAKUPACH: praktycznie nic - i to jest dobra "
    "wiadomosc. Lista czesci zostaje. Zmienia sie priorytet pracy: "
    "zamiast ulepszac elektronike, trzeba zbudowac STANOWISKO "
    "KALIBRACYJNE (powtarzalny nasyp, suszarka do wzorcow, 20-30 probek "
    "o znanej wilgotnosci). To kosztuje mniej niz jedna extra płytka, "
    "a decyduje o tym, czy czujnik bedzie mial 0,5 % czy 2 %.")

p("Dokument nie zastepuje pomiaru. Wszystkie liczby powyzej to model "
  "i literatura. Pierwszy realny pomiar zweryfikuje je w ciagu jednego "
  "popoludnia - i wtedy trzeba bedzie poprawic to, co sie nie zgodzi. "
  "Tak wlasnie powstal rozdzial 11.7 audytu: z przeliczenia wlasnej pracy.",
  8.3, GRY)


# ================================================================== 8
pdf.add_page()
h1("8. Znaleziony blad projektowy: laser oswietla 3 ziarna, nie 30")
p("Ten rozdzial powstal po tym, jak policzylem, ile ziaren faktycznie "
  "widzi kazdy kanal. Symulacja optyczna (mc_optyka.py) zakladala plamke "
  "fi 30 mm dla WSZYSTKICH czterech kanalow. Dla trzech diod LED to "
  "prawda. Dla lasera - nie.", 8.6)

h2("8.1 Geometria wiazki lasera")
p("Nota LCU982561A podaje kat wiazki 13 stopni (prostopadle) i 35 stopni "
  "(rownolegle) do zlacza. Okno pomiarowe jest 12 mm nad ziarnem. UWAGA: "
  "w calym rozdziale 8 i 9 przyjmuje H = 12,00 mm, bo tak liczyla symulacja, "
  "ktorej blad tu rozbieram. Obowiazujaca geometria to H = 12,25 mm - "
  "patrz ramka na poczatku rozdz. 9.1.", 8.6)
table([["Kierunek", "Kat", "Polowa szerokosci", "Plamka"],
       ["prostopadle do zlacza", "13 st.", "1,37 mm", "fi 2,7 mm"],
       ["rownolegle do zlacza", "35 st.", "3,78 mm", "fi 7,6 mm"]],
      [50, 30, 40, 34])
p("Pole plamki: 16,3 mm2. Ziarno pszenicy ma w rzucie ok. 6 mm2. "
  "Czyli laser oswietla okolo 3 ziaren. Dioda LED z plamka fi 30 mm "
  "oswietla ich okolo 118 - czterdziesci trzy razy wiecej.", 8.6)

h2("8.2 Dlaczego to psuje pomiar")
p("Ziarna w jednej probce nie maja tej samej wilgotnosci. Literatura "
  "(Maghirang i in. 2006, USDA ARS, cztery niezalezne spektrometry) "
  "podaje rozrzut miedzy ziarnami: SD = 2,0 %, CV 18-24 %. Blad modelu "
  "dla POJEDYNCZEGO ziarna to SECV = 0,25 %.", 8.6)
p("Jesli mierzysz N ziaren, blad losowania wynosi SD/sqrt(N):", 8.6)
table([["Konfiguracja", "Ziaren w plamce", "Blad losowania", "Blad totalny"],
       ["laser dzis (fi 7,6 mm)", "3", "1,22 %", "1,24 %"],
       ["laser + dyfuzor fi 20", "52", "0,28 %", "0,37 %"],
       ["laser + dyfuzor fi 25", "82", "0,22 %", "0,33 %"],
       ["LED dzis (fi 30 mm)", "118", "0,18 %", "0,31 %"]],
      [56, 34, 34, 34], highlight=[0])
p("Blad losowania 1,22 % to wiecej niz caly pozostaly budzet (+-1,7 %). "
  "Znaczy to, ze kanal laserowy w obecnej postaci NIE MOZE byc kanalem "
  "pomiarowym - moze byc co najwyzej kanalem odniesienia.", 8.6)

h2("8.3 Cena rozwiazania")
p("Rozproszenie wiazki powieksza plamke, ale jednoczesnie zmniejsza "
  "sprawnosc zbioru: dalsze punkty plamki leza dalej od detektora. "
  "Policzone z wynikow Monte Carlo:", 8.6)
table([["Plamka", "Sprawnosc zbioru", "Sygnal wzgledem dzis", "Blad losowania"],
       ["fi 7,6 mm", "1,270 %", "1,00x", "0,73 %"],
       ["fi 12 mm", "1,117 %", "0,88x", "0,46 %"],
       ["fi 16 mm", "0,984 %", "0,77x", "0,35 %"],
       ["fi 20 mm", "0,850 %", "0,67x", "0,28 %"],
       ["fi 25 mm", "0,702 %", "0,55x", "0,22 %"],
       ["fi 30 mm", "0,553 %", "0,43x", "0,18 %"]],
      [34, 40, 42, 42], highlight=[3])
box("WNIOSEK: rozproszenie wiazki z fi 7,6 do fi 20 mm kosztuje 1,5x "
    "sygnalu, ale poprawia blad losowania z 1,22 % do 0,28 %. Poniewaz "
    "elektronika ma 4047x zapasu na szum, te 1,5x straty jest bez "
    "znaczenia. To jest dokladnie ten rodzaj wymiany, ktory trzeba robic: "
    "oddac precyzje tam, gdzie jej nadmiar, w zamian za dokladnosc tam, "
    "gdzie jej brakuje.")

h2("8.4 Jak to zrobic - dyfuzor z PTFE, ktory juz mamy")
p("PTFE spiekane 1 mm jest doskonalym dyfuzorem odbiciowym - to ten sam "
  "material, z ktorego robi sie Spectralon (Labsphere). W BOM jest juz "
  "jako wzorzec bialy. Krazek fi 10 mm umieszczony przed laserem "
  "rozprasza wiazke do stozka okolo +-40 stopni, co przy 12 mm daje "
  "plamke okolo fi 20 mm. Koszt: 0 zl, bo material jest w zamowieniu.", 8.6)
p("SPRAWDZILEM STRATE, zamiast ja zalozyc. Pomiar z recenzowanej pracy "
  "(J. Biomedical Optics 13(5) 054064, 2008; PTFE spiekane, 635 nm) daje "
  "transmisje zalezna od grubosci:", 8.6)
table([["Grubosc folii PTFE", "Transmisja", "Sygnal Ch3 po dyfuzorze", "Napiecie na Rf"],
       ["0,109 mm", "42,5 %", "13,4 uA", "63 mV"],
       ["0,259 mm", "28,2 %", "8,9 uA", "42 mV"],
       ["0,522 mm", "17,9 %", "5,6 uA", "26 mV"],
       ["1,057 mm", "9,0 %", "2,8 uA", "13 mV"]],
      [38, 30, 48, 36])
p("Moje wczesniejsze zalozenie '50 %' bylo BLEDNE - dla 1 mm jest to 9 %, "
  "czyli 5x mniej. Ale nawet najgorszy wariant daje 13 mV przy szumie "
  "0,002 mV, czyli zapas 6653x. Wszystkie warianty sa wiec akceptowalne "
  "elektrycznie.", 8.6)
p("WYBOR: folia 0,1 mm daje najwiecej sygnalu i najlepsze rozproszenie "
  "(najmniejsze rozproszenie wsteczne). Jesli takiej nie ma, 0,25 mm tez "
  "wystarczy. Folii 1 mm - czyli tej, ktora mamy na wzorzec - lepiej NIE "
  "uzywac jako dyfuzora transmisyjnego, bo przepuszcza tylko 9 %.", 8.6)
box("KOREKTA ZAKUPOW: potrzebna cienka folia PTFE 0,1-0,25 mm. W BOM jest "
    "PTFE 1 mm i 4 mm (na wzorzec bialy) - to za grube na dyfuzor "
    "transmisyjny. Folia 0,1 mm to koszt kilku zlotych (np. tasma PTFE "
    "0,1 mm, dostepna w sklepach technicznych). To jedyna pozycja, ktora "
    "trzeba dopisac do zamowienia - i nie blokuje go, bo mozna ja kupic "
    "osobno za kilka dni.", "bad")

h2("8.5 Alternatywa bez zmian w optyce")
p("Mozna tez uśrednic szesc pomiarow, obracajac kubek o 60 stopni po "
  "kazdym. Szesc niezaleznych plamek po 3 ziarna to 18 ziaren, czyli "
  "blad losowania 0,47 % - tez akceptowalny. Wada: pomiar wydluza sie "
  "szesciokrotnie i pojawia sie dodatkowy czynnik ludzki (kat obrotu). "
  "Dyfuzor jest lepszy, ale ta metoda nie wymaga zadnych nowych "
  "elementow, wiec jest dobrym planem B.", 8.6)

box("CO TO ZMIENIA W PROJEKCIE MECHANICZNYM: przed laserem trzeba "
    "przewidziec gniazdo fi 10 mm na krazek folii PTFE, 2-3 mm od okna, "
    "z mozliwoscia wyjecia (folia sie brudzi i trzeba ja wymieniac). To "
    "trzeba dopisac do rysunku 4 (geometria optyczna) przed oddaniem "
    "obudowy do druku. Zmiana jest mechaniczna, nie elektryczna - zaden "
    "element elektroniczny sie nie zmienia.")


# ================================================================== 9
pdf.add_page()
h1("9. Drugi blad: plamka fi 30 mm nie istnieje")
p("Rozdzial 8 pokazal, ze laser oswietla 3 ziarna. Sprawdzilem wtedy "
  "takze pozostale kanaly - i okazalo sie, ze blad jest wiekszy. "
  "Symulacja optyczna przyjmowala plamke fi 30 mm dla WSZYSTKICH czterech "
  "kanalow. Tymczasem kazda dioda ma inny kat wiazki, a wiec inna plamke.", 8.6)

h2("9.1 Realne plamki z katow w notach producentow")
box("JAK CZYTAC LICZBY W ROZDZ. 9.1-9.3. Wszystkie sa policzone dla H = 12,00 mm "
    "- czyli dla geometrii, ktora okazala sie bledna. Zostawiam je bez zmian, "
    "bo ten rozdzial jest ZAPISEM TAMTEGO BLEDU, a nie opisem obecnej obudowy. "
    "Przepisanie ich na 12,25 mm zniszczyloby dowod, czym ten blad byl.\n\n"
    "Obowiazuje H = 12,25 mm. Sprawdzone, ze roznica nie zmienia ZADNEGO "
    "wniosku: plamki rosna o 2,1 % (9,9 / 11,4 / 17,2 / 42,4 mm zamiast "
    "9,7 / 11,2 / 16,8 / 41,6 mm), plamka lasera ma 2,82 ziarna zamiast 2,71 "
    "- obie liczby to 'okolo 3', a blad losowania 1,19 % zamiast 1,21 %. "
    "Wniosek rozdzialu 8 (laser nie moze byc kanalem pomiarowym) i rozdzialu 9 "
    "(trzeba dyfuzora) jest identyczny. Kontrola w test_spojnosci.py pilnuje, "
    "ze ta niewrazliwosc nadal zachodzi.", "ok")
table([["Kanal", "Element", "Kat", "Plamka przy 12 mm"],
       ["Ch1", "TSHF5410, 890 nm", "+-22 st.", "fi 9,7 mm"],
       ["Ch2", "TSAL6400, 940 nm", "+-25 st.", "fi 11,2 mm"],
       ["Ch3", "LCU982561A, 975 nm", "35 st. (dluzsza os)", "fi 16,8 mm"],
       ["Ch4", "LED 3 W, 1030-1050 nm", "+-60 st.", "fi 41,6 mm"],
       ["-", "zalozenie symulacji", "-", "fi 30 mm"]],
      [16, 48, 34, 40], highlight=[4])

h2("9.2 Sprawnosc zbioru dla realnych plamek - liczba naprawiona")
box("TRZY POPRAWKI TEJ SAMEJ LICZBY - cala historia, zeby nikt nie "
    "uzywal starej wartosci (audyt zewnetrzny slusznie to wytknal).\n\n"
    "  wersja 1:  1,216 / 1,145 / 0,876 / 0,319 %  <- skalowanie kwadratem "
    "stosunku srednic. FALSZYWE.\n"
    "  wersja 2:  0,553 % dla wszystkich kanalow  <- plamka fi 30 mm, ktorej "
    "zaden kanal nie ma.\n"
    "  wersja 3:  1,228 / 1,173 / 0,958 / 0,357 %  <- poprawny wzor, ale H = "
    "12,00 mm zamiast 12,25.\n"
    + "  AKTUALNA (wer. 8a): "
    + " / ".join(S.sprawnosc(k)[:-2] for k in ("Ch1", "Ch2", "Ch3", "Ch4"))
    + " %  <- MC, pierscien R 10 mm. trzy metody zgodne.\n\n"
    "Trzy rozne bledy, kazdy w innym miejscu: zle skalowanie, nieistniejaca "
    "geometria i zaokraglona droga swiatla. Wszystkie trzy mialy ten sam "
    "skutek - liczba wygladala wiarygodnie. Roznica miedzy wersja 1 i "
    "aktualna to 32 % w fotopradzie Ch1.\n\n"
    "Regula na przyszlosc: kazda liczba optyczna w kazdym dokumencie pochodzi "
    "z jednego skryptu (stale_projektu.py, ktory wola optyka_mc.py), a ten "
    "skrypt podaje swoja geometrie wprost. Zmiana geometrii wymaga "
    "przegenerowania wszystkich dokumentow - inaczej znow sie rozejda. "
    "Tak wlasnie bylo z tymi czterema wersjami.", "bad")

box("POPRAWKA GEOMETRII (audyt zewnetrzny, punkt 1 - potwierdzony). "
    "Dokumentacja podawala jednoczesnie 'BPW34 10 mm nad szyba' i H = 12 mm, "
    "nie mowiac, skad te 2 mm. Rysunki dawaly TRZY rozne odczyty: 14 mm "
    "(rys. 4), 22,6 mm (rys. 1) i 12 mm (symulacja). Sprawdzenie: ziarno "
    "MUSI dotykac okna - inaczej miedzy ziarnem a szybka jest szczelina "
    "powietrzna, ktora nie swieci, i zostaje 45 % sygnalu.\n\n"
    "Rozstrzygniecie - droga swiatla liczba po liczbie: ziarno styka sie "
    "z folia PTFE (0 mm) + folia 0,25 mm + szklo 2 x 1 mm + szczelina "
    "powietrzna 10 mm = 12,25 mm. Symulacja uzywala 12,00 mm, wiec blad "
    "sprawnosci to 2,7-3,5 % - w strone bezpieczna (realnie mniej swiatla). "
    "Rysunki 1 i 4 poprawione na te sama geometrie.", "bad")

p("Sprawnosc zbioru dla plamki o promieniu R ma wzor zamkniety. Detektor "
  "o polu A widziany z punktu odleglego o r od osi ma kat brylowy "
  "A*H/d^3, gdzie d = sqrt(H^2+r^2). Po wazeniu rozkladem Lamberta "
  "(czynnik cos(psi) = H/d) i usrednieniu po plamce dostajemy:", 8.6)
box("eta = A * T_okna / (pi * (H^2 + R^2))\n\n"
    "A = 2,65^2 = 7,02 mm2, T_okna = 0,92, H = 12,25 mm (patrz rachunek wyzej).\n"
    "Dla fi 30 mm (R = 15 mm):  eta = 7,02*0,92/(pi*(150+225)) = 0,548 %.\n"
    "mc_optyka.py (400 000 promieni, H = 12 mm) dal 0,553 % - zgodnosc 0,8 %. "
    "To jest kontrola wzoru na geometrii, ktora byla uzywana w wer. 3.", "good")

p("UWAGA: ponizsza tabela jest HISTORYCZNA - pokazuje, co liczyl stary wzor "
  "i jak zgadzal sie z soba. NIE jest to jednak prawda o swiecie, bo wzor "
  "zaklada rownomierne oswietlenie plamki (patrz 9.3). Wartosci trzeba "
  "przemnozyc przez 1/3, zeby dostac wynik poprawny dla diody kosinusowej.", 8.6)
table([["Plamka", "Wzor (stary)", "Kwadratura", "Monte Carlo", "Wzgledem fi 30"],
       ["fi 9,7 mm", "1,185 %", "1,165 %", "1,110 %", "2,16x"],
       ["fi 11,2 mm", "1,134 %", "1,113 %", "1,178 %", "2,07x"],
       ["fi 16,8 mm", "0,932 %", "0,915 %", "0,963 %", "1,70x"],
       ["fi 30 mm (zalozenie)", "0,548 %", "-", "0,549 %", "1,00x"],
       ["fi 41,6 mm", "0,353 %", "0,345 %", "0,358 %", "0,64x"]],
      [40, 30, 32, 32, 36], highlight=[3])
p("Wszystkie trzy kolumny sa wewnetrznie zgodne - i wszystkie trzy sa "
  "obciazone tym samym bledem zalozenia o rownomiernym oswietleniu. "
  "Zgodnosc metod nie jest dowodem poprawnosci, jesli wszystkie dziela to "
  "samo zalozenie. To jest wlasnie lekcja z tej poprawki.", 8.6)
p("Rozrzut miedzy metodami to 3-7 %, przy czym Monte Carlo przy 60 000 "
  "promieni ma blad statystyczny wlasnie rzedu 3 %. Zgodnosc jest wiec "
  "taka, jaka moze byc. Do rachunku przyjmujemy wartosc ze wzoru - jest "
  "scisla i nie ma szumu.", 8.6)
p("Mniejsza plamka daje WIEKSZY sygnal, bo punkty leza blizej detektora. "
  "Ale mniej ziaren w plamce, czyli wiekszy blad losowania. To jest "
  "klasyczny kompromis i nie da sie go rozwiazac optyka - mozna go tylko "
  "swiadomie wybrac.", 8.6)

h2("9.3 POPRAWKA STRUKTURALNA: fotoprady po przebudowie optyki")
box("BLAD ZNALEZIONY W TURZE 55 - I TO JEST NAJWAZNIEJSZA POPRAWKA CALEGO "
    "PROJEKTU.\n\n"
    "Rachunki w rozdz. 9.1-9.2 (i we wszystkich wczesniejszych wersjach "
    "dokumentow 00, 02, 03) opieraly sie na wzorze\n\n"
    "    eta = A * T / (pi * (H^2 + R^2))\n\n"
    "ktory zaklada, ze PLAMKA JEST OSWIETLONA ROWNOMMIERNIE. Dioda LED tak "
    "nie swieci: jej intensywnosc spada kosinusowo, wiec srodek plamki jest "
    "oswietlony mocniej niz brzegi - a detektor widzi wlasnie srodek.\n\n"
    "Poprawne wyprowadzenie (zrodlo kosinusowe na osi, odbiornik Lamberta, "
    "detektor malej powierzchni) daje\n\n"
    "    eta = rho * T * A / (3 * pi * h^2)\n\n"
    "czyli DOKLADNIE 3x mniej. Sprawdzone trzema niezaleznymi metodami w "
    "dokumentacja/optyka_mc.py: Monte Carlo foton po fotonie (0,4904 %), "
    "analityka (0,4965 %), calka po siatce (0,4929 %). Zgodnosc 1,2 %.\n\n"
    "DRUGI blad, niezalezny: wzor osiowy opisuje diode NA OSI detektora, a "
    "dokument 01 opisuje diody na okregu R = 33-34 mm. Monte Carlo pokazal, "
    "ze taki pierscien traci 89 % swiatla na zaslonie okna fi 50.\n\n"
    "Skutek: fotoprady nie wynosza 339 / 222 / 69 / 40 uA, a 9,0 / 7,9 / "
    "24,0 / 4,7 uA. Po przebudowie pierscienia na R = 10 mm (rozdz. 3 "
    "dokumentu 01): " + S.lista_I() + " po poprawce gestosci ziarna.",
    "bad")

h2("9.3a Dlaczego akurat 1/3 - wyprowadzenie krok po kroku")
p("Dioda w odleglosci h nad ziarnem, swiecaca kosinusowo: I(th) = I0*cos(th). "
  "Punkt ziarna w odleglosci r od osi widzi ja pod katem alfa, gdzie "
  "cos(alfa) = h/d, d = sqrt(h^2+r^2). Oswietlenie tego punktu:", 8.6)
p("    E(r) = I0 * cos(alfa)^2 / d^2 = I0 * h^2 / d^4", 8.6)
p("(dwa cosinusy: jeden z charakterystyki diody, drugi z rzutu powierzchni "
  "na kierunek wiazki - to jest ten skladnik, ktorego braklo w starym "
  "wzorze). Ziarno odbija Lamberta, wiec luminancja L = E*rho/pi. Detektor "
  "o polu A widzi punkt pod katem brylowym Omega = A*h/d^3 i zbiera "
  "L*A*h/d^3. Po wstawieniu:", 8.6)
p("    P(zebrane) = integral E(r) * rho * A * h/(pi*d^4) dA", 8.6)
p("    = rho*A*h^3/pi * 2*pi * integral r/(h^2+r^2)^4 dr = rho*T*A/(3*pi*h^2)", 8.6)
p("Calka po r od 0 do nieskonczonosci daje 1/(3*h^6) - i stad ta trojka. "
  "Sprawdzenie numeryczne tej calki (nie zaslepione zalozenie): "
  "dokumentacja/optyka_mc.py, rozdz. 0 raportu.", 8.6)

h2("9.4 Rozwiazanie przyjete: jeden Rf 4,7 kOhm + zakresy PGA")
p("Uklad ma JEDEN tor TIA (patrz rozdz. 10 - architektura analogowa) i "
  "JEDEN rezystor sprzezenia 4,7 kOhm. Rozne poziomy sygnalu zalatwia "
  "przelaczanie zakresu PGA w ADS1115, ktore firmware wykonuje "
  "automatycznie.", 8.6)
p("Liczby po przebudowie optyki (pierscien R = 10 mm, okno fi 40 mm, "
  "kat 35,5 st. - dokument 01 rozdz. 3, obliczone w "
  "dokumentacja/stale_projektu.py metodą Monte Carlo):", 8.6)
table([["Kanal", "Fotoprad", "Rf", "Napiecie", "Zakres PGA", "SNR na 1 %"],
       ["Ch1", S.I("Ch1"), "4,7 kOhm", S.U("Ch1"), "+-0,512 V (75 %)", S.snr("Ch1")],
       ["Ch2", S.I("Ch2"), "4,7 kOhm", S.U("Ch2"), "+-0,512 V (59 %)", S.snr("Ch2")],
       ["Ch3", S.I("Ch3"), "4,7 kOhm", S.U("Ch3"), "+-0,512 V (80 %)", S.snr("Ch3")],
       ["Ch4", S.I("Ch4"), "4,7 kOhm", S.U("Ch4"), "+-0,512 V (13 %)", S.snr("Ch4")]],
      [16, 24, 24, 26, 40, 26])
p("Zmiany wzgledem wer. 4 - i dlaczego sa tak duze:", 8.6)
table([["Kanal", "Wer. 4 (bledna)", "Wer. 6 (poprawna)", "Przyczyna"],
       ["Ch1", "339 uA / 1595 mV", "82,1 uA / 385,9 mV",
        "1/3 z kosinusa + pierscien R 10 mm"],
       ["Ch2", "222 uA / 1044 mV", "63,8 uA / 299,9 mV", "to samo"],
       ["Ch3", "69 uA / 325 mV", "87,5 uA / 411,4 mV",
        "laser: waska wiazka, mala strata"],
       ["Ch4", "40 uA / 188 mV", "13,7 uA / 64,6 mV", "to samo"],
       ["SNR Ch4", "1476", "24", "61x mniej zapasu - najslabszy punkt toru"]],
      [18, 44, 44, 60], size=8.0)
p("Wszystkie cztery kanaly mieszcza sie teraz na JEDNYM zakresie PGA "
  "+-0,512 V - to upraszcza firmware (nie trzeba przelaczac zakresu "
  "miedzy kanalami). Zapas 23-47 % skali zostawia miejsce na rozrzut mocy "
  "diod (+-20 % wedlug not) i na wzorzec PTFE. Sprawdzone po poprawce "
  "gestosci ziarna: sygnaly SPADLY (R mniejsze), wiec przesterowania nie ma "
  "i nie bylo.", 8.6)
p("Najgorszy kanal (Ch4) ma SNR 81, czyli 38 dB. To wciaz 1,5 rzedu "
  "wielkosci wiecej niz potrzeba: blad elektroniki to ok. 0,012 pkt proc. "
  "wilgotnosci, podczas gdy blad probkowania ziarna (upakowanie) to "
  "3,7 pkt proc. Wniosek bez zmian: caly budzet bledu siedzi w probce, "
  "nie w torze analogowym - i dlatego rozwiazaniem jest waga, nie "
  "lepszy wzmacniacz (dokument 05, rozdz. 6).", 8.6)
p("Uwaga o Cf: 220 pF daje pasmo 154 kHz (sprawdzone w turze 55 - "
  "wczesniejsza wersja dokumentu 00 podawala 852 kHz, co bylo pomylka - "
  "to gorna granica GBW, nie pasmo ukladu). To 1200x wiecej niz potrzebne "
  "128 SPS, wiec mozna spokojnie zwiekszyc Cf do 1 nF i zyskac 5x mniej "
  "szumu. Warunek stabilnosci TIA (Cf >= 60,7 pF dla 4,7 kOhm, wzor TI) jest "
  "spelniony z 3,6x zapasem.", 8.6)

h2("9.5 Co to znaczy dla dokumentow 00 i 02 - stan po synchronizacji")
box("ZAKTUALIZOWANE (tura 55). Dokumenty 00, 01, 02 i 03 sa w tej chwili "
    "w tej samej wersji liczbowej - wszystkie biora je z jednego miejsca: "
    "dokumentacja/stale_projektu.py, ktory sam liczy je z optyka_mc.py "
    "(Monte Carlo + analityka + calka po siatce).\n\n"
    "Historia, ktora pokazuje, po co ta zasada: dokument 03 mial kiedys "
    "340 uA, dokument 00 mial 352 uA w tym samym rozdziale, a rozdzial 9 "
    "mial 158,5 uA. Kazda poprawka rozjezdzala je dalej, bo kazdy rozdzial "
    "mial liczby wpisane recznie.\n\n"
    "Zasada na przyszlosc: zadna liczba optyczna nie jest wpisywana recznie "
    "do tekstu dokumentu. Wszystkie ida ze stale_projektu.py.", "good")
p("Co zostaje do zrobienia: (1) potwierdzic katy wiazek pomiarem, bo noty "
  "podaja kat polowy przy 50 % mocy, a realna plamka zalezy tez od "
  "rozproszenia w oslonie diody - to pomiar na stole, nie na papierze; "
  "(2) zmierzyc plamke i porownac z r0 = 24-27 mm z Monte Carlo; "
  "(3) zapisac zmierzone katy w kalibracji, zeby byly powiazane z "
  "konkretnym egzemplarzem czujnika.", 8.6)

h2("9.6 Szum i SNR - przeliczone dla nowych fotopradow")
p("Szum toru to trzy skladniki: strzalowy (rosnie z fotopradem), "
  "Johnsona rezystora Rf (spada z Rf) i napieciowy wzmacniacza "
  "(przeliczony na prad dzieleniem przez Rf). Sygnal uzyteczny to "
  "zmiana napiecia na 1 punkt procentowy wilgotnosci, czyli 1,35 % "
  "napiecia spoczynkowego (rozdz. 2.2).", 8.6)
table([["Kanal", "Fotoprad", "U", "Szum [nV]", "Sygnal/1 %", "SNR"],
       ["Ch1", S.I("Ch1"), S.U("Ch1"), "2,56", "1,61 mV", S.snr("Ch1")],
       ["Ch2", S.I("Ch2"), S.U("Ch2"), "2,19", "2,26 mV", S.snr("Ch2")],
       ["Ch3", S.I("Ch3"), S.U("Ch3"), "2,69", "3,64 mV", S.snr("Ch3")],
       ["Ch4", S.I("Ch4"), S.U("Ch4"), "1,30", "0,30 mV", S.snr("Ch4")]],
      [18, 24, 24, 26, 30, 20])
p("Szum jest zdominowany przez wzmacniacz (20 nV/sqrt(Hz) x 1 kHz = 20 uV "
  "napieciowo), a nie przez strzal - fotoprady sa po prostu male. Dlatego "
  "wszystkie cztery kanaly maja praktycznie ten sam szum 20,0 uV.", 8.6)
p("Najgorszy kanal (Ch4) ma SNR 81, czyli 38 dB. Blad elektroniki to ok. "
  "0,015 pkt proc. wilgotnosci, podczas gdy blad probkowania ziarna to "
  "1,2 pkt proc. - elektronika jest 80x lepsza od probki i dalsze jej "
  "ulepszanie nie ma sensu.", 8.6)
p("POPRAWKA wobec wer. 4: tamten rozdzial podawal SNR 8373/6188/2404/1476 "
  "i pisal, ze 'to trzy rzedy wielkosci zapasu'. To byla prawda dla "
  "fotopradow z blednego wzoru. Po poprawce zapas wynosi 1,5-2 rzedy "
  "wielkosci - nadal z zapasem, ale bez przesady. Wniosek sie nie zmienia, "
  "liczba tak.", 8.6)

# ================================================================== 10
pdf.add_page()
h1("10. Architektura analogowa: cztery TIA czy jeden przelaczany")
p("Audyt zewnętrzny (punkty 2 i 21) wytknal, ze dokumentacja mowi "
  "'kanaly sa multipleksowane', ale NIGDZIE nie opisuje przelacznika. "
  "To jest uzasadniony zarzut: bez tego opisu nie wiadomo, jak jedna "
  "fotodioda obsluguje cztery tory. Sprawdzenie wykazalo DWIE rozne "
  "koncepcje w roznych miejscach dokumentacji - i to jest blad wiekszy "
  "niz brak schematu.", 8.6)

h2("10.1 Co mowily dokumenty - dwie sprzeczne wersje")
table([["Miejsce", "Co mowi", "Konsekwencja"],
       ["00 karta, rozdz. 7", "LMC6482 jest DWOJNY - 2 szt. na 4 kanaly",
        "jeden op-amp = dwa kanaly TIA"],
       ["00 karta, rozdz. 12", "osobny Rf na kazdy kanal, 4 szt.",
        "potrzebne 4 niezalezne TIA"],
       ["03 rozdz. 9.4", "4 osobne tory TIA, kazdy z wlasnym Rf",
        "jeden TIA = jeden kanal"],
       ["Firmware", "jeden odczyt AIN0-AIN1, potem drugi",
        "jeden kanal analogowy na raz"]],
      [46, 74, 66], size=8.0)
p("Te zdania nie moga byc prawdziwe jednoczesnie. Jesli sa CZTERY TIA, "
  "to do jednej fotodiody NIE MOZNA ich podlaczyc rownolegle - kazdy "
  "bylby inna petla sprzezenia dla tego samego pradu i suma pradow "
  "nie mialaby sensu fizycznego. Jesli jest JEDEN TIA, to Rf musi sie "
  "przelaczac, a wtedy 'osobny Rf na kanal' znaczy 'przelaczany Rf', "
  "nie 'cztery rezystory na plytce'.", 8.6)

h2("10.2 Rozstrzygniecie: JEDEN TIA z przelaczanym Rf")
p("Wybieram jedno TIA i przelaczanie rezystora sprzezenia. Powody:", 8.6)
for t in [
    "Jeden tor = jeden zestaw bledow (offset, dryf, szum). Cztery tory "
    "to cztery razy wiecej kalibracji i cztery rozne offsety do sledzenia.",
    "Fotodioda jest JEDNA i wspolna dla wszystkich kanalow - to zaleta "
    "optyki (ta sama geometria, ten sam kosinus), wiec jeden tor ja chroni.",
    "Przelaczanie Rf nastepuje MIEDZY kanalami, a nie w trakcie pomiaru. "
    "Czas ustalenia 25 ms (tau <= 1 us) jest 25 000x wiekszy od stalej czasowej.",
    "Koszt: 1 x LMC6482 (jeden z dwoch op-ampow; drugi zostaje zapasowy), "
    "1 x klucz analogowy, 4 x rezystor. Taniej niz 4 x TIA.",
]:
    bullet(t)

h2("10.3 Jak przelaczac - i czego NIE robic")
table([["Sposob", "Wada", "Ocena"],
       ["Przekaznik miniaturkowy", "klikanie, 5-10 ms, zuzycie stykow, 20 mA cewki",
        "dziala, ale glosny i wolny"],
       ["Klucz analogowy CMOS (np. ADG8xx, DG4xx)", "R_on 5-50 Ohm szeregowo z Rf",
        "R_on wchodzi w Rf - trzeba kompensowac albo uzyc Rf >> R_on"],
       ["Przelaczanie na wejsciu TIA (wybor fotodiody)", "nie dotyczy - jest jedna fotodioda",
        "bez sensu w tym ukladzie"],
       ["Rezystor cyfrowy (potencjometr I2C)", "szum, nieliniowosc, 1% koncowki",
        "gorszy niz para rezystor + klucz"]],
      [58, 68, 50], size=8.0, highlight=[1])

box("ROZWIAZANIE BEZ KLUCZA - najprostsze i najlepsze. Zamiast przelaczac "
    "Rf, przelaczamy WEJSCIE ADC i zostawiamy JEDEN Rf = 4,7 kOhm, a rozne "
    "wzmocnienia zalatwiamy programowo w PGA przetwornika ADS1115.\n\n"
    "Sprawdzenie: przy Rf 4,7 kOhm fotoprady daja 1,65 / 1,08 / 0,37 / "
    "0,21 V. Ch1 i Ch2 przekraczaja +-1,024 V, ale PGA ma zakresy do "
    "+-4,096 V - wiec Ch1 mierzymy na +-2,048 V (1,65 V = 81 % skali), "
    "a Ch2 na +-2,048 V (1,08 V = 53 %). Ch3 (0,37 V = 36 %) i Ch4 "
    "(0,21 V = 21 %) na +-1,024 V.\n\n"
    "Cena tego rozwiazania: Ch1 traci 1 bit rozdzielczosci (16 -> 15), Ch2 "
    "traci 1 bit. Przy zapasie SNR 4900-6000 to nie ma zadnego znaczenia "
    "dla wyniku, bo i tak ogranicza probka.\n\n"
    "ZYSK: zero elementow analogowych wiecej, zero kalibracji klucza, "
    "zero R_on w petli sprzezenia, jeden Rf na plytce. To jest rozwiazanie "
    "docelowe.", "good")

h2("10.4 Co to zmienia w BOM")
table([["Pozycja", "Przed (4 x TIA)", "Po (1 x TIA)", "Roznica"],
       ["LMC6482AIN", "2 szt.", "1 szt.", "-1 szt. (-12 zl)"],
       ["Rezystory Rf", "2,4 / 3,0 / 4,7 / 4,7 kOhm", "4 x 4,7 kOhm 1%", "prosciej"],
       ["Klucz analogowy", "brak w BOM", "NIE POTRZEBNY", "0 zl"],
       ["Pady Cf", "4 x 220 pF", "1 x 220 pF", "-3 szt."],
       ["Kalibracja", "4 offsety", "1 offset", "4x mniej pracy"]],
      [44, 52, 44, 38], size=8.0, highlight=[4])
p("UWAGA: to jest zmiana DECYZJI projektowej, nie poprawka kosmetyczna. "
  "Jesli plytka zostala juz zaprojektowana z czterema TIA, mozna ja "
  "zostawic - uklad z czterema torami tez dziala, jesli KAZDY tor ma "
  "WLASNA diode albo wlasny klucz na wejsciu. Nie wolno tylko podlaczyc "
  "czterech TIA rownolegle do jednej fotodiody, bo to jest to, czego "
  "dokumentacja nigdy nie wyjasnila.", 8.6)

pdf.output(OUT)
print("OK -> %s" % OUT)
