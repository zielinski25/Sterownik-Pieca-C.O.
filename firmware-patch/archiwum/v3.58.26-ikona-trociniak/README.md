# Centrala ESP32-S3 — v3.58.26 „ikona trociniaka na WWW”

**Start: `CZYTAJ-NAJPIERW.txt`.** Zmienia się tylko `src/main_centrala.cpp` (SHA-256 w `SHA256SUMS.txt`), i to tylko w części HTML/JS.

| Plik | Co |
|---|---|
| `src/main_centrala.cpp` | pełny plik 3.58.26 = 3.58.25 + `ILU.trociny` |
| `main_centrala-v3.58.25-do-v3.58.26.patch` | `patch -p1` na plik 3.58.25 (SHA `07550ac6…`) → identyczny wynik |
| `tests/uruchom_testy.sh`, `tests/test_ikona_trociniak.js` | testy PC (node + python); C = regresja 3.58.25/24/23 |
| `WYNIKI/testy-pc.txt` | `WSZYSTKO OK` |
| `WYNIKI/podglad-ikony.png` | render: Piec C.O. (odniesienie), trociniak 20 / 40 / 60 °C |

`ILU.trociny = { svg(s), ico(), key(s) }` — ten sam rysunek co `Ilu.trociny()` w aplikacji Android 0.31.115
(`ui/art/Ilu.kt`). Na pulpicie WWW nie ma kafelka trocin (lista `TILES`), więc ikona jest używana w Ustawieniach
(`ALL_SENSORS.ogrz_trociny.ico`) z fallbackiem na emoji, gdyby `ILU` nie było w zasięgu.
