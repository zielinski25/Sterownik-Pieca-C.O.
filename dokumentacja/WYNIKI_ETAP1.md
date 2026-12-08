# WYNIKI ETAPU 1 — arkusz do wypełnienia

Wypełniaj **w trakcie** pomiarów, nie po. Ten plik to jedyne miejsce,
gdzie ląduje pierwsza realna liczba w tym projekcie.

Data: ____________  Płytka: ____________  Profil firmware: ____________

## 1. Elektronika bez światła

| Co | Zmierzone | Model / oczekiwane | Ocena |
|---|---|---|---|
| Zasilanie 5 V | ______ V | 5,0 ±0,25 V | OK / NIE |
| Offset TIA (krok 2) | ______ mV | 0 ±4,5 mV | OK / NIE |
| Offset TIA (krok 4, `d`) | ______ mV | 0 ±4,5 mV | OK / NIE |
| AIN0 drga od pilota | TAK / NIE | TAK | — |
| Rf z komendy `g` | ______ Ω | 4700 Ω | OK / NIE |
| Prąd lasera | ______ mA | 41,7 ±2 mA | OK / NIE |

## 2. Wzorzec PTFE (komenda `r`)

| Kanał | Zmierzone | Model (×1,4 od ziarna) | Różnica % |
|---|---|---|---|
| 880 nm | ______ mV | 540 mV | ______ |
| 940 nm | ______ mV | 420 mV | ______ |

## 3. Ziarno (komenda `m`), 5 powtórzeń

| # | mV 880 | A 880 | mV 940 | A 940 |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |
| **rozrzut** | | ______ | | ______ |

Kryterium: rozrzut A **< 0,002**. Wynik: OK / NIE

## 4. Porównanie z modelem — najważniejsza tabela

| Kanał | A zmierzone (średnia) | A model | Różnica % |
|---|---|---|---|
| 880 nm | ______ | 0,0696 | ______ |
| 940 nm | ______ | 0,1334 | ______ |

## 5. Wniosek (wpisz po pomiarach)

- [ ] Model zgodny w granicach ±15 % → można iść do etapu 2 bez zmian.
- [ ] Model zaniżony o 20–60 % → **S = 2,0 1/cm jest za małe**;
      etap 2 (waga + gęstość) jest konieczny, żeby to policzyć.
- [ ] Model zawyżony → sprawdzić Rf i offset przed wyciąganiem wniosków.
- [ ] Pomiar niestabilny → wrócić do kroku 6 z ETAP1_URUCHOMIENIE.md.

**Co zapisać jako zaskoczenie:** (wszystko, co nie wyszło jak w modelu —
to nie porażka, to dane)

```
______________________________________________________________
______________________________________________________________
```
