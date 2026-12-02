#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Eksploracja pomysłów na regulator serw (01.12) – "otwarta głowa": kilkanaście rodzin pomysłów, każda z własną
siatką nastaw, tysiące symulacji. Baza: semantyka 3.58.29 z nastawami K3 (kMax 36, kMin 45, 33 %/10 %, hist 1,
odchył 3, ×2). Każdy pomysł jest tak pomyślany, żeby dało się go wpisać w servo() centrali (decyzja przy postoju
pompy co ~21 min, dostępne: temperatura, poprzednia temperatura, pozycje serw).

Rodziny:
  P  predykcja      – decyzja na T + nachylenie·lead (10…45 min), opcjonalnie filtr EMA pomiaru
  B  blokada trendu – nie zamykaj gdy już spada szybciej niż x K/h, nie otwieraj gdy już rośnie
  H  asymetryczna histereza – inny próg zamykania (góra) i otwierania (dół)
  A  asymetryczne kroki – inny krok przy zamykaniu i otwieraniu (klapa i syberek)
  R  krok proporcjonalny – krok [°] = Kp·|odchyłka| (zamiast stały krok ×mnożnik)
  K  kolejność serw – syberek pierwszy / oba naraz (zamiast klapa→syberek)
  M  minimalne uchylenie klapy w AUTO (klapa nie schodzi do 0, resztę robi syberek)
  D  debounce – działaj dopiero gdy odchyłka utrzymuje się 2 decyzje (poza odchyłem działaj od razu)
  T  timer – decyzja co 7/10/14 min zamiast przy postoju pompy (wymaga timera w firmware)
  E  powrót do równowagi – pamiętaj pozycję klapy, przy której temperatura stała; po przejściu przez zadaną wróć do niej
  X  kombinacje najlepszych cech z rodzin powyżej
  PI referencja (wariant D z symulator.py) – górna granica, co da dopiero 3.58.30

Etap 1: każda rodzina – siatka/losowanie nastaw, ocena nominalna (2 scenariusze × 6 ziaren = 12 dób).
Etap 2: top-3 każdej rodziny + baza + PI → 12 przypadków odporności (różne moce, tau, przeciek, start, szum).
Uruchomienie: python3 eksploracja.py [--szybko]
"""
import sys, time, itertools, random
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
import strojenie as st
from symulator import uruchom, RegulatorPI

def pnk(proc, lo, hi): return lo + (hi - lo) * proc // 100

class Reg:
    """Regulator dwustanowy 3.58.29 + opcjonalne cechy (wszystkie domyślnie wyłączone = czyste 3.58.29)."""
    def __init__(self, zad=55, hist=1, skokK=33, skokS=10, odchyl=3, mnoznik=2, k_max=36, s_min=45, k=180, s=90,
                 lead=0, alpha=1.0, trend=None, hist_g=None, hist_d=None, skokK_o=None, skokS_o=None,
                 kp=None, kolejnosc='klapa', k_min=0, debounce=1, rownowaga=False):
        self.zad, self.odchyl, self.mn, self.k_max, self.s_min = zad, odchyl, mnoznik, k_max, s_min
        self.hg = hist if hist_g is None else hist_g
        self.hd = hist if hist_d is None else hist_d
        self.kK = max(1, pnk(skokK, 0, k_max)); self.kS = max(1, pnk(skokS, 0, 90 - s_min))
        self.kKo = max(1, pnk(skokK if skokK_o is None else skokK_o, 0, k_max))
        self.kSo = max(1, pnk(skokS if skokS_o is None else skokS_o, 0, 90 - s_min))
        self.lead, self.alpha, self.trend, self.kp = lead, alpha, trend, kp
        self.kol, self.k_min, self.deb, self.rown = kolejnosc, k_min, debounce, rownowaga
        self.k, self.s, self.ruchy = k, s, 0
        self.Tf = None; self.Tprev = None; self.licznik = 0; self.znak = 0
        self.k_eq = None; self.e_prev = None

    # --- ruchy elementarne (semantyka 3.58.29: klapa>k_max liczy od k_max, syberek<s_min od s_min)
    def _zamknij(self, kK, kS):
        if self.kol == 'syberek':
            if self.s > self.s_min: self.s = max(self.s - kS, self.s_min); return True
            if self.k > self.k_min: self.k = max(min(self.k, self.k_max) - kK, self.k_min); return True
            return False
        if self.kol == 'razem':
            r = False
            if self.k > self.k_min: self.k = max(min(self.k, self.k_max) - kK, self.k_min); r = True
            if self.s > self.s_min: self.s = max(self.s - kS, self.s_min); r = True
            return r
        if self.k > self.k_min: self.k = max(min(self.k, self.k_max) - kK, self.k_min); return True
        if self.s > self.s_min: self.s = max(self.s - kS, self.s_min); return True
        return False
    def _otworz(self, kK, kS):
        if self.kol == 'syberek':
            if self.k < self.k_max: self.k = min(self.k + kK, self.k_max); return True
            if self.s < 90: self.s = min(max(self.s, self.s_min) + kS, 90); return True
            return False
        if self.kol == 'razem':
            r = False
            if self.s < 90: self.s = min(max(self.s, self.s_min) + kS, 90); r = True
            if self.k < self.k_max: self.k = min(self.k + kK, self.k_max); r = True
            return r
        if self.s < 90: self.s = min(max(self.s, self.s_min) + kS, 90); return True
        if self.k < self.k_max: self.k = min(self.k + kK, self.k_max); return True
        return False

    def decyzja(self, T, dt_min):
        # filtr i nachylenie
        self.Tf = T if self.Tf is None else self.alpha * T + (1 - self.alpha) * self.Tf
        Tm = self.Tf
        nach_h = 0.0 if self.Tprev is None else (Tm - self.Tprev) * 60.0 / dt_min   # K/h
        self.Tprev = Tm
        Te = Tm + nach_h * self.lead / 60.0 if self.lead else Tm
        e = Te - self.zad
        # równowaga: ucz się pozycji klapy, przy której temperatura stoi w paśmie
        if self.rown:
            if abs(e) <= self.hg and abs(nach_h) < 1.0 and self.s >= 90:
                self.k_eq = self.k if self.k_eq is None else 0.7 * self.k_eq + 0.3 * self.k
            if self.e_prev is not None and self.k_eq is not None and self.s >= 90 and \
               ((self.e_prev > self.hg and e < 0) or (self.e_prev < -self.hd and e > 0)):
                nk = int(round(self.k_eq))
                if nk != self.k: self.k = nk; self.ruchy += 1
                self.e_prev = e; return
        self.e_prev = e
        # kroki
        if self.kp is not None:
            kK = int(max(1, min(self.k_max, round(self.kp * abs(e)))))
            kS = int(max(1, min(90 - self.s_min, round(self.kp * abs(e) * (90 - self.s_min) / self.k_max))))
            kKo, kSo = kK, kS
        else:
            kK, kS, kKo, kSo = self.kK, self.kS, self.kKo, self.kSo
            if abs(e) > self.odchyl:
                kK = min(kK * self.mn, self.k_max); kS = min(kS * self.mn, 90 - self.s_min)
                kKo = min(kKo * self.mn, self.k_max); kSo = min(kSo * self.mn, 90 - self.s_min)
        # debounce
        znak = 1 if e > self.hg else (-1 if e < -self.hd else 0)
        if znak == self.znak: self.licznik += 1
        else: self.licznik = 1; self.znak = znak
        if znak != 0 and self.deb > 1 and self.licznik < self.deb and abs(e) <= self.odchyl: return
        # działanie
        if znak > 0:
            if self.trend is not None and nach_h < -self.trend: return
            if self._zamknij(kK, kS): self.ruchy += 1
        elif znak < 0:
            if self.trend is not None and nach_h > self.trend: return
            if self._otworz(kKo, kSo): self.ruchy += 1

def nowy_pi(k=180, **kw):
    return RegulatorPI(k=27, **kw)   # PI startuje z 27° (wynik strojenia D); start z 180 nie ma dla niego sensu

# ---------------------------------------------------------------- ocena
SCEN = st.SCENARIUSZE
TESTY = [("nominalnie", {}, 50.0, 180, None),
         ("klapa nasyca się przy 35°", dict(k_sat=35.0), 50.0, 180, None),
         ("klapa nasyca się przy 60°", dict(k_sat=60.0), 50.0, 180, None),
         ("moc +40 %", dict(a=15.3), 50.0, 180, None),
         ("moc +80 %", dict(a=19.6), 50.0, 180, None),
         ("moc −40 %", dict(a=6.5), 50.0, 180, None),
         ("ogień wolniejszy (tau 30)", dict(tau=30.0), 50.0, 180, None),
         ("przeciek klapy 0,60", dict(leak=0.60), 50.0, 180, None),
         ("start przegrzany 62 °C", {}, 62.0, 180, None),
         ("start zimny 45 °C, klapa 0", {}, 45.0, 0, None),
         ("czujnik szumi 1,0 K", {}, 50.0, 180, dict(szum=1.0)),
         ("zakłócenia ±45 %", {}, 50.0, 180, dict(zakl=0.45))]

def ocen(cfg, okres=21, seeds=range(6), model=None, T0=50.0, k0=180, scen_nadp=None, pi=False):
    rms, pas, mx, mn, ru = [], [], [], [], []
    for sc in SCEN:
        sc = dict(sc, **(scen_nadp or {}))
        for sd in seeds:
            reg = nowy_pi(**cfg) if pi else Reg(k=k0, **cfg)
            r = uruchom(reg, okres_decyzji=okres, seed=sd, skok_paliwa=st.SKOK, T0=T0, model=model, **sc)
            rms.append(r['rms']); pas.append(r['w_pasmie']); mx.append(r['tmax']); mn.append(r['tmin']); ru.append(r['ruchy'])
    return dict(rms=float(np.mean(rms)), pas=float(np.mean(pas)), max=float(np.max(mx)), min=float(np.min(mn)), ruchy=float(np.mean(ru)))

def _job(a):
    rodz, cfg, okres, pi = a
    return (rodz, cfg, okres, pi, ocen(cfg, okres=okres, pi=pi))

def _job_odp(a):
    nazwa, cfg, okres, pi, (tn, model, T0, k0, sn) = a
    return (nazwa, tn, ocen(cfg, okres=okres, model=model or None, T0=T0, k0=k0, scen_nadp=sn, pi=pi))

# ---------------------------------------------------------------- rodziny
BAZA = dict(hist=1, skokK=33, skokS=10, odchyl=3, mnoznik=2)

def rodziny(szybko):
    R = {}
    hs = [0, 1, 2]; od = [3, 4]
    R['0 baza 3.58.29 K3'] = [(dict(BAZA, hist=h), 21) for h in [1, 0, 2]]   # pierwsza = K3; hist 0 i 2 dla porównania
    R['P predykcja'] = [(dict(BAZA, hist=h, odchyl=o, lead=l, alpha=a), 21)
                        for h in hs for o in od for l in [5, 10, 15, 20, 30, 45] for a in [1.0, 0.6, 0.4]]
    R['B blokada trendu'] = [(dict(BAZA, hist=h, trend=x), 21) for h in hs for x in [0.0, 0.5, 1.0, 2.0, 3.0]]
    R['H asym. histereza'] = [(dict(BAZA, hist_g=g, hist_d=d), 21) for g in [0, 1, 2, 3] for d in [0, 1, 2, 3] if g != d]
    R['A asym. kroki'] = [(dict(BAZA, skokK=kz, skokK_o=ko, skokS=sz, skokS_o=so), 21)
                          for kz in [20, 33, 50] for ko in [10, 20, 33, 50] for sz in [10, 20] for so in [5, 10, 20] if (kz, sz) != (ko, so)]
    R['R krok proporcjonalny'] = [(dict(BAZA, hist=h, kp=kp), 21) for h in hs for kp in [2, 3, 4, 6, 8, 12, 16, 24]]
    R['K kolejność serw'] = [(dict(BAZA, hist=h, kolejnosc=kl, skokS=ss), 21) for h in hs for kl in ['syberek', 'razem'] for ss in [10, 20, 33]]
    R['M min. uchylenie klapy'] = [(dict(BAZA, hist=h, k_min=km, skokS=ss), 21) for h in hs for km in [3, 6, 9, 12] for ss in [10, 20, 33]]
    R['D debounce'] = [(dict(BAZA, hist=h, odchyl=o, debounce=2), 21) for h in hs for o in [2, 3, 4, 6]]
    R['T timer'] = [(dict(BAZA, hist=h, skokK=sk, skokS=ss, odchyl=o), okr)
                    for okr in [5, 7, 10, 14] for h in hs for sk in [5, 10, 15, 20, 33] for ss in [5, 10] for o in od]
    R['E powrót do równowagi'] = [(dict(BAZA, hist=h, rownowaga=True, skokK=sk), 21) for h in hs for sk in [20, 33, 50]]
    R['PI referencja (3.58.30)'] = [(dict(Kp=kp, Ki=ki, lead_min=l), 21) for kp in [0.03, 0.04, 0.06] for ki in [0.015, 0.025, 0.04] for l in [20, 30]]
    # wspólna siatka cech, które w pojedynkę wyglądały obiecująco (hist 0, timer, trend, predykcja, krok prop.)
    R['S siatka wspólna'] = [(dict(BAZA, hist=h, skokK=sk, skokS=ss, trend=tr, lead=l, kp=kp), okr)
                             for h in [0, 1] for okr in [7, 10, 14, 21] for tr in [None, 0.0, 1.0] for l in [0, 10, 20]
                             for kp in [None, 6, 8, 12] for sk in [10, 20, 33] for ss in [5, 10]]
    # predykcja strojona osobno (bez timera – do wpisania w servo() od ręki): hist × lead × kroki × odchył × mnożnik
    R['Z predykcja strojona (21 min)'] = [(dict(hist=h, lead=l, skokK=sk, skokS=ss, odchyl=o, mnoznik=m), 21)
                                          for h in [0, 1, 2] for l in [15, 20, 30, 45, 60] for sk in [20, 33, 50]
                                          for ss in [5, 10, 20] for o in [2, 3, 4] for m in [1, 2]]
    if szybko:
        for n in R: R[n] = R[n][::4] or R[n]
    return R

def kombinacje(top):
    """Etap X: złóż po 1 najlepszej konfiguracji z rodzin P, H, A, B, D, T w pary i trójki."""
    cechy = {}
    for rodz, cfg, okres, _ in top:
        lit = rodz[0]
        if lit in 'PHABDRT' and lit not in cechy: cechy[lit] = (cfg, okres)
    out = []
    for n in (2, 3):
        for grupa in itertools.combinations(sorted(cechy), n):
            cfg = dict(BAZA); okres = 21
            for lit in grupa:
                c, o = cechy[lit]
                for kl, v in c.items():
                    if kl in ('skokK', 'skokS', 'hist', 'odchyl') and lit != 'T' and lit != 'A': continue
                    cfg[kl] = v
                if lit == 'T': okres = o
            out.append(("X " + "+".join(grupa), cfg, okres))
    return out

def opis(cfg, okres):
    cz = []
    for kl, v in cfg.items():
        if kl in BAZA and BAZA[kl] == v: continue
        if kl == 'trend':
            if v is not None: cz.append("trend=%g" % v)
            continue
        if v in (None, False, 0, 1.0, 'klapa') and kl not in ('hist', 'hist_g', 'hist_d'): continue
        cz.append("%s=%s" % (kl, v))
    if okres != 21: cz.append("co %d min" % okres)
    return ", ".join(cz) or "(K3)"

def main():
    szybko = '--szybko' in sys.argv
    t0 = time.time()
    R = rodziny(szybko)
    zad = [(rodz, cfg, okres, rodz.startswith('PI')) for rodz, lst in R.items() for cfg, okres in lst]
    print("ETAP 1 – %d konfiguracji × 12 dób = %d symulacji" % (len(zad), 12 * len(zad)))
    with Pool() as pool: w1 = pool.map(_job, zad)
    print("(%.0f s)" % (time.time() - t0))
    top = [('0 baza 3.58.29 K3', dict(BAZA), 21, False)]       # K3 zawsze w finale
    def klucz(cfg):
        c = dict(cfg)
        if c.get('kp') is not None: c.pop('skokK', None); c.pop('skokS', None)   # przy kp kroki stałe nie grają
        return tuple(sorted(c.items()))
    for rodz in R:
        ws = sorted([w for w in w1 if w[0] == rodz], key=lambda w: w[4]['rms'])
        widz = set(); ws2 = []
        for w in ws:
            k = klucz(w[1])
            if k in widz: continue
            widz.add(k); ws2.append(w)
        ws = ws2
        print("\n== %s (%d konfiguracji)" % (rodz, len(ws)))
        print("   %-70s %5s %6s %5s %5s %5s" % ("nastawy (poza K3)", "RMS", "w±2K%", "min", "max", "ruchy"))
        for w in ws[:4]:
            r = w[4]; print("   %-70s %5.2f %6.0f %5.1f %5.1f %5.0f" % (opis(w[1], w[2]), r['rms'], r['pas'], r['min'], r['max'], r['ruchy']))
        if len(ws) > 4:
            r = ws[-1][4]; print("   %-70s %5.2f %6.0f %5.1f %5.1f %5.0f" % ("najgorsza: " + opis(ws[-1][1], ws[-1][2])[:58], r['rms'], r['pas'], r['min'], r['max'], r['ruchy']))
        top += [(rodz, w[1], w[2], w[3]) for w in ws[:(0 if rodz.startswith('0') else (4 if rodz[0] in 'SZ' else 2))]]
    # ---- kombinacje
    komb = kombinacje(top)
    zad2 = [(n, c, o, False) for n, c, o in komb]
    with Pool() as pool: w2 = pool.map(_job, zad2)
    w2.sort(key=lambda w: w[4]['rms'])
    print("\n== X kombinacje (%d)" % len(w2))
    for w in w2[:8]:
        r = w[4]; print("   %-70s %5.2f %6.0f %5.1f %5.1f %5.0f" % ((w[0] + ": " + opis(w[1], w[2]))[:70], r['rms'], r['pas'], r['min'], r['max'], r['ruchy']))
    top += [(w[0], w[1], w[2], False) for w in w2[:3]]
    # ---- etap 2: odporność
    fin = [("%s | %s" % (rodz, opis(cfg, okres)), cfg, okres, pi) for rodz, cfg, okres, pi in top]
    zad3 = [(n, c, o, pi, t) for n, c, o, pi in fin for t in TESTY]
    print("\nETAP 2 – odporność: %d finalistów × 12 przypadków × 12 dób = %d symulacji" % (len(fin), 144 * len(fin)))
    with Pool() as pool: w3 = pool.map(_job_odp, zad3)
    wyn = {}
    for n, tn, r in w3: wyn.setdefault(n, {})[tn] = r
    rank = []
    for n, d in wyn.items():
        rmsy = [d[t[0]]['rms'] for t in TESTY]; maxy = [d[t[0]]['max'] for t in TESTY]; pasy = [d[t[0]]['pas'] for t in TESTY]
        miny = [d[t[0]]['min'] for t in TESTY]; ruchy = [d[t[0]]['ruchy'] for t in TESTY]
        rank.append((float(np.mean(rmsy)), float(np.max(maxy)), float(np.min(miny)), float(np.mean(pasy)), float(np.mean(ruchy)), n, rmsy))
    rank.sort()
    print("\nRANKING ODPORNOŚCI (średnia z 12 przypadków; max/min = najgorsze)")
    print("%-5s %-6s %-5s %-5s %-6s %-5s  %s" % ("lp", "RMS", "max", "min", "w±2K%", "ruchy", "wariant"))
    for i, (rms, mx, mn, pas, ru, n, _) in enumerate(rank):
        print("%-5d %-6.2f %-5.1f %-5.1f %-6.0f %-5.0f  %s" % (i + 1, rms, mx, mn, pas, ru, n))
    print("\nSZCZEGÓŁY (RMS w każdym przypadku) – 8 najlepszych + baza")
    nazwy = [r[5] for r in rank[:8]] + [r[5] for r in rank if r[5].startswith('0 baza') and r[5] not in [x[5] for x in rank[:8]]]
    print("%-28s" % "przypadek" + "".join(" #%-5d" % (i + 1) for i in range(len(nazwy))))
    for t in TESTY:
        print("%-28s" % t[0][:28] + "".join(" %6.2f" % wyn[n][t[0]]['rms'] for n in nazwy))
    print("%-28s" % "najgorsze max" + "".join(" %6.1f" % max(wyn[n][t[0]]['max'] for t in TESTY) for n in nazwy))
    for i, n in enumerate(nazwy): print("  #%d %s" % (i + 1, n))
    print("\nPEŁNE NASTAWY FINALISTÓW (wszystko, co różni się od czystego 3.58.29 z K3):")
    for n, cfg, okres, pi in fin:
        print("  %s\n      %s%s" % (n, cfg, ("  (decyzja co %d min)" % okres) if okres != 21 else ""))
    print("\nrazem %.0f s" % (time.time() - t0))

if __name__ == '__main__':
    main()
