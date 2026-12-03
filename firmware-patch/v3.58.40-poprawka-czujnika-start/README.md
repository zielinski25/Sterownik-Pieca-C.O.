# Centrala 3.58.40 — poprawka czujnika po restarcie: start 1,0 °C, nauka 0,25; Telegram w °C

**Baza:** 3.58.39 (`../v3.58.39-pi-horyzont-powietrza`). Patch 4 kawałki: nagłówek, wersja, 2 stałe (`ZD_D_START` 3,0 → **1,0**,
`ZD_UCZ` 0,1 → **0,25**), 2 linie Telegramu (`K/h` → `°C/h`, `K` → `°C`). Reszta pliku bajt w bajt jak 3.58.39 (sekcja B testów:
3 bloki pokrywające cały plik poza tymi liniami).

## Dlaczego
55 min po wgraniu 3.58.39 (06:25–07:20): kocioł 55,0–55,8 °C, „wg regulatora” 55,8 → 57,9 °C w 18 min przy stojącej pompie → PI zamknął
powietrze 12 → 4 % → woda realnie 52,8 °C → impuls pompy „zresetował” poprawkę → PI otworzył (syberek 0 → 90). Z 155 impulsów pompy
(30.11–03.12) realny skok odczytu przy starcie pompy: **mediana 0,8 °C** (p25–p75 0,5–1,3); wczoraj nauczona poprawka 0,5–1,1 °C.
`ZD_D_START = 3,0` + `ZD_UCZ = 0,1` ⇒ po każdym restarcie/OTA ~3,5 h fantomu ~2 °C (02.12 20:22 — to samo, wtedy przypisane trendowi
z 3 próbek; 3.58.39 naprawiło trend, ale nie start poprawki). Teraz: fantom w 1. cyklu < 0,3 °C, D ≈ prawda po ~4 impulsach (~1,5 h).

## Testy (`tests/uruchom_testy.sh` → `WYNIKI/testy-pc.txt`, WSZYSTKO OK, 150 [OK])
A2 nowy przypadek: prawdziwy artefakt 0,8 °C → fantom w 1. cyklu 0,16 °C, D po 4 impulsach 0,89, po 8: 0,83; stary przypadek (prawda 3,5)
dalej zbieżny (3,19 po 8). A: Telegram bez „K”. Model C (eksploracja 5, czujnik jak zmierzony): PI 98 % / RMS 0,62 / 33 ruchów vs tryb 1
94 % / 0,95 / 18 (3.58.39: 0,74 / 39 — start poprawki 1,0 pomaga też na modelu). A3–A7 regresja; B/B2 generator = patch = plik, SHA.

SHA-256 `src/main_centrala.cpp`: `f5842cfa367bac553dc45836975b36fd02ff3de35f7045bf746ebcb32b0975e2`
