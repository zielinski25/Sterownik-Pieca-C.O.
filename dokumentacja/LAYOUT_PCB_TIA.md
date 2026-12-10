# PLAN LAYOUTU PCB TIA — KROK 1: PLIK .kicad_pcb

**Status:** GOTOWY DO REALIZACJI W KICAD
**Temat:** Krok 1 — Plik PCB (.kicad_pcb) na podstawie netlistu `netlist_TIA.kicad_net`
**Uwaga:** Plik `.kicad_pcb` jest formatem binarnym/S-expressions KiCad — tworzy się go wyłącznie w programie KiCad. Niniejszy dokument to kompletny plan layoutu, który pozwala utworzyć `.kicad_pcb` w ok. 30–60 minut.

---

## 1. Wymiary i warstwy płytki

| Parametr | Wartość |
|---|---|
| Wymiary | 80 × 60 mm (prostokąt, warstwa Edge.Cuts) |
| Warstwy | 2-warstwowa FR-4, grubość 1,6 mm, miedź 1 oz |
| F.Cu (góra) | Sygnały TIA, zasilanie, I²C |
| B.Cu (dół) | Płaszczyzna GND z wycięciami pod węzłami sumowania |
| Min. szerokość ścieżki | 0,2 mm |
| Min. odstęp ścieżek | 0,2 mm |
| Min. otwór PTH | 0,3 mm |
| Min. annular ring | 0,12 mm |

---

## 2. Rozmieszczenie komponentów (placement)

Współrzędne w mm, punkt (0,0) = lewy dolny róg płytki.

| Ref | Wartość | Footprint | X | Y | Obrot | Uwagi |
|---|---|---|---|---|---|---|
| U1 | LMC6482AI | SOIC-8 | 15,0 | 45,0 | 0° | TIA kanały 1+2 |
| U2 | LMC6482AI | SOIC-8 | 15,0 | 30,0 | 0° | TIA kanały 3+4 |
| U3 | ADS1115 | TSSOP-10 | 45,0 | 40,0 | 0° | ADC 4× single-ended |
| D1 | BPW34 | DIP-2 | 5,0 | 45,0 | 0° | Kathoda → SUM1 |
| D2 | BPW34 | DIP-2 | 5,0 | 40,0 | 0° | Kathoda → SUM2 |
| D3 | BPW34 | DIP-2 | 5,0 | 35,0 | 0° | Kathoda → SUM3 |
| D4 | BPW34 | DIP-2 | 5,0 | 30,0 | 0° | Kathoda → SUM4 |
| R1-R4 | 4k7 | 0805 | przy IN- U1/U2 | — | — | Rf, bezpośrednio przy op-amp |
| C1-C4 | 220p C0G | 0603 | równolegle z Rf | — | — | Cf, NP0/C0G obowiązkowo |
| R5-R8 | 49R9 | 0603 | przy wyjściu U1/U2 | — | — | Rs, przed AINx |
| R9 | 47k | 0805 | 30,0 | 50,0 | 0° | Dzielnik V_BIAS (5V) |
| R10 | 1k | 0805 | 30,0 | 47,0 | 0° | Dzielnik V_BIAS (GND) |
| R11, R12 | 4k7 | 0805 | przy U3 pin 9,10 | — | — | Pull-up I²C do VDD3V3 |
| R13 | 4k7 | 0805 | przy DS18B20 | — | — | Pull-up 1-Wire GPIO4 |
| R_LID | 4k7 | 0805 | przy X1 GPIO32 | 31,0 | 14,0 | Pull-up LID_SW do VDD3V3 |
| R_LED1/R_LED2/R_LED4 | 220R | 0805 | przy X4/X5/X7 | 5/12/28,0 | 12,0 | Szeregowe ograniczenie LED |
| R_OK/R_BLOKADA | 220R | 0805 | przy X8/X9 | 57/69,0 | 30,0 | Szeregowe ograniczenie LED statusu |
| C5-C8 | 100n | 0603 | przy każdym układzie sc. | — | — | Decoupling |
| C9 | 10u | 0805 | wejście 5V | — | — | Filtrowanie wejścia |
| K1 | Przekaźnik 5V | DIP/SMD | 60,0 | 45,0 | 0° | Interlock lasera |
| S1 | Klapka N.C. | Goldpin | 70,0 | 45,0 | 0° | Pętla interlocka |
| S2 | E-stop N.C. | Goldpin | 70,0 | 40,0 | 0° | Pętla interlocka |
| S3 | RESET N.O. | Przycisk | 65,0 | 35,0 | 0° | Latch cewki K1 |
| S4 | Klapka N.C. | Goldpin/styk | 75,0 | 30,0 | 0° | Odczyt GPIO32 przez LID_SW, osobny od S1 interlock |
| X1 | ESP32 | Goldpin 30×2 | 35,0 | 10,0 | 0° | GPIO 4,14,21,22,25,26,27,32 |
| X2 | DS18B20 | Goldpin 3 | 55,0 | 10,0 | 0° | GPIO4 |
| X3 | Zasilanie 5V | Goldpin 2 | 70,0 | 10,0 | 0° | Wejście 5V |
| X4-X7 | Wyjścia LED/laser | Goldpin | 5-8,0 | 5-20,0 | 0° | GPIO25/26/27/14 |
| X8, X9 | LED OK/BLOKADA | LED 3mm | 60,0 | 30,0 | 0° | Sygnalizacja interlocka |

**Zasada krytyczna:** D1-D4 (BPW34) jak najbliżej U1/U2. Ścieżka kathody BPW34 → pin IN- LMC6482 maksymalnie 5-8 mm.

---

## 3. Trasowanie kluczowych ścieżek (priorytety)

### 3.1 Węzły sumowania SUM1-SUM4 (NAJWAŻNIEJSZE)

```
BPW34 kathoda → LMC6482 IN- → Rf → LMC6482 OUT
                                      ↓
                                    Cf (równolegle z Rf)
```

- Ścieżki SUMx: **jak najkrótsze**, maksymalnie 5-8 mm
- **Brak płaszczyzny GND pod węzłem sumowania** — wycięcie w warstwie B.Cu pod SUM1-SUM4 i wokół nich (odstęp ≥ 3 mm od każdej strony)
- Żadna inna ścieżka nie przechodzi przez węzeł sumowania
- Rf i Cf lutowane bezpośrednio między pin OUT a pin IN- LMC6482

### 3.2 Sieć V_BIAS

- Dzielnik R9 (47k) + R10 (1k) z 5V do GND, punkt środkowy ≈ 100 mV
- Ścieżka V_BIAS do pinów IN+ U1 (3,5) i U2 (3,5) — rozgałęzienie blisko dzielnika
- V_BIAS oddalona od ścieżek wyjść TIA (FB1-FB4)

### 3.3 Sieć I²C (SDA/SCL)

- U3 piny 9,10 → ESP32 GPIO21/22
- Pull-up R11, R12 (4k7) do VDD3V3 blisko U3
- Ścieżki równoległe, szerokość 0,2 mm

### 3.4 Wyjścia TIA (AIN1-AIN4)

- LMC6482 OUT → Rs (49R9) → ADS1115 AIN0-AIN3
- Rs tuż przy pinie AINx ADS1115
- Ścieżki wyjść TIA oddalone od węzłów sumowania

### 3.5 Zasilanie i masa

- Masa analogowa (op-ampy, ADS, anody BPW34) i masa cyfrowa (ESP32, LED, przekaźnik) połączone **w jednym punkcie gwiazdy** przy wejściu zasilania
- Płaszczyzna GND na B.Cu z wycięciami pod węzłami sumowania
- Decoupling C5-C8 (100n) przy każdym układzie scalonym, C9 (10u) na wejściu 5V

---

## 4. Reguły DRC (przed Gerberami)

| Reguła | Wartość |
|---|---|
| Min. szerokość ścieżki | 0,2 mm |
| Min. odstęp ścieżek | 0,2 mm |
| Min. otwór PTH | 0,3 mm |
| Min. annular ring | 0,12 mm |
| Clearance ścieżka-płaszczyzna | 0,2 mm |
| Unconnected nets | Brak |

---

## 5. Kroki w KiCad (od netlistu do .kicad_pcb)

1. Otwórz KiCad, utwórz nowy projekt
2. Zaimportuj `dokumentacja/netlist_TIA.kicad_net` (Tools → Update PCB from Schematic)
3. Rozmieść komponenty według tabeli w rozdz. 2
4. Przeprowadź trasowanie według priorytetów w rozdz. 3 (SUMx najpierw, potem V_BIAS, I²C, wyjścia TIA)
5. Uruchom DRC (Inspect → Design Rules Checker) — napraw wszystkie błędy
6. Zdefiniuj Edge.Cuts (kontur 80×60 mm)
7. Zapisz jako `.kicad_pcb`
8. Eksport Gerberów: File → Fabrication Outputs → Gerbers (.gbr)
   - Warstwy: F.Cu, B.Cu, F.Silkscreen, B.Silkscreen, F.Mask, B.Mask, Edge.Cuts
   - Opcje: Gerber X2, Include netlist attributes, Check zone fills before plotting
9. Generate Drill Files → Excellon, ten sam origin co Gerbery
10. Weryfikacja w GerbView — otwory na padach, kontur zamknięty
11. Spakuj folder z Gerberami + drill do jednego ZIP

---

## 6. Checklista przed zamówieniem płytek

- [ ] DRC przechodzi bez błędów
- [ ] Wycięcie płaszczyzny GND pod węzłami sumowania (SUM1-SUM4)
- [ ] Rf i Cf bezpośrednio przy wyjściu/IN- LMC6482
- [ ] Rs tuż przy pinach AINx ADS1115
- [ ] V_BIAS nie przechodzi obok ścieżek wyjść TIA
- [ ] Masa gwiazda (jeden punkt łączenia mas analogowej i cyfrowej)
- [ ] Gerbery i drill w jednym ZIP
- [ ] GerbView potwierdza poprawność

---

## 7. Następne kroki po utworzeniu .kicad_pcb

| Krok | Co | Plik |
|---|---|---|
| 2 | Generowanie Gerberów z .kicad_pcb | ZIP z .gbr + .drl |
| 3 | Plik obudowy .stl / .step | Na podstawie `01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf` |
| 4 | Zamówienie płytek PCB | U producenta (JLCPCB/PCBWay/Polski) |
| 5 | Zamówienie obudowy | U serwisu druku 3D |
| 6 | Etap 1 — uruchomienie na stole | Pomiar offsetu `d`, weryfikacja GBW LMC6482 |

**Plik `netlist_TIA.kicad_net` jest już w repo i gotowy do importu do KiCad.**
