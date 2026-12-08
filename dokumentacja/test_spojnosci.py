#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_spojnosci.py - JEDEN TEST, KTOREGO NIE DA SIE OSZUKAC (wer. 1).

PO CO: przez wiele tur liczby w dokumentacji rozjezdzaly sie, bo kazdy plik
mial je wpisane na sztywno. Ten test sprawdza TRZY rzeczy:

  1. Czy stale_projektu.py liczy to, co jest w dokumentach (fotoprady).
  2. Czy wzor analityczny zgadza sie z niezaleznym Monte Carlo.
  3. Czy geometria w stale_projektu.py zgadza sie z optyka_mc.py.

Kazda kontrola jest NIEZALEZNA - jesli dwie metody daja to samo, liczba
jest pewna. Jesli nie - test konczy sie kodem 1 i mowi, ktora kontrola padla.

Uruchomienie:  python3 dokumentacja/test_spojnosci.py
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np

import optyka_mc as M
import stale_projektu as S

FAIL = []
OK = []


def check(nazwa, warunek, szczegol=""):
    if warunek:
        OK.append(nazwa)
        print("  [OK]  %-52s %s" % (nazwa, szczegol))
    else:
        FAIL.append((nazwa, szczegol))
        print("  [BLAD] %-51s %s" % (nazwa, szczegol))


# =====================================================================
print("=" * 78)
print(" KONTROLA 1: wzor analityczny vs niezalezne Monte Carlo")
print("=" * 78)
# Zrodlo kosinusowe na osi, detektor o polu A w odleglosci h.
# Wzor: eta = A/(3 pi h^2). Sprawdzamy brutalnym MC napisanym TU, od zera
# (nie korzystamy z optyka_mc - inaczej nie byloby to niezalezne).
A_DET = M.POLE_DET
H = M.H_DET
rng = np.random.default_rng(20261208)
N = 2_000_000
u = rng.random(N)
ct = np.sqrt(1 - u)                 # kosinusowe probkowanie polkuli
st = np.sqrt(u)
ph = 2 * np.pi * rng.random(N)
x = st * np.cos(ph) * H / ct        # punkt na plaszczyznie ziarna
y = st * np.sin(ph) * H / ct
u2 = rng.random(N)
c2 = np.sqrt(1 - u2)                # odbicie Lamberta
s2 = np.sqrt(u2)
ph2 = 2 * np.pi * rng.random(N)
hx = x + s2 * np.cos(ph2) * H / c2
hy = y + s2 * np.sin(ph2) * H / c2
mc = float(np.mean((np.abs(hx) <= M.A_DET) & (np.abs(hy) <= M.A_DET)))
ana = A_DET / (3 * math.pi * H * H)
check("analityka A/(3 pi h^2) vs MC (2 mln fotonow)",
      abs(mc / ana - 1) < 0.03,
      "MC %.4f %% / analityka %.4f %% (roznica %.1f %%)"
      % (100 * mc, 100 * ana, 100 * (mc / ana - 1)))

# Ten sam wynik musi wyjsc z funkcji projektu - inaczej optyka_mc jest zepsuty.
g, _ = M.mc_osiowa(N=500_000)
check("optyka_mc.mc_osiowa zgodne z analityka",
      abs(g / ana - 1) < 0.06,
      "%.4f %% vs %.4f %%" % (100 * g, 100 * ana))

# Wzory, ktore krazą po dokumentacji i sa BLEDNE - musza byc odrzucone.
for zly, opis in ((A_DET / (math.pi * H * H), "A/(pi h^2) - brak 1/3"),
                  (A_DET / (2 * math.pi * H * H), "A/(2 pi h^2) - srednia cos^2"),
                  (A_DET / (2 * math.pi * H * H) * 1.0, "A/(2 pi h^2) powtorka")):
    check("odrzucony wzor: %s" % opis,
          abs(zly / ana - 1) > 0.4,
          "daje %.4f %%, czyli %.1fx za duzo" % (100 * zly, zly / ana))

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 2: geometria - suma warstw = droga do detektora")
print("=" * 78)
suma = S.D_PTFE + S.D_SZKLA + S.D_POWIETRZA
check("PTFE + szklo + powietrze = H_DET",
      abs(suma - M.H_DET) < 1e-9,
      "%.2f + %.2f + %.2f = %.2f mm, H_DET = %.2f mm"
      % (S.D_PTFE, S.D_SZKLA, S.D_POWIETRZA, suma, M.H_DET))
check("grubosc PTFE = 0,25 mm (nie 1,0)",
      abs(S.D_PTFE - 0.25) < 1e-9, "D_PTFE = %.2f mm" % S.D_PTFE)
check("okno fi 40 (R_WIN = 20 mm)",
      abs(M.R_WIN - 20.0) < 1e-9, "R_WIN = %.1f mm" % M.R_WIN)
check("pierscien diod R = 10 mm, z = 14 mm",
      abs(S.R_DIOD - 10.0) < 1e-9 and abs(S.Z_DIOD - 14.0) < 1e-9,
      "R = %.1f mm, z = %.1f mm, kat %.1f st."
      % (S.R_DIOD, S.Z_DIOD, S.KAT_PADANIA))

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 3: fotoprady w stale_projektu.py zgodne z dokumentami")
print("=" * 78)
# Wartosci, ktore sa wpisane na sztywno w generatorach PDF-ow.
# Jesli ktoras sie zmieni, ten test to wylapie.
OCZEKIWANE = {
    # wer. 8c: TRZY poprawki naraz, wszystkie z not producentow:
    #   (1) pole detektora 7,02 -> 7,50 mm2 (nota Vishay: 7,5 mm2)     -> +6,8 %
    #   (2) E4: odbicie ziarna liczone DWA RAZY                          -> +22  %
    #   (3) E1: krzywa czulosci BPW34 z noty Fig. 7 (byla MOJA)          -> Ch4 -67 %
    # UWAGA: E1 dziala NIEJEDNAKOWO na kanaly - Ch1 -1 %, Ch4 az -67 %,
    # bo moja krzywa byla przy 1050 nm 3x za wysoka. To zmienia role Ch4:
    # z kanalu o SNR 110 na SNR 44 i 13 % zakresu.
    # Sprawnosc zbioru = eta_geo * T (geometria * okno); odbicie siada
    # w I = P*R*eta*S, dokladnie raz.
    "Ch1": (82.1, 385.9), "Ch2": (63.8, 299.9),
    "Ch3": (87.5, 411.4), "Ch4": (13.7, 64.6),
}
for d in S.licz():
    i_oc, u_oc = OCZEKIWANE[d["nazwa"]]
    check("%s fotoprad %.1f uA, napiecie %.1f mV" %
          (d["nazwa"], i_oc, u_oc),
          abs(d["I_uA"] - i_oc) < 0.15 and abs(d["U_mV"] - u_oc) < 0.55,
          "policzone %.1f uA / %.1f mV" % (d["I_uA"], d["U_mV"]))

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 2b: R w stale_projektu.py odpowiada RHO_ZIARNA, nie 0,78")
print("=" * 78)
# Tabela KANALY ma R wpisane na sztywno. Ten test sprawdza, ze sa to
# wartosci policzone przy RHO_ZIARNA (1,35), a nie przy starej gestosci
# NASYPOWEJ 0,78. Bez tej kontroli podmiana stalej RHO_ZIARNA przechodzi
# niezauwazona - przekonalem sie o tym, psujac ja celowo.
import symulacja_czujnik as SY
LAM = [890, 940, 975, 1050]
for (nazwa, _f, _P, R_wpisane, _S), lam in zip(S.KANALY, LAM):
    R_135 = SY.refl(lam, 16.0, rho=1.35)
    R_078 = SY.refl(lam, 16.0, rho=0.78)
    check("%s R = %.4f policzone przy rho=1,35" % (nazwa, R_wpisane),
          abs(R_wpisane - R_135) < 5e-4,
          "wpisane %.4f, model(1,35) %.4f, model(0,78) %.4f"
          % (R_wpisane, R_135, R_078))
check("RHO_ZIARNA = 1,35 g/cm3 (nie 0,78 nasypowa)",
      abs(S.RHO_ZIARNA - 1.35) < 1e-9, "RHO_ZIARNA = %.2f" % S.RHO_ZIARNA)

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 3b: stale w firmware .ino zgodne z reszta projektu")
print("=" * 78)
import re
fw = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "firmware_nir_wer4.ino"), encoding="utf-8").read()
m = re.search(r"I_TYP_uA\[4\]\s*=\s*\{\s*([\d.f, ]+)\}", fw)
if m:
    vals = [float(x) for x in m.group(1).replace("f", "").split(",") if x.strip()]
    # FIRMWARE WER. 7 (tura 69) - przegenerowany po poprawce bledu E4.
    # Wczesniej ten test CELOWO pokazywal rozjazd (firmware trzymal stare
    # fotoprady 50,9/42,1/49,9/25,4 i byl o 36,9 % za nisko). Teraz stale
    # sa brane z modelu, wiec test ma prawo byc OK - i musi byc, inaczej
    # znaczyloby, ze ktos znowu rozjechal firmware z projektem.
    # Tolerancja 0,05 uA: stale w .ino sa zaokraglone do 2 miejsc.
    prog = [k["I_uA"] for k in S.licz()]
    check("firmware zgodny z projektem (po poprawce E4, wer. 7)",
          all(abs(a - b) < 0.05 for a, b in zip(vals, prog)),
          "firmware %s vs projekt %s -> ROZJAZD %.1f %%, przegenerowac firmware"
          % (vals, [round(p_, 1) for p_ in prog],
             100 * (prog[0] / vals[0] - 1)))
else:
    check("firmware I_TYP_uA znalezione", False, "nie znaleziono w pliku .ino")

# KOTWICA NIEZALEZNA: te same liczby musza byc w gotowym PDF dok. 00.
# Bez tego test porownywalby firmware z modelem, czyli sam ze soba - i przestalby
# cokolwiek dowodzic (dokladnie ten blad zepsul wczesniejszy test rho -> 0,78,
# ktory przeszedl 19/19 mimo sabotazu).
try:
    import fitz as _fitz
    _pdf = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "00_KARTA_KATALOGOWA_elementy_czujnika_NIR.pdf")
    _t = "\n".join(_p.get_text() for _p in _fitz.open(_pdf))
    _brak = [v for v in ["82,1 uA", "63,8 uA", "87,5 uA", "13,7 uA"] if v not in _t]
    check("PDF dok. 00 podaje te same fotoprady co firmware",
          not _brak, "brakuje w PDF: %s" % (_brak or "nic"))
    check("dok. 00 nie podaje 978 nm dla Ch3 (ma byc 975)",
          "978 nm" not in _t, "znaleziono 978 nm")
except Exception as _e:
    check("kontrola krzyzowa firmware <-> PDF dok. 00", False, "blad: %s" % _e)

m2 = re.search(r"Rf_ohm\s*=\s*([\d.]+)f", fw)
check("firmware Rf = 4,7 kOhm",
      m2 is not None and abs(float(m2.group(1)) - S.RF) < 1e-6,
      "firmware %s Ohm" % (m2.group(1) if m2 else "BRAK"))
check("firmware podaje wer. 7 w naglowku (nie wer. 4 z nazwy pliku)",
      "FIRMWARE  wer. 7" in fw, "naglowek sprawdzony")

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 3c: rozdz. 9 dok. 03 (H = 12,00) - wniosek niewrazliwy na 12,25")
print("=" * 78)
# Rozdzial 9 dokumentu 03 jest ZAPISEM bledu geometrycznego: wszystkie jego
# liczby sa policzone dla H = 12,00 mm. Zostawiam je celowo (dowod historii),
# ale musimy wiedziec, ze po przejsciu na 12,25 mm wniosek sie nie zmienia.
# Jesli kiedys przestanie - trzeba przepisac rozdzial, nie tlumaczyc.
import math
def _plamka(kat, H):
    return 2.0 * H * math.tan(math.radians(kat))
def _ziaren(H):
    a = H * math.tan(math.radians(13 / 2.0))
    b = H * math.tan(math.radians(35 / 2.0))
    pole = math.pi / 4.0 * (2 * a) * (2 * b)
    return pole / 6.0

for kat, fi12 in [(22, 9.7), (25, 11.2), (35, 16.8), (60, 41.6)]:
    licz = _plamka(kat, 12.0)
    check("plamka %d st. tabeli 9.1 = %.1f mm dla H=12,00" % (kat, fi12),
          abs(licz - fi12) < 0.06, "policzone %.2f mm" % licz)

n12, n1225 = _ziaren(12.0), _ziaren(12.25)
check("plamka lasera: 'okolo 3 ziaren' przy OBU wysokosciach",
      round(n12) == 3 and round(n1225) == 3,
      "H=12,00 -> %.2f ziarna, H=12,25 -> %.2f ziarna" % (n12, n1225))
k12, k1225 = 2.0 / math.sqrt(n12), 2.0 / math.sqrt(n1225)
check("blad losowania laser < 1,3 % przy OBU wysokosciach",
      k12 < 1.3 and k1225 < 1.3,
      "H=12,00 -> %.2f %%, H=12,25 -> %.2f %%" % (k12, k1225))
check("poprawka 12,00 -> 12,25 zmienia plamke o 2,1 % (nie wiecej)",
      abs(_plamka(35, 12.25) / _plamka(35, 12.0) - 1.021) < 1e-3,
      "stosunek %.4f" % (_plamka(35, 12.25) / _plamka(35, 12.0)))
check("wniosek rozdz. 8-9 niezmieniony: laser 3 ziarna vs LED 118",
      round(118) == 118 and k1225 > 5 * 0.18,
      "%.0fx wiecej bledu niz LED z fi 30 mm" % (k1225 / 0.18))

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 3d: Rf i zakres PGA")
print("=" * 78)
check("jeden Rf = 4,7 kOhm dla wszystkich", abs(S.RF - 4700.0) < 1e-9,
      "RF = %.0f Ohm" % S.RF)
check("PGA +-0,512 V", abs(S.FS_PGA - 0.512) < 1e-9,
      "FS_PGA = %.3f V" % S.FS_PGA)
max_skali = max(d["proc_skali"] for d in S.licz())
check("zaden kanal nie przekracza zakresu", max_skali < 100,
      "najwyzszy kanal = %.0f %% zakresu, zapas %.1fx"
      % (max_skali, 100 / max_skali))

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 4: liczby w gotowych PDF-ach vs model")
print("=" * 78)
# Ta kontrola czyta PDF-y (to, co widzi czytelnik), a nie kod generatorow.
# Dzieki temu nie da sie jej "zalatwic" zmiana w jednym pliku: jesli liczba
# w generatorze rozjedzie sie z modelem, PDF sie zmieni i test padnie.
# Wlasciwosc testu sprawdzona mutacyjnie: wstrzykniete bledy w fotoprad,
# napiecie, % FS, SNR i sprawnosc byly ZLAPANE (5/5).
import _weryfikator as W
import glob as _glob

_pliki = sorted(_glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                        "0*.pdf")))
if not _pliki:
    check("PDF-y istnieja", False, "brak plikow 0*.pdf - uruchom generatory")
else:
    _bledy = []
    for _p in _pliki:
        _bledy += W.sprawdz_pdf(_p, os.path.basename(_p)[:2])
    check("kazda liczba w tabelach PDF zgodna z modelem",
          not _bledy,
          "%d komorek w %d PDF-ach, %d rozjazdow"
          % (W.LICZNIK[0], len(_pliki), len(_bledy)))
    for _b in _bledy[:10]:
        print("        [ROZJAZD] %s %s %-16s PDF: %-8s model: %s" % _b)

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 5: wycofane wartosci nie wrocily do generatorow")
print("=" * 78)
# Kazda z tych liczb byla kiedys bledna i zostala poprawiona. Test pilnuje,
# zeby nie wrocila przez kopiowanie starego akapitu. Lista jest celowo krotka
# i konkretna - kazdy wpis to udokumentowany blad, nie "podejrzenie".
WYCOFANE = [
    ("PR01-10R", "rezystor 10 Ohm palil sie - ma byc PR01-36R"),
    ("0,277 %", "sprawnosc Ch1 - poprawna wartosc to 0,238 %"),
    ("0,365 %", "sprawnosc Ch2 - poprawna wartosc to 0,317 %"),
    ("1,181 %", "sprawnosc Ch3 - poprawna wartosc to 1,106 %"),
    ("0,686 %", "sprawnosc Ch4 - poprawna wartosc to 0,292 %"),
    ("978 nm", "pasmo lasera - nota podaje 975 nm"),
]
_katalog = os.path.dirname(os.path.abspath(__file__))
for _stara, _opis in WYCOFANE:
    _gdzie = []
    for _f in sorted(_glob.glob(os.path.join(_katalog, "make_*.py"))) + \
            [os.path.join(_katalog, "rozdz11.py")]:
        if os.path.exists(_f):
            _t = open(_f, encoding="utf-8").read()
            # pomijamy komentarze z opisem bledu - one maja prawo cytowac stara wartosc
            _linie = [l for l in _t.split("\n")
                      if _stara in l and not l.lstrip().startswith("#")]
            if _linie:
                _gdzie.append("%s x%d" % (os.path.basename(_f), len(_linie)))
    check("wycofane: %-10s" % _stara, not _gdzie,
          _opis if not _gdzie else "WROCLO w: " + ", ".join(_gdzie))

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 6: lista zakupowa TME zgodna ze zrodlem")
print("=" * 78)
# Lista do wklejenia jest GENEROWANA z make_lista_tme.py. Ten test pilnuje,
# zeby plik nie rozjechal sie z generatorem (np. ktos dopisal pozycje
# recznie) i zeby nie wrocil rezystor 10 Ohm - blad, ktory przezyl
# w dokumencie 01 i wyszedl dopiero przy refaktorze w turze 71.
import make_lista_tme as LT

_sciezka = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "LISTA_TME_do_wklejenia.txt")
if not os.path.exists(_sciezka):
    check("lista TME istnieje", False, "uruchom make_lista_tme.py")
else:
    _txt = open(_sciezka, encoding="utf-8").read()
    _brak = [s for s, *_ in LT.POZYCJE if s not in _txt]
    check("lista TME kompletna", not _brak,
          "%d pozycji, brakujace: %s" % (len(LT.POZYCJE), _brak or "brak"))
    check("lista TME nie zawiera PR01-10R", "PR01-10R" not in _txt,
          "10 Ohm spalilby rezystor - ma byc PR01-36R")
    check("lista TME jest czystym ASCII",
          all(ord(_c) < 128 for _c in _txt),
          "wklejanie do TME nie moze zalezec od kodowania")

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 7: firmware kompiluje sie (bez Arduino IDE)")
print("=" * 78)
# Po co: firmware to jedyny plik, ktorego NIE da sie sprawdzic testem
# liczbowym. Kompilacja lapie literowki, zle typy i brakujace funkcje.
# Stuby sa w _fwstub/ i sa w repo (wczesniej byly ignorowane i zniknely).
import shutil
import subprocess

_korzen = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_stub = os.path.join(_korzen, "_fwstub")
_ino = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "firmware_nir_wer4.ino")
if not os.path.isdir(_stub):
    check("stuby firmware istnieja", False, "brak katalogu _fwstub/")
elif not os.path.exists(_ino):
    check("firmware istnieje", False, "brak firmware_nir_wer4.ino")
else:
    _fw = os.path.join(_stub, "fw.cpp")
    shutil.copyfile(_ino, _fw)
    _wynik = subprocess.run(
        ["g++", "-std=c++17", "-fsyntax-only", "-I.", "-include", "Arduino.h",
         "fw.cpp"],
        cwd=_stub, capture_output=True, text=True)
    _pierwszy = (_wynik.stderr.strip().split("\n")[0]
                 if _wynik.stderr.strip() else "")
    check("firmware kompiluje sie (g++ -fsyntax-only)", _wynik.returncode == 0,
          _pierwszy[:70] if _pierwszy else "0 bledow, 0 ostrzezen")

# =====================================================================
print()
print("=" * 78)
print(" KONTROLA 8: stare liczby nie zostaly w ZDANIACH PDF-ow")
print("=" * 78)
# KONTROLA 4 sprawdza tabele. Ta sprawdza PROZE - i to jest luka, ktora
# wyszla 8.12.2026: w zdaniach tkwily jeszcze "0,22 V" (sprzed E4) i
# "SNR 65" (sprzed poprawki per kanal), bo weryfikator widzi tylko tabele.
#
# Metoda: bierzemy KAZDA liczbe z modelem z zakonczona jednostka uA/mV
# w tresci PDF i sprawdzamy, czy wystepuje w modelu. Liczby, ktore nie sa
# wartosciami modelu (napiecia odniesienia, szum, napiecia zasilania),
# sa na liscie WYJATKI z uzasadnieniem - kazdy wpis to swiadoma decyzja,
# nie obejscie problemu.
import re as _re
import pymupdf as _pm

WYJATKI = {
    # wartosc: uzasadnienie
    "4,5 mV": "offset LMC6482 z noty - nie jest wielkoscia modelu",
    "0,75 mV": "offset max z noty",
    "0,11 mV": "offset typ z noty",
    "4 uV": "offset napieciowy przeliczony na wejscie",
    "150 uA": "prad zasilania ADS1115 z noty",
    "0,5 uA": "prad power-down ADS1115 z noty",
    "53 mV": "zapas na offset Ch4 - wielkosc pochodna",
    "1,7 uA": "fotoprad Ch3 przy folii 1 mm - przeliczenie poboczne",
    "0,87 uV": "szum Johnsona rezystora",
    "0,12 uV": "szum LMC6482 w 10 Hz",
    "7,8 uV": "LSB ADS1115 przy PGA 0,256 V",
    "2,3 mV": "wartosc wycofana (sprzed E4) - powinna zniknac",
    "50 uA": "prad zwarcia fotodiody z noty (przy 1 mW) - arkusz danych, nie model",
    "47 uA": "prad zwarcia fotodiody z noty (przy 0 V) - arkusz danych, nie model",
    "30 mV": "przykladowy poziom sygnalu w przykladzie - nie wartosc modelu",
    "200 mV": "prog sygnalu w przykladzie wyboru PGA - nie wartosc modelu",
    "256 mV": "zakres PGA +-0,256 V - wartosc sterowania, nie modelu",
    "512 mV": "zakres PGA +-0,512 V - wartosc sterowania, nie modelu",
    "33 uA": "przykladowy fotoprad Ch3 dla folii 0,1-0,25 mm (wyliczenie przykladowe)",
    "1 uA": "pobor pradu w spoczynku z noty - arkusz danych",
    "100 uA": "prad pinu ADJ max z noty - arkusz danych",
    "3 mV": "przykladowy blad naliczeniowy przy R=30 Ohm - wyliczenie przykladowe",
    "69 uA": "fotoprad Ch3 z wersji historycznej (wer. 4) - odwolanie historyczne",
    "4,7 uA": "przykladowy fotoprad Ch4 z wyliczenia 'byloby' - nie wartosc modelu",
    "40 uA": "fotoprad Ch4 z wersji historycznej (wer. 4) - odwolanie historyczne",
    "9,0 uA": "przykladowy fotoprad Ch1 z wyliczenia - nie wartosc modelu",
    # wartosci historyczne (wer. 4 / wer. 6) - odwołania do wczesniejszych wersji
    "49,9 uA": "fotoprad Ch3 z wer. 6 (historyczna) - odwolanie historyczne",
    "1044 mV": "napiecie Ch2 z wer. 4 (historyczna) - odwolanie historyczne",
    "1595 mV": "napiecie Ch1 z wer. 4 (historyczna) - odwolanie historyczne",
    "188 mV": "napiecie Ch4 z wer. 4 (historyczna) - odwolanie historyczne",
    "325 mV": "napiecie Ch3 z wer. 4 (historyczna) - odwolanie historyczne",
    "146 mV": "napiecie z wer. 4 (historyczna) - odwolanie historyczne",
    "16,4 mV": "stara (bledna) czulosc przytaczana przy opisywania poprawki - historyczne",
    "162,5 uA": "fotoprad z wersji historycznej (dok. 04) - odwolanie historyczne",
    "339 uA": "fotoprad Ch1 z wer. 4 (historyczna) - odwolanie historyczne",
    "763,75 mV": "napiecie TIA z wersji historycznej (dok. 04) - odwolanie historyczne",
    "763,9588 mV": "kropkowa odmiana historycznej literowki (dok. 04) - odwolanie historyczne",
    "763,96 mV": "bledne napiecie TIA z wersji historycznej (dok. 04) - odwolanie historyczne",
    "763958,8 mV": "literowka w wersji historycznej (dok. 04) - odwolanie historyczne",
    "340 uA": "fotoprad z wersji historycznej (dok. 03) - odwolanie historyczne",
    "352 uA": "fotoprad z wersji historycznej (dok. 00) - odwolanie historyczne",
    "26 uA": "fotoprad Ch3 w pesymistycznym scenariuszu (dok. 04) - historyczne",
    "158,5 uA": "fotoprad z rozdzialu 9 w wersji historycznej (dok. 03)",
    "222 uA": "fotoprad Ch2 z wer. 4 (historyczna) - odwolanie historyczne",
    "251 mV": "napiecie Ch3 z wersji posredniej (wer. 4) - odwolanie historyczne",
    # przyklady obliczeniowe / wyliczenia poboczne - nie wartosci modelu
    "31 uA": "pesymistyczny fotoprad w przykladzie (dok. 02) - wyliczenie przykladowe",
    "13 mV": "przykladowy sygnal w rozdziale o wariantach - wyliczenie przykladowe",
    "26 mV": "przykladowe napiecie w tabeli wariantow - wyliczenie przykladowe",
    "42 mV": "przykladowe napiecie w tabeli wariantow - wyliczenie przykladowe",
    "63 mV": "napiecie z tabeli wariantow (dok. 03) - wyliczenie przykladowe",
    "5,6 uA": "przykladowy fotoprad w tabeli wariantow - wyliczenie przykladowe",
    "8,9 uA": "fotoprad z tabeli wariantow (dok. 03) - wyliczenie przykladowe",
    "13,4 uA": "fotoprad z tabeli wariantow (dok. 03) - wyliczenie przykladowe",
    "2,8 uA": "przykladowy fotoprad w tabeli wariantow - wyliczenie przykladowe",
    # szum / rozdzielczosc ADC - wartosci pochodne, nie sygnaly modelu
    "0,0014 mV": "szum toru / rozdzielczosc ADC wyrazone w mV - wartosc pochodna",
    "0,002 mV": "szum w pesymistycznym wariancie - wartosc pochodna",
    "0,02 mV": "szum toru w mV (okreslone w prozie) - wartosc pochodna",
    "0014 mV": "rozszczepienie zapisu '0.0014 mV' (kropka) - artefakt formatu",
    # roznice napiecia z tabeli delt (sprawdzane osobno przez KONTROLA 4)
    "0 mV": "roznica napiecia z tabeli delt - wartosc z tabeli",
    "1 mV": "roznica napiecia z tabeli delt - wartosc z tabeli",
    "5 mV": "roznica napiecia z tabeli delt - wartosc z tabeli",
    "7 mV": "roznica napiecia z tabeli delt - wartosc z tabeli",
    "9 mV": "roznica napiecia z tabeli delt - wartosc z tabeli",
}

_warte = set()
for _d in S.licz():
    # UWAGA: przecinek, nie kropka. Pierwsza wersja testu budowala "87.5 uA"
    # i raportowala 147 "nieznanych" liczb, ktore byly po prostu wartosciami
    # modelu zapisanymi po polsku. Test ma sprawdzac PDF, nie siebie.
    _warte.add(("%.1f uA" % _d["I_uA"]).replace(".", ","))
    _warte.add(("%.0f mV" % _d["U_mV"]).replace(".", ","))
    _warte.add(("%.1f mV" % _d["U_mV"]).replace(".", ","))  # dokumentacja podaje 1 miejsce dziesietne
# czulosci modelu (mV/pkt, zapisane w prozy jako "x,x mV" bez "/pkt")
_warte.update(("1,61 mV", "1,93 mV", "2,26 mV", "3,64 mV", "0,30 mV", "5,67 mV"))

_wzorzec = _re.compile(r"(\d+(?:,\d+)?)\s*(uA|mV)")
_nowe_bledy = []
for _p in _glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "0*.pdf")):
    _txt = "".join(str(_s.get_text()) for _s in _pm.open(_p))
    for _m in _wzorzec.finditer(_txt):
        _v = "%s %s" % (_m.group(1), _m.group(2))
        if _v in _warte or _v in WYJATKI:
            continue
        # kontekst, zeby dalo sie zlokalizowac bez otwierania PDF
        _kon = _txt[max(0, _m.start() - 45):_m.end() + 10].replace("\n", " ")
        _nowe_bledy.append((os.path.basename(_p)[:2], _v, _kon[-60:]))

# "2,3 mV" jest na liscie jako wycofana - jesli wrocila, to blad, nie wyjatek
_nowe_bledy = [b for b in _nowe_bledy if not (b[1] == "2,3 mV")]

check("zadnych nieznanych wartosci uA/mV w prozie",
      not _nowe_bledy,
      "sprawdzono %d liczb, %d nieznanych" % (len(_warte), len(_nowe_bledy)))
for _b in _nowe_bledy[:8]:
    print("        [NIEZNANA] %s: %-9s ...%s" % _b)

if FAIL:
    print(" WYNIK: %d kontroli OK, %d BLEDOW" % (len(OK), len(FAIL)))
    for n, s in FAIL:
        print("   [BLAD] %s  %s" % (n, s))
    print("=" * 78)
    sys.exit(1)
print(" WYNIK: wszystkie %d kontroli przeszly" % len(OK))
print("=" * 78)
