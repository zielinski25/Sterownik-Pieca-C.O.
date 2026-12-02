# -*- coding: utf-8 -*-
"""
Eksploracja 5 (02.12.2026) – regulator zdarzeniowy 3.58.33 na PRAWDZIWYCH danych z działającą klapą.

Nowe względem rund 1–4: mamy 15 h zapisu (01.12 14:00 → 02.12 05:09) z polami zd_tkor/zd_tf/zd_pred/zd_ruch
i pozycjami serw, w tym noc z katMaxKlapy = 72, gdzie ruchy klapy mają widoczny skutek.

Części:
  A. ODTWORZENIE – dokładna kopia regulatora z firmware (regulatorZdarzeniowy + servoKrokAuto) karmiona
     zapisanym czujnikiem i pompą. Sprawdzamy, czy odtwarza zapisane Tf/pred i ruchy (01:06, 01:21, 02:20, 02:35,
     02:51, 03:06). Jeśli tak – kopia jest wiarygodna i można na niej testować warianty.
  B. KONTRFAKTY NA ZAPISIE (otwarta pętla) – co każdy wariant zrobiłby w tych samych minutach. Nie zmienia pieca,
     ale pokazuje wprost, czy ruch „pod prąd” 02:35 by się zdarzył.
  C. KALIBRACJA PIECA – model z asymetrią (żar rozpala się wolno, gaśnie szybko) dopasowany do nocy 02.12.
  D. ZAMKNIĘTA PĘTLA – scenariusz „dołożenie → wybuch → wypalanie 6 h” + scenariusz „stabilny”; warianty nastaw
     (mnożnik, W, odstęp, skoki) i warianty firmware (okno trendu, hamulec kierunku, krok asymetryczny).

Uruchomienie:  python3 narzedzia/symulator-serw/eksploracja5.py  [--png prefix]
"""
import sys, math, json, datetime, itertools
import numpy as np

TZ = datetime.timezone(datetime.timedelta(hours=1))
def hm(ts): return datetime.datetime.fromtimestamp(ts, TZ).strftime('%d %H:%M')

# ---------------------------------------------------------------- dane
def load(paths, t0, t1):
    recs = {}
    for p in paths:
        for r in json.load(open(p, encoding='utf-8')).values():
            if isinstance(r, dict) and 'ts' in r and 'a' in r: recs[r['ts']] = r
    ts = sorted(t for t in recs if t0 <= t <= t1)
    rows = []
    for t in ts:
        r = recs[t]
        rows.append(dict(ts=t, T=r['a'][2] / 10, R=r['a'][4] / 10, k=r['k'], s=r['s'], pump=bool(r['state'] & 1),
                         tkor=r.get('zd_tkor'), tf=r.get('zd_tf'), pred=r.get('zd_pred'), ruch=bool(r.get('zd_ruch'))))
    return rows

# ---------------------------------------------------------------- geometria (jak model.py)
def a_klapy(k):
    k = max(0.0, min(float(k), 90.0)); return min(1.0, 161.0 * math.sin(math.radians(k)) / 112.0)
def d_syberka(s):
    return 1.0 - 0.5 * math.cos(math.radians(max(0.0, min(float(s), 90.0))))
def u_of(k, s, leak=0.35, q=3.0):
    return (leak + (1 - leak) * a_klapy(k)) * d_syberka(s) ** q

# ---------------------------------------------------------------- regulator 3.58.33 (kopia 1:1)
class Nastawy:
    def __init__(self, **kw):
        self.zad = 55; self.hist = 1; self.W = 20; self.odstep = 15; self.skokK = 33; self.skokS = 10
        self.odchyl = 3; self.mn = 2; self.kMax = 72; self.sMin = 45
        # warianty firmware
        self.okno = 30          # ZD_OKNO_MIN
        self.alpha = 0.2        # ZD_ALPHA
        self.trend_z = 'tf'     # 'tf' (jak firmware) | 'tkor' (bez EMA)
        self.hamulec = 0.0      # >0: nie domykaj, gdy surowy czujnik spadł o >= hamulec w 3 min (i odwrotnie)
        self.asym = 1.0         # mnożnik kroku przy DOMYKANIU (0.5 = pół kroku)
        self.klapa_pierwsza = False   # przy otwieraniu najpierw klapa, potem syberek
        self.__dict__.update(kw)

class Regulator:
    """regulatorZdarzeniowy() + servoKrokAuto() z 3.58.33, krok 1 min. Stan serw trzyma sam."""
    def __init__(self, n: Nastawy, k0, s0, D0=3.0):
        self.n = n; self.k = k0; self.s = s0
        self.hist = []; self.Tf = None; self.v = 0.0; self.D = D0; self.Tkor = None; self.Tpred = None
        self.tau = 0.0; self.ostPrzed = None; self.swiezy = False; self.swiezyMin = None; self.uczyl = False
        self.pompaPrev = False; self.ostRuch = None; self.ruchy = 0; self.t = 0
        self.surowe = []

    def _nach(self, ys):
        n = len(ys)
        if n < 3: return 0.0
        x = np.arange(n, dtype=float); y = np.asarray(ys, float)
        sx, sy, sxx, sxy = x.sum(), y.sum(), (x * x).sum(), (x * y).sum()
        m = n * sxx - sx * sx
        return 0.0 if m <= 0 else (n * sxy - sx * sy) / m * 60.0

    def _popr(self, tau):
        return 0.0 if tau <= 1.0 else self.D * (1.0 - math.exp(-(tau - 1.0) / 8.0))

    def krok_serw(self, zam, odch):
        n = self.n
        mn = n.mn if odch > n.odchyl else 1
        skokS = max(1, int(round((90 - n.sMin) * n.skokS / 100.0)) * mn)
        skokK = max(1, int(round(n.kMax * n.skokK / 100.0)) * mn)
        if zam:
            skokK = max(1, int(round(skokK * n.asym))); skokS = max(1, int(round(skokS * n.asym)))
            if self.k > 0:
                self.k = max(min(self.k, n.kMax) - skokK, 0); return True
            if self.s > n.sMin:
                self.s = max(self.s - skokS, n.sMin); return True
            return False
        if n.klapa_pierwsza:
            if self.k < n.kMax: self.k = min(self.k + skokK, n.kMax); return True
            if self.s < 90: self.s = min(max(self.s, n.sMin) + skokS, 90); return True
            return False
        if self.s < 90: self.s = min(max(self.s, n.sMin) + skokS, 90); return True
        if self.k < n.kMax: self.k = min(self.k + skokK, n.kMax); return True
        return False

    def tick(self, Tsur, pompa):
        """Jedna minuta. Zwraca (ruch: -1/0/+1)."""
        self.t += 1; n = self.n
        ok = 0.0 < Tsur <= 100.0
        # obserwacja pompy (w firmware co 5 s; tu minuta = pompa pracowała >= 30 s)
        if pompa and not self.pompaPrev: self.swiezy = False; self.uczyl = False
        if pompa and ok:
            if not self.uczyl and self.ostPrzed is not None and self.tau >= 10:
                ks = 1.0 - math.exp(-(self.tau - 1.0) / 8.0)
                if ks > 0.3:
                    Dn = min(8.0, max(0.0, (Tsur - self.ostPrzed) / ks)); self.D = 0.9 * self.D + 0.1 * Dn
                self.uczyl = True
            self.swiezy = True; self.swiezyMin = self.t; self.tau = 0.0
        if not pompa:
            if ok: self.ostPrzed = Tsur
            self.swiezy = False
        if not self.swiezy and self.swiezyMin is not None: self.tau = float(self.t - self.swiezyMin)
        self.pompaPrev = pompa
        if not ok: return 0
        Tk = Tsur + (0.0 if self.swiezy else self._popr(self.tau))
        self.Tkor = Tk
        self.Tf = Tk if self.Tf is None else n.alpha * Tk + (1 - n.alpha) * self.Tf
        self.hist.append(self.Tf if n.trend_z == 'tf' else Tk)
        if len(self.hist) > n.okno + 1: self.hist.pop(0)
        self.v = self._nach(self.hist)
        self.Tpred = self.Tf + self.v * n.W / 60.0
        self.surowe.append(Tsur)
        e = self.Tpred - n.zad
        zam = e > n.hist; otw = e < -n.hist
        if not zam and not otw: return 0
        if self.ostRuch is not None and (self.t - self.ostRuch) < n.odstep: return 0
        if n.hamulec > 0 and len(self.surowe) >= 4:
            d3 = self.surowe[-1] - self.surowe[-4]
            if zam and d3 <= -n.hamulec: return 0
            if otw and d3 >= n.hamulec: return 0
        if self.krok_serw(zam, abs(e)):
            self.ostRuch = self.t; self.ruchy += 1
            return -1 if zam else 1
        return 0

# ---------------------------------------------------------------- A. odtworzenie
def czesc_A(rows, D0, nast=None):
    print("\n=== A. ODTWORZENIE regulatora 3.58.33 na zapisie %s → %s (%d min) ===" % (hm(rows[0]['ts']), hm(rows[-1]['ts']), len(rows)))
    reg = Regulator(nast or Nastawy(), rows[0]['k'], rows[0]['s'], D0=D0)
    err_tf, err_pred, moves_sim, moves_real = [], [], [], []
    for r in rows:
        # pozycje serw bierzemy z zapisu (żeby błąd jednego ruchu nie psuł reszty)
        reg.k, reg.s = r['k'], r['s']
        m = reg.tick(r['T'], r['pump'])
        if r['tf'] is not None and reg.Tf is not None: err_tf.append(reg.Tf - r['tf'])
        if r['pred'] is not None and reg.Tpred is not None: err_pred.append(reg.Tpred - r['pred'])
        if m: moves_sim.append((r['ts'], m, reg.Tpred))
        if r['ruch']: moves_real.append(r['ts'])
    print("Tf: śr. błąd %+.2f, |maks| %.2f °C   pred: śr. %+.2f, |maks| %.2f °C  (po rozbiegu 30 min)" % (
        np.mean(err_tf[30:]), np.max(np.abs(err_tf[30:])), np.mean(err_pred[30:]), np.max(np.abs(err_pred[30:]))))
    print("Ruchy zapisane (%d): %s" % (len(moves_real), ", ".join(hm(t)[3:] for t in moves_real)))
    print("Ruchy z kopii  (%d): %s" % (len(moves_sim), ", ".join("%s%s" % (hm(t)[3:], '▲' if m > 0 else '▼') for t, m, _ in moves_sim)))
    return reg.D

# ---------------------------------------------------------------- B. kontrfakty na zapisie
def czesc_B(rows, warianty, D0):
    print("\n=== B. KONTRFAKTY na zapisie (otwarta pętla: piec i serwa jak w zapisie, patrzymy tylko na decyzje) ===")
    print("Ruch „pod prąd” = domknięcie, gdy surowy czujnik spadł w ostatnich 3 min, albo otwarcie, gdy wzrósł.")
    print("%-44s %6s %8s %10s  %s" % ("wariant", "ruchy", "pod prąd", "|błąd 20|", "ruchy (▲/▼, czas)"))
    for nazwa, nast in warianty:
        reg = Regulator(nast, rows[0]['k'], rows[0]['s'], D0=D0)
        preds = {}; errs = []; moves = []; against = 0
        for i, r in enumerate(rows):
            reg.k, reg.s = r['k'], r['s']
            m = reg.tick(r['T'], r['pump'])
            if reg.Tpred is not None: preds[i + nast.W] = reg.Tpred
            if i in preds and i > 40: errs.append(abs(preds[i] - r['T']))
            if m:
                d3 = r['T'] - rows[max(0, i - 3)]['T']
                pp = (m < 0 and d3 <= -0.5) or (m > 0 and d3 >= 0.5)
                against += pp
                moves.append("%s%s%s" % (hm(r['ts'])[3:], '▲' if m > 0 else '▼', '!' if pp else ''))
        print("%-44s %6d %8d %10.2f  %s" % (nazwa, len(moves), against, np.mean(errs) if errs else float('nan'), " ".join(moves)))

# ---------------------------------------------------------------- C. model pieca z asymetrią
class Piec:
    """T – woda w kotle; E – żar 0..1 goni powietrze u z τ_up (rozpalanie) / τ_dn (gaśnięcie);
    z – paliwo (mnożnik mocy); pompa: impuls zabierający hp·(T−Tref); odbiór ciągły b."""
    def __init__(self, a=11.0, b=0.45, Tref=40.0, tau_up=35.0, tau_dn=6.0, leak=0.35, q=3.0, hp=0.10):
        self.a, self.b, self.Tref, self.tau_up, self.tau_dn, self.leak, self.q, self.hp = a, b, Tref, tau_up, tau_dn, leak, q, hp
    def step(self, T, E, k, s, pump, z, dt=1.0):
        u = u_of(k, s, self.leak, self.q)
        tau = self.tau_up if u > E else self.tau_dn
        E = E + (u - E) * dt / tau
        dT = self.a * E * z - self.b * (T - self.Tref)
        T = T + dT * dt / 60.0
        if pump: T -= self.hp * (T - self.Tref) / 2.0   # impuls 2 min → połowa na minutę
        return T, E

def replay_model(p, rows, z):
    T = rows[0]['T'] + 1.0; E = u_of(rows[0]['k'], rows[0]['s'], p.leak, p.q); out = []
    for r in rows:
        out.append(T); T, E = p.step(T, E, r['k'], r['s'], r['pump'], z)
    return np.array(out)

def czesc_C(rows):
    print("\n=== C. KALIBRACJA pieca (noc 02.12 01:00–03:30, klapa 72 w akcji) ===")
    # artefakt czujnika usuwamy z grubsza: porównujemy do odczytu „świeżego” (pompa) interpolowanego
    T = np.array([r['T'] for r in rows]); fresh = np.array([r['pump'] for r in rows])
    idx = np.where(fresh)[0]; Tw = np.interp(np.arange(len(T)), idx, T[idx])
    best = None
    for a, b, tu, td, leak, z in itertools.product([9, 11, 13, 15], [0.35, 0.45, 0.6], [20, 35, 50], [4, 6, 10], [0.3, 0.4], [0.9, 1.0, 1.1]):
        p = Piec(a=a, b=b, tau_up=tu, tau_dn=td, leak=leak)
        sim = replay_model(p, rows, z)
        rms = float(np.sqrt(np.mean((sim - Tw) ** 2)))
        if best is None or rms < best[0]: best = (rms, dict(a=a, b=b, tau_up=tu, tau_dn=td, leak=leak), z)
    print("najlepsze: RMS %.2f °C  %s  paliwo z=%.1f" % best)
    return best[1], best[2]

# ---------------------------------------------------------------- D. zamknięta pętla
def run(nast, p, seed, godz=8, T0=47.0, k0=None, s0=90, scen='dolozenie', D_art=2.0, szum=0.3):
    rng = np.random.default_rng(seed)
    reg = Regulator(nast, nast.kMax if k0 is None else k0, s0, D0=3.0)
    piec = Piec(**p)
    T = T0; E = u_of(reg.k, reg.s, piec.leak, piec.q); d = 0.0; Dc = D_art
    N = godz * 60; Th = np.empty(N); Tm_h = np.empty(N); moves = 0; against = 0; last = []
    zakl = 0.0
    for t in range(N):
        if scen == 'dolozenie':
            z = 1.35 * math.exp(-t / 300.0) + 0.35 if t < 360 else 0.35 + 1.35 * math.exp(-(t - 360) / 300.0) + 0.35 * 0  # dołożenie o t=0 i t=6h
            if t >= 360: z = 0.35 + 1.35 * math.exp(-(t - 360) / 300.0)
        else:
            zakl += (rng.normal(0, 0.02) - zakl / 60.0); z = 1.0 + max(-0.4, min(0.4, zakl))
        faza = t % 21; pump = faza < 2
        if pump: d = 0.0; Dc = D_art * (1 + 0.3 * rng.uniform(-1, 1))
        elif faza == 2: d = 0.0
        else: d += (Dc - d) / 8.0
        Tm = T - d + rng.normal(0, szum)
        m = reg.tick(Tm, pump)
        if m:
            moves += 1
            d3 = Tm - (last[-3] if len(last) >= 3 else Tm)
            against += (m < 0 and d3 <= -0.5) or (m > 0 and d3 >= 0.5)
        last.append(Tm)
        Th[t] = T; Tm_h[t] = Tm
        T, E = piec.step(T, E, reg.k, reg.s, pump, z)
    oc = Th[60:] - nast.zad
    return dict(T=Th, Tm=Tm_h, rms=float(np.sqrt(np.mean(oc ** 2))), p1=float(np.mean(np.abs(oc) <= 1) * 100),
                p2=float(np.mean(np.abs(oc) <= 2) * 100), tmax=float(Th[60:].max()), tmin=float(Th[60:].min()), ruchy=moves, pp=against)

def czesc_D(warianty, p, png=None):
    print("\n=== D. ZAMKNIĘTA PĘTLA – model z C, 8 h, ocena od 2. godziny, 6 losowań × 2 scenariusze ===")
    print("scenariusz 1: dołożenie o 0:00 i 6:00 (moc ×1,7 → wypalanie), start 47 °C klapa 100 %;  scenariusz 2: paliwo stabilne ±40 % wolno")
    print("%-44s %7s %7s %6s %6s %6s %6s %5s" % ("wariant", "w±1°C%", "w±2°C%", "RMS", "max", "min", "ruchy", "pod prąd"))
    wyn = {}
    for nazwa, nast in warianty:
        rs = []
        for scen in ('dolozenie', 'stabilny'):
            for sd in range(6):
                rs.append(run(nast, p, sd, scen=scen, k0=(None if scen == 'dolozenie' else 30), T0=(47.0 if scen == 'dolozenie' else 54.0)))
        agg = {k: float(np.mean([r[k] for r in rs])) for k in ('rms', 'p1', 'p2', 'ruchy', 'pp')}
        agg['tmax'] = max(r['tmax'] for r in rs); agg['tmin'] = min(r['tmin'] for r in rs)
        wyn[nazwa] = (agg, rs[0])
        print("%-44s %7.0f %7.0f %6.2f %6.1f %6.1f %6.1f %5.1f" % (nazwa, agg['p1'], agg['p2'], agg['rms'], agg['tmax'], agg['tmin'], agg['ruchy'], agg['pp']))
    if png:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(len(warianty), 1, figsize=(12, 1.6 * len(warianty)), sharex=True)
        for a, (nazwa, _) in zip(ax, warianty):
            r = wyn[nazwa][1]; x = np.arange(len(r['T'])) / 60.0
            a.axhspan(54, 56, color='#ddd'); a.plot(x, r['Tm'], color='#f66', lw=0.6); a.plot(x, r['T'], color='k', lw=1)
            a.set_ylim(44, 64); a.set_ylabel(nazwa.split()[0], rotation=0, ha='right', fontsize=8); a.grid(alpha=.3)
        ax[-1].set_xlabel('h od dołożenia'); fig.tight_layout(); fig.savefig(png + '-petla.png', dpi=100)
        print("wykres:", png + '-petla.png')
    return wyn

# ---------------------------------------------------------------- main
if __name__ == '__main__':
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    base = 'google_drive/'
    paths = [base + 'akwarium-367be-default-rtdb-01-export (2).json', base + 'akwarium-367be-default-rtdb-01-export (3).json',
             base + 'akwarium-367be-default-rtdb-02-export.json']
    t_noc0 = datetime.datetime(2026, 12, 2, 1, 0, tzinfo=TZ).timestamp(); t_noc1 = datetime.datetime(2026, 12, 2, 5, 9, tzinfo=TZ).timestamp()
    t_pop0 = datetime.datetime(2026, 12, 1, 14, 5, tzinfo=TZ).timestamp(); t_pop1 = datetime.datetime(2026, 12, 1, 20, 38, tzinfo=TZ).timestamp()
    noc = load(paths, t_noc0, t_noc1); pop = load(paths, t_pop0, t_pop1)

    # 01.12 po południu: katMaxKlapy 36, W 30 do ~15:25 potem 20 (kopia liczy z W 20 → pred przed 15:25 się rozjedzie)
    D_pop = czesc_A(pop, 3.0, Nastawy(kMax=36))
    czesc_A(noc, D_pop)

    WAR = [
        ("V0 3.58.33 jak teraz (W20 odst15 33/10 odch3 ×2)", Nastawy()),
        ("V1 mnożnik 1",                                      Nastawy(mn=1)),
        ("V2 W 10",                                           Nastawy(W=10)),
        ("V3 W 30",                                           Nastawy(W=30)),
        ("V4 odstęp 20",                                      Nastawy(odstep=20)),
        ("V5 skok klapy 20 %",                                Nastawy(skokK=20)),
        ("V6 skok syberka 45 %",                              Nastawy(skokS=45)),
        ("V7 mnożnik 1 + skok syberka 45",                    Nastawy(mn=1, skokS=45)),
        ("F1 okno trendu 10 min",                             Nastawy(okno=10)),
        ("F2 trend z Tkor (bez EMA), okno 10",                Nastawy(okno=10, trend_z='tkor')),
        ("F3 hamulec kierunku (0,5 °C / 3 min)",              Nastawy(hamulec=0.5)),
        ("F4 krok domykania ×0,5",                            Nastawy(asym=0.5)),
        ("F5 F1 + F3",                                        Nastawy(okno=10, hamulec=0.5)),
        ("F6 otwieranie: klapa przed syberkiem",              Nastawy(klapa_pierwsza=True)),
        ("F7 F3 + mnożnik 1 + klapa przed syberkiem",         Nastawy(hamulec=0.5, mn=1, klapa_pierwsza=True)),
        ("F8 F5 + mnożnik 1 + klapa przed syberkiem",         Nastawy(okno=10, hamulec=0.5, mn=1, klapa_pierwsza=True)),
        ("G1 W 10 + hamulec",                                 Nastawy(W=10, hamulec=0.5)),
        ("G2 W 10 + domykanie ×0,5",                          Nastawy(W=10, asym=0.5)),
        ("G3 hamulec + domykanie ×0,5",                       Nastawy(hamulec=0.5, asym=0.5)),
        ("G4 W 10 + hamulec + domykanie ×0,5",                Nastawy(W=10, hamulec=0.5, asym=0.5)),
        ("G5 G4 + klapa przed syberkiem",                     Nastawy(W=10, hamulec=0.5, asym=0.5, klapa_pierwsza=True)),
        ("G6 W 10 + skok klapy 20",                           Nastawy(W=10, skokK=20)),
        ("G7 W 15",                                           Nastawy(W=15)),
    ]
    czesc_B(noc, WAR, D_pop)
    p, z = czesc_C(noc[: 150])
    czesc_D(WAR, p, png)
    # odporność: inne piece
    print("\n=== D2. ODPORNOŚĆ – ten sam ranking na 4 innych piecach (model zmieniony) ===")
    kand = [w for w in WAR if w[0].split()[0] in ('V0', 'V1', 'V2', 'V5', 'G7', 'F3', 'F4', 'F7', 'G1', 'G3', 'G4', 'G5')]
    alt = [("żar rozpala się wolniej (τ_up 60)", dict(p, tau_up=60)), ("żar szybki (τ_up 15)", dict(p, tau_up=15)),
           ("moc −30 %", dict(p, a=p['a'] * 0.7)), ("moc +30 %, artefakt 3,5", dict(p, a=p['a'] * 1.3))]
    print("%-44s" % "wariant" + "".join("  %-22s" % n[:22] for n, _ in alt) + "  ŚR.RMS")
    for nazwa, nast in kand:
        cells = []; rr = []
        for an, ap in alt:
            rs = [run(nast, ap, sd, scen=sc, k0=(None if sc == 'dolozenie' else 30), T0=(47.0 if sc == 'dolozenie' else 54.0),
                      D_art=(3.5 if '3,5' in an else 2.0)) for sc in ('dolozenie', 'stabilny') for sd in range(4)]
            rms = np.mean([r['rms'] for r in rs]); p2 = np.mean([r['p2'] for r in rs]); mx = max(r['tmax'] for r in rs)
            cells.append("  rms %4.2f ±2:%3.0f%% mx%4.1f" % (rms, p2, mx)); rr.append(rms)
        print("%-44s" % nazwa + "".join(cells) + "  %5.2f" % np.mean(rr))
