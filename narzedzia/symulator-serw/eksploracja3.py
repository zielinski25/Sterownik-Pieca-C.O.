#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Eksploracja 3 (01.12) – wokół zwycięzcy rundy 2 (regulator zdarzeniowy) + nowe scenariusze + "sky is the limit":
  Z0  zdarzeniowy (zwycięzca rundy 2)                      – odniesienie
  Z1  zdarzeniowy + krok proporcjonalny do przewidywanego błędu
  Z2  zdarzeniowy + odstęp zależny od błędu (krótszy, gdy daleko)
  Z3  zdarzeniowy + filtr alfa-beta (estymata T i nachylenia bez okna)
  Z4  zdarzeniowy + kompensacja własnych ruchów ("Smith"): przewidywanie uwzględnia skutek ruchów, których
      piec jeszcze nie pokazał (ogień nadąża ~10 min) – z celowo błędnym wzmocnieniem ×0,5 / ×1,5 w testach
  Z5  zdarzeniowy + dwa horyzonty (30 i 60 min; zamykaj, gdy którykolwiek przewiduje wyjście z pasma)
  Z6  zdarzeniowy z pozycją docelową (PD: cel = pozycja − Kp·błąd_przew.), ruch min 3°, odstęp
  Z7  zdarzeniowy + ochrona przed zamrożonym czujnikiem (brak zmian odczytu > N min → nie ruszaj)
  Z8  zdarzeniowy strojony ODPORNOŚCIOWO (losowe przeszukiwanie nastaw na 6 trudnych przypadkach naraz)
  Z9  tablica decyzyjna uczona w symulacji (błąd_przew. × nachylenie → liczba kroków), wspinaczka z restartami
  Z10 kombinacje (Z4+Z2, Z4+Z1, Z8+Z4)
Nowe scenariusze odporności (do 14 z rundy 2 dochodzą): rozpalanie od 30 °C, zmiana zadanej 55→60 w 6 h,
podmuchy wiatru (szybkie ±25 % co ~40 min), czujnik zamrożony 30 min, czujnik szumi 1,5 K + zakłócenia ±45 %.
Uruchomienie: python3 eksploracja3.py [--szybko]
"""
import sys, time, math, itertools
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from symulator import Kociol, PAR, u_of
import eksploracja2 as e2
from eksploracja2 import K_MAX, S_MIN, B, Zdarzeniowy, pnk

SCEN = e2.SCEN

# ------------------------------------------------------------------ symulator z nowymi zakłóceniami
def uruchom3(reg, godzin=12, seed=0, T0=50.0, zakl=0.15, szum=0.3, model=None, skok=None,
             zad_zmiana=None, zamrozenie=None, podmuchy=0.0):
    skok = {6 * 60: 0.30} if skok is None else dict(skok)
    rng = np.random.default_rng(seed + 1000)
    if podmuchy:
        t = 20
        while t < godzin * 60 - 15:
            amp = podmuchy * rng.choice([-1, 1]); skok[t] = skok.get(t, 0) + amp; skok[t + 10] = skok.get(t + 10, 0) - amp
            t += int(rng.integers(25, 60))
    kociol = Kociol(T0=T0, k0=reg.k, s0=reg.s, p=model, seed=seed, zakl=zakl, skok_paliwa=skok)
    T_h, k_h, s_h, zad_h = [], [], [], []
    ruchy = 0; Tz = None
    for t in range(godzin * 60):
        if zad_zmiana and t in zad_zmiana: reg.zad = zad_zmiana[t]
        Tm = kociol.T + rng.normal(0, szum)
        if zamrozenie and zamrozenie[0] <= t < zamrozenie[0] + zamrozenie[1]:
            Tz = Tm if Tz is None else Tz; Tm = Tz
        k0, s0 = reg.k, reg.s
        reg.tick(t, Tm, 0.0, dosypano=False)
        if reg.k != k0 or reg.s != s0: ruchy += 1
        T = kociol.krok(reg.k, reg.s)
        T_h.append(T); k_h.append(reg.k); s_h.append(reg.s); zad_h.append(reg.zad)
    T_h = np.array(T_h); zad_h = np.array(zad_h); oc = (T_h - zad_h)[120:]
    return dict(T=T_h, k=np.array(k_h), s=np.array(s_h), rms=float(np.sqrt(np.mean(oc ** 2))),
                w_pasmie=float(np.mean(np.abs(oc) <= 2) * 100), tmin=float(T_h[120:].min()), tmax=float(T_h[120:].max()), ruchy=ruchy)

# ------------------------------------------------------------------ regulatory
class ZdProp(Zdarzeniowy):
    def __init__(self, kp=4.0, **kw): super().__init__(**kw); self.kp = kp
    def kroki(self, e):
        kK = int(max(1, min(K_MAX, round(self.kp * abs(e)))))
        return kK, max(1, int(round(kK * (90 - S_MIN) / K_MAX)))

class ZdOdstep(Zdarzeniowy):
    def __init__(self, odstep_daleko=5, **kw): super().__init__(**kw); self.od_d = odstep_daleko
    def tick(self, t, Tm, Fm, dosypano=False):
        T = self.pomiar(t, Tm); self.hist_T.append(T)
        if len(self.hist_T) > self.okno + 1: self.hist_T.pop(0)
        if len(self.hist_T) >= 3: self.v = float(np.polyfit(np.arange(len(self.hist_T)), self.hist_T, 1)[0]) * 60.0
        e = self.przewiduj() - self.zad
        kK, kS = self.kroki(e)
        oz = self.od_d if abs(e) > self.odchyl else self.oz
        oo = self.od_d if abs(e) > self.odchyl else self.oo
        if e > self.hist and t - self.t_ost >= oz:
            if self.zamknij(kK, kS): self.t_ost = t
        elif e < -self.hist and t - self.t_ost >= oo:
            if self.otworz(kK, kS): self.t_ost = t

class ZdAlfaBeta(Zdarzeniowy):
    def __init__(self, fa=0.2, fb=0.02, **kw): super().__init__(**kw); self.fa, self.fb = fa, fb; self.x = None; self.vx = 0.0
    def tick(self, t, Tm, Fm, dosypano=False):
        if self.x is None: self.x = Tm
        xp = self.x + self.vx                       # predykcja 1 min
        r = Tm - xp
        self.x = xp + self.fa * r; self.vx += self.fb * r
        self.Tf = self.x; self.v = self.vx * 60.0
        e = self.przewiduj() - self.zad
        kK, kS = self.kroki(e)
        if e > self.hist and t - self.t_ost >= self.oz:
            if self.zamknij(kK, kS): self.t_ost = t
        elif e < -self.hist and t - self.t_ost >= self.oo:
            if self.otworz(kK, kS): self.t_ost = t

class ZdSmith(Zdarzeniowy):
    """Przewidywanie = T + (nachylenie + skutek ruchów jeszcze niewidoczny)·lead. Skutek ruchu klapy o 1°: g_k K/h,
    syberka o 1°: g_s K/h, pojawia się z tau_est (min)."""
    def __init__(self, g_k=0.14, g_s=0.10, tau_est=10.0, mnoz_g=1.0, **kw):
        super().__init__(**kw); self.gk, self.gs, self.tau_e = g_k * mnoz_g, g_s * mnoz_g, tau_est; self.ruchy_log = []
    def przewiduj(self):
        return self.Tf + (self.v + self._oczekiwane()) * self.lead / 60.0
    def _oczekiwane(self):
        t = self.t_now; s = 0.0
        self.ruchy_log = [(ti, dv) for ti, dv in self.ruchy_log if t - ti < 4 * self.tau_e]
        for ti, dv in self.ruchy_log: s += dv * math.exp(-(t - ti) / self.tau_e)
        return s
    def tick(self, t, Tm, Fm, dosypano=False):
        self.t_now = t
        k0, s0 = self.k, self.s
        super().tick(t, Tm, Fm, dosypano)
        if self.k != k0 or self.s != s0:
            self.ruchy_log.append((t, self.gk * (self.k - k0) + self.gs * (self.s - s0)))

class ZdSmithOdstep(ZdSmith, ZdOdstep):
    pass

class ZdDwaHoryzonty(Zdarzeniowy):
    def __init__(self, lead2=60, hist2=2.0, **kw): super().__init__(**kw); self.lead2, self.hist2 = lead2, hist2
    def tick(self, t, Tm, Fm, dosypano=False):
        T = self.pomiar(t, Tm); self.hist_T.append(T)
        if len(self.hist_T) > self.okno + 1: self.hist_T.pop(0)
        if len(self.hist_T) >= 3: self.v = float(np.polyfit(np.arange(len(self.hist_T)), self.hist_T, 1)[0]) * 60.0
        e1 = self.przewiduj() - self.zad; e2_ = T + self.v * self.lead2 / 60.0 - self.zad
        kK, kS = self.kroki(e1)
        zam = e1 > self.hist or e2_ > self.hist2
        otw = e1 < -self.hist or e2_ < -self.hist2
        if zam and not otw and t - self.t_ost >= self.oz:
            if self.zamknij(kK, kS): self.t_ost = t
        elif otw and not zam and t - self.t_ost >= self.oo:
            if self.otworz(kK, kS): self.t_ost = t

class ZdPD(Zdarzeniowy):
    def __init__(self, Kp=4.0, min_ruch=3, **kw): super().__init__(**kw); self.Kp, self.min_ruch = Kp, min_ruch; self.x = float(min(kw.get('k', 180), K_MAX))
    def tick(self, t, Tm, Fm, dosypano=False):
        T = self.pomiar(t, Tm); self.hist_T.append(T)
        if len(self.hist_T) > self.okno + 1: self.hist_T.pop(0)
        if len(self.hist_T) >= 3: self.v = float(np.polyfit(np.arange(len(self.hist_T)), self.hist_T, 1)[0]) * 60.0
        e = self.przewiduj() - self.zad
        if abs(e) <= self.hist: return
        od = self.oz if e > 0 else self.oo
        if t - self.t_ost < od: return
        d = -self.Kp * e
        if abs(d) < self.min_ruch: d = math.copysign(self.min_ruch, d)
        nx = max(-K_MAX, min(K_MAX, self.x + d))
        if nx != self.x: self.x = nx; e2.ustaw_u(self, nx); self.t_ost = t

class ZdOchrona(Zdarzeniowy):
    def __init__(self, zamroz_min=12, **kw): super().__init__(**kw); self.zm = zamroz_min; self.ost = []
    def tick(self, t, Tm, Fm, dosypano=False):
        self.ost.append(Tm)
        if len(self.ost) > self.zm: self.ost.pop(0)
        if len(self.ost) == self.zm and max(self.ost) - min(self.ost) < 1e-9: return   # czujnik stoi – nie ruszaj
        super().tick(t, Tm, Fm, dosypano)

class Tablica(Zdarzeniowy):
    """Decyzja co `okres` min z tablicy: wiersz = koszyk błędu przewidywanego, kolumna = koszyk nachylenia;
    wartość = liczba kroków (+ zamykaj, − otwieraj)."""
    PROGI_E = [-3, -2, -1, 1, 2, 3]; PROGI_V = [-2, -0.5, 0.5, 2]
    def __init__(self, tab=None, okres=10, **kw):
        super().__init__(**kw); self.tab = np.array(tab) if tab is not None else self.domyslna(); self.okr = okres
    @staticmethod
    def domyslna():
        t = np.zeros((7, 5), int)
        for i in range(7):
            for j in range(5):
                e_mid = [-3.5, -2.5, -1.5, 0, 1.5, 2.5, 3.5][i]
                t[i, j] = 0 if abs(e_mid) < 1 else int(math.copysign(1 if abs(e_mid) < 3 else 2, e_mid))
        return t
    def tick(self, t, Tm, Fm, dosypano=False):
        T = self.pomiar(t, Tm); self.hist_T.append(T)
        if len(self.hist_T) > self.okno + 1: self.hist_T.pop(0)
        if len(self.hist_T) >= 3: self.v = float(np.polyfit(np.arange(len(self.hist_T)), self.hist_T, 1)[0]) * 60.0
        if t % self.okr != 1: return
        e = self.przewiduj() - self.zad
        i = int(np.searchsorted(self.PROGI_E, e)); j = int(np.searchsorted(self.PROGI_V, self.v))
        n = int(self.tab[i, j])
        for _ in range(abs(n)):
            if n > 0: self.zamknij(self.kK, self.kS)
            else: self.otworz(self.kK, self.kS)

# ------------------------------------------------------------------ scenariusze
TESTY = list(e2.TESTY) + [
    ("rozpalanie od 30 °C, klapa 180", {}, 30.0, 180, {}),
    ("zmiana zadanej 55→60 w 6 h", {}, 50.0, 180, dict(zad_zmiana={360: 60})),
    ("podmuchy wiatru ±25 %", {}, 50.0, 180, dict(podmuchy=0.25)),
    ("czujnik zamrożony 30 min (5 h)", {}, 50.0, 180, dict(zamrozenie=(300, 30))),
    ("szum 1,5 K + zakłócenia ±45 %", {}, 50.0, 180, dict(szum=1.5, zakl=0.45))]
ODPORNE_6 = [TESTY[i] for i in (0, 4, 6, 7, 10, 16)]   # nominal, +80 %, tau 30, przeciek, szum 1 K, podmuchy

def ocen(kl, cfg, model=None, T0=50.0, k0=180, nadp=None, seeds=range(6)):
    rms, pas, mx, mn, ru = [], [], [], [], []
    for sc in SCEN:
        sc = dict(sc, **(nadp or {}))
        for sd in seeds:
            r = uruchom3(kl(k=k0, **cfg), seed=sd, T0=T0, model=model, **sc)
            rms.append(r['rms']); pas.append(r['w_pasmie']); mx.append(r['tmax']); mn.append(r['tmin']); ru.append(r['ruchy'])
    return dict(rms=float(np.mean(rms)), pas=float(np.mean(pas)), max=float(np.max(mx)), min=float(np.min(mn)), ruchy=float(np.mean(ru)))

def ocen_odp(kl, cfg, testy, seeds=range(4)):
    """Średni RMS po zestawie przypadków – cel strojenia odpornościowego."""
    return float(np.mean([ocen(kl, cfg, model=m or None, T0=T0, k0=k0, nadp=n, seeds=seeds)['rms'] for _, m, T0, k0, n in testy]))

def _job(a):
    rodz, kl, cfg = a; return (rodz, kl, cfg, ocen(kl, cfg))
def _job_odp(a):
    nazwa, kl, cfg, (tn, model, T0, k0, nadp) = a
    return (nazwa, tn, ocen(kl, cfg, model=model or None, T0=T0, k0=k0, nadp=nadp))
def _job_rob(a):
    kl, cfg = a; return (cfg, ocen_odp(kl, cfg, ODPORNE_6))
def _job_tab(a):
    tab, cfg = a
    c = dict(cfg, tab=tab.tolist()); return (tab, ocen_odp(Tablica, c, ODPORNE_6[:3]))

ZW = dict(B, lead=30, odstep_z=10, odstep_o=10, okno=20, alpha=0.3)   # zwycięzca rundy 2

def rodziny(szybko):
    R = {}
    R['Z0 zdarzeniowy (runda 2)'] = [(Zdarzeniowy, dict(ZW))]
    R['Z1 krok proporcjonalny'] = [(ZdProp, dict(ZW, kp=kp, hist=h)) for kp in [2, 3, 4, 6, 8] for h in [1, 2]]
    R['Z2 odstęp zależny od błędu'] = [(ZdOdstep, dict(ZW, odstep_daleko=od, odchyl=o, odstep_z=oz, odstep_o=oz)) for od in [3, 5, 7] for o in [2, 3, 4] for oz in [10, 15, 20]]
    R['Z3 filtr alfa-beta'] = [(ZdAlfaBeta, dict(ZW, fa=fa, fb=fb, lead=l)) for fa in [0.1, 0.2, 0.3] for fb in [0.005, 0.01, 0.02, 0.04] for l in [20, 30]]
    R['Z4 kompensacja ruchów (Smith)'] = [(ZdSmith, dict(ZW, mnoz_g=m, tau_est=te, lead=l, odstep_z=oz, odstep_o=oz)) for m in [0.5, 1.0, 1.5] for te in [6, 10, 15] for l in [20, 30, 45] for oz in [5, 10]]
    R['Z5 dwa horyzonty'] = [(ZdDwaHoryzonty, dict(ZW, lead2=l2, hist2=h2)) for l2 in [45, 60, 90] for h2 in [1.5, 2, 3]]
    R['Z6 pozycja docelowa (PD)'] = [(ZdPD, dict(ZW, Kp=kp, min_ruch=mr, hist=h)) for kp in [2, 3, 4, 6] for mr in [2, 3, 5] for h in [0.5, 1, 2]]
    R['Z7 ochrona czujnika'] = [(ZdOchrona, dict(ZW, zamroz_min=z)) for z in [6, 12, 20]]
    R['Z9 tablica decyzyjna (domyślna)'] = [(Tablica, dict(ZW, okres=ok)) for ok in [7, 10, 15]]
    if szybko:
        for n in R: R[n] = R[n][::4] or R[n]
    return R

def strojenie_odpornosciowe(n_prob, pool, rng):
    """Z8: losowe przeszukiwanie nastaw zdarzeniowego na 6 trudnych przypadkach naraz."""
    kand = []
    for _ in range(n_prob):
        kand.append(dict(hist=int(rng.choice([0, 1, 1, 2])), skokK=int(rng.choice([15, 20, 25, 33, 50])), skokS=int(rng.choice([5, 10, 20])),
                         odchyl=int(rng.choice([2, 3, 4, 6])), mnoznik=int(rng.choice([1, 2, 3])), lead=int(rng.choice([15, 20, 25, 30, 40, 50])),
                         odstep_z=int(rng.choice([5, 8, 10, 12, 15])), odstep_o=int(rng.choice([5, 8, 10, 12, 15, 21])),
                         okno=int(rng.choice([10, 15, 20, 30])), alpha=float(rng.choice([0.15, 0.3, 0.5, 0.8]))))
    kand.append(dict(ZW))
    wyn = pool.map(_job_rob, [(Zdarzeniowy, c) for c in kand], chunksize=4)
    wyn.sort(key=lambda w: w[1])
    return wyn

def ucz_tablice(iteracje, pool, rng, cfg):
    """Z9: wspinaczka z restartami po tablicy 7×5 (wartości −2…2)."""
    najlepsza = (Tablica.domyslna(), ocen_odp(Tablica, dict(cfg, tab=Tablica.domyslna().tolist()), ODPORNE_6[:3]))
    for restart in range(3):
        tab, f = (najlepsza[0].copy(), najlepsza[1]) if restart == 0 else (najlepsza[0].copy(), najlepsza[1])
        for it in range(iteracje):
            kand = []
            for _ in range(8):
                t2 = tab.copy()
                for _ in range(int(rng.integers(1, 4))):
                    i, j = int(rng.integers(0, 7)), int(rng.integers(0, 5)); t2[i, j] = int(np.clip(t2[i, j] + rng.choice([-1, 1]), -2, 2))
                # monotoniczność: większy błąd → nie mniej zamykania
                for j in range(5): t2[:, j] = np.sort(t2[:, j])
                kand.append((t2, cfg))
            wy = pool.map(_job_tab, kand)
            wy.sort(key=lambda w: w[1])
            if wy[0][1] < f: tab, f = wy[0][0], wy[0][1]
        if f < najlepsza[1]: najlepsza = (tab, f)
    return najlepsza

def opis(cfg):
    cz = []
    for k, v in cfg.items():
        if k in ZW and ZW[k] == v: continue
        if k == 'tab': continue
        cz.append("%s=%s" % (k, v))
    return ", ".join(cz) or "(zwycięzca rundy 2)"

def main():
    szybko = '--szybko' in sys.argv
    t0 = time.time(); rng = np.random.default_rng(7)
    R = rodziny(szybko)
    zad = [(rodz, kl, cfg) for rodz, lst in R.items() for kl, cfg in lst]
    print("ETAP 1 – %d konfiguracji × 12 dób = %d symulacji" % (len(zad), 12 * len(zad)))
    fin = []
    with Pool() as pool:
        w1 = pool.map(_job, zad, chunksize=4)
        print("(%.0f s)" % (time.time() - t0))
        for rodz in R:
            ws = sorted([w for w in w1 if w[0] == rodz], key=lambda w: w[3]['rms'])
            print("\n== %s (%d konfiguracji)" % (rodz, len(ws)))
            print("   %-74s %5s %6s %5s %5s %5s" % ("nastawy (poza zwycięzcą)", "RMS", "w±2K%", "min", "max", "ruchy"))
            for w in ws[:4]:
                r = w[3]; print("   %-74s %5.2f %6.0f %5.1f %5.1f %5.0f" % (opis(w[2])[:74], r['rms'], r['pas'], r['min'], r['max'], r['ruchy']))
            if len(ws) > 4:
                r = ws[-1][3]; print("   %-74s %5.2f %6.0f %5.1f %5.1f %5.0f" % (("najgorsza: " + opis(ws[-1][2]))[:74], r['rms'], r['pas'], r['min'], r['max'], r['ruchy']))
            fin.append((rodz, ws[0][1], ws[0][2]))
            osz = [w for w in ws if w[3]['ruchy'] <= 30 and w[3]['rms'] < 2.0]
            if osz and osz[0] is not ws[0]: fin.append((rodz + " [≤30 ruchów]", osz[0][1], osz[0][2]))
        # ---- Z8 strojenie odpornościowe
        n_prob = 60 if szybko else 500
        print("\nZ8 – strojenie odpornościowe: %d losowych nastaw × 6 przypadków × 8 dób (%.0f s)" % (n_prob, time.time() - t0))
        w8 = strojenie_odpornosciowe(n_prob, pool, rng)
        print("   %-74s %s" % ("nastawy", "śr. RMS (6 trudnych)"))
        for cfg, f in w8[:6]: print("   %-74s %5.2f" % (opis(cfg)[:74], f))
        zw_f = [f for c, f in w8 if c == ZW][0]
        print("   %-74s %5.2f" % ("(zwycięzca rundy 2 dla porównania)", zw_f))
        fin.append(("Z8 strojony odpornościowo", Zdarzeniowy, w8[0][0]))
        fin.append(("Z8 strojony odpornościowo #2", Zdarzeniowy, w8[1][0]))
        # ---- Z9 tablica uczona
        print("\nZ9 – uczenie tablicy decyzyjnej (%.0f s)" % (time.time() - t0))
        tab, f = ucz_tablice(6 if szybko else 40, pool, rng, dict(ZW, okres=10))
        print("   nauczona tablica (wiersze: błąd przew. <−3,−3..−2,−2..−1,−1..1,1..2,2..3,>3; kolumny: nachylenie <−2,−2..−0.5,−0.5..0.5,0.5..2,>2 K/h):")
        for row in tab: print("      " + " ".join("%+d" % v for v in row))
        print("   śr. RMS (3 przypadki uczące): %.2f" % f)
        fin.append(("Z9 tablica nauczona", Tablica, dict(ZW, okres=10, tab=tab.tolist())))
        # ---- Z10 kombinacje
        best_s = [c for r_, kl, c in fin if r_.startswith('Z4')][0]
        best_8 = w8[0][0]
        fin.append(("Z10 Smith + odstęp zależny", ZdSmithOdstep, dict(best_s, odstep_daleko=5)))
        fin.append(("Z10 Smith na nastawach Z8", ZdSmith, dict(best_8, mnoz_g=best_s['mnoz_g'], tau_est=best_s['tau_est'])))
        # ---- odporność 19 przypadków
        nazwy = ["%s | %s" % (rodz, opis(cfg)) for rodz, kl, cfg in fin]
        zad3 = [(n, kl, cfg, t) for n, (rodz, kl, cfg) in zip(nazwy, fin) for t in TESTY]
        print("\nETAP 2 – odporność: %d finalistów × %d przypadków × 12 dób = %d symulacji (%.0f s)" % (len(fin), len(TESTY), 12 * len(zad3), time.time() - t0))
        w3 = pool.map(_job_odp, zad3, chunksize=2)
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
        print("%-4d %-6.2f %-5.1f %-5.1f %-6.0f %-5.0f  %s" % (i + 1, rms, mx, mn, pas, ru, n[:110]))
    print("\nSZCZEGÓŁY (RMS w każdym przypadku) – 8 najlepszych + zwycięzca rundy 2")
    sel = [r[5] for r in rank[:8]]
    z0 = [n for n in nazwy if n.startswith('Z0')][0]
    if z0 not in sel: sel.append(z0)
    print("%-34s" % "przypadek" + "".join(" #%-5d" % (i + 1) for i in range(len(sel))))
    for t in TESTY:
        print("%-34s" % t[0][:34] + "".join(" %6.2f" % wyn[n][t[0]]['rms'] for n in sel))
    print("%-34s" % "najgorsze max" + "".join(" %6.1f" % max(wyn[n][t[0]]['max'] for t in TESTY) for n in sel))
    print("%-34s" % "ruchy (śr.)" + "".join(" %6.0f" % np.mean([wyn[n][t[0]]['ruchy'] for t in TESTY]) for n in sel))
    for i, n in enumerate(sel): print("  #%d %s" % (i + 1, n))
    print("\nPEŁNE NASTAWY FINALISTÓW:")
    for (rodz, kl, cfg), n in zip(fin, nazwy): print("  %s\n      %s %s" % (n[:100], kl.__name__, {k: v for k, v in cfg.items() if k != 'tab'}))
    print("\nrazem %.0f s" % (time.time() - t0))

if __name__ == '__main__':
    main()
