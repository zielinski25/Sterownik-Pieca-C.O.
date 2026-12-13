# -*- coding: utf-8 -*-
import sys
src = "make_audyt.py"
s = open(src, encoding="utf-8").read()
n=0
def rep(old,new,tag):
    global s,n
    if s.count(old)!=1:
        print("!!! %s : %d"%(tag,s.count(old))); sys.exit(1)
    s=s.replace(old,new); n+=1; print("OK: %s"%tag)

rep('''    "3. REZYSTOR SPRZEZENIA: 10 MOhm i 100 MOhm z BOM sa BLEDNE o 4 rzedy.\\n"
    "   Fotoprad to ok. 1 mA, nie 100 nA. Rf = 1 kOhm + zworka 100R / 10k.\\n\\n"''',
'''    "3. REZYSTOR SPRZEZENIA: 10 MOhm i 100 MOhm z BOM sa BLEDNE o 4 rzedy.\\n"
    "   Fotoprad to 47-159 uA, nie 100 nA. Rf = 4,7 kOhm + zworka 1k / 10k.\\n\\n"''',
    "streszczenie pkt 3")

rep('''p("Ch1 (TSHF5410 890 nm), Ch2 (TSAL6400 940 nm), Ch4 (LED 3535 3 W 1030-1050 nm), "
  "BPW34, LMC6482, ADS1115, soczewka fi25 f=+42, plytka PTFE 76x26x1, okno z dwoch "
  "szkielek, kubek fi80 x 50, zawias, mikroprzelacznik SS-5GL. Wszystko zostaje.")''',
'''p("Ch1 (TSHF5410 890 nm), Ch2 (TSAL6400 940 nm), Ch4 (LED 3535 3 W 1030-1050 nm), "
  "BPW34, LMC6482, ADS1115, plytka PTFE 76x26x1, okno z dwoch szkielek, kubek fi80 x 50, "
  "zawias, mikroprzelacznik SS-5GL. Wszystko zostaje. Wypada natomiast SOCZEWKA fi25 "
  "f=+42 - rozdzial 11.3 pokazuje, dlaczego (ray tracing).")''',
    "czego nie zmieniamy")

rep('''    [["Moc lasera przy 41,7 mA", "23 mW", "nota LCU982561A, 0,82 mW/mA"],
     ["Refleksja R(975, 16%)", "0,711", "model Kubelka-Munk"],
     ["Sprawnosc zbioru (fi25 @ 35 mm)", "5%", "geometria - patrz nizej"],
     ["Transmisja okna (2 x szklo 1 mm)", "92%", "szklo float, 4% na powierzchnie"],
     ["Czulosc BPW34 @ 975 nm", "0,52 A/W", "0,65 A/W @900 nm x Srel(0,80)"],
     ["FOTOPRAD", "1,0 mA", "iloczyn powyzszych"]],
    [62, 34, 78], highlight=[5])''',
'''    [["Moc lasera przy 41,7 mA", "23 mW", "nota LCU982561A (0,82 mW/mA, typ.)"],
     ["Moc lasera - skrajny egzemplarz", "10,9 mW", "Ith 20 mA, eta 0,5 mW/mA"],
     ["Refleksja R(975, 16%)", "0,711", "model Kubelka-Munk"],
     ["Sprawnosc zbioru (samo BPW34, 12 mm)", "0,553%", "Monte Carlo, mc_optyka.py"],
     ["  w tym okno fi 50, T = 92%", "0,92", "zawarte w liczbie powyzej"],
     ["Czulosc BPW34 @ 975 nm", "0,52 A/W", "0,65 A/W @900 nm x Srel(0,80)"],
     ["FOTOPRAD (moc typowa)", "47 uA", "iloczyn powyzszych"],
     ["FOTOPRAD (moc minimalna)", "21 uA", "skrajny egzemplarz z noty"]],
    [62, 34, 78], highlight=[7, 8])''',
    "bilans 4.1 tabela")

rep('''box("SPROSTOWANIE BŁĘDU WERSJI 1: zakladalem fotoprad rzedu 100 nA i rezystor "
    "sprzezenia 10-100 MOhm. Rzeczywisty fotoprad to ok. 1 mA. Na 10 MOhm dalby 10 kV - "
    "wzmacniacz bylby zatkany, a uklad nie do skalibrowania. Rezystory 10 MOhm i "
    "100 MOhm w dotychczasowym BOM sa bledne o cztery rzedy wielkosci.", "bad")

H2("4.2 Skad 5% sprawnosci zbioru")
p("Soczewka fi25 f=+42 ustawiona ok. 35 mm nad oknem, plamka swiatla rozproszonego na "
  "oknie ma ok. 20 mm. Kat brylowy zbierany przez soczewke: katy 2,1:1 to ok. 0,15 sr. "
  "Polkula to 6,28 sr. Zbieramy wiec ok. 2,4% polkuli, razy transmisja soczewki 0,90 "
  "i okna 0,92 - daje ok. 2%. Przyjeto 5% jako wartosc optymistyczna dla plamki "
  "blizej osi. Nie zmieniac soczewki - 5% wystarcza z ogromnym zapasem.", 8.6)''',
'''box("TRZY SPROSTOWANIA W TYM ROZDZIALE (wersje 1, 2 i 3):\\n\\n"
    "(1) fotoprad to NIE 100 nA, tylko 47 uA (moc typowa) - rezystory 10 MOhm i 100 MOhm "
    "z BOM sa bledne o 6 rzedow wielkosci.\\n\\n"
    "(2) fotoprad to NIE 1,0 mA - ta liczba powstawala z 5% sprawnosci zbioru, ktora bylo "
    "zgadywana. Ray tracing (rozdz. 11.3) dal 0,553% - czyli 1,0 mA bylo 21x zawyzone.\\n\\n"
    "(3) moc lasera to NIE zawsze 24,3 mW - nota dopuszcza 10,9 mW dla slabej diody.", "bad")

H2("4.2 Skad 0,553% sprawnosci zbioru - i dlaczego soczewka wypada")
p("Wartosc 0,553% polkuli pochodzi z ray tracingu Monte Carlo (dokumentacja/mc_optyka.py, "
  "400 000 promieni, rozklad Lamberta na plamce fi 30 mm, okno fi 50 mm o transmisji 0,92). "
  "Kontrola analityczna dla malej plamki: A_det / (2 pi d^2) = 7,0 mm2 / (2 pi x 12^2 mm2) "
  "= 0,77% - zgodne z MC w granicach geometrii plamki.", 8.6)
p("Ten sam skrypt policzyl soczewke fi25 f=+42 w odleglosci 10 mm od ziarna: 0,477% polkuli, "
  "czyli 0,86x tego, co samo BPW34. Soczewka w tej geometrii POGARSZA sygnal - szczegoly "
  "i pelna tabela wariantow w rozdziale 11.3.", 8.6)''',
    "4.2 sprawnosc zbioru")

rep('''tab(["Kanal", "Fotoprad", "Rf dla 1,0 V", "Uwaga"],
    [["Ch1 890 nm", "~0,9 mA", "1,1 kOhm", "referencja"],
     ["Ch2 940 nm", "~0,8 mA", "1,3 kOhm", "pomocniczy"],
     ["Ch3 975 nm", "~1,0 mA", "1,0 kOhm", "glowny pomiar"],
     ["Ch4 1040 nm", "~0,5 mA", "2,0 kOhm", "korekcja dryfu"]],
    [34, 34, 36, 70])
box("ZALECENIE: Rf = 1 kOhm nominalnie, plus zworka do wyboru 100 Ohm i 10 kOhm. "
    "Trzy rezystory kosztuja mniej niz 1 zl, a chronia przed sytuacja, w ktorej "
    "trzeba zamawiac plytke drugi raz. Zworka na padzie, nie lutowana na stale.", "good")''',
'''tab(["Kanal", "Fotoprad", "Rf dla 1,0 V", "Rf = 4,7 kOhm", "Uwaga"],
    [["Ch1 890 nm", "159 uA", "6,3 kOhm", "0,75 V", "referencja"],
     ["Ch2 940 nm", "108 uA", "9,2 kOhm", "0,51 V", "pomocniczy"],
     ["Ch3 975 nm", "47 uA", "21,3 kOhm", "0,22 V", "glowny pomiar"],
     ["Ch4 1040 nm", "78 uA", "12,8 kOhm", "0,37 V", "korekcja dryfu"]],
    [28, 30, 32, 32, 52])
box("ZALECENIE: Rf = 4,7 kOhm nominalnie (jedna wartosc dla wszystkich czterech kanalow), "
    "plus zworka 1 kOhm (dla slabej diody laserowej) i 10 kOhm (tylko Ch3). "
    "Przy 4,7 kOhm wymagane Cf,min = 40 pF (C_in = 70 pF, GBW 1,5 MHz), pasmo 852 kHz - "
    "zapas 6600x wobec 128 SPS. Pady Cf: 0 / 10 / 22 / 47 pF.", "good")''',
    "4.3 Rf tabela")

rep('''p("Szum Johnsona rezystora 1 kOhm w pasmie 10 Hz to 0,4 uV. ADS1115 przy PGA "
  "+-0,256 V ma LSB = 7,8 uV. Sygnal przy 1 V spoczynkowym i czulosci 1,05% na punkt "
  "to 10,5 mV na punkt procentowy. Rozdzielczosc 0,01 punktu procentowego jest wiec "
  "osiagalna bez usredniania - dominuje dryf, nie szum. To znaczy, ze walka o SNR "
  "jest strata czasu: caly budzet bledu idzie na geometrie i procedure.", 8.6)''',
'''p("Szum Johnsona rezystora 4,7 kOhm w pasmie 10 Hz to 0,87 uV. ADS1115 przy PGA "
  "+-0,256 V ma LSB = 7,8 uV - czyli szum rezystora jest 9x mniejszy od jednego "
  "ziarna przetwornika, a wzmacniacz LMC6482 (37 nV/sqrt(Hz) -> 0,12 uV w 10 Hz) "
  "jeszcze mniejszy. Sygnal Ch3 przy 4,7 kOhm to 0,22 V; czulosc 1,05% na punkt "
  "procentowy daje 2,3 mV na punkt, czyli LSB = 0,003 pkt. Rozdzielczosc nie jest "
  "wiec ograniczeniem - caly budzet bledu idzie na geometrie i procedure.", 8.6)''',
    "4.4 szum")

rep('''     [["1 kOhm (nominal)", "ponizej 1 pF", "nie jest krytyczne - pasmo ogranicza wzmacniacz"''',
'''     [["4,7 kOhm (nominal)", "40 pF"], [["4,7 kOhm (nominal)", "40 pF", "pasmo 852 kHz - zapas 6600x"''',
    "Cf tabela klucz")

rep('''     [["Ch4 przy 700 mA", "0,12", "tylko zasilanie"],''',
'''     [["Ch4 przy 300 mA", "0,05", "tylko zasilanie"],''',
    "Ch4 prad w tabeli")

open(src,"w",encoding="utf-8").write(s)
print("--- %d ---"%n)
