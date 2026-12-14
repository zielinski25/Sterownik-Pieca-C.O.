# ZMIANA: ADS1115 JAKO MODUŁ Z ALLEGRO (nie goły układ)

**Data:** 2026-12-07
**Decyzja użytkownika:** ADS1115 kupowany jako **gotowy moduł z Allegro**, nie goły układ TSSOP-10.
**Wpływ:** netlista, footprint, placement, koszyk TME, wymiary płytki.

---

## 1. Co zostało zmienione w netliście

Plik `dokumentacja/netlist_TIA.kicad_net` — komponent U3:

| Parametr | PRZED | PO |
|---|---|---|
| Footprint | `Package_SO:TSSOP-10_3x3mm_P0.5mm` | `Connector_PinHeader_2.54mm:PinHeader_1x10_P2.54mm_Vertical` |
| Numeracja pinów | piny układu (1=ADDR … 10=SCL) | piny modułu (1=VDD … 10=A3) |

### Mapowanie pinów (TSSOP-10 → moduł 1×10)

| Funkcja | TSSOP-10 (goły) | Moduł 1×10 | Węzeł |
|---|---|---|---|
| VDD | 8 | **1** | VDD3V3 |
| GND | 3 | **2** | GND |
| SCL | 10 | **3** | I2C_SCL |
| SDA | 9 | **4** | I2C_SDA |
| ADDR | 1 | **5** | ADDR_GND |
| ALRT | 2 | **6** | (puste) |
| A0 (AIN0) | 4 | **7** | AIN1 |
| A1 (AIN1) | 5 | **8** | AIN2 |
| A2 (AIN2) | 6 | **9** | AIN3 |
| A3 (AIN3) | 7 | **10** | AIN4 |

**Uwaga krytyczna:** to NIE jest zwykłe przesunięcie numeracji. Kolejność jest zupełnie inna —
na module VDD jest pierwszy, na układzie VDD jest ósmy. Po zmianie sprawdzono,
że żaden pin U3 nie występuje w dwóch sieciach (brak zwarć).

---

## 2. Który moduł kupić

Standardowy moduł ADS1115 (HW-198 / ADS1115-M):

| Parametr | Wartość |
|---|---|
| Wymiary PCB | **27,5 × 17 mm** (są też 27 × 17 i 28 × 18) |
| Wyprowadzenia | goldpin **1×10**, raster 2,54 mm |
| Kolejność pinów | VDD, GND, SCL, SDA, ADDR, ALRT, A0, A1, A2, A3 |
| Zasilanie | 2,0–5,5 V |
| Pull-upy I2C | **10 kΩ wbudowane** na SDA/SCL |
| ADDR | 10 kΩ pull-down → domyślnie 0x48 |
| ALRT | 10 kΩ pull-up |
| Cena Allegro | ~15–25 zł |

### Konsekwencje wbudowanych pull-upów

Moduł ma **własne 10 kΩ** na SDA/SCL. W netliście są R11 i R12 (4,7 kΩ).
Po wlutowaniu modułu równolegle: 10 k ∥ 4,7 k = **3,2 kΩ** — za mało dla I²C przy 3,3 V.

**Rozwiązanie:** **NIE montować R11 i R12** (zostawić pady puste) — moduł ma swoje pull-upy.
Dotyczy to także 7 zwarć opisanych niżej: R11/R12 są zwarte w netliście, więc i tak nie działają.

---

## 3. Bilans miejsca — czy moduł wchodzi na 80 × 60 mm?

**Zapelnienie:** 38,9 % (1869 mm² z 4800 mm²) — **mieści się** (praktyczne maks. 55–65 %).

**ALE:** moduł 27,5 × 17 mm nie wchodzi w miejsce gołego TSSOP-10 (3×3 mm).
Potrzebny **nowy placement** — szczegóły w `dokumentacja/PLACEMENT_V2_MODUL_ADS1115.md`.

---

## 4. Zmiany w koszyku TME

### USUNĄĆ z koszyka
| Symbol | Powód |
|---|---|
| `ADS1115IDGSR` | kupowany jako moduł z Allegro — goły układ niepotrzebny |

### DODAĆ do koszyka (bo moduł jest na goldpinie, nie SMD)
| Symbol | Ilość | Po co |
|---|---|---|
| `ZL201-40G` (już jest) | — | złamać na: 10 (moduł U3) + 3 (X2) + 2+2 (X3, X6) = 17 pinów z 40 |
| Kondensator 100n 0603 | +2 | odsprzęganie VDD modułu — **UWAGA: moduł ma goldpin 2,54 mm, więc potrzebny 100n THT lub SMD przy padach** |

### R11, R12 — nie zamawiać osobno
Są już w pozycji `RC0805FR-074K7 x8` (R1-R4, R11-R13, R_LID).
**Nie montować R11 i R12** — moduł ma własne pull-upy 10 kΩ.

---

## 5. Co to zmienia w DRC / routingu

| Element | Zmiana |
|---|---|
| U3 footprint | 10 padów THT w rzędzie 2,54 mm zamiast 10 padów SMD 0,5 mm |
| Ścieżki AIN1-AIN4 | muszą dojść do goldpina modułu (dłuższe niż do TSSOP) |
| Ścieżki I2C | do pinów 3, 4 modułu |
| GND/VDD | moduł ma **ferryt bead** wbudowany w zasilanie (wg schematu HW-198) |
| Maska | goldpin THT — otwory 1,0 mm, annular ring 1,5 mm |

**Uwaga dla DRC:** goldpin 1×10 ma otwory 1,0 mm — to więcej niż minimum 0,3 mm,
więc nie narusza reguł. Ale odległość między padami 2,54 − 1,6 = 0,94 mm — OK przy 0,2 mm.

---

## 6. ⚠️ NADAL AKTUALNE — 7 zwarć w netliście (nie naprawione)

Zmiana U3 na moduł tego NIE naprawia:

| Ref | Sieć | Problem |
|---|---|---|
| R11 | I2C_SDA | oba piny w tej samej sieci |
| R12 | I2C_SCL | oba piny w tej samej sieci |
| R_LED1 | LED1_CTRL | oba piny w tej samej sieci |
| R_LED2 | LED2_CTRL | oba piny w tej samej sieci |
| R_LED4 | LED4_CTRL | oba piny w tej samej sieci |
| R_OK | LED_OK | oba piny w tej samej sieci |
| R_BLOKADA | LED_BLOKADA | oba piny w tej samej sieci |

Dodatkowo: `R10.2` występuje w dwóch sieciach (GND i ADDR_GND) — duplikat węzła.

**Te błędy blokują produkcję płytki** niezależnie od tego, czy ADC jest modułem, czy układem.

---

## 7. Podsumowanie decyzji

| # | Decyzja | Status |
|---|---|---|
| 1 | ADS1115 = moduł z Allegro (HW-198, 27,5 × 17 mm) | ✅ przyjęte |
| 2 | Netlista: footprint + numeracja pinów U3 zmienione | ✅ wykonane |
| 3 | Koszyk TME: usunąć ADS1115IDGSR | ⬜ do zrobienia |
| 4 | R11/R12: nie montować (moduł ma pull-upy) | ⬜ do zapisania w BOM |
| 5 | Placement v2 — moduł 27,5 × 17 mm | ⬜ do wykonania w .kicad_pcb |
| 6 | 7 zwarć rezystorów | ❌ nadal nie naprawione |
| 7 | R10.2 w dwóch sieciach | ❌ nadal nie naprawione |
