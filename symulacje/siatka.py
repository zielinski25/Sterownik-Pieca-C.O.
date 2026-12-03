#!/usr/bin/env python3
"""Porownanie wariantow regulatora na siatce 'stanow paliwa' G (z identyfikacji 26.11-03.12)
x zwloka ognia tauF. Wagi G wg czestosci w danych (okna 2 h): 0.25:30%, 0.5:30%, 1.0:20%, 1.5:12%, 2.0:8%."""
import numpy as np, sys
import sym_pi as SP
G_W = {0.3: 0.30, 0.6: 0.30, 1.0: 0.20, 1.5: 0.12, 2.0: 0.08}
U_EQ = (0.15, 0.5, 0.85)   # ile powietrza potrzeba na 55 C (straty dobrane tak, zeby punkt pracy byl osiagalny)
TAUF = (3.0, 8.0)
WAR = {
 'A  dzis':                       dict(),
 'B  okno>=10':                   dict(min_n=10),
 'C  B kp.04':                    dict(min_n=10, kp=0.04),
 'D  B ki.006':                   dict(min_n=10, ki=0.006),
 'E  B wyprz5':                   dict(min_n=10, wyprz=5),
 'F  B wyprz0':                   dict(min_n=10, wyprz=0),
 'G  B kp.04 wyprz5':             dict(min_n=10, kp=0.04, wyprz=5),
 'H  B alfa.4 ki.006':            dict(min_n=10, alpha=0.4, ki=0.006),
 'I  B GS (kp~powietrze)':        dict(min_n=10, gs=True),
 'J  B GS ki.006':                dict(min_n=10, gs=True, ki=0.006),
 'K  B GS wyprz5':                dict(min_n=10, gs=True, wyprz=5),
 'L  B GS kp.12 ki.006':          dict(min_n=10, gs=True, kp=0.12, ki=0.006),
 'M  B calka na tf':              dict(min_n=10, i_na_tf=True),
 'N  B martwa 0.5':               dict(min_n=10, martwa=0.5),
 'O  B GS alfa.4 ki.006':         dict(min_n=10, gs=True, alpha=0.4, ki=0.006),
 'P  B odstep3':                  dict(min_n=10, odstep=3),
 'R  B GS odstep3':               dict(min_n=10, gs=True, odstep=3),
 'S  B wyprz~u':                  dict(min_n=10, wyprz_u=True),
 'T  S alfa.4 ki.006':            dict(min_n=10, wyprz_u=True, alpha=0.4, ki=0.006),
 'U  S odstep3':                  dict(min_n=10, wyprz_u=True, odstep=3),
 'W  S calka na tf':              dict(min_n=10, wyprz_u=True, i_na_tf=True),
 'X  S wyprz15':                  dict(min_n=10, wyprz_u=True, wyprz=15),
 'Y  S alfa.4':                   dict(min_n=10, wyprz_u=True, alpha=0.4),
 'Z  S alfa.4 odstep3':           dict(min_n=10, wyprz_u=True, alpha=0.4, odstep=3),
}
def main():
    szczeg = '--szczegoly' in sys.argv
    print(f"{'wariant':28s} | |e| waz | ±2°C waz | ruchy/h | najgorszy |e| (G) | G=0.3  | G=0.6 | G=1.0 | G=1.5 | G=2.0")
    for nazwa, ps in WAR.items():
        perG = {}
        for G, w in G_W.items():
            acc = []
            for tauF in TAUF:
                for ueq in U_EQ:
                    b = max((G * (0.2 + 0.8 * ueq) - 0.0585) / 35.0, 0.002)
                    SP.SCEN['siatka'] = dict(G=G, leak0=0.20, b=b, c=0.045, tauF=tauF, Dart=3.0, T0=50 if ueq > 0.3 else 60, Gkoniec=None)
                    res, _ = SP.symuluj('siatka', SP.PI(55, **ps), minut=300, seed=0, pompa_okres=20)
                    acc.append(res)
            perG[G] = {k: np.mean([a[k] for a in acc]) for k in acc[0]}
        mae = sum(perG[G]['mae'] * w for G, w in G_W.items()); w2 = sum(perG[G]['w2'] * w for G, w in G_W.items())
        ruchy = sum(perG[G]['ruchy'] * w for G, w in G_W.items()) / 5
        worst = max(G_W, key=lambda G: perG[G]['mae'])
        print(f"{nazwa:28s} | {mae:6.2f}  | {w2:6.0f}   | {ruchy:5.1f}   | {perG[worst]['mae']:5.2f} ({worst})      | " + " | ".join(f"{perG[G]['mae']:5.2f}" for G in G_W))
if __name__ == '__main__': main()
