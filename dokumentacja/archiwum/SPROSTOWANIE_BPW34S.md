# SPROSTOWANIE — MÓJ ZARZUT „D1–D4 BŁĄD KRYTYCZNY" BYŁ FAŁSZYWY

**Data:** 2026-12-07
**Dotyczy:** `dokumentacja/WERYFIKACJA_BOM_v6_I_WARIANTU.md`, Część 3 i Część 6
**Status:** **WYCOFUJĘ ZARZUT W CAŁOŚCI**

---

## Co twierdziłem

> Footprint `Osram_BPW34S-SMD` ma rozstaw **6,10 mm** zamiast **5,08 mm**.
> Nota Osram: `5.08 (0.200) spacing`. Fotodioda **nie wlutuje się**.
> Błąd krytyczny w obu gałęziach.

## Dlaczego to nieprawda

Kazałeś mi oprzeć się na **datsheetach**. Sięgnąłem do noty **Osram BPW 34 S**
wersja 1.7 (2021-05-26) i tam, na stronie z rysunkami, jest sekcja:

### `4) Recommended Solder Pad`

```
foot print (Cu 1.4 mm) : 4.7  |  1.4  |  1.4  |  2
solder mask   (1.5 mm) : 4.6  |  1.5  |  1.5  |  2.1
solder stencil (1.3 mm): 4.8  |  1.3  |  1.3  |  1.1
```

Footprint w płytce ma środki padów w **±3,05 mm**, czyli **rozstaw 6,10 mm**.

**Sprawdzenie — odstęp wewnętrzny = rozstaw − szerokość:**

| Warstwa | Szerokość | 6,10 − szer. | Datsheet | |
|---|---|---|---|---|
| `foot print` (Cu) | 1,4 | **4,70** | **4,7** | ✅ |
| `solder mask` | 1,5 | **4,60** | **4,6** | ✅ |
| `solder stencil` | 1,3 | **4,80** | **4,8** | ✅ |

**Trzy niezależne trafienia.** To nie przypadek — **6,10 mm to wartość zalecana przez Osrama.**

### Asymetria padów też jest poprawna

| Pad | Płytka | Datsheet (maska → miedź) |
|---|---|---|
| 1 | 1,4 × **2,0** | 2,1 → **2,0** ✅ |
| 2 | 1,4 × **1,2** | 1,3 → **1,2** ✅ |

Pady **muszą** być różne — tak wynika z rysunku. „Asymetria = błąd" było moim wymysłem.

### Skąd wziąłem 5,08 mm

`5.08 (0.200) spacing` to rysunek **BPW 34 — wersji THT**. Wziąłem wymiar
z niewłaściwego wariantu produktu i zastosowałem do wersji SMD.

Do tego footprint KiCad `Osram_SMD-DIL2_4.5x4.0mm` (pady @ ±2,54) **nie jest dla BPW 34 S** —
jego `descr` brzmi tylko „PhotoDiode, plastic SMD DIL, 4.5x4mm", bez odniesienia do noty BPW 34 S.
Ja go dopasowałem po wyglądzie, nie po źródle. **Błąd dopasowania z mojej strony.**

---

## Co pozostaje prawdą z tego zarzutu

**Jedna rzecz — i to drobna, nie krytyczna:**

Pady `""` (bez numeru) na warstwach `F.Paste` / `F.Mask` w tym footprincie są
**nietypowe**, ale **odpowiadają zaleceniom Osrama** co do rozmiaru:
maska 1,5 × 2,1 / 1,3 i stencil 1,3 × 1,9 / 1,1 — zgodne z tabelą wyżej.

Pad miedziany (`F.Cu`) nie ma `F.Paste` w `layers` — pasta pochodzi z osobnego
pseudo-pada. To **styl zapisu po konwersji z KiCad 5**, stosowany w tej bibliotece.
**Nie blokuje montażu.** Fabrykat dostaje maskę i pastę w prawidłowych wymiarach.

**Czy footprint da się polutować? TAK.** Wymiary zgadzają się z datsheetem co do 0,1 mm.

---

## Czy `Osram_BPW34S-SMD` to oficjalny footprint KiCad?

Sprawdziłem — i tu jest niuans wart odnotowania:

| Źródło | Jest plik? |
|---|---|
| `KiCad/kicad-footprints` master | ❌ **nie ma** (jest `Osram_SMD-DIL2_4.5x4.0mm`) |
| `KiCad/kicad-footprints` tagi 5.0.2 … 5.1.7 | ❌ nie ma |
| `gh api commits?path=…` w oficjalnym repo | **pusto** — plik nigdy tam nie był |
| Fork `nmsmith22389/kicad-footprints` | ✅ jest, `(version 20241229)` |
| Fork `harrybraviner/kicad-footprints` | ✅ jest |
| `timbk/BetaBoard` (`_hole` variant) | ✅ pady **±3,05**, identyczne |
| `Viva-la-Insomnia/OSHW-Smartwatch` (`BPW34S.kicad_mod`) | ✅ pady **−3,2 / +2,9**, rozstaw **6,10** |

**Wniosek:** nazwa nie jest w oficjalnej bibliotece, ale **wymiary są poprawne**
i potwierdzone niezależnie w trzech osobnych projektach. To najpewniej footprint
z biblioteki społecznościowej albo ze starszego wydania — **nie jest wymyślony przez AI**.

**Ważne:** mój poprzedni wniosek „nazwa została wymyślona, generator zrobił fallback"
**też był błędny.** Footprint jest prawdziwy, wymiary prawdziwe.

---

## Czego to NIE unieważnia

Poprawne pozostają:

- ✅ **S3 = SKHHALA010** — potwierdzone niezależnie (KiCad + nota ALPS `6.5 / 4.5`)
- ✅ **Wariant 25,4 mm** — 19+19 otworów w DRL, 25,40 mm
- ✅ **`DRC_report.txt` wariantu = kopia z głównej** — timestamp `12:54:38` vs commit `13:41:18`
- ✅ **BOM v6 = commit `69fd64a`** — `cmp` identyczne
- ⚠️ **Zawyżenie „OK" w BOM** — 22 wiersze deklarowane, 7 realnie sprawdzonych
  (`TSHF5410`, `TSAL6400` nie ma w pliku źródeł)
- ⚠️ **Nagłówek Sekcji A „16 pozycji"** — lista ma 23

**Usunięte:** zarzut o D1–D4. **Płytka nie ma błędu w fotodiodach.**

---

## Wniosek metodologiczny — dlaczego datsheety ratują

Ten zarzut **przeszedłby** wcześniej, bo:
1. wyglądał wiarygodnie (dwie liczby, dwie różne wartości),
2. miał „źródło" (nota Osram — tylko że dotyczyła innego wariantu produktu),
3. DRC go nie łapało (pady bez sieci).

**Powstrzymało go dopiero sięgnięcie do właściwej sekcji datsheetu.**
Twoja decyzja „opieraj się na datsheetach" **zadziałała dokładnie tak, jak miała** —
ale zadziałała **przeciwko mnie**, nie przeciwko AI.

To pierwszy raz, kiedy sprawdzenie datsheetu obaliło **mój** zarzut, a nie zarzut AI.
