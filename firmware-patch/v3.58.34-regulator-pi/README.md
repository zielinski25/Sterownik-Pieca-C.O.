# Centrala 3.58.34 — regulator PI na powietrzu (`trybRegSerw = 2`)

**Baza:** 3.58.33 (`../v3.58.33-wykres-regulatora`). Zmiana tylko w `src/main_centrala.cpp` (patch 18 kawałków, każdy oznaczony
`[v3.58.34]`). Tryb 1 (zdarzeniowy), `servoKrokAuto()`, serwa, pompa, spool, `TelemetrySample`, serializator rekordu, parser
Telegrama — bajt w bajt jak 3.58.33 (sprawdza `tests/uruchom_testy.sh`). Para: **Android 0.31.124** (`android/ZMIANY-0.31.124.md`).
Instrukcja dla użytkownika: `CZYTAJ-NAJPIERW.txt`.

## Skąd ten regulator
Noc 01/02.12 (`docs/analizy/2026-12-02-klapa-syberek-geometria-i-plan.md`, §7) + symulacje na kopii regulatora zweryfikowanej na tym
zapisie (`narzedzia/symulator-serw/eksploracja5.py`, `eksploracja6.py`, README tam). Wynik eksploracji 6: PI w dziedzinie powietrza
co 1 min (kp 0,08, ki 0,004, W 10) z progami ruchu i odstępem 5 min — 97 % czasu w ±2 °C / RMS 0,95 / maks 57,4 / ~24 ruchy na 8 h,
wobec dzisiejszych 73 % / 1,74 / 58,6 / 15; odporność na 4 odmianach pieca: średni RMS 1,46–1,57 vs 2,06.

## Algorytm (tryb 2) — `regulatorPiKrok()`
* Co 60 s, po tym samym torze pomiarowym co tryb 1 (`Tkor`, EMA `Tf`, trend `v`, `Tpred = Tf + v·W/60`): `e = zadana − Tpred`.
* `u += KP·(e − e_poprz) + KI·e` (KP 0,08 /°C, KI 0,004 /°C/min), `u ∈ [u(0, katMinSyberka), u(katMaxKlapy, 90)]`;
  anty-windup: na granicy człon całkujący nie działa w stronę granicy. Start `u` = u z aktualnych pozycji serw (`zdPiUzPozycji`).
* Geometria (`zdPiA`, `zdPiD`, `zdPiMapuj`): kąt klapy α = serwo·100/180; `A = min(1, 161·sin α/112)`; `D = 1 − ½cos s`;
  `u = (0,3 + 0,7·A)·D³`. Odwrotnie: `u ≥ 0,3` → klapa `asin(...)·180/100` (≤ katMaxKlapy), syberek 90; `u < 0,3` → klapa 0,
  syberek `acos(2(1−D))` (≥ katMinSyberka). Na granicach dokładnie pozycje skrajne.
* Ruch: gdy |cel − pozycja| ≥ 10° (klapa `ZD_PI_PROG_K`) / 10° (syberek `ZD_PI_PROG_S`) albo cel to granica; nie częściej niż
  `ZD_PI_ODSTEP_MIN = 5` min; nie gdy serwo w ruchu; blokada dymu po Rozpalaniu blokuje otwieranie (jak `servoKrokAuto`).
  Jedno serwo na wywołanie: domykanie klapa→syberek, otwieranie syberek→klapa (interlock jak dziś).
* Bramki jak tryb 1 (alarm, Rozpalanie, `TrybSerwa != 1`, zadana < 20, zły odczyt). `servo()` (tryb 0) wyłączone przy 1 i 2.
* Log `tag=SERWO-PI … u= cel_k= cel_s=`; status `"zd"` + `"u":NN` (%); Telegram `/status` „PI na powietrzu NN %”.
* Nastawy bez znaczenia w trybie 2: `histerServo`, `skokKlapy`, `skokSyberka`, `odchylTemp`, `mnoznik`, `minOdstepServo`.
  Zalecane `wyprzedzenieServo 10`.

## Interfejsy
* `ustawParametrPieca("trybRegSerw", 0|1|2)`; WWW: zakres 0–2 (3 miejsca); Telegram: „Tryb Serwa” → nowy przycisk
  `ust_trybRegSerw_2`, w `/nastawy` przycisk regulatora cykliczny 0→1→2→0; raport nastaw „(PI na powietrzu)”.
* Rekord telemetrii: pola `zd_*` także w trybie 2 (`zdBocznyZapisz`: `trybRegSerw >= 1`), `zd_ruch` przy ruchu PI.

## Testy (`tests/uruchom_testy.sh`, wynik w `WYNIKI/testy-pc.txt`)
A. `test_regulator_pi.cpp` (45 sprawdzeń, ASan+UBSan): geometria odwrotna (błąd ≤ 1°), start u, progi/odstęp/jedno serwo, zakres i
interlock, bramki, anty-windup, przełączanie 0/1/2, JSON/Telegram/ring; model pieca z eksploracji 5: **PI 95 % w ±2 °C, RMS 1,04,
maks 56,8, 29 ruchów/8 h vs zdarzeniowy 84 %, 1,43, 57,2, 12** (6 losowań × 2 scenariusze), moc ±, piec o innej geometrii (RMS 1,20).
A2 regulator 3.58.33 (49 OK, bez zmian), A3 Telegram, A4 telemetria, B identyczność bloków + każdy kawałek patcha oznaczony, B2
generator = patch = plik, SHA.
