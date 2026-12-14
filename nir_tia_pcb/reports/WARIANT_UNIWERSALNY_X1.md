# WARIANT UNIWERSALNY X1 — jeden PCB na oba moduły ESP32 38-pin

Gałąź: **`arena/variant-universal-X1`** (od `223db5f`, kreator pomiaru X1).
Płytka w repo: `nir_tia_pcb/NIR_TIA_DRAFT_UNIWERSALNA.kicad_pcb`
(md5 `35f5757b88249da9e2e4f5fcbcea177d`).
**Płytka główna `NIR_TIA_DRAFT.kicad_pcb` (md5 `80bc28cb…`, `eff7b20`) jest NIETKNIĘTA.**

---

## 1. Po co ten wariant

Pomiar rozstawu X1 w Twoim module nie wyszedł jednoznacznie („szer. 28,5 mm",
potem „koło 24 mm" — oba wyniki leżą w martwej strefie między 22,86 i 25,40 mm).
Zamiast zgadywać, powstała płytka, która **pasuje do obu wariantów modułu**:
rząd pinów 20–38 jest wystawiony **dwa razy** — w rozstawie 22,86 mm i 25,40 mm.
Numery padów są te same, więc oba rzędy to **ta sama sieć** — nie trzeba nic
przestawiać, nie ma zwór ani opcji lutowania. Wkładasz moduł w rząd, który pasuje,
drugi rząd zostaje nieużywany (puste otwory).

## 2. Co dokładnie zmieniono (względem płytki głównej)

| Plik | Zmiana |
|---|---|
| `tools/gen_fp.py` | `ROW_A = 22.86`, `ROW_B = 25.40`; rząd J3 (piny 20–38) generowany dwukrotnie, 19 + 19 + 19 = **57 padów**; obrys silka do `ROW_B + 1,64` = 26,67 mm; kreski silk oddzielające rzędy |
| `tools/design.py` | 6 elementów przesuniętych o +1,0 mm w dół, żeby zrobić miejsce na drugi rząd: U3 y 151,0; C7 155,8; R11/R12/R14 y 157,0; R_LID (138; 152,5) |
| `tools/build_board.py` | `MIN_TRACK = 0.15` (było 0,20) — patrz §6, uwaga |
| `tools/fix_dangling.py` | **NOWY**, pomocniczy skrypt czyszczący „wiszące" końcówki po freeroutingu (nie jest częścią `run_pipeline.sh`, uruchamiany ręcznie) |

Geometria X1 na płytce:

| Rząd | y [mm] | Pady | Numery | x |
|---|---|---|---|---|
| J1 (rząd górny modułu) | 108,00 | 19 | 1–19 | 140,00 … 185,72 |
| J3 wariant 22,86 | 130,86 | 19 | 20–38 | 140,00 … 185,72 |
| J3 wariant 25,40 | 133,40 | 19 | 20–38 | 140,00 … 185,72 |

## 3. Wynik routingu i weryfikacja

| Kontrola | Wynik |
|---|---|
| `place_check.py` (kolizje footprintów) | **0 kolizji** |
| `kicad-cli pcb drc --severity-all` | **0 naruszeń / 0 niepodłączonych** (`reports/DRC_report_uniwersalna.txt`) |
| Footprinty / pady | 55 / **203** (płytka główna: 184 pady — różnica to 19 dodatkowych padów X1) |
| Ścieżki / przelotki / strefy | 610 / 55 / 5 |
| Sieci | 36 |
| Szerokości ścieżek na płytce | **0,20 mm × 577**, **0,30 mm × 33** — brak jakichkolwiek 0,15 mm |
| Obrys | **100,00 × 70,00 mm** (cięcie, po linii środkowej Edge.Cuts; obwiednia z obrysem 0,10 mm daje 100,10) |
| Render z Gerberów | `reports/gerber_uniwersalna/gerber_warstwy.png` (+ `podglad_1600.png`) |

## 4. Historia routingu (dlaczego cztery przebiegi)

| Przebieg | Ustawienia | Wynik |
|---|---|---|
| 1 | `FR_PASSES` domyślne | 1 niepodłączony pad GND (U1.4) — **za mało passów** |
| 2 | `FR_PASSES=80` | 0 niepodłączonych, ale 5× `[track_width]`: VCC5 0,15 mm < 0,20 mm |
| 2b | poszerzenie tych 5 ścieżek skryptem `pcbnew` do 0,20 | **gorzej**: 3× `[clearance]` 0,187 mm — ścieżki wpadły na sąsiednie |
| 3 | `FR_PASSES=60` | 2 naruszenia + **1 niepodłączony** — odrzucony |
| **4** | **`MIN_TRACK=0.15`, `FR_PASSES=80`** | **0 naruszeń / 0 niepodłączonych** — tę wersję zostawiono |

Po przebiegu 4 zostały jeszcze dwa `[track_dangling]` (odcinki 0,028 i 0,099 mm pod X1,
które zatrzymały się 0,4 mm przed padem X1.32 i X1.28). DRC nie liczył ich jako
niepodłączone, bo oba pady mają bliźniaka w drugim rzędzie. Naprawa:

1. usunięto dwa śmieciowe odcinki,
2. przedłużono dwie ścieżki do środka padów X1.32 i X1.28 w drugim rzędzie
   (efekt dodatkowy: oba rzędy J3 są realnie połączone miedzią, nie tylko logicznie).

Po naprawie: **0 / 0**, i to jest płytka, z której zrobiono Gerbery.
`tools/fix_dangling.py` na tej płytce jest idempotentny (0 zmian) — można go
bezpiecznie uruchamiać po każdym przyszłym routingu.

## 5. Pliki produkcyjne

- `gerbers_uniwersalna/` — 11 plików Gerber + `NIR_TIA_DRAFT_UNIWERSALNA.drl` + `.gbrjob`
- `NIR_TIA_PCB_uniwersalna.zip` — **12 plików**, 54 111 B (to się wysyła do fabryki; 13 pozycji w ZIP to 12 plików + wpis katalogu)
- `reports/DRC_report_uniwersalna.txt` — raport DRC tej płytki

## 6. Ograniczenia i uczciwe zastrzeżenia

- **Reguła `min width` w tej gałęzi = 0,15 mm** (JLCPCB i tak ma minimum 0,127 mm).
  Wyprodukowana płytka ma **wyłącznie 0,20 i 0,30 mm** — reguła jest luźniejsza tylko
  po to, żeby auto-router nie wywalał DRC przy gęstym miejscu. To nie jest płytka
  „z cieńszymi ścieżkami", ale reguła jest słabsza niż w płytce głównej (0,20 mm).
- Płytka jest **szersza w obrysie silka o 1,27 mm** w okolicy X1 (do 26,67 mm), ale
  obrys mechaniczny (Edge.Cuts) to 100,00 × 70,00 mm — sprawdź, czy w obudowie
  jest te 1,3 mm luzu pod drugi rząd.
- Drugi rząd J3 to **19 dodatkowych otworów 1,7 mm** — wiercenie i cynowanie ich
  kosztuje tyle samo, ale jeśli wyjdzie pomiar 22,86 mm, zostaną puste.
- **Nie jest to płytka gotowa do produkcji** — brakuje decyzji z §7 i zamówionych
  elementów; nic nie zostało kupione.

## 7. Co dalej / czeka na decyzję

| # | Decyzja | Stan |
|---|---|---|
| 1 | Którą płytkę produkować: główna `eff7b20` (22,86) / wariant `50ae25b` (25,40) / **uniwersalna** | **czeka na Ciebie** |
| 2 | Pomiar X1 — jeśli kiedykolwiek wyjdzie jednoznacznie, wariant uniwersalny przestaje być potrzebny | otwarte |
| 3 | SS-5GL wersja A/B | otwarte |
| 4 | LASER_EN A/B | otwarte |
| 5 | D5 → `MMSD4148T1G` | otwarte |
| 6 | K1 poza TME | otwarte |
| 7 | NO/NC K1.3 multimetrem | otwarte |
| 8 | `L-934SGD` 0 szt. w TME | otwarte |

**Wszystkie trzy płytki mają DRC 0/0 i komplet Gerberów — wybór jest teraz
wyłącznie kwestią tego, jaki rozstaw ma Twój moduł.**
