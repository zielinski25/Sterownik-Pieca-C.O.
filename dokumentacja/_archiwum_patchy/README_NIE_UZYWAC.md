# ARCHIWUM - NIE URUCHAMIAC, NIE KOPIOWAĆ LICZB

Ten folder zawiera 10 jednorazowych skryptow `patch*.py`, ktorymi latane byly
generatory PDF-ow w turach 44-48 (grudzien 2026). **Sa martwe.**

## Dlaczego tu leza

Kazdy z nich robil jedno: podmienial string w ktoryms `make_*.py`. Zostaly
zachowane jako zapis historii - pokazuja, ktore liczby byly poprawiane i w
jakiej kolejnosci. To jedyna ich wartosc.

## Czego NIE wolno z nimi robic

1. **Nie uruchamiac.** Patchuja pliki, ktore od tego czasu zostaly przepisane
   kilkukrotnie. Uruchomienie ktoregos zepsuje generator - stringi, ktorych
   szuka, juz nie istnieja albo istnieja w innym kontekscie.
2. **Nie kopiowac z nich liczb.** Zawieraja wartosci, ktore byly potem
   poprawiane jako bledne (m.in. PTFE 1 mm, okno fi 50, R = 33,5 mm,
   Rf per kanal, rho = 0,78 jako gestosc wody).
3. **Nie brac ich za dokumentacje.** To nie jest opis projektu.

## Gdzie szukac aktualnych liczb

| Czego szukasz | Plik |
|---|---|
| fotoprady, napiecia, SNR | `../stale_projektu.py` |
| geometria, Monte Carlo optyki | `../optyka_mc.py` |
| model Kubelki-Munka, refleksja | `../symulacja_czujnik.py` |
| czy wszystko sie zgadza | `../test_spojnosci.py` |
| mapa calego folderu | `../MAPA_FOLDERU.md` |

## Sprawdzenie, ze sa martwe

```
grep -rn "patch[0-9]" ../*.py        # pusto - zaden generator ich nie wola
```

Data oznaczenia: 8 grudnia 2026, wer. 8.
