# WERYFIKACJA v8 / `fa05a12` — PŁYTKA 30-PIN

**Data:** 2026-12-07
**Bundle:** `nir_tia_pcb_bundle_v8_fa05a12.bundle` (27 372 400 B)
**Commit 30-pin:** `fa05a12`

---

## ✅ CO POTWIERDZONE

### Bundle v8 — komplet, 4 gałęzie

```
$ git bundle verify
fa05a12afc4cb9c690461fa15c1e3794fa7ed7d4 HEAD
The bundle records a complete history.

$ git branch -a
  arena/b6b60e59-sterownik-pieca-c-o
  arena/e444d442-sterownik-pieca-c-o      -> 223db5f
  arena/variant-25.4mm                    -> 50ae25b
  arena/variant-30pin                     -> fa05a12   ✅ JEST
  arena/variant-universal-X1              -> af06c46   ✅ JEST
```

**`arena/variant-30pin` istnieje** — poprzednio brakowało. `df10935` jest w historii. ✅

### Płytka główna nietknięta

```
$ git show 223db5f:nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb | md5sum
80bc28cbb37024b6d4c14497dddf853d
```
**Zgodne z deklaracją.** ✅

### Plik płytki 30-pin

```
$ md5sum NIR_TIA_DRAFT_30PIN.kicad_pcb
963579866a86c3bb86f9603278bdd4a6
```
**Zgodne z deklaracją `96357986…`.** ✅ 511 210 B.

### PINOUT X1 — POPRAWNY ✅

Pady 1–15 (rząd L od USB) i 16–30 (rząd R od USB), zweryfikowane wobec odczytu
sitodruku z modułu:

```
RZĄD L (y=0):
  pad  1 x= 0.00  VIN      -> VCC5       ✅
  pad  2 x= 2.54  GND      -> GND        ✅
  pad  5 x=10.16  D14      -> LED_BLOKADA ✅
  pad  6 x=12.70  D27      -> LED_OK     ✅
  pad  7 x=15.24  D26      -> LED4_CTRL  ✅
  pad  8 x=17.78  D25      -> LED2_CTRL  ✅
  pad 11 x=25.40  D35      -> ALERT_RDY  ✅
  pad 13 x=30.48  VN       -> (wolny)    ✅
  pad 15 x=35.56  EN       -> (wolny)    ✅

RZĄD R (y=22,86 i y=25,40):
  pad 16 x= 0.00  3V3      -> VDD3V3     ✅
  pad 17 x= 2.54  GND      -> GND        ✅
  pad 20 x=10.16  D4       -> DS18B20    ✅
  pad 23 x=17.78  D5       -> LID_SW     ✅
  pad 24 x=20.32  D18      -> RESET_BTN  ✅
  pad 25 x=22.86  D19      -> LASER_EN   ✅
  pad 26 x=25.40  D21      -> I2C_SDA    ✅
  pad 29 x=33.02  D22      -> I2C_SCL    ✅
  pad 30 x=35.56  D23      -> LED1_CTRL  ✅
```

**VIN na padzie 1** — poprawnie (`df10935` miał `X1.13`). ✅
**`VCC5` → `X1.1`** — jak deklarowano. ✅
**Rząd R nieodwrócony** — pad 16 (3V3) przy USB. ✅

### Podwójne pady — potwierdzone

```
X1 = ESP32_DEVKIT_30P @ (145, 108)
45 padow, 3 wiersze Y: 0.00 (15), 22.86 (15), 25.40 (15)
Numery: 1-15 raz, 16-30 DWA RAZY (22,86 i 25,40)
```

**Układ pinów w obu wierszach identyczny:**
```
y=22.86: 3V3 GND - - D4 - - D5 D18 D19 D21 - - D22 D23
y=25.40: 3V3 GND - - D4 - - D5 D18 D19 D21 - - D22 D23
IDENTYCZNE: True
```
✅ **Rozstaw rzędów rozwiązany bez pomiaru.** Jedna płytka obsłuży oba moduły.

### Gerbery 30-pin USUNIĘTE ✅

```
$ git ls-tree -r --name-only fa05a12 | grep -c gerbers_30pin
0
```
`git show --stat fa05a12` pokazuje usunięcie `gerbers_30pin/` (13 plików)
i `NIR_TIA_PCB_30pin.zip`. **Zgodnie z poleceniem — nie wygenerowano nowych.** ✅

### `RESET_BTN` i `LASER_EN` NIE dzielą GPIO19 ✅

| Sieć | Pad | GPIO |
|---|---|---|
| `LASER_EN` | 25 (D19) | GPIO19 ✅ |
| `RESET_BTN` | 24 (D18) | GPIO18 ✅ |

**Racja AI.** Sprawdziłem też na płytce 38-pin (`6d1762e`): pad 27 = GPIO19,
pad 28 = GPIO18 — **też nie dzieliły.** Moje wcześniejsze twierdzenie było fałszywe.

---

## 🔴 ROZBIEŻNOŚCI W DEKLARACJACH

### R1. „żaden GPIO nie występuje dwa razy" — NIEPRAWDA

W deklaracji: *„jedyne powtórzenie to GND — pad 2 i 17, celowo"*.

**Faktycznie zdublowane: 7 GPIO** (każde na 2 padach, po jednym w każdym wierszu):

| GPIO | Pady | Y |
|---|---|---|
| GPIO4 | 20 | 22,86 i 25,40 |
| GPIO5 | 23 | 22,86 i 25,40 |
| GPIO18 | 24 | 22,86 i 25,40 |
| GPIO19 | 25 | 22,86 i 25,40 |
| GPIO21 | 26 | 22,86 i 25,40 |
| GPIO22 | 29 | 22,86 i 25,40 |
| GPIO23 | 30 | 22,86 i 25,40 |

**To nie jest błąd płytki — to konsekwencja podwójnych padów.** Oba pady mają
ten sam numer i tę samą sieć, więc **nie ma zwarcia**: to dwa alternatywne
miejsca na ten sam pin. Wlutowujesz moduł w jeden wiersz, drugi zostaje wolny.

**Ale zdanie „żaden GPIO nie występuje dwa razy" jest nieprawdziwe.**
Powinno brzmieć: *„każdy GPIO występuje raz w każdym z dwóch wariantów rzędu —
w danym wariantcie bez powtórzeń"*.

**Dodatkowa uwaga:** dwa pady o **tym samym numerze** w jednym footprincie to
niestandardowa konstrukcja. KiCad to akceptuje, ale:
- lista BOM/pozycje montażowe mogą raportować „pad 25" dwukrotnie,
- niepodpięty wariant pada zostaje jako wolny otwór w płytce.

**Do potwierdzenia przez AI:** czy tak ma być, czy lepiej rozdzielić na pady
31–45 i zewrzeć je w netliście (czystsze dla DRC i CAM).

### R2. „16 padów X1 z sieciami" — NIEPRAWDA

**Faktycznie: 25 padów X1 z sieciami** (pady bez sieci: 3, 4, 9, 10, 12, 13, 14, 15,
18, 19, 21, 22, 27, 28 — 14 sztuk; 15 + 15 = 30, z czego 15 ma sieć w rzędzie L
licząc 8, i 15 w rzędzie R licząc 9... razem 25 z uwzględnieniem podwójnych).

Raport `WARIANT_30PIN.md` §4 twierdzi „kontrola po wszystkich **16** padach".
Liczba 16 odpowiada **pozycjom w rzędzie** (bez podwójnych), nie padom.
**Sformułowanie mylące, wniosek poprawny.**

### R3. Liczby w deklaracji vs plik

| Deklaracja | Plik | Uwaga |
|---|---|---|
| 191 padów | **191** | ✅ |
| „584 ścieżki" | **602 segmenty + 56 via = 658** | ❌ **żadna definicja nie daje 584** |
| „36 sieci" | **37** (36 nazwanych + 1 pusta) | ⚠️ zależy od liczenia |

**584 nie wynika z żadnego oczywistego liczenia.** W poprzednim wariancie
„741" = 670 + 71 (segmenty + via) — tu analogicznie byłoby 658, nie 584.
**Proszę o podanie definicji, którą AI stosuje do „ścieżek".**

### R4. DRC — nazwa pliku wskazuje na GŁÓWNĄ płytkę

```
** Drc report for NIR_TIA_DRAFT.kicad_pcb **     <- bez _30PIN
** Created on 2026-12-13T14:03:15+0000 **

** Found 0 DRC violations **
** Found 0 unconnected pads **
** Found 0 Footprint errors **
```

Commit `fa05a12`: `2026-12-13 14:26` — plik DRC `14:03:15`, **23 minuty wcześniej**.
Możliwe, że DRC było uruchomione na tymczasowej kopii pod nazwą `NIR_TIA_DRAFT.kicad_pcb`
— wtedy OK, ale **nie da się tego odróżnić od kopii DRC płytki głównej** (jak w E1).

**Prośba:** wygenerować DRC z nazwą pliku `NIR_TIA_DRAFT_30PIN.kicad_pcb` w nagłówku,
żeby dowód był jednoznaczny — tak jak zrobiono to dla wariantu 25,4 mm.

---

## PODSUMOWANIE

| Element | Status |
|---|---|
| Bundle v8, 4 gałęzie, `verify` OK | ✅ |
| `arena/variant-30pin` = `fa05a12` | ✅ **jest** |
| Płytka główna `80bc28cb…` | ✅ nietknięta |
| Płytka 30-pin md5 `96357986…` | ✅ zgodne |
| **Pinout X1 (VIN=1, VN=13, R nieodwrócony)** | ✅ **POPRAWNY** |
| Podwójne pady 22,86 + 25,40, ten sam układ | ✅ |
| Gerbery 30-pin usunięte, nowych brak | ✅ |
| `RESET_BTN`/`LASER_EN` nie dzielą | ✅ AI ma rację |
| „żaden GPIO nie występuje dwa razy" | 🔴 **7 GPIO zdublowanych (podwójne pady)** |
| „16 padów z sieciami" | ⚠️ **faktycznie 25** |
| „584 ścieżki" | 🔴 **plik daje 602 seg. + 56 via** |
| DRC w nagłówku `NIR_TIA_DRAFT` bez `_30PIN` | ⚠️ do ujednoznacznienia |

**Werdykt:** płytka 30-pin jest **funkcjonalnie poprawna** — pinout się zgadza,
podwójne pady działają, DRC czyste. Do poprawy są **opisy w raporcie** (R1, R2, R3)
i **jednoznaczność dowodu DRC** (R4). Nic z tego nie blokuje produkcji,
ale **dwa pierwsze punkty to nieprawdziwe zdania w deklaracji** — a to ta sama
kategoria błędu, którą wyłapujemy od początku.
