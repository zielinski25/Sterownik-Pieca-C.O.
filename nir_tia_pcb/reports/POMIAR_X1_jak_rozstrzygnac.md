# X1 — szerokość 28,5 mm nie rozstrzyga rozstawu rzędów

Data: 2026-12-11. Płytka główna nietknięta (`eff7b20`, md5 `80bc28cbb37024b6d4c14497dddf853d`), wariant 25,4 mm gotowy (`50ae25b`).

## 1. Co zmierzyłeś

**28,5 mm = szerokość laminatu (zewnętrzna krawędź–krawędź).** To inna wielkość niż
**rozstaw rzędów pinów** (środek pinu do środka pinu), a to właśnie on decyduje o footprints X1.

## 2. Dlaczego 28,5 mm samo nie wystarcza — dane z rysunków producentów

| Moduł | Laminat (szer. × dł.) | Rozstaw rzędów | Margines: (szer. − rozstaw) / 2 |
|---|---|---|---|
| Espressif **ESP32-DevKitC V4** (38-pin) | **27,94** × 48,26 mm | **25,4 mm** (1,0") | **1,27 mm** |
| **NodeMCU-32S** (38-pin, wąski klon) | 28,2 × 54,5 mm | **22,86 mm** (0,9") | 2,67 mm |
| „ESP32 38-Pin DevKit (Generic Clone)" | 27,94 × 48,26 mm | **25,4 mm** | 1,27 mm |
| Twoje **28,5 mm** przy 25,4 mm | — | 25,4 mm | **1,55 mm** ✔ możliwe |
| Twoje **28,5 mm** przy 22,86 mm | — | 22,86 mm | **2,82 mm** ✔ też możliwe |

Wniosek: oba warianty „pasują" do szerokości 28,5 mm (1,55 vs 2,82 mm marginesu). Dlatego
**nie przestawiam płytki na podstawie szerokości** — potrzebny jest pomiar rozstawu rzędów.

## 3. Trzy sposoby rozstrzygnięcia — od najpewniejszego

**A. Test na płytce stykowej (bez suwmiarki, rozstrzyga jednoznacznie).**
Raster płytki stykowej to dokładnie 2,54 mm. Wsadź moduł pinami w płytkę i policz **wolne otwory
między rzędami**:
- **22,86 mm** = 9 skoków po 2,54 → między rzędami zostaje **8 wolnych otworów**,
- **25,4 mm** = 10 skoków → zostaje **9 wolnych otworów**.
Różnica jest nie do pomylenia: 8 vs 9.

**B. Suwmiarka: środek pinu ↔ środek pinu w obu rzędach.**
- **22,86 mm** → zostaje płytka główna `6d1762e`/`eff7b20` (nic nie robimy),
- **25,40 mm** → bierzemy `arena/variant-25.4mm` (płytka `NIR_TIA_DRAFT_25.4mm.kicad_pcb`, DRC 0/0),
- **inny wynik** (np. 24 mm) → stop, nowy footprint i nowy wariant.

**C. Suwmiarka: krawędź laminatu ↔ środek pierwszego rzędu pinów.**
- **1,2–1,6 mm** → to DevKitC-owy rozstaw **25,4 mm**,
- **2,6–2,9 mm** → to wąski klon **22,86 mm**.
(Wygodne, bo mierzysz krótki odcinek przy krawędzi, a nie przez cały moduł.)

## 4. Co się stanie po Twoim wyniku

| Wynik | Działanie | Pliki |
|---|---|---|
| 22,86 mm | nic nie zmieniam, główna płytka zostaje | `NIR_TIA_DRAFT.kicad_pcb` (`eff7b20`), Gerbery v4 |
| 25,40 mm | wariant staje się płytką główną (fast-forward gałęzi lub merge), BOM bez zmian | `NIR_TIA_DRAFT_25.4mm.kicad_pcb`, `NIR_TIA_PCB_wariant_25.4mm_fe0ca64.zip` |
| inny | mierzymy dokładnie, poprawiam footprint, pełny przebieg: build → route → finalize → DRC → Gerbery | nowa gałąź |

Uwaga: przy 25,4 mm zmienia się **tylko** X1 (rzędy +2,54) oraz przesunięcia U3/R_LID z wariantu.
BOM v6.1, sieci i logika interlocku są identyczne w obu wariantach.

## 5. Źródła

- Espressif, wymiarowanie DevKitC V4 (`esp32_devkitc_v4_dimensions.dxf`): laminat 48,26 × 27,94 mm,
  2×19 pinów, **rzędy 25,4 mm**, rzędy 1,24/1,30 mm od długich krawędzi — cytowane m.in. w
  https://kapycad.com/en/academy/standards/esp32-and-microcontrollers oraz
  https://www.esp32.com/viewtopic.php?t=6046 (potwierdzenie 25,4 mm z plików gerber).
- „38-pin clones”: ten sam pinout i **25,4 mm**, a węższy NodeMCU-32S ma 22,86 mm —
  https://www.espboards.dev/esp32/esp32-38pin-devkit-generic/ , https://esp32.com/viewtopic.php?t=25326
- Tabela szerokości/rasterów klonów (28,0–28,5 mm szerokości przy 22,86 mm) —
  https://electricalflux.com/mcu-projects/esp32-dimensions-pcb-footprint-carrier-build
