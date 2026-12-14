# Audyt datasheetów — pełny BOM `610bff1` (49 komponentów)

**Data:** 2026-12-13 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o`
**Pytanie:** czy mam aktualne datasheety elementów wybranych do projektu.
**Odpowiedź krótka:** nie wszystkie — i przy pełnym przejściu BOM wyszły **cztery rozbieżności,
w tym jedna fałszywa informacja o notach**.

---

## 0. Metoda

Wziąłem **pełną listę `COMPONENTS` z `design.py` na `610bff1`** (49 pozycji), a nie wybrane
elementy pod konkretny zarzut jak dotąd. Dla każdego typu ustaliłem:
**jaka wersja noty jest aktualna**, czy dokument projektu cytuje prawidłową, i czy liczby
w projekcie zgadzają się z notą.

---

## 1. Pełna lista i status

| # | Ref | Wartość | Nota / producent | Wersja aktualna | Projekt cytuje | Status |
|---|---|---|---|---|---|---|
| 1 | U1, U2 | LMC6482AIN | TI SNOS674 | **Rev. E** (kwiecień 2015) | Rev. D/G | ⚠️ cytuje starą |
| 2 | U3 | ADS1115_MODULE | TI SBAS444 | **Rev. E** (grudzień 2024) | — | ✅ aktualna |
| 3 | D1–D4 | BPW34 | Vishay 81521 / **Osram BPW 34 S** | Vishay Rev. 2.1 (2011); **Osram Ver. 1.7 (2021-05-26)** | Vishay 2.1 | ⚠️ **zła nota** |
| 4 | K1 | SRD-05VDC-SL-C | Songle SRD | brak wersji w nocie | — | ✅ dane zgodne |
| 5 | Q1 | 2N7002 | Nexperia Rev. 06 / Diodes DS11303 **Rev. 40 (VII 2024)** | Diodes Rev. 40 | — | ✅ |
| 6 | X4 | TSHF5410 | Vishay 81303 | **Rev. 1.8 (2025-03-17)** | 1.8 w `PLAN_BUDOWY`, **stara w BOM** | ⚠️ **sprzeczne** |
| 7 | X5 | TSAL6400 | Vishay 81011 | **Rev. 2.1 (2025-03-17)** | — | ✅ |
| 8 | X1 | ESP32_DEVKIT_30P | Espressif | — | kanon 15/15 | ✅ zamknięte |
| 9 | X2 | DS18B20 | Maxim/Analog | — | — | ⚠️ nie sprawdzone |
| 10 | X8, X9 | L-934SRD-J4 / L-934SGD | Kingbright | — | TME | ⚠️ nie sprawdzone |
| 11 | S3 | SKHHALA010 | ALPS | — | rozstaw 6,5×4,5 | ⚠️ nie sprawdzone |
| 12 | D5 | 1N4148 | Diodes 1N4148W-7-F | — | — | ✅ trywialne |
| 13 | R, C | 4k7/49R9/220p/100n/10u/100R/100k/220R/47k/1k/10k | generyczne | — | — | ✅ |
| 14 | S1, S2, S4, X3, X6–X9 | złącza / styki | generyczne | — | — | ✅ |

**Nie sprawdziłem datasheetów:** DS18B20, Kingbright L-934, ALPS SKHHALA010, ESP32.
Te, które sprawdziłem, opisuję niżej — bo tam wyszły problemy.

---

## 2. 🔴 BŁĄD: `SCHEMAT_TIA_C_O.md` fałszywie twierdzi, że GBW nie ma w nocie TI

**Plik `dokumentacja/SCHEMAT_TIA_C_O.md:136`:**

> „Uwaga: GBW LMC6482 **nie występuje w tabeli noty TI** (tylko wykres); wartość ~1–1,5 MHz
> to szacunek — do potwierdzenia pomiarem"

Powtórzone w `:249` i `:258`.

**To nieprawda.** TI LMC6482 Rev. D, tabela Electrical Characteristics zawiera wprost:

```
GBW  Gain-Bandwidth Product   V+ = 15V   1.5   MHz   (typ)
GBW  Gain-Bandwidth Product               1.0   MHz   (min)
φm   Phase Margin                         50    Deg
```

**GBW jest w tabeli, i to z wartością gwarantowaną (min 1,0 MHz).** Nie trzeba nic szacować
z wykresu ani „potwierdzać pomiarem na pierwszym egzemplarzu".

### Skutek dla doboru Cf

`SCHEMAT_TIA_C_O.md:133` liczy `Cf,min ≈ 60,7 pF przy GBW ≈ 1,2 MHz szac.` — **1,2 MHz
nie jest ani typem, ani minimum** z noty. To liczba wymyślona, bo sądzono, że w nocie jej nie ma.

Przeliczone na rzeczywistych wartościach (wzór TI: `Cf ≥ √(Cin / (2π·Rf·GBW))`, Cin = 75 pF):

| GBW użyty | Źródło | Cf,min | zapas 220 pF |
|---|---|---|---|
| 1,0 MHz | **TI: minimum gwarantowane** | 50,4 pF | **4,4×** |
| 1,2 MHz | dokument (wymyślone) | 46,0 pF | 4,8× |
| 1,5 MHz | TI: typ | 41,1 pF | 5,4× |

**Wniosek się trzyma** (220 pF wystarcza z dużym zapasem), ale **uzasadnienie jest błędne**.
Poprawnie: „Cf,min 41–50 pF dla GBW 1,0–1,5 MHz z tabeli noty; 220 pF daje zapas 4,4–5,4×".

`f-3dB = 1/(2π·4,7k·220p) = 153,9 kHz` — dokument podaje 154 kHz. ✅ zgodne.

---

## 3. 🟠 Odwołanie do złej noty: BPW34 (Vishay) vs BPW34S (Osram)

Sprawdzone: element w BOM to **`Osram_BPW34S-SMD`** (`design.py:25-28`),
a `BOM_v6_zrodla.md:8` kupuje **`BPW34S` ams OSRAM**.

**Projekt powołuje się jednak na notę Vishaya** (`SCHEMAT_TIA_C_O.md:259`:
„Vishay Semiconductors, BPW34/BPW34S datasheet 81521 Rev. 2.1") i bierze z niej:

| Parametr | Vishay BPW34 (81521 Rev. 2.1) | **Osram BPW 34 S (Ver. 1.7)** | Różnica |
|---|---|---|---|
| C przy 0 V | 70 pF typ | **72 pF typ** | +2 pF |
| Pole czynne | 7,5 mm² | **7,02 mm²** | −6,4 % |
| λ maks. czułości | 900 nm | **920 nm** | +20 nm |
| Zakres 10 % | 430–1100 nm | 420–1120 nm | szerszy |
| Czułość @ 850 nm | — | 0,62 A/W | — |
| Prąd ciemny | 2 nA typ / 30 max | 2 nA typ / 30 max | zgodne |
| Kąt połówkowy | ±65° | **±60°** | −5° |

**Wpływ na obliczenia:** pojemność 72 vs 70 pF → Cf,min +1,4 %. **Nieistotne.**
**Wpływ na optykę:** pole 7,02 vs 7,5 mm² → `INSTRUKCJA_DLA_AI_OBUDAWA_STL.md:37`
używa **7,5 mm²** (nota Vishaya/Vishay) do wymiarowania otworów detektora. **Błąd −6,4 % w polu.**

**Co zrobić:** zmienić odwołanie na **Osram BPW 34 S Ver. 1.7** i przeliczyć pole czynne
w obudowie (7,02 mm², bok 2,65 mm, nie 2,74 mm).

---

## 4. 🔴 TSHF5410: dwie sprzeczne wartości kata wiązki w dokumentacji

Ten sam element, dwa pliki projektu, dwie różne liczby:

| Plik | Podaje | Nota Vishay |
|---|---|---|
| `BOM_v6_zrodla.md:18` (11.12.2026) | „**22°**" | ✗ **nieprawda** |
| `PLAN_BUDOWY.md:145` | „**±27°** (nie ±22°, PCN-OPT-1275-2023)" | ✅ prawda |

Vishay TSHF5410 **Rev. 1.8, 17.03.2025**, dokument 81303:

```
Angle of half intensity : ±27°
Radiant intensity IF=100 mA : min 40 / typ 62 / max 120 mW/sr
Radiant power      IF=100 mA : 53 mW
λp = 890 nm, Δλ = 40 nm
```

**`PLAN_BUDOWY` ma rację i sam wskazuje PCN, który tę zmianę wprowadził.** BOM jest starszy
i go nie uwzględnia. Znaczenie: **kąt ±22° → ±27° to +23° rozwarcia**, czyli istotna zmiana
geometrii w modelu optycznym i w projekcie obudowy.

**Co zrobić:** poprawić `BOM_v6_zrodla.md` na ±27° i sprawdzić, czy `widma_zrodel.py`
oraz model optyczny używają 27°, a nie 22°.

---

## 5. 🔴 X4 opisany jako „880 nm", a element to 890 nm

```
design.py:65   ("X4", "LED_880nm", ..., "emiter IR 880 nm")
design.py:75   ("R_LED1", ..., "ogranicznik LED 880")
```
Ale w BOM i w zakupach: **`TSHF5410`, λp = 890 nm**.

`ETAP1_URUCHOMIENIE.md:228` już to zauważa: *„model liczy dla 890 nm, a profil ETAP1 ma diodę
880 nm — różnica czułości BPW34 między 880 i 890 nm to ok. 2 %, mniej niż rozrzut mocy diod"*.

**I to jest poprawne podejście.** Ale etykieta „880" w BOM, na płytce i w schemacie może
wprowadzić w błąd przy montażu: ktoś weźmie inną diodę „bo przecież 880".

**Co zrobić:** ujednolicić na **890 nm** w `design.py` i w opisie X4. Dioda jest 890.
Zmiana kosmetyczna, ale usuwa źródło pomyłki.

---

## 6. 🟠 Struktura ścieżki prądowej LED: rezystor przed czy za diodą?

Sprawdzone w netliście `610bff1`:

```
"LED1_CTRL": ["X1.30", "R_LED1.1"]
"LED1_A":    ["R_LED1.2", "X4.2"]
```

**GPIO → R → LED → GND.** Rezystor jest **po stronie GPIO**, nie po stronie masy.
Strukturalnie poprawne (prąd 5–10 mA, spadek na R 2,2 V @ 220 Ω), **ale:**

- **katoda LED leży bezpośrednio na szynie GND** — czyli na wspólnej masie z fotodiodami TIA,
- `SCHEMAT_TIA_C_O.md:126` sam pisze: *„Nie mieszać prądów pulsujących LED/lasera ze śladami TIA"*.

**Do sprawdzenia w layoucie:** czy `LED1_A`/`LED2_A`/`LED4_A` nie wracają przez tę samą
ścieżkę masy co anody BPW34. To nie błąd schematu — to ryzyko layoutu.

---

## 7. ✅ Co potwierdzone jako aktualne i zgodne

| Element | Weryfikacja |
|---|---|
| **ADS1115** | SBAS444 **Rev. E, grudzień 2024** — aktualna. 16 bit, 860 SPS, 4 kanały SE / 2 diff., PGA ±0,256…±6,144 V, VDD 2–5,5 V, I_aktywne 150 µA typ. Zgodne z projektem. |
| **2N7002** | Diodes DS11303 **Rev. 40, lipiec 2024** / Nexperia Rev. 06. Dane Rds z audytu (5,3 Ω @ 4,5 V) poprawne. |
| **TSAL6400** | Vishay 81011 **Rev. 2.1, 2025-03-17**. Ie typ 50 mW/sr @ 100 mA, φe 40 mW, ±25°, 940 nm. Zgodne z `PROWENIENCJA_LICZB.md:19`. |
| **SRD-05VDC-SL-C** | Songle: cewka 71,4 mA, 70 Ω, 0,36 W, Pull-in 75 % max (3,75 V), Operation ≤10 ms, Release ≤5 ms, zestyk 10 A. Zgodne. |
| **1N4148W-7-F** | SOD-123, 100 V, 0,3 A. Zgodne z footprintem `D_SOD-123`. |
| **Regulator Q4 (AO3401)** | AOSMD **Rev. 6.1, II 2024** — używany tylko w wariancie 1, nie w BOM. Rds max 60 mΩ @ −4,5 V. |

---

## 8. Podsumowanie — co wymaga poprawy

| # | Co | Gdzie | Waga |
|---|---|---|---|
| 1 | „GBW nie ma w tabeli noty" — **jest**, min 1,0 MHz | `SCHEMAT_TIA_C_O.md:136,249,258` | 🔴 fałszywe |
| 2 | Odwołanie do noty Vishay zamiast Osram | `SCHEMAT_TIA_C_O.md:259` | 🟠 zła nota |
| 3 | Pole 7,5 mm² zamiast 7,02 mm² | `INSTRUKCJA_DLA_AI_OBUDAWA_STL.md:37` | 🟠 −6,4 % |
| 4 | TSHF5410 „22°" zamiast ±27° | `BOM_v6_zrodla.md:18` | 🔴 sprzeczność |
| 5 | X4 opisany „880 nm", element 890 nm | `design.py:65,75` | 🔴 pomyłka montażowa |
| 6 | Cf,min liczony z wymyślonych 1,2 MHz | `SCHEMAT_TIA_C_O.md:133` | 🟠 uzasadnienie |
| 7 | Katoda LED na szynie GND wspólnej z TIA | layout | 🟠 do sprawdzenia |

**Żadna z tych pozycji nie unieważnia projektu.** Cf = 220 pF nadal wystarcza (zapas 4,4×
przy gwarantowanym minimum GBW). Ale **trzy z nich to fałszywe twierdzenia o treści not**,
a to jest dokładnie ten typ błędu, który kazałeś mi wyeliminować u siebie.

---

## 9. Czego NIE sprawdziłem

Uczciwie: tych not **nie** otwierałem.

- **DS18B20** (X2) — Maxim/Analog, protokół 1-Wire, `R13 4k7` pull-up. Do sprawdzenia,
  czy 4,7 kΩ jest w zalecanym zakresie dla 5 V/3,3 V.
- **Kingbright L-934SRD-J4 / L-934SGD** (X8, X9) — napięcia przewodzenia 1,85–2,5 V przy
  220 Ω na 3,3 V. Do sprawdzenia prądu.
- **ALPS SKHHALA010** (S3) — rozstaw 6,5 × 4,5 mm potwierdzony przez BOM, ale bez noty.
- **ESP32 DevKit 30-pin** — kanon pinów zamknięty wcześniej, noty nie otwierałem.

Mogę to domknąć w następnym kroku, jeśli chcesz pełne pokrycie.

---

## 10. Stan plików

- `dokumentacja/AUDYT_DATASHEETOW_BOM_2026-12-13.md` — ten raport
- źródła: TI SNOS674 Rev. E, TI SBAS444E, Vishay 81521 Rev. 2.1, Osram BPW 34 S Ver. 1.7,
  Vishay 81303 Rev. 1.8, Vishay 81011 Rev. 2.1, Nexperia 2N7002 Rev. 06,
  Diodes DS11303 Rev. 40, AOSMD AO3401 Rev. 6.1, Songle SRD
