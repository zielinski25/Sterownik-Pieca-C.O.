#!/usr/bin/env python3
"""
sym_ograc.py — „jak ogarnąć ten piec” (04.12): porównanie środków zaradczych na modelu A (wolny, θ 13, τ 195)
w warunkach z 04.12 w dzień: mocny ogień (przy zamkniętym powietrzu piec sam dąży do ~63 °C), dołek pompowy 2,5 °C.

Warianty:
  bazowy      — PI 0,05/50 jak firmware (przewidywanie 10 min·u/0,5, poprawka pompy uczona)
  mrozenie    — po starcie pompy przez 15 min horyzont przewidywania = 0 (regulator nie reaguje na dołek pompowy)
  bez_wyprz   — przewidywanie z nachylenia wyłączone na stałe
  szczelny    — przeciek przy zamkniętym powietrzu zmniejszony o połowę (uszczelnienie / regulator ciągu)
  pompa+      — gdy T > zad+2: odbiór ciepła ×1,8 (pompa 1 min / 10 min zamiast 1/20) — parametr zgadywany!
  zad58       — zadana 58 zamiast 55
  kombinacja  — mrozenie + szczelny
"""
import numpy as np
from sym3 import PI, PROFIL, u_z_pozycji, std_pasma, zakres_1h
from sym_pi import u_min

def noc(kp=0.05, ti=50, zad=55.0, kprim=0.8, th=13, tau=195.0, minut=720, seed=1, sig_rw=0.048, w_max=0.12,
        T_zamk=63.0, art=2.5, mrozenie=0, wyprz=10, szczelny=1.0, pompa_plus=1.0, wyprz_u=True):
    rng = np.random.default_rng(seed); b = 1.0 / tau
    reg = PI(zad, kp=kp, ki=kp / ti, wyprz=wyprz, min_n=10, prog=10, odstep=5, kMax=180, sMin=0,
             alpha=0.4, d_start=1.0, wyprz_u=wyprz_u, k0=0, s0=40)
    umin = u_min(0)
    # c0 tak, by przy zamkniętym powietrzu (umin) równowaga była T_zamk — „mocny ogień”
    c0 = b * (T_zamk - 20) - kprim * umin
    T = zad; Ub = [u_z_pozycji(0, 40)] * (th + 1); faza = 10; Tlog = []; Ulog = []; w = 0.0; ost_pompa = -99
    for i in range(minut):
        pompa = (i % 21) == 0
        if pompa: faza = 0; ost_pompa = i
        Tm = round((T + art * PROFIL[min(faza, 20)]) * 4) / 4
        reg.wyprz = 0 if (mrozenie and i - ost_pompa < mrozenie) else wyprz
        reg.krok(i, Tm, pompa); faza += 1
        u = u_z_pozycji(reg.k, reg.s)
        Ub.append(max(u - umin * (1 - szczelny), 0.0))
        w += rng.normal(0, sig_rw)
        if rng.random() < 1 / 240: w += rng.choice([-0.04, +0.06])
        w = min(max(w, -w_max), w_max)
        strata = b * (pompa_plus if T > zad + 2 else 1.0)
        T += kprim * Ub[-1 - th] + c0 + w - strata * (T - 20)
        Tlog.append(T); Ulog.append(u)
    Tl = np.array(Tlog[60:]); Ul = np.array(Ulog[60:])
    return dict(sr=Tl.mean(), pasmo=std_pasma(Tl), zakres1h=zakres_1h(Tl), mx=Tl.max(), mn=Tl.min(),
                p62=np.mean(Tl > 62) * 100, p52=np.mean(Tl < 52) * 100, zamk=np.mean(Ul <= umin + 1e-3) * 100,
                ruchy=reg.ruchy / (minut / 60))

def srednio(fn, seeds=range(1, 9)):
    rs = [fn(s) for s in seeds]; return {k: float(np.mean([r[k] for r in rs])) for k in rs[0]}

WAR = [("bazowy 0,05/50", {}),
       ("bazowy 0,08/50", dict(kp=0.08)),
       ("mrożenie 15 min po pompie", dict(mrozenie=15)),
       ("bez przewidywania", dict(wyprz=0)),
       ("szczelny (przeciek ÷2)", dict(szczelny=0.5)),
       ("pompa+ (×1,8 gdy T>zad+2)", dict(pompa_plus=1.8)),
       ("zadana 58", dict(zad=58.0)),
       ("mrożenie + szczelny", dict(mrozenie=15, szczelny=0.5)),
       ("mrożenie + pompa+", dict(mrozenie=15, pompa_plus=1.8)),
       ("wszystko (mroż+szcz+pompa+)", dict(mrozenie=15, szczelny=0.5, pompa_plus=1.8))]

if __name__ == '__main__':
    for T_zamk, art, opis in [(63.0, 2.5, "MOCNY OGIEŃ (04.12 dzień: zamknięte → 63 °C, dołek pompy 2,5 °C)"),
                              (50.0, 1.0, "SŁABSZY OGIEŃ (noc: zamknięte → 50 °C, dołek pompy 1,0 °C)")]:
        print(f"=== {opis} ===")
        print(f"{'wariant':30s} {'T śr':>5s} {'pasmo':>6s} {'1h':>5s} {'min':>5s} {'max':>5s} {'>62%':>5s} {'<52%':>5s} {'zamk%':>6s} {'ruchy/h':>7s}")
        for nazwa, kw in WAR:
            r = srednio(lambda s: noc(seed=s, T_zamk=T_zamk, art=art, **kw))
            print(f"{nazwa:30s} {r['sr']:5.1f} {r['pasmo']:6.2f} {r['zakres1h']:5.1f} {r['mn']:5.1f} {r['mx']:5.1f} {r['p62']:5.0f} {r['p52']:5.0f} {r['zamk']:6.0f} {r['ruchy']:7.1f}")
        print()
