# REJESTR DATASHEETÓW — lista BOM v6

**Data:** 2026-12-07
**Zasada:** wymiary i parametry **wyłącznie z datsheetu producenta**, nie z opisów sklepowych.
**Uwaga o dostępie:** sandbox ma dostęp sieciowy tylko do `github.com`, `codeload.github.com`,
`api.github.com`, `registry.npmjs.org`, `pypi.org`, `files.pythonhosted.org`.
`curl` do `tme.eu`, `vishay.com`, `look.ams-osram.com`, `tech.alpsalpine.com` — **nie działa** (SSL).
Treść datsheetów czytałem przez narzędzie do pobierania stron i przez modele EasyEDA w repo `LCSC` na GitHubie.

Legenda: ✅ zweryfikowane na datsheecie · ⚠️ rozbieżność wymagająca decyzji · ❓ brak datsheetu

---

## 1. U1, U2 — LMC6482AIMX/NOPB (2 szt.)

| | |
|---|---|
| Datsheet | TI SNOSA67 — *LMC6482 CMOS Dual Rail-To-Rail Input and Output Operational Amplifier* |
| Obudowa | SOIC-8 (NOPB = "no lead (Pb)", **nie** oznacza obudowy) |
| Wymiary | 4,9 × 3,9 mm, raster 1,27 mm (SOIC-8 wąski) |
| Piny | 1=OUT A, 2=IN A−, 3=IN A+, 4=V−, 5=IN B+, 6=IN B−, 7=OUT B, 8=V+ |
| Płytka | `SOIC-8_3.9x4.9mm_P1.27mm` — **zgodne** ✅ |
| BOM | `LMC6482AIMX/NOPB` — **zgodne** ✅ |

**Uwaga:** pole `Value` na płytce brzmi `LMC6482AIN` (to wariant **PDIP-8**).
Footprint jest SOIC — czyli **płytka jest dobra, tekst mylący**. Poprawić Value.

---

## 2. D1–D4 — BPW34S / ams OSRAM BPW 34 S (4 szt.)

| | |
|---|---|
| Datsheet | Osram **BPW 34 S**, wersja **1.7 (2021-05-26)**, `look.ams-osram.com/m/1f206a499ac1f0b2/original/BPW-34-S.pdf` |
| Obudowa | DIL SMT, przezroczysty epoxy, 4,5 × 4,0 × 1,2 mm |
| Krzem | 2,65 × 2,65 mm, 7,02 mm² |
| **Recommended Solder Pad** | patrz tabela niżej |

### Sekcja `4) Recommended Solder Pad` — liczby z rysunku

```
foot print (Cu)  : 4.7  |  1.4  |  1.4  |  2
solder mask      : 4.6  |  1.5  |  1.5  |  2.1
solder stencil   : 4.8  |  1.3  |  1.3  |  1.1
```

### Weryfikacja footprintu płytki

Footprint `Osram_BPW34S-SMD` ma środki padów w **±3,05 mm** → **rozstaw 6,10 mm**.
Odstęp wewnętrzny = rozstaw − szerokość:

| Warstwa | 6,10 − szer. | Datsheet | |
|---|---|---|---|
| `foot print` (Cu, 1,4) | **4,70** | **4,7** | ✅ |
| `solder mask` (1,5) | **4,60** | **4,6** | ✅ |
| `solder stencil` (1,3) | **4,80** | **4,8** | ✅ |

**Trzy niezależne trafienia. Footprint jest POPRAWNY.** ✅

**Asymetria padów jest zamierzona:** datsheet podaje maski `2,1` i `1,3` →
miedź `2,0` i `1,2` — dokładnie jak `pad 1 = 1,4×2,0` i `pad 2 = 1,4×1,2` w płytce.

### ⚠️ Niuans godny odnotowania

Nazwa `Osram_BPW34S-SMD` **nie występuje** w oficjalnej bibliotece `KiCad/kicad-footprints`
(sprawdzone: master, tagi 5.0.2–5.1.7, historia pliku — pustka). Jest natomiast w:
- forkach `kicad-footprints` (`nmsmith22389`, `harrybraviner`) — `(version 20241229)`
- `timbk/BetaBoard` → `Osram_BPW34S-SMD_hole` — pady **±3,05**, identyczne
- `Viva-la-Insomnia/OSHW-Smartwatch` → `BPW34S.kicad_mod` — pady **−3,2 / +2,9**, rozstaw **6,10**

**Wniosek:** footprint nie jest oficjalny KiCad, ale **wymiary są prawdziwe i potwierdzone
niezależnie w trzech projektach**. Nie jest wymyślony. **Nie blokuje produkcji.**

### Parametry elektryczne (do weryfikacji toru TIA)

| Parametr | Wartość |
|---|---|
| Zakres czułości λ₁₀% | 420 … 1120 nm |
| Maksimum czułości | 920 nm |
| Czułość wzgl. przy **880 nm** | ~95 % |
| Czułość wzgl. przy **940 nm** | ~99 % |
| Czułość wzgl. przy **1050 nm** | **55 %** |
| Ciemny prąd I_R (V_R=10 V) | typ. 2 nA, max 30 nA |
| Pojemność C₀ (V_R=0) | 72 pF |
| Napięcie wsteczne max | 32 V |
| Kąt połówkowy | 60° |

**Ważne dla projektu:** BPW34S **dobrze widzi 1050 nm (55 %)**. Czyli kanał 4
z laserem 1050 nm na X6 ma sens — fotodioda go wykryje.

---

## 3. K1 — Songle SRD-05VDC-SL-C (1 szt.) ⚠️ ROZBIEŻNOŚĆ DO DECYZJI

| | |
|---|---|
| Datsheet | Songle **SRD** series (sekcja 3–7: Ordering / Rating / Dimension / Drilling / Coil Data) |
| Obudowa | 5 pinów THT, SPDT / 1 Form C, sealed |
| Cewka | 5 VDC, **71,4 mA**, 70 Ω, 0,36 W |
| Styki | 10 A / 250 VAC (Form C: 7 A / 240 VAC), 10 A / 28 VDC |

### Reguła rozpoznawania cewki — POTWIERDZONA

Datsheet Songle (sekcja `DIMENSION` / `DRILLING`) + footprint KiCad:

| Pad | Położenie | Rozmiar | Rola |
|---|---|---|---|
| 1 | (0; 0) | **3,0 × 3,0** | COM (styk) |
| 2 | (1,95; 6,05) | **2,5 × 2,5** | **cewka** |
| 3 | (14,15; 6,05) | **3,0 × 3,0** | NO (styk) |
| 4 | (14,2; −6,0) | **3,0 × 3,0** | NC (styk) |
| 5 | (1,95; −5,95) | **2,5 × 2,5** | **cewka** |

**Footprint płytki = oficjalny `Relay_SPDT_SANYOU_SRD_Series_Form_C` co do 0,01 mm**
(pady, rozmiary, wiertła). ✅ **Reguła „2/5 cienkie = cewka" obowiązuje i jest potwierdzona.**

### ⚠️ ROZBIEŻNOŚĆ: który pad to NO, a który NC

Footprint KiCad ma pady **1 i 3 po tej samej stronie (y = +6,05)**, a **4 po przeciwnej (y = −6,0)**.

Z noty Songle (rysunek `WIRING DIAGRAM`, układ pinów przy patrzeniu od dołu):
```
   1  ─────┐
           │  COM
   2       │  ── cewka
   3  ─────┘  styk
   4          styk
   5          ── cewka
```

**Czego nie potwierdziłem:** czy na rysunku Songle pin **3 = NO**, czy **NC**.
Rysunek w datsheecie jest grafiką, której nie odczytałem wiarygodnie
(tekst PDF nie zawiera opisu „NO"/"NC" przy numerach).

**Dlaczego to ma znaczenie:** w płytce
```
K1.1 (COM) = LASER_RET      K1.3 (NO) = GND      K1.4 (NC) = wolny
```
Jeśli w rzeczywistości **3 = NC**, to przy zadziałaniu cewki styk 1–3 się **rozewrze**,
a laser **zgaśnie** zamiast się zaświecić. Logika odwrócona — funkcjonalnie złe,
choć **bezpieczne** (laser nie świeci bez interlocku w żadnym wariancie).

**Do zrobienia przy montażu:** multimetr, 10 sekund — sprawdzić przejście 1–3 i 1–4
w spoczynku i po podaniu 5 V na cewkę.

**Uwaga dodatkowa z datsheetu:** uderzeniowy prąd cewki 71,4 mA jest zgodny
z wcześniejszymi obliczeniami — D5 (1N4148, 200 mA) ma 2,8× zapas. ✅

---

## 4. X4 — TSHF5410 (1 szt.)

| | |
|---|---|
| Datsheet | Vishay **TSHF5410**, Rev. 1.8, 17-Mar-2025, Doc. 81303 |
| Obudowa | T-1¾ (Ø 5 mm), przezroczysty plastik, **leads with stand-off** |
| Raster wyprowadzeń | **2,54 mm** ✅ |
| Wymiary | Ø 5,0 ± 0,15 · Ø 5,8 ± 0,15 (kołnierz) · wysokość 8,7 mm · wyprowadzenia 34,3 mm |
| λp | **890 nm** |
| Kąt połówkowy | **± 27°** |
| I_e (100 mA) | 62 mW/sr |
| I_F max | 100 mA (impuls 200 mA) |
| V_F | typ. 1,4–1,6 V |

**Płytka `LED_D5.0mm`** — raster 2,54, Ø 5 mm. **Zgodne** ✅

⚠️ **Uwaga do BOM:** BOM opisuje X4 jako „LED_880nm", ale **TSHF5410 ma 890 nm**.
Opis „klasa 880 nm" w BOM v6 jest nieprecyzyjny — to **890 nm**.

---

## 5. X5 — TSAL6400 (1 szt.)

| | |
|---|---|
| Datsheet | Vishay **TSAL6400**, Rev. 2.1, 17-Mar-2025, Doc. 81011 |
| Obudowa | T-1¾ (Ø 5 mm), **szaroniebieski** plastik, no stand-off |
| Raster | **2,54 mm** ✅ |
| Wymiary | Ø 5,8 ± 0,15 · wyprowadzenia 7,7 mm |
| λp | **940 nm** |
| Kąt połówkowy | **± 25°** |
| I_e (100 mA) | 25 / 50 / 125 mW/sr (min/typ/max) |
| V_F | 1,35 / 1,6 / 2,2 V |
| MOQ | 4000 szt. (bulk) — **problem przy zakupie detalicznym** |

**Płytka `LED_D5.0mm`** — **zgodne** ✅

⚠️ **MOQ 4000** — w TME trzeba kupić sztukowo (TME rozcina), ale sprawdzić dostępność.
Jeśli brak — zamiennik `TSAL6200` (940 nm, ±17°) lub `TSAL6100` (940 nm, ±10°).

---

## 6. S3 — ALPS SKHHALA010 (1 szt.)

| | |
|---|---|
| Datsheet | ALPS **SKHH Series**, specyfikacja KHH-702 + katalog TACT |
| Obudowa | 6 × 6 × 3,5 mm, THT, snap-in, przycisk Ø 4,3 mm |
| **Zalecane otwory** | **`6.5 / 4.5 / 4-ø1 hole`** |
| Raster | **6,5 × 4,5 mm**, 4 piny (2 pary zwarte wewnętrznie) |
| Obciążalność | 50 mA / 12 V DC |
| Trwałość | 500 000 cykli |
| Siła | 1,57 N |

**Footprint `SW_PUSH_6mm` w płytce:**
```
pad 1 @ (0;0) i (6,5;0)      pad 2 @ (0;4,5) i (6,5;4,5)      drill 1,1
```
**Identyczne z oficjalnym KiCad `SW_PUSH_6mm`** (co do 0,01 mm) **i z rysunkiem ALPS.** ✅

**Uwaga:** ALPS zaleca otwory **ø1,0**, footprint ma **ø1,1** (typowe dla KiCad, +0,1 mm
tolerancji montażowej). **Nie blokuje.**

---

## 7. Złącza — goldpin 2,54 mm

| Ref | Footprint | Raster |
|---|---|---|
| X2 (DS18B20) | `PinHeader_1x03_P2.54mm_Vertical` | 2,54 ✅ |
| X3 (Zasilanie 5V) | `PinHeader_1x02_P2.54mm_Vertical` | 2,54 ✅ |
| X6 (Sterownik lasera) | `PinHeader_1x02_P2.54mm_Vertical` | 2,54 ✅ |
| S1, S2, S4 (klapka/E-stop) | `PinHeader_1x02_P2.54mm_Vertical` | 2,54 ✅ |

Raster 2,54 mm to standard — **każdy goldpin 2,54 mm wejdzie**. ❓ Brak datsheetu
bo element pasywny mechaniczny. BOM podaje `ZL262-2SG` / `ZL262-3SG` (CONNFLY).

---

## 8. Rezystory i kondensatory SMD

| Ref | Wartość | Obudowa | Raster |
|---|---|---|---|
| R1–R4, R11–R13, R_LID | 4k7 | 0805 | 1,9 mm (standard) ✅ |
| R5–R8 | 49R9 | 0603 | 1,5 mm (standard) ✅ |
| R9 | 47k | 0805 | ✅ |
| R10 | 1k | 0805 | ✅ |
| R14 | 10k | 0805 | ✅ |
| R_OK, R_BLOKADA, R_LED1/2/4 | 220R | 0805 | ✅ |
| C1–C4 | 220p C0G | 0603 | ✅ |
| C5–C8 | 100n X7R | 0603 | ✅ |
| C9 | 10u X5R | 0805 | ✅ |

**Wszystkie footprinty to standardy KiCad `R_0603_1608Metric`, `R_0805_2012Metric`,
`C_0603_1608Metric`, `C_0805_2012Metric`** — zgodne z nazwami obudów w BOM. ✅

---

## 9. X8, X9 — LED 3 mm

| Ref | BOM | Obudowa |
|---|---|---|
| X8 | `L-934GD` (Kingbright, zielona) | `LED_D3.0mm` ✅ |
| X9 | `L-934ID` (Kingbright, czerwona) | `LED_D3.0mm` ✅ |

⚠️ **Uwaga:** lista v5 miała `L-934SRD-J4` (super czerwona), BOM v6 ma `L-934ID`
(zwykła czerwona). **Sprawdzić, czy zmiana jest zamierzona** — `L-934ID` ma niższą jasność.

⚠️ **Sprawdzić w TME:** `L-934GD` i `L-934ID` — czy istnieją pod tymi symbolami.

---

## 10. X7 — „LED 1050 nm"

**Element nie istnieje** — potwierdzone trzema źródłami:
- IR LED kończą się na ~950 nm (Vishay: najdłuższa fala w rodzinie 5 mm to 950 nm)
- emisja 1050 nm to domena **laserów**, nie LED
- TME: brak w katalogu

**Decyzja: (c) pole nieobsadzone** — przyjęta. R_LED4 nie montować.

---

## POZYCJE BEZ DATASHEETU PRODUCENTA (do uzupełnienia)

| Ref | Pozycja | Status |
|---|---|---|
| U3 | moduł ADS1115 (HW-198 / ADS1115-M) | ⚠️ moduł bez noty — wymiary z opisu sprzedawcy: 27,5 × 17 mm, goldpin 1×10 |
| X1 | moduł ESP32 DevKit 38-pin | ⚠️ klon bez noty — **czeka na pomiar suwmiarką** |

---

## PODSUMOWANIE

| Pozycja | Datsheet | Footprint płytki | Werdykt |
|---|---|---|---|
| LMC6482AIMX | ✅ TI | ✅ SOIC-8 zgodny | OK |
| BPW34S ×4 | ✅ Osram 1.7 | ✅ **zgodny z „Recommended Solder Pad"** | **OK** (zarzut wycofany) |
| K1 SRD-05VDC-SL-C | ✅ Songle | ✅ = oficjalny KiCad 0,01 mm | ⚠️ **NO/NC do sprawdzenia multimetrem** |
| TSHF5410 | ✅ Vishay 1.8 | ✅ LED_D5.0 | ⚠️ 890 nm, nie 880 |
| TSAL6400 | ✅ Vishay 2.1 | ✅ LED_D5.0 | ⚠️ MOQ 4000 |
| SKHHALA010 | ✅ ALPS | ✅ = oficjalny KiCad 0,01 mm | OK |
| goldpiny | — | ✅ 2,54 | OK |
| R / C SMD | — | ✅ standardy | OK |
| L-934GD / ID | ❓ | ✅ LED_D3.0 | ⚠️ sprawdzić w TME |
| X7 1050 nm | — | ✅ LED_D5.0 | ✅ decyzja (c) |
| U3 ADS1115 | ❓ moduł | ✅ 1×10 | ⚠️ wymiary od sprzedawcy |
| X1 ESP32 | ❓ klon | ⚠️ | 🔴 **czeka na suwmiarkę** |
