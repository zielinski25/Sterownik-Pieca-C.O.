#!/usr/bin/env python3
"""[05.12] sym_pompa — czy regulator ma „nie ruszać” tego, co robi pompa, i sterować tylko pomiędzy?

Pomysł użytkownika: dołek/górka po starcie pompy to artefakt czujnika (mieszanie wody), który sam się cofa po ~20 min.
Regulator nie powinien na niego reagować — ma sterować „poza nim”. Warianty (wszystkie do zrobienia w firmware,
żaden nie wymaga nowej elektroniki):
  bazowy      — regulator jak w 3.58.42 (EMA 0,4, przewidywanie, nauka poprawki D).
  zamroż N    — po starcie pompy regulator przez N min nic nie robi (nie liczy, nie rusza serw); potem normalnie.
  trzymaj N   — przez N min po starcie pompy regulator dostaje temperaturę sprzed startu pompy (zamiast dołka),
                potem znów odczyt bieżący. Filtr i całka pracują, ale „nie widzą” dołka.
  MA21        — regulator dostaje średnią kroczącą z 21 min (okres pompy) — usuwa składową o okresie pompy.
  MA21+zamroż — oba.
  raz/cykl    — regulator liczy raz na cykl pompy (tuż przed następnym startem) ze średniej z całego cyklu,
                krok całki ×21 (PI z próbkowaniem 21 min).
  bez D       — jak bazowy, ale bez nauki poprawki D (sprawdzian, ile daje obecny mechanizm).
Model i zakłócenia: jak w sym_siatka (model dopasowany do 01–05.12, G(t) co 2 h, pompa i powrót z danych). Artefakt
czujnika: zmierzony kształt (PROFIL) × 1 (noc), × 2,5, × 4 (dzień ±4 °C) — zamiast wykładniczego z modelu, bo o niego chodzi.
Miary liczone na PRAWDZIWEJ temperaturze wody (Tt), nie na odczycie — artefakt jest w czujniku, nie w wodzie —
oraz rozrzut powietrza (std u) i ruchy serw. Okres oceny: 02.12 20:20 → koniec (PI, mocne palenie).
"""
import sys, math, json, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
from sym_pi import PI, u_z_pozycji
from sym_siatka import PROFIL, ma, miary, OD_PI, ZAD, przygotuj as _przygotuj
from dane import L

def przygotuj(plik='okna5d.json'):
    import sym_siatka
    from dane import wczytaj_wszystko
    d = wczytaj_wszystko(); ok = json.load(open(plik)); th = np.array(ok['theta']); ts = d['ts']
    seg = (((ts - ok['t0']) / 3600) // 2).astype(int); G = th[5:][np.clip(seg, 0, len(th) - 6)]
    gap = np.zeros(len(ts), bool); gap[np.where(np.diff(ts) > 600)[0] + 1] = True
    return dict(ts=ts, T=d['T'], R=d['R'], P=d['P'], U=d['U'], G=G, gap=gap, b=th[0], c=th[1], D=th[2], tauF=th[3], leak0=th[4])

class PIw(PI):
    """regulator firmware + warianty obsługi cyklu pompy"""
    def __init__(self, *a, zamroz=0, trzymaj=0, ma_n=0, raz_cykl=False, bez_d=False, **kw):
        super().__init__(*a, **kw)
        self.zamroz = zamroz; self.trzymaj = trzymaj; self.ma_n = ma_n; self.raz_cykl = raz_cykl; self.bez_d = bez_d
        self.t_start = None; self.T_przed = None; self.buf = []; self.pp = False; self.cykl = []
    def krok(self, t, Tsur, pompa):
        if pompa and not self.pp: self.t_start = t
        self.pp = pompa
        tau = (t - self.t_start) if self.t_start is not None else 99
        if self.bez_d: self.D = 0.0
        if self.trzymaj and tau < self.trzymaj and self.T_przed is not None: Tsur = self.T_przed
        elif not pompa: self.T_przed = Tsur
        if self.ma_n:
            self.buf.append(Tsur); self.buf = self.buf[-self.ma_n:]; Tsur = sum(self.buf) / len(self.buf)
        if self.raz_cykl:
            self.cykl.append(Tsur)
            if not (pompa and tau == 0 and len(self.cykl) > 5): return False
            Tc = sum(self.cykl[:-1]) / (len(self.cykl) - 1); n = len(self.cykl) - 1; self.cykl = [Tsur]
            ki0 = self.ki; self.ki = ki0 * n; r = super().krok(t, Tc, False); self.ki = ki0; return r
        if self.zamroz and tau < self.zamroz:
            self.pompaPrev = pompa; return False
        return super().krok(t, Tsur, pompa)

def odegraj(dat, kp, ti, wyprz, war, profil=1.0, alpha=0.4, zad=ZAD, zwroc=False):
    ts, Tm_real, R, P, Ur, G, gap = dat['ts'], dat['T'], dat['R'], dat['P'], dat['U'], dat['G'], dat['gap']
    b, c, leak0, tauF = dat['b'], dat['c'], dat['leak0'], dat['tauF']
    reg = PIw(zad, kp=kp, ki=kp / ti, wyprz=wyprz, min_n=10, prog=10, odstep=5, kMax=180, sMin=0,
              alpha=alpha, d_start=1.0, wyprz_u=True, k0=0, s0=40, **war)
    n = len(ts); Tt = Tm_real[0]; F = (leak0 + (1 - leak0) * Ur[0]) * G[0]; tp = 0.0
    Ttrue = np.empty(n); Tmeas = np.empty(n); Us = np.empty(n)
    for i in range(n):
        if gap[i]: Tt = Tm_real[i]; tp = 0.0; F = (leak0 + (1 - leak0) * Ur[i]) * G[i]
        pompa = bool(P[i]); tp = 0.0 if pompa else tp + 1
        tm = Tt + profil * (PROFIL_AMP[i] if PROFIL_AMP is not None else 1.0) * PROFIL[min(int(tp), 20)]
        reg.krok(i, round(tm * 4) / 4, pompa)
        u = u_z_pozycji(reg.k, reg.s)
        F += ((leak0 + (1 - leak0) * u) * G[i] - F) / tauF
        Tt += F - b * (Tt - 20) - c * P[i] * (Tt - R[i])
        Ttrue[i] = Tt; Tmeas[i] = tm; Us[i] = u
    m = np.ones(n, bool); m[:60] = False
    for g in np.where(gap)[0]: m[g:g + 60] = False
    m &= ts >= OD_PI
    r = miary(Ttrue[m], Us[m], zad); r['ruchy'] = reg.ruchy / (n / 60); r['ustd'] = float(Us[m].std() * 100)
    rm = miary(Tmeas[m], Us[m], zad); r['hust_cz'] = rm['hust']
    return (r, (ts, Tmeas, Ttrue, Us)) if zwroc else r

_D = None
PROFIL_AMP = None
def _init(d):
    global _D; _D = d
def _praca(a):
    nazwa, kp, ti, wy, war, prof = a
    return (nazwa, prof, odegraj(_D, kp / 1000, ti, wy, war, profil=prof))

NAGL = f"{'wariant':30s} | ×art | std T | pasmo | hust T | ±2% | max+ | max- | std u | ruch/h"
def wiersz(n, p, r): return (f"{n:30s} | {p:4.1f} | {r['std']:5.2f} | {r['pasmo']:5.2f} | {r['hust']:6.2f} | {r['w2']:3.0f} | {r['mx']:+4.1f} | {r['mn']:+4.1f} | "
                             f"{r['ustd']:5.1f} | {r['ruchy']:5.1f}")

WARIANTY = {
    'bazowy 80/50/10':            (80, 50, 10, {}),
    'bazowy bez nauki D':         (80, 50, 10, dict(bez_d=True)),
    'zamroż 5':                   (80, 50, 10, dict(zamroz=5)),
    'zamroż 10':                  (80, 50, 10, dict(zamroz=10)),
    'zamroż 15':                  (80, 50, 10, dict(zamroz=15)),
    'zamroż 18':                  (80, 50, 10, dict(zamroz=18)),
    'trzymaj 10':                 (80, 50, 10, dict(trzymaj=10)),
    'trzymaj 15':                 (80, 50, 10, dict(trzymaj=15)),
    'trzymaj 18':                 (80, 50, 10, dict(trzymaj=18)),
    'MA21':                       (80, 50, 10, dict(ma_n=21)),
    'MA21 wyprz 20':              (80, 50, 20, dict(ma_n=21)),
    'MA21 + zamroż 10':           (80, 50, 10, dict(ma_n=21, zamroz=10)),
    'MA11':                       (80, 50, 10, dict(ma_n=11)),
    'raz/cykl 80/50':             (80, 50, 10, dict(raz_cykl=True)),
    'raz/cykl 130/50':            (130, 50, 10, dict(raz_cykl=True)),
    'raz/cykl 200/50':            (200, 50, 10, dict(raz_cykl=True)),
    'raz/cykl 200/100':           (200, 100, 10, dict(raz_cykl=True)),
    'trzymaj 15, 130/50':         (130, 50, 10, dict(trzymaj=15)),
    'trzymaj 15, 130/130/45':     (130, 130, 45, dict(trzymaj=15)),
    'MA21, 130/130/45':           (130, 130, 45, dict(ma_n=21)),
    '140/50 (noc 04/05)':         (140, 50, 10, {}),
    '50/50/10 (04.12 dzień)':     (50, 50, 10, {}),
}

if __name__ == '__main__':
    t0 = time.time()
    for plik, nad in (('okna5d.json', {}), ('okna4d.json', {}), ('okna4d.json', dict(tauF=10.0)), ('okna4d.json', dict(tauF=10.0, leak0=0.5))):
        dat = przygotuj(plik); dat.update(nad)
        print(f"\n################ model {plik} {nad or ''}: leak0 {dat['leak0']:.2f} tauF {dat['tauF']:.0f} b {dat['b']:.4f} c {dat['c']:.4f} — dane {L(dat['ts'][0]):%d.%m} – {L(dat['ts'][-1]):%d.%m %H:%M}, ocena od 02.12 20:20 ################")
        zad = [(n, kp, ti, wy, war, prof) for n, (kp, ti, wy, war) in WARIANTY.items() for prof in (1.0, 2.5, 4.0)]
        with Pool(2, initializer=_init, initargs=(dat,)) as pool:
            wyn = pool.map(_praca, zad, chunksize=3)
        for prof in (1.0, 2.5, 4.0):
            print(f"\n--- artefakt pompy × {prof} ({'noc' if prof == 1 else 'dzień' if prof == 4 else 'pośrednio'}) — miary na PRAWDZIWEJ temperaturze wody ---"); print(NAGL)
            for n, p, r in sorted([w for w in wyn if w[1] == prof], key=lambda w: w[2]['std']): print(wiersz(n, p, r))
        # średnia po amplitudach — ranking łączny
        print("\n--- RANKING ŁĄCZNY (średnia std T / pasmo / std u po trzech amplitudach) ---")
        print(f"{'wariant':30s} | std T | pasmo | std u | ruch/h")
        gr = {}
        for n, p, r in wyn: gr.setdefault(n, []).append(r)
        for n, rr in sorted(gr.items(), key=lambda g: np.mean([r['std'] for r in g[1]])):
            print(f"{n:30s} | {np.mean([r['std'] for r in rr]):5.2f} | {np.mean([r['pasmo'] for r in rr]):5.2f} | {np.mean([r['ustd'] for r in rr]):5.1f} | {np.mean([r['ruchy'] for r in rr]):5.1f}")
    print(f"\nrazem {time.time()-t0:.0f} s")
