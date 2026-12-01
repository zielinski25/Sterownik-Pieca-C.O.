# Centrala ESP32-S3 — v3.58.29 „Zakres roboczy serw” (100 % klapy = `katMaxKlapy`, 0 % syberka = `katMinSyberka`)

**Start: `CZYTAJ-NAJPIERW.txt`.** Zmienia się tylko `src/main_centrala.cpp` (SHA-256 w `SHA256SUMS.txt`).

| Plik | Co |
|---|---|
| `src/main_centrala.cpp` | pełny plik 3.58.29 = 3.58.28 + zakres roboczy serw |
| `main_centrala-v3.58.28-do-v3.58.29.patch` | `patch -p1` na plik 3.58.28 (SHA `c9305388…`) → identyczny wynik |
| `tests/uruchom_testy.sh`, `tests/test_servo_zakres.cpp`, `tests/wytnij_servo.py` | testy PC (g++ + node + python) |
| `WYNIKI/testy-pc.txt` | `WSZYSTKO OK` |

## Logika servo() (AUTO, wywołanie przy przejściu pompy ON→OFF — bez zmian)
```
krokKlapy   = max(1, skokKlapy %   · katMaxKlapy)          ×mnożnik gdy |T − zadana| > odchył
krokSyberka = max(1, skokSyberka % · (90 − katMinSyberka))
T > zadana + hist (zamykaj): klapa > 0 → min(klapa, katMaxKlapy) − krok (≥ 0)
                             klapa = 0 → syberek − krok (≥ katMinSyberka)
T < zadana − hist (otwieraj): syberek < 90 → max(syberek, katMinSyberka) + krok (≤ 90)
                             syberek = 90 → klapa + krok (≤ katMaxKlapy)
```
Tryb ręczny: `klapa P %` → `P % · katMaxKlapy`, `syberek P %` → `katMinSyberka + P % · (90 − katMinSyberka)`.
Domyślne 180 / 0 = zachowanie 3.58.28 co do stopnia (test A, 524 tys. przypadków).

## Parametry
| pole | zakres | domyślnie | NVS | gdzie |
|---|---|---|---|---|
| `katMaxKlapy` | 10–180 ° | 180 | `katMaxKlapy` | WWW pulpit „Serwo” + Ustawienia, `/api/ustawienia-set`, Firebase `ustaw katMaxKlapy N`, Android 0.31.118 |
| `katMinSyberka` | 0–80 ° | 0 | `katMinSyberka` | j.w. |
Oba w `/api/ustawienia-get`, `/api/status`, `/piec/status`, logu nastaw i Telegram `/status`.

## Nastawy z symulatora (`narzedzia/symulator-serw/strojenie.py`, wariant K3)
`katMaxKlapy 36`, `katMinSyberka 45`, `skokKlapy 33` (11°), `skokSyberka 10` (4°), `histerServo 1`, `odchylTemp 3`,
`mnoznik 2`, `tempZadServo 55`, pompa 1/20. Symulacja (model z nocy 30.11→1.12, 8 losowań × 2 scenariusze):
kocioł **52–58 °C, RMS 1,2 K, 88 % czasu w ±2 K, ~12 ruchów/noc** — wobec 50–66 °C / RMS 3,7 K / 44 % przy
dzisiejszym skalowaniu i nastawach 5 %/10 %. Odporność (geometria ±, moc ±40 %, τ 30 min, szum 1,2 K, starty
ze 180° przegrzany i z 0° zimny): RMS 1,2–2,0 K, max ≤ 59,7 °C.

Aplikacja Android 0.31.118: dwa pola w arkuszu Serwa („Kąt klapy = 100 %”, „Kąt syberka = 0 %”), pasek % pozycji
względem zakresu roboczego.
