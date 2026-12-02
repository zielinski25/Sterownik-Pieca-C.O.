# Symulacje regulatora Ciągły PI (02.12.2026, dane z eksportu RTDB)

## Pliki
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

Pompa: 2 min co 21 min (jak w danych). Czujnik: rozdzielczość 0,25 °C, artefakt 3–4,5 K po postoju.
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
