# Centrala 3.58.41 — telemetria nauki regulatora: `zd_v` co minutę, `zd_d` + `zd_skok` w próbce po nauce poprawki

**Baza:** 3.58.40 (`../v3.58.40-poprawka-czujnika-start`). Patch 6 kawałków: nagłówek, wersja, boczny ring (+3 pola, +3 znaczniki),
nauka D (ustawienie znacznika), `zdBocznyZapisz()` (zbiór do ringu), rekord JSON (3 pola). **Logika regulatora, stałe, serwa — bez zmian**
(sekcja B testów: 5 bloków pokrywających cały plik poza tymi miejscami, bajt w bajt jak 3.58.40).

## Dlaczego
Nauczona poprawka artefaktu czujnika **D** i trend **v** nie trafiały do archiwum (historia Firebase) — były tylko „na żywo"
(`/api/status` → `"zd"`, Telegram `/status`) i w DLOG (ring RAM, ginie po restarcie). Do oceny nocy D trzeba było odtwarzać
z `zd_tkor − odczyt` i czasu od pompy (zgrubnie: 0,1 °C / 1 min). Teraz w rekordzie telemetrii 1 min (pola opcjonalne, jak `zd_u`):

| Pole | Kiedy | Format | Gdzie w rekordzie |
|---|---|---|---|
| `zd_v` | każda próbka z `zd_tkor/zd_tf/zd_pred` | K/h, 1 miejsce, ze znakiem (`-1.2`) | za `zd_pred` |
| `zd_d` | **tylko** pierwsza próbka po zdarzeniu nauki (~70/dobę) | D w °C, 2 miejsca (`0.67`) | za `zd_u`, przed `age` |
| `zd_skok` | razem z `zd_d` | surowy skok odczytu przy tym impulsie pompy, 1 miejsce | za `zd_d` |

Koszt: ~12 B/min (`zd_v`) + ~25 B/impuls pompy. `ZdProbkaBoczna` 12 → 20 B (ring 64: 768 → 1280 B RAM). `TelemetrySample` (80 B,
ABI spoola) nietknięta. Odbiorcy (Android 0.31.1xx — `obj.opt()`, panel, `symulacje/dane.py`) ignorują nieznane pola.

## Testy (`tests/uruchom_testy.sh` → `WYNIKI/testy-pc.txt`, WSZYSTKO OK, 165 [OK])
A2 nowe: po symulowanej nauce (artefakt 0,8 °C) znacznik ustawiony, `g_zdNaukaD` = `zd.D` (0,83), skok 0,74; `zdBocznyZapisz` → bit 3,
`dX100`/`skokX10`, flaga wyzerowana, następna próbka bez bitu; `vX10` w każdej próbce; pompa ciągle ON → bez znacznika.
A4 nowe (10): kolejność pól, `zd_v` 0.0 / 24.5 / brak, `zd_d` 1.05 / 0.05 (zero wiodące), ujemny skok zapisany, brak D → bez pola,
D ujemny (śmieć) → nic, bez bitu 8 → bez `zd_d`/`zd_skok` mimo wartości w ringu; JSON walidowany w node. A, A3, A5–A7 regresja;
B/B2 generator = patch = plik, SHA.

SHA-256 `src/main_centrala.cpp`: `8ed37406bfbe8f304ff335319b91d49eef5fd30f18e19cf3e40e2bb82668a892`
