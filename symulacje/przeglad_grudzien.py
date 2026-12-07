#!/usr/bin/env python3
"""[03.12] Przeglad grudnia (01-03.12) bez modelu: cykl pompy, jakosc estymaty trendu i przewidywania.
Odpowiada na pytanie: czy stale regulatora (ZD_OKNO_MIN 30, ZD_ALPHA 0,4, wyprzedzenieServo 30, ZD_TAU_ART 8, D) sa
uzasadnione DANYMI, a nie zalozeniami."""
import numpy as np, dane, datetime
d = dane.wczytaj_wszystko()
ts, T, P, U = d['ts'], d['T'], d['P'], d['U']
L = dane.L
gru = ts >= datetime.datetime(2026, 12, 1, 0, 0).replace(tzinfo=datetime.timezone.utc).timestamp()
print(f"GRUDZIEN: {gru.sum()} probek {L(ts[gru][0])} .. {L(ts[gru][-1])}")

# --- odcinki ciagle tylko grudzien, piec w pracy (T>40)
segs = [(a, b) for a, b in dane.odcinki_ciagle(ts) if ts[a] >= ts[gru][0]]

# ===== 1. profil cyklu pompy (grudzien)
starts = [i for a, b in segs for i in range(a + 1, b) if P[i] >= 1 and P[i - 1] < 1]
prof = []
for k in range(len(starts) - 1):
    i, j = starts[k], starts[k + 1]
    if 21 <= j - i <= 22 and T[i:j].mean() > 40:
        prof.append(T[i:j][:21] - T[i - 1])
prof = np.array(prof)
print(f"\n1. CYKL POMPY (grudzien, {len(prof)} cykli 21 min, T>40): mediana odczytu wzgledem minuty przed startem pompy")
print("   t[min]: " + " ".join(f"{o:+3d}" for o in range(0, 21, 2)))
print("   med   : " + " ".join(f"{np.median(prof[:, o]):+3.1f}" for o in range(0, 21, 2)))
amp = prof.max(1) - prof.min(1)
print(f"   amplituda w cyklu: mediana {np.median(amp):.1f} K; skok t+1 vs t-1: mediana {np.median(prof[:,1]):+.2f}, P25 {np.percentile(prof[:,1],25):+.2f}, P75 {np.percentile(prof[:,1],75):+.2f}")

# ===== 2. estymata trendu: regulator (EMA alpha + regresja N min) vs "prawda" (nachylenie sredniej z pelnych cykli, centrowane)
def ema(x, a):
    y = np.empty_like(x); y[0] = x[0]
    for i in range(1, len(x)): y[i] = a * x[i] + (1 - a) * y[i - 1]
    return y
def slope(x, n):   # nachylenie regresji po ostatnich n probkach [K/h], jak zdNachylenie
    out = np.full(len(x), np.nan)
    xi = np.arange(n); xm = xi.mean(); den = ((xi - xm) ** 2).sum()
    for i in range(n - 1, len(x)):
        y = x[i - n + 1:i + 1]; out[i] = ((xi - xm) * (y - y.mean())).sum() / den * 60
    return out
def prawda_v(x, cyk=21):   # srednia ruchoma 2 cykle, centrowana, nachylenie na +-cyk
    m = np.convolve(x, np.ones(2 * cyk) / (2 * cyk), mode='same')
    out = np.full(len(x), np.nan); out[cyk:-cyk] = (m[2 * cyk:] - m[:-2 * cyk]) / (2 * cyk) * 60
    return out
print("\n2. ESTYMATA TRENDU v [K/h]: blad RMS wzgledem trendu 'prawdziwego' (srednia 42 min centrowana) — mniejszy = lepszy")
print("   (ocena na odcinkach grudnia z T>40, pomijajac 63 min rozbiegu)")
res = {}
for alpha in (1.0, 0.4, 0.2):
    for n in (10, 21, 30, 42, 63):
        errs = []
        for a, b in segs:
            x = T[a:b]
            if len(x) < 200 or x.mean() < 40: continue
            v = slope(ema(x, alpha), n); vt = prawda_v(x)
            m = ~np.isnan(v) & ~np.isnan(vt); m[:63] = False
            errs.append((v[m] - vt[m]))
        e = np.concatenate(errs); res[(alpha, n)] = e
        print(f"   alpha {alpha:3.1f}  okno {n:2d} min: RMS {np.sqrt(np.mean(e**2)):4.2f} K/h   P90|e| {np.percentile(np.abs(e),90):4.2f}")
vt_all = np.concatenate([prawda_v(T[a:b])[63:] for a, b in segs if b - a >= 200 and T[a:b].mean() > 40])
vt_all = vt_all[~np.isnan(vt_all)]
print(f"   dla skali: prawdziwy trend |v| mediana {np.median(np.abs(vt_all)):.2f} K/h, P90 {np.percentile(np.abs(vt_all),90):.2f} K/h")

# ===== 3. przewidywanie Tpred = Tf + v*H/60 vs rzeczywista srednia T za H min (srednia 21 min wokol t+H)
print("\n3. PRZEWIDYWANIE: blad RMS [K] 'Tpred(t) - srednia T w cyklu wokol t+H' dla roznych horyzontow H (alpha 0,4, okno 30)")
for H in (0, 5, 10, 15, 20, 30, 45):
    errs = []; errs0 = []
    for a, b in segs:
        x = T[a:b]
        if len(x) < 200 or x.mean() < 40: continue
        tf = ema(x, 0.4); v = slope(tf, 30)
        m21 = np.convolve(x, np.ones(21) / 21, mode='same')
        for i in range(63, len(x) - H - 11):
            errs.append(tf[i] + v[i] * H / 60 - m21[i + H]); errs0.append(tf[i] - m21[i + H])
    e = np.array(errs); e0 = np.array(errs0)
    print(f"   H={H:2d} min: z trendem RMS {np.sqrt(np.mean(e**2)):4.2f}   bez trendu (Tpred=Tf) RMS {np.sqrt(np.mean(e0**2)):4.2f}   -> trend {'pomaga' if np.sqrt(np.mean(e**2))<np.sqrt(np.mean(e0**2)) else 'SZKODZI'}")

# ===== 4. poprawka D: czy skok przy pompie zalezy od czegokolwiek (poziom T, trend przed)?
print("\n4. SKOK PRZY STARCIE POMPY (grudzien): zaleznosc od poziomu T i trendu przed pompa")
sk = []; lvl = []; tr = []
for k in range(len(starts) - 1):
    i = starts[k]
    if i < 12 or T[i - 1] < 40: continue
    sk.append(max(T[i + 1], T[i + 2]) - T[i - 1]); lvl.append(T[i - 1]); tr.append(T[i - 1] - T[i - 8])
sk, lvl, tr = map(np.array, (sk, lvl, tr))
print(f"   n={len(sk)}  skok mediana {np.median(sk):+.2f}  korelacja z poziomem T {np.corrcoef(sk,lvl)[0,1]:+.2f}, z trendem 7 min przed {np.corrcoef(sk,tr)[0,1]:+.2f}")
for lo, hi in ((40, 50), (50, 55), (55, 60), (60, 90)):
    m = (lvl >= lo) & (lvl < hi)
    if m.sum() >= 5: print(f"   T {lo}-{hi}: n={m.sum():3d} skok mediana {np.median(sk[m]):+.2f}")

# ===== 5. alternatywne estymatory: srednia z pelnego cyklu pompy (21 min) zamiast EMA + regresja
print("\n5. ALTERNATYWY (blad RMS [K] przewidywania sredniej T w cyklu wokol t+H; H = horyzont):")
def ma(x, n):
    out = np.full(len(x), np.nan); c = np.cumsum(np.insert(x, 0, 0.0))
    out[n - 1:] = (c[n:] - c[:-n]) / n; return out
warianty = {
    'dzis: EMA.4 + regresja 30, pelny trend':      lambda x: (ema(x, .4), slope(ema(x, .4), 30)),
    'EMA.4 + regresja 30, trend x0.5':              lambda x: (ema(x, .4), 0.5 * slope(ema(x, .4), 30)),
    'EMA.4 + regresja 42, trend x0.5':              lambda x: (ema(x, .4), 0.5 * slope(ema(x, .4), 42)),
    'MA21 (1 cykl pompy), bez trendu':              lambda x: (ma(x, 21), np.zeros(len(x))),
    'MA21 + nachylenie MA21 na 21 min':             lambda x: (ma(x, 21), np.r_[np.full(21, np.nan), (ma(x, 21)[21:] - ma(x, 21)[:-21]) / 21 * 60]),
    'MA21 + nachylenie MA21 na 42 min':             lambda x: (ma(x, 21), np.r_[np.full(42, np.nan), (ma(x, 21)[42:] - ma(x, 21)[:-42]) / 42 * 60]),
    'MA21 + nachyl. MA21/42 min x0.5':              lambda x: (ma(x, 21), 0.5 * np.r_[np.full(42, np.nan), (ma(x, 21)[42:] - ma(x, 21)[:-42]) / 42 * 60]),
    'MA42, bez trendu':                             lambda x: (ma(x, 42), np.zeros(len(x))),
}
print(f"   {'wariant':44s} " + " ".join(f"H={H:2d}" for H in (0, 10, 15, 20, 30)))
for nazwa, f in warianty.items():
    line = f"   {nazwa:44s} "
    for H in (0, 10, 15, 20, 30):
        errs = []
        for a, b in segs:
            x = T[a:b]
            if len(x) < 200 or x.mean() < 40: continue
            tf, v = f(x); m21 = np.convolve(x, np.ones(21) / 21, mode='same')
            for i in range(63, len(x) - H - 11):
                if np.isnan(tf[i]) or np.isnan(v[i]): continue
                errs.append(tf[i] + v[i] * H / 60 - m21[i + H])
        e = np.array(errs); line += f" {np.sqrt(np.mean(e**2)):4.2f}"
    print(line)
print("   (H=0: ile estymata 'teraz' odbiega od sredniej cyklu = szum, ktory regulator PI calkuje)")
