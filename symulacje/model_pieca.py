#!/usr/bin/env python3
"""Identyfikacja prostego modelu pieca z telemetrii 1-min (eksport RTDB).

Model (krok 1 min):
  moc ognia  F  <- F + (u_eff*G(t) - F)/tauF        (opoznienie ognia za powietrzem)
  T_true     <- T_true + F - b*(T_true-20) - c*P*(T_true-T_powrot)
  T_meas     =  T_true - D*(1-exp(-(tau_pompy-1)/8)) gdy pompa stoi >1 min (artefakt czujnika)
G(t) = wzmocnienie paliwa, stale w oknach 2 h (stan zasypu).
u_eff z geometrii firmware (LEAK 0.30, q 3, klapa 180 serwa = 100 st. klapy).
"""
import json, math, sys, datetime
import numpy as np
from scipy.optimize import least_squares

LEAK = 0.30; Q = 3.0
def A(k):
    kk = min(max(k, 0), 180) * 100 / 180; kk = min(kk, 90)
    return min(161 * math.sin(math.radians(kk)) / 112, 1.0)
def Dd(s):
    s = min(max(s, 0), 90); return 1 - 0.5 * math.cos(math.radians(s))
def ueff(k, s): return (LEAK + (1 - LEAK) * A(k)) * Dd(s) ** Q

def wczytaj(path):
    d = json.load(open(path))
    rows = sorted(d.values(), key=lambda r: r['ts'])
    ts = np.array([r['ts'] for r in rows])
    T = np.array([r['a'][2] / 10 for r in rows])
    R = np.array([r['a'][4] / 10 for r in rows])
    P = np.array([r['state'] & 1 for r in rows])
    K = np.array([r['k'] for r in rows]); S = np.array([r['s'] for r in rows])
    U = np.array([ueff(k, s) for k, s in zip(K, S)])
    return ts, T, R, P, K, S, U

def symuluj(theta, U, P, R, T0, seg, nseg, tau_art=8.0):
    b, c, D, tauF, leak0 = theta[:5]; G = theta[5:5 + nseg]
    n = len(U); Tt = T0; F = (leak0 + (1 - leak0) * U[0]) * G[seg[0]]; tp = 0.0
    out = np.empty(n)
    for i in range(n):
        F += ((leak0 + (1 - leak0) * U[i]) * G[seg[i]] - F) / max(tauF, 1.0)
        if i > 0:
            Tt += F - b * (Tt - 20) - c * P[i - 1] * (Tt - R[i - 1])
        tp = 0.0 if P[i] else tp + 1
        art = 0.0 if tp <= 1 else D * (1 - math.exp(-(tp - 1) / tau_art))
        out[i] = Tt - art
    return out

def dopasuj(path, seg_h=2):
    ts, T, R, P, K, S, U = wczytaj(path)
    # tylko ciagle odcinki (brak dziur > 90 s) - dziury przerywamy resetem T
    seg = (((ts - ts[0]) / 3600) // seg_h).astype(int); nseg = int(seg.max()) + 1
    def resid(theta):
        sim = symuluj(theta, U, P, R, T[0], seg, nseg)
        return sim - T
    x0 = np.array([0.01, 0.003, 2.5, 6.0, 0.1] + [0.5] * nseg)
    lo = np.array([0.0, 0.0, 0.0, 1.0, 0.0] + [0.0] * nseg)
    hi = np.array([0.1, 0.1, 8.0, 30.0, 0.9] + [10.0] * nseg)
    r = least_squares(resid, x0, bounds=(lo, hi), max_nfev=400)
    sim = symuluj(r.x, U, P, R, T[0], seg, nseg)
    rmse = math.sqrt(np.mean((sim - T) ** 2))
    return r.x, nseg, rmse, (ts, T, R, P, K, S, U, seg)

if __name__ == '__main__':
    path = sys.argv[1]
    x, nseg, rmse, data = dopasuj(path)
    ts = data[0]
    print(f"RMSE {rmse:.2f} C  b={x[0]:.4f} c={x[1]:.4f} D={x[2]:.2f} tauF={x[3]:.1f} leak0={x[4]:.2f}")
    for i in range(nseg):
        t0 = datetime.datetime.utcfromtimestamp(ts[0] + i * 7200) + datetime.timedelta(hours=1)
        print(f"  G[{t0:%H:%M}+2h] = {x[5 + i]:.3f} C/min przy u=1")
