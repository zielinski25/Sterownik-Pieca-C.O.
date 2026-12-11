#!/usr/bin/env python3
"""Symulator regulatora Ciagly PI (port 1:1 z main_centrala.cpp 3.58.38, regulatorZdarzeniowy/regulatorPiKrok)
na prostym modelu pieca dopasowanym do telemetrii 02.12.2026.

Uruchom:  python3 sym_pi.py            (tabela wariantow)
          python3 sym_pi.py --csv wariant scenariusz   (przebieg minutowy)
"""
import math, sys, random
import numpy as np

# ---------- geometria i stale z firmware ----------
LEAK = 0.30; Q = 3.0; ALPHA = 0.2; OKNO = 30; TAU_ART = 8.0; UCZ = 0.1; D_START = 3.0; D_MAX = 8.0; TAU_MIN_NAUKI = 10
def A(k):
    kk = min(max(k, 0), 180) * 100 / 180; kk = min(kk, 90)
    return min(161 * math.sin(math.radians(kk)) / 112, 1.0)
def Dd(s):
    s = min(max(s, 0), 90); return 1 - 0.5 * math.cos(math.radians(s))
def u_z_pozycji(k, s): return (LEAK + (1 - LEAK) * A(k)) * Dd(s) ** Q
def u_min(sMin): return LEAK * Dd(sMin) ** Q
def u_max(kMax): return LEAK + (1 - LEAK) * A(kMax)
def mapuj(u, kMax, sMin):
    u = min(max(u, 0.0), 1.0)
    if u >= LEAK:
        a = (u - LEAK) / (1 - LEAK) * 112 / 161; a = min(a, 1.0)
        k = int(round(math.degrees(math.asin(a)) * 180 / 100)); k = min(max(k, 0), kMax); s = 90
    else:
        d = (u / LEAK) ** (1 / Q); c = 2 * (1 - d); c = min(max(c, -1), 1)
        s = int(round(math.degrees(math.acos(c)))); s = min(max(s, sMin), 90); k = 0
    return k, s

# ---------- regulator (port) ----------
class PI:
    def __init__(self, zad, kp=0.08, ki=0.004, wyprz=10, min_n=3, prog=10, odstep=5, kMax=180, sMin=0,
                 clamp_pred=None, k0=0, s0=0, alpha=ALPHA, d_start=D_START, gs=False, i_na_tf=False, martwa=0.0, wyprz_u=False):
        self.zad = zad; self.kp = kp; self.ki = ki; self.wyprz = wyprz; self.min_n = min_n; self.prog = prog
        self.odstep = odstep; self.kMax = kMax; self.sMin = sMin; self.clamp = clamp_pred; self.alpha = alpha
        self.gs = gs; self.i_na_tf = i_na_tf; self.martwa = martwa; self.wyprz_u = wyprz_u
        self.k = k0; self.s = s0
        self.hist = []; self.Tf = None; self.v = 0.0; self.Tpred = None; self.D = d_start
        self.u = -1.0; self.ePoprz = 0.0; self.ePoprzOk = False
        self.ostRuch = None; self.ruchy = 0
        self.pompaPrev = False; self.swiezy = False; self.swiezyMin = None; self.tau = 0.0
        self.ostPrzedPompa = None; self.uczyl = False; self.pompaOnMin = None
    def poprawka(self):
        if self.tau <= 1.0: return 0.0
        return self.D * (1 - math.exp(-(self.tau - 1) / TAU_ART))
    def nachylenie(self):
        n = len(self.hist)
        if n < 3: return 0.0
        x = np.arange(n); y = np.array(self.hist)
        v = np.polyfit(x, y, 1)[0] * 60.0
        if n < self.min_n: return 0.0
        if self.min_n > 3 and n < OKNO + 1: v *= n / (OKNO + 1)   # wariant: stopniowe wchodzenie przewidywania
        return v
    def krok(self, t, Tsur, pompa):
        # czesc "co 5 s" (tu: raz na minute, pompa trwa >=30 s wiec odczyt swiezy w tej samej minucie)
        if pompa and not self.pompaPrev: self.pompaOnMin = t; self.swiezy = False; self.uczyl = False
        if pompa:
            if not self.uczyl and self.ostPrzedPompa is not None and self.tau >= TAU_MIN_NAUKI:
                ksz = 1 - math.exp(-(self.tau - 1) / TAU_ART)
                if ksz > 0.3:
                    Dn = min(max((Tsur - self.ostPrzedPompa) / ksz, 0.0), D_MAX)
                    self.D = (1 - UCZ) * self.D + UCZ * Dn
                self.uczyl = True
            self.swiezy = True; self.swiezyMin = t; self.tau = 0.0
        else:
            self.ostPrzedPompa = Tsur
            if self.swiezy: self.swiezy = False
        if not self.swiezy and self.swiezyMin is not None: self.tau = t - self.swiezyMin
        self.pompaPrev = pompa
        # krok minutowy
        Tk = Tsur + (0.0 if self.swiezy else self.poprawka())
        self.Tf = Tk if self.Tf is None else self.alpha * Tk + (1 - self.alpha) * self.Tf
        self.hist.append(self.Tf); self.hist = self.hist[-(OKNO + 1):]
        self.v = self.nachylenie()
        w = self.wyprz
        if self.wyprz_u and self.u >= 0: w = self.wyprz * min(1.0, max(self.u, 0.0) / 0.5)   # wariant: horyzont ~ ilosc powietrza (malo powietrza = mocny ogien = krotszy horyzont)
        self.Tpred = self.Tf + self.v * w / 60.0
        if self.clamp is not None: self.Tpred = self.Tf + max(-self.clamp, min(self.clamp, self.Tpred - self.Tf))
        e = self.zad - self.Tpred                     # regulatorPiKrok(teraz, -e)
        lo, hi = u_min(self.sMin), u_max(self.kMax)
        if self.u < 0: self.u = min(max(u_z_pozycji(self.k, self.s), lo), hi); self.ePoprz = e; self.ePoprzOk = True
        if not self.ePoprzOk: self.ePoprz = e; self.ePoprzOk = True
        eI = (self.zad - self.Tf) if self.i_na_tf else e          # wariant: calka na odczycie, nie na przewidywaniu
        if abs(eI) < self.martwa: eI = 0.0                          # wariant: strefa martwa calki
        du = self.kp * (e - self.ePoprz) + self.ki * eI
        if (self.u >= hi - 1e-4 and e > 0) or (self.u <= lo + 1e-4 and e < 0): du = self.kp * (e - self.ePoprz)
        if self.gs: du *= (0.25 + 0.75 * self.u) / 0.625           # wariant: wzmocnienie ~ ilosc powietrza (male u = mocny ogien = delikatniej)
        self.u = min(max(self.u + du, lo), hi); self.ePoprz = e
        k, s = mapuj(self.u, self.kMax, self.sMin)
        if self.u >= hi - 1e-4: k, s = self.kMax, 90
        elif self.u <= lo + 1e-4: k, s = 0, self.sMin
        kD = abs(k - self.k) >= self.prog or ((k == 0 or k == self.kMax) and k != self.k)
        sD = abs(s - self.s) >= self.prog or ((s == self.sMin or s == 90) and s != self.s)
        if not kD and not sD: return False
        if self.ostRuch is not None and t - self.ostRuch < self.odstep: return False
        if kD and k < self.k: self.k = k
        elif sD and s > self.s: self.s = s
        elif kD: self.k = k
        else: self.s = s
        self.ostRuch = t; self.ruchy += 1
        return True

# ---------- piec ----------
SCEN = {
    # G: C/min przy pelnym powietrzu, leak0: udzial ognia niezalezny od serw, b: straty, c: odbior przy pompie, tauF: zwloka ognia, Dart: artefakt czujnika
    'dzien':   dict(G=0.5, leak0=0.20, b=0.008, c=0.045, tauF=3.0, Dart=3.0, T0=48, Gkoniec=None),
    'wieczor': dict(G=2.0, leak0=0.35, b=0.020, c=0.080, tauF=3.0, Dart=4.5, T0=62, Gkoniec=None),
    'wygasanie': dict(G=0.6, leak0=0.20, b=0.008, c=0.045, tauF=3.0, Dart=3.0, T0=55, Gkoniec=0.35),
}
def symuluj(scen, reg, minut=240, seed=1, pompa_okres=21, pompa_czas=2):
    rnd = random.Random(seed); p = SCEN[scen]
    Tt = p['T0']; F = (p['leak0'] + (1 - p['leak0']) * u_z_pozycji(reg.k, reg.s)) * p['G']; tp = 99.0
    err = []; Tm_hist = []; przebieg = []
    for t in range(minut):
        G = p['G'] if p['Gkoniec'] is None else p['G'] + (p['Gkoniec'] - p['G']) * t / minut
        pompa = (t % pompa_okres) < pompa_czas
        u = u_z_pozycji(reg.k, reg.s)
        F += ((p['leak0'] + (1 - p['leak0']) * u) * G - F) / p['tauF']
        R = Tt - 12 - 3 * rnd.random()
        Tt += F - p['b'] * (Tt - 20) - (p['c'] * (Tt - R) if pompa else 0.0) + rnd.gauss(0, 0.05)
        tp = 0.0 if pompa else tp + 1
        art = 0.0 if tp <= 1 else p['Dart'] * (1 - math.exp(-(tp - 1) / TAU_ART))
        Tm = round((Tt - art) * 4) / 4            # czujnik: rozdzielczosc 0,25
        ruch = reg.krok(t, Tm, pompa)
        przebieg.append((t, Tt, Tm, reg.k, reg.s, reg.u, reg.Tpred, pompa, ruch))
        err.append(Tt - reg.zad)
    err = np.array(err); start = err[:60]; err = err[60:]
    return dict(mae=float(np.mean(np.abs(err))), w2=float(np.mean(np.abs(err) <= 2) * 100), maxp=float(err.max()), minp=float(err.min()),
                ruchy=reg.ruchy, std=float(err.std()), start=float(start.max() if SCEN[scen]['T0'] > reg.zad else start.min())), przebieg

WARIANTY = {
    'A  dzis (kp.08 ki.004 w10 n3 k180)':  dict(),
    'B  okno>=10 (3.58.39)':                dict(min_n=10),
    'C  B + klapa 81':                      dict(min_n=10, kMax=81),
    'D  B + kp .04':                        dict(min_n=10, kp=0.04),
    'E  B + ki .002':                       dict(min_n=10, ki=0.002),
    'F  B + kp .04 ki .002':                dict(min_n=10, kp=0.04, ki=0.002),
    'G  B + kp .12':                        dict(min_n=10, kp=0.12),
    'H  B + ki .008':                       dict(min_n=10, ki=0.008),
    'I  B + wyprz 0':                       dict(min_n=10, wyprz=0),
    'J  B + wyprz 20':                      dict(min_n=10, wyprz=20),
    'K  B + pred +-2':                      dict(min_n=10, clamp_pred=2.0),
    'L  B + odstep 3':                      dict(min_n=10, odstep=3),
    'M  B + prog 5':                        dict(min_n=10, prog=5),
    'N  B + prog 5 odstep 3':               dict(min_n=10, prog=5, odstep=3),
    'O  B + syberek min 20':                dict(min_n=10, sMin=20),
    'P  B + kp .04 odstep 3':               dict(min_n=10, kp=0.04, odstep=3),
    'R  B + ki .006':                       dict(min_n=10, ki=0.006),
    'S  B + ki .008 wyprz 5':               dict(min_n=10, ki=0.008, wyprz=5),
    'T  B + kp .06 ki .008 wyprz 5':        dict(min_n=10, kp=0.06, ki=0.008, wyprz=5),
    'U  B + ki .008 odstep 3':              dict(min_n=10, ki=0.008, odstep=3),
    'W  B + kp .04 ki .008 wyprz 0':        dict(min_n=10, kp=0.04, ki=0.008, wyprz=0),
    'X  B + ki .012':                       dict(min_n=10, ki=0.012),
    'Y  B + ki .008 alfa .4':               dict(min_n=10, ki=0.008, alpha=0.4),
    'Z1 B + wyprz 5':                       dict(min_n=10, wyprz=5),
    'Z2 B + ki .006 wyprz 5':               dict(min_n=10, ki=0.006, wyprz=5),
    'Z3 B + kp .06':                        dict(min_n=10, kp=0.06),
    'Z4 B + kp .06 ki .006':                dict(min_n=10, kp=0.06, ki=0.006),
    'Z5 B + kp .06 ki .006 wyprz 5':        dict(min_n=10, kp=0.06, ki=0.006, wyprz=5),
    'Z6 B + ki .006 alfa .4':               dict(min_n=10, ki=0.006, alpha=0.4),
    'Z7 B + kp .05 ki .006 wyprz 5 alfa.4': dict(min_n=10, kp=0.05, ki=0.006, wyprz=5, alpha=0.4),
}

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--csv':
        w = sys.argv[2]; sc = sys.argv[3]; ps = WARIANTY[[x for x in WARIANTY if x.startswith(w)][0]]
        res, prz = symuluj(sc, PI(55, **ps))
        print("min,T_true,T_meas,k,s,u,pred,pompa,ruch")
        for r in prz: print(",".join(f"{x:.2f}" if isinstance(x, float) else str(int(x)) for x in r))
        sys.exit()
    print(f"{'wariant':40s} | {'scen.':9s} | |e| sr | ±2°C % | max + | max - | start | ruchy/4h   (ocena od 60. min, start = skrajny blad w 1. godz.)")
    for nazwa, ps in WARIANTY.items():
        for sc in SCEN:
            acc = []
            for seed in range(3):
                res, _ = symuluj(sc, PI(55, **ps), seed=seed); acc.append(res)
            m = {k: np.mean([a[k] for a in acc]) for k in acc[0]}
            print(f"{nazwa:40s} | {sc:9s} | {m['mae']:5.2f} | {m['w2']:5.0f}  | {m['maxp']:+5.1f} | {m['minp']:+5.1f} | {m['start']:+5.1f} | {m['ruchy']:4.0f}")
        print()
