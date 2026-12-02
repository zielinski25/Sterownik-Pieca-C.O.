#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pytanie (01.12): czy regulator powinien wychodzić POZA zakres roboczy, gdy temperatura ucieka?
  - za gorąco (T > zad + prog_rez): syberek może schodzić poniżej katMinSyberka aż do s_rez (np. 0°)
  - za zimno  (T < zad - prog_rez): klapa może otwierać się powyżej katMaxKlapy aż do k_rez (np. 63° / 180°)
Poza tym semantyka 1:1 z 3.58.29 (ServoSkalowany). Porównanie na nastawach K3 + odporność.
Uruchomienie: python3 rezerwa.py
"""
import sys, time
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
import strojenie as st

class ServoRezerwa(st.ServoSkalowany):
    def __init__(self, prog_rez=None, s_rez=0, k_rez=None, krok_rez=None, **kw):
        super().__init__(**kw)
        self.prog_rez = prog_rez          # None = bez rezerwy (czyste 3.58.29)
        self.s_rez = s_rez                # dolny kąt syberka w rezerwie
        self.k_rez = k_rez                # górny kąt klapy w rezerwie (None = bez rezerwy klapy)
        self.krok_rez = krok_rez          # krok w rezerwie w stopniach (None = jak zwykły krok)
    def decyzja(self, T, dt_min):
        if self.prog_rez is None:
            return super().decyzja(T, dt_min)
        kK, kS = self.kK, self.kS
        if abs(T - self.zad) > self.odchyl: kK = min(kK * self.mn, self.k_max); kS = min(kS * self.mn, 90 - self.s_min)
        gor = T > self.zad + self.prog_rez
        zim = T < self.zad - self.prog_rez
        s_dol = self.s_rez if gor else self.s_min
        k_gora = (self.k_rez if (zim and self.k_rez is not None) else self.k_max)
        kSr = self.krok_rez or kS
        kKr = self.krok_rez or kK
        if T > self.zad + self.hist:
            if self.k > 0: self.k = max(min(self.k, self.k_max) - kK, 0); self.ruchy += 1
            elif self.s > s_dol:
                krok = kS if self.s > self.s_min else kSr
                self.s = max(self.s - krok, s_dol); self.ruchy += 1
        elif T < self.zad - self.hist:
            if self.s < 90: self.s = min(max(self.s, self.s_min) + kS, 90); self.ruchy += 1
            elif self.k < k_gora:
                krok = kK if self.k < self.k_max else kKr
                self.k = min(self.k + krok, k_gora); self.ruchy += 1

K3 = dict(k_max=36, s_min=45, skokK=33, skokS=10, hist=1, odchyl=3, mnoznik=2)

def ocen(cfg, rez, seeds=range(6), scen=st.SCENARIUSZE, model=None, T0=50.0, k0=180):
    rms, pas, mx, mn, ru = [], [], [], [], []
    for sc in scen:
        for sd in seeds:
            r = st.uruchom(ServoRezerwa(k=k0, **rez, **cfg), okres_decyzji=21, seed=sd, skok_paliwa=st.SKOK,
                           T0=T0, model=model, **sc)
            rms.append(r['rms']); pas.append(r['w_pasmie']); mx.append(r['tmax']); mn.append(r['tmin']); ru.append(r['ruchy'])
    return dict(rms=float(np.mean(rms)), pas=float(np.mean(pas)), max=float(np.max(mx)), min=float(np.min(mn)), ruchy=float(np.mean(ru)))

def _job(a): return ocen(*a)

WARIANTY = [
    ("3.58.29 bez rezerwy (K3)",                      dict(prog_rez=None)),
    ("rezerwa od hist (1 K): syb->0",                 dict(prog_rez=1, s_rez=0)),
    ("rezerwa od hist (1 K): syb->0, klapa->63",      dict(prog_rez=1, s_rez=0, k_rez=63)),
    ("rezerwa od hist (1 K): syb->0, klapa->180",     dict(prog_rez=1, s_rez=0, k_rez=180)),
    ("rezerwa od odchyl (3 K): syb->0",               dict(prog_rez=3, s_rez=0)),
    ("rezerwa od odchyl (3 K): syb->0, klapa->63",    dict(prog_rez=3, s_rez=0, k_rez=63)),
    ("rezerwa od 5 K: syb->0",                        dict(prog_rez=5, s_rez=0)),
    ("rezerwa od 5 K: syb->0, klapa->63",             dict(prog_rez=5, s_rez=0, k_rez=63)),
    ("rezerwa od 8 K: syb->0, klapa->63",             dict(prog_rez=8, s_rez=0, k_rez=63)),
    ("rezerwa od 3 K: syb->0 jednym skokiem, kl->63", dict(prog_rez=3, s_rez=0, k_rez=63, krok_rez=90)),
    ("rezerwa od 5 K: syb->0 jednym skokiem, kl->63", dict(prog_rez=5, s_rez=0, k_rez=63, krok_rez=90)),
]
TESTY = [("nominalnie", {}, 50.0, 180),
         ("klapa nasyca się przy 60°", dict(k_sat=60.0), 50.0, 180),
         ("moc +40 %", dict(a=15.3), 50.0, 180),
         ("moc +80 % (mokre→suche trociny)", dict(a=19.6), 50.0, 180),
         ("moc −40 %", dict(a=6.5), 50.0, 180),
         ("ogień wolniejszy (tau 30 min)", dict(tau=30.0), 50.0, 180),
         ("przeciek klapy 0,60", dict(leak=0.60), 50.0, 180),
         ("start przegrzany 62 °C, klapa 180", {}, 62.0, 180),
         ("start przegrzany 70 °C, klapa 180", {}, 70.0, 180),
         ("start zimny 45 °C, klapa 0", {}, 45.0, 0)]

def main():
    t0 = time.time()
    zad = [(K3, rez, range(6), st.SCENARIUSZE, (m or None), T0, k0) for (_, rez) in WARIANTY for (_, m, T0, k0) in TESTY]
    with Pool() as pool: wyn = pool.map(_job, zad)
    i = 0
    print("Nastawy K3 (kMax 36, kMin 45, skok 33 %/10 %, hist 1, odchył 3, ×2); każda komórka: RMS / max °C / min °C / % czasu w ±2 K")
    for nazwa, rez in WARIANTY:
        print("\n== " + nazwa)
        srednia = []
        for (tn, m, T0, k0) in TESTY:
            w = wyn[i]; i += 1; srednia.append(w['rms'])
            print("   %-36s  RMS %4.2f  max %4.1f  min %4.1f  w±2K %3.0f%%  ruchy %3.0f" % (tn, w['rms'], w['max'], w['min'], w['pas'], w['ruchy']))
        print("   %-36s  RMS %4.2f" % ("ŚREDNIA z 10 przypadków", np.mean(srednia)))
    print("\nrazem %.0f s" % (time.time() - t0))

if __name__ == '__main__':
    main()
