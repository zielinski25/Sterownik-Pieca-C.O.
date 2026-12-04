# Centrala 3.58.39 — regulator PI: horyzont przewidywania ~ powietrze, trend od 10 próbek, EMA 0,4; OTA: zapasowe `/releases/latest`

**Baza:** 3.58.38 (`../v3.58.38-zgubiona-komenda-tryb-po-restarcie`). Zmiana tylko w `src/main_centrala.cpp` (patch 16 kawałków:
nagłówek, wersja, `ZD_ALPHA`+`ZD_MIN_PROBEK`, `ZD_PI_WYPRZ_U`, pole `wyprzEff`, `zdNachylenie` ×2, `Tpred`, log, JSON, Telegram, OTA ×5).
Wszystko poza tymi miejscami — nastawy, `ustawParametrPieca`, WWW, serwa, `servo()`, mapowanie i krok PI (`regulatorPiKrok`), bramki
i tryb 1 w `regulatorZdarzeniowy`, `checkFirebaseCommands`, telemetria, dziennik nastaw, reszta OTA, `wczytajUstawienia`, `setup/loop` —
bajt w bajt jak 3.58.38 (sprawdza `tests/uruchom_testy.sh`, sekcja B). Instrukcja: `CZYTAJ-NAJPIERW.txt`. Analiza: `../../symulacje/README.md`
(„Aktualizacja 03.12 rano”), `siatka.py` → `WYNIKI-siatka.txt`, `artefakt_losowy.py` → `WYNIKI-artefakt-losowy.txt`.

## Dlaczego — pierwsza pełna noc na „Ciągły PI” (02/03.12 22:00–04:55, zadana 55, wyprzedzenie 10)
Średnia 56,07 °C, odchylenie 1,93, w ±2 °C **74 %**, min 52,8 / max 63,0, **59 ruchów serw (8,5/h)** — cykl graniczny o okresie
42–60 min: syberek 0 → 90 → 0, powietrze 4 → 50 → 4 %, kocioł 53 → 60 → 53. Identyfikacja na wszystkich eksportach (38 okien 2 h,
`symulacje/identyfikacja.py` → `okna.json`): wzmocnienie „powietrze → temperatura” G zmienia się ~50× w ciągu doby (mediana 0,41 °C/min,
noce PI 0,7–1,0, świeży zasyp 1,3–2). Przy małym u (mocny ogień, kocioł trzyma się sam) pętla jest „szybka” i przewidywanie 10 min
wzmacnia dołki po pompie; przy dużym u (słaby ogień) przewidywanie 10+ min jest potrzebne. Siatka 31 wariantów × 5 stanów paliwa
× 3 punkty pracy × 2 zwłoki ognia (`siatka.py`): skalowanie **kp** nie pomaga, skalowanie **horyzontu** pomaga.

## Zmiany
1. **Horyzont ~ powietrze (tylko tryb 2):** `Tpred = Tf + v · wyprzedzenieServo · min(1, u / ZD_PI_WYPRZ_U) / 60`, `ZD_PI_WYPRZ_U = 0,5`.
   Przy u ≥ 50 % pełna nastawa, przy u = 10 % → 1/5 nastawy. Pierwsza minuta po starcie PI (u jeszcze −1) — pełna nastawa. Tryb 1 bez zmian.
2. **`zdNachylenie()`:** trend dopiero od `ZD_MIN_PROBEK = 10` próbek (było 3) i skalowany `n/31` do pełnego okna. Przyczyna: restart
   02.12 20:22 — trzy pierwsze punkty (dołek po pompie) dały −24 K/h → „za 10 min 51,9” → u 5 → 42 % w minutę → przestrzał do 62 °C.
   Dotyczy trybów 1 i 2.
3. **`ZD_ALPHA` 0,2 → 0,4** (EMA skorygowanego odczytu). Na modelu z identyfikacji 26.11–03.12 (`sym_pi.py`) poprawia błąd i liczbę ruchów
   także przy losowym artefakcie ±30–50 %, szumie czujnika 0,3 K i wolnym ogniu (τ 20–35 min) — patrz `WYNIKI-artefakt-losowy.txt`.
   **Zastrzeżenie:** na starszym modelu z testu PC (eksploracja 5, dopasowany do 01/02.12) ta jedna zmiana daje RMS 0,80 → 0,74, ale
   24 → 39 ruchów / 8 h. Modele się różnią w tym, jak kocioł reaguje na impuls pompy; rozstrzygnie noc 03/04.12 — jeśli ruchów będzie
   więcej niż 8,5/h, w 3.58.40 wraca 0,2 (reszta zostaje).
4. **Diagnostyka:** nowe pole `zd.wyprzEff` → JSON statusu `"zd":{…,"wyprz":N}` (minuty, całkowite), Telegram `/status` „za N min”
   (było: nastawa), log `tag=SERWO-PI … pred= wyprz= zad=`. Aplikacja 0.31.129 pokaże „za N min” z tego pola (do zrobienia).
5. **OTA — `[v3.58.39 OTA-ZAPASOWY-LATEST]`:** 02.12 18:16–19:00 `GET /releases?per_page=1` zwracało `[]` (indeks GitHuba), choć
   release istniał → Telegram „Brak pola tag_name”. Teraz `sprawdzNajnowszaWersjeGithub()` = `otaPobierzTag(lista)`; przy 200 bez
   `tag_name` → `otaPobierzTag(/releases/latest)`. Błąd HTTP (403 limit, 404) → bez drugiej próby, jak dawniej. Komunikat przy obu
   niepowodzeniach: „Lista release pusta (…), /releases/latest: …”. Pobieranie `firmware.bin` i `porownajWersje` bez zmian.

Symulacja (72 kombinacje przeciek/artefakt/okres pompy/zwłoka/wzmocnienie): |e| wody 0,66 vs 0,90 K, najgorszy 1,86 vs 2,69,
przestrzał +1,8 vs +2,4, ruchy 4,6 vs 5,6/h; „plant nocny” (szczelny syberek): |e| 0,41 vs 0,81, ruchy 5,0 vs 9,7/h.
Pomiar z 7000 rekordów użyty w teście PC: rozdzielczość czujnika 0,25 °C, szum biały 0,08 K, Tkor 3 min po pompie − 1 min przed = −0,1 ± 0,95 K.

## Testy (`tests/uruchom_testy.sh` → `WYNIKI/testy-pc.txt`, WSZYSTKO OK, 162 [OK])
A regulator PI (64 OK, ASan+UBSan): regresja 3.58.34–38 + **sekcja D** — stałe; scenariusz z 20:22 (55,0/53,5/52,0 → trend 0, pred = Tf);
9 próbek → 0; rampa +6 K/h: 10 próbek → 1,67 (≤ 1,94), 20 → 3,70, 31 → 6,00; EMA 0,4 (50→60 ⇒ 54,0); horyzont u 0,10/0,25/0,50/0,90 →
2/5/10/10 min i `pred = Tf + v·h`; JSON `"wyprz"`, Telegram „za 2 min”, tryb 1 = nastawa, log `wyprz=`. Model C: czujnik i pompa jak
zmierzone (0,08 K + 0,25; hp 0,05): PI 99 % / RMS 0,74 / 39 ruchów vs tryb 1 89 % / 1,15 / 19.
A2 zdarzeniowy (50 OK); A3 Telegram; A4 telemetria; A5 dziennik nastaw; A6 `checkFirebaseCommands` (3.58.38);
**A7 `test_ota_github.cpp`** (9 OK, ASan+UBSan): atrapa HTTPClient — lista z tagiem → 1 zapytanie; `[]` 200 → `/releases/latest`
→ tag; `[]` + latest 404 → komunikat z obu prób; 403 → bez drugiej próby; `http.begin` nieudane; urwany JSON; lista z 2 release → pierwszy tag.
B `node --check` WWW, znaczniki, 15 bloków identycznych z 3.58.38 (w tym `otaPobierzTag` = dawne `sprawdzNajnowszaWersjeGithub` poza
adresem z parametru i kodami powrotu), patch 16 kawałków; B2 generator = patch = plik (bajt w bajt), SHA.

SHA-256 `src/main_centrala.cpp`: `f826407ba054f2ecc55616b2b94e51057c810fde1e4bc0048d619a080087a574`
