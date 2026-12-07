#!/usr/bin/env python3
"""[04.12] sym3 — nastawy Kp/Ti regulatora PI na modelu z testu skokowego + zakłócenia zmierzone w 4 dniach.

CZĘŚĆ A (próba, nieudana — zostawiona dla uczciwości): identyfikacja ARX z danych zamkniętej pętli 01–04.12.
  Wynik: R² ≈ 0,07, „najlepsze” opóźnienie 0 min — regresja na różnicach minutowych widzi głównie szum
  kwantyzacji (0,25 °C) i sprzężenie regulatora, więc opóźnienia NIE DA się tak wyznaczyć (jak w przeglądzie
  grudnia). Jedyne, co z niej wynika: k' (nachylenie po skoku powietrza) 0,6–0,7 K/min na jednostkę u —
  zgodne z testem skokowym (0,8). Odtwarzanie zakłóceń przez tak słaby model jest bezwartościowe
  (d ≈ zmierzone ΔT, więc każdy regulator „wygrywa” tak samo) — dlatego poniżej inne podejście.

CZĘŚĆ B (właściwa): model FOPDT z testu skokowego 03.12 (otwarta pętla):
    k' = 0,8 K/min/u (K 157 K/u, τ 195 min), θ = 13 min (11–17); rozrzut: θ ∈ {9, 13, 17}, k' ∈ {0,6, 0,8, 1,0}.
  Zakłócenia zmierzone w danych:
    • pompa 20 min OFF / 1 min ON: profil fazowy z 4 nocy (średnia po 90 cyklach): +1,0 K tuż po starcie,
      −0,8 K w 13–15 min, sinusoida 21 min — dodawany do odczytu czujnika (tak go widzi regulator);
    • paliwo: wolny dryf mocy ognia (błądzenie losowe) + zdarzenia (zasyp/zapadnięcie) — skalowane tak,
      żeby zamknięta pętla z nastawami faktycznymi (0,08/20) dawała std ≈ 1,9–2,0 i okres wahań ≈ 40 min
      jak w pomiarach (noce 02/03, 03/04).
  Regulator: port firmware (sym_pi.PI): EMA 0,4, przewidywanie 10 min·u/0,5, kwantyzacja 10°, odstęp 5 min,
  nauka poprawki czujnika D. Siatka Kp × Ti, 6 nocy × 10 h na wariant, ranking po std i ±2 °C.
  Sprawdzian modelu przed rankingiem: okres wahań przy 0,08/20 i 0,08/50 ma być ~taki sam (jak w danych).
"""
import sys, math, numpy as np
sys.path.insert(0, '.')
from sym_pi import PI, u_z_pozycji

ZAD = 55.0
# profil cyklu pompy (faza 0 = minuta startu pompy) — z danych 01–04.12, odchyłka od średniej 21-min
PROFIL = np.array([+0.77, +1.00, +1.01, +0.93, +0.82, +0.66, +0.47, +0.27, +0.04, -0.23, -0.45, -0.61, -0.73,
                   -0.77, -0.80, -0.77, -0.66, -0.54, -0.33, -0.11, +0.16])

def noc(kp, ti, kprim=0.8, th=13, tau=195.0, minut=600, seed=1, sig_rw=0.006, zdarzenia=True, wyprz=10, alpha=0.4, w_max=0.12):
    rng = np.random.default_rng(seed)
    b = 1.0 / tau                       # straty: T wraca do otoczenia ze stałą τ
    reg = PI(ZAD, kp=kp, ki=kp / ti, wyprz=wyprz, min_n=10, prog=10, odstep=5, kMax=180, sMin=0,
             alpha=alpha, d_start=1.0, wyprz_u=True, k0=0, s0=40)
    # stan początkowy: równowaga przy u0 = powietrze dla 55 °C i paliwie g=1
    u0 = u_z_pozycji(0, 40); g = 1.0
    T = ZAD; Ub = [u0] * (th + 1)
    # moc ognia: k'·g·u ; równowaga: k'·g·u0 = b·(T−20) → dobierz k' efektywne tak, by u0 dawało 55 °C
    # (chodzi o kształt dynamiki, nie poziom) — przesunięcie zerowe wchodzi w stałą c0
    c0 = b * (ZAD - 20) - kprim * g * u0
    faza = 10; Tlog = []; w = 0.0
    for i in range(minut):
        pompa = (i % 21) == 0
        if pompa: faza = 0
        Tm = T + PROFIL[min(faza, 20)]
        Tm = round(Tm * 4) / 4
        reg.krok(i, Tm, pompa)
        faza += 1
        u = u_z_pozycji(reg.k, reg.s)
        Ub.append(u)
        # paliwo: addytywna moc zakłócająca w [K/min] — błądzenie losowe + rzadkie zdarzenia (zasyp/zapadnięcie)
        w += rng.normal(0, sig_rw)
        if zdarzenia and rng.random() < 1 / 240: w += rng.choice([-0.04, +0.06])   # ~2–3 zdarzenia / noc
        w = min(max(w, -w_max), w_max)
        T += kprim * Ub[-1 - th] + c0 + w - b * (T - 20)
        Tlog.append(Tm if False else T)
    Tl = np.array(Tlog[60:]); e = Tl - ZAD
    return dict(std=e.std(), pasmo=std_pasma(Tl), w2=np.mean(np.abs(e) <= 2) * 100, mx=e.max(), mn=e.min(),
                ruchy=reg.ruchy / (minut / 60), okres=okres_wahan(Tl), zakres1h=zakres_1h(Tl))

def ma(x, w):
    k = np.ones(w) / w; return np.convolve(x, k, mode='valid')
def std_pasma(T):
    """std średniej 21-min wokół średniej 3-godz. — wahania w skali 20 min…3 h (jak w ocenie nocy z danych)"""
    m21 = ma(T, 21)
    if len(m21) <= 181: return float((m21 - m21.mean()).std())
    return float((m21[90:-90] - ma(m21, 181)).std())
def zakres_1h(T):
    m21 = ma(T, 21)
    return float(np.median([m21[i:i+60].max() - m21[i:i+60].min() for i in range(0, max(len(m21) - 60, 1), 30)]))

def otwarta(kprim=0.8, th=13, tau=195.0, minut=600, seed=1, sig_rw=0.006, zdarzenia=True, w_max=0.12):
    """otwarta pętla: stałe u (syberek 40°) — do kalibracji zakłóceń (pomiar: rozrzut MA21 w 1 h ≈ 1,8–2,8 K)"""
    rng = np.random.default_rng(seed); b = 1.0 / tau; u0 = u_z_pozycji(0, 40); g = 1.0; T = ZAD
    c0 = b * (ZAD - 20) - kprim * g * u0; Tlog = []
    w = 0.0
    for i in range(minut):
        w += rng.normal(0, sig_rw)
        if zdarzenia and rng.random() < 1 / 240: w += rng.choice([-0.04, +0.06])
        w = min(max(w, -w_max), w_max)
        T += kprim * u0 + c0 + w - b * (T - 20); Tlog.append(T)
    Tl = np.array(Tlog[60:])
    return dict(zakres1h=zakres_1h(Tl), pasmo=std_pasma(Tl), std=(Tl - ZAD).std())

def okres_wahan(T):
    pk = []
    for i in range(15, len(T) - 15):
        w = T[i-15:i+16]
        if T[i] == w.max() and T[i] - w.min() >= 1.5 and (not pk or i - pk[-1] > 15): pk.append(i)
    return float(np.mean(np.diff(pk))) if len(pk) > 2 else float('nan')

def srednio(kp, ti, seeds=range(6), **kw):
    rr = [noc(kp, ti, seed=s, **kw) for s in seeds]
    out = {k: float(np.nanmean([r[k] for r in rr])) for k in rr[0]}
    out['mn'] = min(r['mn'] for r in rr); out['mx'] = max(r['mx'] for r in rr)
    return out

def wiersz(nazwa, r): return f"{nazwa:34s} | {r['std']:5.2f} | {r['pasmo']:5.2f} | {r['zakres1h']:4.1f} | {r['w2']:4.0f} | {r['mx']:+5.1f} | {r['mn']:+5.1f} | {r['ruchy']:5.1f} | {r['okres']:5.0f}"
NAGL = f"{'wariant':34s} |  std  | pasmo | 1h   | ±2%  | max+  | max-  | ruch/h | okres"

if __name__ == '__main__':
    print("Pomiar: otwarta pętla (ręczny, stałe u) rozrzut MA21 w 1 h ≈ 1,8–2,8 K; noc 02/03 PI 0,08/20: std 2,00, pasmo 1,48, 1h 3,3, ±2 67 %, 8,9 ruch/h, okres ~39;")
    print("        noc 03/04 PI 0,08/50: std 2,13 (2,41 od północy), pasmo 0,75, 1h 2,1, ±2 56 %, 8,5 ruch/h, okres 32–40.")
    MODELE = {
        'A wolny (k\' 0,8 K/min/u, θ 13, τ 195) — dopasowanie FOPDT 12:08–13:25': dict(kprim=0.8, th=13, tau=195.0, w_max=0.12),
        'B szybki (K 18 K/u, τ 15, θ 5) — pierwsze 30 min skoku':                dict(kprim=1.2, th=5, tau=15.0, w_max=0.4),
    }
    for nazwa, ob in MODELE.items():
        print(f"\n################ MODEL {nazwa} ################")
        # kalibracja zakłóceń: otwarta pętla ma dawać rozrzut 1 h ≈ 2,0 K
        best = None
        for sig in (0.002, 0.003, 0.004, 0.006, 0.008, 0.012, 0.016, 0.024, 0.032, 0.048, 0.064):
            z = np.mean([otwarta(seed=s, sig_rw=sig, **ob)['zakres1h'] for s in range(8)])
            if best is None or abs(z - 2.0) < abs(best[1] - 2.0): best = (sig, z)
        sig = best[0]; print(f"kalibracja zakłóceń: sig_rw={sig} → otwarta pętla rozrzut 1 h {best[1]:.1f} K")
        kw = dict(sig_rw=sig, **ob)
        print("\n--- sprawdzian: nastawy faktyczne ---"); print(NAGL)
        for kp, ti in ((0.08, 20), (0.08, 50)):
            print(wiersz(f"Kp {kp:.2f} Ti {ti}", srednio(kp, ti, **kw)))
        print("--- sama pętla + pompa (bez paliwa): czy się huśta? ---")
        for kp, ti in ((0.08, 20), (0.08, 50), (0.05, 50)):
            print(wiersz(f"Kp {kp:.2f} Ti {ti} (bez paliwa)", srednio(kp, ti, sig_rw=0.0, zdarzenia=False, **ob)))
        print("\n--- siatka Kp × Ti (6 nocy × 10 h), sortowanie po paśmie ---"); print(NAGL)
        wyn = []
        for kp in (0.03, 0.04, 0.05, 0.06, 0.08, 0.10):
            for ti in (20, 35, 50, 80, 100, 150):
                wyn.append((kp, ti, srednio(kp, ti, **kw)))
        for kp, ti, r in sorted(wyn, key=lambda x: x[2]['pasmo']):
            print(wiersz(f"Kp {kp:.2f} (piKp {kp*1000:.0f}) Ti {ti}", r))
        print("\n--- odporność: k' ×0,75/×1/×1,25 i θ ×0,7/×1/×1,3 (9 obiektów, 3 noce każdy) ---")
        print(f"{'wariant':34s} | pasmo śr | pasmo max | std śr | ±2% min | ruch/h")
        for kp, ti in ((0.08, 20), (0.08, 50), (0.06, 50), (0.05, 50), (0.05, 80), (0.04, 80), (0.04, 100), (0.03, 100)):
            rr = [srednio(kp, ti, seeds=range(3), sig_rw=sig, kprim=ob['kprim'] * fk, th=max(1, int(round(ob['th'] * ft))), tau=ob['tau'], w_max=ob['w_max'])
                  for fk in (0.75, 1.0, 1.25) for ft in (0.7, 1.0, 1.3)]
            print(f"{f'Kp {kp:.2f} (piKp {kp*1000:.0f}) Ti {ti}':34s} | {np.mean([r['pasmo'] for r in rr]):8.2f} | {max(r['pasmo'] for r in rr):9.2f} | "
                  f"{np.mean([r['std'] for r in rr]):6.2f} | {min(r['w2'] for r in rr):7.0f} | {np.mean([r['ruchy'] for r in rr]):5.1f}")

    print("\n=== Reguły z literatury ===")
    for nazwa, (kpr, th, tau) in (('A wolny', (0.8, 13, 195)), ('B szybki', (1.2, 5, 15))):
        K = kpr * tau
        Ku = math.pi / (2 * kpr * th) if tau > 4 * th else None
        print(f"[{nazwa}] K={K:.0f} K/u, τ={tau}, θ={th}:")
        if Ku: print(f"   Ziegler–Nichols (całkujący): Ku≈{Ku:.3f}, Pu≈{4*th} min → PI Kp {0.45*Ku:.3f}, Ti {4*th/1.2:.0f} min")
        for n, tc in (('τc=θ (ciasno)', 1), ('τc=2θ', 2), ('τc=3θ (gładko)', 3)):
            Kc = tau / (K * (tc * th + th)); tI = min(tau, 4 * (tc * th + th))
            print(f"   SIMC {n}: Kc={Kc:.3f} (piKp {Kc*1000:.0f}), τI={tI:.0f} min")
        if Ku: print(f"   ISA/McMillan (całkujący): Kp_max≈0,5/(k'θ)={0.5/(kpr*th):.3f}, Ti 4θ={4*th}…40θ min")
