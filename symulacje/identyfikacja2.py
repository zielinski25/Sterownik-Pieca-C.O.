#!/usr/bin/env python3
"""Identyfikacja modelu nr 2 na danych od 30.11 (piec w pracy). Parametry wspolne: b, c, tauF, tauMix, leak0, delta;
G osobno na okno 2 h. Wynik: okna2.json."""
import json, math, datetime, numpy as np
from scipy.optimize import least_squares
from dane import wczytaj_wszystko, odcinki_ciagle, L
from model2 import symuluj
OKNO_H = 2
def main():
    d = wczytaj_wszystko()
    t0 = datetime.datetime(2026, 11, 30, 0, 0, tzinfo=datetime.timezone.utc).timestamp()
    segs = [(a, b) for a, b in odcinki_ciagle(d['ts']) if d['ts'][a] >= t0 and d['T'][a:b].mean() >= 38 and b - a >= 90]
    okna = []
    for si, (a, b) in enumerate(segs):
        idx = ((d['ts'][a:b] - d['ts'][a]) // (OKNO_H * 3600)).astype(int)
        for w in range(idx.max() + 1):
            sel = np.where(idx == w)[0]
            if len(sel) < 40: continue
            okna.append((si, a + sel[0], a + sel[-1] + 1))
    nw = len(okna)
    def resid(theta):
        out = []
        for si, (a, bb) in enumerate(segs):
            seg = np.zeros(bb - a, dtype=int); gw = []
            for wi, (s2, i0, i1) in enumerate(okna):
                if s2 != si: continue
                seg[i0 - a:i1 - a] = len(gw); gw.append(theta[6 + wi])
            if not gw: continue
            th = np.concatenate([theta[:6], gw])
            out.append(symuluj(th, d['U'][a:bb], d['P'][a:bb], d['R'][a:bb], d['T'][a], seg, len(gw)) - d['T'][a:bb])
        return np.concatenate(out)
    x0 = np.array([0.005, 0.10, 5.0, 6.0, 0.2, 0.8] + [0.5] * nw)
    lo = np.array([0.0, 0.0, 1.0, 1.5, 0.0, 0.0] + [0.0] * nw)
    hi = np.array([0.03, 0.6, 40.0, 30.0, 0.7, 3.0] + [5.0] * nw)
    r = least_squares(resid, x0, bounds=(lo, hi), max_nfev=200)
    res = resid(r.x); rmse = math.sqrt(np.mean(res ** 2))
    b, c, tauF, tauMix, leak0, delta = r.x[:6]
    print(f"RMSE {rmse:.2f} C (n={len(res)})  b={b:.4f}/min  c={c:.3f}  tauF={tauF:.1f} min  tauMix={tauMix:.1f} min  leak0={leak0:.3f}  delta(bump)={delta:.2f} K")
    lib = []
    for wi, (si, i0, i1) in enumerate(okna):
        G = r.x[6 + wi]; Tm = d['T'][i0:i1].mean(); Um = d['U'][i0:i1].mean()
        print(f"  {L(d['ts'][i0]):%m-%d %H:%M} n={i1-i0:4d} G={G:5.3f} C/min  T sr={Tm:5.1f}  u sr={Um:.2f}  PI={d['pi'][i0:i1].mean()*100:3.0f}%")
        lib.append(dict(start=str(L(d['ts'][i0])), n=int(i1 - i0), G=float(G), T_sr=float(Tm), u_sr=float(Um), T0=float(d['T'][i0]), pi=float(d['pi'][i0:i1].mean())))
    json.dump(dict(b=float(b), c=float(c), tauF=float(tauF), tauMix=float(tauMix), leak0=float(leak0), delta=float(delta), rmse=rmse, okna=lib), open('okna2.json', 'w'), indent=1)
    Gs = np.array([o['G'] for o in lib])
    print(f"\nG: min {Gs.min():.3f} 25% {np.percentile(Gs,25):.3f} mediana {np.median(Gs):.3f} 75% {np.percentile(Gs,75):.3f} max {Gs.max():.3f} (okien {len(Gs)})")
    # wzmocnienie statyczne i stala czasowa obiektu
    duty = 1 / 21
    for G in (np.percentile(Gs, 25), np.median(Gs), np.percentile(Gs, 75), Gs.max()):
        kk = G * (1 - leak0) / (b + c * duty); tau = 1 / (b + c * duty)
        print(f"  G={G:.2f}: wzmocnienie K = {kk:6.1f} K na 1,0 u ({kk*0.1:5.1f} K na 0,1 u), stala czasowa {tau:5.0f} min, zwloka ~{tauF:.0f}+{tauMix:.0f} min")
if __name__ == '__main__': main()
