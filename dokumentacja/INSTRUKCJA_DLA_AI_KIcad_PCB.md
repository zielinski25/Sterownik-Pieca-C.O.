# INSTRUKCJA DLA AI — DOKOŃCZENIE PLIKU .kicad_pcb (KROK 1)

## Cel
Dokończyć plik `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` tak, aby był **gotową płytką PCB do produkcji** (nie szkicem). Obecny szkic jest niekompletny: routing nie jest wykonany, DRC nieuruchomiony, brak Gerberów.

## Pliki źródłowe w repo (do wykorzystania)

W repozytorium `https://github.com/zielinski25/Sterownik-Pieca-C.O.` na branchu `arena/b6b60e59-sterownik-pieca-c-o`:

| Plik | Ścieżka | Co zawiera |
|------|---------|------------|
| Netlist KiCad | `dokumentacja/netlist_TIA.kicad_net` | 49 komponentów; po elektrycznej korekcie LED i aliasu GND: 33 nazwane sieci + pusty net 0 (34 wpisy), 122 unikalne węzły |
| Schemat elektryczny | `dokumentacja/SCHEMAT_TIA_C_O.md` | Schemat TIA, reguły layoutu, tablice pinów |
| Plan layoutu | `dokumentacja/LAYOUT_PCB_TIA.md` | Wymiary, współrzędne komponentów, reguły DRC, kroki w KiCad |

## Naprawione błędy w netliście (w Verhältnis do poprzedniej wersji)

| Problem | Naprawa |
|---------|---------|
| S1.1 w dwóch sieciach (LID_SW + INTERLOCK_LOOP) | **Rozdzielone:** S1.1 tylko w INTERLOCK_LOOP (sprzętowy interlock lasera) |
| R13 (pull-up DS18B20) – oba piny w tej samej sieci | **Naprawione:** pin 1 do VDD3V3, pin 2 do DS18B20_DATA |
| R_LID (pull-up klapki) – oba piny w tej samej sieci | **Naprawione:** pin 1 do VDD3V3, pin 2 do LID_SW |
| GPIO32 nie ma połączenia do styku klapki | **Dodano S4** (styk klapki N.C.): pin 1 w LID_SW, pin 2 w GND |
| C8 (decoupling ESP32) – tylko pin 2 w GND | **Dodano pin 1** do VDD3V3 |
| Brak rezystorów ograniczających LED | **Dodano:** R_LED1, R_LED2, R_LED4, R_OK, R_BLOKADA (220 Ω, 0805) |
| Razem komponentów | **49** (42 oryginalne + 7 nowe) |

**Dodatkowa korekta topologii:** w pliku pobranym z brancha źródłowego oba pady każdego R_LED były na tej samej sieci co GPIO i LED, co zwierało rezystory. W lokalnej netliście zostały rozdzielone na sieć GPIO→pad 1 rezystora oraz nową sieć pad 2→anoda LED. Z tego powodu poprawna liczba sieci rośnie o pięć; `ADDR_GND` połączono z GND jako alias fizycznej wspólnej masy.

## Co trzeba zrobić — krok po kroku

### KROK 1: Zaimportuj poprawiony netlist do KiCad
1. Otwórz KiCad, utwórz nowy projekt.
2. Zaimportuj `dokumentacja/netlist_TIA.kicad_net` (Tools → Update PCB from Schematic).
3. Sprawdź czy jest **49 komponentów**. Po rozdzieleniu pięciu rezystorów szeregowych LED i scaleniu `ADDR_GND` z `GND` oczekuj **33 nazwanych sieci + pustego net 0 (34 wpisy)**. Nie używaj starej wartości 30: nie da się zachować 30 wpisów i równocześnie poprawnie modelować pięciu szeregowych rezystorów LED.
4. Sprawdź czy S1.1 jest tylko w sieci INTERLOCK_LOOP (nie w LID_SW).
5. Sprawdź czy S4.1 jest w sieci LID_SW, a S4.2 w sieci GND (odczyt klapki przez GPIO32).
6. Sprawdź czy R13.1 jest w sieci VDD3V3, a R13.2 w sieci DS18B20_DATA.
7. Sprawdź czy R_LID.1 jest w sieci VDD3V3, a R_LID.2 w sieci LID_SW.

### KROK 2: Placement (rozmieszczenie komponentów)
Użyj współrzędnych z `dokumentacja/LAYOUT_PCB_TIA.md` (rozdz. 2). Kluczowe zasady:

| Zasada | Szczegóły |
|--------|-----------|
| D1-D4 (BPW34) jak najbliżej U1/U2 | Ścieżka kathody BPW34 → pin IN- LMC6482 ≤ 5-8 mm |
| U3 (ADS1115) blisko U1/U2 | Dla krótkich ścieżek wyjść TIA |
| Rf i Cf bezpośrednio przy op-amp | Między pin OUT a pin IN- LMC6482 |
| Wymiary płytki | 80 × 60 mm, kontur na Edge.Cuts |

### KROK 3: Routing — priorytety (w tej kolejności)

**1. Węzły sumowania SUM1-SUM4 (KRYTYCZNE):**
```
BPW34 kathoda → LMC6482 IN- → Rf → LMC6482 OUT
                                      ↓
                                    Cf (równolegle z Rf)
```
- Ścieżki SUMx: jak najkrótsze, maksymalnie 5-8 mm
- **Brak płaszczyzny GND pod węzłem sumowania** — wycięcie w warstwie B.Cu pod SUM1-SUM4 i wokół nich (odstęp ≥ 3 mm)
- Żadna inna ścieżka nie przechodzi przez węzeł sumowania
- Rf i Cf lutowane bezpośrednio między pin OUT a pin IN- LMC6482

**2. Sieć V_BIAS:**
- Dzielnik R9 (47k) + R10 (1k) z 5V do GND, punkt środkowy ≈ 100 mV
- Ścieżka do pinów IN+ U1 (3,5) i U2 (3,5)

**3. Sieć I²C:**
- U3 piny 9,10 (SDA/SCL) → ESP32 GPIO21/22
- Pull-up R11, R12 (4k7) do VDD3V3 blisko U3

**4. Wyjścia TIA:**
- LMC6482 OUT → Rs (49R9) → ADS1115 AIN0-AIN3
- Rs tuż przy pinie AINx ADS1115

**5. LED z rezystorami ograniczającymi:**
- GPIO25 → R_LED1 (220 Ω) → anoda LED1 → katoda LED1 → GND
- GPIO26 → R_LED2 (220 Ω) → anoda LED2 → katoda LED2 → GND
- GPIO14 → R_LED4 (220 Ω) → anoda LED4 → katoda LED4 → GND
- GPIO → R_OK → anoda LED OK → katoda → GND
- GPIO → R_BLOKADA → anoda LED BLOKADA → katoda → GND

**6. Odczyt klapki przez GPIO32 (S4):**
- GPIO32 (X1 pin 11) → R_LID (4k7 pull-up do VDD3V3) → S4.1 → S4.2 → GND
- S4.1 w sieci LID_SW, S4.2 w sieci GND
- Klapka zamknięta = GPIO32 czyta LOW, klapka otwarta = GPIO32 czyta HIGH

### KROK 4: Płaszczyzna GND i wycięcia pod węzłami SUM
- Warstwa B.Cu: płaszczyzna GND
- **Pod węzłami sumowania SUM1-SUM4 i wokół nich (odstęp ≥ 3 mm) wyciąć płaszczyznę GND**
- Masa analogowa i cyfrowa połączone w jednym punkcie gwiazdy przy wejściu zasilania

### KROK 5: Zweryfikuj footprinty K1/S1–S4
Footprinty do weryfikacji:
- K1 — przekaźnik safety 5V (cewka + styki)
- S1 — klapka komory N.C. (w pętli INTERLOCK_LOOP)
- S2 — E-stop N.C. (w pętli INTERLOCK_LOOP)
- S3 — przycisk RESET N.O. (w obwodzie cewki K1)
- S4 — styk klapki do odczytu przez GPIO32 (w sieci LID_SW)

### KROK 6: Uruchom DRC w KiCad
Inspect → Design Rules Checker. Wymagania:
- Min. szerokość ścieżki: 0,2 mm
- Min. odstęp ścieżek: 0,2 mm
- Min. otwór PTH: 0,3 mm
- Min. annular ring: 0,12 mm
- **Brak unconnected nets** — wszystkie sieci z netlistu muszą być połączone

### KROK 7: Wygeneruj Gerbery
File → Fabrication Outputs → Gerbers (.gbr):
- Warstwy: F.Cu, B.Cu, F.Silkscreen, B.Silkscreen, F.Mask, B.Mask, Edge.Cuts
- Opcje: Gerber X2, Include netlist attributes, Check zone fills before plotting

Generate Drill Files → Excellon, ten sam origin co Gerbery.

Wszystko spakuj do jednego ZIP.

## Checklista ukończenia KROKU 1
- [ ] Wszystkie 49 komponentów z netlistu mają footprinty w pliku
- [ ] Routing wykonany według priorytetów (SUMx najpierw, potem S4/LID_SW)
- [ ] Płaszczyzna GND na B.Cu z wycięciami pod węzłami SUM
- [ ] Footprinty K1/S1–S4 zweryfikowane
- [ ] DRC przechodzi bez błędów (zero unconnected nets)
- [ ] Gerbery + drill wygenerowane i spakowane w ZIP
- [ ] GerbView potwierdza: otwory na padach, kontur zamknięty

## Co NIE robić
- ❌ Nie oznaczać pliku jako "gotowy do produkcji" przed ukończeniem wszystkich punktów powyżej
- ❌ Nie generować Gerberów przed uruchomieniem DRC
- ❌ Nie pomijać wycięć GND pod węzłami sumowania (kluczowe dla stabilności TIA)

## Linki źródłowe
- Netlist: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/netlist_TIA.kicad_net
- Schemat: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/SCHEMAT_TIA_C_O.md
- Plan layoutu: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/LAYOUT_PCB_TIA.md

Odpowiedz po polsku.