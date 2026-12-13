# -*- coding: utf-8 -*-
import sys
src = "make_pdf.py"
s = open(src, encoding="utf-8").read()
n = 0

def rep(old, new, tag):
    global s, n
    if s.count(old) != 1:
        print("!!! %s : wystapien = %d" % (tag, s.count(old)))
        sys.exit(1)
    s = s.replace(old, new)
    n += 1
    print("OK: %s" % tag)

# ---- 1. BPW34: soczewka niepotrzebna
rep('"maly chip = waski kat widzenia, potrzebna soczewka"',
    '"maly chip, ale soczewka NIE pomaga - patrz rozdz. 10 i 12"',
    "BPW34 area")

rep('"bez soczewki widzi tylko ~3 mm plamki z 40 mm"',
    '"kat +-65 st. - z 12 mm widzi fi 56 mm, czyli cala plamke fi 30 mm"',
    "BPW34 kat")

# ---- 2. rozdz. 10: zamiana rozdzialu o soczewce na wniosek z Monte Carlo
old10 = '''# ------------------------------------------------------------------ 10. soczewka
h1("10. Soczewka: akrylowa fi 25 mm, f = +42 mm (AstroMedia)")
table([
    ["Parametr", "Wartosc", "Uwaga"],
    ["Material", "PMMA (szklo akrylowe)", "transmisja 92 % w widzialnym"],
    ["Srednica", "25 mm", "miesci sie w tubie fi 26 mm"],
    ["Ogniskowa", "+42 mm", "plasko-wypukla"],
    ["Transmisja przy 890-1050 nm", "88 - 92 % (PMMA ma okno 400-1600 nm)", "strata ~8 % - jednakowa dla wszystkich kanali, wiec sie skraca"],
    ["Czyszczenie", "woda letnia + mydlo, miekkа szmatka", "NIGDY izopropanol - mętnieje"],
    ["Rysy", "PMMA rysuje sie od kurzu", "dmuchac przed przetarciem, nie przecierac na sucho"],
], [52, 60, 74], size=8.0)
'''
new10 = '''# ------------------------------------------------------------------ 10. soczewka - USUNIETA
h1("10. Soczewka - SPRAWDZONA RAY TRACINGIEM I ODRZUCONA")
p("Poprzednia wersja karty miala soczewke akrylowa fi 25 mm, f = +42 mm (AstroMedia) "
  "jako element zbierajacy swiatlo, z szacunkiem sprawnosci 5%. Ten szacunek byl "
  "zgadywany. Zostal sprawdzony ray tracingiem Monte Carlo (400 000 promieni, "
  "dokumentacja/mc_optyka.py) i okazal sie 9x zawyzony, a sama soczewka - szkodliwa.", 8.5)
table([
    ["Wariant", "Zbior [% polkuli]", "Wzgledem samego BPW34"],
    ["samo BPW34, 12 mm nad ziarnem", "0,553", "1,00 (odniesienie)"],
    ["+ soczewka f = +42, 10 mm nad ziarnem", "0,477", "0,86"],
    ["+ soczewka f = +25, przy szybie", "0,513", "0,93"],
    ["+ stozek skupiajacy fi 20 -> fi 3,2", "0,689", "1,24"],
    ["+ light guide 8 x 8 x 4 mm", "0,607", "1,10"],
], [74, 46, 52], size=8.0)
p("Dlaczego soczewka nie dziala: plamka na ziarnie ma fi 30 mm, a detektor 2,65 mm. "
  "Zeby soczewka pomogla, musialaby zobrazowac plamke w skali 1:11 - czyli lezec "
  "42 mm od ziarna (swoja ogniskowa) i miec srednice wieksza od plamki. Nasza lezy "
  "10 mm od ziarna, praktycznie na nim, wiec kazdy punkt plamki rozlewa sie po "
  "calej powierzchni soczewki, a detektor 2 mm za nia lapie waski wycinek. To jest "
  "podstawowa zasada etendue: soczewka nie zwieksza strumienia, jesli nie zbiera "
  "wiekszego kata.", 8.5)
box("DECYZJA: soczewka wypada z projektu i z listy zakupowej (-7,99 zl soczewka, "
    "-12,48 zl oprawka). BPW34 montujemy bezposrednio nad oknem, 12 mm nad ziarnem, "
    "na osi. Zysk uboczny: cztery kanaly leca pod 45 stopniami i soczewka na osi i tak "
    "zbierala je niesymetrycznie.")
'''
rep(old10, new10, "rozdz.10 soczewka")

# ---- 3. budzet optyczny: krok 2 i 3
old_k2 = '''table([
    ["Pozycja", "Wartosc", "Skad"],
    ["Refleksja ziarna R (975 nm, 16% m.c.)", "0,711", "model Kubelka-Munk"],
    ["Sprawnosc zbioru przez soczewke fi25", "5%", "geometria + transmisja"],
    ["Transmisja okna (2 x szklo 1 mm)", "92%", "4% na powierzchnie"],
    ["Czulosc BPW34 przy 975 nm", "0,52 A/W", "0,65 A/W x Srel 0,80"],
    ["FOTOPRAD Ch3", "1,0 mA", "iloczyn powyzszych"],
], [78, 34, 74], size=8.0)
p("Sprawnosc 5% wynika z geometrii: soczewka fi 25 mm w odleglosci ok. 35 mm od plamki zbiera kat brylowy "
  "ok. 0,15 sr, czyli 2,4% polkuli. Razy transmisja soczewki 0,90 i okna 0,92 daje ok. 2%. Przyjeto 5% "
  "jako wartosc optymistyczna - i tak wystarcza z ogromnym zapasem.", 8.5)
'''
new_k2 = '''table([
    ["Pozycja", "Wartosc", "Skad"],
    ["Refleksja ziarna R (975 nm, 16% m.c.)", "0,711", "model Kubelka-Munk"],
    ["Sprawnosc zbioru (samo BPW34, 12 mm)", "0,553%", "Monte Carlo, 400 000 promieni"],
    ["  w tym transmisja okna", "0,92", "juz zawarte w liczbie powyzej"],
    ["Czulosc BPW34 przy 975 nm", "0,52 A/W", "0,65 A/W x Srel 0,80"],
    ["FOTOPRAD Ch3 (moc 24,3 mW)", "47 uA", "iloczyn powyzszych"],
    ["FOTOPRAD Ch3 (moc 10,9 mW, najgorszy egz.)", "21 uA", "skrajny przypadek z noty"],
], [80, 32, 74], size=8.0)
p("Poprzednia wersja tego kroku miala 5% i fotoprad 1,0 mA. To bylo 21x za duzo: "
  "5% bylo zgadywane, a poza tym nie uwzglednialo, ze soczewka w tej geometrii "
  "nic nie daje. Wartosc 0,553% jest policzona, nie oszacowana, i jest zgodna "
  "z kontrola analityczna dla malej plamki (A_det / 2*pi*d^2).", 8.5)
'''
rep(old_k2, new_k2, "budzet krok 2")

old_k3 = '''table([
    ["Kanal", "Fotoprad (szacunek)", "Rf dla 1,0 V", "Uwaga"],
    ["Ch1 890 nm", "0,9 mA", "1,1 kOhm", "referencja rozpraszania"],
    ["Ch2 940 nm", "0,8 mA", "1,3 kOhm", "pomocniczy"],
    ["Ch3 975 nm", "1,0 mA", "1,0 kOhm", "kanal pomiarowy"],
    ["Ch4 1040 nm", "0,5 mA", "2,0 kOhm", "korekcja dryfu mocy"],
], [30, 44, 40, 72], size=8.0)
p("ZALECENIE: Rf = 1 kOhm nominalnie, plus zworka wyboru 100 Ohm / 10 kOhm. Trzy rezystory kosztuja mniej "
  "niz 1 zl i chronia przed sytuacja, w ktorej trzeba zamawiac plytke drugi raz. Kondensator kompensacyjny "
  "Cf = 2,2 pF rownolegle do Rf - obowiazdkowy.", 8.5)
'''
if s.count(old_k3) != 1:
    old_k3 = old_k3.replace("obowiazdkowy", "obowiazkowy")
new_k3 = '''table([
    ["Kanal", "Moc na ziarnie", "Fotoprad", "Rf dla 1,0 V", "Rf = 4,7 kOhm daje"],
    ["Ch1 890 nm", "50 mW", "159 uA", "6,3 kOhm", "0,75 V"],
    ["Ch2 940 nm", "40 mW", "108 uA", "9,2 kOhm", "0,51 V"],
    ["Ch3 975 nm", "23 mW", "47 uA", "21,3 kOhm", "0,22 V"],
    ["Ch4 1040 nm", "55 mW (przy 300 mA)", "78 uA", "12,8 kOhm", "0,37 V"],
], [28, 34, 30, 34, 40], size=8.0)
p("NOMINAL: Rf = 4,7 kOhm dla wszystkich czterech kanalow (jedna wartosc, mniej bledow "
  "montazu). Wtedy Ch3 daje 0,22 V, Ch1 0,75 V - oba mieszcza sie w zakresie PGA "
  "+-1,024 V bez przełączania. Zworka daje dodatkowo 1 kOhm (dla slabej diody laserowej: "
  "47 uA -> 47 mV, za malo) i 10 kOhm (Ch3 -> 0,47 V, Ch1 -> 1,6 V - przekracza zakres, "
  "wiec tylko dla Ch3). Kondensator kompensacyjny: przy Rf = 4,7 kOhm i C_in = 70 pF "
  "wymagane Cf,min = 40 pF (wzór z rozdz. 2), a nie 2,2 pF. Dlatego miejsca: 0 pF / "
  "10 pF / 22 pF / 47 pF, wybor zworka. Przy Rf = 1 kOhm wystarczy 0 pF.", 8.5)
'''
rep(old_k3, new_k3, "budzet krok 3")

open(src, "w", encoding="utf-8").write(s)
print("--- podmieniono %d blokow ---" % n)
