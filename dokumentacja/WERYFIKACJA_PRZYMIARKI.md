# WERYFIKACJA KARTKI DO PRZYMIARKI — `486220b` i bundle v12

**Data:** 2026-12-07
**Bundle:** `nir_tia_pcb_bundle_v12_486220b.bundle` (27 836 637 B, id `1moP5tJOoIE5aKsewBXkbZE5oYKlnfGuU`)
**`git bundle verify`:** „complete history", HEAD `486220b28e1ecd5598b671d53cd30121c0f653c4` ✅
**Kartka:** `PRZYMIARKA_modul_1do1.pdf` (346 180 B, id `1YMhEdq6IKpInsu_dPJaNPPuqLtlYjcuj`)

---

## ✅ TO, CO DZIAŁA

### 1. Skala 1:1 jest PRAWDZIWA

```
PDF: 1 strona, 209,97 × 296,93 mm (A4), obraz JPEG 2480×3507 px @ 300 DPI
Pasek kontrolny: ticki x = 14,01 / 24,00 / 33,99 / 43,98 / 53,98 / 63,97 mm
                 odstępy 9,99 / 9,99 / 9,99 / 9,99 / 9,99
                 ROZPIĘTOŚĆ = 50,00 mm  ✅
```
**Pasek ma równo 50 mm.** Instrukcja „zmierz linijką" ma sens. ✅

### 2. Raster i odstępy rzędów — zgodne z deklaracją

```
A rząd 1 : y = 48,98 mm   odległość pozioma 2,54 mm  ✅
A rząd 2a: y = 71,84 mm   odstęp od rzędu 1 = 22,86  ✅
A rząd 2b: y = 74,38 mm   odstęp od rzędu 1 = 25,40  ✅
B rząd 1 : y = 109,43 mm
B rząd 2a: y = 132,29 mm   odstęp 22,86  ✅
B rząd 2b: y = 134,83 mm   odstęp 25,40  ✅
```
**Wszystkie trzy odstępy są co do 0,02 mm.** Geometria płytek oddana poprawnie. ✅

### 3. Md5 potwierdzone na source

```
af06c46:nir_tia_pcb/NIR_TIA_DRAFT_UNIWERSALNA.kicad_pcb  → 35f5757b88249da9e2e4f5fcbcea177d  ✅
af06c46:nir_tia_pcb/NIR_TIA_PCB_uniwersalna.zip          → f748495fbace49f66858434ce64b44d3  ✅
```
Oba zgodne z deklaracją „35f5757b…" i „f748495f…". ✅

### 4. Bundle v12 — komplet

```
gałęzie: b6b60e59→db24361, e444d442→223db5f, variant-25.4mm→50ae25b,
         variant-30pin→486220b, variant-universal-X1→af06c46
```
**`af06c46` nadal jest w bundlu.** Płytka uniwersalna nie zniknęła. ✅

---

## 🔴 BŁĄD KRYTYCZNY — KARTKA DA FAŁSZYWĄ ODPOWIEDŹ

### Co jest nie tak

**Każdy rząd ma o jedno kółko mniej, niż deklaruje.** Zmierzone na wygenerowanym
PNG (96 kółek znalezionych, powinno być 102):

| Rząd | Policzone | Powinno | Rozpiętość zmierzona | Powinno |
|---|---|---|---|---|
| A rząd 1 („19 padów") | **18** | 19 | 43,18 mm | 45,72 mm |
| A rząd 2a (22,86) | **18** | 19 | 43,18 | 45,72 |
| A rząd 2b (25,40) | **18** | 19 | 43,18 | 45,72 |
| B rząd 1 („15 padów") | **14** | 15 | 33,02 mm | 35,56 mm |
| B rząd 2a (22,86) | **14** | 15 | 33,02 | 35,56 |
| B rząd 2b (25,40) | **14** | 15 | 33,02 | 35,56 |

**Każdy rząd kończy się 2,54 mm za wcześnie.**

### Przyczyna — w `tools/make_template.py`

```python
for i in range(n):                              # n = 19 albo 15
    cx, cy = col + i * 2.54, top + dy
    d.ellipse(...)                              # rysuje kółko
    if i in (0, 1):
        d.text(...)                             # cyfry 1 i 2 — NAD kółkiem (y-1,05 mm)
    if i == n - 1:
        d.text(((cx - 0.9) * MM, (cy - 1.05) * MM), str(n), ...)   # <-- TU
```

Ostatnia cyfra („19" / „15") jest wpisywana **w tym samym kolorze**, czcionką
1,8 mm, na kółku o średnicy **1,70 mm**. Litera jest **większa od otworu**
i schodzi 1,05 mm w dół — czyli **wchodzi w obrys kółka i wychodzi poza nie**.
Powstaje kleks. Widać to na powiększeniu: ostatnie kółko nie jest kółkiem.

**Cyfry „1" i „2" nie mają tego problemu**, bo stoją nad kółkiem, które ma sąsiadów
po bokach zachowujących odstęp. Ostatnie kółko jest na końcu rzędu — nie ma sąsiada,
i cala jego geometria zostaje zniszczona przez tekst.

### Co to znaczy dla wyniku

Wydrukujesz kartkę i przyłożysz moduł 38-pin (**19 nóżek**):

```
nóżka 1  → kółko "1"     ✅
nóżka 2  → kółko "2"     ✅
nóżki 3..18 → czyste kółka ✅
nóżka 19 (GND) → 2,54 mm ZA ostatnim kółkiem  ❌
```

Zobaczysz „nie trafia" i odpowiesz **„20"**. A moduł ma **19**.

**To nie jest kosmetyka. Kartka w obecnej formie produkuje fałszywą odpowiedź
dokładnie w tym przypadku, który ma rozstrzygnąć.**

### Dlaczego DRC/autotest tego nie złapał

Skrypt `make_template.py` nie ma żadnej samokontroli. Liczy 19 iteracji pętli
i zakłada, że narysował 19 kółek. Ale **liczba wywołań `d.ellipse()` ≠ liczba
widocznych kółek**. Nikt tego nie sprawdził na wygenerowanym obrazie.

**To ta sama kategoria błędu, którą wyłapujemy od początku: deklaracja („19 kółek")
nie została zweryfikowana na produkcie (PNG).**

---

## ✅ POPRAWIONA KARTKA — gotowa w repo

`dokumentacja/PRZYMIARKA_modul_1do1_v2.pdf` + `.png`
+ skrypt `dokumentacja/make_przymiarka_v2.py`

### Co zmienione

| # | Poprawka |
|---|---|
| 1 | **Ostatnia cyfra przeniesiona NAD kółko** (y − 4,2 mm), nigdy w środek |
| 2 | Kółko 1,70 → **2,20 mm** — nóżka 0,80 mm ma zapas na rozchylenie |
| 3 | **3 kółka zapasu** po prawej (półokręgi) — pokazują, gdzie skończyłby się rząd 20/16 |
| 4 | Wyraźny separator ▲ A / B ▼ między rysunkami |
| 5 | Cyfry 1, 2 i ostatnia — nad kółkiem, poza obrysem |

### Weryfikacja v2 — własny detektor na wygenerowanym PNG

```
A rząd 1 : 19 kółek  x 30,01..75,73  odstęp 2,54  ✅
A rząd 2a: 19 kółek  y 66,83  ✅
A rząd 2b: 19 kółek  y 69,38  ✅  (odstęp 25,40 od rzędu 1)
B rząd 1 : 15 kółek  x 30,01..65,57  odstęp 2,54  ✅
B rząd 2a: 15 kółek  y 120,25  ✅
B rząd 2b: 15 kółek  y 122,81  ✅
Pasek kontrolny: ticki 14,01 / 24,00 / 33,99 / 43,98 / 53,98 / 63,97 → 50,00 mm ✅
```

**19, 19, 19 i 15, 15, 15 — zgadza się z deklaracją co do sztuki.** ✅

---

## 📋 ODPOWIEDŹ: A, B czy 20 — jak to teraz zrobić

### Wariant 1 — użyj mojej kartki v2 (zalecany)

```
dokumentacja/PRZYMIARKA_modul_1do1_v2.pdf
```
Wydrukuj w 100%. Sprawdź pasek 50 mm. Połóż moduł na **RYSUNKU A**.
- Trafia wszystkie 19 nóżek → **A**
- Trafia 15 → **B**
- Nie trafia → **20**

### Wariant 2 — bez drukowania, linijką (30 sekund)

**Nie musisz drukować kartki, żeby odpowiedzieć na to pytanie.**

```
1. Weź moduł i linijkę.
2. Policz piny w JEDNYM rzędzie. Po prostu policz.
3. Zmierz odległość od środka pierwszego pinu do środka ostatniego.

   Jeśli 19 pinów: 18 × 2,54 = 45,72 mm
   Jeśli 15 pinów: 14 × 2,54 = 35,56 mm
   Jeśli 20 pinów: 19 × 2,54 = 48,26 mm
```

Rozstawy są **od siebie oddalone o 2,54 mm** — to za dużo, żeby pomylić.
Rozpiętość rzędu mierzy się łatwiej niż rozstaw między rzędami, bo oba końce
są w jednej linii.

**To jest szybsze i pewniejsze niż drukowanie.** Kartka jest potrzebna tylko
wtedy, gdy chcesz mieć pewność „na dotyk".

---

## PODSUMOWANIE

| Element | Status |
|---|---|
| Bundle v12 `verify` = complete history | ✅ |
| `af06c46` nadal w bundlu | ✅ |
| md5 płytki uniwersalnej `35f5757b…` | ✅ zgodne |
| md5 ZIP `f748495f…` | ✅ zgodne |
| **Skala 1:1, pasek 50,00 mm** | ✅ **PRAWDA** |
| Raster 2,54 i odstępy 22,86 / 25,40 | ✅ zgodne |
| **Liczba kółek w każdym rzędzie** | 🔴 **O JEDNO ZA MAŁO** |
| **Odpowiedź, jaką da kartka v1** | 🔴 **FAŁSZYWA („20" zamiast „A")** |
| Kartka v2 w repo | ✅ **poprawiona i zweryfikowana** |
