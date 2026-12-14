# SPROSTOWANIE WŁASNEJ DIAGNOZY — kartka `486220b`

**Data:** 2026-12-07

---

## Czego się myliłem

Napisałem w `WERYFIKACJA_PRZYMIARKI.md`:

> „Każdy rząd ma o jedno kółko mniej, niż deklaruje. Zmierzone: 96 kółek
> zamiast 102. Każdy rząd kończy się 2,54 mm za wcześnie."

**To było nieprawdziwe.** Kółko ostatniego pinu **istniało cały czas**.

### Skąd błąd

Zastosowałem detektor `ndimage.label` i filtrowałem obiekty o rozmiarze
16–24 px (**czyste**, niezakłócone pierścienie). Kółko z cyfrą „19" w środku
jest **połączone z tekstem w jedną plamę** — więc wypadało z filtra.

**Policzyłem „ile kółek jest czystych", a napisałem „ile kółek narysowano".**
To są dwie różne liczby i pomieszałem je.

### Poprawne pomiary — dwie niezależne metody, na obrazie z `486220b`

**Metoda A: korelacja z pierścieniem** (szuka *gdzie* jest kółko, niezależnie
od tego, co leży w środku):

```
A rząd 1 : 19 kółek  x 34,94..80,74  ROZPIĘTOŚĆ 45,80 mm  (nominał 45,72)
A rząd 2a: 19 kółek  y 71,84
A rząd 2b: 19 kółek  y 74,38
B rząd 1 : 15 kółek  x 34,94..70,56* ROZPIĘTOŚĆ 35,56 mm
B rząd 2a: 15 kółek
B rząd 2b: 15 kółek
```
\* po korekcie zakresu skanowania (mój pierwszy przebieg kończył się na x=70,0
i ucinał ostatnie kółko — sztuczny artefakt, nie błąd kartki)

**Metoda B: liczba czystych plam** (to, co robiłem źle):
```
A: 17 / 17 / 17     B: 13 / 13 / 13
```

### Wniosek — prawdziwa przyczyna

**Rząd nie był krótszy o 2,54 mm.** Zepsuty był **nadruk**: nie jedno kółko,
a **trzy na rząd**:
- pin 1 — cyfra „1" w środku kółka
- pin 2 — cyfra „2" w środku kółka
- pin ostatni — „19" / „15" w środku kółka

Różnica 18 vs 17 i 14 vs 13 między mną a AI wynika z tego, jak liczymy
pierwsze dwa kółka (moje filtrowały wielkość plamy, więc „1" i „2" niekiedy
przechodziły, a „19" nigdy).

**Skutek dla użytkownika był ten sam** — nie dało się trafić nóżką w kółko
z nadrukiem, a ostatnie kółko było najgorsze, bo nie miało sąsiada
zachowującego odstęp. **Poprawka była konieczna.** Ale przyczyna w moim
raporcie była opisana źle i to trzeba mieć zapisane poprawnie.

---

## Kartka `0d13523` — zweryfikowana, w pełni poprawna

Sprawdziłem na wygenerowanym obrazie (PDF = 1 JPEG 2480×3507 px @ 300 DPI,
strona 209,97 × 296,93 mm):

| Rząd | Kółek | y | Rozpiętość | Odstęp rzędów |
|---|---|---|---|---|
| A rząd 1 | **19** | 51,01 | **45,72 mm** (=18×2,54) | — |
| A rząd 2a (22,86) | **19** | 73,87 | 45,72 | **22,86** ✅ |
| A rząd 2b (25,40) | **19** | 76,41 | 45,72 | **25,40** ✅ |
| B rząd 1 | **15** | 102,91 | **35,56 mm** (=14×2,54) | — |
| B rząd 2a (22,86) | **15** | 125,77 | 35,56 | **22,86** ✅ |
| B rząd 2b (25,40) | **15** | 128,31 | 35,56 | **25,40** ✅ |

**Raster:** 2,54 mm w każdym rzędzie ✅

**Pasek kontrolny:** ticki 14,01 / 19,01 / 24,00 / 29,00 / 33,99 / 38,99 /
43,98 / 48,98 / 53,98 / 58,97 / 63,97 mm

```
0,00  5,00  9,99  14,99  19,98  24,98  29,97  34,97  39,97  44,96  49,96
```
**11 kresek co 5 mm, rozpiętość całego paska = 49,96 mm** ✅ (deklaracja 50 mm)

**Napis „1" stoi 3,8 mm z lewej od pierwszego kółka** — nie dotyka.
**„19"/„15" stoją za kółkami pomocniczymi** — nie dotykają. ✅

**Wszystko sprawdzone na obrazie, nie na deklaracji.** Kartka `0d13523`
jest poprawna i można jej użyć.

---

## Sprawa „v2 nie ma w repo"

AI napisało: *„pliku `PRZYMIARKA_modul_1do1_v2.pdf` nie ma w repo ani
w workspace (sprawdziłem `git log --all` i `find`)"*.

**To prawda z jego strony i nie jest to zarzut.** Sprawdziłem:

```
git log --all -- dokumentacja/PRZYMIARKA_modul_1do1_v2.pdf
  bbc575f Przymiarka: KRYTYCZNY blad - kartka da falszywe '20'. Poprawiona v2 w repo
```
Plik **jest** w moim repo. Ale w bundle v13:

```
git cat-file -t bbc575f  →  fatal: Not a valid object name bbc575f
```

**Mój commit nie jest w bundlu, bo pracuję w innym repo** — moje commity
(`f3087ae`, `bbc575f`) są na mojej gałęzi, a bundle AI buduje z własnego
repozytorium. **To nie jest spór o istnienie pliku, to rozjazd dwóch repo.**
Sprawa zamknięta — od teraz weryfikuję na pliku z Drive, nie na „jest w repo".

---

## Status

| Element | Status |
|---|---|
| Moja diagnoza „rząd krótszy o 2,54 mm" | 🔴 **BŁĄD — wycofane** |
| Moja liczba „18/14 kółek" | 🔴 **BŁĄD — to były plamy, nie kółka** |
| Prawdziwa przyczyna (nadruk na 3 kółkach/rząd) | ✅ **potwierdzona** |
| Kartka `0d13523` — 19/19/19 i 15/15/15 | ✅ **POPRAWNA** |
| Rozpiętości 45,72 i 35,56 | ✅ **co do setnej** |
| Pasek 49,96 ≈ 50 mm | ✅ |
| Mój v2 w moim repo, nie w bundlu AI | ✅ **wyjaśnione — dwa różne repo** |
