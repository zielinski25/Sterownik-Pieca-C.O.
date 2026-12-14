# NIR-TIA — checklista gotowości produkcyjnej (SEKCJA 4 zlecenia)

Płytka: `NIR_TIA_DRAFT.kicad_pcb` (KiCad 9.0.2) · obrys **100 × 70 mm** · 2 warstwy
Montaż: **moduły użytkownika** — ESP32 DevKit 38-pin (2×19) + ADS1115 (1×10), gniazda 2,54 mm
Data weryfikacji: 2026-12-10 · DRC: **0 naruszeń / 0 niepołączonych**

| # | Wymaganie | Status | Dowód / sposób sprawdzenia |
|---|-----------|--------|----------------------------|
| 1 | Naprawa netlisty interlocka — S1/S2/S3 szeregowo, styki N.C. | ✅ | `INTERLOCK_LOOP = {K1.2, S1.1}`, `IL_SEG2 = {S1.2, S2.1}`, `S2.2 = GND`; `reports/netlist_weryfikacja.txt` |
| 2 | S1.1 ≠ S2.1 (brak zwarcia styku), S1 nie z GPIO32 | ✅ | S1.1 wyłącznie w INTERLOCK_LOOP, brak X1.* w tej sieci |
| 3 | S3 — oba piny w sieciach | ✅ | S3.1 → RESET_BTN (X1.31), S3.2 → GND |
| 4 | Komponenty z footprintami | ✅ | **50 komponentów** + 4 otwory = 54 footprinty, **182 pady**; X1 = `ESP32_DEVKIT_38P` (2×19), U3 = `ADS1115_MODULE` (1×10) — patrz `reports/ZMIANY_moduly_2026-12-10.md` |
| 5 | Sieci nazwane (+ GND) | ✅ | **36 sieci**: ALERT_RDY (nowa), GND, VCC5, VDD3V3, V_BIAS, SUM1‑4, FB1‑4, AIN1‑4, I2C_SDA/SCL, DS18B20_DATA, LID_SW, RESET_BTN, INTERLOCK_LOOP, IL_SEG2, LASER_EN, LASER_RET, LED1/2/4_CTRL, LED1/2/4_A, LED_OK(_A), LED_BLOKADA(_A) |
| 6 | Min. ścieżka i odstęp 0.2 mm | ✅ | 618 ścieżek: 531 × 0.20 mm, 87 × 0.30 mm; DRC bez naruszeń `track_width`/`clearance` |
| 7 | Otwór min. 0.3 mm, annular min. 0.12 mm | ✅ | 60 przelotek ⌀0.60/0.30 mm (annular 0.15 mm); DRC bez `hole_size`/`annular_width` |
| 8 | SUM1–SUM4 ≤ 5–8 mm, bez płaszczyzny GND (wycięcie ≥ 3 mm) | ⚠️ CZĘŚCIOWO | Rozpiętość miedzi węzła: 4,8×5,5 · 6,2×5,7 · 4,8×5,5 · 6,2×5,7 mm — **mieści się** w 5–8 mm. Wycięcia GND na B.Cu: 10,8×11,5 · 12,2×11,7 · 10,8×11,5 · 12,2×11,7 mm (= bbox węzła + 3 mm). **ALE łączna długość miedzi netu SUM wynosi 12,4–14,6 mm — to NIE spełnia „≤ 8 mm", jeśli kryterium dotyczy całego netu.** Do decyzji. |
| 9 | Rf/Cf bezpośrednio OUT ↔ IN‑ | ✅ | R1‑R4 i C1‑C4 między `FBn` (OUT) i `SUM n` (IN‑), wspólny węzeł z U1/U2 |
| 10 | I²C + pull‑upy przy U3 | ✅ | SDA: X1.25 (IO21) – U3.4 – R11.2; SCL: X1.22 (IO22) – U3.3 – R12.2; R11.1/R12.1 → VDD3V3; ALRT: U3.6 – R14 – X1.6 (IO35) |
| 11 | V_BIAS do IN+ | ✅ | V_BIAS = {R9.2, R10.1, U1.3, U1.5, U2.3, U2.5} |
| 12 | LASER/INTERLOCK sprzętowo przez K1 | ✅ | Pinout K1 sprawdzony w bibliotece 9.0.2: **cewka = pady 2 i 5**, COM = 1, NO = 3, NC = 4. Tor: `VCC5 → K1.2 [cewka] K1.5 → INTERLOCK_LOOP → S1 (N.C.) → S2 (N.C.) → GND`; styk `X6.2 (LASER_RET) → K1.1 (COM) → K1.3 (NO) → GND`. **Dioda gaszeniowa D5 (1N4148) równolegle do cewki, katoda na VCC5.** K1.4 (NC) nieużywany. Patrz `reports/PINOUT_WERYFIKACJA.md`. |
| 13 | LED z rezystorami | ✅ | LED1/2/4, LED_OK, LED_BLOKADA — każda dioda ma własny rezystor (R_LED1/2/4, R_OK, R_BLOKADA) |
| 14 | Masa gwiazda + decoupling | ⚠️ CZĘŚCIOWO | Jest **jedna** strefa GND na B.Cu (wypełniona, `ZONE_FILLER`) i decoupling przy układach (C5/C6 przy U1/U2, C7 przy U3, C8 przy X1, C9 przy VCC5). **Nie ma jednak wydzielonego punktu gwiazdy ani podziału masa analogowa / cyfrowa** — wszystko schodzi się przez wspólną płaszczyznę. Do decyzji. |
| 15 | Żaden rezystor z oboma pinami w tej samej sieci | ✅ | kontrola programowa: lista pusta |
| 16 | DRC 0 naruszeń, 0 niepołączonych (wszystkie kategorie, także warnings) | ✅ | `kicad-cli pcb drc --severity-all --exit-code-violations` → kod 0; `reports/DRC_report.txt` |
| 17 | Weryfikacja Gerberów | ✅ | 10 plików Gerber (F/B Cu, maski, pasty, silkscreen, Edge.Cuts, mapa wierceń) + Excellon `.drl` + `.gbrjob`; nagłówki X2 (`%TF.FileFunction`), format 4.6, domknięte `M02*`; komplet w `gerbers/NIR_TIA_PCB_v2.zip` (13 plików, 75 563 B, `unzip -t` OK) |

## Pliki wynikowe

```
nir_tia_pcb/
├── NIR_TIA_DRAFT.kicad_pcb           # płytka po routingu i finalizacji (DRC 0/0)
├── gerbers/
│   ├── NIR_TIA_DRAFT-F_Cu.gtl        # + B_Cu.gbl, F/B_Mask.gts/gbs,
│   ├── NIR_TIA_DRAFT-F_Silkscreen.gto#   F/B_Paste.gtp/gbp, Edge_Cuts.gm1,
│   ├── NIR_TIA_DRAFT.drl             # Excellon (144 otwory)
│   ├── NIR_TIA_DRAFT-drl_map.gbr     # mapa wierceń
│   ├── NIR_TIA_DRAFT-job.gbrjob      # opis zadania (X2)
│   └── NIR_TIA_PCB_v2.zip            # komplet do zlecenia produkcji
└── reports/
    ├── DRC_report.txt                # pełny raport DRC (0/0)
    ├── ZMIANY_moduly_2026-12-10.md   # co zmieniono przy przejściu na moduły
    ├── gerber_warstwy.png            # render WSZYSTKICH warstw z plików Gerber
    ├── gerber/*.png                  # pojedyncze warstwy (9 plików)
    └── netlist_weryfikacja.txt       # netlista i kontrole funkcjonalne
```

## Jak odtworzyć wynik

```bash
cd nir_tia_pcb/tools
bash run_all.sh         # build → routing własny → freerouting → finalizacja → DRC
# finalizacja jest dwuetapowa (KiCad 9 unieważnia wskaźniki SWIG po Remove()):
STAGE=1 ZONE=0 python3 finalize.py && STAGE=2 STITCH=0 ZONE=1 python3 finalize.py
```

Wymagania: KiCad 9.0.2 (`kicad-cli`, moduł `pcbnew`) oraz freerouting 2.6.0
(`freerouting-2.6.0-linux-x64`, ścieżka w `run_all.sh`). Routing analogowy
(SUM/FB/AIN/V_BIAS) i obwód interlocka prowadzi router własny (`route_pcb.py`),
resztę domyka freerouting przez DSN/SES — jego ścieżki nie naruszają węzłów SUM
(obszary keepout są zdefiniowane w płytce).
