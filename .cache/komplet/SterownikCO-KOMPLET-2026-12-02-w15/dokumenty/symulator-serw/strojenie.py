#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strojenie nastaw dla 3.58.29 ("zakres roboczy serw": 100 % klapy = katMaxKlapy, 0 % syberka = katMinSyberka).

ServoSkalowany = dokładnie to, co ma robić servo() po zmianie:
  krok klapy   = procentNaKat(skokKlapy, 0, katMax)          (co najmniej 1°)
  krok syberka = procentNaKat(skokSyberka, 0, 90 - katMin)   (co najmniej 1°)
  klapa > katMax przy zamykaniu: pierwszy krok liczony od katMax; syberek < katMin przy otwieraniu: od katMin
  zamykanie: klapa do 0, potem syberek do katMin; otwieranie: syberek do 90, potem klapa do katMax
  ×mnożnik gdy |T - zadana| > odchył; decyzja co cykl pompy (21 min) z pomiaru przy impulsie.

Etap 1: siatka katMax × katMin × skokKlapy × skokSyberka (hist 2, odchył 4, ×2)
Etap 2: dla najlepszych – hist × odchył × mnożnik
Etap 3: odporność najlepszych na błąd modelu (inny kąt nasycenia klapy, moc ±40 %, tau 30, start z 60 °C)
Uruchomienie: python3 strojenie.py [--szybko]
"""
import sys, itertools, time
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from symulator import uruchom

def procent_na_kat(proc, lo, hi):          # jak map() w Arduino (obcięcie w dół)
    return lo + (hi - lo) * proc // 100

class ServoSkalowany:
    def __init__(self, zad=55, hist=2, skokK=10, skokS=10, odchyl=4, mnoznik=2,
                 k_max=45, s_min=45, k=180, s=90):
        self.zad, self.hist, self.odchyl, self.mn = zad, hist, odchyl, mnoznik
        self.k_max, self.s_min = k_max, s_min
        self.kK = max(1, procent_na_kat(skokK, 0, k_max))
        self.kS = max(1, procent_na_kat(skokS, 0, 90 - s_min))
        self.k, self.s, self.ruchy = k, s, 0
    def decyzja(self, T, dt_min):
        # semantyka 1:1 z servo() 3.58.29: klapa powyżej k_max liczy pierwszy krok od k_max ("baza"),
        # syberek poniżej s_min przy otwieraniu startuje od s_min; przy otwieraniu klapa >= k_max nie rusza.
        kK, kS = self.kK, self.kS
        if abs(T - self.zad) > self.odchyl: kK = min(kK * self.mn, self.k_max); kS = min(kS * self.mn, 90 - self.s_min)
        if T > self.zad + self.hist:
            if self.k > 0: self.k = max(min(self.k, self.k_max) - kK, 0); self.ruchy += 1
            elif self.s > self.s_min: self.s = max(self.s - kS, self.s_min); self.ruchy += 1
        elif T < self.zad - self.hist:
            if self.s < 90: self.s = min(max(self.s, self.s_min) + kS, 90); self.ruchy += 1
            elif self.k < self.k_max: self.k = min(self.k + kK, self.k_max); self.ruchy += 1

SKOK = {6 * 60: 0.30}
SCENARIUSZE = [dict(zakl=0.15, szum=0.3), dict(zakl=0.30, szum=0.7)]

def ocen(cfg, seeds=range(6), scen=SCENARIUSZE, model=None, T0=50.0, k0=180):
    rms, pas, mx, mn, ru = [], [], [], [], []
    for sc in scen:
        for sd in seeds:
            r = uruchom(ServoSkalowany(k=k0, **cfg), okres_decyzji=21, seed=sd, skok_paliwa=SKOK,
                        T0=T0, model=model, **sc)
            rms.append(r['rms']); pas.append(r['w_pasmie']); mx.append(r['tmax']); mn.append(r['tmin']); ru.append(r['ruchy'])
    return dict(cfg=cfg, rms=float(np.mean(rms)), pas=float(np.mean(pas)), max=float(np.max(mx)),
                min=float(np.min(mn)), ruchy=float(np.mean(ru)))

def _job(args): return ocen(*args)

def tabela(wyn, n=12, tytul=""):
    if tytul: print("\n" + tytul)
    print("%-62s %6s %7s %5s %5s %6s" % ("nastawy", "RMS", "w±2K%", "min", "max", "ruchy"))
    for w in wyn[:n]:
        c = w['cfg']
        opis = "kMax %3d kMin %2d skokK %2d%% (%2d°) skokS %2d%% (%2d°) hist %d odch %d x%d" % (
            c['k_max'], c['s_min'], c['skokK'], max(1, procent_na_kat(c['skokK'], 0, c['k_max'])),
            c['skokS'], max(1, procent_na_kat(c['skokS'], 0, 90 - c['s_min'])), c['hist'], c['odchyl'], c['mnoznik'])
        print("%-62s %6.2f %7.0f %5.1f %5.1f %6.0f" % (opis, w['rms'], w['pas'], w['min'], w['max'], w['ruchy']))

def main():
    szybko = '--szybko' in sys.argv
    t0 = time.time()
    # ---------------- etap 1
    siatka = [dict(k_max=km, s_min=sm, skokK=sk, skokS=ss, hist=2, odchyl=4, mnoznik=2)
              for km in ([36, 45, 60] if szybko else [30, 36, 45, 54, 70, 180])
              for sm in ([45] if szybko else [0, 30, 45, 60])
              for sk in [5, 10, 15, 20, 25, 33]
              for ss in [5, 10, 20, 33]]
    with Pool() as pool:
        w1 = pool.map(_job, [(c,) for c in siatka])
    w1.sort(key=lambda w: w['rms'])
    tabela(w1, 15, "ETAP 1 – zakres i skoki (hist 2, odchył 4, ×2); %d konfiguracji, %.0f s" % (len(siatka), time.time() - t0))
    # jak wypada 180/0 (dzisiejsze skalowanie) z najlepszymi skokami – dla porównania
    stare = [w for w in w1 if w['cfg']['k_max'] == 180 and w['cfg']['s_min'] == 0]
    if stare: tabela(stare, 3, "  dla porównania: bez zmiany skalowania (180/0), najlepsze skoki")
    # ---------------- etap 2
    top = [w['cfg'] for w in w1[:6]]
    siatka2 = [dict(c, hist=h, odchyl=o, mnoznik=m) for c in top
               for h in [1, 2, 3] for o in [3, 4, 5, 6] for m in [1, 2]]
    with Pool() as pool:
        w2 = pool.map(_job, [(c,) for c in siatka2])
    w2.sort(key=lambda w: w['rms'])
    tabela(w2, 12, "ETAP 2 – histereza / odchył / mnożnik dla 6 najlepszych; %.0f s" % (time.time() - t0))
    # ---------------- etap 3: odporność
    final = [w['cfg'] for w in w2[:3]]
    testy = [("nominalnie", {}, 50.0, 180),
             ("klapa nasyca się przy 35° (a nie 44°)", dict(k_sat=35.0), 50.0, 180),
             ("klapa nasyca się przy 60°", dict(k_sat=60.0), 50.0, 180),
             ("moc +40 %", dict(a=15.3), 50.0, 180),
             ("moc −40 %", dict(a=6.5), 50.0, 180),
             ("ogień wolniejszy (tau 30 min)", dict(tau=30.0), 50.0, 180),
             ("przeciek klapy 0,30", dict(leak=0.30), 50.0, 180),
             ("przeciek klapy 0,60", dict(leak=0.60), 50.0, 180),
             ("start przegrzany 62 °C, klapa 180", {}, 62.0, 180),
             ("start zimny 45 °C, klapa 0", {}, 45.0, 0)]
    print("\nETAP 3 – odporność 3 najlepszych (RMS / max)")
    print("%-42s" % "przypadek" + "".join("  #%d            " % (i + 1) for i in range(len(final))))
    for nazwa, model, T0, k0 in testy:
        wiersz = "%-42s" % nazwa
        for c in final:
            w = ocen(c, model=model or None, T0=T0, k0=k0)
            wiersz += "  %4.2f / %4.1f   " % (w['rms'], w['max'])
        print(wiersz)
    print("\nfinaliści:")
    for i, c in enumerate(final): print("  #%d %s" % (i + 1, c))
    print("razem %.0f s" % (time.time() - t0))

if __name__ == '__main__':
    main()
