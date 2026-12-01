#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Eksploracja 2 (01.12) – "sky is the limit": kilkanaście kolejnych rodzin regulatorów, w tym takie, które wymagają
timera serw, przycisku "dołożyłem", czujnika temperatury spalin, modelu kotła w firmware albo uczenia się w locie.
Każda rodzina ma siatkę nastaw (setki konfiguracji), 12 dób nominalnych na konfigurację, finaliści → 14 przypadków
odporności. Symulator krokowy co 1 min: regulator dostaje co minutę pomiar (z szumem) i sam decyduje, kiedy działać.

Rodziny (oznaczenia jak w wynikach):
  00 baza 3.58.29 K3                      – punkt odniesienia (decyzja przy postoju pompy, co 21 min)
  01 predykcja (z eksploracji 1)          – K3 + T + nachylenie·30 min, co 21 min
  02 predykcja kwadratowa                 – + przyspieszenie: T + v·L + ½·a·L²
  03 predykcja asymetryczna               – inne wyprzedzenie, gdy rośnie (zamykanie) i gdy spada (otwieranie)
  04 zdarzeniowy                          – pomiar co minutę (filtr), ruch gdy przewidywana T wyjdzie poza pasmo,
                                            minimalny odstęp między ruchami (osobno dla zamykania i otwierania)
  05 okres adaptacyjny                    – co 21 min blisko zadanej, co 5–10 min gdy daleko
  06 krok adaptacyjny (Rprop)             – po zmianie znaku błędu krok ÷2, przy tym samym znaku krok ×1.5
  07 PD przyrostowy                       – Δkąt = −(Kp·e + Kd·ė), ciągły (bez stałych kroków), co okres
  08 PID pozycyjny w stopniach            – kąt = baza − Kp·e − Ki·∫e − Kd·ė, ujemny kąt → syberek; anty-windup
  09 MPC-lite (model w firmware)          – co okres przegląda kandydatów kąta i wybiera ten, który wg modelu kotła
                                            trafi w zadaną za H min (model może być błędny – testy odporności)
  10 uczące się wyprzedzenie              – predykcja, której lead rośnie po przestrzale i maleje po niedostrzale
  11 przycisk "dołożyłem" (feedforward)   – K3+predykcja + natychmiastowe przymknięcie klapy o X° po sygnale dosypania
  12 czujnik spalin – kaskada             – zewn. pętla T → zadana moc ognia; wewn. pętla (co 3–5 min) klapa → moc
                                            (czujnik temp. spalin ≈ moc ognia z opóźnieniem 3 min + szum)
  13 czujnik spalin – predykcja z mocy    – jak 01, ale przewidywanie z aktualnej mocy ognia zamiast z nachylenia T
  14 PWM klapy (timer)                    – w każdym cyklu klapa część czasu na k_hi, resztę na k_lo; wypełnienie z PI
  15 kombinacje                           – najlepsze cechy razem (zdarzeniowy+Rprop, spaliny+zdarzeniowy, MPC co 7…)
Uruchomienie: python3 eksploracja2.py [--szybko]
"""
import sys, time, itertools, math
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from symulator import Kociol, PAR, u_of, a_klapy, d_syberka, k_z_powierzchni, s_z_przekroju
import eksploracja as ek

K_MAX, S_MIN = 36, 45
SCEN = [dict(zakl=0.15, szum=0.3), dict(zakl=0.30, szum=0.7)]

# ------------------------------------------------------------------ symulator krokowy
def uruchom2(reg, godzin=12, seed=0, T0=50.0, zakl=0.15, szum=0.3, model=None, skok=None, spalin_szum=0.03, spalin_tau=3.0):
    skok = {6 * 60: 0.30} if skok is None else skok
    kociol = Kociol(T0=T0, k0=reg.k, s0=reg.s, p=model, seed=seed, zakl=zakl, skok_paliwa=skok)
    rng = np.random.default_rng(seed + 1000)
    Fm = kociol.F
    T_h, k_h, s_h = [], [], []
    ruchy = 0
    for t in range(godzin * 60):
        Tm = kociol.T + rng.normal(0, szum)
        Fm += (kociol.F - Fm) / spalin_tau                       # czujnik spalin: moc ognia z opóźnieniem
        Fobs = Fm + rng.normal(0, spalin_szum)
        k0, s0 = reg.k, reg.s
        reg.tick(t, Tm, Fobs, dosypano=(t in skok and skok[t] > 0))
        if reg.k != k0 or reg.s != s0: ruchy += 1
        T = kociol.krok(reg.k, reg.s)
        T_h.append(T); k_h.append(reg.k); s_h.append(reg.s)
    T_h = np.array(T_h); oc = T_h[120:]
    return dict(T=T_h, k=np.array(k_h), s=np.array(s_h), rms=float(np.sqrt(np.mean((oc - 55) ** 2))),
                w_pasmie=float(np.mean(np.abs(oc - 55) <= 2) * 100), tmin=float(oc.min()), tmax=float(oc.max()), ruchy=ruchy)

# ------------------------------------------------------------------ wspólne
def pnk(proc, lo, hi): return lo + (hi - lo) * proc // 100

class Baza:
    """Semantyka serw 3.58.29 (zakres 36/45) + pomiar/filtr/nachylenie; klasy pochodne decydują KIEDY i ILE."""
    def __init__(self, zad=55, hist=1, skokK=33, skokS=10, odchyl=3, mnoznik=2, okres=21, alpha=1.0, k=180, s=90, **kw):
        self.zad, self.hist, self.odchyl, self.mn, self.okres, self.alpha = zad, hist, odchyl, mnoznik, okres, alpha
        self.kK = max(1, pnk(skokK, 0, K_MAX)); self.kS = max(1, pnk(skokS, 0, 90 - S_MIN))
        self.k, self.s = k, s
        self.Tf = None; self.Tprev = None; self.tprev = None; self.v = 0.0; self.vprev = 0.0; self.acc = 0.0
    def pomiar(self, t, Tm):
        self.Tf = Tm if self.Tf is None else self.alpha * Tm + (1 - self.alpha) * self.Tf
        return self.Tf
    def aktualizuj_nachylenie(self, t, T):          # K/h między kolejnymi decyzjami
        if self.Tprev is not None and t > self.tprev:
            v = (T - self.Tprev) * 60.0 / (t - self.tprev)
            self.acc = (v - self.v) * 60.0 / (t - self.tprev)
            self.v = v
        self.Tprev, self.tprev = T, t
    def zamknij(self, kK, kS):
        if self.k > 0: self.k = max(min(self.k, K_MAX) - kK, 0); return True
        if self.s > S_MIN: self.s = max(self.s - kS, S_MIN); return True
        return False
    def otworz(self, kK, kS):
        if self.s < 90: self.s = min(max(self.s, S_MIN) + kS, 90); return True
        if self.k < K_MAX: self.k = min(self.k + kK, K_MAX); return True
        return False
    def kroki(self, e):
        kK, kS = self.kK, self.kS
        if abs(e) > self.odchyl: kK = min(kK * self.mn, K_MAX); kS = min(kS * self.mn, 90 - S_MIN)
        return kK, kS
    def dwustanowo(self, e):
        kK, kS = self.kroki(e)
        if e > self.hist: self.zamknij(kK, kS)
        elif e < -self.hist: self.otworz(kK, kS)
    def czas_decyzji(self, t): return t % self.okres == 1
    def tick(self, t, Tm, Fm, dosypano=False):
        T = self.pomiar(t, Tm)
        if not self.czas_decyzji(t): return
        self.aktualizuj_nachylenie(t, T)
        self.decyzja(t, T, Fm)
    def decyzja(self, t, T, Fm): self.dwustanowo(T - self.zad)

class Predykcja(Baza):
    def __init__(self, lead=30, lead_dol=None, kwadrat=False, **kw):
        super().__init__(**kw); self.lead = lead; self.lead_dol = lead if lead_dol is None else lead_dol; self.kw = kwadrat
    def przewiduj(self):
        L = (self.lead if self.v >= 0 else self.lead_dol) / 60.0
        Te = self.Tf + self.v * L
        if self.kw: Te += 0.5 * self.acc * L * L
        return Te
    def decyzja(self, t, T, Fm): self.dwustanowo(self.przewiduj() - self.zad)

class Zdarzeniowy(Predykcja):
    """Co minutę: filtr EMA, nachylenie z okna, ruch gdy przewidywana T poza pasmem i minął odstęp."""
    def __init__(self, odstep_z=10, odstep_o=21, okno=10, **kw):
        super().__init__(**kw); self.oz, self.oo, self.okno = odstep_z, odstep_o, okno; self.hist_T = []; self.t_ost = -999
    def tick(self, t, Tm, Fm, dosypano=False):
        T = self.pomiar(t, Tm); self.hist_T.append(T)
        if len(self.hist_T) > self.okno + 1: self.hist_T.pop(0)
        if len(self.hist_T) >= 3:
            n = len(self.hist_T); x = np.arange(n); self.v = float(np.polyfit(x, self.hist_T, 1)[0]) * 60.0
        e = self.przewiduj() - self.zad
        kK, kS = self.kroki(e)
        if e > self.hist and t - self.t_ost >= self.oz:
            if self.zamknij(kK, kS): self.t_ost = t
        elif e < -self.hist and t - self.t_ost >= self.oo:
            if self.otworz(kK, kS): self.t_ost = t

class OkresAdaptacyjny(Predykcja):
    def __init__(self, okres_szybki=7, **kw): super().__init__(**kw); self.osz = okres_szybki; self.t_ost = -999; self.daleko = False
    def czas_decyzji(self, t):
        okr = self.osz if self.daleko else self.okres
        return t - self.t_ost >= okr
    def decyzja(self, t, T, Fm):
        self.t_ost = t; e = self.przewiduj() - self.zad; self.daleko = abs(e) > self.odchyl
        self.dwustanowo(e)

class Rprop(Predykcja):
    def __init__(self, krok0=11, mnoz=1.5, dziel=0.5, kmin=2, **kw):
        super().__init__(**kw); self.krok = krok0; self.mz, self.dz, self.kmin = mnoz, dziel, kmin; self.znak = 0
    def decyzja(self, t, T, Fm):
        e = self.przewiduj() - self.zad
        z = 1 if e > self.hist else (-1 if e < -self.hist else 0)
        if z == 0: self.znak = 0; return
        if z == self.znak: self.krok = min(self.krok * self.mz, K_MAX)
        elif self.znak != 0: self.krok = max(self.krok * self.dz, self.kmin)
        self.znak = z
        kK = int(round(self.krok)); kS = max(1, int(round(self.krok * (90 - S_MIN) / K_MAX)))
        if z > 0: self.zamknij(kK, kS)
        else: self.otworz(kK, kS)

def ustaw_u(reg, k_ciagly):
    """Ciągła 'pozycja' w stopniach klapy: 0..K_MAX = klapa (syberek 90); poniżej 0 = klapa 0, syberek 90→S_MIN."""
    if k_ciagly >= 0:
        reg.k = int(round(min(k_ciagly, K_MAX))); reg.s = 90
    else:
        reg.k = 0; reg.s = int(round(max(S_MIN, 90 + k_ciagly * (90 - S_MIN) / K_MAX)))

class PDprzyrostowy(Predykcja):
    def __init__(self, Kp=4.0, Kd=1.0, martwa=0.5, min_ruch=2, **kw):
        super().__init__(**kw); self.Kp, self.Kd, self.martwa, self.min_ruch = Kp, Kd, martwa, min_ruch
        self.x = float(min(kw.get('k', 180), K_MAX))
    def decyzja(self, t, T, Fm):
        e = T - self.zad
        if abs(e) < self.martwa and abs(self.v) < 0.5: return
        d = -(self.Kp * e + self.Kd * self.v)
        if abs(d) < self.min_ruch: return
        self.x = max(-K_MAX, min(K_MAX, self.x + d)); ustaw_u(self, self.x)

class PIDpozycyjny(Baza):
    def __init__(self, Kp=4.0, Ki=0.3, Kd=1.0, min_ruch=2, **kw):
        super().__init__(**kw); self.Kp, self.Ki, self.Kd, self.min_ruch = Kp, Ki, Kd, min_ruch; self.I = float(min(kw.get('k', 180), K_MAX)); self.x = self.I
    def decyzja(self, t, T, Fm):
        e = T - self.zad
        self.I -= self.Ki * e * (self.okres / 21.0)
        self.I = max(-K_MAX, min(K_MAX, self.I))
        x = self.I - self.Kp * e - self.Kd * self.v
        x = max(-K_MAX, min(K_MAX, x))
        if abs(x - self.x) >= self.min_ruch or x in (-K_MAX, K_MAX): self.x = x; ustaw_u(self, x)

class MPClite(Baza):
    """Model kotła w firmware (może być błędny). Co okres: dla kandydatów pozycji symuluje H minut i wybiera
    najlepszą wg |T(H) − zad| + kara·|zmiana|. Stan ognia F estymowany z nachylenia T."""
    def __init__(self, H=40, kara=0.02, par=None, krok_kand=3, **kw):
        super().__init__(**kw); self.H, self.kara, self.par, self.kk = H, kara, dict(PAR, **(par or {})), krok_kand
        self.x = float(min(kw.get('k', 180), K_MAX)); self.F = None
    def decyzja(self, t, T, Fm):
        p = self.par
        # estymata mocy ognia z dynamiki: dT/dt = a F − b (T − Tref)
        F_est = (self.v + p['b'] * (T - p['Tref'])) / p['a']
        F_est = max(0.0, min(1.5, F_est))
        self.F = F_est if self.F is None else 0.5 * self.F + 0.5 * F_est
        best, bx = None, self.x
        for x in np.arange(-K_MAX, K_MAX + 0.1, self.kk):
            k, s = (x, 90) if x >= 0 else (0, 90 + x * (90 - S_MIN) / K_MAX)
            u = u_of(k, s, p); Tt, Ft = T, self.F
            for _ in range(self.H):
                Ft += (u - Ft) / p['tau']; Tt += (p['a'] * Ft - p['b'] * (Tt - p['Tref'])) / 60.0
            koszt = abs(Tt - self.zad) + self.kara * abs(x - self.x)
            if best is None or koszt < best: best, bx = koszt, x
        if abs(bx - self.x) >= 2 or bx in (-K_MAX, K_MAX):
            self.x = bx; ustaw_u(self, bx)

class UczaceLead(Predykcja):
    def __init__(self, lead0=20, d_lead=5, lead_min=5, lead_max=90, prog=1.0, **kw):
        super().__init__(lead=lead0, **kw); self.dl, self.lmin, self.lmax, self.prog = d_lead, lead_min, lead_max, prog
        self.faza = 0; self.ekstr = None
    def decyzja(self, t, T, Fm):
        e = T - self.zad
        # obserwuj przestrzały: po przejściu przez zadaną zapamiętaj ekstremum; gdy wraca – oceń
        if self.faza == 0 and abs(e) > self.hist: self.faza = 1 if e > 0 else -1; self.ekstr = e
        elif self.faza != 0:
            if self.faza * e > self.faza * self.ekstr: self.ekstr = e
            if self.faza * e < 0:                                   # wrócił przez zadaną
                if abs(self.ekstr) > self.prog: self.lead = min(self.lead + self.dl, self.lmax)
                else: self.lead = max(self.lead - self.dl, self.lmin)
                self.faza = 0
        self.lead_dol = self.lead
        self.dwustanowo(self.przewiduj() - self.zad)

class Dolozylem(Predykcja):
    def __init__(self, przymknij=10, **kw): super().__init__(**kw); self.ff = przymknij
    def tick(self, t, Tm, Fm, dosypano=False):
        if dosypano:
            self.k = max(0, min(self.k, K_MAX) - self.ff)
        super().tick(t, Tm, Fm)

class KaskadaSpalin(Baza):
    """Zewnętrzna pętla (co okres): F_zad += Ki·(zad − T_przewidywana). Wewnętrzna (co okres_w): klapa ± G·(F_zad − F_mierz)."""
    def __init__(self, Ki=0.02, G=30.0, okres_w=5, lead=20, min_ruch=2, **kw):
        super().__init__(**kw); self.Ki, self.G, self.ow, self.lead, self.min_ruch = Ki, G, okres_w, lead, min_ruch
        self.Fz = None; self.x = float(min(kw.get('k', 180), K_MAX)); self.Fm = None
    def tick(self, t, Tm, Fm, dosypano=False):
        T = self.pomiar(t, Tm); self.Fm = Fm if self.Fm is None else 0.7 * self.Fm + 0.3 * Fm
        if self.Fz is None: self.Fz = Fm
        if t % self.okres == 1:
            self.aktualizuj_nachylenie(t, T)
            Te = T + self.v * self.lead / 60.0
            self.Fz = max(0.0, min(1.0, self.Fz + self.Ki * (self.zad - Te)))
        if t % self.ow == 1:
            d = self.G * (self.Fz - self.Fm)
            if abs(d) >= self.min_ruch:
                self.x = max(-K_MAX, min(K_MAX, self.x + d)); ustaw_u(self, self.x)

class PredykcjaZmocy(Baza):
    """Przewidywanie z mocy ognia: dT/dt ≈ a·F − b·(T − Tref) (parametry w firmware), horyzont L."""
    def __init__(self, lead=30, par=None, **kw):
        super().__init__(**kw); self.lead = lead; self.par = dict(PAR, **(par or {}))
    def decyzja(self, t, T, Fm):
        p = self.par
        dT = p['a'] * Fm - p['b'] * (T - p['Tref'])
        self.dwustanowo(T + dT * self.lead / 60.0 - self.zad)

class PWM(Baza):
    """Timer: w każdym cyklu `okres` klapa stoi `wyp` części czasu na k_hi, resztę na k_lo. Wypełnienie z PI + predykcja."""
    def __init__(self, k_lo=0, k_hi=36, Kp=0.08, Ki=0.04, lead=20, **kw):
        super().__init__(**kw); self.klo, self.khi, self.Kp, self.Ki, self.lead = k_lo, k_hi, Kp, Ki, lead; self.wyp = 0.5; self.e_prev = None
    def tick(self, t, Tm, Fm, dosypano=False):
        T = self.pomiar(t, Tm)
        faza = t % self.okres
        if faza == 1:
            self.aktualizuj_nachylenie(t, T)
            e = self.zad - (T + self.v * self.lead / 60.0)
            if self.e_prev is None: self.e_prev = e
            self.wyp = max(0.0, min(1.0, self.wyp + self.Kp * (e - self.e_prev) + self.Ki * e)); self.e_prev = e
        self.s = 90
        self.k = self.khi if faza < self.wyp * self.okres else self.klo

class ZdarzeniowyZmocy(Zdarzeniowy):
    """Zdarzeniowy, ale przewidywanie z mocy ognia (czujnik spalin): dT/dt ≈ a·F − b·(T − Tref)."""
    def __init__(self, par=None, **kw): super().__init__(**kw); self.par = dict(PAR, **(par or {})); self.Fo = None
    def tick(self, t, Tm, Fm, dosypano=False):
        self.Fo = Fm if self.Fo is None else 0.7 * self.Fo + 0.3 * Fm
        super().tick(t, Tm, Fm, dosypano)
    def przewiduj(self):
        p = self.par
        return self.Tf + (p['a'] * self.Fo - p['b'] * (self.Tf - p['Tref'])) * self.lead / 60.0

class ZdarzeniowyRprop(Zdarzeniowy):
    def __init__(self, krok0=11, mnoz=1.5, dziel=0.5, kmin=2, **kw):
        super().__init__(**kw); self.krok = krok0; self.mz, self.dz, self.kmin = mnoz, dziel, kmin; self.znak = 0
    def kroki(self, e):
        z = 1 if e > self.hist else (-1 if e < -self.hist else 0)
        if z != 0 and z != self.znak and self.znak != 0: self.krok = max(self.krok * self.dz, self.kmin)
        return int(round(self.krok)), max(1, int(round(self.krok * (90 - S_MIN) / K_MAX)))
    def zamknij(self, kK, kS):
        r = super().zamknij(kK, kS)
        if r: self.krok = min(self.krok * self.mz, K_MAX) if self.znak == 1 else self.krok; self.znak = 1
        return r
    def otworz(self, kK, kS):
        r = super().otworz(kK, kS)
        if r: self.krok = min(self.krok * self.mz, K_MAX) if self.znak == -1 else self.krok; self.znak = -1
        return r

class ZdarzeniowyDolozylem(Zdarzeniowy):
    def __init__(self, przymknij=8, **kw): super().__init__(**kw); self.ff = przymknij
    def tick(self, t, Tm, Fm, dosypano=False):
        if dosypano: self.k = max(0, min(self.k, K_MAX) - self.ff); self.t_ost = t
        super().tick(t, Tm, Fm)

class MPCzdarzeniowy(MPClite):
    """MPC-lite liczony co minutę, ale ruch tylko gdy zmiana ≥ prog i minął odstęp."""
    def __init__(self, odstep=10, prog=4, **kw): super().__init__(**kw); self.od, self.prog = odstep, prog; self.t_ost = -999; self.okres = 1
    def czas_decyzji(self, t): return t % 3 == 1
    def decyzja(self, t, T, Fm):
        xs = self.x
        self.alpha_old = None
        super().decyzja(t, T, Fm)
        if self.x != xs:
            if t - self.t_ost < self.od or abs(self.x - xs) < self.prog: self.x = xs; ustaw_u(self, xs)
            else: self.t_ost = t

# ------------------------------------------------------------------ rodziny
B = dict(hist=1, skokK=33, skokS=10, odchyl=3, mnoznik=2)

def rodziny(szybko):
    R = {}
    R['00 baza 3.58.29 K3'] = [(Baza, dict(B))]
    R['01 predykcja 30 (ekspl. 1)'] = [(Predykcja, dict(B, lead=l)) for l in [20, 30, 45]]
    R['02 predykcja kwadratowa'] = [(Predykcja, dict(B, lead=l, kwadrat=True, hist=h, alpha=a)) for l in [15, 20, 30, 45] for h in [1, 2] for a in [1.0, 0.6]]
    R['03 predykcja asymetryczna'] = [(Predykcja, dict(B, lead=lg, lead_dol=ld, hist=h)) for lg in [20, 30, 45, 60] for ld in [0, 10, 20, 30, 45] for h in [0, 1, 2] if lg != ld]
    R['04 zdarzeniowy'] = [(Zdarzeniowy, dict(B, lead=l, hist=h, odstep_z=oz, odstep_o=oo, okno=ok, alpha=a, skokK=sk))
                           for l in [10, 20, 30] for h in [1, 2] for oz in [5, 10, 15] for oo in [10, 21, 30] for ok in [10, 20] for a in [0.3, 0.6] for sk in [20, 33]]
    R['05 okres adaptacyjny'] = [(OkresAdaptacyjny, dict(B, lead=l, okres_szybki=os, odchyl=o, skokK=sk)) for l in [0, 20, 30] for os in [5, 7, 10] for o in [2, 3, 4] for sk in [20, 33]]
    R['06 krok adaptacyjny (Rprop)'] = [(Rprop, dict(B, lead=l, krok0=k0, mnoz=m, dziel=d, hist=h)) for l in [0, 20, 30] for k0 in [6, 11, 18] for m in [1.3, 1.5, 2.0] for d in [0.5, 0.7] for h in [1, 2]]
    R['07 PD przyrostowy'] = [(PDprzyrostowy, dict(B, Kp=kp, Kd=kd, martwa=m, okres=ok, lead=0, min_ruch=mr)) for kp in [1, 2, 4, 6, 10] for kd in [0, 1, 2, 4] for m in [0.3, 0.7] for ok in [7, 14, 21] for mr in [2, 4, 6]]
    R['08 PID pozycyjny'] = [(PIDpozycyjny, dict(B, Kp=kp, Ki=ki, Kd=kd, okres=ok)) for kp in [2, 4, 8, 12] for ki in [0.2, 0.5, 1.0, 2.0] for kd in [0, 2, 4, 8] for ok in [7, 14, 21]]
    R['09 MPC-lite'] = [(MPClite, dict(B, H=H, kara=kr, okres=ok)) for H in [20, 30, 40, 60, 90] for kr in [0.0, 0.01, 0.02, 0.05, 0.1] for ok in [7, 14, 21]]
    R['10 uczące się wyprzedzenie'] = [(UczaceLead, dict(B, lead0=l0, d_lead=dl, prog=pr, hist=h)) for l0 in [10, 20, 30] for dl in [3, 5, 10] for pr in [0.5, 1.0, 1.5] for h in [1, 2]]
    R['11 przycisk dołożyłem'] = [(Dolozylem, dict(B, lead=l, przymknij=x)) for l in [0, 30] for x in [4, 8, 12, 16, 24, 36]]
    R['12 spaliny – kaskada'] = [(KaskadaSpalin, dict(B, Ki=ki, G=g, okres_w=ow, lead=l)) for ki in [0.01, 0.02, 0.04, 0.08] for g in [15, 30, 60, 100] for ow in [3, 5, 7] for l in [0, 20]]
    R['13 spaliny – predykcja z mocy'] = [(PredykcjaZmocy, dict(B, lead=l, hist=h, okres=ok, skokK=sk)) for l in [15, 20, 30, 45, 60] for h in [1, 2] for ok in [7, 14, 21] for sk in [20, 33]]
    R['14 PWM klapy (timer)'] = [(PWM, dict(B, k_hi=kh, Kp=kp, Ki=ki, okres=ok, lead=l)) for kh in [24, 36] for kp in [0.04, 0.08, 0.15] for ki in [0.02, 0.04, 0.08] for ok in [10, 21] for l in [0, 20]]
    R['15 kombinacje'] = (
        [(ZdarzeniowyZmocy, dict(B, lead=l, hist=h, odstep_z=oz, odstep_o=oo, okno=20, alpha=a, skokK=20)) for l in [10, 15, 20, 30] for h in [1, 2] for oz in [5, 10, 15] for oo in [10, 21] for a in [0.3, 0.6]] +
        [(ZdarzeniowyRprop, dict(B, lead=l, hist=h, odstep_z=oz, odstep_o=oo, okno=20, alpha=0.6, krok0=k0, mnoz=m, dziel=d)) for l in [20, 30] for h in [1, 2] for oz in [5, 10] for oo in [10, 21] for k0 in [6, 11] for m in [1.3, 1.5] for d in [0.5, 0.7]] +
        [(ZdarzeniowyDolozylem, dict(B, lead=l, hist=h, odstep_z=10, odstep_o=oo, okno=20, alpha=0.6, skokK=20, przymknij=x)) for l in [20, 30] for h in [1, 2] for oo in [10, 21] for x in [4, 8, 12, 18]] +
        [(MPCzdarzeniowy, dict(B, H=H, kara=kr, odstep=od, prog=pr)) for H in [20, 30, 40] for kr in [0.0, 0.02] for od in [5, 10, 15] for pr in [3, 5]])
    if szybko:
        for n in R: R[n] = R[n][::6] or R[n]
    return R

TESTY = [("nominalnie", {}, 50.0, 180, {}),
         ("klapa nasyca się przy 35°", dict(k_sat=35.0), 50.0, 180, {}),
         ("klapa nasyca się przy 60°", dict(k_sat=60.0), 50.0, 180, {}),
         ("moc +40 %", dict(a=15.3), 50.0, 180, {}),
         ("moc +80 %", dict(a=19.6), 50.0, 180, {}),
         ("moc −40 %", dict(a=6.5), 50.0, 180, {}),
         ("ogień wolniejszy (tau 30)", dict(tau=30.0), 50.0, 180, {}),
         ("przeciek klapy 0,60", dict(leak=0.60), 50.0, 180, {}),
         ("start przegrzany 62 °C", {}, 62.0, 180, {}),
         ("start zimny 45 °C, klapa 0", {}, 45.0, 0, {}),
         ("czujnik szumi 1,0 K", {}, 50.0, 180, dict(szum=1.0)),
         ("zakłócenia ±45 %", {}, 50.0, 180, dict(zakl=0.45)),
         ("paliwo wypala się (−40 %/12 h)", {}, 50.0, 180, dict(skok={t: -0.40 / 720 for t in range(720)})),
         ("dwa dosypania (+30 % o 4 h i 8 h)", {}, 50.0, 180, dict(skok={240: 0.30, 480: 0.30}))]

def ocen(kl, cfg, model=None, T0=50.0, k0=180, nadp=None, seeds=range(6)):
    rms, pas, mx, mn, ru = [], [], [], [], []
    for sc in SCEN:
        sc = dict(sc, **(nadp or {}))
        for sd in seeds:
            r = uruchom2(kl(k=k0, **cfg), seed=sd, T0=T0, model=model, **sc)
            rms.append(r['rms']); pas.append(r['w_pasmie']); mx.append(r['tmax']); mn.append(r['tmin']); ru.append(r['ruchy'])
    return dict(rms=float(np.mean(rms)), pas=float(np.mean(pas)), max=float(np.max(mx)), min=float(np.min(mn)), ruchy=float(np.mean(ru)))

def _job(a):
    rodz, kl, cfg = a
    return (rodz, kl, cfg, ocen(kl, cfg))
def _job_odp(a):
    nazwa, kl, cfg, (tn, model, T0, k0, nadp) = a
    return (nazwa, tn, ocen(kl, cfg, model=model or None, T0=T0, k0=k0, nadp=nadp))

def opis(cfg):
    cz = []
    for kl, v in cfg.items():
        if kl in B and B[kl] == v: continue
        if kl == 'okres' and v == 21: continue
        if v in (None, False) or (kl == 'alpha' and v == 1.0): continue
        cz.append("%s=%s" % (kl, v))
    return ", ".join(cz) or "(K3)"

def main():
    szybko = '--szybko' in sys.argv
    t0 = time.time()
    R = rodziny(szybko)
    zad = [(rodz, kl, cfg) for rodz, lst in R.items() for kl, cfg in lst]
    print("ETAP 1 – %d konfiguracji × 12 dób = %d symulacji" % (len(zad), 12 * len(zad)))
    with Pool() as pool: w1 = pool.map(_job, zad, chunksize=4)
    print("(%.0f s)" % (time.time() - t0))
    fin = []
    for rodz in R:
        ws = sorted([w for w in w1 if w[0] == rodz], key=lambda w: w[3]['rms'])
        print("\n== %s (%d konfiguracji)" % (rodz, len(ws)))
        print("   %-74s %5s %6s %5s %5s %5s" % ("nastawy (poza K3)", "RMS", "w±2K%", "min", "max", "ruchy"))
        for w in ws[:4]:
            r = w[3]; print("   %-74s %5.2f %6.0f %5.1f %5.1f %5.0f" % (opis(w[2])[:74], r['rms'], r['pas'], r['min'], r['max'], r['ruchy']))
        if len(ws) > 4:
            r = ws[-1][3]; print("   %-74s %5.2f %6.0f %5.1f %5.1f %5.0f" % (("najgorsza: " + opis(ws[-1][2]))[:74], r['rms'], r['pas'], r['min'], r['max'], r['ruchy']))
        # do finału: najlepsza + najlepsza "oszczędna" (≤ 30 ruchów), jeśli inna
        fin.append((rodz, ws[0][1], ws[0][2]))
        osz = [w for w in ws if w[3]['ruchy'] <= 30 and w[3]['rms'] < 2.0]
        if osz and osz[0] is not ws[0]: fin.append((rodz + " [≤30 ruchów]", osz[0][1], osz[0][2]))
    # ---- odporność
    nazwy = ["%s | %s" % (rodz, opis(cfg)) for rodz, kl, cfg in fin]
    zad3 = [(n, kl, cfg, t) for n, (rodz, kl, cfg) in zip(nazwy, fin) for t in TESTY]
    print("\nETAP 2 – odporność: %d finalistów × %d przypadków × 12 dób = %d symulacji" % (len(fin), len(TESTY), 12 * len(zad3)))
    with Pool() as pool: w3 = pool.map(_job_odp, zad3, chunksize=2)
    wyn = {}
    for n, tn, r in w3: wyn.setdefault(n, {})[tn] = r
    rank = []
    for n in nazwy:
        d = wyn[n]; rmsy = [d[t[0]]['rms'] for t in TESTY]
        rank.append((float(np.mean(rmsy)), float(max(d[t[0]]['max'] for t in TESTY)), float(min(d[t[0]]['min'] for t in TESTY)),
                     float(np.mean([d[t[0]]['pas'] for t in TESTY])), float(np.mean([d[t[0]]['ruchy'] for t in TESTY])), n))
    rank.sort()
    print("\nRANKING ODPORNOŚCI (średnia RMS z %d przypadków; max/min = najgorsze; ruchy = średnio na 12 h)" % len(TESTY))
    print("%-4s %-6s %-5s %-5s %-6s %-5s  %s" % ("lp", "RMS", "max", "min", "w±2K%", "ruchy", "wariant"))
    for i, (rms, mx, mn, pas, ru, n) in enumerate(rank):
        print("%-4d %-6.2f %-5.1f %-5.1f %-6.0f %-5.0f  %s" % (i + 1, rms, mx, mn, pas, ru, n))
    print("\nRANKING Z KARĄ ZA ZUŻYCIE SERW (RMS + 0,005·ruchy, czyli 100 ruchów/12 h = +0,5 K)")
    rank2 = sorted(rank, key=lambda r: r[0] + 0.005 * r[4])
    for i, (rms, mx, mn, pas, ru, n) in enumerate(rank2[:15]):
        print("%-4d %-6.2f (RMS %4.2f, ruchy %3.0f)  %s" % (i + 1, rms + 0.005 * ru, rms, ru, n))
    print("\nSZCZEGÓŁY (RMS w każdym przypadku) – 10 najlepszych wg odporności + baza")
    sel = [r[5] for r in rank[:10]]
    baza = [n for n in nazwy if n.startswith('00')][0]
    if baza not in sel: sel.append(baza)
    print("%-32s" % "przypadek" + "".join(" #%-5d" % (i + 1) for i in range(len(sel))))
    for t in TESTY:
        print("%-32s" % t[0][:32] + "".join(" %6.2f" % wyn[n][t[0]]['rms'] for n in sel))
    print("%-32s" % "najgorsze max" + "".join(" %6.1f" % max(wyn[n][t[0]]['max'] for t in TESTY) for n in sel))
    print("%-32s" % "ruchy (śr.)" + "".join(" %6.0f" % np.mean([wyn[n][t[0]]['ruchy'] for t in TESTY]) for n in sel))
    for i, n in enumerate(sel): print("  #%d %s" % (i + 1, n))
    print("\nrazem %.0f s" % (time.time() - t0))

if __name__ == '__main__':
    main()
