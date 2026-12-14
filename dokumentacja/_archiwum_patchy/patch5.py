# -*- coding: utf-8 -*-
import sys
src = "make_obudowa.py"
s = open(src, encoding="utf-8").read()
n=0
def rep(old,new,tag):
    global s,n
    if s.count(old)!=1:
        print("!!! %s : %d"%(tag,s.count(old))); sys.exit(1)
    s=s.replace(old,new); n+=1; print("OK: %s"%tag)

rep('"(4 diody + soczewka + BPW34 na jednej plytce) i dolna komora z kubkiem probki. "',
    '"(4 diody + BPW34 na jednej plytce) i dolna komora z kubkiem probki. "', "opis 160")

rep('"3. Uklad optyczny - 4 kanaly pod 45 stopni, przegrody, soczewka",',
    '"3. Uklad optyczny - 4 kanaly pod 45 stopni, przegrody, BPW34 bez soczewki",', "spis 176")

rep('"soczewka -> BPW34. Uwaga: w rzeczywistosci diody sa na gornej plytce, a swiatlo leci w dol.")',
    '"BPW34 (bez soczewki). Uwaga: w rzeczywistosci diody sa na gornej plytce, a swiatlo leci w dol.")',
    "rys opis 204")

rep('"przegrody. Na srodku okno, nad nim soczewka i BPW34.")',
    '"przegrody. Na srodku okno, nad nim BPW34 na wsporniku.")', "rys opis 208")

rep('"odbicie lustrzane (to od powierzchni ziarna) leci wtedy w bok, a do soczewki trafia tylko swiatlo, "',
    '"odbicie lustrzane (to od powierzchni ziarna) leci wtedy w bok, a do detektora trafia tylko swiatlo, "',
    "opis 269")

rep('''    ["Odleglosc okno - soczewka", "10 mm", "soczewka f=42 nie musi ogniskowac, zbiera kat"],
    ["Odleglosc soczewka - BPW34", "2 mm", "BPW34 tuz nad soczewka"],''',
'''    ["Odleglosc okno - BPW34", "10 mm", "BPW34 na wsporniku, bez soczewki (rozdz. 12 karty)"],
    ["Pole widzenia BPW34 z 10 mm", "fi 43 mm", "kat +-65 st. - obejmuje cala plamke fi 30 mm"],''',
    "tabela odleglosci")

rep('"Wsuń soczewke fi 25 w gniazdo nad oknem, BPW34 na nia (noga dluzsza = anoda).",',
    '"Wsuń BPW34 w gniazdo nad oknem (noga dluzsza = anoda), 10 mm nad szyba - bez soczewki.",',
    "instrukcja montazu")

rep('["Okno czyszczone IPA", "soczewka mętnieje", "woda + mydlo"],',
    '["PTFE czyszczony IPA", "PTFE matowieje i zmienia odbicie", "woda + mydlo, miecki pedzel"],',
    "tabela czyszczenia")

rep('''     "SOCZEWKA: fi 25 mm, f = +42, 10 mm nad oknem\\n"
     "BPW34: 2 mm nad soczewka, na osi okna\\n"''',
'''     "BPW34: 10 mm nad szyba, na osi okna, BEZ soczewki\\n"
     "       (soczewka odrzucona po ray tracingu - rozdz. 12 karty)\\n"''',
    "podsumowanie 526")

rep('["13", "Plytka optyki", "gniazdo lasera TO-18", "fi 5,7 mm", "1"],',
    '["13", "Plytka optyki", "gniazdo lasera TO-18", "fi 5,7 mm", "1"],\n'
    '    ["13a", "Plytka optyki", "gniazdo BPW34 (bez soczewki)", "2,6 x 2,6 mm", "1"],',
    "tabela otworow")

open(src,"w",encoding="utf-8").write(s)
print("--- %d ---"%n)
