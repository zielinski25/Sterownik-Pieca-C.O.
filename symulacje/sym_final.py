#!/usr/bin/env python3
"""[05.12] Decyzja: przegląd nastaw PI w replayu na prawdziwych zakłóceniach (3 noce + cały okres PI), 3 modele siły powietrza.
Kryterium = to, o co chodzi użytkownikowi: trzymać temperaturę główną (czas w ±3 °C, brak ucieczek), nie ±0,1 std."""
import numpy as np, sys, time, itertools
from multiprocessing import Pool
from sym_replay import model, reszty, replay, noc
from _wsp import ts, T, U, n
from sym_siatka import OD_PI
MODELE = {'M1': model(), 'M3': model(tauF=10.0), 'M5': model(tauF=20.0, leak0=0.4)}
RESZTY = {k: reszty(m)[0] for k, m in MODELE.items()}
ODC = {'02/03': noc(2, 3), '03/04': noc(3, 4), '04/05': noc(4, 5), 'całość': (int(np.searchsorted(ts, OD_PI)), n)}
def ocena(Tt, Uu, zad=55):
    e = Tt - zad
    return dict(std=float(e.std()), w2=float(100 * (np.abs(e) <= 2).mean()), w3=float(100 * (np.abs(e) <= 3).mean()), w5=float(100 * (np.abs(e) > 5).mean()),
                mx=float(e.max()), mn=float(e.min()), ustd=float(Uu.std() * 100))
def praca(a):
    kp, ti, wy, mk = a; out = {}
    for onm, (s, e) in ODC.items():
        r = replay(MODELE[mk], RESZTY[mk], kp / 1000, ti, wy, {}, s, e)
        o = ocena(r['T'][60:], r['U'][60:]); o['ruchy'] = r['ruchy']; out[onm] = o
    return (kp, ti, wy, mk), out
if __name__ == '__main__':
    t0 = time.time()
    KP = [50, 80, 110, 140, 180, 220]; TI = [30, 50, 80, 120]; WY = [0, 10, 20]
    zad = [(kp, ti, wy, mk) for kp in KP for ti in TI for wy in WY for mk in MODELE]
    with Pool(2) as pool: res = dict(pool.map(praca, zad, chunksize=4))
    print(f'{len(zad)} replayów w {time.time()-t0:.0f} s')
    # pomiar dla odniesienia
    print('\nPOMIAR (rzeczywiste nastawy):', ' | '.join(f"{onm}: ±3 {ocena(T[s+60:e], U[s+60:e])['w3']:.0f} % std {ocena(T[s+60:e], U[s+60:e])['std']:.2f}" for onm, (s, e) in ODC.items()))
    # agregacja: średnia po modelach i odcinkach (noce ważone 1, całość 1)
    rows = []
    for kp, ti, wy in itertools.product(KP, TI, WY):
        per_m = {mk: res[(kp, ti, wy, mk)] for mk in MODELE}
        agg = lambda key, onm=None: np.mean([per_m[mk][o][key] for mk in MODELE for o in (ODC if onm is None else [onm])])
        rows.append(dict(kp=kp, ti=ti, wy=wy, w3=agg('w3'), w3c=agg('w3', 'całość'), w2=agg('w2'), w5=agg('w5'), std=agg('std'), stdc=agg('std', 'całość'), ustd=agg('ustd'), ruchy=agg('ruchy'),
                         mx=np.max([per_m[mk]['całość']['mx'] for mk in MODELE]), mn=np.min([per_m[mk]['całość']['mn'] for mk in MODELE]),
                         w3min=np.min([per_m[mk][o]['w3'] for mk in MODELE for o in ODC])))
    def tab(rs, tytul):
        print(f'\n{tytul}'); print(f"{'piKp':>4s} {'piTi':>4s} {'wyprz':>5s} | ±3 °C śr | ±3 najgorszy | ±2 | >5 °C | std noce+całość | std całość | max | min | std u | ruchy/h")
        for r in rs: print(f"{r['kp']:4d} {r['ti']:4d} {r['wy']:5d} | {r['w3']:7.0f} % | {r['w3min']:10.0f} % | {r['w2']:3.0f} | {r['w5']:4.1f} % | {r['std']:14.2f} | {r['stdc']:10.2f} | {r['mx']:+4.1f} | {r['mn']:+5.1f} | {r['ustd']:5.1f} | {r['ruchy']:5.1f}")
    tab(sorted(rows, key=lambda r: -r['w3'])[:12], 'TOP 12 wg czasu w ±3 °C (średnia 3 modele × 4 odcinki)')
    tab(sorted(rows, key=lambda r: -r['w3min'])[:8], 'TOP 8 wg NAJGORSZEGO przypadku (min czasu w ±3 °C po modelach i odcinkach) — odporność')
    tab(sorted(rows, key=lambda r: r['w5'])[:8], 'TOP 8 wg najmniej czasu poza ±5 °C (ucieczki)')
    tab([r for r in rows if (r['kp'], r['ti'], r['wy']) in ((80, 50, 10), (80, 20, 10) if False else (80, 50, 10), (140, 50, 10), (50, 50, 10), (80, 50, 0), (130, 50, 0))], 'Dla porównania: dotychczasowe nastawy')
    # wpływ każdego parametru osobno (średnie brzegowe)
    print('\nŚREDNIE BRZEGOWE (±3 °C % / std u %):')
    for nm, key, vals in (('piKp', 'kp', KP), ('piTi', 'ti', TI), ('wyprzedzenie', 'wy', WY)):
        print(f'  {nm:12s}: ' + '  '.join(f"{v}: {np.mean([r['w3'] for r in rows if r[key]==v]):.1f}/{np.mean([r['ustd'] for r in rows if r[key]==v]):.0f}" for v in vals))
