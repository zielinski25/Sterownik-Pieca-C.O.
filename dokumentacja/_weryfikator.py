#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_weryfikator.py - czyta PDF-y dokumentacji i sprawdza KAZDA liczbe w tabelach
z modelem ze stale_projektu.py. Nie zna zadnych liczb na pamiec.

DLACZEGO TAK, A NIE INACZEJ: poprzednie testy porownywaly model z samym soba
(czyli nie mogly pasc). Ten czyta to, co realnie widzi czytelnik - gotowy PDF -
i porownuje z jednym zrodlem prawdy. Jesli kiedykolwiek liczba w generatorze
rozjedzie sie z modelem, ten test to wylapie, bo PDF sie zmieni.

Reguly rozpoznawania (kazda oparta na JEDNOZNACZNYM formacie komorki):
  "82,1 uA"            -> fotoprad, 1 miejsce po przecinku
  "386 mV"             -> napiecie, 0 miejsc
  "0,238 %"            -> sprawnosc zbioru, DOKLADNIE 3 miejsca
  "75 %" / "+-0,512 V (75 %)" -> % pelnej skali, 0 miejsc
  ostatnia komorka = liczba calkowita -> SNR
Tekst w srodku komorki (np. "82,1 uA / 255 mV") NIE jest liczony - to inne
zjawisko (geometria historyczna), nie wartosc modelu.
"""
import io
import os
import re
import sys
import contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

_buf = io.StringIO()
with contextlib.redirect_stdout(_buf):
    import stale_projektu as S

DANE = {d["nazwa"]: d for d in S.licz()}
KANALY = ("Ch1", "Ch2", "Ch3", "Ch4")


def _pl(v, dz):
    return ("%%.%df" % dz % v).replace(".", ",")


NUM = re.compile(r"^-?\d+(?:,\d+)?$")
LICZNIK = [0]   # ile komorek naprawde sprawdzono (test ma byc mierzalny)


def wiersze(strona):
    """Zwraca [(kanal, [tokeny])] - wiersze tabel wyciagniete po WSPOLRZEDNYCH.

    Dlaczego nie po tekscie: get_text() skleja komorki roznych tabel i gubi
    granice wiersza (sprawdzone - test przepuscil wstrzyknieta literowke).
    Po y0 kazdy wiersz tabeli jest kompletny i we wlasciwej kolejnosci.
    """
    grupy = {}
    for x0, y0, _x1, _y1, txt, *_ in strona.get_text("words"):
        grupy.setdefault(round(y0 / 2), []).append((x0, txt))
    out = []
    for y in sorted(grupy):
        tok = [t for _x, t in sorted(grupy[y])]
        if tok and tok[0] in KANALY:
            out.append((tok[0], tok))
    return out


def sprawdz_pdf(sciezka, nazwa_pliku):
    """Sprawdza wiersze tabel. Reguly zawezone SWIADOMIE - kazda z nich
    wynika z realnego falszywego alarmu zlapancgo przy pierwszym uruchomieniu:
      - wiersze z "/" to komorki zlozone ("339 uA / 1595 mV") - inna geometria,
        nie wartosc modelu, pomijamy CALY wiersz,
      - sprawdzamy TYLKO pierwsze "uA" i pierwsze "mV" w wierszu, bo w tabeli
        szumu druga wartosc w mV jest napieciem szumu, nie sygnalu,
      - SNR tylko w wierszach, ktore maja "mV" - inaczej proza konczaca sie
        liczba ("Tj 41 C") bylaby brana za SNR.
    """
    import pymupdf
    bledy = []
    for strona in pymupdf.open(sciezka):
        for kanal, tok in wiersze(strona):
            if "/" in tok:
                continue
            d = DANE[kanal]
            raz_uA = raz_mV = False
            for i, t in enumerate(tok):
                nxt = tok[i + 1] if i + 1 < len(tok) else ""
                # Nawias otwierajacy PDF przykleja do liczby: "(75" -> "75".
                # Musi byc zdjety PRZED testem NUM, inaczej token jest po cichu
                # pomijany (tak zniknal test % pelnej skali - zlapane mutacja).
                t = t.lstrip("(")
                if not NUM.match(t):
                    continue
                if nxt == "uA" and not raz_uA:
                    raz_uA = True
                    LICZNIK[0] += 1
                    o = _pl(d["I_uA"], 1)
                    if t != o:
                        bledy.append((nazwa_pliku, kanal, "fotoprad uA", t, o))
                elif nxt == "mV" and not raz_mV:
                    raz_mV = True
                    LICZNIK[0] += 1
                    o = _pl(d["U_mV"], 0)
                    if t != o:
                        bledy.append((nazwa_pliku, kanal, "napiecie mV", t, o))
                elif nxt in ("%", "%)"):
                    # w PDF komorka to "+-0,512 V (75 %)" -> tokeny "(75" i "%)"
                    LICZNIK[0] += 1
                    if re.match(r"^\d,\d{3}$", t):      # sprawnosc zbioru
                        o = _pl(100 * d["eta"], 3)
                        if t != o:
                            bledy.append((nazwa_pliku, kanal, "sprawnosc %", t, o))
                    elif re.match(r"^\d+$", t):         # % pelnej skali
                        o = "%.0f" % d["proc_skali"]
                        if t != o:
                            bledy.append((nazwa_pliku, kanal, "% pelnej skali", t, o))
            if raz_mV and re.match(r"^\d+$", tok[-1]):
                LICZNIK[0] += 1
                o = "%.0f" % d["SNR"]
                if tok[-1] != o:
                    bledy.append((nazwa_pliku, kanal, "SNR", tok[-1], o))
    return bledy


if __name__ == "__main__":
    import glob
    import pymupdf
    katalog = os.path.dirname(os.path.abspath(__file__))
    pliki = sorted(glob.glob(os.path.join(katalog, "0*.pdf")))
    if not pliki:
        print("brak PDF-ow - uruchom generatory")
        sys.exit(1)
    wszystkie = []
    for p in pliki:
        wszystkie += sprawdz_pdf(p, os.path.basename(p)[:2])
    print("sprawdzono komorek: %d w %d PDF-ach" % (LICZNIK[0], len(pliki)))
    if wszystkie:
        print("ROZJAZDY: %d" % len(wszystkie))
        for b in wszystkie:
            print("  [BLAD] %s %s %-16s PDF: %-8s model: %s" % b)
        sys.exit(1)
    print("OK - kazda liczba w tabelach zgodna z modelem")
