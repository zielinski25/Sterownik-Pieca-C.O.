#!/usr/bin/env python3
"""Wspolna identyfikacja modelu pieca na WSZYSTKICH eksportach.
Parametry fizyczne (b straty, c odbior przy pompie, D artefakt czujnika, tauF zwloka ognia, leak0 udzial ognia
poza kontrola serw) sa WSPOLNE dla calego zbioru; wzmocnienie paliwa G osobne na kazde okno 2 h.
Wynik: symulacje/okna.json (biblioteka scenariuszy do sym_pi.py) + tabela na stdout."""
import json, math, sys
import numpy as np
from scipy.optimize import least_squares
from dane import wczytaj_wszystko, odcinki_ciagle, L
from model_pieca import symuluj

OKNO_H = 2
def przygotuj(d, min_T=38.0):
    segs = []
    for a, b in odcinki_ciagle(d['ts']):
        if d['T'][a:b].mean() < min_T: continue          # piec nie pali
        segs.append((a, b))
    return segs

def main():
    d = wczytaj_wszystko()
    segs = przygotuj(d)
    # okna 2h w obrebie odcinkow
    okna = []   # (seg_idx, i0, i1)
    for si, (a, b) in enumerate(segs):
        t0 = d['ts'][a]
        idx = ((d['ts'][a:b] - t0) // (OKNO_H * 3600)).astype(int)
        for w in range(idx.max() + 1):
            sel = np.where(idx == w)[0]
            if len(sel) < 40: continue
            okna.append((si, a + sel[0], a + sel[-1] + 1))
    nw = len(okna)
    # mapowanie probka -> okno (w obrebie segmentu)
    def resid(theta):
        b, c, D, tauF, leak0 = theta[:5]; G = theta[5:]
        out = []
        for si, (a, bb) in enumerate(segs):
            seg = np.zeros(bb - a, dtype=int); gw = []
            for wi, (s2, i0, i1) in enumerate(okna):
                if s2 != si: continue
                seg[i0 - a:i1 - a] = len(gw); gw.append(G[wi])
            if not gw: continue
            # probki poza oknami (koncowki < 40 probek) dostaja G sasiada
            th = np.concatenate([[b, c, D, tauF, leak0], gw])
            sim = symuluj(th, d['U'][a:bb], d['P'][a:bb], d['R'][a:bb], d['T'][a], seg, len(gw))
            out.append(sim - d['T'][a:bb])
        return np.concatenate(out)
    x0 = np.array([0.01, 0.04, 3.0, 3.0, 0.2] + [0.5] * nw)
    lo = np.array([0.0, 0.0, 0.0, 1.0, 0.0] + [0.0] * nw)
    hi = np.array([0.03, 0.15, 8.0, 20.0, 0.6] + [5.0] * nw)
    r = least_squares(resid, x0, bounds=(lo, hi), max_nfev=300, verbose=0)
    res = resid(r.x); rmse = math.sqrt(np.mean(res ** 2))
    b, c, D, tauF, leak0 = r.x[:5]
    print(f"RMSE {rmse:.2f} C  (n={len(res)})  b={b:.4f} c={c:.4f} D={D:.2f} K  tauF={tauF:.1f} min  leak0={leak0:.3f}")
    lib = []
    for wi, (si, i0, i1) in enumerate(okna):
        G = r.x[5 + wi]
        Tm = d['T'][i0:i1].mean(); Um = d['U'][i0:i1].mean()
        pumps = int(((d['P'][i0 + 1:i1] == 1) & (d['P'][i0:i1 - 1] == 0)).sum())
        okres = (i1 - i0) / max(pumps, 1)
        # blad lokalny
        print(f"  {L(d['ts'][i0]):%m-%d %H:%M}  n={i1-i0:4d}  G={G:5.3f} C/min  T sr={Tm:5.1f}  u sr={Um:.2f}  pompa co {okres:4.0f} min  PI={d['pi'][i0:i1].mean()*100:3.0f}%")
        lib.append(dict(start=str(L(d['ts'][i0])), n=int(i1 - i0), G=float(G), T_sr=float(Tm), u_sr=float(Um), pompa_okres=float(okres), T0=float(d['T'][i0]), pi=float(d['pi'][i0:i1].mean())))
    json.dump(dict(b=float(b), c=float(c), D=float(D), tauF=float(tauF), leak0=float(leak0), rmse=rmse, okna=lib), open('okna.json', 'w'), indent=1)
    Gs = np.array([o['G'] for o in lib])
    print(f"\nG: min {Gs.min():.3f}  25% {np.percentile(Gs,25):.3f}  mediana {np.median(Gs):.3f}  75% {np.percentile(Gs,75):.3f}  max {Gs.max():.3f}  (n okien {len(Gs)})")

if __name__ == '__main__':
    main()
