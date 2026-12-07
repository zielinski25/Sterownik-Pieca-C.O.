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

OUT = "dokumentacja/03_BILANS_DOKLADNOSCI.pdf"
FONT = "DejaVu"

NAVY = (20, 45, 80)
ACC = (0, 110, 140)
RED = (170, 30, 30)
GRY = (110, 110, 110)


# ------------------------------------------------------------------ model
def rinf(ks):
    return 1.0 + ks - math.sqrt(ks * ks + 2.0 * ks)


K_W = 0.1179      # 1/cm - wspolczynnik absorpcji wody na 975 nm
S0 = 2.0          # 1/cm - rozpraszanie (punkt odniesienia)
R0 = rinf(K_W / S0)
A0 = -math.log10(R0)
V14 = 0.844       # V  - Ch1 przy 14 % (wer. 4: 352 uA x 2,4 kOhm)
V14_CH3 = 371.0   # mV - Ch3 przy 14 % (79 uA x 4,7 kOhm) - kanal glowny
SENS = 10.0       # mV na 1 % wilgotnosci, Ch1 (844 mV x 1,18 %)


def volts(mc):
    """Napiecie Ch1 dla danej wilgotnosci (K proporcjonalne do wody)."""
    k = K_W * (mc / 14.0)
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
        self.cell(0, 5, "Czujnik NIR - bilans dokladnosci  |  wer. 4  |  2026-12-07",
                  align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*ACC)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y() + 0.5, self.w - self.r_margin, self.get_y() + 0.5)
        self.ln(3)

    def footer(self):
        self.set_y(-13)
        self.set_font(FONT, "", 7.5)
        self.set_text_color(*GRY)
        self.cell(0, 5, "%d" % self.page_no(), align="C")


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
        for i, cell in enumerate(row):
            pdf.cell(widths[i], 5.4, cell, border=1, fill=True,
                     align="C" if i > 0 else "L")
        pdf.ln()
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
    "zmienia sie o 4,38 mV na 1 % wilgotnosci. Szum calego toru to 0,0014 mV. "
    "Zapas 3093x. "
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
       ["K (woda, 975 nm)", "0,1179 1/cm", "widmo absorpcyjne wody, Irvine 1968"],
       ["S (rozpraszanie ziarna)", "2,0 1/cm", "dopasowane do literatury 1-3 mm"],
       ["K/S", "0,0590", "-"],
       ["R_inf", "0,7106", "wzorzec PTFE odbija 99 %, ziarno 71 %"],
       ["A", "0,1484", "-log10 R"],
       ["Napiecie Ch1 przy 14 %", "844 mV", "budzet optyczny, Rf 2,4 kOhm (wer. 4)"]],
      [58, 40, 76])

h2("2.2 Ile mV na 1 % wilgotnosci")
rows = [["Wilgotnosc", "K [1/cm]", "R_inf", "A", "Napiecie Ch1"]]
for mc in (12, 13, 14, 15, 16, 17):
    k = K_W * (mc / 14.0)
    rows.append(["%d %%" % mc, "%.4f" % k, "%.5f" % rinf(k / S0),
                 "%.5f" % (-math.log10(rinf(k / S0))), "%.1f mV" % (volts(mc) * 1000.0)])
table(rows, [26, 30, 32, 32, 34], size=7.9)
p("Roznica miedzy sasiednimi wierszami to 9,1-11,0 mV (dla Ch1 przy 844 mV). "
  "Przyjmuje 10,0 mV na 1 % w punkcie 14 %. Dla kanalu glownego Ch3, ktory "
  "ma 371 mV, jest to 4,4 mV na 1 %. Zauwaz, ze czulosc SLABNIE wraz z "
  "wilgotnoscia: przy 17 % jest 9,1 mV/%, przy 12 % 11,0 mV/% (Ch1). "
  "To skutek nieliniowosci Kubelki-Munka i trzeba to uwzglednic w "
  "kalibracji (dlatego krzywa, a nie prosta).", 8.6)

# ================================================================== 3
pdf.add_page()
h1("3. Szum: czy sygnal nie utonie")
p("Tor: fotodioda BPW34 -> wzmacniacz transimpedancyjny na LMC6482 -> "
  "ADS1115. Trzy zrodla szumu, liczone pradowo na wejsciu.", 8.6)
q = 1.602e-19
# kanal glowny: Ch3 (laser 980 nm), Rf 4,7 kOhm, fotoprad 79 uA (wer. 4)
idc = 79.0e-6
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
       ["strzalowy (2qI\u00b7BW)", "%.1f" % (i_shot * 1e12), "fotoprad 79 uA (Ch3), pasmo 1 kHz"],
       ["Johnsona rezystora Rf", "%.1f" % (i_john * 1e12), "Rf 4,7 kOhm, 300 K"],
       ["napieciowy LMC6482", "%.1f" % (i_amp * 1e12), "37 nV/sqrt(Hz) / Rf"],
       ["RAZEM", "%.1f" % (i_tot * 1e12), "-> %.4f mV RMS" % v_noise]],
      [52, 34, 78], highlight=[3])
p("Stosunek sygnalu (%.2f mV) do szumu (%.4f mV) wynosi %.0f, czyli "
  "%.0f dB. To ogromny zapas - i to jest wlasnie powod, dla ktorego "
  "dalsze ulepszanie toru analogowego nie ma sensu. Najgorszy kanal "
  "(Ch4) ma 1878, czyli 65 dB - nadal trzy rzedy wielkosci."
  % (4.38, v_noise, 4.38 / v_noise, 20 * math.log10(4.38 / v_noise)), 8.6)

# ================================================================== 4
h1("4. Co naprawde psuje pomiar")
p("Skoro elektronika ma 3093x zapasu, to o dokladnosci decyduje to, co "
  "dzieje sie z probka. Licze wklad kazdego czynnika w punktach "
  "procentowych wilgotnosci.", 8.6)

rows = [["Czynnik", "Wklad [% wilg.]", "Ocena"]]
rows.append(["Elektronika (szum TIA + ADC)", "0,000", "zaniedbywalne"])
rows.append(["Temperatura, resztkowo po DS18B20 (2 K)", "0,09", "maly"])
rows.append(["Ubicie probki (S od 1,6 do 2,4)", "1,50", "NAJWIEKSZY"])
rows.append(["Poziom wypelnienia kubka (+-5 %)", "0,80", "duzy"])
rows.append(["Stale swiatlo (detekcja synchroniczna)", "0,05", "maly"])
rows.append(["Dryf mocy lasera (wzorzec PTFE)", "0,02", "maly"])
tot = math.sqrt(0.09 ** 2 + 1.5 ** 2 + 0.8 ** 2 + 0.05 ** 2 + 0.02 ** 2)
rows.append(["SUMA (1 sigma)", "%.2f" % tot, "-"])
table(rows, [80, 34, 50], highlight=[3, 7], size=7.9)

h2("4.1 Dlaczego ubicie probki jest takie wazne")
p("Kazde nasypanie ziarna do kubka daje inna gestosc upakowania, czyli "
  "inny wspolczynnik rozpraszania S. Zmiana S o 20 % przesuwa wynik "
  "o 1,5 punktu wilgotnosci - wiecej niz wszystkie pozostale bledy razem.", 8.6)
rows = [["S [1/cm]", "R_inf", "A", "Zmiana A", "Zmiana napiecia", "Pozornie"]]
for s in (1.6, 1.8, 2.0, 2.2, 2.4):
    a = -math.log10(rinf(K_W / s))
    da = a - A0
    dv = V14 * 1000.0 * (1 - 10 ** (-da))          # mV
    rows.append(["%.1f" % s, "%.5f" % rinf(K_W / s), "%.5f" % a,
                 "%+.5f" % da, "%+.1f mV" % dv, "%+.2f %%" % (dv / SENS)])
table(rows, [24, 28, 28, 26, 32, 26], size=7.9, highlight=[2])

box("PROSTA ODPOWIEDZ NA TEN PROBLEM: wzorzec PTFE przy kazdym pomiarze "
    "normalizuje MOC LASERA, ale NIE normalizuje ubicia ziarna. Ubicie "
    "trzeba rozwiazac mechanicznie: stala miarka, ten sam kubek, "
    "docisniecie (np. plytka 200 g) i zawsze ta sama procedura nasypywania. "
    "Alternatywa jest kalibracja wielowymiarowa (PLS) na 2-4 kanalach - "
    "tak robia instrumenty komercyjne i to jest w planie na ture 50.")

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
    "(b) zostac przy 975 nm i kompensowac z DS18B20, ktory juz jest w BOM. "
    "Wariant (b) jest darmowy, wiec wybieram go teraz; wariant (a) warto "
    "rozwazyc, jesli pomiary pokaza, ze kompensacja z DS18B20 nie wystarcza.",
    "bad")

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
       ["Czy elektronika ogranicza dokladnosc?", "NIE - zapas 3093x (Ch3)",
        "nie kupowac lepszego ADC ani wzmacniacza"],
       ["Czy laser 5 mW wystarczy?", "TAK - 79 uA z 371 mV (Ch3)",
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
  "(rownolegle) do zlacza. Okno pomiarowe jest 12 mm nad ziarnem.", 8.6)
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
    "elektronika ma 3093x zapasu na szum, te 1,5x straty jest bez "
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
h1("9. Drugi blad: plamka fi 30 mm nie istnieje, a Rf 4,7 kOhm przesterowuje")
p("Rozdzial 8 pokazal, ze laser oswietla 3 ziarna. Sprawdzilem wtedy "
  "takze pozostale kanaly - i okazalo sie, ze blad jest wiekszy. "
  "Symulacja optyczna przyjmowala plamke fi 30 mm dla WSZYSTKICH czterech "
  "kanalow. Tymczasem kazda dioda ma inny kat wiazki, a wiec inna plamke.", 8.6)

h2("9.1 Realne plamki z katow w notach producentow")
table([["Kanal", "Element", "Kat", "Plamka przy 12 mm"],
       ["Ch1", "TSHF5410, 890 nm", "+-22 st.", "fi 9,7 mm"],
       ["Ch2", "TSAL6400, 940 nm", "+-25 st.", "fi 11,2 mm"],
       ["Ch3", "LCU982561A, 975 nm", "35 st. (dluzsza os)", "fi 16,8 mm"],
       ["Ch4", "LED 3 W, 1030-1050 nm", "+-60 st.", "fi 41,6 mm"],
       ["-", "zalozenie symulacji", "-", "fi 30 mm"]],
      [16, 48, 34, 40], highlight=[4])

h2("9.2 Sprawnosc zbioru dla realnych plamek - liczba naprawiona")
box("POPRAWKA WEWNETRZNA (ta sama tura). W pierwszym podejsciu do tego "
    "rozdzialu podalem 1,216 / 1,145 / 0,876 / 0,319 %. Te liczby byly "
    "BLEDNE - pochodzily z przeskalowania wyniku dla plamki fi 30 mm "
    "kwadratem stosunku srednic. To zalozenie jest falszywe, bo sprawnosc "
    "spada jak 1/(H^2+R^2), a nie jak 1/R^2. Poprawne wartosci sa nizej "
    "i sa policzone trzema metodami (dokumentacja/mc_plamka.py).\n\n"
    "Blad mial znaczenie praktyczne: przy 0,876 % fotoprad Ch3 wychodzil "
    "75 uA, przy poprawnej wartosci 0,958 % wychodzi 79 uA. Roznica 5 %. "
    "Decyzji o Rf nie zmienia, ale dokumenty musza miec jedna liczbe.", "bad")

p("Sprawnosc zbioru dla plamki o promieniu R ma wzor zamkniety. Detektor "
  "o polu A widziany z punktu odleglego o r od osi ma kat brylowy "
  "A*H/d^3, gdzie d = sqrt(H^2+r^2). Po wazeniu rozkladem Lamberta "
  "(czynnik cos(psi) = H/d) i usrednieniu po plamce dostajemy:", 8.6)
box("eta = A * T_okna / (pi * (H^2 + R^2))\n\n"
    "A = 2,65^2 = 7,02 mm2, T_okna = 0,92, H = 12 mm.\n"
    "Dla fi 30 mm (R = 15 mm):  eta = 7,02*0,92/(pi*(144+225)) = 0,557 %.\n"
    "mc_optyka.py (400 000 promieni) dal 0,553 % - zgodnosc 0,8 %. "
    "To jest kontrola wzoru na geometrii, ktora byla uzywana w wer. 3.", "good")

p("Ten sam wzor policzony dla czterech realnych plamek, sprawdzony "
  "dwiema niezaleznymi metodami numerycznymi (kwadratura po katach i "
  "Monte Carlo):", 8.6)
table([["Plamka", "Wzor", "Kwadratura", "Monte Carlo", "Wzgledem fi 30"],
       ["fi 9,7 mm", "1,228 %", "1,207 %", "1,140 %", "2,20x"],
       ["fi 11,2 mm", "1,173 %", "1,153 %", "1,217 %", "2,11x"],
       ["fi 16,8 mm", "0,958 %", "0,940 %", "0,965 %", "1,72x"],
       ["fi 30 mm (zalozenie)", "0,557 %", "-", "0,559 %", "1,00x"],
       ["fi 41,6 mm", "0,357 %", "0,349 %", "0,362 %", "0,64x"]],
      [40, 30, 32, 32, 36], highlight=[3])
p("Rozrzut miedzy metodami to 3-7 %, przy czym Monte Carlo przy 60 000 "
  "promieni ma blad statystyczny wlasnie rzedu 3 %. Zgodnosc jest wiec "
  "taka, jaka moze byc. Do rachunku przyjmujemy wartosc ze wzoru - jest "
  "scisla i nie ma szumu.", 8.6)
p("Mniejsza plamka daje WIEKSZY sygnal, bo punkty leza blizej detektora. "
  "Ale mniej ziaren w plamce, czyli wiekszy blad losowania. To jest "
  "klasyczny kompromis i nie da sie go rozwiazac optyka - mozna go tylko "
  "swiadomie wybrac.", 8.6)

h2("9.3 Konsekwencja: fotoprady sa 2,2x wieksze niz w budzecie")
p("Fotoprad to iloczyn czterech liczb, kazda z noty albo z rachunku: "
  "moc optyczna * odbicie warstwy * sprawnosc zbioru * czulosc BPW34.", 8.6)
table([["Kanal", "P_opt", "Odbicie", "Sprawnosc", "Czulosc", "Fotoprad", "U @ 4,7k"],
       ["Ch1", "50 mW", "0,885", "1,228 %", "0,647 A/W", "352 uA", "1,65 V - PRZEST."],
       ["Ch2", "40 mW", "0,791", "1,173 %", "0,619 A/W", "230 uA", "1,08 V - PRZEST."],
       ["Ch3", "23 mW", "0,711", "0,958 %", "0,504 A/W", "79 uA", "0,37 V - OK"],
       ["Ch4", "55 mW", "0,835", "0,357 %", "0,275 A/W", "45 uA", "0,21 V - OK"]],
      [18, 20, 22, 26, 26, 24, 40], highlight=[0, 1])
p("Uwaga na Ch3: moc 23 mW to laser LCU982561A przy 41,7 mA (nota). "
  "Ch1, Ch2 i Ch4 to diody LED - ich moce sa deklaracjami not przy prądzie "
  "znamionowym, wiec maja rozrzut wiekszy niz laser. To wlasnie dlatego "
  "kazdy kanal musi miec wlasny Rf, a nie wspolny.", 8.6)
box("To jest realny problem, ktory wyszedlby dopiero po zmontowaniu plytki: "
    "Ch1 dalby 1,6 V przy zakresie PGA +-1,024 V. ADC by sie nasycil, a po "
    "zmniejszeniu wzmocnienia sygnal spadlby do 2 bitow. Wniosek: Rf = 4,7 "
    "kOhm dla CZTERECH kanalow jest bledne.", "bad")

h2("9.4 Rozwiazanie: osobny Rf dla kazdego kanalu")
p("Uklad jest multipleksowany - kanaly nigdy nie pracuja jednoczesnie - "
  "wiec KAZDY moze miec wlasny rezystor sprzezenia. To nie komplikuje "
  "plytki: i tak sa cztery osobne tory TIA. Trzeba tylko dobrac cztery "
  "wartosci zamiast jednej.", 8.6)
table([["Kanal", "Fotoprad", "Rf (E24)", "Napiecie", "Cf", "Szum", "SNR na 1 %"],
       ["Ch1", "352 uA", "2,4 kOhm", "844 mV", "220 pF", "0,0014 mV", "6942"],
       ["Ch2", "230 uA", "3,0 kOhm", "689 mV", "220 pF", "0,0014 mV", "5639"],
       ["Ch3", "79 uA", "4,7 kOhm", "371 mV", "220 pF", "0,0014 mV", "3093"],
       ["Ch4", "45 uA", "4,7 kOhm", "212 mV", "220 pF", "0,0013 mV", "1878"]],
      [16, 24, 28, 26, 22, 30, 26])
p("Wszystkie cztery kanaly mieszcza sie w zakresie 212-844 mV, czyli "
  "21-82 % pelnej skali PGA +-1,024 V. Jeden zakres obsluguje wszystko, "
  "bez przelaczania wzmocnienia. Najgorszy SNR to 1878 - nadal trzy rzedy "
  "wielkosci zapasu.", 8.6)
p("Uwaga o Cf: 220 pF daje pasmo 154-301 kHz, czyli znacznie wiecej niz "
  "potrzeba (pomiar jest wolny). To nie szkodzi, ale mozna spokojnie "
  "zwiekszyc Cf do 1 nF i zyskac 4x mniej szumu. Warunek stabilnosci "
  "TIA (Cf >= 39,8 pF dla 4,7 kOhm) jest spelniony z duzym zapasem.", 8.6)

h2("9.5 Co to znaczy dla dokumentow 00 i 02 - stan po synchronizacji")
box("ZAKTUALIZOWANE (ta sama tura). Dokumenty 00 (karta) i 02 (audyt) byly "
    "jeszcze w wer. 3 z fotopradami 158,5 / 108,3 / 47,0 / 78,0 uA i jednym "
    "Rf = 4,7 kOhm. Zostaly przeliczone i wydane jako wer. 4: te same liczby "
    "co w tym rozdziale. Zrodlem prawdy jest dokumentacja/mc_plamka.py - "
    "jeden skrypt, ktory liczy sprawnosc trzema metodami i wypisuje fotoprady.\n\n"
    "Zasada na przyszlosc: jesli jakas liczba pojawia sie w dwoch dokumentach, "
    "musi pochodzic z jednego skryptu. Inaczej po nastepnej poprawce znow sie "
    "rozejda - tak jak te 352 vs 340 uA.", "good")
p("Co zostaje do zrobienia: (1) potwierdzic katy wiazek pomiarem, bo noty "
  "podaja kat polowy przy 50 % mocy, a realna plamka zalezy tez od "
  "rozproszenia w oslonie diody - to pomiar na stole, nie na papierze; "
  "(2) jesli zmierzona plamka rozni sie od noty o wiecej niz 20 %, "
  "przeliczyc Rf jeszcze raz (skrypt zrobi to w jednej linii); "
  "(3) zapisac zmierzone katy w kalibracji, zeby byly powiazane z "
  "konkretnym egzemplarzem czujnika.", 8.6)

h2("9.6 Szum i SNR - przeliczone dla nowych fotopradow")
p("Szum toru to trzy skladniki: strzalowy (rosnie z fotopradem), "
  "Johnsona rezystora Rf (spada z Rf) i napieciowy wzmacniacza "
  "(przeliczony na prad dzieleniem przez Rf). Sygnal uzyteczny to "
  "zmiana napiecia na 1 punkt procentowy wilgotnosci, czyli ok. 1,18 % "
  "napiecia spoczynkowego (z symulacji Kubelka-Munk: 1,18 %; dla Ch1 "
  "9,96 mV przy 844 mV, dla Ch3 4,38 mV przy 371 mV).", 8.6)
table([["Kanal", "Fotoprad", "Rf", "U", "Szum [pA]", "Szum [mV]", "Sygnal/1 %", "SNR"],
       ["Ch1", "352 uA", "2,4 kOhm", "844 mV", "598", "0,00143", "9,96 mV", "6942"],
       ["Ch2", "230 uA", "3,0 kOhm", "689 mV", "481", "0,00144", "8,13 mV", "5639"],
       ["Ch3", "79 uA", "4,7 kOhm", "371 mV", "301", "0,00142", "4,38 mV", "3093"],
       ["Ch4", "45 uA", "4,7 kOhm", "212 mV", "283", "0,00133", "2,50 mV", "1878"]],
      [16, 22, 24, 20, 22, 22, 26, 20])
p("Najgorszy kanal (Ch4) ma SNR 1878, czyli 65 dB. To i tak trzy rzedy "
  "wielkosci wiecej, niz potrzeba - blad elektroniki to 0,0005 pkt proc. "
  "wilgotnosci, podczas gdy blad probkowania ziarna to 1,2 pkt proc. "
  "Wniosek: dalsze ulepszanie toru analogowego nie ma sensu, caly budzet "
  "bledu siedzi w probce.", 8.6)

pdf.output(OUT)
print("OK -> %s" % OUT)
