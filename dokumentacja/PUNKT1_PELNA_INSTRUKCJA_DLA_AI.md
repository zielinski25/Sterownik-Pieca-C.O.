# PUNKT 1 — PEŁNA INSTRUKCJA DLA AI: plik .kicad_pcb do produkcji (100%)

## Cel
Dokończyć plik `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` tak, aby był **płytką PCB gotową do produkcji**:
1. Pełny routing wszystkich sieci
2. DRC przechodzi bez błędów (zero unconnected nets)
3. Gerbery + Excellon drill spakowane w ZIP

Jeśli nie możesz uruchomić KiCad lokalnie (brak kicad-cli lub GUI) — szukaj rozwiązania w internecie (patrz sekcja „Jeśli nie masz KiCad”).

## ⚠️ BLOKATOR — DRC NIE PRZECHODZI

Najnowszy raport DRC (CI dla commitu `c987eb7`) wykazuje:
- **63 naruszenia reguł projektowych**
- **51 niepołączonych padów** (unconnected nets)

**Gerberów, Excellon drill i ZIP-a NIE WOLNO generować przed czystym DRC (0 naruszeń).** To jest bezwzględne wymaganie — płytka z 51 niepołączonymi padami nie będzie działać poprawnie.

---


## Pliki źródłowe (w repo GitHub branch `arena/b6b60e59-sterownik-pieca-c-o`)

| Plik | Link | Co zawiera |
|------|------|------------|
| Netlist KiCad (źródło prawdy) | `https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/netlist_TIA.kicad_net` | **49 komponentów, 33 nazwane sieci + net 0 (razem 34 wpisy), 123 węzły** |
| Schemat elektryczny | `https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/SCHEMAT_TIA_C_O.md` | Schemat TIA, reguły layoutu, tablice pinów |
| Plan layoutu | `https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/LAYOUT_PCB_TIA.md` | Wymiary 80×60 mm, współrzędne komponentów, reguły DRC |
| Plik PCB do uzupełnienia | `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` | Częściowy routing: 34 segmenty, 14 przelotek, 5 stref/keepoutów |

---

## Stan obecny pliku .kicad_pcb (z raportu)

- ✅ 49 footprintów — wszystkie referencje z netlistu są na płytce
- ✅ S1.1 tylko w sieci INTERLOCK_LOOP (poprawnie)
- ✅ Częściowy routing: 34 segmenty, 14 przelotek, 5 stref/keepoutów
- ✅ Poprawka gałęzi VDD3V3 — połączenia pull-up do szyny zasilania przez B.Cu (commit `08ab07e`)
- ✅ Niepołączonych połączeń spadło z 33 do 31; brak niepołączonych sieci SUM
- ❌ **DRC: 63 naruszenia, w tym 31 niepołączonych połączeń** — raport w `nir_tia_pcb/reports/DRC_report.txt`
- ❌ Niepołączone: FB1–FB4, AIN1–AIN4, I²C, sygnały sterujące, LED, klapki, blokady
- ❌ 49 ostrzeżeń o brakującej bibliotece footprintów `NIR_Draft`
- ❌ 13 ostrzeżeń o nadruku na masce, 1 ostrzeżenie o odstępie nadruku od krawędzi
- ❌ CI (48526443086) zakończyło się błędem na wymogu czystego DRC
- ❌ Gerbery, Excellon drill i ZIP nie wygenerowane (zakaz przed czystym DRC)

**Uwaga:** commit `08ab07e` nie jest widoczny w gałęzi `arena/b6b60e59-sterownik-pieca-c-o` — pracujesz na własnej gałęzi `arena/e444d442-sterownik-pieca-c-o`.

---

## KROK PO KROKU — co trzeba zrobić (w tej kolejności)

### KROK 1: Sprawdź import netlistu
Zaimportuj `netlist_TIA.kicad_net` do KiCad (Tools → Update PCB from Schematic). Sprawdź:

- [ ] **49 komponentów** na płytce
- [ ] **33 nazwane sieci + pusta sieć 0** (razem 34 wpisy — to jest poprawne po naszych modyfikacjach)
- [ ] **S1.1 tylko w sieci INTERLOCK_LOOP** (nie w LID_SW)
- [ ] **S4.1 w sieci LID_SW, S4.2 w sieci GND** (odczyt klapki przez GPIO32)
- [ ] **R13.1 w sieci VDD3V3, R13.2 w sieci DS18B20_DATA**
- [ ] **R_LID.1 w sieci VDD3V3, R_LID.2 w sieci LID_SW**
- [ ] Żaden rezystor nie ma obu pinów w tej samej sieci (zwarcie!)
- [ ] Każdy rezystor LED ma obie strony w różnych sieciach (GPIO → R_LED → anoda LED)

### KROK 2: Placement (jeśli trzeba poprawić)
Użyj współrzędnych z `LAYOUT_PCB_TIA.md`. Kluczowe zasady:

- D1-D4 (BPW34) jak najbliżej U1/U2 (węzeł sumowania ≤ 5-8 mm)
- U3 (ADS1115) blisko U1/U2
- Rf i Cf bezpośrednio przy wyjście/IN- LMC6482
- Wymiary płytki: 80 × 60 mm, kontur na Edge.Cuts

### KROK 3: Routing — priorytety (w TEJ kolejności)

#### 3.1 Węzły sumowania SUM1-SUM4 (KRYTYCZNE, zrób jako pierwsze)

```
BPW34 kathoda → LMC6482 IN- → Rf → LMC6482 OUT
                                      ↓
                                    Cf (równolegle z Rf)
```

Wymagania:
- Ścieżki SUMx: jak najkrótsze, **maksymalnie 5-8 mm**
- **Brak płaszczyzny GND pod węzłem sumowania** — wycięcie w warstwie B.Cu pod SUM1-SUM4 i wokół nich (odstęp ≥ 3 mm)
- Żadna inna ścieżka nie przechodzi przez węzeł sumowania
- Rf i Cf lutowane bezpośrednio między pin OUT a pin IN- LMC6482
- Automatyczny router NIE może prowadzić ścieżek przez węzły SUM — jeśli używasz autoroutera, wyklucz węzły SUM z automatycznego routingu lub popraw ręcznie

#### 3.2 Sieć V_BIAS
- Dzielnik R9 (47k) + R10 (1k) z 5V do GND, punkt środkowy ≈ 100 mV
- Ścieżka do pinów IN+ U1 (3,5) i U2 (3,5)
- V_BIAS oddalona od ścieżek wyjść TIA

#### 3.3 Sieć I²C
- U3 piny 9,10 (SDA/SCL) → ESP32 GPIO21/22
- Pull-up R11, R12 (4k7) do VDD3V3 blisko U3
- Ścieżki równoległe, szerokość 0,2 mm

#### 3.4 Wyjścia TIA (AIN1-AIN4)
- LMC6482 OUT → Rs (49R9) → ADS1115 AIN0-AIN3
- Rs tuż przy pinie AINx ADS1115

#### 3.5 LED z rezystorami ograniczającymi (5 sieci!)
- GPIO25 → R_LED1 (220 Ω) → anoda LED1 → katoda LED1 → GND
- GPIO26 → R_LED2 (220 Ω) → anoda LED2 → katoda LED2 → GND
- GPIO14 → R_LED4 (220 Ω) → anoda LED4 → katoda LED4 → GND
- GPIO → R_OK → anoda LED OK → katoda → GND
- GPIO → R_BLOKADA → anoda LED BLOKADA → katoda → GND

#### 3.6 Odczyt klapki przez GPIO32 (S4)
- GPIO32 → R_LID (4k7 pull-up do VDD3V3) → S4.1 → S4.2 → GND
- Klapka zamknięta = GPIO32 czyta LOW, klapka otwarta = GPIO32 czyta HIGH

#### 3.7 Zasilanie i masa
- Masa analogowa i cyfrowa połączone w **jednym punkcie gwiazdy** przy wejściu zasilania
- Decoupling C5-C8 (100n) przy każdym układzie scalonym, C9 (10u) na wejściu 5V

### KROK 4: Płaszczyzna GND i wycięcia pod węzłami SUM
- Warstwa B.Cu: płaszczyzna GND
- **Pod węzłami sumowania SUM1-SUM4 i wokół nich (odstęp ≥ 3 mm) wyciąć płaszczyznę GND** — keepout
- To jest kluczowe dla stabilności TIA

### KROK 5: Zweryfikuj footprinty K1/S1–S4
- K1 — przekaźnik safety 5V (cewka + styki)
- S1 — klapka komory N.C. (w pętli INTERLOCK_LOOP)
- S2 — E-stop N.C. (w pętli INTERLOCK_LOOP)
- S3 — przycisk RESET N.O. (w obwodzie cewki K1)
- S4 — styk klapki do odczytu przez GPIO32 (w sieci LID_SW)

### KROK 6: Uruchom DRC w KiCad
Inspect → Design Rules Checker. Wymagania:

- [ ] Min. szerokość ścieżki: 0,2 mm
- [ ] Min. odstęp ścieżek: 0,2 mm
- [ ] Min. otwór PTH: 0,3 mm
- [ ] Min. annular ring: 0,12 mm
- [ ] **Brak unconnected nets** — wszystkie sieci z netlistu muszą być połączone

Jeśli DRC znajduje błędy — **napraw WSZystkie przed przejściem dalej**.

### KROK 7: Wygeneruj Gerbery
File → Fabrication Outputs → Gerbers (.gbr):

- Warstwy: F.Cu, B.Cu, F.Silkscreen, B.Silkscreen, F.Mask, B.Mask, Edge.Cuts
- Opcje: Gerber X2, Include netlist attributes, Check zone fills before plotting

Generate Drill Files → Excellon, ten sam origin co Gerbery.

Wszystko spakuj do jednego ZIP.

### KROK 8: Weryfikacja w GerbView lub PCBView.io
- Otwórz wyeksportowane Gerbery i drill w GerbView lub https://pcbview.io/
- Sprawdź: otwory na padach, kontur zamknięty, wszystkie warstwy obecne

---

## Checklista ukończenia PUNKTU 1 (WSZYSTKIE MUSZĄ BYĆ ODHAKOWANE)

- [ ] 49 komponentów z netlistu mają footprinty w pliku
- [ ] 33 nazwane sieci + pusta sieć 0 (razem 34 wpisy) — poprawna liczba
- [ ] **Pełny routing wszystkich sieci** (brak nieroutowanych połączeń)
- [ ] Płaszczyzna GND na B.Cu z wycięciami pod węzłami SUM (±3 mm)
- [ ] Footprinty K1/S1–S4 zweryfikowane gegenüber częściami z listy TME
- [ ] **DRC przechodzi bez błędów — 0 naruszeń, 0 unconnected nets** (obecnie: 63 naruszenia, 31 niepołączonych połączeń — NIEZGODNE)
- [ ] Gerbery + drill wygenerowane i spakowane w ZIP (TYLKO po czystym DRC)
- [ ] GerbView / PCBView.io potwierdza: otwory na padach, kontur zamknięty

---

## Co zrobić jako pierwsze (przy 63 naruszeniach DRC)

1. Otwórz `nir_tia_pcb/reports/DRC_report.txt` i przeanalizuj wszystkie 63 naruszenia
2. Skup się na **31 niepołączonych połączeniach** — to są najpoważniejsze błędy (brak połączenia elektrycznego):
   - FB1–FB4 (pętle feedback)
   - AIN1–AIN4 (wejścia ADS1115)
   - I²C (SDA, SCL)
   - Sygnały sterujące, LED, klapki, blokady
3. Sprawdź czy poprawka gałęzi VDD3V3 (commit `08ab07e`) została poprawnie zastosowana — połączenia pull-up do szyny zasilania przez B.Cu
4. Sprawdź czy nie ma niepołączonych sieci SUM (potwierdzone: brak w raporcie)
5. Dokończ routing wszystkich nieroutowanych sieci według priorytetów z sekcji KROK 3
6. Uruchom DRC ponownie — musi pokazać 0 naruszeń
7. Dopiero wtedy generuj Gerbery

## Jeśli nie masz KiCad (brak kicad-cli lub GUI)

Szukaj rozwiązania w internecie. Oto co możesz sprawdzić:

1. **Wyszukaj:** „online KiCad PCB editor import netlist gerber export no install”
2. **Sprawdź te serwisy (niezweryfikowane — przetestuj przed użyciem):**
   - https://tools.snapcircuits.tech/ — narzędzia online dla KiCad (netlist → PCB, routing, DRC, Gerbery)
   - https://tools.koppar.ai/ — KiCad DRC, autorouter, Gerber export
   - https://www.pcbjam.com/ — pełny KiCad online w przeglądarce
   - https://pcbeditor.com/ — edytor PCB w przeglądarce, import/export KiCad

**Ważne:** Nie wysyłaj plików projektu do żadnej usługi, dopóki nie zweryfikujesz, że:
- Przyjmuje KiCad netlist (.kicad_net) lub .kicad_pcb
- Wykonuje poprawny routing analogowy (nie prowadzi ścieżek przez węzły SUM)
- Przechodzi DRC z Twoimi regułami
- Eksportuje Gerbery RS-274X + Excellon drill

Jeśli żadne narzędzie online nie spełnia wymagań, szukaj lokalnej instalacji KiCad lub poproś o dostęp do komputera z zainstalowanym KiCad.

---

## Co NIE robić (bezwzględnie)

- ❌ Nie oznaczać pliku jako „gotowy do produkcji” przed ukończeniem **wszystkich** punktów checklisty
- ❌ Nie generować Gerberów przed uruchomieniem DRC i naprawieniem wszystkich błędów
- ❌ Nie pomijać wycięć GND pod węzłami sumowania (kluczowe dla stabilności TIA)
- ❌ Nie łączyć obu stron jakiegokolwiek rezystora do tej samej sieci (zwarcie!)
- ❌ Nie łączyć S1 bezpośrednio z GPIO32 — S1 jest tylko w INTERLOCK_LOOP (sprzętowy interlock lasera); GPIO32 odczytuje stan przez S4 i R_LID
- ❌ Nie pozwalać automatycznemu routerowi prowadzić ścieżek przez węzły SUM

---

## Gdzie zapisać wyniki

Gdy Punkt 1 jest zakończony:

1. Zaktualizowany plik: `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` (pełny routing)
2. Gerbery: folder `nir_tia_pcb/gerbers/` z plikami .gbr
3. Drill: plik .drl w folderze `nir_tia_pcb/gerbers/`
4. ZIP: `nir_tia_pcb/gerbers/NIR_TIA_PCB_v1.zip` (wszystkie Gerbery + drill)
5. Raport DRC: plik tekstowy z wynikami DRC w `nir_tia_pcb/DRC_report.txt`

Wszystkie pliki wypchnąć na branch `arena/b6b60e59-sterownik-pieca-c-o`.

---

## Kiedy Punkt 1 jest zakończony

Punkt 1 uznaje się za zakończony dopiero gdy:
1. Plik `.kicad_pcb` ma pełny routing wszystkich sieci
2. DRC przechodzi bez błędów (zero unconnected nets)
3. Gerbery + drill są wygenerowane i spakowane w ZIP
4. GerbView / PCBView.io potwierdza poprawność

Dopiero wtedy przechodzimy do Punktu 2 (obudowa .stl / .step).

Odpowiedz po polsku.
