#!/usr/bin/env python3
"""
sym_wiatr.py — czy wiatr (ciąg kominowy) może robić takie wahania jak paliwo? (04.12)

Fizyka:
  * ciąg kominowy (efekt kominowy) Δp = g·h·(ρ_zewn − ρ_spalin); h ≈ 7 m, spaliny 150 °C:
    zewn −7 °C → 33,8 Pa, 0 °C → 31,5 Pa, +6 °C → 29,6 Pa  ⇒ temperatura zewnętrzna zmienia ciąg o ±7 % — mało.
  * wiatr: ciśnienie dynamiczne 0,5·ρ·v²: 3 m/s → 6 Pa, 6 m/s → 23 Pa, 10 m/s → 64 Pa, 15 m/s → 145 Pa.
    Na komin/kotłownię działa tylko część (współczynnik Cp ≈ 0,3 — nasada, osłonięcie, kierunek), ale przy
    10 m/s to już +60 % ciągu, a przepływ powietrza ∝ √Δp ⇒ ×1,27. Czyli wiatr MOŻE zmieniać ilość powietrza
    w piecu tak jak ruch syberka o kilkadziesiąt procent — i to niezależnie od regulatora.
Model: powietrze efektywne = u · m(v),  m(v) = √(1 + Cp·0,5·ρ·v² / Δp_kominowe).
Wiatr v(t) = v_śr + wolny dryf (τ 3 h) + porywy (τ 10 min). Regulator PI jak w firmware, piec jak w sym3 (A wolny / B szybki).
Scenariusze: wiatr stały (słaby/umiarkowany/silny), „front” (2 → 10 m/s w 2 h), z paliwem i bez.
"""
import numpy as np
from sym3 import PI, ZAD, PROFIL, u_z_pozycji, std_pasma, zakres_1h, okres_wahan

CP = 0.3; DP0 = 31.0; RHO = 1.29

def mnoznik(v):
    return np.sqrt(1.0 + CP * 0.5 * RHO * v * v / DP0)

def wiatr(minut, v_sr, seed, sig_dryf=0.3, sig_poryw=0.25, front=None):
    rng = np.random.default_rng(seed + 1000)
    v = np.empty(minut); d = 0.0; p = 0.0
    for i in range(minut):
        d += (-d / 180.0) + rng.normal(0, sig_dryf * v_sr / np.sqrt(180.0))
        p += (-p / 10.0) + rng.normal(0, sig_poryw * v_sr / np.sqrt(10.0))
        base = v_sr
        if front is not None:
            t0, t1, v0, v1 = front
            base = v0 if i < t0 else (v1 if i > t1 else v0 + (v1 - v0) * (i - t0) / (t1 - t0))
        v[i] = max(0.0, base + d + p)
    return v

def noc_w(kp, ti, kprim=0.8, th=13, tau=195.0, minut=600, seed=1, sig_rw=0.0, zdarzenia=False, wyprz=10,
          alpha=0.4, w_max=0.12, v_sr=3.0, front=None, wiatr_on=True, k0=0, s0=40, prog=10):
    """k0/s0 = pozycja startowa serw = punkt pracy: (0,40) → u0 7 % (dużo paliwa, jak 03–04.12);
    (0,90) → 30 %; (40,90) → 65 % (mało paliwa / wilgotne, jak 01–02.12)"""
    rng = np.random.default_rng(seed)
    b = 1.0 / tau
    reg = PI(ZAD, kp=kp, ki=kp / ti, wyprz=wyprz, min_n=10, prog=prog, odstep=5, kMax=180, sMin=0,
             alpha=alpha, d_start=1.0, wyprz_u=True, k0=k0, s0=s0)
    u0 = u_z_pozycji(k0, s0)
    V = wiatr(minut, v_sr, seed, front=front) if wiatr_on else np.zeros(minut)
    m0 = mnoznik(v_sr if front is None else front[2])          # regulator startuje w równowadze przy wietrze startowym
    T = ZAD; Ub = [u0 * m0] * (th + 1)
    c0 = b * (ZAD - 20) - kprim * u0 * m0
    faza = 10; Tlog = []; Ulog = []; w = 0.0
    for i in range(minut):
        pompa = (i % 21) == 0
        if pompa: faza = 0
        Tm = round((T + PROFIL[min(faza, 20)]) * 4) / 4
        reg.krok(i, Tm, pompa); faza += 1
        u = u_z_pozycji(reg.k, reg.s)
        Ub.append(u * mnoznik(V[i]))
        w += rng.normal(0, sig_rw)
        if zdarzenia and rng.random() < 1 / 240: w += rng.choice([-0.04, +0.06])
        w = min(max(w, -w_max), w_max)
        T += kprim * Ub[-1 - th] + c0 + w - b * (T - 20)
        Tlog.append(T); Ulog.append(u)
    Tl = np.array(Tlog[60:]); e = Tl - ZAD; Ul = np.array(Ulog[60:])
    return dict(std=e.std(), pasmo=std_pasma(Tl), w2=np.mean(np.abs(e) <= 2) * 100, mx=e.max(), mn=e.min(),
                ruchy=reg.ruchy / (minut / 60), zakres1h=zakres_1h(Tl), u_sr=Ul.mean() * 100, u_min=Ul.min() * 100,
                zamk=np.mean(Ul <= 0.045) * 100)

MODELE = {'A wolny': dict(kprim=0.8, th=13, tau=195.0, w_max=0.12, sig_rw=0.048),
          'B szybki': dict(kprim=1.2, th=5, tau=15.0, w_max=0.4, sig_rw=0.032)}

def srednio(fn, seeds=range(1, 6)):
    rs = [fn(s) for s in seeds]
    return {k: float(np.mean([r[k] for r in rs])) for k in rs[0]}

if __name__ == '__main__':
    print("m(v): " + "  ".join(f"{v} m/s → ×{mnoznik(v):.2f}" for v in (0, 3, 5, 8, 10, 15)))
    print()
    for nazwa, M in MODELE.items():
        print(f"=== model {nazwa} ===")
        print(f"{'scenariusz':34s} {'nastawy':9s} {'pasmo':>6s} {'1h':>5s} {'±2%':>5s} {'min':>5s} {'max':>5s} {'u_śr%':>6s} {'zamk%':>6s} {'ruchy/h':>7s}")
        for opis, kw in [("bez zakłóceń (kontrola)", dict(wiatr_on=False)),
                         ("u0 65 %: wiatr 5 m/s", dict(v_sr=5, k0=40, s0=90)),
                         ("u0 65 %: wiatr 12 m/s", dict(v_sr=12, k0=40, s0=90)),
                         ("u0 65 %: front 2→10 m/s", dict(v_sr=2, front=(180, 300, 2, 10), k0=40, s0=90)),
                         ("u0 30 %: wiatr 12 m/s", dict(v_sr=12, k0=0, s0=90)),
                         ("wiatr 2 m/s (cisza, wyż)", dict(v_sr=2)),
                         ("wiatr 5 m/s", dict(v_sr=5)),
                         ("wiatr 8 m/s", dict(v_sr=8)),
                         ("wiatr 12 m/s (wichura)", dict(v_sr=12)),
                         ("front: 2→10 m/s w 2 h", dict(v_sr=2, front=(180, 300, 2, 10))),
                         ("paliwo samo (jak sym3)", dict(wiatr_on=False, sig_rw=M['sig_rw'], zdarzenia=True)),
                         ("paliwo + wiatr 5 m/s", dict(v_sr=5, sig_rw=M['sig_rw'], zdarzenia=True)),
                         ("paliwo + wiatr 12 m/s", dict(v_sr=12, sig_rw=M['sig_rw'], zdarzenia=True))]:
            for kp, ti in ((0.08, 50), (0.05, 50)):
                base = dict(kprim=M['kprim'], th=M['th'], tau=M['tau'], w_max=M['w_max']); base.update(kw)
                r = srednio(lambda s: noc_w(kp, ti, seed=s, **base))
                print(f"{opis:34s} {kp:.2f}/{ti:<4d} {r['pasmo']:6.2f} {r['zakres1h']:5.1f} {r['w2']:5.0f} {r['mn']:+5.1f} {r['mx']:+5.1f} {r['u_sr']:6.0f} {r['zamk']:6.0f} {r['ruchy']:7.1f}")
        print()
