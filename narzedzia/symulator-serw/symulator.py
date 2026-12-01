#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Symulator regulacji klapa/syberek dla trociniaka (noc 30.11 -> 1.12 jako kalibracja).

Model (krok 1 min):
  u  = (leak + (1-leak)*A_klapy(k)) * D_syberka(s)**q        # "powietrze" 0..1
  F += (u - F)/tau                                           # ogień nadąża za powietrzem (tau min)
  dT/dt = a*F*(1+zakł) - b*(T - Tref)        [K/h]           # kocioł: moc ognia - odbiór (pompa 1/20 wliczona w b)
Parametry dopasowane do 34 cykli pompy z nocy (ΔT/cykl vs pozycje serw).

Regulatory:
  A  obecny servo() + nastawy nocne   (30 %/30 %, odchył 5, ×2, hist 3)
  B  obecny servo() + nastawy 01.12   (5 %/10 %, odchył 4, ×2, hist 2)
  C  obecny servo() + kroki po POWIERZCHNI + blokada trendu (nie otwieraj gdy rośnie, nie zamykaj gdy spada)
  D  PI w dziedzinie powierzchni z predykcją (T + nachylenie*20 min), decyzja co cykl pompy (21 min)
  E  jak D, ale decyzja co 5 min (wymaga timera servo() w firmware)
Wszystkie: ta sama pompa 1/20, ten sam odbiór -> porównujemy tylko stabilność i ruchy serw.
"""
import math, sys, json, datetime
import numpy as np

# ------------------------------------------------------------------ geometria
K_SAT = math.degrees(math.asin(112.0 / 161.0))   # ≈44° – kąt, przy którym szczelina = cały otwór

def a_klapy(k, k_sat=None):
    """Wolny przekrój klapy 0..1. k_sat pozwala testować inną geometrię (nasycenie przy innym kącie)."""
    k = max(0.0, min(float(k), 90.0))
    sat = K_SAT if k_sat is None else k_sat
    return min(1.0, math.sin(math.radians(k)) / math.sin(math.radians(sat)))

def k_z_powierzchni(A):          # odwrotność a_klapy, wynik 0..45°
    A = max(0.0, min(A, 1.0))
    return math.degrees(math.asin(A * 112.0 / 161.0))

def d_syberka(s):
    return 1.0 - 0.5 * math.cos(math.radians(max(0.0, min(float(s), 90.0))))

def s_z_przekroju(D):            # odwrotność d_syberka, wynik 0..90°
    D = max(0.5, min(D, 1.0))
    return math.degrees(math.acos(max(-1.0, min(1.0, 2.0 * (1.0 - D)))))

# ------------------------------------------------------------------ model kotła
PAR = dict(a=10.9, b=0.55, Tref=42.0, tau=10.0, leak=0.45, q=3.0)

def u_of(k, s, p=PAR):
    return (p['leak'] + (1 - p['leak']) * a_klapy(k, p.get('k_sat'))) * d_syberka(s) ** p['q']

class Kociol:
    def __init__(self, T0=50.0, k0=180, s0=90, p=None, seed=0, zakl=0.15, skok_paliwa=None):
        self.p = p = dict(PAR, **(p or {})); self.T = T0; self.F = u_of(k0, s0, p); self.rng = np.random.default_rng(seed)
        self.zakl_sigma = zakl; self.z = 0.0; self.t = 0; self.skok_paliwa = skok_paliwa or {}
    def krok(self, k, s):
        p = self.p
        # zakłócenie: wolny błądzący mnożnik mocy (paliwo, ciąg, wilgotność trocin)
        self.z += self.rng.normal(0, self.zakl_sigma / math.sqrt(180.0))   # ~sigma w 3 h
        self.z = max(-0.5, min(0.5, self.z))
        bonus = self.skok_paliwa.get(self.t, 0.0)
        if bonus: self.z += bonus
        u = u_of(k, s, p)
        self.F += (u - self.F) / p['tau']
        dT = p['a'] * self.F * (1 + self.z) - p['b'] * (self.T - p['Tref'])
        self.T += dT / 60.0
        self.t += 1
        return self.T

# ------------------------------------------------------------------ regulatory
class ServoObecny:
    """Wierna kopia servo() z main_centrala.cpp (tryb AUTO)."""
    def __init__(self, zad=55, hist=3, skokK=30, skokS=30, odchyl=5, mnoznik=2, k=180, s=90,
                 po_powierzchni=False, blokada_trendu=False, k_max=180, s_min=0):
        self.zad, self.hist, self.skokK, self.skokS, self.odchyl, self.mn = zad, hist, skokK, skokS, odchyl, mnoznik
        self.k_max, self.s_min = k_max, (45 if po_powierzchni else s_min)   # limity zakresu AUTO
        self.k, self.s = k, s; self.po_pow = po_powierzchni; self.trend = blokada_trendu; self.Tprev = None
        self.ruchy = 0
    def decyzja(self, T, dt_min):
        nach = 0.0 if self.Tprev is None else (T - self.Tprev) * 60.0 / dt_min
        self.Tprev = T
        kK = int(self.skokK * 180 / 100); kS = int(self.skokS * 90 / 100)
        if abs(T - self.zad) > self.odchyl: kK *= self.mn; kS *= self.mn
        if T > self.zad + self.hist:                      # zamykaj: klapa, potem syberek
            if self.trend and nach < -1.0: return         # już spada - nie dokładaj
            if self.k > 0:
                self.k = self._krok_klapy(-1, kK)
            elif self.s > 0:
                self.s = max(self.s - kS, self.s_min)
            self.ruchy += 1
        elif T < self.zad - self.hist:                    # otwieraj: syberek, potem klapa
            if self.trend and nach > 1.0: return          # już rośnie - nie dokładaj
            if self.s < 90:
                self.s = min(self.s + kS, 90)
            elif self.k < self.k_max:
                self.k = self._krok_klapy(+1, kK)
            self.ruchy += 1
    def _krok_klapy(self, kier, kK):
        if not self.po_pow:
            return max(0, min(self.k_max, self.k + kier * kK))
        # krok po powierzchni: skokK % powierzchni otworu, w strefie 0..45°
        A = a_klapy(self.k) + kier * self.skokK / 100.0 * (self.mn if abs(0) else 1)
        A = max(0.0, min(1.0, A))
        return round(k_z_powierzchni(A))

class RegulatorPI:
    """PI w dziedzinie 'powietrza' u z predykcją. Wyjście -> (k, s) przez odwrotną geometrię."""
    def __init__(self, zad=55, Kp=0.04, Ki=0.025, lead_min=30.0, k=27, s=90, s_min=45, p=PAR, min_ruch_k=2, min_ruch_s=3):
        self.zad, self.Kp, self.Ki, self.lead = zad, Kp, Ki, lead_min
        self.p = p; self.u = u_of(k, s, p); self.k, self.s = k, s; self.Tprev = None; self.ruchy = 0; self.s_min = s_min
        self.e_prev = None; self.min_k, self.min_s = min_ruch_k, min_ruch_s
    def decyzja(self, T, dt_min):
        nach = 0.0 if self.Tprev is None else (T - self.Tprev) / dt_min      # K/min
        self.Tprev = T
        Tp = T + nach * self.lead
        e = self.zad - Tp
        if self.e_prev is None: self.e_prev = e
        du = self.Kp * (e - self.e_prev) + self.Ki * e * (dt_min / 21.0)
        self.e_prev = e
        umin = self.p['leak'] * d_syberka(self.s_min) ** self.p['q']
        self.u = max(umin, min(1.0, self.u + du))
        k, s = self._mapuj(self.u)
        # histereza ruchu: nie szarp serwem o 1 stopień
        if abs(k - self.k) < self.min_k and k not in (0, 45): k = self.k
        if abs(s - self.s) < self.min_s and s not in (45, 90): s = self.s
        if k != self.k or s != self.s: self.ruchy += 1
        self.k, self.s = k, s
    def _mapuj(self, u):
        leak, q = self.p['leak'], self.p['q']
        if u >= leak:                       # wystarczy klapa, syberek otwarty
            A = (u - leak) / (1 - leak)
            return round(k_z_powierzchni(A)), 90
        D = (u / leak) ** (1.0 / q)         # klapa 0, dławimy syberkiem
        return 0, round(max(self.s_min, s_z_przekroju(D)))

# ------------------------------------------------------------------ przebieg
def uruchom(reg, okres_decyzji=21, godzin=12, seed=0, T0=50.0, zakl=0.15, skok_paliwa=None, szum=0.3, model=None):
    k0, s0 = reg.k, reg.s
    kociol = Kociol(T0=T0, k0=k0, s0=s0, p=model, seed=seed, zakl=zakl, skok_paliwa=skok_paliwa)
    rng = np.random.default_rng(seed + 1000)
    T_hist, k_hist, s_hist = [], [], []
    for t in range(godzin * 60):
        if t % okres_decyzji == 1:                           # decyzja przy impulsie pompy (lub timer)
            pomiar = kociol.T + rng.normal(0, szum)           # szum czujnika
            reg.decyzja(pomiar, okres_decyzji)
        T = kociol.krok(reg.k, reg.s)
        T_hist.append(T); k_hist.append(reg.k); s_hist.append(reg.s)
    T_hist = np.array(T_hist)
    ocena = T_hist[120:]                                    # pierwsze 2 h = rozruch
    return dict(T=T_hist, k=np.array(k_hist), s=np.array(s_hist),
                w_pasmie=float(np.mean(np.abs(ocena - 55) <= 2) * 100),
                rms=float(np.sqrt(np.mean((ocena - 55) ** 2))),
                tmin=float(ocena.min()), tmax=float(ocena.max()), srednia=float(ocena.mean()), ruchy=reg.ruchy)

WARIANTY = {
    'A obecny, nastawy nocne (start 180°)': lambda: (ServoObecny(hist=3, skokK=30, skokS=30, odchyl=5, mnoznik=2, k=180), 21),
    'A2 obecny, nastawy nocne (start 27°)': lambda: (ServoObecny(hist=3, skokK=30, skokS=30, odchyl=5, mnoznik=2, k=27), 21),
    'B obecny, nastawy 01.12 (start 180°)': lambda: (ServoObecny(hist=2, skokK=5, skokS=10, odchyl=4, mnoznik=2, k=180), 21),
    'B2 obecny, nastawy 01.12 (start 27°)': lambda: (ServoObecny(hist=2, skokK=5, skokS=10, odchyl=4, mnoznik=2, k=27), 21),
    'B3 obecny 5/10, limity k≤45 s≥45':      lambda: (ServoObecny(hist=2, skokK=5, skokS=10, odchyl=4, mnoznik=2, k=180,
                                                                k_max=45, s_min=45), 21),
    'C obecny + powierzchnia + trend':      lambda: (ServoObecny(hist=2, skokK=10, skokS=10, odchyl=4, mnoznik=2, k=27,
                                                                po_powierzchni=True, blokada_trendu=True), 21),
    'D PI+predykcja, co cykl pompy (21)':   lambda: (RegulatorPI(), 21),
    'E PI+predykcja, co 5 min (timer)':     lambda: (RegulatorPI(), 5),
}

def main():
    seeds = range(8)
    skok = {6 * 60: 0.30}      # po 6 h: +30 % mocy (dosypane paliwo / lepszy ciąg)
    wyniki = {}
    for scen, zakl, szum in [("scenariusz łagodny (zakł. ±15 %, szum 0,3 K)", 0.15, 0.3),
                             ("scenariusz ostry (zakł. ±30 %, szum 0,7 K)", 0.30, 0.7)]:
        print("\n" + scen)
        print("%-40s %8s %7s %6s %6s %6s %6s" % ("wariant", "w±2K[%]", "RMS[K]", "min", "max", "śr.", "ruchy"))
        for nazwa, f in WARIANTY.items():
            akum = []
            for sd in seeds:
                reg, okres = f()
                akum.append(uruchom(reg, okres_decyzji=okres, seed=sd, skok_paliwa=skok, zakl=zakl, szum=szum))
            m = lambda key: np.mean([x[key] for x in akum])
            if scen.startswith("scenariusz łagodny"): wyniki[nazwa] = akum
            print("%-40s %8.0f %7.2f %6.1f %6.1f %6.1f %6.0f" % (nazwa, m('w_pasmie'), m('rms'),
                  np.min([x['tmin'] for x in akum]), np.max([x['tmax'] for x in akum]), m('srednia'), m('ruchy')))
    return wyniki

if __name__ == '__main__':
    w = main()
    if '--png' in sys.argv:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, axes = plt.subplots(len(w), 1, figsize=(12, 2.2 * len(w)), sharex=True)
        for ax, (nazwa, akum) in zip(axes, w.items()):
            r = akum[0]; h = np.arange(len(r['T'])) / 60.0
            ax.plot(h, r['T'], 'b', lw=1); ax.axhspan(53, 57, color='g', alpha=.12); ax.set_ylim(44, 68)
            ax2 = ax.twinx(); ax2.plot(h, r['k'], 'r', lw=.8, alpha=.7); ax2.plot(h, r['s'], 'orange', lw=.8, alpha=.7); ax2.set_ylim(0, 185)
            ax.set_title(nazwa + "  (seed 0; czerwony = klapa, pomarańczowy = syberek)", fontsize=9, loc='left'); ax.grid(alpha=.3)
        axes[-1].set_xlabel('godziny'); plt.tight_layout(); plt.savefig(sys.argv[sys.argv.index('--png') + 1], dpi=90)
