# -*- coding: utf-8 -*-
import sys
src = "make_pdf.py"
s = open(src, encoding="utf-8").read()
n = 0
def rep(old, new, tag):
    global s, n
    if s.count(old) != 1:
        print("!!! %s : %d" % (tag, s.count(old))); sys.exit(1)
    s = s.replace(old, new); n += 1; print("OK: %s" % tag)

rep('"Rozdzial 9-11: materialy pasywne (PTFE, soczewka, szyba) - to one decyduja o powtarzalnosci.",',
    '"Rozdzial 9-10: materialy pasywne (PTFE, szyba) i soczewka - ta ostatnia ODRZUCONA po ray tracingu.",',
    "spis tresci 9-10")

# zrodla: soczewka juz nie jest kupowana, ale zrodlo zostaje jako zapis decyzji
rep('''    "LMC6482 (TI Rev.G): https://static.chipdip.ru/lib/660/DOC047660210.pdf",''',
    '''    "Monte Carlo optyki (wlasny skrypt): dokumentacja/mc_optyka.py (400 000 promieni)",
    "Etendue / zasada zachowania - Wolfram: https://scienceworld.wolfram.com/physics/Etendue.html",
    "LMC6482 (TI Rev.G): https://static.chipdip.ru/lib/660/DOC047660210.pdf",''',
    "zrodla MC")

open(src, "w", encoding="utf-8").write(s)
print("--- %d ---" % n)
