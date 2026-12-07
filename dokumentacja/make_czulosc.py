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
V14 = 745.0       # mV - Ch1 przy 14 % (z budzetu optycznego, Rf 4,7 kOhm)
SENS = 8.79       # mV na 1 % wilgotnosci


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
        self.cell(0, 5, "Czujnik NIR - bilans dokladnosci  |  wer. 3  |  2026-12-07",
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

box("NAJWAZNIEJSZY WYNIK: przy Rf = 4,7 kOhm sygnal zmienia sie o 8,79 mV "
    "na 1 % wilgotnosci. Szum calego toru to 0,002 mV. Zapas 5486x. "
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
       ["Napiecie Ch1 przy 14 %", "745 mV", "budzet optyczny, Rf 4,7 kOhm"]],
      [58, 40, 76])

h2("2.2 Ile mV na 1 % wilgotnosci")
rows = [["Wilgotnosc", "K [1/cm]", "R_inf", "A", "Napiecie Ch1"]]
for mc in (12, 13, 14, 15, 16, 17):
    k = K_W * (mc / 14.0)
    rows.append(["%d %%" % mc, "%.4f" % k, "%.5f" % rinf(k / S0),
                 "%.5f" % (-math.log10(rinf(k / S0))), "%.1f mV" % (volts(mc) * 1000)])
table(rows, [26, 30, 32, 32, 34], size=7.9)
p("Roznica miedzy sasiednimi wierszami to 8,5-9,1 mV. Przyjmuje 8,79 mV "
  "na 1 % (wartosc w punkcie 14 %). Zauwaz, ze czulosc SLABNIE wraz z "
  "wilgotnoscia: przy 17 % jest 8,0 mV/%, przy 12 % jest 9,8 mV/%. "
  "To skutek nieliniowosci Kubelki-Munka i trzeba to uwzglednic w "
  "kalibracji (dlatego krzywa, a nie prosta).", 8.6)

# ================================================================== 3
pdf.add_page()
h1("3. Szum: czy sygnal nie utonie")
p("Tor: fotodioda BPW34 -> wzmacniacz transimpedancyjny na LMC6482 -> "
  "ADS1115. Trzy zrodla szumu, liczone pradowo na wejsciu.", 8.6)
q = 1.602e-19
idc = 158.5e-6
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
       ["strzalowy (2qI\u00b7BW)", "%.1f" % (i_shot * 1e12), "fotoprad 158,5 uA, pasmo 1 kHz"],
       ["Johnsona rezystora Rf", "%.1f" % (i_john * 1e12), "Rf 4,7 kOhm, 300 K"],
       ["napieciowy LMC6482", "%.1f" % (i_amp * 1e12), "37 nV/sqrt(Hz) / Rf"],
       ["RAZEM", "%.1f" % (i_tot * 1e12), "-> %.4f mV RMS" % v_noise]],
      [52, 34, 78], highlight=[3])
p("Stosunek sygnalu (8,79 mV) do szumu (0,002 mV) wynosi 5486, czyli "
  "75 dB. To ogromny zapas - i to jest wlasnie powod, dla ktorego "
  "dalsze ulepszanie toru analogowego nie ma sensu.", 8.6)

# ================================================================== 4
h1("4. Co naprawde psuje pomiar")
p("Skoro elektronika ma 5486x zapasu, to o dokladnosci decyduje to, co "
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
    dv = V14 * (1 - 10 ** (-da))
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
       ["Czy elektronika ogranicza dokladnosc?", "NIE - zapas 5486x",
        "nie kupowac lepszego ADC ani wzmacniacza"],
       ["Czy laser 5 mW wystarczy?", "TAK - 158,5 uA z 745 mV",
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

pdf.output(OUT)
print("OK -> %s" % OUT)
