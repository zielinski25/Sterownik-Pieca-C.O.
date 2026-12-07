# -*- coding: utf-8 -*-
import sys
src = "make_pdf.py"
s = open(src, encoding="utf-8").read()
n=0
def rep(old,new,tag):
    global s,n
    if s.count(old)!=1:
        print("!!! %s : %d"%(tag,s.count(old))); sys.exit(1)
    s=s.replace(old,new); n+=1; print("OK: %s"%tag)

rep('''p("Poprzednia wersja tego rozdzialu zawierala blad: zakladala fotoprad rzedu 1-4 nA i rezystor sprzezenia "
  "10-100 MOhm. Rzeczywisty fotoprad jest ok. 1000x wiekszy. Ponizsze rachunki zastepuja tamte. "
  "Model: Kubelka-Munk, szczegoly i skrypt w dokumencie 02_AUDYT_i_SYMULACJA.", 8.5)''',
'''p("Ten rozdzial byl juz poprawiany dwa razy i za kazdym razem zawieral blad. Wersja pierwsza: "
  "fotoprad 1-4 nA i Rf 10-100 MOhm (blad o 5 rzedow wielkosci). Wersja druga: sprawnosc zbioru "
  "5% (zawyzenie 9x, sprawdzone ray tracingiem - rozdz. 10). Wersja trzecia, ponizej, opiera sie "
  "na Monte Carlo i na pelnej nocie lasera. Model optyczny: Kubelka-Munk, szczegoly w dokumencie 02.", 8.5)''',
    "wstep rozdz 12")

rep('''    ["  w tym transmisja okna", "0,92", "juz zawarte w liczbie powyzej"],\n''',
    '''''', "usun wiersz okna")

rep('''p("Dlaczego NIE 10 ani 100 MOhm: przy 1 mA fotopradu dalyby 10 kV i 100 kV na wyjsciu. Wzmacniacz bylby "
  "zatkany, a uklad nie do skalibrowania. Rezystory 10 MOhm i 100 MOhm wypadaja z listy zakupowej.", 8.5)''',
'''p("Dlaczego NIE 10 ani 100 MOhm: najwiekszy fotoprad to 159 uA (Ch1). Na 10 MOhm daloby to 1590 V, "
  "na 100 MOhm 15,9 kV. Wzmacniacz bylby zatkany przy pierwszym pomiarze. Rezystory 10 MOhm i "
  "100 MOhm wypadaja z listy zakupowej - ta pozycja byla w BOM i jest bledna.", 8.5)''',
    "10/100 MOhm uzasadnienie")

open(src,"w",encoding="utf-8").write(s)
print("--- %d ---"%n)
