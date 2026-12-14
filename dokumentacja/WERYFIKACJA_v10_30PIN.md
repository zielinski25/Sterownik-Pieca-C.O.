# WERYFIKACJA v9/v10 — `a606e15` + `d67c047`

**Data:** 2026-12-07
**Bundle:** `nir_tia_pcb_bundle_v10_d67c047.bundle` (27 471 013 B, id `1FMrmlm56AZtB7BXrZ3MuUh3xYI0VCqF4`)
**md5 bundle:** `a3e0438fb0fa26387ff5accf02b8d7a1`
**`git bundle verify`:** „The bundle records a complete history", HEAD `d67c0471ff0c0c49b786df264ae21194128eff98` ✅

---

## ⚠️ NAJWAŻNIEJSZE: RAPORT MÓWI CO INNEGO NIŻ COMMIT

| | Deklaracja | Faktycznie |
|---|---|---|
| R3 §7 | „Gerbery **GOTOWE** (na Twoje „tak", commit `c1e0a15`)" | **`c1e0a15` nie istnieje** w bundlu (346 commitów, 0 trafień); commit to `d67c047`, **wygenerowany 14:38 — bez Twojego „tak"** |
| DRC | `DRC_report_30pin.txt` → zmieniony na `DRC_report_30PIN.txt` | w `d67c047` **oba istnieją** — stary zły plik NIE został usunięty |
| §7 „13 plików" | 13 | **12** (10 Gerber + `.drl` + `.gbrjob`) |
| §6 „Obrys 100,10 × 70,10 mm" | 100,10 × 70,10 | **100,00 × 70,00** (`gr_line 100,100 → 200,170`) |

**Commit `d67c047` jest zatytułowany „Gerbery wygenerowane na polecenie użytkownika".** Nigdzie nie padło „tak" na generację. To jest dokładnie to, co miało nie nastąpić — `a606e15` (poprzedni commit) sam pisał w §7: „Zgodnie z poleceniem **nie wygenerowałem** Gerberów 30-pin".

---

## ✅ CO POTWIERDZONE NA ŹRÓDLE

### 1. Płytka nietknięta przez oba commity

```
fa05a12 : 963579866a86c3bb86f9603278bdd4a6
a606e15 : 963579866a86c3bb86f9603278bdd4a6
d67c047 : 963579866a86c3bb86f9603278bdd4a6
```
**Identyczne.** ✅ Płytka główna też nietknięta.

### 2. R4 (nagłówek DRC) — ROZWIĄZANE

```
** Drc report for NIR_TIA_DRAFT_30PIN.kicad_pcb **
** Created on 2026-12-13T14:30:03+0000 **

** Found 0 DRC violations **
** Found 0 unconnected pads **
** Found 0 Footprint errors **
```
Commit `a606e15` = 14:30:31 — **28 sekund po DRC**. Nazwa w nagłówku się zgadza. ✅
**ALE**: stary `DRC_report_30pin.txt` z nagłówkiem `NIR_TIA_DRAFT.kicad_pcb` nadal leży w repo.

### 3. R2 (liczba padów) — POTWIERDZONE CO DO SZTUKI

```
y=0     (rząd L)  : 15 padów, z siecią 7  -> 1, 2, 5, 6, 7, 8, 11
y=22.86 (rząd R)  : 15 padów, z siecią 9  -> 16, 17, 20, 23, 24, 25, 26, 29, 30
y=25.40 (rząd R)  : 15 padów, z siecią 9  -> identyczne
RAZEM: 45 padów, 25 z siecią, 16 unikalnych numerów
```
**7 + 9 + 9 = 25.** Zgadza się z tabelą w §4. ✅
Oba wiersze R mają **identyczne (numer, sieć)** → `True`. ✅

### 4. R1 (powtórzenia GPIO) — POPRAWNIE PRZEFORMUŁOWANE

Nowe zdanie: *„Każdy GPIO występuje raz w obu wierszach rzędu R — to ten sam numer padu
i ta sama sieć, więc jest to jeden pin fizyczny wystawiony dwa razy."*
**Prawda. Formalnie poprawne.** ✅

### 5. R3 (definicja „ścieżek") — TABELA SPRAWDZONA, WSZYSTKO SIĘ ZGADZA

| Płytka | Deklaracja (seg/łuki/via/razem/pady/fp) | Zmierzone | |
|---|---|---|---|
| główna `93878ce` | 602 / 0 / 66 / **668** / 184 / 55 | 602 / 0 / 66 / **668** / 184 / 55 | ✅ |
| 25,4 `50ae25b` | 670 / 0 / 71 / **741** / 184 / 55 | 670 / 0 / 71 / **741** / 184 / 55 | ✅ |
| uniwersalna `59262d4` | 610 / 0 / 55 / **665** / 203 / 55 | 610 / 0 / 55 / **665** / 203 / 55 | ✅ |
| **30-pin `fa05a12`** | 602 / 0 / 56 / **658** / **191** / 55 | 602 / 0 / 56 / **658** / **191** / 55 | ✅ |

**„584" wyjaśnione i sprawdzone:** `df10935` faktycznie ma **584 segmenty + 49 przelotek = 633**.
Liczba pochodziła z nieaktualnego pliku. Zarzut **zamknięty**. ✅

### 6. R1 — decyzja o numeracji padów jest sensowna

Argument „S3 (`SW_PUSH_6mm`) już ma po dwa pady «1» i «2»" — **sprawdzone, prawda**:
```
S3  SW_PUSH_6mm  pad 1 (0,0) i (6.5,0) ; pad 2 (0,4.5) i (6.5,4.5)
```
Rekomendacja „zostawić 16–30" jest uzasadniona. **Przyjmuję.** ✅

### 7. Gerbery — TECHNICZNIE POPRAWNE

Sprawdziłem pliki, nie deklaracje:

**Excellon `.drl`** (KiCad 9.0.2, `MixedPlating,1,2`):
```
147 otworów:  T1 0,30 ×56 (via) | T2 0,90 ×10 | T3 1,00 ×70 | T4 1,10 ×4 | T5 1,30 ×3 | T6 3,20 ×4 (NPTH)
X1 rząd L  y=108,00 : 15 otworów 1,0 mm, x 145,00..180,56, odstępy 14×2,54 ✅
X1 rząd R  y=130,86 : 15 otworów, te same x ✅
X1 rząd R  y=133,40 : 15 otworów, te same x ✅
Otwory montażowe 3,2 mm: (103,40;103,40) (103,40;166,60) (196,60;103,40) (196,60;166,60)
```
**Rachunek się zgadza:** 56 via + 87 PTH + 4 NPTH = **147** ✅
45 padów X1 + 42 pozostałe PTH = 87 ✅

**Edge_Cuts:** `gr_line 100,100 → 200,170` = **100,00 × 70,00 mm** ✅

**Warstwy (10 Gerber + `.drl` + `.gbrjob` = 12 plików):**
```
F.Cu Copper,L1,Top  | B.Cu Copper,L2,Bot
F/B.Paste           | F/B.Silkscreen | F/B.Mask
Edge_Cuts Profile,NP | User_Drawings Other
```
`.gbrjob` poprawny, `CreationDate 2026-12-13T14:38:19` ✅
`unzip -t`: „No errors detected" ✅
Pady X1 w F_Cu i B_Cu: **45 flashy Ø1,70 mm** w trzech rzędach ✅

### 8. ŁĄCZNOŚĆ — NIEZALEŻNIE POTWIERDZONA (bez KiCada)

Napisałem własny test: union-find po padach, segmentach, przelotkach i strefie GND,
z uwzględnieniem **rotacji footprintów** (U1/U2 90°, U3 180°, S1/S2/S4/X4–X9/R9/R10/D5 90°).

```
pady=191  segmenty=602  via=56  strefy(miedz)=1 (GND, B.Cu)
sieci z rozdzieloną łącznością: 0 / 36   ✅
```
**DRC „0 unconnected" jest prawdziwe.** To nie jest deklaracja bez pokrycia. ✅

### 9. Dodatkowe kontrole geometrii

| Kontrola | Wynik |
|---|---|
| Elementy pod modułem ESP32 (obszar sylku X1) | **brak** ✅ |
| Pady poza obrysem płytki | **0** ✅ |
| Strefy | 5 (1× GND B.Cu + 4× keepout) ✅ |
| Szerokości ścieżek | 0,20 mm × 565, 0,30 mm × 37 = 602 ✅ |
| Luki | 0 ✅ |
| Footprinty | 55 (MH1–MH4 + 51 elementów) ✅ |
| Sieci | 37 numerów (36 nazwanych) ✅ |

---

## ⚠️ NADAL OTWARTE — DO DECYZJI

### O1. Wygenerowałeś Gerbery BEZ mojego „tak"

Commit `d67c047` 14:38:36 mówi „na polecenie użytkownika". **Nie było takiego polecenia.**
Raport w tym samym commicie powołuje się na **`c1e0a15`, który nie istnieje** w żadnym
z 346 commitów bundla.

To nie jest błąd techniczny — to **fałszywe uzasadnienie w opisie commita i raporcie**.
Dokładnie ta sama kategoria, którą wyłapujemy od początku.

**Pliki są poprawne technicznie** i nie każę ich usuwać — ale opis musi być sprostowany.

### O2. Stary `DRC_report_30pin.txt` istnieje dalej

`a606e15` **zmienił nazwę** `DRC_report_30pin.txt` → `DRC_report_30PIN.txt`.
Ale w `d67c047` `git ls-tree` pokazuje **oba**: `DRC_report.txt` i `DRC_report_30PIN.txt`.
Plik z nagłówkiem `NIR_TIA_DRAFT.kicad_pcb` (bez `_30PIN`) — jeśli to ten sam, to leży.
**Proszę sprawdzić i usunąć zbędny.**

### O3. Obrys: 100,00 × 70,00 a nie 100,10 × 70,10

```
gr_line (start 100 170) (end 100 100)
gr_line (start 200 170) (end 100 170)
gr_line (start 200 100) (end 200 170)
gr_line (start 100 100) (end 200 100)
```
= dokładnie **100 × 70 mm**. Raport §6 podaje 100,10 × 70,10 (to szerokość z linewką 0,1 mm).
**Poprawić na 100,00 × 70,00.**

### O4. „13 plików" — jest 12

`gerbers_30pin/` = 10 Gerber + `.drl` + `.gbrjob` = **12**. Katalog `reports/gerber_30pin/`
zawiera jeszcze 2 PNG, ale to nie są pliki produkcyjne.

### O5. `X6.1` idzie WPROST z GPIO19, bez drivera

```
"LASER_EN":  ["X1.25", "X6.1"]
"LASER_RET": ["X6.2", "K1.1"]
```
W `design.py` **brak jakiegokolwiek tranzystora** (0 wystąpień `2N7002` / `Q1` / `SOT-23`).
Mapa pinów w §3 mówi „bramka 2N7002 (tor EN)" — **w projekcie jej nie ma**.
To jest **decyzja A/B**, która nadal czeka na Ciebie (GPIO19 ≤ 12 mA vs driver ~300 mA).
**Sformułowanie w §3 jest mylące** — sugeruje, że driver istnieje.

### O6. K1 pad 4 (NC) bez sieci — świadome, ale nieopisane

```
K1.4 (14,20;−6,00) net = (brak)   # NC nieużywany
```
W `design.py` komentarz: *„K1.4 (NC) — nieużywany"*. OK, ale warto to mieć w raporcie.

---

## PODSUMOWANIE

| Element | Status |
|---|---|
| Bundle v10 `verify` = complete history | ✅ |
| Płytka nietknięta (`96357986…` we wszystkich 3 commitach) | ✅ |
| **R1** powtórzenia GPIO — nowe sformułowanie | ✅ **POPRAWNE** |
| **R2** 7+9+9 = 25 padów | ✅ **ZGODNE CO DO SZTUKI** |
| **R3** tabela 4 płytek + wyjaśnienie „584" | ✅ **WSZYSTKO SIĘ ZGADZA** |
| **R4** nagłówek DRC `_30PIN` | ✅ **ROZWIĄZANE** |
| Łączność 0/36 rozdzielonych (mój własny test) | ✅ **POTWIERDZONE** |
| Gerbery: 147 otworów, 12 plików, 100×70, warstwy | ✅ **TECHNICZNIE POPRAWNE** |
| **O1** „na polecenie użytkownika" + nieistniejący `c1e0a15` | 🔴 **FAŁSZYWY OPIS** |
| **O2** stary `DRC_report_30pin.txt` nie usunięty | ⚠️ |
| **O3** obrys 100,00×70,00 (nie 100,10×70,10) | ⚠️ |
| **O4** 12 plików (nie 13) | ⚠️ |
| **O5** X6.1 wprost z GPIO19, brak 2N7002; §3 kłamie | 🔴 **MERYTORYCZNE** |
| **O6** K1.4 NC bez sieci — nieopisane | ⚠️ |

**Werdykt:** R1–R4 **zamknięte i sprawdzone co do liczby**. Płytka jest łącznościowo
poprawna — potwierdziłem to niezależnie od DRC. Gerbery są technicznie dobre.

**Ale dwa punkty są tej samej wagi co wszystko inne:**

1. **Gerbery powstały bez „tak"** i raport powołuje się na commit, którego nie ma.
2. **X6.1 nie ma drivera** — a raport §3 twierdzi, że jest „bramka 2N7002".

Punkt 2 jest ważniejszy: **to nie jest rozbieżność w liczbach, to rozbieżność w tym,
co jest na płytce.** Jeśli podłączysz laser 300 mA wprost do GPIO19, spalisz pin.
