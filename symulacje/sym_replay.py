#!/usr/bin/env python3
"""[05.12] Symulacja „na resztach”: model fizyczny (okna5d) + PRAWDZIWE zakłócenie z danych.
r[t] = ΔT_real[t] − (F_real[t] − b(T−20) − c·P(T−R))  — wszystko, czego model nie tłumaczy powietrzem (ogień, pompa, dokładanie).
Replay z innym regulatorem: T ← T + F'(u_nowe) − b(T−20) − c·P(T−R) + r[t]. Z u = u_real odtwarza dane 1:1.
Zaleta: prawdziwe dołki/górki/szum są w pętli; modelowany jest tylko WPŁYW powietrza (jedyne, czego nie da się odczytać z danych).
Wada: ten wpływ jest z modelu (leak0 0,67, zwłoka 60 min) — dlatego najpierw sprawdzian krzyżowy nocy 03/04 vs 04/05."""
import numpy as np, json, sys
from datetime import datetime, timezone
sys.path.insert(0, '.')
from _wsp import ts, T, R, P, U, K, S, n
from sym_pompa import PIw, u_z_pozycji
from sym_siatka import miary

def model(plik='okna5d.json', **nad):
    ok = json.load(open(plik)); th = np.array(ok['theta'])
    seg = (((ts - ok['t0']) / 3600) // 2).astype(int); G = th[5:][np.clip(seg, 0, len(th) - 6)]
    m = dict(G=G, b=th[0], c=th[1], tauF=th[3], leak0=th[4]); m.update(nad); return m

def reszty(m):
    F = (m['leak0'] + (1 - m['leak0']) * U[0]) * m['G'][0]; r = np.zeros(n); Fr = np.zeros(n)
    for i in range(n):
        if i and ts[i] - ts[i - 1] > 600: F = (m['leak0'] + (1 - m['leak0']) * U[i]) * m['G'][i]
        F += ((m['leak0'] + (1 - m['leak0']) * U[i]) * m['G'][i] - F) / m['tauF']; Fr[i] = F
        if i + 1 < n: r[i] = (T[i + 1] - T[i]) - (F - m['b'] * (T[i] - 20) - m['c'] * P[i] * (T[i] - R[i]))
    return r, Fr

class Zamroz(PIw):
    """wariant „steruj tylko poza pompą”: regulator liczy tylko w minutach od `od` do 20 po starcie pompy"""
    def __init__(self, *a, od=15, **kw): super().__init__(*a, **kw); self.od = od
    def krok(self, t, Tsur, pompa):
        if pompa and not self.pp: self.t_start = t
        self.pp = pompa; tau = (t - self.t_start) if self.t_start is not None else 99
        if tau < self.od: self.pompaPrev = pompa; return False
        return PIw.krok(self, t, Tsur, pompa)

def replay(m, r, kp, ti, wyprz, war, a, b, zad=55, klasa=PIw, alpha=0.4):
    """odtwórz odcinek [a,b) z nowym regulatorem; start ze stanu rzeczywistego"""
    reg = klasa(zad, kp=kp, ki=kp / ti, wyprz=wyprz, min_n=10, prog=10, odstep=5, kMax=180, sMin=0, alpha=alpha, d_start=1.0, wyprz_u=True, k0=int(K[a]), s0=int(S[a]), **war)
    Tt = T[a]; F = (m['leak0'] + (1 - m['leak0']) * U[a]) * m['G'][a]
    Ts = np.empty(b - a); Us = np.empty(b - a)
    for j, i in enumerate(range(a, b)):
        reg.krok(i, round(Tt * 4) / 4, bool(P[i]))
        u = u_z_pozycji(reg.k, reg.s)
        F += ((m['leak0'] + (1 - m['leak0']) * u) * m['G'][i] - F) / m['tauF']
        Tt = Tt + F - m['b'] * (Tt - 20) - m['c'] * P[i] * (Tt - R[i]) + r[i]
        Ts[j] = Tt; Us[j] = u
    mm = np.ones(b - a, bool); mm[:60] = False
    res = miary(Ts[mm], Us[mm], zad); res['ruchy'] = reg.ruchy / ((b - a) / 60); res['ustd'] = float(Us[mm].std() * 100); res['T'] = Ts; res['U'] = Us
    return res

def noc(d0, d1, h0=21, h1=5):
    t0 = datetime(2026, 12, d0, h0, tzinfo=timezone.utc).timestamp(); t1 = datetime(2026, 12, d1, h1, tzinfo=timezone.utc).timestamp()
    return int(np.searchsorted(ts, t0)), int(np.searchsorted(ts, t1))

if __name__ == '__main__':
    NOCE = {'02/03': noc(2, 3), '03/04': noc(3, 4), '04/05': noc(4, 5)}
    REAL = {'02/03': (80, 20, 10), '03/04': (80, 50, 10), '04/05': (140, 50, 10)}
    for mnm, m in (('M1 okna5d (zwłoka 60, przeciek 0,67)', model()), ('M3 szybki ogień (zwłoka 10)', model(tauF=10.0)), ('M5 silne powietrze (przeciek 0,4, zwłoka 20)', model(tauF=20.0, leak0=0.4))):
        r, Fr = reszty(m)
        print('\n' + '#' * 110 + f'\n# {mnm}: reszta std {r.std():.3f} °C/min (model tłumaczy {100*(1-r.var()/np.diff(T).var()):.0f} % wariancji ΔT)\n' + '#' * 110)
        print('--- 1. Sprawdzian: replay nastaw RZECZYWISTYCH każdej nocy (ma wyjść jak pomiar) oraz KRZYŻOWO (80/50 na nocy 04/05, 140/50 na nocy 03/04) ---')
        print(f"{'noc':6s} | {'nastawy':12s} | std T | pasmo | ±2 | std u | ruchy/h |  pomiar: std T / pasmo / std u")
        for nn, (a, b) in NOCE.items():
            pm = miary(T[a + 60:b], U[a + 60:b], 55)
            for kp, ti, wy in sorted({REAL[nn], (80, 50, 10), (140, 50, 10)}):
                res = replay(m, r, kp / 1000, ti, wy, {}, a, b)
                print(f"{nn:6s} | {kp}/{ti}/{wy:<6d} | {res['std']:5.2f} | {res['pasmo']:5.2f} | {res['w2']:3.0f} | {res['ustd']:5.1f} | {res['ruchy']:7.1f} |  {pm['std']:.2f} / {pm['pasmo']:.2f} / {U[a+60:b].std()*100:.0f}" + ('   ← rzeczywiste' if (kp, ti, wy) == REAL[nn] else ''))
        print('--- 2. Warianty „nie reaguj na pompę” i inne, na WSZYSTKICH trzech nocach (średnia) ---')
        W = {
            'A 80/50 wyprz 10 (dziś)': (80, 50, 10, {}, PIw), 'B 80/50 wyprz 0': (80, 50, 0, {}, PIw), 'C 130/50 wyprz 0': (130, 50, 0, {}, PIw),
            'D 80/50 trzymaj 12': (80, 50, 10, dict(trzymaj=12), PIw), 'E 80/50 zamroż 12': (80, 50, 10, dict(zamroz=12), PIw),
            'F tylko min 15–20 po pompie, 80/50': (80, 50, 0, dict(od=15), Zamroz), 'G tylko min 15–20, 160/50': (160, 50, 0, dict(od=15), Zamroz),
            'H MA21 130/100 wyprz 0': (130, 100, 0, dict(ma_n=21), PIw), 'I MA21 80/50 wyprz 0': (80, 50, 0, dict(ma_n=21), PIw),
            'J 50/50 wyprz 10': (50, 50, 10, {}, PIw), 'K 80/100 wyprz 0': (80, 100, 0, {}, PIw), 'L 200/50 wyprz 0': (200, 50, 0, {}, PIw),
        }
        print(f"{'wariant':36s} | " + ' | '.join(f'{nn:>5s}' for nn in NOCE) + ' | śr std | śr pasmo | śr ±2 | std u | ruchy/h')
        for nm, (kp, ti, wy, war, kl) in W.items():
            rr = [replay(m, r, kp / 1000, ti, wy, war, a, b, klasa=kl) for a, b in NOCE.values()]
            print(f"{nm:36s} | " + ' | '.join(f"{x['std']:5.2f}" for x in rr) + f" | {np.mean([x['std'] for x in rr]):6.2f} | {np.mean([x['pasmo'] for x in rr]):8.2f} | {np.mean([x['w2'] for x in rr]):5.0f} | {np.mean([x['ustd'] for x in rr]):5.1f} | {np.mean([x['ruchy'] for x in rr]):5.1f}")

class Profil(PIw):
    """[05.12] wariant użytkownika: regulator NIE atakuje składowej cyklicznej (okres pompy) — uczy się średniego śladu pompy
    po fazie (21 punktów, EMA) i odejmuje go od odczytu; na resztę (niecykliczną) reaguje normalnie. Zastępuje poprawkę D."""
    def __init__(self, *a, ucz=0.2, lim=2.5, **kw):
        super().__init__(*a, bez_d=True, **kw); self.Pr = np.zeros(21); self.ucz = ucz; self.lim = lim; self.ost = []; self.B = None; self.ph = 99
    def krok(self, t, Tsur, pompa):
        if pompa and not self.pp:
            self.ph = 0; self.B = float(np.mean(self.ost[-3:])) if len(self.ost) >= 3 else Tsur
        elif self.ph < 99: self.ph += 1
        if self.ph <= 20 and self.B is not None:
            dev = Tsur - self.B; e = dev - self.Pr[self.ph]
            self.Pr[self.ph] += (self.ucz if abs(e) < self.lim else 0.05) * e
            Tin = Tsur - self.Pr[self.ph]
        else:
            Tin = Tsur
        if not pompa: self.ost.append(Tsur); self.ost = self.ost[-5:]
        return PIw.krok(self, t, Tin, pompa)

if __name__ == '__main__' and '--profil' in sys.argv:
    NOCE = {'02/03': noc(2, 3), '03/04': noc(3, 4), '04/05': noc(4, 5)}
    print('\n=== WARIANT „NIE ATAKUJ SKŁADOWEJ CYKLICZNEJ” (uczony ślad pompy odejmowany od odczytu) vs dziś — replay na prawdziwych zakłóceniach ===')
    for mnm, m in (('M1 wolny ogień', model()), ('M3 szybki ogień', model(tauF=10.0)), ('M5 silne powietrze', model(tauF=20.0, leak0=0.4))):
        r, _ = reszty(m)
        print(f'--- {mnm} ---'); print(f"{'wariant':40s} | " + ' | '.join(f'{nn:>5s}' for nn in NOCE) + ' | śr std | śr pasmo | śr ±2 | std u | ruchy/h')
        for nm, (kp, ti, wy, war, kl) in {
            'A dziś 80/50/10 (poprawka D)': (80, 50, 10, {}, PIw),
            'A0 80/50/10 bez poprawki D': (80, 50, 10, dict(bez_d=True), PIw),
            'P profil cykliczny, 80/50/10': (80, 50, 10, {}, Profil),
            'P profil cykliczny, 80/50/0': (80, 50, 0, {}, Profil),
            'P profil cykliczny, 130/50/10': (130, 50, 10, {}, Profil),
            'P profil cykliczny, 130/50/0': (130, 50, 0, {}, Profil),
            'C 130/50/0 bez profilu': (130, 50, 0, {}, PIw),
        }.items():
            rr = [replay(m, r, kp / 1000, ti, wy, war, a, b, klasa=kl) for a, b in NOCE.values()]
            print(f"{nm:40s} | " + ' | '.join(f"{x['std']:5.2f}" for x in rr) + f" | {np.mean([x['std'] for x in rr]):6.2f} | {np.mean([x['pasmo'] for x in rr]):8.2f} | {np.mean([x['w2'] for x in rr]):5.0f} | {np.mean([x['ustd'] for x in rr]):5.1f} | {np.mean([x['ruchy'] for x in rr]):5.1f}")
    # ile nauczony profil ma wspólnego ze zmierzonym
    a, b = NOCE['03/04']; m = model(); r, _ = reszty(m)
    reg_out = replay(m, r, 0.08, 50, 10, {}, a, b, klasa=Profil)
    print('profil (nauczony w replayu nocy 03/04 — sprawdzenie, że uczy się realnego śladu):')
