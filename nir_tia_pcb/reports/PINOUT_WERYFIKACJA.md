# Weryfikacja pinoutów wobec datasheetów — 2026-12-11

Cel: DRC porównuje **sieci w pliku**, a nie zgodność footprintu z fizycznym
elementem. Zwarcie „wewnątrz elementu" (np. cewka przekaźnika na padach styków)
DRC nie wykryje. Ten dokument jest testem pinoutów wykonywanym poza DRC.

---

## 1. ESP32 DevKit 38-pin — ZGODNE, bez zmian

Źródło: **Espressif, ESP32-DevKitC V4 User Guide** (tabele J2 i J3) oraz
deepbluembedded.com: „With the antenna at the top, J2 is the left header and J3
the right one, and **pin 1 of each header is at the antenna end** (3V3 on J2,
GND on J3)".

Wniosek: **pad 20 leży naprzeciw pada 1** (oba na końcu antenowym). Tak jest
zbudowany `tools/gen_fp.py` (`pad(20+i, i*2.54, 22.86)`). Propozycja odwrócenia
drugiego rzędu (`(18-i)*2.54`) **została odrzucona** — postawiłaby GND na
pozycji CLK/GPIO6, czyli dokładnie ten bootloop, którego chcemy uniknąć.

| Pad w pliku | Header | Espressif (nazwa / GPIO) | Sieć w projekcie |
|---|---|---|---|
| X1.1 | J2-1 | 3V3 | VDD3V3 ✅ |
| X1.6 | J2-6 | IO35 | ALERT_RDY ✅ |
| X1.9 | J2-9 | IO25 | LED2_CTRL ✅ |
| X1.10 | J2-10 | IO26 | LED4_CTRL ✅ |
| X1.11 | J2-11 | IO27 | LED_OK ✅ |
| X1.12 | J2-12 | IO14 | LED_BLOKADA ✅ |
| X1.14 | J2-14 | GND | GND ✅ |
| X1.19 | J2-19 | 5V | VCC5 ✅ |
| X1.20 | J3-1 | GND | GND ✅ |
| X1.21 | J3-2 | IO23 | LED1_CTRL ✅ |
| X1.22 | J3-3 | IO22 | I2C_SCL ✅ |
| X1.25 | J3-6 | IO21 | I2C_SDA ✅ |
| X1.26 | J3-7 | GND | GND ✅ |
| X1.27 | J3-8 | IO19 | LASER_EN ✅ |
| X1.28 | J3-9 | IO18 | RESET_BTN ✅ |
| X1.29 | J3-10 | IO5 | LID_SW ✅ |
| X1.32 | J3-13 | IO4 | DS18B20_DATA ✅ |

Pozostałe 21 padów X1 celowo bez sieci (GPIO6–11 = flash, GPIO0/2/12/15 =
strapping, reszta wolna).

## 2. Przekaźnik K1 — BYŁ BŁĄD, NAPRAWIONY

Źródło: `Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C` (KiCad 9.0.2) —
rozmiary padów: **2 i 5 = 2,5 × 2,5 mm (wiertło 1,0)**; 1, 3, 4 = 3,0 × 3,0 mm
(wiertło 1,3). Dodatkowo symbol `SANYOU_SRD_Form_C`: blaszka styku spoczywa na
pinie **4** → 4 = NC, 3 = NO, 1 = COM.

| Pad | Funkcja | Wersja 7298e0c (BŁĄD) | Wersja teraz |
|---|---|---|---|
| K1.1 | COM | VCC5 | **LASER_RET** |
| K1.2 | cewka | INTERLOCK_LOOP | **VCC5** |
| K1.3 | NO | LASER_RET | **GND** |
| K1.4 | NC | GND | *nieużywany* |
| K1.5 | cewka | *nieużywany* | **INTERLOCK_LOOP** |

Skutek starej wersji: COM (1) był na VCC5, a NC (4) na GND → **zwarcie VCC5 do
GND przez styk w stanie spoczynku**; cewka miała podłączony tylko jeden koniec,
więc przekaźnik nigdy by nie zadziałał.

Stan teraz: `VCC5 → K1.2 [cewka] K1.5 → INTERLOCK_LOOP → S1 (N.C.) → S2 (N.C.) → GND`,
styk `K1.1 (COM) → K1.3 (NO) → GND` uziemia powrót lasera **tylko po zadziałaniu**.

## 3. Dioda gaszeniowa D5 — DODANA

`Diode_SMD:D_SOD-123`, 1N4148/LL4148. Katoda (pad 1) → **VCC5**, anoda
(pad 2) → **INTERLOCK_LOOP** (strona cewki zwierana przez S1/S2). Przy
rozwieraniu obwodu indukcyjność cewki podnosi potencjał węzła K1.5 powyżej
VCC5 — dioda przewodzi wtedy anoda→katoda i tłumi przepięcie na stykach S1/S2.

## 4. Pozostałe elementy — sprawdzone

| Element | Footprint | Uwaga |
|---|---|---|
| S3 (RESET) | `Button_Switch_THT:SW_PUSH_6mm` | **dwa pady „1" i dwa pady „2"** (tak zbudowany tact switch). S3.1 = RESET_BTN (oba pady), S3.2 = GND (oba pady) — to poprawne, nie jest to zwarcie. |
| U3 (ADS1115) | `NIR_TIA:ADS1115_MODULE` | pinout modułu HW-198: 1 VDD, 2 GND, 3 SCL, 4 SDA, 5 ADDR, 6 ALRT, 7 A0…10 A3 — zgodne z netlistą |
| D1–D4 (BPW34) | `OptoDevice:Osram_BPW34S-SMD` | 6 padów, 4 bez numeru (mocowanie) |
| U1/U2 (LMC6482) | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | 8 padów |

## 5. Czego ten test NIE obejmuje

- **Rozstaw rzędów X1 = 22,86 mm.** Jeśli Twój moduł ma 25,4 mm (0,9" vs 1,0"),
  gniazda nie wejdą — do zmierzenia suwmiarką.
- **SS-5GL** nie ma w projekcie.
- **Klucz LASER_EN** — brak tranzystora, GPIO19 idzie wprost na X6.1.
