# Centrala 3.58.35 — nastawy pokazywane według trybu regulatora

**Baza:** 3.58.34 (`../v3.58.34-regulator-pi`). Zmiana tylko w `src/main_centrala.cpp` (patch 14 kawałków, każdy oznaczony
`[v3.58.35]`). Regulatory 0/1/2, `servo()`, serwa, `ustawParametrPieca` (każde pole nadal przyjmowane), spool, `TelemetrySample`,
serializator, parser Telegrama — bajt w bajt jak 3.58.34 (sprawdza `tests/uruchom_testy.sh`). Para: **Android 0.31.125**
(`android/ZMIANY-0.31.125.md`). Instrukcja: `CZYTAJ-NAJPIERW.txt`.

## Co to zmienia
Czysto prezentacyjne: Telegram (`/nastawy` — raport i oba menu), strona WWW (dialog „Serwa”, zakładka Ustawienia) i panel PWA
pokazują tylko te nastawy, które bieżący tryb regulatora (`trybRegSerw`) naprawdę czyta. Reszta jest schowana (wartości zostają
w NVS i wracają po zmianie trybu). Jedna tabela w trzech kopiach, testy pilnują zgodności:

| nastawa | 0 jak dawniej (`servo()`) | 1 zdarzeniowy (`servoKrokAuto`) | 2 PI na powietrzu |
|---|:-:|:-:|:-:|
| tempZadServo, katMaxKlapy, katMinSyberka, progAlarmTemp, tempMinTrociniak, wybor pompy | ✔ | ✔ | ✔ |
| wyprzedzenieServo | — | ✔ | ✔ |
| minOdstepServo | — | ✔ | — (PI ma stały odstęp 5 min) |
| histerServo, skokKlapy, skokSyberka, odchylTemp, mnoznik | ✔ | ✔ | — |

* C++: `nastawaRegUzywana(pole, tryb)` + `nastawyRegNieuzywane(tryb)` (lista do linii „⚪ bez znaczenia w tym trybie…” w raporcie).
* JS (PWA `regNastawaUzywana`/`regRow`, strona WWW `regNastawaUzywana`/`ustRegWidocznosc(prefix, tryb)` dla `dp-` i `u-`): wiersze
  dostają `display:none`, pod polem „Regulator” pojawia się informacja, co schowano. Odświeżane przy wczytaniu i zaraz po zapisie
  `trybRegSerw`. Nieznany tryb (brak w JSON) → pokaż wszystko.
* Telegram: w `/nastawy` menu 1 w trybie 2 ma 13 przycisków zamiast 25 (bez histerezy, odstępu, odchylenia, mnożnika), w trybie 0
  brak wyprzedzenia i odstępu; menu 2 w trybie 2 bez skoków. `/ustaw <pole>` działa dla każdego pola jak dotąd.
* Zakładka Ustawienia: sekcja „Regulator serw (0 jak dawniej / 1 zdarzeniowy / 2 PI)” — pole „Regulator” pierwsze, potem tylko
  używane nastawy.

## Testy (`tests/uruchom_testy.sh` → `WYNIKI/testy-pc.txt`)
A regulator PI (45 OK, ASan+UBSan) i A2 zdarzeniowy (49 OK) — regresja na tym pliku; A3 Telegram: tabela `nastawaRegUzywana`,
raport i menu w trybach 0/1/2 (liczby przycisków, linia „bez znaczenia”), regresja 3.58.32–34; A4 telemetria; B `node --check`
obu `<script>`, obie kopie JS tabeli uruchomione i porównane z tabelą C++ (0/1/2/nieznany), znaczniki, identyczność bloków
z 3.58.34, patch 14 kawałków; B2 generator = patch = plik, SHA.
