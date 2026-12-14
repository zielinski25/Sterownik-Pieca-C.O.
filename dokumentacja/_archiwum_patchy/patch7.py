# -*- coding: utf-8 -*-
import sys
src="make_audyt.py"; s=open(src,encoding="utf-8").read(); n=0
def rep(old,new,tag):
    global s,n
    if s.count(old)!=1: print("!!! %s : %d"%(tag,s.count(old))); sys.exit(1)
    s=s.replace(old,new); n+=1; print("OK: %s"%tag)

rep('''tab(["Rf", "Wymagane Cf (min.)", "Uwaga"],
    [["1 kOhm (nominal)", "ponizej 1 pF", "nie jest krytyczne - pasmo ogranicza wzmacniacz"],
     ["10 kOhm (zworka)", "27 pF", "potrzebny drugi kondensator, nie 2,2 pF"]],
    [40, 40, 84])
p("Rozwiazanie: dwa miejsca na plytce. Cf1 = 2,2 pF (C0G) na stale, Cf2 = 27 pF wlaczany zworka "
  "razem z Rf = 10 kOhm. Koszt ok. 0,30 zl, a chroni przed dzwonieniem ukladu po przelaczeniu "
  "zakresu - czyli kolejny przypadek 'zeby nie kupowac plytki drugi raz'.", 8.6)''',
'''tab(["Rf", "Wymagane Cf (min.)", "Pasmo f-3dB", "Uwaga"],
    [["1 kOhm (zworka)", "ponizej 1 pF", "1,8 MHz", "pasmo ogranicza wzmacniacz"],
     ["4,7 kOhm (NOMINAL)", "40 pF", "852 kHz", "zapas 6600x wobec 128 SPS"],
     ["10 kOhm (zworka)", "27 pF", "584 kHz", "tylko Ch3 - Ch1 przekracza zakres"],
     ["22 kOhm (opcja)", "18 pF", "394 kHz", "dla bardzo slabej diody"]],
    [40, 38, 34, 52])
p("Rozwiazanie: cztery pady Cf na plytce (C0G): 0 / 10 / 22 / 47 pF, wybor zworka razem z Rf. "
  "Koszt ok. 0,60 zl, a chroni przed dzwonieniem po kazdym przelaczeniu zakresu - czyli "
  "kolejny przypadek 'zeby nie kupowac plytki drugi raz'.", 8.6)''',
    "9.3 Cf tabela")

open(src,"w",encoding="utf-8").write(s)
print("--- %d ---"%n)
