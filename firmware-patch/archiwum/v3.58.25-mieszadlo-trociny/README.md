# Centrala ESP32-S3 — v3.58.25 „mieszadło: warunek pracy = trociny > 35 °C”

**Start: `CZYTAJ-NAJPIERW.txt`.** Zmienia się tylko `src/main_centrala.cpp` (SHA-256 w `SHA256SUMS.txt`).

| Plik | Co |
|---|---|
| `src/main_centrala.cpp` | pełny plik 3.58.25 = 3.58.24 + warunek trocin |
| `main_centrala-v3.58.24-do-v3.58.25.patch` | `patch -p1` na plik 3.58.24 (SHA `c188528e…`) → identyczny wynik |
| `tests/uruchom_testy.sh` | testy PC (A funkcja warunku, B struktura, C regresja 3.58.24 + 3.58.23) |
| `tests/test_mieszadlo_trociny.cpp`, `tests/wytnij_trociny.py` | test na dosłownym wycinku kodu z pliku |
| `WYNIKI/testy-pc.txt` | wynik: `WSZYSTKO OK` (z ASan+UBSan) |

## Zmiana w `mieszadlo()`

```
BYLO:  pracaDozwolona = automatyka && (Rozpalanie || t_ogrz >= TEMP_MIN_POMPY /*55*/)
JEST:  pracaDozwolona = automatyka && (Rozpalanie || g_mieszadloTrocinyPracaOk)
       g_mieszadloTrocinyPracaOk = mieszadloTrocinyPracaDozwolona(poprzednio, trocinySwieze, t_trociny)
         > 35,0 °C → true;  ≤ 34,0 °C → false;  pomiędzy / stary odczyt / NaN → bez zmiany
```

Blok `MIESZADLO-TROCINY-PRACA-POCZATEK/KONIEC` (stałe `MIESZADLO_TROCINY_PRACA_C = 35.0f`,
`MIESZADLO_TROCINY_PRACA_HISTEREZA_C = 1.0f`, funkcja czysta) leży obok zatrzasku telemetrii 3.58.24.
Warunek jest liczony przed `return` dla ręcznego override, żeby po jego wygaśnięciu decyzja była aktualna.
Log przy zmianie: `tag=MIESZADLO zdarzenie=warunek_trociny stan=1|0 trociny=xx.x prog=35`.

Podfaza mieszadła w Rozpalaniu kończy się jak dotąd przy piecu ≥ 55 °C (`rozpalanieAktywne=false`) — od tej
chwili obowiązuje już tylko warunek trocin.
