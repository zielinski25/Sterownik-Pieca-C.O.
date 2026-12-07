#!/usr/bin/env python3
"""[04.12] sym_siatka — ~1000 kombinacji nastaw regulatora PI „odegranych” na prawdziwych danych 01–04.12.

Metoda: model fizyczny pieca dopasowany do CAŁYCH 4 dni (model_pieca.py, krok 1 min):
      F  ← F + ((leak0 + (1−leak0)·u)·G(t) − F)/tauF      moc ognia: przeciek powietrza leak0 + część sterowana, zwłoka tauF
      T  ← T + F − b·(T−20) − c·P·(T−powrót)               straty, odbiór przez pompę (P i powrót z danych)
      Tm = T − D·(1−e^{−(τ_pompy−1)/8}) gdy pompa stoi       artefakt czujnika (to widzi regulator, zaokrąglone do 0,25)
  G(t) = siła ognia (paliwo) w oknach 2 h — 44 okien dopasowanych do danych 01–04.12 razem z b, c, D, tauF, leak0
  (least_squares, RMSE 1,9 °C na 86 h). Wynik dopasowania: leak0 0,68 (68 % mocy ognia nie zależy od serw!),
  tauF 30 min, b 0,018 (stała strat 56 min), c 0,0013 (pompa zabiera mało — zgodne z testem pompy 04.12), D 2,1 °C.
  Regulator (port firmware sym_pi.PI) jest potem puszczany w zamkniętej pętli na tym modelu z PRAWDZIWYM przebiegiem
  paliwa G(t), pompy i powrotu z 4 dni — więc zakłócenia są zmierzone (słabe palenie 01–02.12, mocne 03–04.12,
  zasypy, dzień/noc), a model jest nieliniowy (nasycenie u 4…100 %, ogień na przecieku).
  Odporność: najlepsze nastawy sprawdzane też przy leak0 0,55/0,80, tauF 15/45 i G ×0,85/×1,15.
  (Pierwsza wersja — liniowe „odtwarzanie różnicowe” na modelu A z testu skokowego — odrzucona: model A ma K 157 °C/u,
  więc przy Δu −0,9 dawał −140 °C; test skokowy opisuje tylko pierwsze 80 min po otwarciu, nie zamykanie.)

Siatka (tylko to, co da się ustawić z aplikacji / Telegrama bez wgrywania firmware):
  piKp ∈ {10…200}, piTi ∈ {10…240} min, wyprzedzenieServo ∈ {0…60} min  → ~1100 kombinacji.
Druga, mniejsza siatka: stałe firmware (EMA alpha, odstęp ruchów, próg kąta) dla 3 najlepszych nastaw.

Miary (po pominięciu 60 min od początku każdego odcinka; zadana 55):
  std    — odchylenie od zadanej (bias + wahania), pasmo — std MA21 wokół MA3h (wahania 20 min…3 h),
  hust   — std (MA3 − MA61): „huśtawka” o okresie 5–60 min (pompa + regulator), 1h — mediana rozstępu MA21 w 1 h,
  ±2 %   — czas w ±2 °C od zadanej, max/min — skrajności, ruch/h — ruchy serw, u4 % — czas przy minimum powietrza.
"""
import sys, math, itertools, time, json
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
import sym_pi
from sym_pi import PI, u_z_pozycji
from dane import wczytaj_wszystko, L

ZAD = 55.0
# zmierzony średni kształt cyklu pompy w odczycie czujnika (faza 0 = minuta startu pompy; sym3, 4 noce): +1,0 po starcie, −0,8 w 13–15 min
PROFIL = np.array([+0.77, +1.00, +1.01, +0.93, +0.82, +0.66, +0.47, +0.27, +0.04, -0.23, -0.45, -0.61, -0.73,
                   -0.77, -0.80, -0.77, -0.66, -0.54, -0.33, -0.11, +0.16])

# --- szybsze nachylenie (polyfit → wzór zamknięty), identyczny wynik ---
def _nachylenie(self):
    n = len(self.hist)
    if n < 3: return 0.0
    sy = sum(self.hist); sxy = sum(i * y for i, y in enumerate(self.hist))
    sx = n * (n - 1) / 2; sxx = (n - 1) * n * (2 * n - 1) / 6
    v = (n * sxy - sx * sy) / (n * sxx - sx * sx) * 60.0
    if n < self.min_n: return 0.0
    return v
PI.nachylenie = _nachylenie

def ma(x, w):
    k = np.ones(w) / w; return np.convolve(x, k, mode='valid')

def przygotuj():
    d = wczytaj_wszystko()
    ok = json.load(open('okna4d.json'))
    th = np.array(ok['theta']); ts = d['ts']
    seg = (((ts - ok['t0']) / 3600) // 2).astype(int)
    G = th[5:][np.clip(seg, 0, len(th) - 6)]
    gap = np.zeros(len(ts), bool); gap[np.where(np.diff(ts) > 600)[0] + 1] = True
    return dict(ts=ts, T=d['T'], R=d['R'], P=d['P'], U=d['U'], G=G, gap=gap,
                b=th[0], c=th[1], D=th[2], tauF=th[3], leak0=th[4])

OD_PI = 1796239200.0   # 02.12.2026 20:20 lokalnie = 19:20 UTC
def odegraj(dat, kp, ti, wyprz, alpha=0.4, odstep=5, prog=10, leak0=None, tauF=None, gmul=1.0, Dart=None, profil=None, zad=ZAD, zwroc_przebieg=False):
    ts, Tm_real, R, P, Ur, G, gap = dat['ts'], dat['T'], dat['R'], dat['P'], dat['U'], dat['G'] * gmul, dat['gap']
    b, c = dat['b'], dat['c']; D = dat['D'] if Dart is None else Dart
    leak0 = dat['leak0'] if leak0 is None else leak0; tauF = dat['tauF'] if tauF is None else tauF
    reg = PI(zad, kp=kp, ki=kp / ti, wyprz=wyprz, min_n=10, prog=prog, odstep=odstep, kMax=180, sMin=0,
             alpha=alpha, d_start=1.0, wyprz_u=True, k0=0, s0=40)
    n = len(ts); Tt = Tm_real[0]; F = (leak0 + (1 - leak0) * Ur[0]) * G[0]; tp = 0.0
    Ts = np.empty(n); Us = np.empty(n); Tmeas = np.empty(n); ruchy = 0
    for i in range(n):
        if gap[i]: Tt = Tm_real[i]; tp = 0.0; F = (leak0 + (1 - leak0) * Ur[i]) * G[i]
        pompa = bool(P[i])
        tp = 0.0 if pompa else tp + 1
        if profil is None: tm = Tt - (0.0 if tp <= 1 else D * (1 - math.exp(-(tp - 1) / 8.0)))
        else: tm = Tt + profil * PROFIL[min(int(tp), 20)]   # zmierzony kształt cyklu pompy (sym3), amplituda ×profil
        reg.krok(i, round(tm * 4) / 4, pompa)
        u = u_z_pozycji(reg.k, reg.s)
        F += ((leak0 + (1 - leak0) * u) * G[i] - F) / tauF
        Tt += F - b * (Tt - 20) - c * P[i] * (Tt - R[i])
        Ts[i] = Tt; Us[i] = u; Tmeas[i] = tm
    ruchy = reg.ruchy
    m = np.ones(n, bool); m[:60] = False
    for g in np.where(gap)[0]: m[g:g + 60] = False
    r = miary(Tmeas[m], Us[m], zad); r['ruchy'] = ruchy / (n / 60)
    mp = m & (ts >= OD_PI); rp = miary(Tmeas[mp], Us[mp], zad); rp['ruchy'] = r['ruchy']
    r['pi'] = rp
    return (r, (ts, Tm_real, Tmeas, Ur, Us)) if zwroc_przebieg else r

def miary(T, U, zad=ZAD):
    e = T - zad; m21 = ma(T, 21); m3 = ma(T, 3); m61 = ma(T, 61)
    return dict(std=float(e.std()), bias=float(e.mean()), pasmo=float((m21[90:-90] - ma(m21, 181)).std()), hust=float((m3[29:-29] - m61).std()),
                zak1h=float(np.median([m21[i:i+60].max() - m21[i:i+60].min() for i in range(0, len(m21) - 60, 30)])),
                w2=float(np.mean(np.abs(e) <= 2) * 100), mx=float(e.max()), mn=float(e.min()), ruchy=float('nan'),
                u4=float(np.mean(U <= 0.04) * 100), umean=float(U.mean()))

_SEGS = None
def _init(segs):
    global _SEGS; _SEGS = segs
def _praca(args):
    kp, ti, wy, kw = args
    return (kp, ti, wy, kw, odegraj(_SEGS, kp / 1000, ti, wy, **kw))

NAGL = f"{'nastawy':40s} |  std  | bias  | pasmo | hust | 1h   | ±2%  | max+  | max-  | ruch/h | u4%"
def wiersz(n, r): return (f"{n:40s} | {r['std']:5.2f} | {r['bias']:+5.2f} | {r['pasmo']:5.2f} | {r['hust']:4.2f} | {r['zak1h']:4.1f} | {r['w2']:4.0f} | "
                          f"{r['mx']:+5.1f} | {r['mn']:+5.1f} | {r['ruchy']:5.1f} | {r['u4']:3.0f}")

if __name__ == '__main__':
    t0 = time.time()
    segs = przygotuj()
    ts = segs['ts']; n_all = len(ts); print(f"dane {L(ts[0]):%d.%m %H:%M} – {L(ts[-1]):%d.%m %H:%M}, {n_all} min = {n_all/60:.0f} h; "
          f"model: leak0 {segs['leak0']:.2f} tauF {segs['tauF']:.0f} b {segs['b']:.4f} c {segs['c']:.4f} D {segs['D']:.2f}")
    od_pi = OD_PI; print('okres PI/mocne palenie od', L(od_pi))
    m = np.ones(n_all, bool); m[:60] = False
    for g in np.where(segs['gap'])[0]: m[g:g + 60] = False
    print("\n--- POMIAR (jak było naprawdę; odniesienie do zadanej 55) ---"); print(NAGL)
    print(wiersz("POMIAR 01–04.12 (stary reg. + PI)", miary(segs['T'][m], segs['U'][m])))
    print(wiersz("POMIAR 02.12 20:20 → 04.12 (tylko PI)", miary(segs['T'][m & (ts >= od_pi)], segs['U'][m & (ts >= od_pi)])))
    print("\n--- sprawdzian modelu: nastawy faktyczne PI w zamkniętej pętli na modelu (ma wyjść podobnie jak pomiar PI) ---"); print(NAGL)
    for kp, ti, wy in ((80, 20, 10), (80, 50, 10), (50, 50, 10)):
        r = odegraj(segs, kp / 1000, ti, wy)
        print(wiersz(f"piKp {kp} Ti {ti} wyprz {wy} — 4 dni", r)); print(wiersz(f"piKp {kp} Ti {ti} wyprz {wy} — od 02.12 20:20", r['pi']))
    print("\n--- sprawdzian 2: ta sama nastawa 50/50/10 przy większym artefakcie pompy D (w dzień 04.12 huśtawka ±5 °C, w nocy ±1) ---"); print(NAGL)
    for Dv in (1.0, 2.1, 3.5, 5.0):
        r = odegraj(segs, 0.05, 50, 10, Dart=Dv); print(wiersz(f"50/50/10 D={Dv} — od 02.12 20:20", r['pi']))


    # ---------- SIATKA 1: nastawy z aplikacji ----------
    KP = (10, 15, 20, 30, 40, 50, 60, 80, 100, 130, 160, 200)
    TI = (10, 15, 20, 30, 40, 50, 65, 80, 100, 130, 160, 200, 240)
    WY = (0, 5, 10, 20, 30, 45, 60)
    zad = [(kp, ti, wy, {}) for kp in KP for ti in TI for wy in WY]
    print(f"\n=== SIATKA 1: {len(zad)} kombinacji piKp × piTi × wyprzedzenie — model z 4 dni; ranking po okresie 02.12 20:20 → 04.12 (PI, mocne palenie), w nawiasie std 4 dni ===")
    with Pool(2, initializer=_init, initargs=(segs,)) as pool:
        wyn = pool.map(_praca, zad, chunksize=8)
    print(f"czas {time.time()-t0:.0f} s")
    def nazwa(kp, ti, wy, kw, r=None): return f"piKp {kp:3d} Ti {ti:3d} wyprz {wy:2d}" + (" " + " ".join(f"{k}={v}" for k, v in kw.items()) if kw else "") + (f" (4d {r['std']:.2f})" if r else "")
    for klucz, opis in (('std', 'std od zadanej (bias + wahania)'), ('pasmo', 'pasmo (wahania 20 min…3 h)'), ('hust', 'huśtawka 5–60 min'), ('mx', 'najmniejsze przegrzanie max+')):
        print(f"\n--- TOP 15 wg {opis} [okres PI] ---"); print(NAGL)
        for kp, ti, wy, kw, r in sorted(wyn, key=lambda x: x[4]['pi'][klucz])[:15]: print(wiersz(nazwa(kp, ti, wy, kw, r), r['pi']))
    print("\n--- NAJGORSZE 8 wg std [okres PI] (czego unikać) ---"); print(NAGL)
    for kp, ti, wy, kw, r in sorted(wyn, key=lambda x: -x[4]['pi']['std'])[:8]: print(wiersz(nazwa(kp, ti, wy, kw, r), r['pi']))
    print("\n--- TOP 10 wg std [4 dni, razem ze słabym paleniem 01–02.12] ---"); print(NAGL)
    for kp, ti, wy, kw, r in sorted(wyn, key=lambda x: x[4]['std'])[:10]: print(wiersz(nazwa(kp, ti, wy, kw), r))

    # wpływ pojedynczych parametrów (średnia po pozostałych)
    print("\n--- wpływ każdego parametru osobno [okres PI] (średnia std / pasmo / max+ po pozostałych) ---")
    for nm, idx, vals in (('piKp', 0, KP), ('piTi', 1, TI), ('wyprz', 2, WY)):
        print(f"{nm}: " + "  ".join(f"{v}:{np.mean([w[4]['pi']['std'] for w in wyn if w[idx]==v]):.2f}/{np.mean([w[4]['pi']['pasmo'] for w in wyn if w[idx]==v]):.2f}/{np.mean([w[4]['pi']['mx'] for w in wyn if w[idx]==v]):+.1f}" for v in vals))

    # ---------- ODPORNOŚĆ: top 12 wg std na 5 wariantach modelu ----------
    top = sorted(wyn, key=lambda x: x[4]['pi']['std'])[:12]
    warianty = [dict(), dict(leak0=0.55), dict(leak0=0.80), dict(tauF=15.0), dict(tauF=45.0), dict(gmul=0.85), dict(gmul=1.15), dict(Dart=1.0), dict(Dart=4.5)]
    zad2 = [(kp, ti, wy, w) for kp, ti, wy, _, _ in top for w in warianty] + [(kp, ti, wy, w) for kp, ti, wy in ((80, 50, 10), (50, 50, 10)) for w in warianty]
    with Pool(2, initializer=_init, initargs=(segs,)) as pool:
        wyn2 = pool.map(_praca, zad2, chunksize=4)
    print(f"\n=== ODPORNOŚĆ [okres PI]: 12 najlepszych + 2 obecne na 9 wariantach modelu (leak0 0,55/0,68/0,80, tauF 15/30/45, G ×0,85/×1,15, D 1/2,1/4,5) ===")
    print(f"{'nastawy':28s} | std śr | std max | pasmo śr | hust śr | ±2% min | max+ | max- | ruch/h")
    grupy = {}
    for kp, ti, wy, w, r in wyn2: grupy.setdefault((kp, ti, wy), []).append(r['pi'])
    for (kp, ti, wy), rr in sorted(grupy.items(), key=lambda g: np.mean([r['std'] for r in g[1]])):
        print(f"{f'piKp {kp} Ti {ti} wyprz {wy}':28s} | {np.mean([r['std'] for r in rr]):6.2f} | {max(r['std'] for r in rr):7.2f} | {np.mean([r['pasmo'] for r in rr]):8.2f} | "
              f"{np.mean([r['hust'] for r in rr]):7.2f} | {min(r['w2'] for r in rr):7.0f} | {max(r['mx'] for r in rr):+4.1f} | {min(r['mn'] for r in rr):+4.1f} | {np.mean([r['ruchy'] for r in rr]):5.1f}")

    # ---------- TEST UCZCIWOŚCI: artefakt pompy o ZMIERZONYM kształcie (PROFIL), nie o kształcie, który regulator umie skorygować ----------
    kand = [(200, 200, 45), (200, 130, 60), (160, 160, 45), (130, 130, 45), (130, 80, 30), (100, 100, 30), (100, 50, 20), (80, 80, 30), (80, 50, 10), (50, 50, 10), (50, 80, 30), (30, 50, 10)]
    zad4 = [(kp, ti, wy, dict(profil=a)) for kp, ti, wy in kand for a in (1.0, 2.5, 4.0)]
    with Pool(2, initializer=_init, initargs=(segs,)) as pool:
        wyn4 = pool.map(_praca, zad4, chunksize=4)
    print("\n=== TEST UCZCIWOŚCI [okres PI]: artefakt pompy = zmierzony kształt (sym3 PROFIL) × 1 (noc) / × 2,5 / × 4 (dzień ±4 °C) — korekta D w regulatorze go NIE zna ===")
    print(f"{'nastawy':24s} | " + " | ".join(f"×{a}: std pasmo hust ruch/h" for a in (1.0, 2.5, 4.0)))
    for kp, ti, wy in kand:
        rr = [r['pi'] for k2, t2, w2, kw, r in wyn4 if (k2, t2, w2) == (kp, ti, wy)]
        print(f"{f'piKp {kp} Ti {ti} wyprz {wy}':24s} | " + " | ".join(f"{r['std']:4.2f} {r['pasmo']:4.2f} {r['hust']:4.2f} {r['ruchy']:4.1f}      " for r in rr))

    # ---------- SIATKA 2: stałe firmware dla 3 najlepszych ----------
    best3 = [(kp, ti, wy) for kp, ti, wy, _, _ in sorted(grupy.items(), key=lambda g: np.mean([r['std'] for r in g[1]]))[:3] for kp, ti, wy in [_[0] if False else (kp, ti, wy)]] if False else \
            [g[0] for g in sorted(grupy.items(), key=lambda g: np.mean([r['std'] for r in g[1]]))[:3]]
    zad3 = [(kp, ti, wy, dict(alpha=a, odstep=o, prog=p)) for kp, ti, wy in best3 for a in (0.2, 0.4, 0.7, 1.0) for o in (2, 5, 10, 15) for p in (5, 10, 20)]
    with Pool(2, initializer=_init, initargs=(segs,)) as pool:
        wyn3 = pool.map(_praca, zad3, chunksize=4)
    print(f"\n=== SIATKA 2: {len(zad3)} kombinacji stałych firmware (EMA alpha, odstęp ruchów, próg kąta) dla 3 najlepszych ===")
    print("--- TOP 12 wg std [okres PI] ---"); print(NAGL)
    for kp, ti, wy, kw, r in sorted(wyn3, key=lambda x: x[4]['pi']['std'])[:12]: print(wiersz(nazwa(kp, ti, wy, kw), r['pi']))
    print("--- wpływ stałych [okres PI] (średnia std/pasmo/ruch/h) ---")
    for nm, vals in (('alpha', (0.2, 0.4, 0.7, 1.0)), ('odstep', (2, 5, 10, 15)), ('prog', (5, 10, 20))):
        print(f"{nm}: " + "  ".join(f"{v}:{np.mean([w[4]['pi']['std'] for w in wyn3 if w[3][nm]==v]):.2f}/{np.mean([w[4]['pi']['pasmo'] for w in wyn3 if w[3][nm]==v]):.2f}/{np.mean([w[4]['ruchy'] for w in wyn3 if w[3][nm]==v]):.1f}" for v in vals))

    # ---------- przebieg najlepszej vs obecnej: dzień 04.12 ----------
    kp, ti, wy = best3[0]
    r_b, pb = odegraj(segs, kp / 1000, ti, wy, zwroc_przebieg=True)
    r_o, po = odegraj(segs, 0.05, 50, 10, zwroc_przebieg=True)
    ts, Tm, Tb, Ur, Ub = pb; _, _, To, _, Uo = po
    i0 = np.searchsorted(ts, od_pi)
    print(f"\n=== przebieg co 20 min od 04.12 08:50: pomiar | obecne (50/50/10) | najlepsze ({kp}/{ti}/{wy}) — temp. widziana przez regulator i powietrze ===")
    i0 = np.searchsorted(ts, od_pi + 36.5 * 3600)
    for i in range(i0, len(ts), 20):
        print(f"{L(ts[i]):%d.%m %H:%M} | {Tm[i]:5.1f} {Ur[i]*100:3.0f}% | {To[i]:5.1f} {Uo[i]*100:3.0f}% | {Tb[i]:5.1f} {Ub[i]*100:3.0f}%")
    print(f"\nrazem {time.time()-t0:.0f} s")
