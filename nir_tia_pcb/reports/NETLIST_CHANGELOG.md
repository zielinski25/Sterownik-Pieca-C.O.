# NETLIST_CHANGELOG — historia zmian modelu (`tools/design.py`)

Plik istnieje, bo odsyła do niego docstring `design.py`. Każda zmiana topologii
ma tu wpis: data, commit, co się zmieniło i **dlaczego**.

## 2026-12-14 — RUNDA A: sterownik prądu lasera (commit `9727716`, poprawka `D6` po nim)

**Dodane elementy (13 refdes).** `U4` LMC6482 (pętla), `Q2` 2N7002 (wykonawczy),
`Q4` AO3401A (klucz high-side), `D6` TL431BIDBZR (odniesienie), `R_FEED` 680 Ω,
`R_SENSE1/2` 15 Ω 2512, `R_REF1/2` 1 kΩ, `R_PU_Q4` 100 kΩ, `C_REF` 100 nF,
`R_G2` 100 Ω, `R_PD` 10 kΩ. `Q1` → `Q3` (ta sama rola, nowa nazwa).

**Zmienione.** `X6` `PinHeader_1x02` → `PinHeader_1x04`: 1 = `LASER_AN` (= `VCC5`),
2 = `LASER_K`, 3 = `PD_MON`, 4 = `GND`. `X1.13` wychodzi z `NC_PINS` i wchodzi do
`PD_MON`. `K1.3` wychodzi z `GND` do `LASER_SW` (dren `Q2`). `LASER_DRV` znika,
`LASER_RET` → `LASER_K`.

**Nowe sieci (11).** `LASER_K`, `LASER_SW`, `SENSE_TOP`, `SENSE_MID`, `U4_OUT`,
`GATE2`, `REF_GATE`, `REF_SUP`, `REF_2V5`, `REF_1V25`, `PD_MON`.

**Dlaczego `R_SENSE` = 2 × 15 Ω w 2512, a nie jeden 30 Ω:** praca normalna to
51,9 mW razem (26 mW na sztukę). Przypadek obliczeniowy to **zwarcie `Q2`**:
109,7 mA → 361 mW razem, **181 mW na sztukę**. Dla 2512 (500 mW) to 36 %;
jeden rezystor 30 Ω dostałby 361 mW = **72 %**. Liczba sieci nie jest celem —
zapas w awarii jest.

**Dlaczego `Q2` = Nexperia:** przy 109,7 mA `ID` max to 300 mA (37 %); onsemi ma
115 mA → **95 %, bez zapasu**, a jest najtańszy w TME — dlatego typ jest w BOM.

**Poprawka `D6` (po przeglądzie v20):** początkowo piny były w numeracji
**TL432** (1 = REF, 2 = ANODE, 3 = CATHODE). Nota TI SLVS543S Rev. S, Tab. 5-1,
kolumna „PIN TL431x DBZ" podaje **CATHODE 1, REF 2, ANODE 3**. Poprawione trzy
podmiany; kontrola w `PINOUT_OCZEKIWANY` pilnuje, żeby nie wróciło.
