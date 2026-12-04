# Noc 3/4.12 — pierwsza noc z `piTi` = 50 (centrala 3.58.42, Kp 0,080)

Dane: eksporty Firebase 03.12 01:00 → 04.12 07:22 (`google_drive/akwarium-367be-default-rtdb-03-full.json`,
`…-04-0722.json`, poza gitem). Zadana 55 °C. Ti odtworzone z kroków regulatora (zmiany `zd_u` co minutę
przy Kp 0,08): noc 3.12 → 20 min, od 3.12 ~17:00 → 50 min — zmiana z aplikacji zadziałała.

| okno | T śr | std | ±1 °C | ±2 °C | min–max | ruchy/h | u śr | klapa > 0 |
|---|---|---|---|---|---|---|---|---|
| noc 3.12 01–07, **Ti 20** | 56,5 | 1,74 | 49 % | 72 % | 53,0–63,0 | 7,9 | 10 % | 0 % |
| wieczór 3.12 19–24, **Ti 50** | 56,7 | **1,18** | 36 % | 66 % | 54,0–59,8 | 9,0 | 11 % | 0 % |
| noc 4.12 00–07, **Ti 50** | 56,5 | 2,41 | 39 % | 61 % | 52,8–63,3 | 7,6 | 28 % | 35 % |
| — w tym 01:40–04:00 „słabe paliwo” | 54,3 | 0,8 | — | — | 52,8–56,3 | ~4 | 50 % | 100 % |
| — w tym 04:00–07:22 | 58,3 | 2,1 | — | — | 54,8–63,3 | 8,5 | 24 % | 30 % |

## Co widać

1. **Okres głównych wahań nie zmienił się**: szczyty co ~40–60 min i przy Ti 20 (3.12: 01:37, 02:41, 03:23,
   04:04, 04:47, 05:28) i przy Ti 50 (3/4.12: 19:58, 20:39, 21:22, 22:25, 23:07, 23:48, 00:30, 01:13).
   Gdyby wahania napędzała całka, wydłużenie Ti 2,5× zmieniłoby okres. Nie zmieniło → **wahania napędza
   człon P**. Z testu skokowego: K ≈ 157 K/u, θ ≈ 13 min → wzmocnienie graniczne Ku ≈ π·τ/(2·K·θ) ≈ 0,15;
   Kp 0,08 to ~Ku/2 (zapas wzmocnienia 2) i okres ≈ 4θ ≈ 50 min — dokładnie to, co w danych.
2. Drobne „ząbki” co 21 min to pompa (20 min OFF / 1 min ON) — nie regulator.
3. Szczyty 59,8 / 61,8 / 63,3 °C (04:43, 05:25, 06:08) są przy **u = 4 % (wszystko zamknięte)** — regulator
   nie ma już czym zdjąć temperatury; to paliwo/ciąg, nie nastawy.
4. 01:40–04:00: syberek 90°, klapa 6–37°, u 45–65 % — paliwo słabo się paliło, a regulator prowadził
   najspokojniej z całej nocy (52,8–56,3, klapa co ~15 min o ~10°). Przy dużym u wzmocnienie procesu jest
   mniejsze → pętla ma mniejszy zapas „nerwowości”. To też wskazuje na za duże Kp przy małym u.
5. Wieczór 19–24 na Ti 50: std 1,18 — najlepsze okno ze wszystkich dotychczas; noc jako całość gorsza
   (std 2,41), ale przez słabe paliwo i 3 szczyty przy zamkniętym powietrzu — nieporównywalna.

## Decyzja na noc 4/5.12

**`piKp` 80 → 50** (0,050), `piTi` zostaje 50 (Ki = 0,001 — w paśmie 0,0005–0,001 z przeglądu grudnia).
SIMC z testu skokowego: Kc 0,058 (τc = θ) … 0,039 (τc = 2θ) — 0,050 leży pośrodku. Jedna zmiana.
Oczekiwane: mniejsze skoki syberka na 1 °C błędu (5 % zamiast 8 %), 40–60-min huśtawka powinna gasnąć;
ryzyko: wolniejsze łapanie spadków przy słabym paliwie (w nocy 01:40–04:00 było 52,8 przy Kp 0,08).
Jeśli spokojniej → zostawić; jeśli zbyt głębokie dołki (< 52) → Kp 60.
