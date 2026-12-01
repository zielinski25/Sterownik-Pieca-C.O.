#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Eksploracja 2 (01.12) – "sky is the limit": kilkanaście STRUKTUR regulatora × siatki nastaw × decyzje z timera,
plus warianty z dodatkowym sprzętem (czujnik spalin, wentylator nadmuchu) i automatyczne dostrajanie (Nelder–Mead).

Wspólny język: "otwarcie" o = 0…100 (jedna liczba zamiast dwóch serw, semantyka 3.58.29 z K3):
   o 0…50  : klapa 0°,  syberek 45°→90°        o 50…100 : syberek 90°, klapa 0°→36°
Regulator wylicza o (albo krok o), symulator przekłada to na kąty i liczy ruchy serw.

Struktury:
  DW  dwustan 3.58.29 (+ predykcja, + min. odstęp między ruchami, + regresja nachylenia z 3 próbek, + timer)
  AS  dwustan z asymetrycznym wyprzedzeniem (inne przy wzroście niż przy spadku)
  GS  dwustan 3-progowy (pasmo / 1 krok / 2 kroki / skok do krańca)
  MO  dwustan z krokiem narastającym (momentum: kolejna decyzja w tę samą stronę = większy krok)
  FZ  tablica rozmyta: (odchyłka × nachylenie) → krok
  PI  PI na otwarciu o (forma przyrostowa) + predykcja, z martwą strefą ruchu
  PD  PID na otwarciu o (jawna pochodna zamiast predykcji)
  MD  regulator modelowy: ocena mocy ognia z nachylenia + wyliczenie otwarcia potrzebnego do zadanej
  MP  MPC-lite: co decyzję przelicz model dla 21 kandydatów o i wybierz najlepszy w horyzoncie H
  PW  sterowanie czasowe (PWM klapy: otwarta/zamknięta w cyklu P min, wypełnienie z PI)
  SP  [sprzęt] czujnik temperatury spalin: kaskada – zewn. PI na temperaturze → zadana moc ognia, wewn. P na mocy
  WN  [sprzęt] wentylator nadmuchu: jak DW+predykcja, a gdy klapa pełna i wciąż za zimno – nadmuch (moc ×1,3…1,6)
  OPT Nelder–Mead na parametrach ciągłych 4 najlepszych struktur
Ocena: etap 1 nominalnie (12 dób), etap 2 odporność (12 przypadków × 12 dób), ranking + Pareto wg liczby ruchów.
Uruchomienie: python3 eksploracja2.py [--szybko]
"""
import sys, time, math, itertools
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from symulator import Kociol, u_of, PAR
import strojenie as st

K_MAX, S_MIN, ZAD = 36, 45, 55.0

# ------------------------------------------------------------------ otwarcie <-> kąty
def o_na_ks(o):
    o = max(0.0, min(100.0, o))
    if o <= 50: return 0, int(round(S_MIN + (90 - S_MIN) * o / 50.0))
    return int(round(K_MAX * (o - 50) / 50.0)), 90

def ks_na_o(k, s):
    if s < 90: return 50.0 * (max(s, S_MIN) - S_MIN) / (90 - S_MIN)
    return 50.0 + 50.0 * min(k, K_MAX) / K_MAX

def u_na_o(u, p):
    """Odwrotność u(o) – szukanie po siatce (model nominalny; regulatory modelowe nie znają prawdziwego kotła)."""
    best, bo = 9, 0.0
    for o in range(0, 101):
        k, s = o_na_ks(o); d = abs(u_of(k, s, p) - u)
        if d < best: best, bo = d, float(o)
    return bo

# ------------------------------------------------------------------ kocioł z nadmuchem + czujnikiem spalin
class Kociol2(Kociol):
    def krok2(self, k, s, nadmuch=0.0):
        p = self.p
        self.z += self.rng.normal(0, self.zakl_sigma / math.sqrt(180.0)); self.z = max(-0.5, min(0.5, self.z))
        bonus = self.skok_paliwa.get(self.t, 0.0)
        if bonus: self.z += bonus
        u = u_of(k, s, p) * (1.0 + nadmuch)
        self.F += (u - self.F) / p['tau']
        dT = p['a'] * self.F * (1 + self.z) - p['b'] * (self.T - p['Tref'])
        self.T += dT / 60.0; self.t += 1
        return self.T

def uruchom2(reg, okres=21, godzin=12, seed=0, T0=50.0, zakl=0.15, skok_paliwa=None, szum=0.3, model=None):
    kociol = Kociol2(T0=T0, k0=180, s0=90, p=model, seed=seed, zakl=zakl, skok_paliwa=skok_paliwa)
    rng = np.random.default_rng(seed + 1000); rng_sp = np.random.default_rng(seed + 2000)
    k, s, nad = 180, 90, 0.0; ruchy = 0; T_hist = []; spal = kociol.F
    for t in range(godzin * 60):
        spal = spal + (kociol.F * (1 + kociol.z) - spal) / 2.0           # czujnik spalin: 2 min opóźnienia
        if t % okres == 1 or getattr(reg, 'co_minute', False):
            pomiar = kociol.T + rng.normal(0, szum)
            nk, ns, nnad = reg.decyzja(pomiar, okres if t % okres == 1 else 1, t,
                                       spaliny=spal + rng_sp.normal(0, 0.03))
            ruchy += (nk != k) + (ns != s) + (abs(nnad - nad) > 1e-9)      # każde serwo osobno
            k, s, nad = nk, ns, nnad
        T_hist.append(kociol.krok2(k, s, nad))
    T = np.array(T_hist); oc = T[120:]
    return dict(rms=float(np.sqrt(np.mean((oc - ZAD) ** 2))), w_pasmie=float(np.mean(np.abs(oc - ZAD) <= 2) * 100),
                tmax=float(oc.max()), tmin=float(oc.min()), ruchy=ruchy, T=T)

# ------------------------------------------------------------------ wspólna baza regulatorów
class Baza:
    co_minute = False
    stop_na_granicy = False        # regulatory krokowe: krok zatrzymuje się na granicy klapa 0 / syberek 90 (jak servo())
    def __init__(self, lead=0, n_regr=2, min_odstep=0, **kw):
        self.o = 100.0; self.k, self.s, self.nad = 180, 90, 0.0
        self.lead, self.n_regr, self.min_odstep = lead, n_regr, min_odstep
        self.hist_T = []; self.t_ost = -10**9; self.kw = kw
    def pomiar(self, T, dt, t):
        """Zwraca (T_pred, nachylenie K/h). Nachylenie z regresji n ostatnich próbek."""
        self.hist_T.append((t, T)); self.hist_T = self.hist_T[-max(2, self.n_regr):]
        if len(self.hist_T) >= 2:
            ts = np.array([a for a, _ in self.hist_T], float); Ts = np.array([b for _, b in self.hist_T])
            nach = float(np.polyfit(ts, Ts, 1)[0]) * 60.0 if len(ts) > 2 else (Ts[-1] - Ts[0]) / (ts[-1] - ts[0]) * 60.0
        else: nach = 0.0
        return T + nach * self.lead / 60.0, nach
    def zastosuj(self, o, t, nad=None):
        o = max(0.0, min(100.0, o))
        if self.stop_na_granicy and (self.o - 50.0) * (o - 50.0) < 0: o = 50.0
        if t - self.t_ost < self.min_odstep: return self.k, self.s, self.nad
        k, s = o_na_ks(o)
        if self.k >= K_MAX and k == K_MAX: k = self.k      # klapa powyżej zakresu przy otwieraniu nie rusza (3.58.29)
        if (k, s) != (self.k, self.s) or (nad is not None and abs(nad - self.nad) > 1e-9): self.t_ost = t
        self.o = o; self.k, self.s = k, s
        if nad is not None: self.nad = nad
        return self.k, self.s, self.nad

class DW(Baza):
    """Dwustan 3.58.29 w języku o (+ predykcja, odstęp, regresja)."""
    stop_na_granicy = True
    def __init__(self, hist=1, krok=15, krok_s=4.4, odchyl=3, mnoznik=2, **kw):
        super().__init__(**kw); self.hist, self.krok, self.krok_s, self.odchyl, self.mn = hist, krok, krok_s, odchyl, mnoznik
    def kroki(self, e):
        # strefa kroku wg kierunku: zamykanie z o<=50 i otwieranie z o<50 to ruch syberka (jak w servo())
        kr = (self.krok if self.o > 50 else self.krok_s) if e > 0 else (self.krok if self.o >= 50 else self.krok_s)
        return kr * (self.mn if abs(e) > self.odchyl else 1)
    def decyzja(self, T, dt, t, **inf):
        Tp, nach = self.pomiar(T, dt, t); e = Tp - ZAD
        if e > self.hist:    return self.zastosuj(self.o - self.kroki(e), t)
        if e < -self.hist:   return self.zastosuj(self.o + self.kroki(e), t)
        return self.k, self.s, self.nad

class AS(DW):
    """Asymetryczne wyprzedzenie: lead_g przy wzroście temperatury, lead_d przy spadku."""
    def __init__(self, lead_g=30, lead_d=10, **kw):
        super().__init__(**kw); self.lg, self.ld = lead_g, lead_d
    def decyzja(self, T, dt, t, **inf):
        _, nach = self.pomiar(T, dt, t)
        Tp = T + nach * (self.lg if nach > 0 else self.ld) / 60.0; e = Tp - ZAD
        if e > self.hist:    return self.zastosuj(self.o - self.kroki(e), t)
        if e < -self.hist:   return self.zastosuj(self.o + self.kroki(e), t)
        return self.k, self.s, self.nad

class GS(DW):
    """3 progi: |e|<hist nic; <odchyl 1 krok; <2·odchyl 2 kroki; dalej skok do krańca."""
    def decyzja(self, T, dt, t, **inf):
        Tp, nach = self.pomiar(T, dt, t); e = Tp - ZAD
        if abs(e) <= self.hist: return self.k, self.s, self.nad
        kr = (self.krok if self.o > 50 else self.krok_s) if e > 0 else (self.krok if self.o >= 50 else self.krok_s)
        if abs(e) > 2 * self.odchyl: cel = 0.0 if e > 0 else 100.0
        elif abs(e) > self.odchyl: cel = self.o - 2 * kr * np.sign(e)
        else: cel = self.o - kr * np.sign(e)
        return self.zastosuj(cel, t)

class MO(DW):
    """Momentum: kolejne decyzje w tę samą stronę zwiększają krok (×wsp), zmiana kierunku zeruje."""
    def __init__(self, wsp=1.5, maks=4, **kw):
        super().__init__(**kw); self.wsp, self.maks, self.kier, self.n = wsp, maks, 0, 0
    def decyzja(self, T, dt, t, **inf):
        Tp, nach = self.pomiar(T, dt, t); e = Tp - ZAD
        kier = 1 if e > self.hist else (-1 if e < -self.hist else 0)
        if kier == 0: self.kier, self.n = 0, 0; return self.k, self.s, self.nad
        self.n = self.n + 1 if kier == self.kier else 0; self.kier = kier
        kr = ((self.krok if self.o > 50 else self.krok_s) if kier > 0 else (self.krok if self.o >= 50 else self.krok_s)) * min(self.maks, self.wsp ** self.n)
        return self.zastosuj(self.o - kier * kr, t)

class FZ(Baza):
    """Tablica rozmyta: wiersz = odchyłka (-2,-1,0,1,2), kolumna = nachylenie (spada, stoi, rośnie) → mnożnik kroku."""
    stop_na_granicy = True
    TAB = {'A': [[+2, +2, +1], [+1, +1, 0], [+1, 0, -1], [0, -1, -1], [-1, -2, -2]],
           'B': [[+2, +2, +2], [+2, +1, 0], [+1, 0, -1], [0, -1, -2], [-2, -2, -2]],
           'C': [[+1, +2, +2], [0, +1, +1], [0, 0, 0], [-1, -1, 0], [-2, -2, -1]]}
    def __init__(self, hist=1, odchyl=3, krok=10, r=1.0, tab='A', **kw):
        super().__init__(**kw); self.hist, self.odchyl, self.krok, self.r, self.tab = hist, odchyl, krok, r, self.TAB[tab]
    def decyzja(self, T, dt, t, **inf):
        Tp, nach = self.pomiar(T, dt, t); e = Tp - ZAD
        i = 0 if e < -self.odchyl else 1 if e < -self.hist else 2 if e <= self.hist else 3 if e <= self.odchyl else 4
        j = 0 if nach < -self.r else 2 if nach > self.r else 1
        m = self.tab[i][j]
        if m == 0: return self.k, self.s, self.nad
        return self.zastosuj(self.o + m * self.krok, t)

class PI(Baza):
    """PI przyrostowe na o: Δo = Kp·Δe + Ki·e·dt; martwa strefa ruchu min_ruch (w jednostkach o)."""
    def __init__(self, Kp=4.0, Ki=0.15, min_ruch=3.0, Kd=0.0, **kw):
        super().__init__(**kw); self.Kp, self.Ki, self.Kd, self.min_ruch = Kp, Ki, Kd, min_ruch
        self.e_prev = None; self.n_prev = 0.0; self.o_cel = 100.0
    def decyzja(self, T, dt, t, **inf):
        Tp, nach = self.pomiar(T, dt, t); e = ZAD - Tp
        if self.e_prev is None: self.e_prev = e
        self.o_cel += self.Kp * (e - self.e_prev) + self.Ki * e * dt - self.Kd * (nach - self.n_prev)
        self.o_cel = max(0.0, min(100.0, self.o_cel)); self.e_prev, self.n_prev = e, nach
        if abs(self.o_cel - self.o) >= self.min_ruch or self.o_cel in (0.0, 100.0) and self.o_cel != self.o:
            return self.zastosuj(self.o_cel, t)
        return self.k, self.s, self.nad

class MD(Baza):
    """Modelowy: F_est = (nachylenie + b(T−Tref))/a ; u potrzebne = u_eq + Kc·(zad − T_pred); o = u⁻¹."""
    def __init__(self, Kc=0.03, min_ruch=3.0, Ki=0.0, **kw):
        super().__init__(**kw); self.Kc, self.Ki, self.min_ruch, self.I = Kc, Ki, min_ruch, 0.0
        self.u_eq = PAR['b'] * (ZAD - PAR['Tref']) / PAR['a']
    def decyzja(self, T, dt, t, **inf):
        Tp, nach = self.pomiar(T, dt, t); e = ZAD - Tp
        self.I = max(-0.3, min(0.3, self.I + self.Ki * e * dt))
        u = max(0.0, min(1.0, self.u_eq + self.Kc * e + self.I))
        o = u_na_o(u, PAR)
        if abs(o - self.o) >= self.min_ruch: return self.zastosuj(o, t)
        return self.k, self.s, self.nad

class MP(Baza):
    """MPC-lite: F_est z nachylenia, dla o ∈ {0,5,…,100} symuluj model nominalny H min, minimalizuj (T_H−zad)² + lam·|Δo|."""
    def __init__(self, H=45, lam=0.002, min_ruch=3.0, **kw):
        super().__init__(**kw); self.H, self.lam, self.min_ruch = H, lam, min_ruch
        self.us = [u_of(*o_na_ks(o), PAR) for o in range(0, 101, 5)]
    def decyzja(self, T, dt, t, **inf):
        _, nach = self.pomiar(T, dt, t)
        F = max(0.0, min(1.5, (nach + PAR['b'] * (T - PAR['Tref'])) / PAR['a']))
        best, bo = 1e9, self.o
        for i, u in enumerate(self.us):
            o = i * 5; Tt, Ft = T, F
            for _ in range(self.H):
                Ft += (u - Ft) / PAR['tau']; Tt += (PAR['a'] * Ft - PAR['b'] * (Tt - PAR['Tref'])) / 60.0
            J = (Tt - ZAD) ** 2 + self.lam * abs(o - self.o) ** 2
            if J < best: best, bo = J, o
        if abs(bo - self.o) >= self.min_ruch: return self.zastosuj(bo, t)
        return self.k, self.s, self.nad

class PW(Baza):
    """PWM klapy: w cyklu P min klapa otwarta (o=100) przez d·P, potem zamknięta (o=50: klapa 0, syberek 90); d z PI co P."""
    co_minute = True
    def __init__(self, P=20, Kp=0.08, Ki=0.004, **kw):
        super().__init__(**kw); self.P, self.Kp, self.Ki, self.d, self.e_prev = P, Kp, Ki, 0.5, None; self.faza = 0
    def decyzja(self, T, dt, t, **inf):
        if t % self.P == 1:
            Tp, nach = self.pomiar(T, self.P, t); e = ZAD - Tp
            if self.e_prev is None: self.e_prev = e
            self.d = max(0.0, min(1.0, self.d + self.Kp * (e - self.e_prev) + self.Ki * e * self.P)); self.e_prev = e
        faza = (t % self.P) / float(self.P)
        return self.zastosuj(100.0 if faza < self.d else 50.0, t)

class SP(Baza):
    """[sprzęt] czujnik spalin: zewnętrzny PI (co okres) → F_zad; wewnętrzny P na mocy (co 2 min) → o."""
    co_minute = True
    def __init__(self, Kp=0.02, Ki=0.0015, Kin=20.0, okres_zew=10, min_ruch=2.0, **kw):
        super().__init__(**kw); self.Kp, self.Ki, self.Kin, self.oz, self.min_ruch = Kp, Ki, Kin, okres_zew, min_ruch
        self.F_zad = PAR['b'] * (ZAD - PAR['Tref']) / PAR['a']; self.e_prev = None
    def decyzja(self, T, dt, t, spaliny=0.0, **inf):
        if t % self.oz == 1:
            Tp, nach = self.pomiar(T, self.oz, t); e = ZAD - Tp
            if self.e_prev is None: self.e_prev = e
            self.F_zad = max(0.0, min(1.0, self.F_zad + self.Kp * (e - self.e_prev) + self.Ki * e * self.oz)); self.e_prev = e
        if t % 2 == 0:
            o = self.o + self.Kin * (self.F_zad - spaliny)
            if abs(o - self.o) >= self.min_ruch: return self.zastosuj(o, t)
        return self.k, self.s, self.nad

class WN(DW):
    """[sprzęt] nadmuch: jak DW; gdy o=100 i wciąż za zimno → nadmuch +krok_n; gdy za ciepło → najpierw zdejmij nadmuch."""
    def __init__(self, boost=0.5, krok_n=0.25, **kw):
        super().__init__(**kw); self.boost, self.krok_n = boost, krok_n
    def decyzja(self, T, dt, t, **inf):
        Tp, nach = self.pomiar(T, dt, t); e = Tp - ZAD
        if e > self.hist:
            if self.nad > 0: return self.zastosuj(self.o, t, nad=max(0.0, self.nad - self.krok_n * self.boost))
            return self.zastosuj(self.o - self.kroki(e), t)
        if e < -self.hist:
            if self.o >= 100: return self.zastosuj(100.0, t, nad=min(self.boost, self.nad + self.krok_n * self.boost))
            return self.zastosuj(self.o + self.kroki(e), t)
        return self.k, self.s, self.nad

KLASY = dict(DW=DW, AS=AS, GS=GS, MO=MO, FZ=FZ, PI=PI, PD=PI, MD=MD, MP=MP, PW=PW, SP=SP, WN=WN)

# ------------------------------------------------------------------ ocena
SCEN = st.SCENARIUSZE
TESTY = [("nominalnie", {}, 50.0, None), ("klapa nasyca się przy 35°", dict(k_sat=35.0), 50.0, None),
         ("klapa nasyca się przy 60°", dict(k_sat=60.0), 50.0, None), ("moc +40 %", dict(a=15.3), 50.0, None),
         ("moc +80 %", dict(a=19.6), 50.0, None), ("moc −40 %", dict(a=6.5), 50.0, None),
         ("ogień wolniejszy (tau 30)", dict(tau=30.0), 50.0, None), ("przeciek klapy 0,60", dict(leak=0.60), 50.0, None),
         ("start przegrzany 62 °C", {}, 62.0, None), ("start 45 °C", {}, 45.0, None),
         ("czujnik szumi 1,0 K", {}, 50.0, dict(szum=1.0)), ("zakłócenia ±45 %", {}, 50.0, dict(zakl=0.45))]

def ocen(rodz, cfg, okres, seeds=range(6), model=None, T0=50.0, sn=None):
    rms, pas, mx, mn, ru = [], [], [], [], []
    for sc in SCEN:
        sc = dict(sc, **(sn or {}))
        for sd in seeds:
            r = uruchom2(KLASY[rodz](**cfg), okres=okres, seed=sd, skok_paliwa=st.SKOK, T0=T0, model=model, **sc)
            rms.append(r['rms']); pas.append(r['w_pasmie']); mx.append(r['tmax']); mn.append(r['tmin']); ru.append(r['ruchy'])
    return dict(rms=float(np.mean(rms)), pas=float(np.mean(pas)), max=float(np.max(mx)), min=float(np.min(mn)), ruchy=float(np.mean(ru)))

def _j1(a): rodz, cfg, okres = a; return (rodz, cfg, okres, ocen(rodz, cfg, okres))
def _j2(a): n, rodz, cfg, okres, (tn, m, T0, sn) = a; return (n, tn, ocen(rodz, cfg, okres, model=m or None, T0=T0, sn=sn))

# ------------------------------------------------------------------ siatki
def siatki(szybko):
    G = {}
    okr_t = [5, 10, 21]
    G['DW'] = [(dict(hist=h, krok=kr, lead=l, min_odstep=mo, n_regr=nr), ok)
               for ok in [21, 10, 7, 5] for h in [0, 1, 2] for kr in [5, 10, 15, 25] for l in [0, 20, 30, 45]
               for mo in [0, 15, 30] for nr in [2, 3] if not (ok == 21 and mo > 0)]
    G['AS'] = [(dict(hist=h, krok=15, lead_g=lg, lead_d=ld), ok) for ok in [21, 10] for h in [0, 1] for lg in [20, 30, 45, 60] for ld in [0, 10, 20, 30] if lg != ld]
    G['GS'] = [(dict(hist=h, krok=kr, odchyl=o, lead=l), ok) for ok in [21, 10] for h in [0, 1] for kr in [5, 10, 15] for o in [2, 3, 4] for l in [0, 30]]
    G['MO'] = [(dict(hist=h, krok=kr, wsp=w, maks=m, lead=l), ok) for ok in [21, 10] for h in [0, 1] for kr in [5, 10] for w in [1.5, 2.0] for m in [3, 6] for l in [0, 30]]
    G['FZ'] = [(dict(hist=h, odchyl=o, krok=kr, r=r, tab=tb, lead=l), ok) for ok in [21, 10, 5] for h in [0, 1] for o in [3] for kr in [5, 10, 15]
               for r in [0.5, 1.0, 2.0] for tb in 'ABC' for l in [0, 20]]
    G['PI'] = [(dict(Kp=kp, Ki=ki, min_ruch=mr, lead=l), ok) for ok in okr_t for kp in [1, 2, 4, 8, 12] for ki in [0.05, 0.1, 0.2, 0.4]
               for mr in [2, 4, 8] for l in [0, 20, 30]]
    G['PD'] = [(dict(Kp=kp, Ki=ki, Kd=kd, min_ruch=mr), ok) for ok in okr_t for kp in [2, 4, 8] for ki in [0.1, 0.2, 0.4] for kd in [1, 2, 4, 8] for mr in [2, 4]]
    G['MD'] = [(dict(Kc=kc, Ki=ki, min_ruch=mr, lead=l, n_regr=nr), ok) for ok in okr_t for kc in [0.01, 0.02, 0.04, 0.08] for ki in [0, 0.001, 0.003]
               for mr in [2, 4, 8] for l in [0, 20] for nr in [2, 3]]
    G['MP'] = [(dict(H=H, lam=lam, min_ruch=mr), ok) for ok in [10, 21] for H in [30, 45, 60, 90] for lam in [0.0005, 0.002, 0.01] for mr in [3, 6]]
    G['PW'] = [(dict(P=P, Kp=kp, Ki=ki, lead=l), 1) for P in [10, 20, 30] for kp in [0.04, 0.08, 0.16] for ki in [0.002, 0.004, 0.008] for l in [0, 20]]
    G['SP'] = [(dict(Kp=kp, Ki=ki, Kin=kin, okres_zew=oz, min_ruch=mr), 1) for kp in [0.01, 0.02, 0.04] for ki in [0.0005, 0.0015, 0.004]
               for kin in [10, 20, 40] for oz in [5, 10, 21] for mr in [2, 4]]
    G['WN'] = [(dict(hist=h, krok=15, lead=l, boost=b, krok_n=kn), ok) for ok in [21, 10] for h in [0, 1] for l in [0, 30] for b in [0.3, 0.6] for kn in [0.25, 0.5]]
    if szybko:
        for n in G: G[n] = G[n][::6] or G[n][:1]
    return G

OPIS = dict(DW="dwustan 3.58.29", AS="dwustan, asym. wyprzedzenie", GS="dwustan 3-progowy", MO="dwustan momentum", FZ="tablica rozmyta",
            PI="PI na otwarciu", PD="PID na otwarciu", MD="modelowy", MP="MPC-lite", PW="PWM klapy", SP="[sprzęt] czujnik spalin", WN="[sprzęt] nadmuch")

def opis(rodz, cfg, okres):
    s = ", ".join("%s=%s" % (k, v) for k, v in cfg.items() if v not in (0, 0.0, None, False) or k in ('hist',))
    if okres != 21 and rodz not in ('PW', 'SP'): s += ", co %d min" % okres
    return "%s | %s" % (OPIS[rodz], s)

# ------------------------------------------------------------------ Nelder-Mead
CIAGLE = dict(DW=['krok', 'lead'], AS=['lead_g', 'lead_d', 'krok'], PI=['Kp', 'Ki', 'min_ruch', 'lead'], PD=['Kp', 'Ki', 'Kd', 'min_ruch'],
              MD=['Kc', 'Ki', 'min_ruch', 'lead'], FZ=['krok', 'r', 'lead'], MP=['lam', 'min_ruch'], GS=['krok', 'odchyl', 'lead'],
              MO=['krok', 'wsp'], WN=['krok', 'lead', 'krok_n'], SP=['Kp', 'Ki', 'Kin'], PW=['Kp', 'Ki'])
PRZYP_OPT = [("nominalnie", {}, 50.0, None), ("moc +40 %", dict(a=15.3), 50.0, None), ("ogień wolniejszy (tau 30)", dict(tau=30.0), 50.0, None),
             ("start przegrzany 62 °C", {}, 62.0, None), ("czujnik szumi 1,0 K", {}, 50.0, dict(szum=1.0))]

def _cel_opt(a):
    rodz, cfg, okres, (tn, m, T0, sn) = a
    return ocen(rodz, cfg, okres, seeds=range(3), model=m or None, T0=T0, sn=sn)['rms']

def optymalizuj(rodz, cfg, okres, pool, maxfev=60):
    from scipy.optimize import minimize
    nazwy = [n for n in CIAGLE.get(rodz, []) if n in cfg and isinstance(cfg[n], (int, float))]
    if not nazwy: return cfg, None
    x0 = np.array([float(cfg[n]) for n in nazwy]); skala = np.where(x0 == 0, 1.0, np.abs(x0))
    def f(x):
        c = dict(cfg)
        for n, v, s0 in zip(nazwy, x, skala):
            v = float(v) * s0
            if n in ('H',): v = int(round(v))
            c[n] = max(0.0, v)
        if 'min_ruch' in c: c['min_ruch'] = max(0.5, c['min_ruch'])
        if 'wsp' in c: c['wsp'] = max(1.0, c['wsp'])
        return float(np.mean(pool.map(_cel_opt, [(rodz, c, okres, p) for p in PRZYP_OPT]))), c
    best = [None, None]
    def g(x):
        v, c = f(x)
        if best[0] is None or v < best[0]: best[0], best[1] = v, c
        return v
    minimize(g, np.ones(len(nazwy)), method='Nelder-Mead', options=dict(maxfev=maxfev, xatol=0.02, fatol=0.005, initial_simplex=None))
    return best[1], best[0]

# ------------------------------------------------------------------ main
def main():
    szybko = '--szybko' in sys.argv
    t0 = time.time()
    G = siatki(szybko)
    zad = [(r, c, o) for r, lst in G.items() for c, o in lst]
    print("ETAP 1 – %d konfiguracji w %d strukturach × 12 dób = %d symulacji" % (len(zad), len(G), 12 * len(zad)))
    with Pool() as pool: w1 = pool.map(_j1, zad, chunksize=4)
    print("(%.0f s)" % (time.time() - t0))
    fin = []
    for rodz in G:
        ws = sorted([w for w in w1 if w[0] == rodz], key=lambda w: w[3]['rms'])
        print("\n== %s – %s (%d konfiguracji)" % (rodz, OPIS[rodz], len(ws)))
        print("   %-78s %5s %6s %5s %5s %5s" % ("nastawy", "RMS", "w±2K%", "min", "max", "ruchy"))
        for w in ws[:4]:
            r = w[3]; print("   %-78s %5.2f %6.0f %5.1f %5.1f %5.0f" % (opis(*w[:3])[len(OPIS[rodz]) + 3:][:78], r['rms'], r['pas'], r['min'], r['max'], r['ruchy']))
        # najlepszy bez limitu + najlepszy z ruchami ≤ 25 (oszczędny)
        fin.append(ws[0][:3])
        osz = [w for w in ws if w[3]['ruchy'] <= 25]
        if osz and osz[0][:3] != ws[0][:3]: fin.append(osz[0][:3])
        if rodz == 'DW':
            fin.append(('DW', dict(hist=1, krok=15, lead=0), 21))      # czyste 3.58.29 K3
            fin.append(('DW', dict(hist=1, krok=15, lead=30), 21))     # K3 + predykcja 30
    # ---- Nelder-Mead dla 4 najlepszych struktur (po jednym kandydacie)
    print("\nETAP 1b – Nelder–Mead (5 przypadków × 3 ziarna × 2 scenariusze na ewaluację)")
    kand = sorted(fin, key=lambda f: next(w[3]['rms'] for w in w1 if w[:3] == f) if any(w[:3] == f for w in w1) else 9)[:4]
    with Pool() as pool:
        for rodz, cfg, okres in kand:
            c2, v = optymalizuj(rodz, cfg, okres, pool, maxfev=20 if szybko else 70)
            if c2 is not None and c2 != cfg:
                fin.append((rodz, c2, okres)); print("   %s → %s  (cel %.3f, %.0f s)" % (opis(rodz, cfg, okres)[:60], {k: (round(v2, 4) if isinstance(v2, float) else v2) for k, v2 in c2.items()}, v, time.time() - t0))
    # ---- etap 2
    fin = list(dict.fromkeys((r, tuple(sorted(c.items())), o) for r, c, o in fin))
    fin = [(r, dict(c), o) for r, c, o in fin]
    nazwy = ["#%02d %s" % (i + 1, opis(r, c, o)) for i, (r, c, o) in enumerate(fin)]
    zad2 = [(n, r, c, o, t) for n, (r, c, o) in zip(nazwy, fin) for t in TESTY]
    print("\nETAP 2 – odporność: %d finalistów × 12 przypadków × 12 dób = %d symulacji" % (len(fin), 144 * len(fin)))
    with Pool() as pool: w2 = pool.map(_j2, zad2, chunksize=2)
    wyn = {}
    for n, tn, r in w2: wyn.setdefault(n, {})[tn] = r
    rank = []
    for n in nazwy:
        d = wyn[n]; rm = [d[t[0]]['rms'] for t in TESTY]
        rank.append(dict(n=n, rms=float(np.mean(rm)), rms_bez_slabego=float(np.mean([x for t, x in zip(TESTY, rm) if 'moc −40' not in t[0]])),
                         max=max(d[t[0]]['max'] for t in TESTY), min=min(d[t[0]]['min'] for t in TESTY),
                         pas=float(np.mean([d[t[0]]['pas'] for t in TESTY])), ruchy=float(np.mean([d[t[0]]['ruchy'] for t in TESTY])),
                         szum=d["czujnik szumi 1,0 K"]['rms'], slabe=d["moc −40 %"]['rms']))
    rank.sort(key=lambda r: r['rms'])
    print("\nRANKING ODPORNOŚCI (12 przypadków; RMS* = bez przypadku 'moc −40 %', którego żaden regulator bez nadmuchu nie utrzyma)")
    print("%-4s %-5s %-5s %-5s %-5s %-6s %-5s %-5s %-5s  %s" % ("lp", "RMS", "RMS*", "max", "min", "w±2K%", "ruchy", "szum", "−40%", "wariant"))
    for i, r in enumerate(rank):
        print("%-4d %-5.2f %-5.2f %-5.1f %-5.1f %-6.0f %-5.0f %-5.2f %-5.2f  %s" % (i + 1, r['rms'], r['rms_bez_slabego'], r['max'], r['min'], r['pas'], r['ruchy'], r['szum'], r['slabe'], r['n']))
    print("\nPARETO – najlepszy wariant przy budżecie ruchów serw na dobę (12 h symulacji ×2):")
    for lim in [20, 30, 45, 70, 120, 10**6]:
        c = [r for r in rank if r['ruchy'] * 2 <= lim]
        if c: print("   ≤ %4s ruchów/dobę: RMS %.2f  max %.1f  %s" % (lim if lim < 10**6 else "∞", c[0]['rms'], c[0]['max'], c[0]['n']))
    print("\nSZCZEGÓŁY – 10 najlepszych + baza K3")
    pok = [r['n'] for r in rank[:10]]
    for r in rank:
        if 'dwustan 3.58.29 | hist=1, krok=15' in r['n'] and r['n'] not in pok: pok.append(r['n'])
    print("%-28s" % "przypadek" + "".join(" %6s" % n[:3] for n in pok))
    for t in TESTY: print("%-28s" % t[0][:28] + "".join(" %6.2f" % wyn[n][t[0]]['rms'] for n in pok))
    print("%-28s" % "najgorsze max" + "".join(" %6.1f" % max(wyn[n][t[0]]['max'] for t in TESTY) for n in pok))
    print("%-28s" % "ruchy / 12 h" + "".join(" %6.0f" % np.mean([wyn[n][t[0]]['ruchy'] for t in TESTY]) for n in pok))
    for n in pok: print("  " + n)
    print("\nrazem %.0f s" % (time.time() - t0))

if __name__ == '__main__':
    main()
