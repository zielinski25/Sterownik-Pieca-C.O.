# -*- coding: utf-8 -*-
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stale_projektu as S   # JEDNO ZRODLO LICZB
Generator: rozdzial 11 dokumentu 02_AUDYT - TRZECIA TURA WERYFIKACJI.

Wstawiany na koniec make_audyt.py:
    exec(open("dokumentacja/rozdz11.py").read())

Wszystkie liczby w tym rozdziale pochodza z:
  - noty LCU982561A Ver.02 (pobranej ponownie w calosci 2026-12-07)
  - noty Vishay 81521 (BPW34), Vishay 81011 (TSAL6400), 81303 (TSHF5410)
  - TI SNOS674 (LMC6482), TI SBAS444 (ADS1115)
  - noty Vishay 28729 (PR01/PR02/PR03)
  - symulacji: dokumentacja/mc_optyka.py (wzor zamkniety + MC, mc_plamka.py)
"""

H1("11. Trzecia tura weryfikacji - 4 rzeczy, ktore sie nie zgadzaly")

p("Ta tura nie opierala sie na przeczytaniu tego, co juz napisalem. Kazdy punkt ponizej "
  "zostal sprawdzony w nocie producenta albo policzony od zera nowym narzedziem "
  "(ray tracing Monte Carlo, plik mc_optyka.py). Cztery rzeczy byly bledne.", 8.6)

# --------------------------------------------------------------------- 11.1
H2("11.1 Oficjalna nota LCU982561A - to, co wczesniej bylo przepisane z TME")

p("Nota Laser Components Ver.02 zostala pobrana w calosci i przepisana. Roznica wobec "
  "tego, co bylo wczesniej: liczba parametrow jest wieksza, a czesc wartosci trzeba "
  "inaczej interpretowac. Wszystko ponizej jest z noty, nie z katalogu sklepu.", 8.6)

tab(["Parametr", "Symbol", "Warunek", "Min.", "Typ.", "Max."],
    [["Prad progowy", "Ith", "Po = 25 mW", "-", "12 mA", "20 mA"],
     ["Prad pracy", "Iop", "Po = 25 mW", "-", "44 mA", "55 mA"],
     ["Napiecie pracy", "Vop", "Po = 10 mW", "-", "1,5 V", "2,0 V"],
     ["Sprawnosc zbocza", "eta", "Po = 6,25-18,75 mW", "0,5", "0,8", "-"],
     ["Prad monitor PD", "Im", "Po = 25 mW", "-", "0,10 mA", "0,20 mA"],
     ["Rozbieznosc rownolegla", "theta//", "FWHM", "8 st.", "13 st.", "18 st."],
     ["Rozbieznosc prostopadla", "theta _|_", "FWHM", "30 st.", "35 st.", "40 st."],
     ["Dlugosc fali", "lambda", "Po = 25 mW", "965 nm", "975 nm", "990 nm"],
     ["Moc optyczna (abs. max)", "Po", "Tc = 25 C", "-", "-", "25 mW"],
     ["Napiecie wsteczne (abs. max)", "Vr", "-", "-", "-", "2 V"],
     ["Temperatura obudowy", "Top", "-", "-10 C", "-", "+60 C"]],
    [40, 20, 34, 24, 24, 24], size=7.2, highlight=[8])

box("CO TO ZMIENIA W PROJEKCIE - trzy rzeczy:\n\n"
    "1. MOC 25 mW TO WARTOSC GRANICZNA, nie 'typowa'. Nota podaje ja jako Absolute "
    "Maximum Rating. Punkt pracy trzeba trzymac PONIZEJ, i tak jest (24,3 mW).\n\n"
    "2. NAPIECIE WSTECZNE MAX 2 V. Pojedyncza dioda zwykle nie widzi napiecia "
    "wstecznego, ale przy indukcyjnosci kabla do lasera (kilkadziesiat cm) wylaczenie "
    "pradu 42 mA moze dac przepiecie. Dlatego dioda BAT42 rownolegle do wyjscia "
    "LM317 (katoda do IN) NIE jest opcjonalna - chroni tez laser.\n\n"
    "3. PRAWDZIWY ROZRZUT MOCY. Nota daje zarowno Ith (12-20 mA), jak i eta "
    "(0,5-0,8 mW/mA). Policzone nizej: dla tego samego pradu 41,7 mA moc moze "
    "wyniesc od 10,9 do 23,8 mW - czyli od 44% do 95% mocy nominalnej.", "warn")

H2("11.1a Rozrzut mocy wynikajacy z noty - najwazniejsza liczba w tym rozdziale")

p("Wczesniej liczylem moc jako 0,82 mW/mA x (I - 12 mA), biorac wartosci TYPOWE. "
  "Ale nota podaje ZAKRESY i trzeba policzyc skrajne przypadki:", 8.6)

tab(["Przypadek", "Ith", "eta", "I = 41,7 mA", "Moc", "% mocy nominalnej"],
    [["najgorszy (slaba dioda)", "20 mA", "0,50 mW/mA", "21,7 mA x 0,50", "10,9 mW", "44%"],
     ["typowy", "12 mA", "0,82 mW/mA", "29,7 mA x 0,82", "24,3 mW", "97%"],
     ["najlepszy", "12 mA", "0,80 mW/mA", "29,7 mA x 0,80", "23,8 mW", "95%"],
     ["przypadek graniczny", "20 mA", "0,80 mW/mA", "21,7 mA x 0,80", "17,4 mW", "69%"]],
    [46, 20, 26, 40, 24, 32], size=7.2)

box("WNIOSEK PRAKTYCZNY: moc lasera w tym egzemplarzu moze byc 2x mniejsza od "
    "nominalnej i NIE MOZNA tego poprawic pradem, bo przy 55 mA (Iop max) i Ith 20 mA "
    "moc wynosi (55-20) x 0,5 = 17,5 mW - czyli nawet na gornej granicy pradu "
    "slaba dioda nie osiagnie 25 mW.\n\n"
    "DLATEGO: (a) NIE podnosic pradu powyzej 44 mA 'na zapas'; (b) ZMIERZYC moc "
    "monitorem PD przy pierwszym uruchomieniu i zapisac wynik w kalibracji; "
    "(c) przy doborze Rf kierowac sie POMIAREM, nie tabela. Monitor PD jest w "
    "obudowie i kosztuje 0 zl - to jedyny sensowny sposob.\n\n"
    "Dobra wiadomosc: fotoprad " + S.I("Ch3") + " (moc typowa, sprawnosc zbioru " + S.sprawnosc("Ch3")[:-2] + "% dla "
    "plamki fi 16,8 mm i drogi 12,25 mm - wer. 4) spada do 31 uA w najgorszym "
    "przypadku. Na wspolnym Rf = 4,7 kOhm to 325 mV i 146 mV - oba poziomy "
    "mieszcza sie w zakresie PGA +-0,512 V bez przelaczania, a 146 mV to "
    "18 700 ziaren przetwornika. "
    "Zapas jest, tylko trzeba o nim wiedziec.", "info")

# --------------------------------------------------------------------- 11.2
H2("11.2 Napiecie na laserze - nota podaje Vop przy 10 mW, nie przy 25 mW")

p("To jest typowy blad przy przepisywaniu not: Vop = 1,5 V (typ.) / 2,0 V (max) jest "
  "podane dla Po = 10 mW. Przy pelnej mocy napiecie jest wyzsze. Nota ma tabele "
  "'Forward Voltage vs Forward Current' - odczyt dla 45 mA i 25 C to 1,52 V, a dla "
  "60 C (gorna granica pracy) 1,45 V.", 8.6)

tab(["Warunek", "Napiecie na laserze", "Napiecie na R (30 Ohm)", "Razem"],
    [["25 C, 42 mA", "1,52 V", "1,25 V", "2,77 V"],
     ["60 C, 42 mA", "1,47 V", "1,25 V", "2,72 V"],
     ["25 C, 42 mA, Vref = 1,30 V", "1,52 V", "1,30 V", "2,82 V"]],
    [50, 40, 42, 30], size=7.4)

p("Znaczenie dla ukladu: LM317 potrzebuje Vin - Vout >= 2,5 V. Nawet w najgorszym "
  "przypadku potrzeba 2,82 + 2,5 = 5,32 V. Szyna 5 V NIE WYSTARCZY (bylo to juz "
  "napisane, teraz jest policzone na konkretnych liczbach z noty). Zasilanie z 12 V "
  "daje 9,18 V zapasu - 3,7x wiecej niz minimum.", 8.6)

# --------------------------------------------------------------------- 11.3
H2("11.3 'Sprawnosc zbioru 5%' - sprawdzone ray tracingiem, i jest ZLE")

p("W rozdziale 12 karty bylo napisane: 'soczewka fi 25 mm w odleglosci ok. 35 mm "
  "zbiera kat brylowy ok. 0,15 sr, czyli 2,4% polkuli; przyjeto 5% jako wartosc "
  "optymistyczna'. To bylo zgadywanie. Napisalem ray tracing Monte Carlo "
  "(dokumentacja/mc_optyka.py, 400 000 promieni, rozklad Lamberta, okno fi 50 mm "
  "o transmisji 92%) i policzylem wszystkie warianty.", 8.6)

tab(["Wariant optyki", "Zbior [% polkuli]", "Wzgledem golego BPW34"],
    [["A. samo BPW34, 12 mm nad ziarnem", "0,553", "1,00 (odniesienie)"],
     ["B. soczewka f = +42, BPW34 2 mm za nia", "0,477", "0,86"],
     ["C. soczewka f = +25, przy szybie", "0,513", "0,93"],
     ["D. wneka fi 14 x 6, sciana czarna", "0,131", "0,24"],
     ["E. wneka fi 14 x 6, cala biala", "0,151", "0,27"],
     ["F. wneka fi 18 x 10, otwor fi 8", "0,058", "0,11"],
     ["G. stozek skupiajacy fi 20 -> fi 3,2, h 14", "0,689", "1,24"],
     ["H. prostokatny light guide 8 x 8 x 4 mm", "0,607", "1,10"]],
    [76, 40, 46], size=7.4, highlight=[0, 1, 2])

img("dokumentacja/_mc_wykres.png", 150,
    "Rys. 11.1. Sprawnosc zbioru swiatla dla wariantow optyki (Monte Carlo). "
    "Wartosc 1,0 = samo BPW34.")

box("DLACZEGO SOCZEWKA NIE DZIALA - i dlaczego to nie jest blad modelu:\n\n"
    "Plamka na ziarnie ma fi 9,7-41,6 mm (zaleznie od kanalu, wer. 4), a detektor "
    "2,65 mm. Zeby soczewka pomogla, musialaby zobrazowac plamke w skali 1:4 do "
    "1:16. Taka soczewka musi byc w odleglosci ogniskowej od ziarna i miec "
    "srednice wieksza od plamki. Nasza lezy 10 mm od ziarna, czyli PRAWIE NA "
    "ZIARNIE - kazdy punkt plamki rozlewa sie wtedy po calej powierzchni soczewki, "
    "a detektor 2 mm za nia lapie tylko waske wycinka. To jest podstawowa zasada etendue: nie da sie zwiekszyc "
    "strumienia soczewka, ktora nie zbiera wiekszego kata.\n\n"
    "Wniosek: soczewka w tym ukladzie jest SZKODLIWA (0,86x) i wypada z listy "
    "zakupowej. Zostaje samo BPW34.", "bad")

p("Poprzednia wartosc 5% byla 10x ZAWYZONA. Poprawna wartosc dla samego BPW34 to "
  "1,106% polkuli dla plamki Ch3 (0,553% to wartosc historyczna dla plamki fi 30 mm, "
  "ktorej zaden kanal nie ma - wer. 4). Wszystkie liczby w rozdziale 12 karty zostaly "
  "przeliczone: fotoprad Ch3 to " + S.I("Ch3") + " na wspolnym Rf 4,7 kOhm, a zakres PGA "
  "dobiera firmware. To nadal komfortowo miesci sie w zakresie ADS1115.", 8.6)

H2("11.3a Co w zamian - i dlaczego NIC nie trzeba kupowac")

p("Z wariantow powyzej wynika, ze jedyne sensowne ulepszenie to stozek skupiajacy "
  "(1,24x) albo light guide (1,10x). Oba wymagaja toczenia albo druku 3D i oba "
  "daja zysk rzedu 10-25% - czyli nieistotny przy 13x zapasie sygnalu.", 8.6)

box("DECYZJA: rezygnujemy z soczewki calkowicie. BPW34 montujemy bezposrednio nad "
    "oknem, 12 mm nad ziarnem, na osi. Zysk: -7,99 zl (soczewka), -12,48 zl "
    "(oprawka), mniej czyszczenia, brak znieksztalcenia dla 4 kanalow, ktore i tak "
    "leca pod 36 stopniami (soczewka na osi i tak nie zbiera ich symetrycznie).\n\n"
    "Druga pozycja do usuniecia z BOM: 'pierscien dociskowy PTFE pod soczewke' "
    "- nadal potrzebny, ale bez gniazda soczewki. Zostaje PTFE 1 mm jako rozpraszacz.", "good")

# --------------------------------------------------------------------- 11.4
H2("11.4 Klucz LED Ch1/Ch2 - BC337 nie przeniesie 100 mA z 12 V")

p("W karcie byl BC337-40 jako klucz dwoch diod LED po 100 mA. Sprawdzilem to "
  "rachunkiem, nie na oko. Trzy rzeczy sie nie zgadzaly:", 8.6)

tab(["Problem", "Policzone", "Wniosek"],
    [["Prad bazy z 5 V przez 1 kOhm", "(5-0,75)/1000 = 4,2 mA", "OK (potrzeba 2 mA)"],
     ["Prad bazy z 3,3 V przez 1 kOhm", "(3,3-0,75)/1000 = 2,5 mA", "OK (granica)"],
     ["Moc w kluczu przy 12 V i Rc 36 Ohm", "VCE 7,0 V x 0,1 A = 0,70 W", "ZA DUZO (Ptot 0,625 W)"],
     ["To samo, ale Rc 60 Ohm", "VCE 4,6 V x 0,1 A = 0,46 W", "OK, ale 0,46 W ciagle duzo"],
     ["To samo, ale Rc 82 Ohm", "VCE 2,4 V x 0,1 A = 0,24 W", "OK"]],
    [62, 58, 44], size=7.4, highlight=[2])

box("ROZWIAZANIE - dwie zmiany, obie bezkosztowe:\n\n"
    "1. LED Ch1/Ch2 zasilane z SZYNY 5 V, nie z 12 V. Wtedy VCE = 5 - 1,4 - 3,6 "
    "= 0,0 V, czyli klucz pracuje w nasyceniu i nie wydziela prawie nic. Rezystor "
    "szeregowo 36 Ohm / min. 0,5 W (1 x PR01-36R - pozycja jest w BOM).\n\n"
    "POPRAWKA (audyt zewnetrzny, punkt 4 - potwierdzony): poprzednia wersja "
    "tego zdania mowila '4 x 10 Ohm rownolegle = 36 Ohm'. To jest BLAD "
    "ARYTMETYCZNY: 4 x 10 Ohm rownolegle to 2,5 Ohm, a szeregowo 40 Ohm. "
    "Zadna z tych wartosci nie daje 36 Ohm i zadna nie daje 100 mA. Przy "
    "2,5 Ohm prad wynioslby 1,44 A, czyli 14x za duzo - dioda i klucz "
    "spalone przy pierwszym wlaczeniu. Wlasciwa czesc to JEDEN rezystor "
    "36 Ohm / 1 W (PR01-36R, 0,36 W pracy), tak jak jest w BOM.\n\n"
    "2. Praca IMPULSOWA, ktora i tak jest w projekcie: tp = 10 ms, wypelnienie 1%. "
    "Moc srednia w kluczu spada 100x. To dodatkowy zapas, nie warunek.\n\n"
    "Rezystor bazy: 1 kOhm jest OK dla 5 V, ale dla ESP32 (3,3 V) lepiej 270 Ohm "
    "- wtedy IB = 9,4 mA, a to daje twarde nasycenie i nie obciaza portu ponad "
    "norme (ESP32 daje 40 mA na pin, ale 9 mA to komfort).", "info")

p("Ch4 (dioda 3 W, 700 mA) zostaje na MOSFET IRLZ44N - sprawdzone: przy Rds 0,028 "
  "Ohm i 0,7 A wydziela 14 mW, czyli nie wymaga radiatora. Ale rezystor szeregowy "
  "tez musi byc na 12 V: (12 - 1,7)/0,7 = 14,7 Ohm, 7,2 W. To duzo. Lepiej "
  "zasilic Ch4 z 5 V: (5 - 1,7)/0,7 = 4,7 Ohm, 2,3 W - albo jeszcze lepiej "
  "ograniczyc prad do 300 mA (i tak nie brakuje fotonow): (5 - 1,7)/0,3 = 11 Ohm, "
  "1,0 W. Przy 300 mA moc optyczna to ok. 55 mW - nadal 5x wiecej niz kanal Ch1.", 8.6)

tab(["Ch4 - wariant napedu", "R szeregowy", "Moc w R", "Moc optyczna (szac.)", "Ocena"],
    [["12 V, 700 mA", "14,7 Ohm", "7,2 W", "130 mW", "zly - 7 W ciepla"],
     ["5 V, 700 mA", "4,7 Ohm", "2,3 W", "130 mW", "przecietny"],
     ["5 V, 300 mA", "11 Ohm", "1,0 W", "55 mW", "DOBRY - 10x zapas"],
     ["3,3 V, 300 mA", "5,1 Ohm", "0,5 W", "55 mW", "najlepszy termicznie"]],
    [40, 26, 22, 32, 54], size=7.2, highlight=[2, 3])

box("ZMIANA DECYZJI: Ch4 zasilany z 5 V przy 300 mA, rezystor 11 Ohm / 2 W. "
    "Powod: 7,2 W w rezystorze to wiecej ciepla niz cala reszta ukladu razem "
    "(1,65 W) i wymagaloby rezystora 10 W ceramicznego. Przy 300 mA mamy 55 mW "
    "optycznie, czyli fotoprad ok. 0,2 mA - 5x wiecej niz potrzeba. "
    "Rezystor: 2 x PR02-22R w rownolegle = 11 Ohm, albo 1 x PR03-10R + 1 Ohm. "
    "Do sprawdzenia w TME przed zamowieniem.", "warn")

# --------------------------------------------------------------------- 11.5
H2("11.5 Czego jeszcze NIE wiem - jawnie, zeby nie wyszlo po fakcie")

tab(["Niepewna liczba", "Wartosc przyjeta", "Jak sprawdzic, kiedy"],
    [["Wspolczynnik rozpraszania S pszenicy", "2,0 /cm", "kalibracja na 20-30 probkach"],
     ["Sprawnosc zbioru swiatla", "0,238-1,106% (MC, per kanal)",
      "pomiar fotopradu przy pierwszym uruchomieniu"],
     ["Moc rzeczywista lasera", "10,9-24,3 mW (nota)", "monitor PD + 10 kOhm, multimetr"],
     ["Wplyw ksztaltu ziarna (nie kuli)", "pominiety", "porownanie kubka pelnego i polowicznego"],
     ["Stabilnosc zrodel w czasie 1 h", "nieznana", "10 pomiarow wzorca PTFE pod rzad"],
     ["Temperatura ziarna vs otoczenia", "0,1 pkt/K", "termometr w kubku, 3 temperatury"]],
    [66, 42, 66], size=7.4)

box("ZASADA, ktora przyjmuje od tej tury: kazda liczba w dokumentacji ma zrodlo - "
    "albo note producenta (z numerem dokumentu), albo obliczenie (z nazwa skryptu), "
    "albo jest jawnie oznaczona jako NIEWIADOMA z data sprawdzenia. Nie ma czwartej "
    "kategorii.", "good")

# --------------------------------------------------------------------- 11.6
H2("11.6 Grubosc warstwy: dwie sprzeczne liczby - ktora jest prawdziwa")

p("W karcie bylo 'warstwa >= 40 mm = optycznie nieskonczona'. W rozdziale 9 audytu "
  "bylo '-2,97 pkt przy 20 mm'. A literatura mowi, ze NIR w proszku wnika 1-3 mm, "
  "a 'nieskonczona grubosc' to 3-10 mm. Trzy liczby, ktore nie moga byc prawdziwe "
  "naraz. Sprawdzilem to od podstaw.", 8.6)

p("Klucz: model Kubelka-Munk ma DWIE niezalezne skale. Ksztalt widma (R_inf) zalezy "
  "TYLKO od stosunku K/S. Skale bezwzgledna - czyli jak gruba warstwa jest 'nieskonczona' "
  "- ustala wspolczynnik rozpraszania S, ktory w moim modelu byl PRZYJETY, nie zmierzony. "
  "Dlatego liczba '45 mm' nie byla wynikiem pomiaru, tylko konsekwencja zalozenia S = 2,0/cm.", 8.6)

tab(["Zrodlo", "Glebokosc wnikania", "Grubosc dla 0,3 pkt bledu", "Uwaga"],
    [["Literatura: maka pszenna", "1,80 mm", "3,5 mm", "Laborde 2020, JNIRS 28:25"],
     ["Literatura: proszek NIR", "1-3 mm", "3-10 mm", "powyzej 10 mm = R_inf"],
     ["Literatura: tablet", "0,1-1 mm", "3 mm", "mocno sprasowane"],
     ["Moj model, S = 2,0 /cm", "14,4 mm", "36,4 mm", "S PRZYJETE, nie zmierzone"]],
    [56, 34, 40, 44], size=7.6)

box("ROZWIAZANIE KONFLIKTU: oba modele sa wewnetrznie spojne, bo daja to samo R_inf "
    "(0,639 przy 16% m.c.) - roznia sie tylko skala. Fizycznie: maka (ziarno zmielone, "
    "5-20 um) rozprasza bardzo mocno i wnika 1,8 mm; luźne ziarno (3-4 mm, 40% pustki "
    "powietrza miedzy ziarnami) rozprasza slabiej i wnika glebiej. Model z S = 2,0/cm "
    "opisuje LUZNE ZIARNO, literatura - MAKE.\n\n"
    "PRAKTYCZNY WNIOSEK: wymog to warstwa >= 3 x glebokosc wnikania. Najostrozniejszy "
    "model (S = 2,0) wymaga 36 mm; model literaturowy wymaga 3,5 mm. Kubek 50 mm "
    "spelnia oba z zapasem. Zdanie 'warstwa >= 40 mm' w karcie bylo wiec PRAWDA, ale "
    "z NIEWLASCIWEGO powodu - nie dlatego, ze tak wynika z fizyki ziarna, tylko "
    "dlatego, ze tak wyszlo z przyjetego S. Poprawiona wersja: '45-50 mm, czyli powyzej "
    "3 x glebokosc wnikania w kazdym ze stosowanych modeli'.", "good")

p("Czego to NIE zmienia: fotopradu. R_inf jest ten sam w obu modelach, wiec wartosci "
  "z rozdz. 9 dokumentu 03 (" + S.sprawnosc("Ch3")[:-2] + "%, " + S.I("Ch3") + " dla Ch3) zostaja. Zmienia sie tylko zdanie "
  "o grubosci warstwy - i to na mocniejsze.", 8.6)

# --------------------------------------------------------------------- 11.7
H2("11.7 Blad w mojej wlasnej kontroli analitycznej - znaleziony i poprawiony")

p("Do tej pory w rozdziale 4.2 bylo napisane, ze Monte Carlo (0,553%) zgadza sie "
  "z rachunkiem analitycznym A_det/(2 pi d^2) = 0,77%. Sprawdzilem ten wzor od "
  "podstaw, bo mial dziwna wlasnosc: dawal zgode 2% przypadkiem. Nie zgadza sie. "
  "UWAGA WER. 4: ponizsza kontrola dotyczy GEOMETRII HISTORYCZNEJ (plamka fi 30 mm). "
  "Dla realnych plamek z wer. 4 sprawa jest jeszcze prostsza - im mniejsza plamka, "
  "tym blizej detektora i tym mniej bledow krawedziowych, wiec wniosek sie tylko "
  "wzmacnia.", 8.6)

tab(["Liczba", "Wzor", "Wynik", "Ocena"],
    [["Stary wzor z dokumentu", "A / (2 pi d^2)", "0,776%", "BLAD - brakuje czynnika 2"],
     ["Poprawny, zrodlo punktowe w osi", "A / (pi d^2)", "1,552%", "zgodne z MC 1,525%"],
     ["Poprawny, plamka fi 30 mm", "calka po plamce", "0,606%", "zgodne z MC 0,601%"],
     ["MC bez okna", "-", "0,601%", "odniesienie"],
     ["MC z oknem fi 50 (T = 0,92)", "-", "0,553%", "geometria historyczna (fi 30 mm)"]],
    [56, 40, 26, 42], size=7.6, highlight=[1])

p("Skad wzor: dla emisji Lamberta dF/F = (cos theta / pi) x dOmega, a detektor "
  "widziany z odleglosci d ma dOmega = A cos theta / d^2. Iloczyn daje "
  "A cos^2 theta / (pi d^2), czyli w osi A / (pi d^2), a nie A / (2 pi d^2). "
  "Czynnik 2 bierze sie z pomylenia polkuli (2 pi sr) z calka po kacie brylowym "
  "wazona cosinusem (ktora daje pi sr).", 8.6)

box("CO TO ZMIENIA: NIC w decyzjach o optyce. Sprawnosc zbioru pochodzi z Monte Carlo, "
    "nie z tego wzoru - MC byl poprawny przez caly czas. Zmienia sie tylko zdanie "
    "o kontroli: poprawna kontrola daje 0,601% (bez okna) dla plamki fi 30 mm i zgadza "
    "sie z MC w 0,8%, a nie w 2%.\n\n"
    "UWAGA WER. 4: fotoprad i Rf zmienily sie z INNEGO powodu - plamka nie ma fi 30 mm. "
    "Aktualne wartosci to " + S.I("Ch3") + " dla Ch3 i wspolny Rf 4,7 kOhm (rozdz. 9-10 dok. 03). "
    "Odrzucenie soczewki zostaje bez zmian.\n\n"
    "DLACZEGO TO WAZNE: to jest trzeci blad w tym rozdziale znaleziony przez "
    "przeliczenie wlasnej pracy. Wzory przepisywane z pamieci sa najczestszym "
    "zrodlem 'byka', ktory potem kosztuje zamowienie plytki drugi raz.", "bad")

# --------------------------------------------------------------------- 11.8
H2("11.8 Blad elektryczny w opisie zrodla pradowego - laser by sie nie zapalil")

p("W karcie i w rozdziale 11a byl opis: '12 V -> LM317 IN, OUT -> laser -> "
  "R_nastawczy -> masa, ADJ do R'. Przeanalizowalem to zdanie jak schemat, "
  "a nie jak opis, i uklad nie moze dzialac.", 8.6)

tab(["Element", "Napiecie w ukladzie z karty", "Napiecie w ukladzie poprawnym"],
    [["Laser (Vf przy 41,7 mA)", "1,25 V - WYMUSZONE przez LM317", "1,52 V (wynika z diody)",
      ],
     ["Rezystor 30 Ohm", "1,52 V - przypadkowe", "1,25 V - WYMUSZONE przez LM317"],
     ["Prad", "prawie zero (1,25 V < Vf)", "41,7 mA"],
     ], [50, 64, 60], size=7.6, highlight=[0])

p("Dlaczego tak jest: LM317 utrzymuje ROZNICE 1,25 V miedzy OUT i ADJ. Jesli laser "
  "jest miedzy OUT i ADJ, to wlasnie na laserze panuje 1,25 V - a dioda laserowa "
  "przy 41,7 mA potrzebuje 1,52 V (nota LCU982561A). Dioda praktycznie nie przewodzi, "
  "prad jest rzedu mikroamperow, laser nie swieci. Rezystor jest wtedy w obwodzie ADJ, "
  "gdzie prad jest 1000x mniejszy - wiec nie on ustala pradu.", 8.6)
p("Uklad poprawny: LM317 OUT -> R (30 Ohm) -> laser (anoda) -> masa, a ADJ miedzy R "
  "i laser. LM317 trzyma 1,25 V na REZYSTORZE, wiec I = 41,7 mA niezaleznie od Vf "
  "diody (o to wlasnie chodzi w zrodle pradowym). V(OUT) = 1,25 + 1,52 = 2,77 V, "
  "wiec P_LM317 = (12 - 2,77) x 0,0417 = 0,38 W - bez zmian, radiator niepotrzebny. "
  "Zapas dropout 9,2 V >> 2,5 V.", 8.6)

box("TO JEST NAJGORSZY TYP 'BYKA', JAKI MOGE POPELNIC: uklad wyglada sensownie na "
    "papierze, przechodzi wszystkie rachunki mocowe i pradowe, a po zmontowaniu nie "
    "dziala - i wtedy kupuje sie elementy drugi raz albo szuka usterki w kodzie. "
    "Zlapane przez narysowanie schematu i policzenie napiec na KAZDYM elemencie, "
    "a nie tylko pradu. Od tej tury kazdy blok analogowy w dokumentacji ma miec "
    "tabelke napiec, nie tylko tabelke pradu.", "bad")
