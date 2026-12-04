# -*- coding: utf-8 -*-
"""
Eksploracja 6 (02.12) – „sky is the limit” na ZWERYFIKOWANYM modelu z eksploracji 5.

Pytanie: ile naprawdę da się wycisnąć, jeśli nie ograniczamy się do nastaw 3.58.33?
Wszystkie warianty używają tego samego, sprawdzonego na zapisie toru pomiarowego (korekta artefaktu D, EMA, trend)
z eksploracji 5 – różnią się tylko tym, CO robią z prognozą.

  Z0  3.58.33 jak teraz                               (odniesienie)
  Z1  3.58.33 + hamulec + domykanie ×0,5               (najtańsza łatka, G3 z eksploracji 5)
  R1  krok adaptacyjny (Rprop): ten sam kierunek → krok ×1,5, zmiana kierunku → krok ÷2  (5…66 %)
  P1  krok proporcjonalny do błędu prognozy: 8 %/°C (8…66 %), hamulec
  PI1 PI w dziedzinie POWIETRZA (u = przeciek + otwór klapy · przelot syberka): u += kp·Δe + ki·e co minutę,
      odwrotna geometria → (klapa, syberek); ruch tylko gdy zmiana ≥ 3° klapy / 5° syberka; anty-windup
  PI2 jak PI1, ale decyzja raz na cykl pompy (21 min, odczyt świeży) – bez timera minutowego
  FF  Z1 + „dołożyłem”: po sygnale dołożenia klapa natychmiast na 30 % (przycisk w aplikacji / Telegramie)
  FFPI PI1 + „dołożyłem” (u ← 0,45)
Każdy: scenariusz „dołożenie o 0:00 i 6:00” + „stabilny”, 6 losowań; potem 4 inne piece (odporność).
"""
import sys, math, itertools
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from eksploracja5 import Nastawy, Regulator, Piec, u_of, a_klapy, d_syberka

P_BASE = dict(a=15, b=0.6, tau_up=35, tau_dn=4, leak=0.3)

# ---------------------------------------------------------------- odwrotna geometria u -> (k, s)
def mapuj_u(u, kMax=72, sMin=45, leak=0.3, q=3.0):
    u = max(0.0, min(1.0, u))
    if u >= leak:
        A = (u - leak) / (1 - leak); k = math.degrees(math.asin(min(1.0, A * 112.0 / 161.0)))
        return int(round(min(k, kMax))), 90
    D = (u / leak) ** (1.0 / q); c = max(-1.0, min(1.0, 2.0 * (1.0 - D)))
    s = math.degrees(math.acos(c)); return 0, int(round(max(sMin, min(90.0, s))))

def u_min(sMin=45, leak=0.3, q=3.0): return leak * d_syberka(sMin) ** q
def u_max(kMax=72, leak=0.3): return leak + (1 - leak) * a_klapy(kMax)

# ---------------------------------------------------------------- regulatory
class Rprop(Regulator):
    def __init__(self, n, k0, s0, **kw):
        super().__init__(n, k0, s0, **kw); self.krok = 33.0; self.ostK = 0
    def krok_serw(self, zam, odch):
        kier = -1 if zam else 1
        if self.ostK and kier == self.ostK: self.krok = min(66.0, self.krok * 1.5)
        elif self.ostK: self.krok = max(5.0, self.krok / 2.0)
        self.ostK = kier
        n = self.n; n.skokK = n.skokS = self.krok; n.mn = 1
        return super().krok_serw(zam, odch)

class Prop(Regulator):
    def krok_serw(self, zam, odch):
        n = self.n; n.skokK = n.skokS = max(8.0, min(66.0, 8.0 * odch)); n.mn = 1
        return super().krok_serw(zam, odch)

class PIu(Regulator):
    """PI na powietrzu u. Dziedziczy tor pomiarowy (tick liczy Tkor/Tf/v/Tpred), nadpisuje decyzję."""
    def __init__(self, n, k0, s0, kp=0.04, ki=0.01, co=1, prog_k=3, prog_s=5, **kw):
        super().__init__(n, k0, s0, **kw); self.kp, self.ki, self.co = kp, ki, co
        self.u = u_of(k0, s0, 0.3, 3.0); self.ePrev = None; self.prog_k, self.prog_s = prog_k, prog_s; self.licz = 0
    def dolozylem(self): self.u = 0.45; self.k, self.s = mapuj_u(self.u, self.n.kMax, self.n.sMin)
    def tick(self, Tsur, pompa):
        n = self.n; odst, n.odstep = n.odstep, 10 ** 6   # wyłącz krok bazowy
        super().tick(Tsur, pompa); n.odstep = odst
        if self.Tpred is None: return 0
        self.licz += 1
        if self.co == 21 and not (pompa and not self._decided_this_pulse()): return 0
        e = n.zad - self.Tpred                        # dodatni = za zimno -> więcej powietrza
        if self.ePrev is None: self.ePrev = e
        dt = 1.0 if self.co == 1 else 21.0
        du = self.kp * (e - self.ePrev) + self.ki * e * dt
        lo, hi = u_min(n.sMin), u_max(n.kMax)
        self.u = max(lo, min(hi, self.u + du)); self.ePrev = e
        k, s = mapuj_u(self.u, n.kMax, n.sMin)
        if abs(k - self.k) >= self.prog_k or abs(s - self.s) >= self.prog_s or (k in (0, n.kMax) and k != self.k) or (s in (n.sMin, 90) and s != self.s):
            m = 1 if (k + s) > (self.k + self.s) else -1
            self.k, self.s = k, s; self.ruchy += 1; self.ostRuch = self.t; return m
        return 0
    def _decided_this_pulse(self):
        if getattr(self, '_lastPulse', -99) >= self.t - 2: return True
        self._lastPulse = self.t; return False

class ZFF(Regulator):
    def dolozylem(self):
        n = self.n; self.k = int(round(n.kMax * 0.30)); self.s = 90; self.ostRuch = self.t

# ---------------------------------------------------------------- pętla (jak eksploracja5.run + sygnał dołożenia)
def run(mk, p, seed, godz=8, scen='dolozenie', D_art=2.0, szum=0.3, ff=False):
    rng = np.random.default_rng(seed)
    T0 = 47.0 if scen == 'dolozenie' else 54.0; k0 = 72 if scen == 'dolozenie' else 30
    reg = mk(k0, 90); piec = Piec(**p)
    T = T0; E = u_of(reg.k, reg.s, piec.leak, piec.q); d = 0.0; Dc = D_art
    N = godz * 60; Th = np.empty(N); moves = 0; against = 0; last = []; zakl = 0.0
    for t in range(N):
        if scen == 'dolozenie':
            z = 0.35 + 1.35 * math.exp(-(t % 360) / 300.0)
            if ff and t % 360 == 0: reg.dolozylem()
        else:
            zakl += (rng.normal(0, 0.02) - zakl / 60.0); z = 1.0 + max(-0.4, min(0.4, zakl))
        faza = t % 21; pump = faza < 2
        if pump: d = 0.0; Dc = D_art * (1 + 0.3 * rng.uniform(-1, 1))
        elif faza == 2: d = 0.0
        else: d += (Dc - d) / 8.0
        Tm = T - d + rng.normal(0, szum)
        m = reg.tick(Tm, pump)
        if m:
            moves += 1; d3 = Tm - (last[-3] if len(last) >= 3 else Tm)
            against += (m < 0 and d3 <= -0.5) or (m > 0 and d3 >= 0.5)
        last.append(Tm); Th[t] = T
        T, E = piec.step(T, E, reg.k, reg.s, pump, z)
    oc = Th[60:] - 55.0
    return dict(T=Th, rms=float(np.sqrt(np.mean(oc ** 2))), p1=float(np.mean(np.abs(oc) <= 1) * 100), p2=float(np.mean(np.abs(oc) <= 2) * 100),
                tmax=float(Th[60:].max()), tmin=float(Th[60:].min()), ruchy=moves, pp=against)

def ocen(mk, p, ff=False, seeds=6, D_art=2.0):
    rs = [run(mk, p, sd, scen=sc, ff=ff, D_art=D_art) for sc in ('dolozenie', 'stabilny') for sd in range(seeds)]
    a = {k: float(np.mean([r[k] for r in rs])) for k in ('rms', 'p1', 'p2', 'ruchy', 'pp')}
    a['tmax'] = max(r['tmax'] for r in rs); a['tmin'] = min(r['tmin'] for r in rs); a['T'] = rs[0]['T']; return a

if __name__ == '__main__':
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    # --- siatka PI
    print("=== siatka PI (u-dziedzina), scenariusze jak w eksploracji 5 ===")
    best = []
    for kp, ki, W, co in itertools.product([0.02, 0.04, 0.08], [0.004, 0.008, 0.016], [10, 20], [1, 21]):
        mk = lambda k0, s0, kp=kp, ki=ki, W=W, co=co: PIu(Nastawy(W=W), k0, s0, kp=kp, ki=ki, co=co)
        a = ocen(mk, P_BASE, seeds=3); best.append((a['rms'], kp, ki, W, co, a))
    best.sort(key=lambda x: x[0])
    for rms, kp, ki, W, co, a in best[:8]:
        print("kp %.3f ki %.3f W %2d co %2d  RMS %.2f  ±2: %3.0f%%  max %.1f min %.1f ruchy %.0f" % (kp, ki, W, co, rms, a['p2'], a['tmax'], a['tmin'], a['ruchy']))
    _, kp1, ki1, W1, _, _ = next(b for b in best if b[4] == 1)
    _, kp2, ki2, W2, _, _ = next(b for b in best if b[4] == 21)

    WAR = [
        ("Z0 3.58.33 jak teraz",                       lambda k, s: Regulator(Nastawy(), k, s), False),
        ("Z1 + hamulec + domykanie ×0,5",              lambda k, s: Regulator(Nastawy(hamulec=0.5, asym=0.5), k, s), False),
        ("R1 krok adaptacyjny (Rprop) + hamulec",      lambda k, s: Rprop(Nastawy(hamulec=0.5), k, s), False),
        ("P1 krok ∝ błąd (8 %/°C) + hamulec",          lambda k, s: Prop(Nastawy(hamulec=0.5), k, s), False),
        ("PI1 PI na powietrzu, co 1 min (kp %.2f ki %.3f W %d)" % (kp1, ki1, W1), lambda k, s: PIu(Nastawy(W=W1), k, s, kp=kp1, ki=ki1, co=1), False),
        ("PI2 PI na powietrzu, co cykl pompy (kp %.2f ki %.3f W %d)" % (kp2, ki2, W2), lambda k, s: PIu(Nastawy(W=W2), k, s, kp=kp2, ki=ki2, co=21), False),
        ("FF  Z1 + przycisk „dołożyłem” (klapa 30 %)", lambda k, s: ZFF(Nastawy(hamulec=0.5, asym=0.5), k, s), True),
        ("FFPI PI1 + przycisk „dołożyłem”",            lambda k, s: PIu(Nastawy(W=W1), k, s, kp=kp1, ki=ki1, co=1), True),
    ]
    print("\n=== pętla zamknięta, model bazowy (8 h, 6 losowań × 2 scenariusze) ===")
    print("%-58s %6s %6s %6s %6s %6s %6s %5s" % ("wariant", "±1°C%", "±2°C%", "RMS", "max", "min", "ruchy", "p.prąd"))
    wyn = {}
    for nazwa, mk, ff in WAR:
        a = ocen(mk, P_BASE, ff=ff); wyn[nazwa] = a
        print("%-58s %6.0f %6.0f %6.2f %6.1f %6.1f %6.1f %5.1f" % (nazwa, a['p1'], a['p2'], a['rms'], a['tmax'], a['tmin'], a['ruchy'], a['pp']))
    print("\n=== odporność: 4 inne piece (RMS / ±2 °C / max) ===")
    alt = [("τ_up 60", dict(P_BASE, tau_up=60), 2.0), ("τ_up 15", dict(P_BASE, tau_up=15), 2.0),
           ("moc −30 %", dict(P_BASE, a=P_BASE['a'] * 0.7), 2.0), ("moc +30 %, art. 3,5", dict(P_BASE, a=P_BASE['a'] * 1.3), 3.5)]
    print("%-58s" % "wariant" + "".join("  %-20s" % n for n, _, _ in alt) + "  ŚR.RMS")
    for nazwa, mk, ff in WAR:
        cells = []; rr = []
        for an, ap, da in alt:
            a = ocen(mk, ap, ff=ff, seeds=4, D_art=da); cells.append("  %4.2f/%3.0f%%/%4.1f     " % (a['rms'], a['p2'], a['tmax'])); rr.append(a['rms'])
        print("%-58s" % nazwa + "".join(cells) + "  %5.2f" % np.mean(rr))
    if png:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(len(WAR), 1, figsize=(12, 1.7 * len(WAR)), sharex=True)
        for a_, (nazwa, _, _) in zip(ax, WAR):
            T = wyn[nazwa]['T']; x = np.arange(len(T)) / 60.0
            a_.axhspan(54, 56, color='#ddd'); a_.plot(x, T, color='k', lw=1); a_.set_ylim(44, 64); a_.grid(alpha=.3)
            a_.set_ylabel(nazwa.split()[0], rotation=0, ha='right', fontsize=9)
        ax[-1].set_xlabel('h od dołożenia (scenariusz 1, losowanie 0)'); fig.tight_layout(); fig.savefig(png, dpi=100); print("wykres:", png)
