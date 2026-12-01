# Centrala ESP32-S3 — v3.58.30 „Regulator zdarzeniowy” (co 1 min trend + przewidywanie, korekta czujnika `ogrz`)

**Start: `CZYTAJ-NAJPIERW.txt`.** Zmienia się tylko `src/main_centrala.cpp` (SHA-256 w `SHA256SUMS.txt`).
**Budowanie:** w `platformio.ini` (env `esp32-s3-n16r8`) dopisz do `build_flags` flagę `-mtext-section-literals` —
bez niej linker kończy błędem `dangerous relocation: l32r: literal target out of range` (jedna jednostka kompilacji
przekroczyła zasięg 256 KB instrukcji l32r Xtensa; flaga trzyma literały przy funkcjach, nie zmienia działania). Potem Clean + Build.
**Domyślnie nowy regulator jest WYŁĄCZONY (`trybRegSerw 0`) — po wgraniu centrala działa jak 3.58.29.**

| Plik | Co |
|---|---|
| `src/main_centrala.cpp` | pełny plik 3.58.30 = 3.58.29 + regulator zdarzeniowy |
| `main_centrala-v3.58.29-do-v3.58.30.patch` | `patch -p1` na plik 3.58.29 (SHA `47c79040…`) → identyczny wynik |
| `tests/zastosuj_zmiany.py` | generator zmian (każda zmiana jako para stary→nowy fragment); `python3 zastosuj_zmiany.py <3.58.29.cpp> <wyjście>` daje bajt w bajt ten sam plik |
| `tests/uruchom_testy.sh`, `tests/test_regulator_zd.cpp`, `tests/wytnij_regulator.py` | testy PC (g++ + node + python) |
| `WYNIKI/testy-pc.txt` | `WSZYSTKO OK` (42 testy g++, ASan+UBSan, WWW, parametry, patch) |

## Regulator zdarzeniowy (`regulatorZdarzeniowy()`, zadanie co 5 s, krok co 60 s; aktywny przy `trybRegSerw == 1`)
```
co 5 s:  pompa ON >= 30 s  -> odczyt świeży (tau = 0); przy pierwszym świeżym odczycie po >= 10 min postoju:
         skok = T_świeży − T_ostatni_przed_pompą;  D <- 0,9·D + 0,1·skok/(1−exp(−(tau−1)/8))   (D start 3 K, max 8 K)
co 60 s: T_kor = ogrz + D·(1 − exp(−(tau−1)/8 min))          (tau = minuty od świeżego odczytu; 0 gdy pompa pracuje)
         Tf    = 0,2·T_kor + 0,8·Tf                            (EMA)
         v     = nachylenie regresji liniowej po ostatnich 30 Tf [K/h]
         pred  = Tf + v · wyprzedzenieServo/60
         e = pred − tempZadServo
         e >  histerServo  i  od ostatniego ruchu >= minOdstepServo  -> JEDEN krok zamykania  (servoKrokAuto)
         e < −histerServo  i  od ostatniego ruchu >= minOdstepServo  -> JEDEN krok otwierania
```
Krok = ten sam co w `servo()` 3.58.29 (klapa → syberek przy zamykaniu, syberek → klapa przy otwieraniu, zakres roboczy
`katMaxKlapy`/`katMinSyberka`, ×`mnoznik` gdy |e| > `odchylTemp`, interlock) — przeniesiony 1:1 do wspólnej
`servoKrokAuto(bool czyZamykac, float odchylenie)`. `servo()` (stary wyzwalacz przy zmianie fazy pompy) przy
`trybRegSerw == 1` wraca bez ruchu.

Bramki: `TrybSerwa == 1` (AUTO), brak alarmu bezpieczeństwa, brak wymuszenia Rozpalania, `tempZadServo >= 20`,
odczyt `ogrz` w 0–100 °C (inaczej minuta bez pomiaru). Blokada dymu po Rozpalaniu blokuje otwieranie jak dotąd.

## Parametry
| pole | zakres | domyślnie | NVS | gdzie |
|---|---|---|---|---|
| `trybRegSerw` | 0/1 | **0** (= jak 3.58.29) | `trybRegSerw` | WWW pulpit „Serwo” + Ustawienia, `/api/ustawienia-set`, Firebase `ustaw trybRegSerw 1` |
| `wyprzedzenieServo` | 0–120 min | 30 | `wyprzServo` | j.w. |
| `minOdstepServo` | 1–60 min | 15 | `minOdstepServo` | j.w. |

Wszystkie w `/api/ustawienia-get`, `/api/status`, `/piec/status`, logu nastaw. Diagnostyka: `/api/status` →
`"zd":{"tryb","tkor","tf","v","pred","d","tau","n","ruchy","ost_ruch_min"}`, Telegram `/status` linia „Regulator: …”,
log `tag=SERWO-ZD zdarzenie=ruch kierunek=… ogrz= tkor= tf= v= pred= zad= D= tau= klapa= syberek= ruchy=`.
Android 0.31.118 tych pól jeszcze nie pokazuje (ustawiać przez WWW / komendę).

## Skąd nastawy (symulator `narzedzia/symulator-serw/`)
* Eksploracja 2 (1878 konfiguracji, 14 przypadków): zdarzeniowy lead 30 / odstęp 10 / okno 20 / EMA 0,3 — odporność 0,76 vs 1,51 (K3).
* Eksploracja 3 (11 ulepszeń, 19 przypadków): nic nie bije zdarzeniowego istotnie (Smith −9 % za +55 % ruchów).
* **Eksploracja 4 (impuls pompy 1/20 + artefakt czujnika 2–5 K)**: zdarzeniowy na surowym odczycie **nie działa** (1,76 —
  gorzej niż stary 1,75); z korektą artefaktu **0,93–0,99** (odstęp 15, okno 30, EMA 0,2, uczenie 0,1). Odporny na zły
  kształt stygnięcia (tau 5/12 zamiast 8), artefakt 2–5 K, zmienność ±60 %, moc +80 %, ogień wolny, start 62 °C, szum 1 K.
* Test PC na tym samym modelu, kod firmware 1:1: **nowy RMS 0,85 / max 57,9 °C / 36 ruchów vs stary 1,51 / 59,3 / 18**.

## Co zostaje bez zmian
Rozpalanie (180/90), pozycja bezpieczna (0/90), alarm przegrzania (`progAlarmTemp`, zalecane 70), tryb ręczny, pompa
(3.58.27/28), mieszadło, telemetria, historia, zakres roboczy serw 3.58.29 i nastawy K3.
