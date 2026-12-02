# -*- coding: utf-8 -*-
"""
Eksploracja 4 – POMPA I CZUJNIK: czy regulator zdarzeniowy (co 1 min) przeżyje prawdziwy czujnik `ogrz`?

Czego nie było w rundach 1–3:
  * pompa 1/20 była "rozmazana" w stałej odbioru b – tu jest jawny impuls (1 min ON co 21 min) zabierający
    porcję ciepła naraz (piła na prawdziwej temperaturze kotła),
  * artefakt czujnika `ogrz`: między impulsami pompy woda w pionie stoi i stygnie, odczyt spada o 2–5 K
    i wraca dopiero przy pracującej pompie (README symulatora, obserwacja z nocy 30.11→1.12).
    Regulator co 1 min na surowym odczycie widzi "spadek 10 K/h" i otwiera klapę bez powodu.

Warianty:
  P0 baza 3.58.29 K3 – decyzja przy impulsie pompy (odczyt świeży)                      – odniesienie
  P1 predykcja 30 min co cykl pompy (runda 1)                                            – tylko odczyty świeże
  P2 zdarzeniowy naiwny – surowy odczyt co minutę                                        – oczekiwana katastrofa
  P3 zdarzeniowy na odczycie "zatrzaśniętym" (aktualizacja tylko przy pompie ON)
  P4 zdarzeniowy z KOREKTĄ artefaktu: uczy się, o ile odczyt opada między impulsami (skok przy włączeniu
     pompy), i dodaje tę poprawkę do odczytu w zależności od czasu od ostatniego impulsu (kształt wykładniczy, tau_d)
  P5 jak P4, ale regulator zna tylko odczyty + stan pompy, a kształt artefaktu ma zły (tau 5 / 12 zamiast 8)
  P6 zdarzeniowy bez artefaktu (czujnik w płaszczu kotła) – ile tracimy przez czujnik na pionie
  P7 zdarzeniowy na odczycie zatrzaśniętym + nachylenie z 3 ostatnich impulsów (per-cykl), decyzja co minutę
"""
import sys, time, math, itertools
import numpy as np
from multiprocessing import Pool
import eksploracja2 as e2
from eksploracja2 import Baza, Predykcja, Zdarzeniowy, K_MAX, S_MIN, B
from symulator import Kociol, PAR

OKRES_P = 21      # cykl pompy [min] (1/20)
ON_P = 1          # czas ON [min]

def uruchom4(reg, godzin=12, seed=0, T0=50.0, zakl=0.15, szum=0.3, model=None, skok=None,
             dp=1.5, Dmax=3.5, tau_d=8.0, Dzm=0.3):
    """dp – ile K zabiera jeden impuls pompy przy 55 °C (odbiór ciągły b jest o tyle mniejszy, równowaga ta sama);
    Dmax – o ile K opada odczyt `ogrz` między impulsami (0 = czujnik idealny); tau_d – stała czasowa opadania [min];
    Dzm – losowa zmienność Dmax z cyklu na cykl (ułamek)."""
    skok = {6 * 60: 0.30} if skok is None else dict(skok)
    rng = np.random.default_rng(seed + 2000)
    p = dict(PAR, **(model or {}))
    # podział odbioru: część impulsowa hp·(T−Tref) na impuls, reszta ciągła
    hp = dp / (55.0 - p['Tref'])                       # ułamek (T−Tref) zabierany jednym impulsem
    b_c = max(0.0, p['b'] - hp * 60.0 / OKRES_P)       # ciągła część odbioru [1/h]
    kociol = Kociol(T0=T0, k0=reg.k, s0=reg.s, p=dict(p, b=b_c), seed=seed, zakl=zakl, skok_paliwa=skok)
    T_h, k_h, s_h, m_h = [], [], [], []
    ruchy = 0; d = 0.0; Dc = Dmax
    for t in range(godzin * 60):
        faza = t % OKRES_P
        pompa = faza < ON_P
        if pompa:
            d = 0.0; Dc = Dmax * (1 + Dzm * rng.uniform(-1, 1))
        elif faza == ON_P:
            d = 0.0                                     # minutę po impulsie woda jeszcze świeża
        else:
            d += (Dc - d) / tau_d
        Tm = kociol.T - d + rng.normal(0, szum)
        k0, s0 = reg.k, reg.s
        reg.tick(t, Tm, pompa, dosypano=False)          # trzeci argument = stan pompy
        if reg.k != k0 or reg.s != s0: ruchy += 1
        T = kociol.krok(reg.k, reg.s)
        if pompa: kociol.T -= hp * (kociol.T - p['Tref']); T = kociol.T
        T_h.append(T); k_h.append(reg.k); s_h.append(reg.s); m_h.append(Tm)
    T_h = np.array(T_h); oc = T_h[120:] - reg.zad
    return dict(T=T_h, m=np.array(m_h), k=np.array(k_h), s=np.array(s_h), rms=float(np.sqrt(np.mean(oc ** 2))),
                w_pasmie=float(np.mean(np.abs(oc) <= 2) * 100), tmin=float(T_h[120:].min()), tmax=float(T_h[120:].max()), ruchy=ruchy)

# ------------------------------------------------------------------ regulatory
class ZdZatrzask(Zdarzeniowy):
    """Odczyt aktualizowany tylko przy pompie ON (i minutę po); między – trzymany."""
    def __init__(self, **kw): super().__init__(**kw); self.Th = None
    def tick(self, t, Tm, pompa, dosypano=False):
        if pompa or self.Th is None: self.Th = Tm
        super().tick(t, self.Th, 0.0, dosypano)

class ZdKorekta(Zdarzeniowy):
    """Korekta artefaktu: Tkor = Tm + D̂·(1 − exp(−τ/tau_est)), τ = czas od końca impulsu.
    D̂ uczony: przy włączeniu pompy skok = T_on − T_ostatni_przed; D̂ ← EMA(skok)."""
    def __init__(self, tau_est=8.0, ucz=0.3, D0=3.0, **kw):
        super().__init__(**kw); self.tau_e, self.ucz, self.D = tau_est, ucz, D0; self.tau = 0; self.ost = None; self.pompa_prev = False
    def tick(self, t, Tm, pompa, dosypano=False):
        if pompa:
            if not self.pompa_prev and self.ost is not None and self.tau >= OKRES_P - 3:
                skok = Tm - self.ost                       # ile "odzyskał" czujnik
                self.D = max(0.0, (1 - self.ucz) * self.D + self.ucz * skok / (1 - math.exp(-self.tau / self.tau_e)))
            self.tau = 0; Tk = Tm
        else:
            self.tau += 1
            Tk = Tm + self.D * (1 - math.exp(-max(0, self.tau - 1) / self.tau_e))
        self.ost = Tm; self.pompa_prev = pompa
        super().tick(t, Tk, 0.0, dosypano)

class ZdPerCykl(Zdarzeniowy):
    """Tylko odczyty przy pompie ON; nachylenie z 3 ostatnich impulsów; przewidywanie liczone co minutę
    od ostatniej świeżej próbki (T_on + v·(czas_od_próbki + lead))."""
    def __init__(self, n_prob=3, **kw): super().__init__(**kw); self.n = n_prob; self.prob = []; self.t_prob = -1
    def tick(self, t, Tm, pompa, dosypano=False):
        if pompa and (t - self.t_prob) > 2:
            T = self.pomiar(t, Tm); self.prob.append((t, T)); self.t_prob = t
            if len(self.prob) > self.n: self.prob.pop(0)
            if len(self.prob) >= 2:
                x = np.array([a for a, _ in self.prob], float); y = np.array([b for _, b in self.prob])
                self.v = float(np.polyfit(x, y, 1)[0]) * 60.0
        if not self.prob: return
        Tlast = self.prob[-1][1]
        e = Tlast + self.v * (t - self.t_prob + self.lead) / 60.0 - self.zad
        kK, kS = self.kroki(e)
        if e > self.hist and t - self.t_ost >= self.oz:
            if self.zamknij(kK, kS): self.t_ost = t
        elif e < -self.hist and t - self.t_ost >= self.oo:
            if self.otworz(kK, kS): self.t_ost = t

class BazaP(Baza):
    def tick(self, t, Tm, pompa, dosypano=False): super().tick(t, Tm, 0.0, dosypano)
class PredykcjaP(Predykcja):
    def tick(self, t, Tm, pompa, dosypano=False): super().tick(t, Tm, 0.0, dosypano)
class ZdNaiwny(Zdarzeniowy):
    def tick(self, t, Tm, pompa, dosypano=False): super().tick(t, Tm, 0.0, dosypano)

ZW = dict(B, lead=30, odstep_z=10, odstep_o=10, okno=20, alpha=0.3)
K3 = dict(B)   # hist 1, skokK 33, skokS 10, odchyl 3, mnoznik 2, okres 21

WARIANTY = [
    ("P0 baza 3.58.29 (co cykl pompy)",            BazaP,      dict(K3)),
    ("P1 predykcja 30 co cykl pompy",              PredykcjaP, dict(K3, lead=30)),
    ("P2 zdarzeniowy NAIWNY (surowy odczyt)",      ZdNaiwny,   dict(ZW)),
    ("P3 zdarzeniowy – odczyt zatrzaśnięty",       ZdZatrzask, dict(ZW)),
    ("P4 zdarzeniowy + korekta artefaktu (tau 8)", ZdKorekta,  dict(ZW, tau_est=8.0)),
    ("P5a korekta ze złym kształtem (tau 5)",      ZdKorekta,  dict(ZW, tau_est=5.0)),
    ("P5b korekta ze złym kształtem (tau 12)",     ZdKorekta,  dict(ZW, tau_est=12.0)),
    ("P7 zdarzeniowy per-cykl (3 impulsy)",        ZdPerCykl,  dict(ZW, n_prob=3)),
    ("P7b zdarzeniowy per-cykl (4 impulsy)",       ZdPerCykl,  dict(ZW, n_prob=4)),
    ("P7c per-cykl, odstęp 21",                    ZdPerCykl,  dict(ZW, n_prob=3, odstep_z=21, odstep_o=21)),
]

# przypadki: (nazwa, model, T0, k0, parametry uruchom4)
PRZYPADKI = [
    ("czujnik idealny, impuls 1,5 K",        {}, 50.0, 180, dict(dp=1.5, Dmax=0.0)),
    ("artefakt 2 K, impuls 1,5 K",           {}, 50.0, 180, dict(dp=1.5, Dmax=2.0)),
    ("artefakt 3,5 K, impuls 1,5 K",         {}, 50.0, 180, dict(dp=1.5, Dmax=3.5)),
    ("artefakt 5 K, impuls 1,5 K",           {}, 50.0, 180, dict(dp=1.5, Dmax=5.0)),
    ("artefakt 3,5 K, impuls 2,5 K",         {}, 50.0, 180, dict(dp=2.5, Dmax=3.5)),
    ("artefakt 3,5 K, tau_d 4 (szybko)",     {}, 50.0, 180, dict(dp=1.5, Dmax=3.5, tau_d=4.0)),
    ("artefakt 3,5 K, tau_d 15 (wolno)",     {}, 50.0, 180, dict(dp=1.5, Dmax=3.5, tau_d=15.0)),
    ("artefakt 3,5 K, zmienność ±60 %",      {}, 50.0, 180, dict(dp=1.5, Dmax=3.5, Dzm=0.6)),
    ("artefakt 3,5 K + moc +80 %",           dict(a=19.6), 50.0, 180, dict(dp=1.5, Dmax=3.5)),
    ("artefakt 3,5 K + ogień wolny (tau 30)", dict(tau=30.0), 50.0, 180, dict(dp=1.5, Dmax=3.5)),
    ("artefakt 3,5 K + start 62 °C",         {}, 62.0, 0, dict(dp=1.5, Dmax=3.5)),
    ("artefakt 3,5 K + szum 1 K",            {}, 50.0, 180, dict(dp=1.5, Dmax=3.5, szum=1.0)),
]

def ocen(kl, cfg, model, T0, k0, nadp, seeds=range(6)):
    rms, pas, mx, mn, ru = [], [], [], [], []
    for sc in e2.SCEN:
        par = dict(sc); par.update(nadp)
        for sd in seeds:
            r = uruchom4(kl(k=k0, **cfg), seed=sd, T0=T0, model=model or None, **par)
            rms.append(r['rms']); pas.append(r['w_pasmie']); mx.append(r['tmax']); mn.append(r['tmin']); ru.append(r['ruchy'])
    return dict(rms=float(np.mean(rms)), pas=float(np.mean(pas)), max=float(np.max(mx)), min=float(np.min(mn)), ruchy=float(np.mean(ru)))

def _job(a):
    (nazwa, kl, cfg), (pn, model, T0, k0, nadp) = a
    return (nazwa, pn, ocen(kl, cfg, model, T0, k0, nadp))

if __name__ == '__main__':
    t0 = time.time()
    zad = list(itertools.product(WARIANTY, PRZYPADKI))
    print("Eksploracja 4 – pompa 1/20 jako impuls + artefakt czujnika `ogrz`: %d wariantów × %d przypadków × 12 dób = %d symulacji"
          % (len(WARIANTY), len(PRZYPADKI), 12 * len(zad)))
    with Pool() as pool: w = pool.map(_job, zad, chunksize=2)
    wyn = {}
    for nazwa, pn, r in w: wyn.setdefault(nazwa, {})[pn] = r
    nazwy = [n for n, _, _ in WARIANTY]
    print("\nTABELA RMS (średnia z 2 scenariuszy × 6 dób; 12 h, pierwsze 2 h pominięte)")
    print("%-40s" % "przypadek" + "".join("  P%-4s" % n.split()[0][1:] for n in nazwy))
    for pn, *_ in PRZYPADKI:
        print("%-40s" % pn + "".join("  %5.2f" % wyn[n][pn]['rms'] for n in nazwy))
    print("%-40s" % "ŚREDNIA" + "".join("  %5.2f" % np.mean([wyn[n][pn]['rms'] for pn, *_ in PRZYPADKI]) for n in nazwy))
    print("%-40s" % "najgorsze max" + "".join("  %5.1f" % max(wyn[n][pn]['max'] for pn, *_ in PRZYPADKI) for n in nazwy))
    print("%-40s" % "najgorsze min" + "".join("  %5.1f" % min(wyn[n][pn]['min'] for pn, *_ in PRZYPADKI) for n in nazwy))
    print("%-40s" % "ruchy (śr.)" + "".join("  %5.0f" % np.mean([wyn[n][pn]['ruchy'] for pn, *_ in PRZYPADKI]) for n in nazwy))
    print("\nLEGENDA:")
    for n in nazwy: print("  " + n)
    print("\nRANKING (średnia RMS z %d przypadków):" % len(PRZYPADKI))
    rk = sorted(nazwy, key=lambda n: np.mean([wyn[n][pn]['rms'] for pn, *_ in PRZYPADKI]))
    for i, n in enumerate(rk, 1):
        r = [wyn[n][pn] for pn, *_ in PRZYPADKI]
        print("%2d  %5.2f  max %5.1f  min %5.1f  ruchy %3.0f  %s" % (i, np.mean([x['rms'] for x in r]), max(x['max'] for x in r), min(x['min'] for x in r), np.mean([x['ruchy'] for x in r]), n))
    print("\nrazem %.0f s" % (time.time() - t0))
