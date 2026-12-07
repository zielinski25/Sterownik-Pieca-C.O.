#!/usr/bin/env python3
"""[05.12] JEDNO miejsce: wszystkie obliczenia i symulacje od nowa, poprawna mapa czujników (a[10] = czujnik dymu MQ, NIE spaliny).
Wynik: WYNIKI-PODSUMOWANIE-05-12.txt (ten wydruk) + WYNIKI-PODSUMOWANIE-05-12.md (opis)."""
import numpy as np, warnings, time
from datetime import datetime, timezone
from multiprocessing import Pool
warnings.filterwarnings('ignore')
from _wsp import *          # ts T R P U K S Z BJ PK TR hour day ok cc lagcorr fut ma
from sym_siatka import miary, OD_PI
import sym_pompa as SP
t_start = time.time()
noce = (('02/03 (piKp 80 / piTi 20)', 2, 3), ('03/04 (piKp 80 / piTi 50)', 3, 4), ('04/05 (piKp ~140 / piTi 50)', 4, 5))
def noc_idx(d0, d1):
    t0 = datetime(2026, 12, d0, 21, tzinfo=timezone.utc).timestamp(); t1 = datetime(2026, 12, d1, 5, tzinfo=timezone.utc).timestamp()
    return (ts >= t0) & (ts < t1)
print('=' * 100); print('A. TRZY NOCE 22:00–06:00, zadana 55 °C — co zmierzono'); print('=' * 100)
print(f"{'noc':30s} | T śr | std T | pasmo | ±2 °C | max | min | u śr | std u | klapa>0 | ruchy/h | okres osc.")
ruch = np.r_[False, (np.diff(K) != 0) | (np.diff(S) != 0)]
def okres(m):
    x = (T - ma(T, 120))[m]; x = x[np.isfinite(x)]; x -= x.mean(); ac = np.correlate(x, x, 'full')[len(x) - 1:] / np.sum(x * x)
    i = 1
    while i < len(ac) - 1 and not (ac[i] < ac[i - 1] and ac[i] < ac[i + 1]): i += 1
    j = i
    while j < len(ac) - 1 and not (ac[j] > ac[j - 1] and ac[j] > ac[j + 1]): j += 1
    return j
for nm, d0, d1 in noce:
    m = noc_idx(d0, d1); r = miary(T[m], U[m], 55)
    print(f"{nm:30s} | {T[m].mean():4.1f} | {r['std']:5.2f} | {r['pasmo']:5.2f} | {r['w2']:4.0f} % | {T[m].max():4.1f} | {T[m].min():4.1f} | {U[m].mean()*100:3.0f} % | {U[m].std()*100:3.0f} % | {100*(K[m]>0).mean():4.0f} %  | {ruch[m].sum()/(m.sum()/60):5.1f} | {okres(m)} min")
print("pasmo = std średniej 21-min (wolne wahania), ±2 °C = % czasu w 53–57. Wniosek: Ti 50 zmniejsza wolne wahania (0,86 vs 1,49);"
      " Kp 140 je przywraca (1,58) i podwaja ruch powietrza — regulator sam robi cykl ~43 min.")
print(); print('=' * 100); print('B. ŚLAD POMPY (1 min ON / 20 OFF) w odczycie kotła — 164 cykle od 02.12 20:20'); print('=' * 100)
starts = [i for i in range(4, n - 22) if P[i] and not P[i - 1] and ts[i] >= OD_PI and not np.any(P[i + 2:i + 21]) and ts[i + 21] - ts[i - 4] < 27 * 60]
A_ = np.array([T[i:i + 21] - T[i - 3:i].mean() for i in starts]); prof = A_.mean(0)
print('średni ślad (°C względem 3 min przed pompą), minuty 0..20:'); print(' '.join(f'{x:+.2f}' for x in prof))
print(f'górka max {prof.max():+.2f} (min {prof.argmax()}), dołek {prof.min():+.2f} (min {prof.argmin()}), ślad znika po {np.argmax(prof[10:] > -0.1)+10} min')
k20 = A_[:, 19:21].mean(1); print(f'ale po 20 min odczyt jest średnio {np.abs(k20).mean():.1f} °C (std {k20.std():.1f}) gdzie indziej niż przed pompą — to prawdziwa zmiana wody (ogień), nie pompa: |>1 °C| {100*(np.abs(k20)>1).mean():.0f} %, |>2| {100*(np.abs(k20)>2).mean():.0f} %')
# ile ruchów regulatora przypada na pierwsze 15 min po pompie
faza = np.full(n, 99); f = 99
for i in range(n):
    f = 0 if (P[i] and (i == 0 or not P[i - 1])) else f + 1; faza[i] = f
m = (ts >= OD_PI); print(f'ruchy serw w minutach 0–14 po starcie pompy: {100*ruch[m&(faza<15)].sum()/ruch[m].sum():.0f} % ruchów (to {100*(faza[m]<15).mean():.0f} % czasu) — regulator reaguje na ślad pompy nieznacznie częściej niż losowo')
print(); print('=' * 100); print('C. CO PRZEWIDUJE TEMPERATURĘ ZA 20/40/60 MIN (RMS błędu °C; mniejszy = lepszy)'); print('=' * 100)
g = lambda k: np.array([r.get(k, np.nan) if r.get(k) is not None else np.nan for r in rows], float)
tf = g('zd_tf'); pred = g('zd_pred'); T21 = ma(T, 21); T42 = ma(T, 42)
mm = (ts >= OD_PI) & np.isfinite(pred)
print(f"{'horyzont':9s} | odczyt | zd_tf (filtr) | zd_pred (przewidywanie firmware) | MA21 | MA42")
for h in (20, 40, 60):
    cel = np.array([T[i + h - 10:i + h + 11].mean() if i + h + 11 <= n and ts[i + h + 10] - ts[i] < (h + 12) * 60 else np.nan for i in range(n)])
    okm = mm & np.isfinite(cel) & np.isfinite(T42)
    rms = lambda x: np.sqrt(np.mean(np.square((x - cel)[okm])))
    print(f'{h:3d} min   | {rms(T):6.2f} | {rms(tf):13.2f} | {rms(pred):32.2f} | {rms(T21):4.2f} | {rms(T42):4.2f}')
print('inne sygnały z wyprzedzeniem (|r| z ΔT za 10–60 min): czujnik dymu MQ ≤ 0,10, trociny ≤ 0,28 (tylko faza pompy), powrót = zegar pompy, zewn/wiatr/rh/ciśnienie ≈ 0.')
print('Wniosek: przewidywanie firmware (wyprzedzenieServo) przewiduje GORZEJ niż goły odczyt; średnia 21–42 min najlepiej.')
print(); print('=' * 100); print('D. KLAPA vs SYBEREK — co robi z wodą (zdarzenia ruchu, reszta spokojna; tylko T i trociny)'); print('=' * 100)
dK = np.r_[np.nan, np.diff(K)]; dS = np.r_[np.nan, np.diff(S)]
for lab, x, prog in (('klapa +≥20°', dK, 20), ('klapa −≥20°', -dK, 20), ('syberek +≥15° (otwarcie)', dS, 15), ('syberek −≥15° (zamknięcie)', -dS, 15)):
    idx = [i for i in range(20, n - 60) if x[i] >= prog and ts[i + 60] - ts[i - 20] < 85 * 60]
    print(f'{lab:28s} n={len(idx):3d}  ΔT po 10/20/40/60 min: ' + ' '.join(f'{np.nanmean([T[i+o]-T[i-1] for i in idx]):+.2f}' for o in (10, 20, 40, 60)) + '   Δtrociny po 20/60: ' + ' '.join(f'{np.nanmean([TR[i+o]-TR[i-1] for i in idx]):+.2f}' for o in (20, 60)))
print(f'klapa = 0° przez {100*(K==0).mean():.0f} % czasu (noce: ' + ', '.join(f'{100*(K[noc_idx(d0,d1)]==0).mean():.0f} %' for _, d0, d1 in noce) + ') — wtedy regulator rusza wyłącznie syberkiem.')
print('Wniosek: na otwarcie klapy woda odpowiada +2,6 °C w 20–40 min; na ruchy syberka odpowiedzi wody nie widać (pętla zamknięta — rozstrzygnie test nocny).')
print(); print('=' * 100); print('E. SYMULACJA — jeden zestaw wariantów, 4 modele pieca, ślad pompy jak zmierzony (×1, losowa amplituda cyklu)'); print('=' * 100)
W = {
    'A  dziś: 80/50, wyprz 10':            (80, 50, 10, {}),
    'B  80/50, wyprz 0':                   (80, 50, 0, {}),
    'C  130/50, wyprz 0':                  (130, 50, 0, {}),
    'D  130/50 + trzymaj 12 min po pompie': (130, 50, 0, dict(trzymaj=12)),
    'E  MA21 + 130/100, wyprz 0':          (130, 100, 0, dict(ma_n=21)),
    'F  MA21 + 130/50, wyprz 0':           (130, 50, 0, dict(ma_n=21)),
    'G  140/50, wyprz 10 (noc 04/05)':     (140, 50, 10, {}),
}
modele = [('M1 5 dni (zwłoka ognia 60)', 'okna5d.json', {}), ('M2 4 dni (zwłoka 30)', 'okna4d.json', {}), ('M3 szybki ogień (zwłoka 10)', 'okna4d.json', dict(tauF=10.0)), ('M4 szybki, mały przeciek', 'okna4d.json', dict(tauF=10.0, leak0=0.5))]
def praca(a):
    nm, dat, kp, ti, wy, war = a
    Pp = dat['P']; amp = np.ones(len(Pp)); r = np.random.default_rng(7); av = 1.0
    for i in range(len(Pp)):
        if Pp[i] and (i == 0 or not Pp[i - 1]): av = float(np.exp(r.normal(0, 0.35)))
        amp[i] = av
    SP.PROFIL_AMP = amp
    return nm, SP.odegraj(dat, kp / 1000, ti, wy, war, profil=1.0)
wyn = {}
for mi, (mnm, plik, nad) in enumerate(modele):
    dat = SP.przygotuj(plik); dat.update(nad)
    with Pool(2) as pool: res = pool.map(praca, [(nm, dat, kp, ti, wy, war) for nm, (kp, ti, wy, war) in W.items()])
    for nm, r in res: wyn.setdefault(nm, []).append(r)
print('std temperatury WODY (°C) w ocenie od 02.12 20:20; w nawiasie ruchy serw/h; "pasmo" = std średniej 21-min')
print(f"{'wariant':38s} | " + ' | '.join(f'{m[0][:4]:>6s}' for m in modele) + ' | śr std | śr pasmo | ruchy/h | std u')
for nm, rr in W.items():
    r = wyn[nm]; print(f"{nm:38s} | " + ' | '.join(f"{x['std']:6.2f}" for x in r) + f" | {np.mean([x['std'] for x in r]):6.2f} | {np.mean([x['pasmo'] for x in r]):8.2f} | {np.mean([x['ruchy'] for x in r]):7.1f} | {np.mean([x['ustd'] for x in r]):4.1f}")
print('Granice modelu: model jest spokojniejszy niż piec (nie ma ±2,8 °C/cykl zawracających wahnięć) — pokazuje KOSZT opóźnienia filtra,'
      ' nie jego zysk; zysk filtra widać w C na danych. Wariant D (trzymaj) wygrywa tylko w modelu — na danych (B) trzymanie nie niesie lepszej informacji niż odczyt.')
print(f'\nczas {time.time()-t_start:.0f} s')
