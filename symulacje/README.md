# Symulacje regulatora Ciągły PI (02.12.2026, dane z eksportu RTDB)

> **03.12 — PRZEGLĄD GRUDNIA: czytaj najpierw `WYNIKI-przeglad-grudzien.md`.** Stare symulacje (`sym_pi.py`, `siatka.py`,
> `okna.json`) opierały się na modelu, którego dane nie potwierdzają (zwłoka ognia 3 min, natychmiastowe chłodzenie przy pompie,
> artefakt czujnika 3–4,5 K). Nowe pliki: `przeglad_grudzien.py` (analizy bez modelu), `model2.py` + `identyfikacja2.py`
> (nowy model; identyfikacja NIE rozstrzyga zwłoki 3–40 min), `sym2.py` → `WYNIKI-sym2.txt`, `test_skokowy.py` (analiza
> testu skokowego → nastawy PI wg SIMC). `dane.py` czyta też eksport całego `/piec/telemetry/1m` (`{"01": {...}, "02": ...}`).

## Pliki (03.12 rano — wszystkie eksporty 26.11–03.12, 7001 próbek)
- `dane.py` — scala wszystkie eksporty z `google_drive/` (deduplikacja po sesji+ts), dzieli na ciągłe odcinki.
- `identyfikacja.py` — wspólna identyfikacja (b, c, D, tauF, leak0 wspólne; G na każde okno 2 h) → `okna.json`.
- `siatka.py` — porównanie wariantów na siatce stanów paliwa G × zapotrzebowanie na powietrze u_eq × tauF,
  wagi G wg częstości w danych → `WYNIKI-siatka.txt`.
- `WYNIKI-noc-02-03.txt` — noc 02/03.12 na PI (rzeczywista) + symulacja tej nocy.

## Pliki (02.12 wieczór)
- `model_pieca.py` — dopasowanie prostego modelu pieca do telemetrii 1-min
  (`python3 model_pieca.py <eksport.json>`). Model: moc ognia z opóźnieniem za powietrzem,
  straty, odbiór przy pompie, artefakt czujnika po postoju pompy. Wzmocnienie paliwa `G`
  w oknach 2 h.
- `sym_pi.py` — port 1:1 regulatora z `main_centrala.cpp` 3.58.38 (`regulatorZdarzeniowy`,
  `regulatorPiKrok`, `zdPiMapuj`, nauka `D`, EMA, regresja 30 min, progi 10°, odstęp 5 min)
  + trzy scenariusze pieca. `python3 sym_pi.py` → tabela; `python3 sym_pi.py --csv B wieczor` → przebieg.
- `WYNIKI-symulacje.txt` — tabela z 02.12 wieczór.

## Co wyszło z identyfikacji
- Wzmocnienie „powietrze → temperatura” zmienia się w ciągu doby **kilkadziesiąt razy**:
  rano/dopalanie ~0,03–0,2 °C/min przy pełnym powietrzu, wieczorem po zasypie 1,3–1,6 °C/min
  (okna 2 h, dopasowanie całodobowe). Dla stałych kp/ki to zasadnicze ograniczenie.
- Wieczorem (18:30–22:00) najlepiej pasuje model, w którym **35–70 % ognia nie zależy od serw**
  (`leak0`) — przy klapie 0 i syberku 0 piec i tak grzeje do 57–60 °C. Zgodne z obserwacją `u=4`.
- Dopasowanie jest zgrubne (RMSE ~2 °C w symulacji wielokrokowej) — różnice między wariantami
  poniżej ~0,1 °C to szum.

## Scenariusze
| scen. | G | leak0 | b | c | T0 | opis |
|---|---|---|---|---|---|---|
| dzien | 0,5 | 0,20 | 0,008 | 0,045 | 48 | normalne palenie, 55 wymaga u≈0,5 |
| wieczor | 2,0 | 0,35 | 0,020 | 0,080 | 62 | świeży zasyp, stroma charakterystyka, start z przegrzania |
| wygasanie | 0,6→0,35 | 0,20 | 0,008 | 0,045 | 55 | paliwo wypala się przez 4 h |

Pompa: nastawa 1 min ON / 20 min OFF (okres 21 min; w próbkach 1-min praca wygląda na 2 min — symulacje używały 2 min). Czujnik: rozdzielczość 0,25 °C, artefakt 3–4,5 K po postoju.
Ocena od 60. minuty (błąd liczony na temperaturze **wody**, nie na odczycie).

## Wnioski (szczegóły w WYNIKI-symulacje.txt)
1. **Okno regresji ≥10 próbek** (wariant B, planowane 3.58.39): wieczorem przestrzał 3,0 → 2,5 °C,
   bez kosztu. Wchodzi.
2. **kp**: 0,08 zostaje. 0,04 jest lepsze tylko wieczorem (0,86 vs 0,99), w dzień dwa razy gorsze.
   0,12 gorsze wieczorem.
3. **ki**: 0,006 lekko lepsze w dzień/wygasaniu (szybsze dociąganie), wieczór bez zmian,
   ok. +20 % ruchów. 0,002 wyraźnie gorsze wszędzie. 0,012 za dużo.
4. **Wyprzedzenie**: wieczór chce 0–5 min (0,81–0,87), dzień chce 10–20 (0,53 vs 0,94 przy 0).
   To parametr zależny od stanu paliwa. Kompromis: 10 w dzień, 5 wieczorem po zasypie.
5. **ALPHA 0,4 zamiast 0,2** (mniej filtrowania) + ki 0,006 (Z6): najlepszy wynik dzień/wygasanie
   (0,43/0,38), wieczór jak B. Kandydat na stałą w firmware, do potwierdzenia na żywo.
6. **Kąt klapy 81 vs 180: brak różnicy** — regulator i tak pracuje poniżej 81, 180 szkodzi
   tylko gdy ogień dogasa i regulator chce „więcej niż 81”.
7. **Próg 5° / odstęp 3 min / syberek min 20**: 30–80 % więcej ruchów, zysk ≤0,1 °C. Nie warto.
8. **Wieczorny przestrzał +2,3…+2,5 °C i start +5,8 °C** wychodzi w każdym wariancie — to
   charakterystyka pieca (ogień nie zależy od serw w 35 %), nie nastawy. Pomaga tylko mniejszy
   zasyp, wyższa zadana wieczorem albo uszczelnienie przy zamkniętym powietrzu.


---

# Aktualizacja 03.12 rano (wszystkie dane 26.11–03.12 + pierwsza pełna noc na PI)

## Noc 02/03.12 na Ciągły PI (22:00–04:55, zadana 55, wyprz 10)
- odczyt: średnia **56,1**, std 1,9, min 52,8, max 63,0, w ±2 °C **74 %**, **59 ruchów serw (8,5/h)**
- regulator krąży w **cyklu granicznym o okresie ~42–60 min**: syberek 0 → 90 → 0, `u` 4 → 50 → 4,
  temperatura 53 → 60 → 53. To nie zakłócenie — to pętla ma za duże wzmocnienie w reżimie
  „mocny ogień / mało powietrza”.
- 01:30–01:45: 63 °C przy klapie 0 i syberku 0 (poza zasięgiem regulatora, jak wczoraj wieczorem).

## Identyfikacja na wszystkich danych (38 okien 2 h, piec palący)
- wzmocnienie paliwa G: 25 % 0,26 · mediana 0,41 · 75 % 0,60 · max 1,2 °C/min (noce na PI: 0,7–1,0;
  świeży zasyp: 1,3–2). Rozrzut ~50×, nie da się go „ustawić” jedną parą kp/ki.
- model wielokrokowy jest zgrubny (RMSE 1,3–3,4 °C zależnie od okna); parametry b/c/tauF/leak0 słabo
  rozdzielne. **Używam go tylko do rankingu wariantów, nie do wartości bezwzględnych.**
- symulacja nocy odtwarza okres 42 min i 8–10 ruchów/h dopiero, gdy plant ma **szczelniejszy syberek
  niż zakłada regulator** (D(0)=0,3 zamiast 0,5, wykładnik 5 zamiast 3) — czyli realny syberek przy 0°
  dusi mocniej niż model w firmware, a w dolnym zakresie `u` wzmocnienie pętli jest większe niż policzone.

## Siatka (WYNIKI-siatka.txt): |e| wody ważone częstością G
| wariant | |e| waż. | ±2 °C | ruchy/h | G=0,3 | G=0,6 | G=1,0 | G=1,5 | G=2,0 |
|---|---|---|---|---|---|---|---|---|
| A dziś | 0,85 | 90 | 5,2 | 0,95 | 0,53 | 0,57 | 1,23 | 1,80 |
| B okno ≥10 | 0,88 | 89 | 5,3 | 1,00 | 0,55 | 0,60 | 1,28 | 1,78 |
| C B + kp 0,04 | 1,08 | 87 | 5,7 | 1,30 | 0,85 | 0,78 | 1,23 | 1,68 |
| E B + wyprz 5 | 0,83 | 92 | 5,0 | 1,15 | 0,65 | 0,54 | 0,83 | 1,08 |
| F B + wyprz 0 | 0,89 | 91 | 4,6 | 1,28 | 0,85 | 0,60 | 0,58 | 0,73 |
| I B + GS (kp ~ powietrze) | 0,98 | 88 | 5,2 | 1,18 | 0,61 | 0,66 | 1,37 | 1,84 |
| S B + **wyprz ~ u** | 0,81 | 92 | 5,0 | 1,05 | 0,58 | 0,56 | 0,84 | 1,40 |
| **Y S + ALPHA 0,4** | **0,69** | **94** | **4,4** | 1,00 | 0,52 | 0,48 | 0,55 | 0,91 |
| Z Y + odstęp 3 | 0,67 | 95 | 5,3 | 0,98 | 0,53 | 0,48 | 0,52 | 0,67 |

Wzorzec jest jednoznaczny: słaby ogień (G 0,3) chce przewidywania 10+ min, mocny (G ≥ 1,5) chce 0–5 min.
Skalowanie kp (GS) nie pomaga; skalowanie **horyzontu** pomaga.

## Wariant Y = propozycja na 3.58.39
1. `zdNachylenie()`: trend liczony od **≥10 próbek** w oknie i skalowany `n/31` do pełnego okna
   (zamiast od 3 próbek) — usuwa skok po restarcie (20:25 wczoraj).
2. `ZD_ALPHA` 0,2 → **0,4** (EMA mniej opóźnia; kwantyzacja 0,25 °C jest w symulacji uwzględniona).
3. **Horyzont zależny od powietrza:** `wyprz_eff = wyprzedzenieServo × min(1, u/0,5)` — przy u ≥ 50 %
   pełne Wyprzedzenie z nastawy, przy u = 10 % → 2 min. Tylko w trybie PI (`u` nie istnieje w 0/1).
   Fizyka: przy równowadze G ≈ straty / (leak + (1−leak)·u), więc małe u = mocny ogień = szybka
   odpowiedź = przewidywanie amplifikuje szum zamiast pomagać.

Odporność Y (72 kombinacje leak0 0,1/0,35 × D 2/4,5 × pompa 16/24 min × tauF 2/5/10 × G 0,5/1/1,5):
|e| 0,66 vs 0,90 (A), najgorszy przypadek 1,86 vs 2,69, ruchy 4,6/h vs 5,6/h, przestrzał +1,8 vs +2,4.
Na „plancie nocnym” (szczelny syberek): |e| wody 0,41 vs 0,81, ruchy 5,0/h vs 9,7/h, przestrzał +1,3 vs +2,3.

Odrzucone po tej rundzie: kp 0,04 (gorsze wszędzie poza G=2), ki 0,006 (zysk nieodporny na leak0/D),
GS, strefa martwa 0,5, całka na tf (pomaga przy G ≥ 1,5, szkodzi przy G 0,3), wyprz 15.

## Co to oznacza dla użytkownika (bez zmiany firmware, dziś)
- Przy pełnym zasypie wieczorem: **Wyprzedzenie 3–5**; w dzień/dopalanie: 10. (Y robi to automatycznie.)
- 60+ °C przy klapie 0 / syberku 0 to nie regulator: mniejszy zasyp albo zadana 57–58 wieczorem.

### Dopisek 03.12 ~06:00 — kontrola krzyżowa przed 3.58.39 (`artefakt_losowy.py` → `WYNIKI-artefakt-losowy.txt`)
Test PC firmware'u (`test_regulator_pi.cpp`, model „eksploracja 5” z nocy 01/02.12: ogień rozpala się 35 min / gaśnie 4 min, pompa
odbiera 10 % różnicy do 40 °C) **nie lubi** EMA 0,4: sama ta zmiana podwaja liczbę ruchów (24 → 50 / 8 h). Sprawdzono więc, czy wariant Y
nie opiera się na „grzecznym” modelu: na `sym_pi.py` z **losową amplitudą artefaktu** (±30 % i ±50 % na impuls), **szumem czujnika**
0,08 / 0,15 / 0,3 K, wolnym ogniem (τF 20 i 35 min) i plantem nocnym — Y wszędzie lepsze od A (|e| −10…−20 %, przestrzał −1 K,
ruchy ≤). Pomiary z eksportów (7000 rekordów): rozdzielczość czujnika 0,25 °C, szum biały 0,08 K (drugie różnice), zmiana Tkor przez
impuls pompy −0,1 ± 0,95 K (73 impulsy) — czyli realna pompa „zabiera” mniej niż w modelu eksploracji 5 (hp 0,10 → ok. 0,05).
Po tej korekcie model testu PC daje dla 3.58.39: RMS 0,74 (było 0,80), 39 ruchów (było 24) — dokładność lepsza, ruchów więcej.
Decyzja: 3.58.39 idzie z ALPHA 0,4; jeśli noc 03/04.12 pokaże więcej ruchów niż 8,5/h, 3.58.40 wraca do 0,2 (reszta Y zostaje).
