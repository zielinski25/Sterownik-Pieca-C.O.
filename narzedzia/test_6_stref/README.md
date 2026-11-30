# Test pierwszej warstwy — 6 stref (Ender-3 V2, dysza 0,6 mm)

Gotowy G-code do wydruku testu 6 profili pierwszej warstwy na jednym stole.
Model `test_pierwszej_warstwy_6_stref.stl` z Dysku Google (6 płytek 65×45 mm,
2 rzędy po 3, wysokości 0,20 / 0,24 / 0,28 mm) został przeliczony na ścieżki
z osobnymi parametrami dla każdej strefy.

## Pliki

| Plik | Co to |
|------|-------|
| `test_6_stref.gcode` | **plik do druku** (do wgrania na kartę SD) |
| `mapa_stref.png` | mapa stołu — która strefa to które parametry |
| `podglad_sciezki.png` | podgląd ścieżek wyciągnięty bezpośrednio z G-code |
| `generuj_test_6_stref.py` | generator (czytuje STL, liczy E/F/Z, rysuje mapy) |

## Parametry stref (jak w zamówieniu)

| Strefa | Warstwa 1. | Prędkość | Flow | Pozycja X / Y |
|--------|-----------|----------|------|----------------|
| A | 0,20 mm | 12 mm/s | 0,98 | 7,5–72,5 / 112,5–157,5 |
| B | 0,24 mm | 15 mm/s | 1,00 | 77,5–142,5 / 112,5–157,5 |
| C | 0,28 mm | 18 mm/s | 1,02 | 147,5–212,5 / 112,5–157,5 |
| D | 0,20 mm | 18 mm/s | 1,02 | 7,5–72,5 / 62,5–107,5 |
| E | 0,24 mm | 12 mm/s | 1,02 | 77,5–142,5 / 62,5–107,5 |
| F | 0,28 mm | 15 mm/s | 0,98 | 147,5–212,5 / 62,5–107,5 |

Na zdjęciu z góry (przód maszyny = dół zdjęcia) układ jest taki:

```
A  B  C      (tył maszyny)
D  E  F      (przód maszyny)
```

## Co jest w G-code

- Materiał: PLA, dysza 210 °C (1. warstwa), stół 60 °C, chłodzenie 0%.
- Warstwa pojedyncza: każda płytka drukowana jest na swoim Z
  (0,200 / 0,240 / 0,280 mm), czyli **inny squash przy Twoim stałym
  Z-offset −1,65 mm**. Z-offsetu nie ruszamy — zostaje na drukarce.
- Extruzja liczona od zera dla każdej strefy:
  `E/mm = 0,72 mm × wysokość warstwy / pole(1,75) × flow`
  (A: 0,0587 mm/mm, B: 0,0718, C: 0,0838, D: 0,0855, E: 0,0732, F: 0,0821).
- Szerokość ścieżki 0,72 mm, 1 pętla na strefę, 0% wypełnienia.
- Prędkość travel 150 mm/s, akceleracja druku w strefie 300 mm/s²,
  między strefami 500 mm/s².
- Retrakcja **5 mm @ 40 mm/s — BOWDEN, niezmieniona**. Z-hop 2 mm między strefami.
- Limit objętości 7 mm³/s — przy 0,28 mm i 18 mm/s wychodzi 6,48 mm³/s, więc
  żadna strefa nie jest przycinana.
- Linia czyszcząca przy lewej krawędzi stołu (x = 4, y 20–60), poza kadrem stref.
- Start: `G28` → `G29 S1` → `M420 S1` (mesh z EEPROM).
  **Jeśli Twoje firmware nie zapisuje mesha w EEPROM**, zamień `G29 S1` na `G29`
  (albo usuń tę linię, jeśli siatka jest już wczytana przez `M420 S1`).
- Koniec: retrakcja, Z15, `G28 X0 Y0`, wyłączenie grzania i silników.

Czas: ~2–4 min samego druku + nagrzewanie i leveling (razem ~5–6 min).
Zużycie: ~0,3 g filamentu.

## Jak wydrukować

1. Oczyść stół PEI (izopropanol), sprawdź, że Z-offset −1,65 mm jest aktywny.
2. Wgraj `test_6_stref.gcode` na kartę SD (katalog główny, nazwa ASCII).
3. Drukuj z karty SD. Nie zatrzymuj między strefami — to jeden ciągły wydruk.
4. Po wydruku **nie zrywaj** płytek od razu — najpierw zdjęcie.

## Zdjęcie do analizy

- Prosto z góry, obiektyw równolegle do stołu, dobre światło rozproszone
  (lub lampa z boku, żeby było widać strukturę ścieżek).
- W kadrze cały stół albo przynajmniej wszystkie 6 płytek.
- Orientacja: przód maszyny na dole kadru — wtedy A B C to górny rząd,
  D E F dolny.
- Drugie zdjęcie pod kątem 30–45° (widać grubość i krawędzie) bardzo pomaga.

Potem wyślij zdjęcie — wskażę, która strefa wygląda najlepiej i jakie
parametry przenieść do profilu końcowego.

## Uwaga o OrcaSlicerze

OrcaSlicer nie pozwala ustawić **różnej wysokości pierwszej warstwy dla
poszczególnych obiektów na jednym stole** — parametr `initial_layer_print_height`
jest globalny dla procesu. Dlatego ten test nie powstał przez „6 profili
w slicerze”, tylko przez wygenerowanie G-code wprost z STL-a: model koduje
wysokość (0,20 / 0,24 / 0,28), a generator dokłada do każdej strefy własne Z,
własne E (flow) i własne F (prędkość). Efekt na stole jest dokładnie taki,
jakiego wymaga test: sześć różnych warunków pierwszej warstwy, jeden wydruk.

## Regeneracja / zmiana parametrów

Edytuj listę `STREFY` na górze `generuj_test_6_stref.py` i uruchom:

```
python3 narzedzia/test_6_stref/generuj_test_6_stref.py
```

Wymaga `matplotlib` (tylko do rysowania map) i pliku
`google_drive/test_pierwszej_warstwy_6_stref.stl`.
