#!/usr/bin/env python3
"""[03.12] Symulacja zamknietej petli: regulator Ciagly PI (port z firmware, stale 3.58.41) na modelu nr 2.
Niepewnosc obiektu: identyfikacja nie rozstrzyga zwloki ognia (tauF 3..40 min daje ten sam RMSE), wiec kazdy wariant
regulatora sprawdzamy na TRZECH obiektach (tauF 8 / 25 / 40 z dopasowanymi b, leak0, G) i w 3 scenariuszach:
  noc    : G stale (P75 danego dopasowania = mocny ogien, jak noc 02/03.12), start 2 K nad zadana
  dzien  : G nizsze (P25), start 5 K pod zadana
  zasyp  : G rosnie skokowo o 60 % w 90. min na 40 min (porcja trocin z mieszadla), potem wraca
Ocena od 90. minuty, 8 h, pompa 1 min / 20 min, czujnik 0,1 K + podskok ~0,8 K po starcie pompy (jak w danych)."""
import math, random, numpy as np
import sym_pi
from sym_pi import PI, u_z_pozycji
from model2 import bump
sym_pi.UCZ = 0.25

# obiekty z identyfikacja2 (profil po tauF): b, leak0, G P25/P75, c=0 (pompa = czesc strat b), delta podskoku
OBIEKTY = {
    # sigG/tauG: zaklocenie paliwa skalibrowane tak, by regulator 3.58.41 na scenariuszu 'noc' dawal to, co noc 02/03.12
    # (std ~1,9 K, ~74 % w ±2 K, ~8,5 ruchu/h) — patrz WYNIKI-przeglad-grudzien.md
    'tauF 8':  dict(tauF=8,  b=0.0039, leak0=0.06, G25=0.13, G75=0.42, sigG=0.8, tauG=60),
    'tauF 25': dict(tauF=25, b=0.0108, leak0=0.35, G25=0.33, G75=0.68, sigG=0.3, tauG=30),
    'tauF 40': dict(tauF=40, b=0.0180, leak0=0.44, G25=0.54, G75=1.06, sigG=0.3, tauG=30),
}
DELTA = 0.8
SIG_G = 0.0; TAU_G = 30.0   # zaklocenie paliwa: G(t) = G0*exp(g), g = AR(1) o std SIG_G i czasie korelacji TAU_G min

def symuluj(ob, scen, reg, minut=480, seed=1):
    rnd = random.Random(seed); o = OBIEKTY[ob]
    G0 = o['G75'] if scen in ('noc', 'zasyp') else o['G25']
    # stan ustalony dla u startowego: T0 = 20 + F/b
    Tb = reg.zad + (2 if scen == 'noc' else -5 if scen == 'dzien' else 0)
    u0 = u_z_pozycji(reg.k, reg.s); F = (o['leak0'] + (1 - o['leak0']) * u0) * G0
    err = []; prz = []; tp = 99; g = 0.0; a_g = math.exp(-1 / o.get('tauG', TAU_G)); s_g = o.get('sigG', SIG_G) * math.sqrt(1 - a_g * a_g)
    for t in range(minut):
        g = a_g * g + rnd.gauss(0, s_g)
        G = G0 * math.exp(g) * (1.6 if (scen == 'zasyp' and 90 <= t < 130) else 1.0)
        pompa = (t % 21) == 0
        u = u_z_pozycji(reg.k, reg.s)
        F += ((o['leak0'] + (1 - o['leak0']) * u) * G - F) / o['tauF']
        Tb += F - o['b'] * (Tb - 20) + rnd.gauss(0, 0.08)
        tp = 0 if pompa else tp + 1
        Tm = round((Tb + DELTA * bump(tp)) * 10) / 10
        ruch = reg.krok(t, Tm, pompa)
        prz.append((t, Tb, Tm, reg.k, reg.s, reg.u, reg.Tpred, pompa, ruch))
        err.append(Tb - reg.zad)
    e = np.array(err[90:])
    return dict(mae=np.mean(np.abs(e)), std=e.std(), w2=np.mean(np.abs(e) <= 2) * 100, maxp=e.max(), minp=e.min(), ruchy=reg.ruchy / (minut / 60)), prz

def reg(**kw):
    base = dict(kp=0.08, ki=0.004, wyprz=30, min_n=10, prog=10, odstep=5, kMax=180, sMin=0, alpha=0.4, d_start=1.0, wyprz_u=True, k0=0, s0=40)
    base.update(kw); return PI(55, **base)

WARIANTY = {
    'A dzis 3.58.41 (kp.08 ki.004 wyprz30*u D1)': dict(),
    'B A + wyprz 0 (Tpred=Tf)':                  dict(wyprz=0),
    'C B + D 0 (bez poprawki czujnika)':         dict(wyprz=0, d_start=0.0),
    'D C + ki .002':                             dict(wyprz=0, d_start=0.0, ki=0.002),
    'E C + ki .001':                             dict(wyprz=0, d_start=0.0, ki=0.001),
    'F C + ki .001 kp .06':                      dict(wyprz=0, d_start=0.0, ki=0.001, kp=0.06),
    'G C + ki .001 kp .12':                      dict(wyprz=0, d_start=0.0, ki=0.001, kp=0.12),
    'H C + ki .0005 kp .08':                     dict(wyprz=0, d_start=0.0, ki=0.0005),
    'I E + alpha .2':                            dict(wyprz=0, d_start=0.0, ki=0.001, alpha=0.2),
    'J E + odstep 10':                           dict(wyprz=0, d_start=0.0, ki=0.001, odstep=10),
    'K A + ki .001 (wyprz zostaje)':             dict(ki=0.001),
    'L A + ki .002 (wyprz zostaje)':             dict(ki=0.002),
    'M K + D 0':                                 dict(ki=0.001, d_start=0.0),
    'N M + kp .12':                              dict(ki=0.001, d_start=0.0, kp=0.12),
    'O A + wyprz 10 staly, ki .001, D 0':        dict(ki=0.001, d_start=0.0, wyprz=10, wyprz_u=False),
    'P M + alpha 1/21 (jak srednia z cyklu)':    dict(ki=0.001, d_start=0.0, alpha=1/21),
    'R A + kp .04 (tylko kp)':                   dict(kp=0.04),
    'S A + ki .002 kp .06':                      dict(ki=0.002, kp=0.06),
}
if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == '--csv':
        w = [k for k in WARIANTY if k.startswith(sys.argv[2])][0]; r, prz = symuluj(sys.argv[3], sys.argv[4], reg(**WARIANTY[w]))
        print("min,T_true,T_meas,k,s,u,pred,pompa,ruch")
        for x in prz: print(",".join(f"{v:.2f}" if isinstance(v, float) else str(int(v)) for v in x)); sys.exit()
    print(f"{'wariant':46s}| obiekt  | scen. | |e| | std | ±2% | max+ | max- | ruchy/h")
    for nazwa, kw in WARIANTY.items():
        agg = []
        for ob in OBIEKTY:
            for sc in ('noc', 'dzien', 'zasyp'):
                acc = [symuluj(ob, sc, reg(**kw), seed=s)[0] for s in range(4)]
                m = {k: np.mean([a[k] for a in acc]) for k in acc[0]}; agg.append(m)
                print(f"{nazwa:46s}| {ob:7s} | {sc:5s} | {m['mae']:4.2f}| {m['std']:4.2f}| {m['w2']:3.0f} | {m['maxp']:+4.1f} | {m['minp']:+4.1f} | {m['ruchy']:4.1f}")
        m = {k: np.mean([a[k] for a in agg]) for k in agg[0]}
        print(f"{'   SREDNIA ' + nazwa[:2]:46s}|         |       | {m['mae']:4.2f}| {m['std']:4.2f}| {m['w2']:3.0f} | {m['maxp']:+4.1f} | {m['minp']:+4.1f} | {m['ruchy']:4.1f}\n")
