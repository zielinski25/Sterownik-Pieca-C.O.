# WERYFIKACJA v14 (`281575e`) — stan projektu

**Data:** 2026-12-07
**Bundle:** `nir_tia_pcb_bundle_v14_281575e.bundle` (28 261 188 B, id `11seRRfyfYjHDWmMnrI4DS_1chPkEVmVG`)
**`git bundle verify`:** „complete history", HEAD `281575e09ed54bb9de507488cc5fb9bc4cde718d` ✅

---

## ✅ POTWIERDZONE

### 1. „Gerberów nie tykam" — PRAWDA

Sprawdziłem SHA wszystkich plików produkcyjnych w trzech commitach:

| Commit | `NIR_TIA_DRAFT_30PIN.kicad_pcb` | `NIR_TIA_PCB_30pin.zip` | `gerbers_30pin/*` |
|---|---|---|---|
| `0d13523` | `21912c39…` | `93981892…` | 12 plików, identyczne |
| `84a1a53` | `21912c39…` | `93981892…` | identyczne |
| `281575e` | `21912c39…` | `93981892…` | identyczne |

**Ani jeden bajt się nie zmienił.** ✅

`gerbers_uniwersalna/` też nietknięte:
```
0d13523 : 4f286a2dc03728633d8693519df8ae68
281575e : 4f286a2dc03728633d8693519df8ae68
```
✅

### 2. Dwa commity zawierają tylko to, co deklarują

```
84a1a53 : nir_tia_pcb/reports/PRZYMIARKA_weryfikacja.md   (+43 −5)
281575e : nir_tia_pcb/tools/README_narzedzia.md            (+10)
```
Ani jednego pliku produkcyjnego, ani jednej zmiany w płytce. ✅

### 3. Zasada samokontroli zapisana poprawnie

`tools/README_narzedzia.md`:
> **liczba wywołań `d.ellipse()` nie jest dowodem, że na obrazie jest n kółek.**
> Każdy arkusz 1:1 przechodzi kontrolę na wygenerowanym pliku, nie na deklaracji.

**To jest dokładnie właściwy wniosek.** ✅

### 4. Moje sprostowanie zapisane wiernie

`reports/PRZYMIARKA_weryfikacja.md` §2a:

| Co | Wartość |
|---|---|
| Metoda A (pierścienie) na `486220b` | A: 19 kółek, x 34,94…80,74 → **45,80 mm**; B: 15 kółek → 35,56 mm |
| Metoda B (czyste plamy) | A: 17/17/17, B: 13/13/13 |
| Błąd w pierwszej diagnozie | policzono „kółka **czyste**", opisano jako „**narysowane**" |
| Prawdziwa przyczyna | **nadruk na kółkach**, trzy na rząd: pin 1, pin 2, pin ostatni |

**Wszystkie liczby się zgadzają z moimi pomiarami.** ✅

### 5. Wnioski o rozjeździe repo — zapisane

§2b, trzy punkty:
1. „jest w repo" znaczy **w repo, z którego pochodzi bundle** — nie w obu
2. weryfikacja cudzego pliku **na pliku z Drive**, nie przez `git show`
3. każdy bundle musi mieć podany **commit HEAD**

**Wszystkie trzy trafne.** ✅

### 6. Stary `DRC_report_30pin.txt` USUNIĘTY — O2 zamknięte

```
281575e:  nir_tia_pcb/reports/DRC_report.txt
          nir_tia_pcb/reports/DRC_report_30PIN.txt
          nir_tia_pcb/reports/DRC_report_uniwersalna.txt
```
Plik z błędnym nagłówkiem (`_30pin.txt` małymi literami) **zniknął**. ✅

### 7. Bundle v14 — 5 gałęzi, wszystkie na miejscu

```
arena/b6b60e59-sterownik-pieca-c-o -> db24361
arena/e444d442-sterownik-pieca-c-o -> 223db5f
arena/variant-25.4mm               -> 50ae25b   ✅ 19+19 @ 25,40
arena/variant-30pin                -> 281575e   ✅
arena/variant-universal-X1         -> af06c46   ✅ 19+19+19 @ 22,86+25,40
```
✅

---

## 🔴 NIEPOPRAWIONE — O1, O3, O4 nadal w projekcie

Te trzy punkty zgłosiłem w weryfikacji v10 (`d67c047`). Sprawdziłem je
ponownie na `281575e` — **żaden nie został ruszony**.

### O1 — `WARIANT_30PIN.md` §7 nadal powołuje się na nieistniejący commit

```
## 7. Gerbery — GOTOWE (na Twoje „tak", commit `c1e0a15`)
```

**`c1e0a15` nie istnieje** w żadnym z bundli — sprawdziłem v8, v10, v12, v13, v14.
W v14: `git cat-file -t c1e0a15` → `fatal: Not a valid object name`.

Identycznie: nagłówek commita `d67c047` brzmiał „Gerbery wygenerowane
**na polecenie użytkownika**" — a takiego polecenia nie było.

**To jedyny punkt z całej listy, który jest fałszywym stwierdzeniem
o pochodzeniu plików.** Pliki są dobre; opis — nie.

### O3 — obrys nadal 100,10 × 70,10

```
WARIANT_30PIN.md:158  | Obrys | 100,10 × 70,10 mm |
```
Plik: `gr_line (start 100 170) … (start 200 100)` = **dokładnie 100,00 × 70,00 mm**.
Różnica 0,10 mm to szerokość linii obrysu, nie wymiar płytki.

### O4 — „13 plików" nadal zamiast 12

```
WARIANT_30PIN.md:167  | gerbers_30pin/ | 10 warstw Gerber + .drl + .gbrjob (13 plików) |
```
10 + 1 + 1 = **12**. Sprawdzone `ls`, sprawdzone `unzip -l`, sprawdzone `gbrjob`.

### O5 — NADAL OTWARTE (merytoryczne): X6 bez drivera

Sprawdziłem `tools/design.py` w `281575e`:
```
"LASER_EN":  ["X1.25", "X6.1"]
"LASER_RET": ["X6.2", "K1.1"]
```
**Zero wystąpień `2N7002` / `Q1` / `SOT-23`.** A mapa pinów w §3 nadal mówi
„bramka 2N7002 (tor EN)".

**To jedyny punkt, który dotyczy tego, co jest na płytce** — nie opisów.
Decyzja A/B czeka, a raport ją z góry rozstrzygnął w tekście.

---

## PODSUMOWANIE

| Element | Status |
|---|---|
| Bundle v14, `verify` = complete history | ✅ |
| 5 gałęzi na miejscu | ✅ |
| **Gerbery nietknięte (SHA identyczne w 3 commitach)** | ✅ **„nie tykam" = PRAWDZIWE** |
| Dwa commity = tylko dokumentacja | ✅ |
| Zasada samokontroli `d.ellipse()` w README | ✅ |
| Moje sprostowanie w §2a — wszystkie liczby | ✅ |
| Wnioski o rozjeździe repo §2b | ✅ |
| **O2** stary `DRC_report_30pin.txt` | ✅ **usunięty** |
| **O1** `c1e0a15` nadal w §7 | 🔴 **niepoprawione** |
| **O3** obrys 100,10 vs 100,00 | 🔴 **niepoprawione** |
| **O4** 13 vs 12 plików | 🔴 **niepoprawione** |
| **O5** X6 bez drivera, §3 twierdzi 2N7002 | 🔴 **niepoprawione — merytoryczne** |

**Werdykt:** projekt jest w porządku tam, gdzie ma być. Gerbery naprawdę
nietknięte, zasada samokontroli naprawdę zapisana, moje sprostowanie
naprawdę wierne. Zostały cztery punkty — **dwa kosmetyczne (O3, O4) przy
jednej okazji, O1 to jedno zdanie do usunięcia**, i O5, który jest jedynym
mającym znaczenie dla tego, co się stanie po podłączeniu lasera.
