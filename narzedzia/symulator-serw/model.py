# -*- coding: utf-8 -*-
"""Model kotła (trociniak -> piec C.O.) dopasowany do nocy 30.11->1.12.
Stan: T (kocioł), F (moc ognia, 0..1, opóźniona pierwszego rzędu za zadanym powietrzem).
dF/dt = (u - F)/tau
dT/dt = a*F - b*(T - Tref) - pompa*h*(T - Tpowrot)      [K/h]
u = (leak + (1-leak)*A_klapy(k)) * D_syberka(s)**q
Geometria: klapa 16x7 cm zawias u góry -> A = min(1, 161 sin k / 112); syberek pół-motylek D = 1 - 0.5 cos s.
"""
import json, math, datetime
import numpy as np

def load_night(paths, t0):
    recs = {}
    def walk(n):
        if not isinstance(n, dict): return
        if "ts" in n and "a" in n: recs[n["ts"]] = n; return
        for v in n.values(): walk(v)
    for p in paths: walk(json.load(open(p, encoding="utf-8")))
    ts = [t for t in sorted(recs) if t >= t0]
    tm = np.arange(ts[0], ts[-1] + 1, 60)
    g = lambda f: np.interp(tm, ts, np.array([f(recs[t]) for t in ts], float))
    d = dict(tm=tm, T=g(lambda r: r['a'][2] / 10), R=g(lambda r: r['a'][4] / 10), J=g(lambda r: r['a'][7] / 10),
             K=g(lambda r: r['k']), S=g(lambda r: r['s']), P=g(lambda r: r['state'] & 1) > 0.5)
    return d

def a_klapy(k):
    k = max(0.0, min(float(k), 90.0))
    return min(1.0, 161.0 * math.sin(math.radians(k)) / 112.0)

def d_syberka(s):
    return 1.0 - 0.5 * math.cos(math.radians(max(0.0, min(float(s), 90.0))))

def u_of(k, s, leak, q):
    return (leak + (1 - leak) * a_klapy(k)) * d_syberka(s) ** q

class Kociol:
    def __init__(self, par):
        self.a, self.b, self.Tref, self.tau, self.leak, self.q, self.h = par
    def step(self, T, F, k, s, pump, Tret, dt_min=1.0):
        u = u_of(k, s, self.leak, self.q)
        F = F + (u - F) * dt_min / self.tau
        dT = self.a * F - self.b * (T - self.Tref) - (self.h * (T - Tret) if pump else 0.0)
        T = T + dT * dt_min / 60.0
        return T, F

def simulate_replay(par, d):
    """Odtwarza noc z zapisanymi k, s, pompą i powrotem - zwraca T symulowane."""
    m = Kociol(par); T = d['T'][0]; F = u_of(d['K'][0], d['S'][0], m.leak, m.q)
    out = np.empty(len(d['tm']))
    for i in range(len(d['tm'])):
        out[i] = T
        T, F = m.step(T, F, d['K'][i], d['S'][i], d['P'][i], d['R'][i])
    return out
