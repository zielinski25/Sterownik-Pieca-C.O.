# WERYFIKACJA BOM v6 + WARIANT 25,4 mm + ZNALEZIONY BŁĄD KRYTYCZNY D1–D4

**Data:** 2026-12-07
**Zakres:** commit `69fd64a` (BOM v6), `94e08f7` (źródła), gałąź `arena/variant-25.4mm` / `fe0ca64`

---

## CZĘŚĆ 1 — BOM v6: DOWÓD DOSTAWY POTWIERDZONY

| Sprawdzenie | Wynik |
|---|---|
| Plik z Drive = commit `69fd64a` | ✅ **`cmp` identyczne** (md5 `e6ad90e4…`) |
| Rozmiar | 11 292 B, 163 linie — **tak jak deklarowano** |
| Płytka główna nietknięta | ✅ md5 `99213f324d5b583a9e9bf03764e4409c` |
| Bundle v6, 2 gałęzie | ✅ `arena/e444d442-…` + `arena/variant-25.4mm` |
| Drzewo commitów | ✅ `94e08f7 → eb47a95 → fe0ca64 → 69fd64a → a0aa315 → 6d1762e` |

**Wszystkie 5 poprawek z audytu jest w v6:**

| Poprawka | Stan |
|---|---|
| K1 do tabeli głównej (wiersz 13) | ✅ z przypisem o pinoucie 2/5 = cewka |
| D5 `1N4148W-7-F` SOD-123 | ✅ |
| R14 `SMD0805-10K-1%` (10 kΩ) | ✅ |
| S3 `SKHHALA010` | ✅ **potwierdzone niezależnie** — patrz niżej |
| BPW34-V → BPW34S, bez LD1117, U1/U2 = SO8 | ✅ |

### S3 = SKHHALA010 — POTWIERDZONE MOCNO

Footprint `SW_PUSH_6mm` w płytce, porównany z **oficjalną biblioteką KiCad**
(ściągniętą z `codeload.github.com/KiCad/kicad-footprints`):

```
KiCad official:  pad 2 @ (0, 4.5)   pad 1 @ (0, 0)
                 pad 2 @ (6.5, 4.5) pad 1 @ (6.5, 0)     drill 1.1, size 2x2
Płytka:          pad 1 @ (0,0) i (6,5;0)    pad 2 @ (0;4,5) i (6,5;4,5)   drill 1.1
```
**Identyczne co do 0,01 mm.** ✅

**Nota ALPS** (Produkt Specification KHH-702 + katalog TACT):
```
"6.5 / 4.5 / 4-ø1 hole"   — zalecane otwory montażowe
Body 6×6×3,5 mm, button 4,3 mm, THT, 50 mA/12 V
```
**Rozstaw 6,5 × 4,5 mm = dokładnie pady footprintu.** SKHHALA010 **wchodzi bez zmian** ✅

### ZAWYŻENIE W BOM — 22 wiersze „OK", realnie sprawdzone 7

| Deklaracja | Rzeczywistość |
|---|---|
| „13 symboli TME sprawdzonych" | w raporcie `BOM_v6_zrodla.md` jest **10 wyników** |
| Tabela ma **22** wiersze „OK" | z 10 wyników **2 to NIE-TRAFIENIA** (K1, TS-1088) |
| | **realnie sprawdzone i istniejące: 7** |

**7 sprawdzonych:** `BPW34S`, `LMC6482AIMX/NOPB`, `1N4148W-7-F`, `SMD0805-10K-1%`,
`SMD0603-49R9-1%`, `CC0603KRX7R9BB104`, `SKHHALA010`

**Zawyżenie:** `TSHF5410` (X4) i `TSAL6400` (X5) są w tabeli jako **OK**,
ale **nie ma ich w pliku źródeł** (0 wystąpień). Nie sprawdzono ich na tme.eu.
To nie znaczy, że nie istnieją (są w katalogu Vishaya) — znaczy, że **oznaczenie „OK" jest nieprawdziwe**.
Trzeba je sprawdzić albo zmienić na „?".

### Sprzeczność wewnętrzna: ile pozycji do wklejenia

| Miejsce | Twierdzenie |
|---|---|
| Nagłówek Sekcji A | „SYMBOLE DO WKLEJENIA (16 pozycji, kolejno)" |
| Koniec Sekcji A | „pozycji do wklejenia: **23**" |
| Faktycznie w liście | **23 ponumerowane** (1–23) |

**Nagłówek kłamie.** Reszta spójna z 23. Poprawić nagłówek.

### Drobnica: R_LED4 mimo „nie montować"

BOM kupuje **5 × 220R** na `R_LED1/2/4, R_OK, R_BLOKADA`. Jeśli wybierzesz
**C1 (X7 nieobsadzone, R_LED4 nie montować)** — 220R schodzi do **4 szt.**
Nie błąd, ale przy zamówieniu 100 szt. (MOQ) bez znaczenia.

---

## CZĘŚĆ 2 — WARIANT 25,4 mm: ZGODNY Z DEKLARACJĄ

| Twierdzenie | Weryfikacja |
|---|---|
| Pady X1: 1@(140,108), 19@(185,72;108), 20@(140;133,4), 38@(185,72;133,4) | ✅ **co do 0,01 mm** |
| Rozstaw rzędów **25,4 mm** | ✅ 133,4 − 108,0 = 25,4 |
| 55 footprintów / 184 pady / 37 sieci | ✅ |
| „741 ścieżek" | ✅ **= 670 segmentów + 71 via** (pcbnew liczy via jako track) |
| Obrys 100,1 × 70,1 | ✅ |
| DRC 0/0, EXIT=0 | ✅ plik `DRC_report.txt` w repo |
| Przesunięcia: U3 y 150→151, C7 y 154,8→155,8, R11/R12/R14 y 156→157, R_LID (147;155)→(138;152,5) | ✅ **wszystkie co do 0,1 mm** |
| Elementy nietknięte: K1, X6, S1–S4, D5, D1–D4, X1 (pozycja) | ✅ |
| Płytka główna w tej gałęzi nietknięta (md5 `99213f3…`) | ✅ |

**Jedno odstępstwo w raporcie (nie błąd):** raport pisze „C7 154,8 → 155,8" bez x.
Faktycznie C7 = **(143,0; 154,8) → (143,0; 155,8)** — zmieniło się tylko y, x bez zmian. ✅

**Uwaga:** DRC wariantu jest w pliku `reports/DRC_report.txt`, ale jego nagłówek brzmi
`** Drc report for NIR_TIA_DRAFT.kicad_pcb **` — **bez `_25.4mm`**. To ten sam plik co dla głównej?
Trzeba sprawdzić, czy raport nie jest pozostałością po głównej płytce. **Do potwierdzenia przez AI.**

---

## CZĘŚĆ 3 — 🔴 ZNALEZIONY BŁĄD KRYTYCZNY: D1–D4 (BPW34S) NIE DA SIĘ WLUTOWAĆ

### Objaw w pliku `6d1762e`

Footprint `Osram_BPW34S-SMD`, przyklad D1 @ (104,5; 113,9):

```
(pad "" smd roundrect (at -3.05 0 180) (size 1.3 1.9) (layers "F.Paste"))          <- pasta
(pad "" smd roundrect (at -3.05 0 180) (size 1.5 2.1) (layers "F.Mask"))           <- maska
(pad "" smd roundrect (at  3.05 0 180) (size 1.3 1.1) (layers "F.Paste"))          <- pasta
(pad "" smd roundrect (at  3.05 0 180) (size 1.5 1.3) (layers "F.Mask"))           <- maska
(pad "1" smd roundrect (at -3.05 0 180) (size 1.4 2.0) (layers "F.Cu" "F.Mask"))   <- MIEDŹ
(pad "2" smd roundrect (at  3.05 0 180) (size 1.4 1.2) (layers "F.Cu" "F.Mask"))   <- MIEDŹ
```

### Trzy niezależne błędy w jednym footprincie

**BŁĄD A — rozstaw padów 6,10 mm zamiast 5,08 mm**

| Źródło | Rozstaw |
|---|---|
| Płytka (`-3,05` / `+3,05`) | **6,10 mm** |
| Nota **Osram BPW 34 S** (str. 7): `5.08 (0.200) spacing` | **5,08 mm** |
| Biblioteka KiCad `Osram_SMD-DIL2_4.5x4.0mm` (pady @ ±2,54) | **5,08 mm** |
| Biblioteka KiCad `Osram_DIL2_4.3x4.65mm_P5.08mm` | **5,08 mm** |

**Różnica 1,02 mm.** Realna fotodioda BPW 34 S ma końcówki w rozstawie 5,08 mm —
**nie sięgnie pól lutowniczych**. 4 fotodiody w torze pomiarowym = brak montażu.

**BŁĄD B — pad 2 jest węższy od pada 1**

```
pad 1: 1,4 × 2,0 mm
pad 2: 1,4 × 1,2 mm     <- o 0,8 mm węższy
```
Oficjalny KiCad ma **oba pady 2,2 × 2,0 mm** (identyczne). Asymetria = dodatkowy błąd.

**BŁĄD C — 4 „pady" bez numeru i bez sieci**

Pady `""` na warstwach `F.Paste` / `F.Mask` to pozostałość po konwersji:
w starszym formacie KiCad maska/pasta były podane jako `(solder_mask_margin …)`
wewnątrz pada; przy konwersji rozpady się na osobne pseudo-pady.
Skutek: **pasta i maska nie są przypisane do padów miedzianych** (`F.Cu` ich nie ma w `layers`).
DRC tego nie łapie, bo pady `""` nie mają sieci.

### Skąd to się wzięło — przyczyna

`nir_tia_pcb/tools/design.py`, linie 24–27:
```python
("D1", "BPW34", "OptoDevice:Osram_BPW34S-SMD", "fotodioda kanał 1"),
("D2", "BPW34", "OptoDevice:Osram_BPW34S-SMD", ...),
...
```

**`Osram_BPW34S-SMD` NIE ISTNIEJE w bibliotece KiCad.** Sprawdziłem pełną
bibliotekę `kicad-footprints` (12 011 plików `.kicad_mod`): **jedyne trafienie z „BPW" to `Osram_BPW82`.**
W `OptoDevice.pretty` są `Osram_SMD-DIL2_4.5x4.0mm` i `Osram_DIL2_4.3x4.65mm_P5.08mm`, ale **nie `BPW34S-SMD`**.

Nazwa została **wymyślona**. Generator (`build_board.py` / `gen_fp.py`) nie znalazł
footprintu i zrobił **fallback z błędnymi wymiarami** — stąd 6,10 mm i asymetria.

**To dokładnie ten sam typ błędu, który wcześniej złapałem przy `ESP32_DEVKIT_38P`**
(footprint własny, nie z biblioteki). Tam wymiary były dobre; tutaj nie są.

### Poprawka

```python
("D1", "BPW34S", "OptoDevice:Osram_SMD-DIL2_4.5x4.0mm", "fotodioda kanał 1"),
```
Pady: `1 @ (-2,54; 0)`, `2 @ (+2,54; 0)`, oba `2,2 × 2,0 mm`, warstwy
`F.Cu F.Paste F.Mask` — **jeden pad na wszystkie trzy warstwy**, bez pseudo-padów.

**Konsekwencja:** trzeba przesunąć ścieżki SUM1–SUM4 i GND przy czterech fotodiodach
(~1 mm na każdą stronę). Placement D1–D4 może zostać.

---

## CZĘŚĆ 4 — DECYZJA X7 (1050 nm)

AI ma rację: **emitera 1050 nm w obudowie 5 mm nie ma.** IR LED kończą się ~950 nm.
Rekomendacja AI **(c) pole nieobsadzone** jest poprawna i najtańsza:

- R_LED4 nie montować (220R schodzi 5 → 4 szt.)
- X7 puste, opis w dokumentacji: „kanał 4 — rezerwa pod laser 1050 nm na X6"
- **nic nie zamawiać** dla X7

**To zamykam.** Wpisz do BOM: X7 = „nieobsadzone (rezerwa)".

**Uwaga dodatkowa:** kanał 4 i tak wymaga zewnętrznego źródła 1050 nm
(laser na X6) — więc puste pole X7 jest spójne z architekturą. Dobra decyzja.

---

## PODSUMOWANIE

| Element | Status |
|---|---|
| BOM v6 = commit `69fd64a` | ✅ `cmp` identyczne |
| Płytka główna nietknięta | ✅ md5 `99213f32…` |
| 5 poprawek z audytu | ✅ wszystkie |
| S3 = SKHHALA010 | ✅ **potwierdzone** (KiCad + nota ALPS) |
| Wariant 25,4 mm — pady, liczniki, przesunięcia | ✅ wszystko zgodne |
| „741 ścieżek" | ✅ = 670 + 71 via |
| Ilość symboli „OK" w BOM | ⚠️ **22 deklarowane, 7 realnie sprawdzonych** |
| Nagłówek Sekcji A „16 pozycji" | ⚠️ lista ma 23 |
| **D1–D4 footprint BPW34S** | 🔴 **BŁĄD KRYTYCZNY — rozstaw 6,10 vs 5,08 mm** |
| DRC wariantu — nazwa pliku w nagłówku | ⚠️ do potwierdzenia |

---

## CZĘŚĆ 5 — UZUPEŁNIENIE: DWA DODATKOWE ZNALEZISKA

### 5.1 🔴 `reports/DRC_report.txt` w wariancie to KOPIA z głównej płytki

**Dowód:**

```
$ for c in 6d1762e fe0ca64 69fd64a; do git show $c:nir_tia_pcb/reports/DRC_report.txt | sed -n 2p; done
6d1762e   ** Created on 2026-12-11T12:54:38+0000 **
fe0ca64   ** Created on 2026-12-11T12:54:38+0000 **
69fd64a   ** Created on 2026-12-11T12:54:38+0000 **

$ git diff --stat 6d1762e fe0ca64 -- nir_tia_pcb/reports/DRC_report.txt
(pusto)
```

**Plik nie zmienił się od `6d1762e`.** Nagłówek brzmi `Drc report for NIR_TIA_DRAFT.kicad_pcb`
— **bez `_25.4mm`**. Commit wariantu `fe0ca64` powstał **13:41:18**, a plik DRC deklaruje
godzinę **12:54:38** — czyli **47 minut wcześniej**, przed powstaniem wariantu.

Więc: **to nie jest DRC wariantu.** To raport z głównej płytki.

**Ale** — raport tekstowy `reports/WARIANT_25.4mm.md` §4 cytuje inne wywołanie:
```
$ kicad-cli pcb drc --severity-all --exit-code-violations -o /tmp/drc_v254_repo.txt NIR_TIA_DRAFT_25.4mm.kicad_pcb
Found 0 violations
Found 0 unconnected items
EXIT=0
```
Ten przebieg **mógł się odbyć i dać 0/0** — ale **nie ma go w repo** (brak pliku z tymi
wynikami, brak timestampu). Mamy tylko cytat w Markdownie.

**Wniosek:** twierdzenie „DRC wariantu 0/0" jest **prawdopodobnie prawdziwe**, ale
**niedowiedzione plikiem**. Plik, który miał być dowodem, jest kopią z głównej płytki.

**Do naprawy:** uruchomić DRC na `NIR_TIA_DRAFT_25.4mm.kicad_pcb` i zapisać wynik
jako `reports/DRC_report_25.4mm.txt`.

### 5.2 ✅ Gerbery wariantu SĄ prawdziwe — to mocny dowód

Sprawdziłem plik wiercenia `gerbers_25.4mm/NIR_TIA_DRAFT.drl` (2 964 B):

```
otworow: 155
y =  92.3 .. -157        (wspolrzedne ujemne w Excellon = normalne)

y = 108.0 : 19 otworow   x = 140.00 .. 185.72    <- rzad J2 (pady 1-19)
y = 133.4 : 19 otworow   x = 140.00 .. 185.72    <- rzad J3 (pady 20-38)
ROZSTAW   : 133.4 - 108.0 = 25.40 mm
```

**Dokładnie 19 + 19 otworów, dokładnie 25,40 mm.** To nie deklaracja — to plik produkcyjny.

Data: `#@! TF.CreationDate,2026-12-11T13:41:03+00:00` — commit `fe0ca64` = `13:41:18`,
czyli **15 sekund po wygenerowaniu Gerberów**. Spójne.

`NIR_TIA_DRAFT-job.gbrjob`: `"CreationDate": "2026-12-11T13:40:58"`, `"Size": {"X": 100.1, "Y": 70.1}`,
`"LayerNumber": 2`, `"BoardThickness": 1.6` — zgodne z deklaracją.

**Wniosek:** wariant 25,4 mm jest **realnie zbudowany i wygenerowany**. Brakuje tylko
własnego pliku DRC.

---

## CZĘŚĆ 6 — CZY WARIANT MA TEN SAM BŁĄD D1–D4? TAK

```
GLOWNA  D1: pad "" -3.05 (1.3x1.9) / "" 3.05 (1.3x1.1) / "1" -3.05 (1.4x2) / "2" 3.05 (1.4x1.2)
WARIANT D1: pad "" -3.05 (1.3x1.9) / "" 3.05 (1.3x1.1) / "1" -3.05 (1.4x2) / "2" 3.05 (1.4x1.2)
```

**Identyczny.** Wariant 25,4 mm **dziedziczy błąd BPW34S**. Poprawka musi wejść
w `gen_fp.py`/`design.py` i być zastosowana w **obu** gałęziach.

---

## ZAKTUALIZOWANE PODSUMOWANIE

| Element | Status |
|---|---|
| BOM v6 = commit `69fd64a` | ✅ `cmp` identyczne |
| Płytka główna nietknięta | ✅ md5 `99213f32…` |
| 5 poprawek z audytu w BOM | ✅ wszystkie |
| S3 = SKHHALA010 | ✅ **potwierdzone** (KiCad + nota ALPS 6,5×4,5) |
| Wariant: pady, liczniki, przesunięcia | ✅ wszystkie zgodne |
| Wariant: **Gerbery i plik wiercenia** | ✅ **19+19 otworów, 25,40 mm — dowód produkcyjny** |
| „741 ścieżek" | ✅ = 670 segmentów + 71 via |
| **`DRC_report.txt` wariantu** | 🔴 **kopia z głównej płytki** (timestamp 12:54:38 < commit 13:41:18) |
| DRC wariantu (rzeczywiste) | ⚠️ cytowane w MD, **brak pliku dowodowego** |
| Ilość symboli „OK" w BOM | ⚠️ 22 deklarowane, **7 realnie sprawdzonych** |
| Nagłówek Sekcji A „16 pozycji" | ⚠️ lista ma **23** |
| **D1–D4 footprint BPW34S** | 🔴 **BŁĄD KRYTYCZNY — 6,10 vs 5,08 mm** — w OBU gałęziach |
| X7 (1050 nm) | ✅ decyzja (c) — pole nieobsadzone, słuszna |
