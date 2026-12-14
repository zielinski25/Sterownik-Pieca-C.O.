# Przymiarka 1:1 — co było zepsute, co poprawione, jak teraz jest sprawdzane

Data: 2026-12-13. Dotyczy: `dokumentacja/PRZYMIARKA_modul_1do1.pdf`
(stary: commit `486220b`, nowy: `tools/make_template.py` + `tools/sheet_check.py`).

## 1. Co było zepsute — zgoda

Arkusz z `486220b` **nie nadawał się do wysłania**. Każdy rząd miał napisy
narysowane **na kółkach**: „1" i „2" na dwóch pierwszych, a numer rzędu
(„19" / „15") na ostatnim. Kółko pod napisem przestaje być czytelnym kółkiem —
i dla detektora plam, i dla oka. Wniosek „kartka da fałszywą odpowiedź" jest
**słuszny**, a brak samokontroli — **prawdziwy**.

## 2. Co było w diagnozie nieścisłe — sprawdzone na obrazie

Twierdzenie: „każdy rząd kończy się 2,54 mm za wcześnie, jest 18 kółek zamiast 19".
Na obrazie z `486220b` zmierzone **dwiema metodami**:

| Metoda | Co mierzy | A (19) | B (15) |
|---|---|---|---|
| pierścieniowa (korelacja z pierścieniem) | gdzie **są** kółka, niezależnie od napisów | **19, 19, 19** | **15, 15, 15** |
| plam (connected components) | ile kółek jest **czystych** | 17, 17, 17 | 13, 13, 13 |

Pozycje kółek w rzędzie A1: pierwsze 34,97 mm, ostatnie 80,77 mm,
**rozpiętość 45,80 mm** (nominał 45,72 mm; błąd ≤0,1 mm = 1 piksel).
Wszystkie 19 kółek **było na swoich miejscach** — rząd nie był krótszy.

Różnica między metodami (17 vs 19) to dokładnie **trzy** kółka z napisem:
pin 1, pin 2 i pin ostatni. Twój detektor pokazał 18/14, bo liczył inaczej
pierwsze dwa kółka z cyframi; realnie zabrudzone były **trzy na rząd**, nie jedno.

Czyli: **usterka czytelności — tak; przesunięcie geometrii o 2,54 mm — nie.**
Skutek dla użytkownika był jednak ten sam, więc poprawka jest konieczna.

## 2a. Sprostowanie drugiej strony — zapisane, spór zamknięty

Pierwsza diagnoza („rząd krótszy o 2,54 mm, brakuje ostatniego kółka") została
**wycofana przez autora** po sprawdzeniu obrazu z `486220b` dwiema metodami.
Zapisujemy to, żeby w projekcie nie została wersja błędna:

| Co | Pomiar / fakt |
|---|---|
| Metoda A (pierścienie) na `486220b` | A: 19 kółek, x 34,94…80,74 → **45,80 mm**; B: 15 kółek → 35,56 mm |
| Metoda B (czyste plamy) na `486220b` | A: 17/17/17, B: 13/13/13 |
| Błąd w pierwszej diagnozie | policzono „kółka **czyste**", a opisano jako „kółka **narysowane**" |
| Prawdziwa przyczyna (potwierdzona obustronnie) | **nadruk na kółkach**, trzy na rząd: pin 1, pin 2, pin ostatni |
| Skutek | ten sam — możliwa fałszywa odpowiedź „20" — poprawka była konieczna |

Weryfikacja nowej kartki `0d13523` (niezależna, przez drugą stronę, na obrazie):

```
A rzad 1 : 19 kolek, x 31,96..77,68, rozpietosc 45,72 mm
A rzad 2a: 19 kolek, y 73,87  -> odstep 22,86 mm
A rzad 2b: 19 kolek, y 76,41  -> odstep 25,40 mm
B rzad 1 : 15 kolek, x 31,96..67,52, rozpietosc 35,56 mm
B rzad 2a: 15 kolek, y 125,77 -> odstep 22,86 mm
B rzad 2b: 15 kolek, y 128,31 -> odstep 25,40 mm
raster 2,54 mm; pasek 11 kresek, 49,96 mm
```

Zgodne z samokontrolą skryptu (19/19/19, 15/15/15, pasek 49,95 mm).
**Kartka przyjęta do wydruku.**

## 2b. Rozjazd repozytoriów — sprawa zamknięta, ale warto wiedzieć

Plik `PRZYMIARKA_modul_1do1_v2.pdf` istnieje w **drugim** repozytorium (commit
`bbc575f`), którego nie ma w bundlu v13 — `git bundle verify` go nie zna, bo to
osobne repozytorium, nie brakujący commit. Wnioski obowiązujące dalej:

1. „jest w repo" znaczy **w repo, z którego pochodzi bundle** — nie w obu;
2. weryfikacja cudzego pliku odbywa się **na pliku z Drive**, nie na `git show`;
3. każdy bundle musi mieć podany commit HEAD, inaczej nie da się porównać zawartości.

## 3. Co poprawione w nowym arkuszu

| Element | Stary | Nowy |
|---|---|---|
| Napisy na kółkach | „1", „2", „19" na kółkach | **żaden napis nie leży na kółku ani go nie dotyka** |
| Numer „1" | w środku kółka | 3,8 mm **z lewej**, poza pasem kółek |
| Numer ostatni | w środku kółka | **za** kółkami pomocniczymi, poza pasem |
| Zapas na rozchylone nóżki | brak | kreskowana obwódka **2,20 mm** wokół otworu 1,70 mm |
| „Gdyby rząd miał 20/16 padów" | brak | 3 osobne kreskowane kółka + podpis |
| Samokontrola | brak | **obowiązkowa, przed zapisem PDF** |

## 4. Samokontrola (nowa, wbudowana)

`tools/sheet_check.py` — dwie niezależne miary, obie muszą się zgodzić:

1. **pierścieniowa** — korelacja obrazu z wzorcem pierścienia o średnicy otworu,
   szukanie maksimów w całym pasie (nie zakłada, gdzie jest kółko);
2. **plam** — spójne plamy; kółko uznane tylko wtedy, gdy obwiednia ≈ średnica
   i środek jest jasny (czyli **żaden napis nie zlewa się z kółkiem**).

Dodatkowo: kontrola rastra (średni krok 2,54 mm, tolerancja 0,03) i paska skali
(50,00 mm ±0,15, mierzone po **środkach** skrajnych kresek, 11 kresek).
Bez zgodności skrypt **nie zapisuje PDF** i kończy się kodem 1.

Wynik dla nowego arkusza:

```
A rząd 1          oczekiwane 19 | pierścienie 19 | plamy 19  OK
A rząd 2 (22,86)  oczekiwane 19 | pierścienie 19 | plamy 19  OK
A rząd 2 (25,40)  oczekiwane 19 | pierścienie 19 | plamy 19  OK
B rząd 1          oczekiwane 15 | pierścienie 15 | plamy 15  OK
B rząd 2 (22,86)  oczekiwane 15 | pierścienie 15 | plamy 15  OK
B rząd 2 (25,40)  oczekiwane 15 | pierścienie 15 | plamy 15  OK
pasek skali: 49,95 mm, kresek 11 -> OK
```

## 5. Twoja metoda „bez drukarki" — zapisana

Zmierz linijką **długość rzędu** od środka pierwszego do środka ostatniego pinu:

| Pinów w rzędzie | Rozpiętość rzędu | Co to za moduł |
|---|---|---|
| **19** | **45,72 mm** | 38-pin (DevKitC) → płytka uniwersalna `af06c46` |
| **15** | **35,56 mm** | 30-pin (DevKit V1) → płytka 30-pin `d67c047` |
| 20 | 48,26 mm | niespotykany → nowy footprint |

Sąsiednie wartości różnią się o 2,54 mm — pomylić się nie da. Metoda jest lepsza
od mojej kartki, bo nie wymaga drukarki i nie zależy od skali wydruku.

## 6. Plik `PRZYMIARKA_modul_1do1_v2.pdf` — wyjaśnione

Plik jest w drugim repozytorium (`bbc575f`), nie w tym, z którego budowany jest
bundle. To rozjazd dwóch repo (§2b), nie brak pliku. Arkusz obowiązujący to
`dokumentacja/PRZYMIARKA_modul_1do1.pdf` z commita `0d13523`.
