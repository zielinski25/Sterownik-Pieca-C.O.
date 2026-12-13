# DECYZJA ZAMKNIĘTA — moduł 30-pin, 15 pinów w rzędzie

**Data:** 2026-12-07

## Ustalone (odczyt sitodruku przez użytkownika, wcześniej)

```
LEWY  (od USB): VIN GND D13 D12 D14 D27 D26 D25 D33 D32 D35 D34 VN VP EN   = 15
PRAWY (od USB): 3V3 GND D15 D2  D4  D16 D17 D5  D18 D19 D21 RX0 TX0 D22 D23 = 15
```

**15 pinów w rzędzie. Razem 30. Kanon 15/15.**

## Pomiar rozstawu rzędów

**25,40 mm** (suwmiarka; wewn. 24,75 / zewn. 26,40 / pin 0,80).

## Co z tego wynika

Płytka **30-pin `d67c047` / `281575e`** (`arena/variant-30pin`):

```
X1 = ESP32_DEVKIT_30P @ (145, 108)
  rząd L  y = 0,00   : pady 1–15   (VIN … EN)
  rząd R  y = 22,86  : pady 16–30  (3V3 … D23)
  rząd R  y = 25,40  : pady 16–30  (identyczne)
```

Moduł siada w **rząd L + rząd y = 25,40**. Rząd 22,86 zostaje pusty.
**Płytka pasuje bez żadnych zmian.**

## Status: GOTOWE DO ZAMÓWIENIA

| Element | Wartość |
|---|---|
| Płytka | `NIR_TIA_DRAFT_30PIN.kicad_pcb`, md5 `963579866a86c3bb86f9603278bdd4a6` |
| Gerbery | `NIR_TIA_PCB_30pin.zip`, 61 566 B, 12 plików, 147 otworów |
| DRC | `DRC_report_30PIN.txt` — 0 naruszeń / 0 niepodłączonych |
| Obrys | 100,00 × 70,00 mm |

## Jedyne otwarte przed złożeniem zamówienia

**X6 (wyjście lasera) nie ma tranzystora.**

```
design.py:  "LASER_EN": ["X1.25", "X6.1"]   ← GPIO19 wprost na złącze
            "LASER_RET": ["X6.2", "K1.1"]
```

GPIO19 daje ≤12 mA. Laser potrzebuje ~300 mA. **Bez drivera pin ulegnie
uszkodzeniu przy pierwszym włączeniu.**

Raport `WARIANT_30PIN.md` §3 twierdzi „bramka 2N7002 (tor EN)" — **nieprawda,
tranzystora nie ma w projekcie.**

**Do zrobienia przed zamówieniem:** dodać 2N7002 (SOT-23) między GPIO19
a X6.1, albo potwierdzić, że laser ma własny driver i X6 to tylko sygnał.

## Wycofane wątpliwości

- „czy 19, 15 czy 20 pinów" — **zamknięte: 15.** Odczyt sitodruku rozstrzygnął.
- „czy moduł 38-pin" — **nie.** To moduł 30-pin, 2×15.
