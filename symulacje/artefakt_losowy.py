#!/usr/bin/env python3
"""Sprawdzenie odpornosci wariantow A (3.58.38), S (okno>=10 + wyprz~u) i Y (S + alfa 0,4) na:
 - losowa amplitude artefaktu po pompie (kazdy impuls +-30 %, jak w tescie PC test_regulator_pi.cpp),
 - szum bialy czujnika sigma (zmierzony z eksportow: 0,08 K; test PC zaklada 0,3 K),
 - plant 'nocny' (szczelniejszy syberek: D(0)=0,3, wykladnik 5).
Powod: test PC regulatora (model z eksploracji 5) pokazal, ze alfa 0,4 podwaja liczbe ruchow przy losowym artefakcie,
podczas gdy siatka.py (artefakt staly) pokazywala poprawe. Uzycie: python3 artefakt_losowy.py"""
import math, random
import numpy as np
import sym_pi as SP

def symuluj(scen, reg, minut=300, seed=1, pompa_okres=20, pompa_czas=2, art_los=0.3, szum=0.08):
    rnd = random.Random(seed); p = SP.SCEN[scen]
    Tt = p['T0']; F = (p['leak0'] + (1 - p['leak0']) * SP.u_z_pozycji(reg.k, reg.s)) * p['G']; tp = 99.0; Dart = p['Dart']
    err = []
    for t in range(minut):
        G = p['G']
        pompa = (t % pompa_okres) < pompa_czas
        u = SP.u_z_pozycji(reg.k, reg.s)
        F += ((p['leak0'] + (1 - p['leak0']) * u) * G - F) / p['tauF']
        R = Tt - 12 - 3 * rnd.random()
        Tt += F - p['b'] * (Tt - 20) - (p['c'] * (Tt - R) if pompa else 0.0) + rnd.gauss(0, 0.05)
        if pompa and tp != 0.0: Dart = p['Dart'] * (1 + art_los * rnd.uniform(-1, 1))
        tp = 0.0 if pompa else tp + 1
        art = 0.0 if tp <= 1 else Dart * (1 - math.exp(-(tp - 1) / SP.TAU_ART))
        Tm = round((Tt - art + rnd.gauss(0, szum)) * 4) / 4
        reg.krok(t, Tm, pompa)
        err.append(Tt - reg.zad)
    err = np.array(err)[60:]
    return dict(mae=float(np.mean(np.abs(err))), w2=float(np.mean(np.abs(err) <= 2) * 100), maxp=float(err.max()), ruchy=reg.ruchy)

WAR = {'A  3.58.38': dict(), 'S  okno>=10 + wyprz~u': dict(min_n=10, wyprz_u=True), 'Y  S + alfa .4': dict(min_n=10, wyprz_u=True, alpha=0.4),
       'Y3 S + alfa .3': dict(min_n=10, wyprz_u=True, alpha=0.3)}
G_W = {0.3: 0.30, 0.6: 0.30, 1.0: 0.20, 1.5: 0.12, 2.0: 0.08}

def siatka(art_los, szum, nocny=False, seeds=(0, 1, 2)):
    org = SP.u_z_pozycji
    if nocny:
        SP.u_z_pozycji = lambda k, s: (SP.LEAK + (1 - SP.LEAK) * SP.A(k)) * (1 - 0.7 * math.cos(math.radians(min(max(s, 0), 90)))) ** 5
    out = {}
    try:
        for nazwa, ps in WAR.items():
            acc = {G: [] for G in G_W}
            for G in G_W:
                for tauF in (3.0, 8.0):
                    for ueq in (0.15, 0.5, 0.85):
                        b = max((G * (0.2 + 0.8 * ueq) - 0.0585) / 35.0, 0.002)
                        SP.SCEN['siatka'] = dict(G=G, leak0=0.20, b=b, c=0.045, tauF=tauF, Dart=3.0, T0=50 if ueq > 0.3 else 60, Gkoniec=None)
                        for sd in seeds:
                            acc[G].append(symuluj('siatka', SP.PI(55, **ps), seed=sd, art_los=art_los, szum=szum))
            mae = sum(np.mean([a['mae'] for a in acc[G]]) * w for G, w in G_W.items())
            w2 = sum(np.mean([a['w2'] for a in acc[G]]) * w for G, w in G_W.items())
            ru = sum(np.mean([a['ruchy'] for a in acc[G]]) * w for G, w in G_W.items()) / 5
            mx = max(np.mean([a['maxp'] for a in acc[G]]) for G in G_W)
            out[nazwa] = (mae, w2, ru, mx)
    finally:
        SP.u_z_pozycji = org
    return out

if __name__ == '__main__':
    for nocny in (False, True):
        for art_los, szum in ((0.0, 0.0), (0.3, 0.08), (0.3, 0.3), (0.5, 0.15)):
            print(f"\n== plant {'NOCNY (szczelny syberek)' if nocny else 'bazowy'}, artefakt +-{art_los*100:.0f} %, szum czujnika {szum} K ==")
            print(f"{'wariant':24s} | |e| waz | ±2°C | ruchy/h | przestrzal")
            for n, (mae, w2, ru, mx) in siatka(art_los, szum, nocny).items():
                print(f"{n:24s} | {mae:6.2f}  | {w2:4.0f} | {ru:5.1f}   | {mx:+5.1f}")
