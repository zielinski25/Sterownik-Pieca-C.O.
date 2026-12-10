# -*- coding: utf-8 -*-
"""Generator glownego dokumentu: PROJEKT OBUDOWY I KUBKA POMIAROWEGO (PDF)."""
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stale_projektu as S      # JEDNO ZRODLO LICZB - nie pisz ich literalami

F = "/usr/share/fonts/truetype/dejavu/"
OUT = "dokumentacja/01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf"

NAVY = (18, 40, 72)
GREY = (95, 95, 95)
LIGHT = (231, 237, 246)
ACC = (0, 105, 135)
WARN = (150, 90, 0)


class PDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("DejaVu", "", 7.4)
        self.set_text_color(*GREY)
        self.set_y(9)
        self.cell(0, 5, "Projekt obudowy i kubka pomiarowego - czujnik NIR 4-kanalowy  |  wer. 8", 0, 0, "L")
        self.cell(0, 5, "str. %d" % self.page_no(), 0, 0, "R", new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.set_draw_color(*LIGHT)
        self.line(12, 14.5, 198, 14.5)
        self.set_y(17)


pdf = PDF(format="A4")
pdf.set_auto_page_break(True, margin=15)
pdf.add_font("DejaVu", "", F + "DejaVuSans.ttf")
pdf.add_font("DejaVu", "B", F + "DejaVuSans-Bold.ttf")
pdf.set_margins(12, 17, 12)


def h1(t):
    if pdf.get_y() > 240:
        pdf.add_page()
    pdf.ln(1.5)
    pdf.set_font("DejaVu", "B", 13.5)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(0, 7, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_draw_color(*ACC)
    pdf.set_line_width(0.55)
    pdf.line(12, pdf.get_y() + 0.6, 198, pdf.get_y() + 0.6)
    pdf.set_line_width(0.2)
    pdf.ln(3)


def h2(t):
    pdf.ln(1)
    pdf.set_font("DejaVu", "B", 10.3)
    pdf.set_text_color(*ACC)
    pdf.multi_cell(0, 5.3, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(0.8)


def p(t, size=9.0, h=4.7):
    pdf.set_font("DejaVu", "", size)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, h, t, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1)


def bullet(items, size=9.0):
    pdf.set_font("DejaVu", "", size)
    for it in items:
        x = pdf.get_x()
        pdf.cell(4, 4.5, "-")
        pdf.multi_cell(0, 4.5, it, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_x(x)
    pdf.ln(1)


def num(items, size=9.0):
    pdf.set_font("DejaVu", "", size)
    for i, it in enumerate(items, 1):
        pdf.cell(6, 4.5, "%d." % i)
        pdf.multi_cell(0, 4.5, it, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1)


def note(t, color=ACC, fill=(240, 247, 250)):
    pdf.set_fill_color(*fill)
    pdf.set_draw_color(*color)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("DejaVu", "", 8.6)
    pdf.multi_cell(0, 4.4, t, border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)


def table(rows, widths, size=8.2):
    pdf.set_draw_color(198, 204, 212)
    hh = 4.5
    for i, r in enumerate(rows):
        if pdf.get_y() > 258:
            pdf.add_page()
        if i == 0:
            pdf.set_font("DejaVu", "B", size)
            pdf.set_fill_color(*LIGHT)
        else:
            pdf.set_font("DejaVu", "", size)
            pdf.set_fill_color(*((250, 251, 253) if i % 2 == 1 else (255, 255, 255)))
        nlines = 1
        for txt, w in zip(r, widths):
            n = pdf.multi_cell(w, hh, str(txt), dry_run=True, output="LINES")
            nlines = max(nlines, len(n))
        need = hh * nlines + 1.0
        if pdf.get_y() + need > 274:
            pdf.add_page()
        y0, x0 = pdf.get_y(), pdf.get_x()
        x = x0
        for txt, w in zip(r, widths):
            pdf.multi_cell(w, hh, str(txt), border=1, fill=True, align="L",
                           new_x=XPos.LEFT, new_y=YPos.TOP)
            pdf.set_xy(x + w, y0)
            x += w
        pdf.set_xy(x0, y0 + need)
    pdf.ln(2)


def rys(path, w=182, cap=None):
    from PIL import Image
    iw, ih = Image.open(path).size
    h = w * ih / iw
    if pdf.get_y() + h + 12 > 275:
        pdf.add_page()
    y = pdf.get_y()
    pdf.image(path, x=(210 - w) / 2, y=y, w=w)
    pdf.set_y(y + h + 1.5)
    if cap:
        pdf.set_font("DejaVu", "", 7.8)
        pdf.set_text_color(*GREY)
        pdf.multi_cell(0, 4, cap, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_text_color(0, 0, 0)
    pdf.ln(2)


# ================================================================ OKLADKA
pdf.add_page()
pdf.set_fill_color(*NAVY)
pdf.rect(0, 0, 210, 78, "F")
pdf.set_y(30)
pdf.set_font("DejaVu", "B", 22)
pdf.set_text_color(255, 255, 255)
pdf.multi_cell(0, 10, "PROJEKT OBUDOWY", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("DejaVu", "", 13)
pdf.multi_cell(0, 8, "i kubka pomiarowego", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("DejaVu", "", 9.5)
pdf.multi_cell(0, 6, "czujnik wilgotnosci ziarna, 4 kanaly NIR (890 / 940 / 975 / 1030-1050 nm)",
               align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.set_y(90)
pdf.set_text_color(*NAVY)
pdf.set_font("DejaVu", "B", 11)
pdf.multi_cell(0, 6, "Wnioski w jednym akapicie", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
p("Obudowa ma 130 x 110 x 98 mm i sklada sie z DWOCH czesci: gorna klapka z cala optyka "
  "(4 diody + BPW34 na jednej plytce) i dolna komora z kubkiem probki. "
  "Kubek to zwykly pojemnik fi 80 x 50 mm wypelniony ziarnem do pelna - dzieki temu warstwa "
  "ziarna ma 45-50 mm. Wymog fizyczny to warstwa >= 3 x glebokosc wnikania swiatla: "
  "dla maki pszennej (Laborde 2020) to 1,8 mm, wiec 5,4 mm; dla luznego ziarna model "
  "Kubelka-Munk z S = 2,0/cm daje 14 mm, wiec 42 mm. Kubek 50 mm spelnia OBA warunki - "
  "i o to chodzi, bo nie wiemy, ktory model jest blizszy prawdy. Minimum sensowne 30 mm "
  "(= 2x najostrozniejszy model). Cala reszta projektu "
  "wynika z trzech rzeczy: (1) okno pomiarowe musi byc wieksze od wiazki swiatla, (2) odleglosc "
  "diody od okna musi byc stala i powtarzalna, (3) do srodka nie moze wchodzic swiatlo z zewnatrz.")

pdf.ln(1)
pdf.set_font("DejaVu", "B", 10)
pdf.multi_cell(0, 5.4, "Co znajdziesz w srodku", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(1)
bullet([
    "1. Wymiary i rysunki (4 rysunki: przekroj, widok z gory, panel, geometria optyczna)",
    "2. Kubek probki - jaki gabaryt, dlaczego taki, ile ziarna",
    "3. Uklad optyczny - pierscien R 10 mm, kat 35,5 st., przegrody, BPW34 bez soczewki",
    "4. Uklad mechaniczny - klapka, zawias, uszczelka, interlock lasera",
    "5. Materialy i druk 3D - co drukowac z czego, jak czernic",
    "6. Wykaz ciecia i otworow - lista do warsztatu",
    "7. Co jest w zestawie czesci, a co trzeba dokupic",
    "8. Procedura skladania krok po kroku",
    "9. Kalibracja i pierwsze pomiary (co zrobic, zeby wyniki byly powtarzalne)",
    "10. Czyszczenie i utrzymanie",
], 8.8)

# ================================================================ 1. WYMIARY
pdf.add_page()
h1("1. Wymiary i rysunki")
p("Wszystkie wymiary w milimetrach. Obudowa jest celowo wieksza niz 'na styk', zeby mozna ja bylo "
  "wydrukowac na dowolnej drukarce 3D o polu 180 x 180 mm (np. Ender-3, Prusa MINI) - dlatego "
  "korpus jest dzielony w pionie na dwie polowki skrecane 4 srubami M3.", 9)
table([
    ["Element", "Wymiar zewnetrzny", "Uwaga"],
    ["Korpus (dol)", "130 x 110 x 98 mm", "dwie polowki skrecane, scianka 2,4 mm"],
    ["Klapka (gora)", "130 x 110 x 24 mm", "uchylna na zawiasie z tylu"],
    ["Komora pomiarowa", "88 x 88 x 50 mm", "miesci kubek fi 80"],
    ["Komora elektroniki", "22 x 96 x 90 mm", "sucha, oddzielona scianka"],
    ["Okno pomiarowe", "fi 40 mm", "2 x szkiełko 60 x 20 mm + folia PTFE 0,25 mm"],
    ["Otwor na kubek", "fi 84 mm", "kubek wchodzi z luzem 2 mm"],
    ["Wysokosc calosci", "102 mm z klapka", "komora gorna nizsza o 20 mm (wer. 5)"],
], [48, 46, 88])
rys("dokumentacja/_rys1_bok.png", 178,
    "Rys. 1 - przekroj z boku (skala pionowa skrocona). Bieg swiatla: dioda 35,5 st. -> okno -> ziarno -> "
    "BPW34 (bez soczewki). Diody sa na gornej plytce, a swiatlo leci w dol.")

rys("dokumentacja/_rys2_gora.png", 150,
    "Rys. 2 - widok z gory bez klapki. Cztery kanaly na okregu R 10 mm (wer. 5), miedzy nimi cztery cienkie "
    "przegrody. Na srodku okno fi 40, nad nim BPW34 na wsporniku.")

# ================================================================ 2. KUBEK
pdf.add_page()
h1("2. Kubek probki - najwazniejszy gabaryt")
p("To jest miejsce, w ktorym najwiecej domowych czujnikow NIR zawodzi. Powod jest prosty: jesli "
  "warstwa ziarna jest za cienka, swiatlo przechodzi na wylot, odbija sie od dna i wraca - wynik "
  "zalezy wtedy od grubosci, a nie od wilgotnosci. Literatura fachowa nazywa to 'nieskonczona "
  "gruboscia' (infinite thickness): grubosc, powyzej ktorej wynik juz sie nie zmienia.", 9)

h2("2a. Co mowia zrodla")
table([
    ["Zrodlo", "Zalecenie", "Przeliczenie na nasz kubek"],
    ["USP <1119> / <1856> (NIR)", "grubosc > 10 mm dla proszkow; 'nieskonczona' przy 5 mm dla proszkow sprasowanych",
     "kubek 50 mm = 5x zapas"],
    ["Analytical Toxicology (NIR)", "penetracja 1-3 mm w proszku, zalecane > 10 mm",
     "OK"],
    ["Blitz, Diffuse Reflectance", "probka 5 mm i wiecej = nieskonczona", "OK"],
    ["Badania nad prezentacja probki (Foss, 1998)", "grubosc >= 10 mm wystarcza dla wiekszosci materialow",
     "OK"],
    ["NIST Handbook 44, 5.56(a)", "minimalna probka do pomiaru wilgotnosci: 100 g lub 400 ziaren",
     "kubek fi 80 x 50 = 181-205 g pszenicy (V = pi x 4^2 x 5 = 251 cm3, "
     "gestosc nasypowa 0,718-0,805 g/cm3 z literatury)"],
    ["Czujnik NIR pszenicy (2022)", "okno pomiarowe fi 20 mm, LED pod 45 st., oslona kwarcowa",
     "nasze fi 40 jest wieksze i bezpieczniejsze"],
    ["Czujnik NIR gleby", "6 LED pod 45 st. na okregu, dystans 15 mm, plamka fi 8 mm",
     "nasz uklad 4 diod na okregu, kat 35,5 st., to ta sama zasada"],
], [46, 76, 68], size=7.9)

h2("2b. Wybrane wymiary kubka")
table([
    ["Parametr", "Wartosc", "Dlaczego"],
    ["Srednica wewnetrzna", "80 mm", "2x wieksza od okna fi 40 - ziarno 'otacza' okno z zapasem"],
    ["Wysokosc", "50 mm", "warstwa 45-50 mm po wypelnieniu - minimum 30 mm, 3 x delta"],
    ["Grubosc scianki", "2 mm", "sztywne, nie ugina sie przy dociskaniu"],
    ["Dno", "plaskie, matowe czarne", "brak odbicia lustrzanego od dolu"],
    ["Pojemnosc", "251 ml (181-205 g pszenicy)", "spelnia NIST 100 g z 2x zapasem"],
    ["Material", "PETG czarny lub ABS czarny (druk) / kubek PP", "PP nie chlonie wody, PETG latwiej drukowac"],
    ["Wysokosc kolnierza", "5 mm", "kubek 'siada' na kolnierzu i zawsze jest tak samo wysoko"],
], [46, 62, 82], size=8.0)

note("KLUCZOWE: kubek musi byc wypelniany ZAWSZE DO PELNA. Nie ubic, nie potrzasac. Sa tu DWIE "
     "rozne rzeczy i obie wazne: (1) GRUBOSC warstwy - ponizej 35 mm sygnal zaczyna spadac "
     "(20 mm -> blad 2,9 pkt m.c., 30 mm -> 0,6 pkt), wiec kubek do pelna; (2) STOPIEN UBICIA - zmienia "
     "rozproszenie S i przy +-15% daje +-2,5 pkt m.c. bledu, ktorego zaden uklad elektroniczny nie "
     "naprawi. Dlatego napelniac z ustalonej wysokosci 2-3 cm, zgarniac linialem, nie stukac.")

h2("2c. Dlaczego nie mniejszy kubek")
bullet([
    "Kubek fi 50 mm i mniejszy: warstwa 30 mm to tylko ~90 g - ponizej minimum NIST, a ziarno "
    "przestaje 'zakrywac' okno (swiatlo wychodzi bokiem). Dodatkowo dawalby za cienka warstwe: "
    "przy fi 50 nie da sie uzyskac 40 mm bez kubka 90 mm wysokiego.",
    "Kubek fi 80 mm: ok. 200 g, warstwa 45-50 mm, okno fi 40 mm jest w calosci zakryte ziarnem. To jest "
    "najmniejszy rozmiar, ktory spelnia jednoczesnie warunek grubosci (>= 40 mm) i warunek masy.",
    "Wiekszy (fi 100 mm) nie wnosi nic poza gabarytem - dlatego zostajemy przy 80 mm.",
])


# ================================================================ 3. OPTYKA
pdf.add_page()
h1("3. Uklad optyczny - geometria poprawiona (wer. 5)")
note("POPRAWKA STRUKTURALNA. Do wer. 4 ten rozdzial podawal diody na okregu "
     "R = 33-34 mm, 24 mm nad oknem, pod katem 45 st. Wszystkie rachunki "
     "fotopradow w dokumentach 00/02/03 zakladaly jednak diode NA OSI "
     "detektora, 12,25 mm nad ziarnem. Te dwa opisy sa sprzeczne i nikt tego "
     "nie zauwazyl przez cztery wersje dokumentacji.\n\n"
     "Policzone metoda Monte Carlo (dokumentacja/optyka_mc.py, 2 mln fotonow, "
     "sprzezone z analityka do 0,5 %): pierscien R = 33,5 mm pod 45 st. "
     "wysyla 89 % swiatla POZA okno fi 50 - reszta pada na ramke. Fotoprady "
     "byloby 9,0 / 7,9 / 24,0 / 4,7 uA zamiast 339 / 222 / 69 / 40 uA, a SNR "
     "spadlby do 22 / 19 / 58 / 11. Czujnik zmierzylby praktycznie tylko "
     "kanal laserowy.", WARN, (253, 246, 232))

h2("3a. Nowa geometria: pierscien R = 10 mm, 4 mm nad oknem")
p("Diody leza na okregu o promieniu 10 mm, 4 mm nad plaszczyzna okna, kazda "
  "pochylona tak, ze jej os przecina srodek okna. Kat padania w srodku okna "
  "wynosi 35,5 st. (atan 10/14). Okno zmniejsza sie z fi 50 do fi 40 mm, bo "
  "przy wiekszym pierscieniu wieksze okno i tak nie pomagalo - swiatlo "
  "omijalo je bokiem i padalo na ramke.", 9)
table([
    ["Parametr", "Wer. 4 (bledna)", "Wer. 5 (poprawna)", "Dlaczego"],
    ["Promien okregu diod", "33-34 mm", "10 mm",
     "przy 10 mm wiazka trafia w okno"],
    ["Wysokosc diod nad ziarnem", "34 mm", "14 mm",
     "4 mm nad oknem + 10 mm szyby"],
    ["Kat padania w srodku", "45 st.", "35,5 st.", "atan(10/14)"],
    ["Srednica okna", "50 mm", "40 mm", "wieksze i tak bylo omijane"],
    ["Sprawnosc zbioru Ch1", "0,032 %", S.sprawnosc("Ch1"), "5,8x wiecej sygnalu"],
    ["Fotoprad Ch1", "9,0 uA", "82,1 uA", "MC, optyka_mc.py, pole 7,5 mm2"],
    ["SNR Ch4 (najgorszy)", "11", "65", "nadal 1,5 rzedu zapasu"],
], [46, 40, 40, 60], size=8.0)
p("Kat 35,5 st. nadal spelnia warunek, dla ktorego w ogole wybrano 45 st.: "
  "odbicie lustrzane od powierzchni ziarna leci wtedy w bok i nie trafia do "
  "detektora. Zysk sygnalu jest 5,8-krotny, a roznica katow niewielka - "
  "kompromis jest jednoznaczny.", 9)
rys("dokumentacja/_rys4_optyka.png", 168,
    "Rys. 4 - geometria jednego kanalu (rysunek w skali pionowej skroconej). "
    "Wiazka czerwona = swiatlo diody. Zolte = odbicie rozproszone, to jest sygnal. "
    "Odbicie lustrzane idzie w bok i nie trafia do detektora.")

h2("3b. Co to zmienia w mechanice")
bullet([
    "Plytka optyki: okrag otworow fi 5,1 mm zmniejsza sie z R = 33,5 do R = 10 mm. "
    "Diody sa teraz blisko siebie - miedzy nimi a BPW34 trzeba zostawic miejsce "
    "na 4 przegrody 3 mm (rozdz. 3d).",
    "Okno: fi 40 mm zamiast fi 50 mm. Ramka jest waska, wiec przestaje odcinac "
    "swiatlo.",
    "Wysokosc komory gornej: 4 mm nad oknem zamiast 24 mm. Obudowa jest NIZSZA "
    "o 20 mm - z 98 na ok. 78 mm.",
    "Kubek bez zmian: fi 80 x 50 mm. Zmiana dotyczy tylko gornej plytki.",
])

h2("3c. Katy i odleglosci")
table([
    ["Parametr", "Wartosc", "Skad to wynika"],
    ["Kat padania swiatla", "35,5 st. do osi okna", "atan(10/14); eliminuje odbicie lustrzane"],
    ["Promien okregu diod", "10 mm", "MC: przy 33-34 mm 89 % swiatla omijalo okno"],
    ["Odleglosc dioda - okno", "4 mm", "z geometrii 35,5 st."],
    ["Odleglosc okno - BPW34", "10 mm", "BPW34 na wsporniku, bez soczewki"],
    ["Plamka na ziarnie (Ch1)", "r90 = 27 mm", "MC: 90 % energii w tym promieniu"],
    ["Srednica okna", "40 mm", "MC: wieksze i tak bylo omijane"],
    ["Przegrody miedzy kanalami", "4 szt., grubosc 3 mm", "brak przeciekow miedzy kanalami"],
], [52, 50, 88], size=8.0)

h2("3d. Kolejnosc kanalow (wazne przy montazu)")
table([
    ["Pozycja (godzina)", "Kanal", "Dioda", "Kabel / kolor"],
    ["10:30", "Ch1", "TSHF5410 (890 nm, przezroczysta)", "zolty"],
    ["01:30", "Ch2", "TSAL6400 (940 nm, niebieskoszara)", "zielony"],
    ["04:30", "Ch3", "LCU982561A (laser 975 nm, TO-18 fi 5,6)", "czerwony - NIE mylic"],
    ["07:30", "Ch4", "LED 3W 3535 (1030-1050 nm, na PCB)", "niebieski"],
], [34, 26, 76, 54], size=8.0)

note("WAZNE: obudowa TO-18 i TO-56 maja ta sama srednice kołnierza (5,6 mm), wiec gniazdo fi 5,7 mm "
     "pasuje do obu. Nie trzeba zmieniac rysunku plytki optyki przy zamianie lasera.", (40, 130, 70), (232, 246, 234))
note("Laser (Ch3) jest jedynym elementem, ktory moze uszkodzic wzrok. Montuj go tak, zeby jego "
     "okienko patrzylo WYLACZNIE w okno pomiarowe, nigdy w strone szczeliny klapki. Kabel czerwony "
     "i naklejka ostrzegawcza obok wyprowadzenia.", WARN, (253, 246, 232))

# ================================================================ 4. MECHANIKA
pdf.add_page()
h1("4. Uklad mechaniczny - klapka, zawias, interlock")
p("Klapka jest calkowicie uchylna (zawias z tylu), bo musi spelniac dwa zadania naraz: dociskac "
  "kubek do okna i odcinac laser przy otwarciu. Dlatego mikroprzelacznik jest zamontowany w "
  "zawiasie, a nie w sciance - przy uchyleniu rozwiera sie natychmiast.", 9)

h2("4a. Elementy mechaniczne")
table([
    ["Element", "Wymiar / typ", "Funkcja"],
    ["Zawias", "2 x zawias plastikowy 20 x 30 mm lub 2 x pret 3 mm", "klapka uchylna"],
    ["Uszczelka", "pianka EPDM 3 mm, samoprzylepna", "brak szczeliny na swiatlo z zewnatrz"],
    ["Mikroprzelacznik", "SS-5GL (jest w zestawie TME)", "interlock - odcina laser przy otwarciu"],
    ["Zaczep", "2 x magnes neodymowy fi 6 mm", "klapka sie domyka, ale daje sie otworzyc palcem"],
    ["Sruba dociskowa", "M4 x 20, motylek", "dociska kubek do okna (powtarzalna sila)"],
    ["Stopki", "4 x gabka / filc fi 12 mm", "nie rysuje stolu, tlumi drgania"],
    ["Ucho", "opcjonalnie - tasma 20 mm", "noszenie"],
], [40, 64, 86], size=8.0)

h2("4b. Jak dziala interlock (bezpieczenstwo)")
note("POPRAWKA KRYTYCZNA (audyt zewnetrzny, punkt 3 - potwierdzony). "
    "Poprzednia wersja tego rozdzialu opisywala interlock WYLACZNIE "
    "programowo: mikroprzelacznik -> ESP32 -> firmware gasi laser. "
    "To jest NIEWYSTARCZAJACE. Jesli firmware sie zawiesi, jesli petla "
    "glowna utknie, jesli GPIO zostanie uszkodzone albo zwarcie na plytce "
    "podtrzyma stan wysoki - laser pozostaje WLACZONY przy otwartej "
    "klapce. Klase 3B (25 mW, 975 nm) trzeba traktowac jak zrodlo, ktore "
    "moze uszkodzic wzrok. Program nie moze byc jedyna bariera.",
     (180, 30, 30), (252, 236, 236))

h2("4c. Interlock sprzetowy - obwod, ktory dziala bez procesora")
num([
    "Przekaznik SAFETY (styk NC, cewka 5 V) w szeregu z zasilaniem lasera. "
    "Brak napiecia na cewce = styk rozwiera = laser odciety FIZYCZNIE.",
    "Cewka przekaznika zasilana przez styk mikroprzelacznika SS-5GL - "
    "tak, ze OTWARCIE klapki przerywa obwod cewki, a nie tylko podaje "
    "informacje do procesora.",
    "Rownolegle do styku klapki: przycisk RESET (NO). Po otwarciu klapki "
    "przekaznik zostaje rozwarty i NIE WRACA sam - trzeba go swiadomie "
    "przywrocic. To wlasnie wymog 'brak automatycznego wznowienia'.",
    "ESP32 steruje laserem DRUGIM stykiem (NO) przekaznika - czyli "
    "potrzebne sa DWA warunki naraz: klapka zamknieta ORAZ firmware "
    "podaje sygnal. Oba musza byc spelnione.",
    "Kontrola przerwania przewodu: obwod cewki jest petla NC. Przecieta "
    "zylka = brak napiecia = laser odciety. Awaria dziala w strone "
    "bezpieczna.",
    "Kontrolka 'LASER AKTYWNY' zasilana z tego samego obwodu co laser "
    "(nie z GPIO) - swieci tylko wtedy, gdy laser naprawde moze swiecic.",
    "Naklejka 'LASER 975 nm kl. 3B' na klapce od zewnatrz - wymog EN 60825-1.",
])

table([
    ["Scenariusz awarii", "Interlock programowy", "Interlock sprzetowy"],
    ["Firmware sie zawiesil", "laser swieci - AWARIA", "laser odciety"],
    ["GPIO uszkodzone / zwarte", "laser swieci - AWARIA", "laser odciety"],
    ["Klapka otwarta w trakcie pomiaru", "gasi w < 50 ms", "gasi w < 20 ms"],
    ["Przerwany przewod do czujnika", "brak odczytu - roznie", "laser odciety"],
    ["Powrot klapki po awarii", "wznawia automatycznie", "wymaga RESET"],
], [62, 58, 52], size=8.0)

p("Liczby: przekaznik sygnalowy (np. Finder 40.31, cewka 5 V / 30 mA, "
  "styk 6 A) ma czas zadzialania 5-8 ms. Do tego dochodzi mechaniczne "
  "otwarcie klapki (kilkadziesiat ms), wiec odciecie nastepuje zanim "
  "klapka odsloni okno. To jest cala roznica miedzy interlockiem "
  "sprzetowym a programowym: sprzet dziala nawet wtedy, gdy program "
  "juz nie dziala.", 8.8)

note("CZEGO INTERLOCK NIE ZALATWIA - przeczytaj przed pierwszym "
     "uruchomieniem. (1) Odbicie od ziarna jest rozproszone, ale po "
     "otwarciu klapki i zajrzeniu do komory oko jest w osi wiazki - "
     "dlatego NIE WOLNO zagladac do srodka przy otwartej klapce i "
     "wlaczonym zasilaniu, nawet jesli wydaje sie, ze laser nie swieci. "
     "(2) Klase 3B liczy sie dla mocy 25 mW przy 975 nm - to jest "
     "10-25x wiecej niz granica klasy 1. (3) Mikroprzelacznik SS-5GL "
     "ma styki na 5 A, ale przy 5 V i suchym obwodzie moga się "
     "utleniac - raz na rok sprawdzic omomierzem. (4) Przekaznik "
     "safety to nadal element mechaniczny: ma skonczona liczbe "
     "zadzialan (ok. 100 000) i moze sie zespawac. Jesli kiedykolwiek "
     "pojawi sie watpliwosc - wymienic przekaznik, kosztuje 15 zl. "
     "(5) To nie jest certyfikacja bezpieczenstwa. Formalna ocena "
     "ryzyka i ewentualny pomiar rozproszonego promieniowania sa poza "
     "zakresem tego projektu.", (150, 90, 20), (253, 246, 232))

note("KOSZT: przekaznik ok. 12-18 zl + przycisk RESET 3 zl + kilka "
     "przewodow. To najmniej wazna pozycja w calym projekcie i jedyna, "
     "ktorej pominiecie moze kosztowac wzrok. Nie oszczedzac.", (180, 30, 30), (252, 236, 236))

# ================================================================ 5. MATERIALY
pdf.add_page()
h1("5. Materialy i druk 3D")
p("Forumowe doswiadczenia (mikroskopia, astrofotografia, optyka DIY) sa tu zgodne: czarny matowy "
  "PLA lub PETG wystarcza, ale sam kolor nie zalatwia sprawy. Najwazniejsze sa przegrody i "
  "zmatowienie powierzchni - gladki czarny plastik odbija swiatlo pod katem jak lustro.", 9)

table([
    ["Element", "Material", "Uwagi z praktyki"],
    ["Korpus, klapka", "PETG czarny lub PLA matowy czarny", "PETG mniej peka, PLA latwiej sie drukuje"],
    ["Wneki optyczne, przegrody", "ten sam material, 100% wypelnienia", "zadnych przezroczystych warstw"],
    ["Pierscien dociskowy PTFE", "PETG czarny", "dociska bez kleju"],
    ["Kubek", "PETG czarny (lub gotowy kubek PP 250 ml)", "PETG nie chlonie wody"],
    ["Powierzchnie wewnetrzne", "matowe + czarna farba lub sadza", "forum: 'matt PLA + baffle' = najlepszy efekt"],
], [42, 56, 92], size=8.0)

h2("5a. Jak zrobic wnetrze naprawde czarne")
bullet([
    "Drukuj z widoczna warstwa (0,2 mm) - mikro-rowki rozpraszaja swiatlo lepiej niz gladka powierzchnia.",
    "Wneke komory pomiarowej pomaluj czarna farba matowa w sprayu (2 cienkie warstwy).",
    "Alternatywa z forum optycznego: 'okopcenie swieca' (sadza) - najczarniejsza powierzchnia, jaka da "
    "sie zrobic domowym sposobem; uwaga na elementy optyczne - sadzic tylko scianki.",
    "PETG-CF (z wloknem weglowym) daje matowa fakture bez malowania - jesli masz taka szpule, uzyj jej.",
    "NIE uzywaj zywic UV (resin) do wnek optycznych - autofluoryzuja i swieca w NIR.",
])

h2("5b. Ustawienia druku")
table([
    ["Parametr", "Wartosc", "Dlaczego"],
    ["Wysokosc warstwy", "0,2 mm", "matowa powierzchnia zamiast gladkiej"],
    ["Wypelnienie", "25 % (korpus), 100 % (przegrody)", "sztywnosc + nieprzezroczystosc"],
    ["Scianki", "3 obrysy (1,2 mm)", "szczelnosc na swiatlo"],
    ["Temperatura", "PETG 240/80, PLA 210/60", "standard"],
    ["Postprocessing", "tylko usunac support, NIE szlifowac wnek", "szlif = polysk = odbicia"],
], [44, 54, 92], size=8.0)

# ================================================================ 6. WYKAZ CIESCIA
pdf.add_page()
h1("6. Wykaz ciecia i otworow (lista do warsztatu)")
p("Ta tabela to gotowa lista do wydrukowania i polozenia na warsztacie. Wszystkie otwory wiercone "
  "prostopadle, po zdjeciu klapki.", 9)
table([
    ["Nr", "Element", "Operacja", "Wymiar", "Ilosc"],
    ["1", "Korpus - scianka przednia", "otwor na panel LCD", "36 x 20 mm", "1"],
    ["2", "Korpus - scianka przednia", "otwory na przyciski fi 12", "fi 12 mm", "4"],
    ["3", "Korpus - scianka przednia", "otwor na diody statusu", "fi 5 mm", "2"],
    ["4", "Korpus - scianka boczna", "gniazdo zasilania 12 V", "fi 8 mm", "1"],
    ["5", "Korpus - dno komory", "otwor na kubek", "fi 84 mm", "1"],
    ["6", "Korpus - dno komory", "kolnierz oporowy kubka", "fi 88 x 5 mm", "1"],
    ["7", "Korpus - gora komory", "gniazdo okna pomiarowego", "fi 54 x 3 mm", "1"],
    ["8", "Klapka", "okno (przelot swiatla)", "fi 40 mm", "1"],
    ["9", "Klapka", "gniazdo mikroprzelacznika", "12 x 8 mm", "1"],
    ["10", "Klapka", "gniazdo magnesow", "fi 6,2 x 2 mm", "2"],
    ["11", "Plytka optyki", "otwory pod diody 5 mm", "fi 5,1 mm", "2"],
    ["12", "Plytka optyki", "otwor pod BPW34", "2,6 x 2,6 mm", "1"],
    ["13", "Plytka optyki", "gniazdo lasera TO-18", "fi 5,7 mm", "1"],
    ["13a", "Plytka optyki", "gniazdo BPW34 (bez soczewki)", "2,6 x 2,6 mm", "1"],
    ["14", "Korpus - laczenie polewek", "otwory na sruby M3", "fi 3,2 mm", "4"],
    ["15", "Korpus - mocowanie PCB", "dystanse M3", "fi 3,2 mm", "4"],
], [12, 56, 58, 34, 30], size=7.9)

h2("6a. Sruby i drobnica")
table([
    ["Element", "Ilosc", "Uwaga"],
    ["Sruba M3 x 12 + nakretka", "12", "polewki korpusu, mocowanie PCB"],
    ["Sruba M3 x 8", "8", "plytka optyki, ramka okna"],
    ["Sruba M4 x 20 + motylek", "1", "docisk kubka"],
    ["Wkladka gwintowana M3 (opcja)", "8", "jesli klapka ma byc otwierana czesto"],
], [62, 24, 96], size=8.0)

# ================================================================ 7. CO JEST
pdf.add_page()
h1("7. Co jest w zestawie czesci, a czego brakuje")
p("Lista jest podzielona na to, co juz zamowione (TME + Allegro), i to, co trzeba dokupic lub "
  "wydrukowac. Celowo oddzielone, zeby nie kupowac drugi raz tego samego.", 9)
h2("7a. Juz masz (TME, proforma 1265319552 F) - czesci do obudowy")
table([
    ["Element", "Ilosc", "Do czego w obudowie"],
    ["SS-5GL mikroprzelacznik", "1", "interlock klapki"],
    ["ICM-308-1-GT podstawka DIP-8", "2", "LMC6482 na plytce elektroniki"],
    ["LIYCY 2 x 0,25 mm (1 m)", "1", "przewody do diod i przelacznika"],
    ["ALU-G0123 radiator", "1", "pod dioda 3 W (Ch4)"],
    ["BC337-40 / BC547B", "6 + 6", "klucze LED"],
    # BYLO: PR01-10R (10 Ohm). To wartosc z wer. 5, sprzed przeliczenia pradu.
    # Przy 10 Ohm prad LED to 340 mA i 1,16 W w rezystorze - ponad 3x moc
    # znamionowa PR01 (1 W). Rezystor sie spali, a dioda dostanie 3x prad.
    # Poprawnie: 36 Ohm -> 94 mA, 0,32 W, zapas 3x. Zgodne z make_audyt.py,
    # make_pdf.py i rozdz11.py.
    ["PR01-36R (36 Ohm)", "1", "naped LED Ch1/Ch2 (94 mA, 0,32 W)"],
    ["PR02-15R (15 Ohm)", "2", "SZEREGOWO = 30 Ohm, naped lasera Ch3"],
], [58, 18, 106], size=8.0)

h2("7b. Dokupic (Allegro / sklep z narzedziami)")
table([
    ["Element", "Ilosc", "Orientacyjna cena", "Gdzie"],
    ["Zawias plastikowy 20 x 30 mm", "2", "3-6 zl", "Allegro / Castorama"],
    ["Uszczelka EPDM 3 mm samoprzylepna, 1 m", "1", "8-12 zl", "Allegro"],
    ["Magnes neodymowy fi 6 x 2 mm", "4", "5-9 zl", "Allegro"],
    ["Sruba M4 x 20 + motylek + nakretka", "1 kpl", "2-4 zl", "Castorama / Leroy"],
    ["Sruba M3 x 12 / M3 x 8 + nakretki", "20", "10-15 zl", "Castorama"],
    ["Farba matowa czarna w sprayu", "1", "15-25 zl", "Castorama"],
    ["Gabka / filc na stopki fi 12", "4", "3-5 zl", "pasmanteria"],
    ["Kubek PP 250 ml fi 80 (opcja zamiast druku)", "2", "5-8 zl", "sklep gastro"],
], [76, 16, 34, 56], size=7.9)
note("RAZEM dodatkowe zakupy: ok. 50-85 zl. Najdrozsza pozycja to farba w sprayu - jesli masz "
     "czarna mate, to juz 15-25 zl mniej.")

# ================================================================ 8. SKLADANIE
pdf.add_page()
h1("8. Skladanie krok po kroku")
p("Kolejnosc ma znaczenie: najpierw optyka, potem elektronika, na koncu kubek i klapka - bo inaczej "
  "nie da sie ustawic diod pod wlasciwym katem.", 9)
num([
    "Wydrukuj korpus (2 polowki), klapke, pierscien dociskowy PTFE i plytke optyki.",
    "Wtop nakretki M3 w polowki korpusu (lutownica z koncowka szeroka, 220 C) albo uzyj wkladke gwintowane.",
    "Skrec dolna polowke z gorna 4 srubami M3 - sprawdz, czy szczelina nie przekracza 0,3 mm.",
    "Wklej ramke okna: dolne szkiełko 76 x 26 mm na cienka warstwe uszczelki, NIE na klej.",
    "Poloz folie PTFE 0,25 mm (przycieta do fi 40) i przylap ja pierscieniem dociskowym - bez kleju.",
    "Przykrec plytke optyki 4 srubami M3 x 8. Diody wsuwaj od dolu, klej tylko na krawedzi oprawki.",
    "Ustaw kazda diode pod katem 35,5 st. - uzyj szablonu z wydruku 3D albo kartonowego trojkata "
    "przycietego do tego kata. Kat mierzy sie do OSI okna, nie do podstawy.",
    "Wsuń BPW34 w gniazdo nad oknem (noga dluzsza = anoda), 10 mm nad szyba - bez soczewki.",
    "Zamontuj mikroprzelacznik w klapce tak, zeby przy zamknieciu byl wcisniety na 1 mm.",
    "Przykrec plytke elektroniki w komorze suchej, przeciagnij taseme przez otwor fi 10.",
    "Zamontuj zawias, magnesy, docisk M4 i stopki.",
    "Naklej etykiete ostrzegawcza laserowa na klapce (obowiazkowo).",
    "Test: wlacz 12 V, sprawdz, ze laser NIE swieci przy otwartej klapce.",
], 8.8)

note("Test szczelnosci optycznej (zrob go zawsze po skladaniu): wlacz wszystkie kanaly po kolei w "
     "ciemnym pokoju, przy zalozonej klapce i PUSTYM kubku, i zapisz wskazania. Potem powtorz przy "
     "zapalonym swietle w pokoju. Roznica wieksza niz 2 % = nieszczelnosc - szukaj szczeliny przy "
     "uszczelce klapki.", WARN, (253, 246, 232))

# ================================================================ 9. KALIBRACJA
pdf.add_page()
h1("9. Kalibracja i pierwsze pomiary")
p("Obudowa jest po to, zeby kazdy pomiar byl robiony w tych samych warunkach. Jesli warunki sa "
  "stale, to wystarczy 4-6 probek do kalibracji, zeby zejsc do bledu +-1,0-1,5 %.", 9)

h2("9a. Procedura jednego pomiaru")
num([
    "Wypelnij kubek ziarnem do pelna, wyrownaj powierzchnie (bez ubijania).",
    "Wloz kubek, dokrec klapke dociskiem M4 (zawsze tak samo mocno).",
    "Zmierz ciemno: wszystkie diody OFF, zapisz 4 napiecia (to jest zero).",
    "Zmierz kolejno Ch1, Ch2, Ch3, Ch4 - po 5 impulsow, srednia.",
    "Zmierz referencje PTFE: krazek PTFE 4 mm zamiast ziarna, te same 4 kanaly.",
    "Oblicz R = (probka - ciemno) / (PTFE - ciemno) dla kazdego kanalu.",
    "Indeks wilgotnosci = R(Ch3) / R(Ch1) lub kombinacja 4 kanalow (regresja).",
], 8.8)

h2("9b. Ile probek do kalibracji")
table([
    ["Liczba probek", "Osiagana dokladnosc", "Komentarz"],
    ["4-6", "+-1,0-1,5 %", "wystarczy do uzytku domowego / suszarni"],
    ["10-15", "+-0,5-0,9 %", "poziom sklepowych wilgotnosciomierzy"],
    ["30+", "+-0,3 %", "poziom laboratoryjny - raczej nieosiagalny domowo"],
], [34, 44, 104], size=8.0)
p("Probki musza byc rozlozone rownomiernie w calym zakresie (np. 11, 14, 17, 20, 23 %), a wilgotnosc "
  "wzorcowa oznaczona metoda suszarkowa (ISO 712 dla zbóż).", 8.6)

h2("9c. Co psuje pomiar najbardziej (kolejnosc waznosci)")
table([
    ["Czynnik", "Wplyw", "Jak ograniczyc"],
    ["Temperatura ziarna", "bardzo duzy (0,5-1 % wilgotnosci na 10 K)", "mierzyc DS18B20 w kubku, korygowac"],
    ["Stopien ubicia / dosypania", "duzy", "zawsze do pelna, ten sam kubek"],
    ["Zmiana diody (napiecie, temperatura)", "sredni", "impuls 200 ms, przerwa 1 s, stala temperatura"],
    ["Swiatlo z zewnatrz", "sredni", "zamknieta klapka + uszczelka"],
    ["Kurz na PTFE / oknie", "maly, ale narastajacy", "czyscic po kazdej sesji"],
], [56, 62, 64], size=8.0)

# ================================================================ 10. UTRZYMANIE
pdf.add_page()
h1("10. Czyszczenie i utrzymanie")
table([
    ["Element", "Czym czyscic", "Czego NIE robic"],
    ["Okno (szkiełko)", "miekkа szmatka + woda z mydlem, potem sucho", "NIE izopropanol, NIE przecierac na sucho"],
    ["Soczewka akrylowa", "dmuchnac, potem woda + mydlo", "NIE alkohol (mętnieje), NIE sucha szmatka (rysy)"],
    ["Folia PTFE 0,25 mm i krazek wzorcowy", "miecki pedzel, sprezone powietrze", "NIE szlifowac, NIE myc rozpuszczalnikiem"],
    ["Kubek", "woda, szczotka, wysuszyc", "NIE myc w zmywarce (PETG sie odksztalca)"],
    ["Wneka optyczna", "pedzel, ewentualnie odkurzacz", "NIE wycierac szmatka - zostawia wlokna"],
    ["Styki mikroprzelacznika", "kontrola raz na sezon", "-"],
], [58, 66, 58], size=8.0)

h1("11. Najczestsze bledy przy budowie (z forow i literatury)")
table([
    ["Blad", "Skutek", "Poprawka"],
    ["Za cienka warstwa ziarna", "wynik zalezy od grubosci, nie od wilgotnosci", "kubek 50 mm, zawsze do pelna (>= 30 mm)"],
    ["Diody pod katem 0 st. (prostopadle)", "odbicie lustrzane zaniża wynik", "35,5 st. - obowiazkowo"],
    ["Brak przegrod miedzy kanalami", "kanal 890 nm 'przeswietla' kanal 940 nm", "4 przegrody z czarnego plastiku"],
    ["Gladkie, blyszczace wnetrze", "swiatlo krazy w komorze", "matowe + czarna farba"],
    ["Brak pomiaru ciemnego", "offset wzmacniacza dryfuje", "mierzyc ciemno przed kazda seria"],
    ["PTFE przyklejony na klej", "klej zolknie i zmienia odbicie", "tylko docisk pierscieniem"],
    ["PTFE czyszczony IPA", "PTFE matowieje i zmienia odbicie", "woda + mydlo, miecki pedzel"],
    ["Laser bez interlocka", "ryzyko uszkodzenia wzroku", "SS-5GL w klapce + firmware"],
], [52, 62, 68], size=7.9)

h1("12. Podsumowanie wymiarow (do wydruku)")
note("ZEWNETRZNE: 130 x 110 x 98 mm (z klapka 122 mm)\n"
     "KOMORA PROBKI: 88 x 88 x 50 mm, otwor na kubek fi 84\n"
     "KOMORA ELEKTRONIKI: 22 x 96 x 90 mm\n"
     "OKNO: fi 40 mm (2 x szkiełko 60 x 20 x 1 mm + FOLIA PTFE 0,25 mm)\n"
     "  POPRAWKA (tura 57): bylo 'PTFE 1 mm' - sprzeczne z budzetem optycznym,\n"
     "  ktory liczy transmitancje 42,5 % dla 0,109 mm. Model Kubelki-Munka dla\n"
     "  plyty: przy 1 mm transmitancja spada do 4-16 % (zaleznie od S_PTFE),\n"
     "  czyli sygnal bylby 3-10x slabszy, niz zakladaja wszystkie rachunki.\n"
     "  Wlasciwa grubosc to FOLIA 0,1-0,25 mm, nie plytka 1 mm.\n"
     "BPW34: 10 mm nad szyba, na osi okna, BEZ soczewki\n"
     "       (soczewka odrzucona po ray tracingu - rozdz. 12 karty)\n"
     "DIODY: 4 szt. na okregu R 10 mm, 4 mm nad oknem, kat 35,5 st. (wer. 5)\n"
     "KUBEK: fi 80 x 50 mm, warstwa ziarna 45-50 mm, ok. 200 g pszenicy\n"
     "KLAPKA: uchylna, zawias 2 szt., uszczelka EPDM 3 mm, magnesy fi 6, docisk M4\n"
     "BEZPIECZENSTWO: mikroprzelacznik SS-5GL w klapce, etykieta laserowa kl. 3B", ACC, (240, 247, 250))

pdf.output(OUT)
print("OK ->", OUT)
