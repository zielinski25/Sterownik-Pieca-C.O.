# ZMIANA: ESP32 JAKO PŁYTKA DEVKIT 38-PIN (z AliExpress)

**Data:** 2026-12-07
**Decyzja użytkownika:** ESP32 kupiony jako **gotowa płytka DevKit 38-pin** (moduł WROOM-32 na płytce z USB, AMS1117, przyciskami).
**Wpływ:** netlista X1, footprint, placement, BOM, **zasilanie 3,3 V — duża zmiana na plus**.

---

## 1. Co to za płytka

| Parametr | Wartość |
|---|---|
| Nazwa | ESP32 DevKit V1 / DevKitC 38-pin (klon, AliExpress) |
| Wymiary | **54,4 × 27,9 mm** (klony: 48,3 × 27,9 mm) |
| Wyprowadzenia | **2 × 19 pinów**, raster 2,54 mm |
| Rozstaw rzędów | **25,4 mm** (1 cal) — UWAGA: szerszy niż moduł WROOM |
| Zasilanie | 5 V przez USB micro / pin `5V` (VIN) |
| Stabilizator | **AMS1117-3.3 na płytce** — 800 mA (praktycznie 300–400 mA) |
| Logika | 3,3 V — **piny NIE są 5 V tolerant** |
| Wysokość | ~11 mm z goldpinami |

---

## 2. ⭐ NAJWAŻNIEJSZE: stabilizator 3,3 V jest już na płytce

Wcześniej stwierdziłem, że **brakuje stabilizatora 3,3 V** — sieć VDD3V3 nie miała źródła.
**DevKit ma AMS1117-3.3 wbudowany i wyprowadzony na pin `3V3` (pin 1).**

| Konsekwencja | Status |
|---|---|
| LD1117S33CTR z koszyka TME | ❌ **NIE POTRZEBNY — usunąć z koszyka** |
| 2× elektrolit 10 µF na wyjście LD1117 | ❌ niepotrzebne |
| Sieć VDD3V3 | ✅ zasilana z pin 1 DevKitu |
| Obciążalność 3,3 V | ⚠️ 300–400 mA realnie (nie 800) |

**Budżet prądowy 3,3 V:**
- ESP32 w transmisji WiFi: ~250 mA (skoki)
- ADS1115 moduł: ~0,2 mA
- DS18B20: ~1,5 mA
- BPW34 ×4: 0
- LED sygnalizacyjne: 5 × 5 mA = 25 mA
- **Razem: ~280 mA** — mieści się, ale **bez zapasu**

⚠️ LED-y IR X4/X5/X7 (jeśli zasilane z 3,3 V) **nie mogą** iść z tego samego źródła —
GPIO daje max 12 mA, a diody IR potrzebują więcej. To już jest osobny problem (patrz niżej).

---

## 3. Zmiany w netliście

Plik `dokumentacja/netlist_TIA.kicad_net` — komponent X1:

| Parametr | PRZED | PO |
|---|---|---|
| Value | `ESP32-WROOM` | `ESP32-DevKit-38pin` |
| Footprint | `Module:ESP32-WROOM-32` | `Connector_PinSocket_2.54mm:PinSocket_1x19_P2.54mm_Vertical` |

### Mapowanie pinów (WROOM → DevKit 38-pin)

| Funkcja | Stary pin | Nowy pin DevKit | Numer GPIO |
|---|---|---|---|
| GND | 1 | **14, 20, 26** | — |
| 5 V (VIN) | 2 | **19** | — |
| 3V3 | 3 | **1** | — |
| I2C SDA | 4 | **25** | GPIO21 |
| I2C SCL | 5 | **22** | GPIO22 |
| LED1_CTRL (880 nm) | 6 | **9** | GPIO25 |
| LED2_CTRL (940 nm) | 7 | **10** | GPIO26 |
| LASER_EN (975 nm) | 8 | **11** | GPIO27 |
| LED4_CTRL (1050 nm) | 9 | **12** | GPIO14 |
| DS18B20_DATA | 10 | **32** | GPIO4 |
| LID_SW (klapka) | 11 | **7** | GPIO32 |
| LED_OK | 12 | **31** | GPIO16 (nowy wybór) |
| LED_BLOKADA | 13 | **30** | GPIO17 (nowy wybór) |

**Uwaga:** LED_OK i LED_BLOKADA nie miały przypisanego GPIO (było „ESP32 GPIO").
Wybrałem **GPIO16 i GPIO17** — wolne, nie-strappingowe, output-capable, nie zajęte przez flash.

**Sprawdzone po zmianie:** nawiasy 980/980, żaden pin X1 nie występuje w dwóch sieciach.

---

## 4. ⚠️ Piny, których NIE WOLNO używać na DevKit 38-pin

Płytka 38-pin wyprowadza **6 pinów podłączonych do flash** — użycie ich = crash przy starcie:

| Pin | Etykieta | GPIO | Status |
|---|---|---|---|
| 16 | SD2 | GPIO9 | ❌ flash |
| 17 | SD3 | GPIO10 | ❌ flash |
| 18 | CMD | GPIO11 | ❌ flash |
| 36 | SD1 | GPIO8 | ❌ flash |
| 37 | SD0 | GPIO7 | ❌ flash |
| 38 | CLK | GPIO6 | ❌ flash |

**Nigdy nie podłączaj tam niczego** — nawet diody sygnalizacyjnej.

### Piny strapping (uważać przy starcie)
- GPIO0 (pin 33) — BOOT, LOW = tryb flashowania
- GPIO2 (pin 34) — musi być LOW lub floating
- GPIO12 (pin 13) — **HIGH przy starcie = płytka nie wstanie** (wybór napięcia flash)
- GPIO15 (pin 35) — HIGH wycisza log startowy

### Piny input-only (bez pull-upów)
GPIO34, 35, 36 (VP), 39 (VN) — nie mogą sterować niczym.

---

## 5. Bilans miejsca — poważny problem

| Element | Wymiary | Powierzchnia |
|---|---|---|
| X1 DevKit 38-pin | 54,4 × 27,9 | **1518 mm²** |
| U3 ADS1115 moduł | 27,5 × 17,0 | 468 mm² |
| K1 przekaźnik | 19,0 × 15,5 | 294 mm² |
| S1/S2/S4 SS-5GL | 19,8 × 6,4 ×3 | 380 mm² |
| reszta (BPW34, LMC6482, R/C) | — | 242 mm² |
| **RAZEM** | | **2902 mm²** |
| **Płytka 80 × 60** | | **4800 mm²** |
| **Zapełnienie** | | **60 %** |

**60 % to górna granica** dla dwustronnej płytki THT+SMD. Fizycznie się mieści,
ale routing będzie bardzo ciasny — zwłaszcza że DevKit zajmuje **prawie połowę płytki**.

### Problemy mechaniczne

1. **DevKit jest wysoki (~11 mm z goldpinami)** — obudowa musi to pomieścić.
2. **Trzeba zapewnić dostęp do USB micro** — wylot na krawędzi płytki.
3. **Przyciski BOOT i EN** muszą być dostępne (do flashowania firmware).
4. **Rozstaw rzędów 25,4 mm** — potrzebne **2 gniazda 1×19** (PinSocket), nie goldpiny.
5. DevKit wystaje **ponad płytkę** na wysokość, więc obudowa rośnie.

### Rekomendacja

**Zwiększyć płytkę do 100 × 70 mm** — zapelnienie spadnie do 41 %, routing będzie realny.

---

## 6. Zmiany w koszyku TME

### USUNĄĆ
| Symbol | Powód |
|---|---|
| `LD1117S33CTR` | DevKit ma własny AMS1117-3.3 |
| `ESP32-WROOM-32E` | kupiony jako DevKit na AliExpress |

### DODAĆ
| Symbol | Ilość | Po co |
|---|---|---|
| `ZL262-19SG` lub `PinSocket_1x19` | **2** | gniazda żeńskie 1×19 pod DevKit (rozstaw 25,4 mm) |

Jeśli w TME nie ma 1×19 — kup **2× `ZL262-20SG`** (1×20) i obetnij jeden pin.

### Bez zmian
Wszystkie rezystory, kondensatory, BPW34, SS-5GL, LED — zostają.

---

## 7. Co to oznacza dla 7 zwarć rezystorów

**Nic się nie zmienia** — nadal nie naprawione:

| Ref | Sieć | Problem |
|---|---|---|
| R11 | I2C_SDA | oba piny w tej samej sieci |
| R12 | I2C_SCL | oba piny w tej samej sieci |
| R_LED1 | LED1_CTRL | oba piny w tej samej sieci |
| R_LED2 | LED2_CTRL | oba piny w tej samej sieci |
| R_LED4 | LED4_CTRL | oba piny w tej samej sieci |
| R_OK | LED_OK | oba piny w tej samej sieci |
| R_BLOKADA | LED_BLOKADA | oba piny w tej samej sieci |

Plus `R10.2` w dwóch sieciach (GND i ADDR_GND).

**Uwaga:** skoro DevKit ma własne pull-upy? **NIE** — DevKit **nie ma** pull-upów I2C.
Więc **R11 i R12 są potrzebne** (inaczej niż przy module ADS1115, który ma swoje 10 kΩ).
Ale moduł ADS1115 **też** ma 10 kΩ. Razem z R11/R12 (4,7 k) = 3,2 kΩ — za mało.
**Rozwiązanie: nie montować R11/R12** (moduł ADS ma swoje).

---

## 8. Podsumowanie decyzji

| # | Decyzja | Status |
|---|---|---|
| 1 | ESP32 = DevKit 38-pin z AliExpress | ✅ przyjęte |
| 2 | Netlista: X1 footprint + 13 pinów przepisane | ✅ wykonane |
| 3 | Stabilizator 3,3 V — zbędny (DevKit ma AMS1117) | ✅ usunąć z koszyka |
| 4 | Płytka 80×60 → **rekomendacja 100×70** | ⬜ decyzja |
| 5 | Gniazda 1×19 ×2 zamiast goldpinów | ⬜ do koszyka |
| 6 | 7 zwarć rezystorów | ❌ nadal nie naprawione |
| 7 | R10.2 w dwóch sieciach | ❌ nadal nie naprawione |
