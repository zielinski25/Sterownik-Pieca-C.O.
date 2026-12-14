# PUNKT 1 — ZLECENIE DLA AI: dokończ plik .kicad_pcb do produkcji (100%)

## Cel
Dokończyć plik `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` tak, aby był **płytką PCB gotową do produkcji**. Warunek końcowy: **0 naruszeń DRC i 0 niepołączonych połączeń**. Dopiero wtedy Gerbery + ZIP.

Nie oznaczaj projektu jako gotowego do produkcji przed spełnieniem wszystkich punktów poniżej.

---

## Pliki źródłowe (w repo GitHub)

| Plik | Link | Co zawiera |
|------|------|------------|
| Netlist KiCad (źródło prawdy) | https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/netlist_TIA.kicad_net | **49 komponentów, 33 nazwane sieci + net 0 (razem 34 wpisy), 123 węzły** |
| Schemat elektryczny | https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/SCHEMAT_TIA_C_O.md | Schemat TIA, reguły layoutu, tablice pinów |
| Plan layoutu | https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/LAYOUT_PCB_TIA.md | Wymiary 80×60 mm, współrzędne komponentów, reguły DRC |
| Plik PCB do uzupełnienia | `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` | Częściowy routing, 34 segmenty, 14 przelotek, 5 stref/keepoutów |
| Raport DRC (najnowszy) | `nir_tia_pcb/reports/DRC_report.txt` | 63 naruszenia, 31 niepołączonych połączeń |

---

## Stan obecny (na podstawie raportu CI `2c879ec`)

### ✅ Zrobione
- 49 footprintów na płytce — wszystkie referencje z netlistu
- S1.1 tylko w sieci INTERLOCK_LOOP (poprawnie)
- Niepołączonych sieci SUM — **brak w raporcie** (poprawione)
- Gałąź VDD3V3 — poprawiona, połączenia pull-up przez B.Cu (commit `08ab07e`)

### ❌ Do zrobienia (KRYTYCZNE)

**31 niepołączonych połączeń:**
- FB1–FB4 (pętle feedback z LMC6482)
- AIN1–AIN4 (wejścia ADS1115)
- SDA/SCL (I²C)
- DS18B20_DATA
- LID_SW (odczyt klapki przez GPIO32)
- INTERLOCK_LOOP (sprzętowy interlock lasera)
- RESET_BTN (przycisk RESET)
- Sygnały LED i sterujące

**63 naruszenia DRC:**
- 49 × brak biblioteki footprintów `NIR_Draft` — trzeba dodać brakujące footprinty lub poprawić odniesienia
- 13 × nadruk na masce (silkscreen pokrywa maskę lutowniczą) — trzeba przesunąć napisy
- 1 × odstęp nadruku od krawędzi płytki — trzeba przesunąć napis bliżej niż dozwolony od Edge.Cuts

**Uwaga:** samo domknięcie 31 niepołączonych połączeń **nie wystarczy** do spełnienia wymogu 0 naruszeń. Trzeba też naprawić 14 naruszeń maske/krawędź i 49 ostrzeżeń biblioteki.

---

## KROK PO KROKU (w tej kolejności)

### KROK 1: Sprawdź import netlistu
Zaimportuj `netlist_TIA.kicad_net` do KiCad (Tools → Update PCB from Schematic). Sprawdź:

- [ ] 49 komponentów na płytce
- [ ] 33 nazwane sieci + pusta sieć 0 (razem 34 wpisy)
- [ ] S1.1 tylko w sieci INTERLOCK_LOOP (nie w LID_SW)
- [ ] S4.1 w sieci LID_SW, S4.2 w sieci GND
- [ ] R13.1 w sieci VDD3V3, R13.2 w sieci DS18B20_DATA
- [ ] R_LID.1 w sieci VDD3V3, R_LID.2 w sieci LID_SW
- [ ] Żaden rezystor nie ma obu pinów w tej samej sieci (zwarcie!)
- [ ] Każdy rezystor LED ma obie strony w różnych sieciach

### KROK 2: Napraw brakujące biblioteki footprintów (NIR_Draft)
49 ostrzeżeń o brakującej bibliotece `NIR_Draft` oznacza, że KiCad nie może znaleźć footprintów dla komponentów.

**Co zrobić:**
1. Otwórz Menedżer Bibliotek Footprintów w KiCad
2. Dodaj bibliotekę zawierającą footprinty `NIR_Draft` lub stwórz nową bibliotekę z tymi nazwami
3. Dla każdego komponentu bez footprintu: przypisz odpowiedni footprint z biblioteki KiCad lub stwórz nowy
4. Weryfikacja: po przypisaniu wszystkich footprintów, liczba ostrzeżeń powinna spaść do 0

### KROK 3: Napraw naruszenia maski i krawędzi
- 13 × nadruk na masce: przesunąć napisy silkscreen z obszarów maski lutowniczej
- 1 × odstęp nadruku od krawędzi: przesunąć napis co najmniej do wymaganego dystansu od Edge.Cuts

### KROK 4: Routing niepołączonych połączeń (priorytety)

#### 4.1 Węzły sumowania SUM1-SUM4 (KRYTYCZNE, zrób jako pierwsze)
```
BPW34 kathoda → LMC6482 IN- → Rf → LMC6482 OUT
                                      ↓
                                    Cf (równolegle z Rf)
```

Wymagania:
- Ścieżki SUMx: jak najkrótsze, **maksymalnie 5-8 mm**
- **Brak płaszczyzny GND pod węzłem sumowania** — wycięcie w warstwie B.Cu pod SUM1-SUM4 i wokół nich (odstęp ≥ 3 mm)
- Żadna inna ścieżka nie przechodzi przez węzeł sumowania
- Rf i Cf bezpośrednio między pin OUT a pin IN- LMC6482
- **Automatyczny router NIE może prowadzić ścieżek przez węzły SUM**

#### 4.2 Sieć V_BIAS
- Dzielnik R9 (47k) + R10 (1k) z 5V do GND, punkt środkowy ≈ 100 mV
- Ścieżka do pinów IN+ U1 (3,5) i U2 (3,5)

#### 4.3 Sieć I²C (SDA/SCL)
- U3 piny 9,10 → ESP32 GPIO21/22
- Pull-up R11, R12 (4k7) do VDD3V3 blisko U3
- Ścieżki równoległe, szerokość 0,2 mm
- **Uwaga:** poprzednia próba routingu AIN na F.Cu造成ła zwarcia przy U3 — wycofać je jeśli zostały

#### 4.4 Wyjścia TIA (AIN1-AIN4)
- LMC6482 OUT → Rs (49R9) → ADS1115 AIN0-AIN3
- Rs tuż przy pinie AINx ADS1115

#### 4.5 Odczyt klapki przez GPIO32 (S4)
- GPIO32 → R_LID (4k7 pull-up do VDD3V3) → S4.1 → S4.2 → GND
- Klapka zamknięta = GPIO32 czyta LOW

#### 4.6 Sprzętowy interlock lasera (INTERLOCK_LOOP)
- S1.1 i S2 (E-stop) w łańcuchu N.C. przez przekaźnik K1
- S1.1 **tylko** w INTERLOCK_LOOP, nie w LID_SW
- K1: cewka 5V, styki zabezpieczające laser

#### 4.7 LED z rezystorami ograniczającymi (5 sieci)
- GPIO25 → R_LED1 (220 Ω) → anoda LED1 → katoda → GND
- GPIO26 → R_LED2 (220 Ω) → anoda LED2 → katoda → GND
- GPIO14 → R_LED4 (220 Ω) → anoda LED4 → katoda → GND
- GPIO → R_OK → anoda LED OK → katoda → GND
- GPIO → R_BLOKADA → anoda LED BLOKADA → katoda → GND

#### 4.8 RESET_BTN (przycisk RESET)
- GPIO lub K1 → S3 (N.O.) → GND lub VDD3V3 zgodnie z netlistą

#### 4.9 Zasilanie i masa
- Masa analogowa i cyfrowa w jednym punkcie gwiazdy przy wejściu zasilania
- Decoupling C5-C8 (100n) przy każdym UKŁADzie scalonym, C9 (10u) na wejściu 5V

### KROK 5: Płaszczyzna GND i wycięcia pod węzłami SUM
- Warstwa B.Cu: płaszczyzna GND
- **Pod węzłami sumowania SUM1-SUM4 i wokół nich (odstęp ≥ 3 mm) wyciąć płaszczyznę GND** — keepout
- Kluczowe dla stabilności TIA

### KROK 6: Zweryfikuj footprinty K1/S1–S4
- K1 — przekaźnik safety 5V (cewka + styki)
- S1 — klapka komory N.C. (w pętli INTERLOCK_LOOP)
- S2 — E-stop N.C. (w pętli INTERLOCK_LOOP)
- S3 — przycisk RESET N.O.
- S4 — styk klapki do odczytu przez GPIO32 (w sieci LID_SW)

### KROK 7: Uruchom DRC w KiCad
Inspect → Design Rules Checker. Wymagania:

- [ ] Min. szerokość ścieżki: 0,2 mm
- [ ] Min. odstęp ścieżek: 0,2 mm
- [ ] Min. otwór PTH: 0,3 mm
- [ ] Min. annular ring: 0,12 mm
- [ ] **0 naruszeń DRC** (obecnie: 63)
- [ ] **0 niepołączonych połączeń** (obecnie: 31)
- [ ] 0 ostrzeżeń o brakujących bibliotekach (obecnie: 49)
- [ ] 0 ostrzeżeń o masce (obecnie: 13)
- [ ] 0 ostrzeżeń o krawędzi (obecnie: 1)

Jeśli DRC znajduje błędy — **napraw WSZystkie przed przejściem dalej**.

### KROK 8: Wygeneruj Gerbery (TYLKO po czystym DRC)
File → Fabrication Outputs → Gerbers (.gbr):
- Warstwy: F.Cu, B.Cu, F.Silkscreen, B.Silkscreen, F.Mask, B.Mask, Edge.Cuts
- Opcje: Gerber X2, Include netlist attributes, Check zone fills before plotting

Generate Drill Files → Excellon, ten sam origin co Gerbery.

Wszystko spakuj do jednego ZIP: `nir_tia_pcb/gerbers/NIR_TIA_PCB_v1.zip`

### KROK 9: Weryfikacja w GerbView lub PCBView.io
- https://pcbview.io/ — darmowy viewer, lokalne parsowanie
- Sprawdź: otwory na padach, kontur zamknięty, wszystkie warstwy obecne

---

## Checklista ukończenia PUNKTU 1 (WSZYSTKIE MUSZĄ BYĆ ODHAKOWANE)

- [ ] 49 komponentów z netlistu mają footprinty w pliku
- [ ] 33 nazwane sieci + pusta sieć 0 (razem 34 wpisy)
- [ ] Pełny routing wszystkich sieci (brak nieroutowanych połączeń)
- [ ] Płaszczyzna GND na B.Cu z wycięciami pod węzłami SUM (±3 mm)
- [ ] Footprinty K1/S1–S4 zweryfikowane gegenüber częściami z listy TME
- [ ] **DRC: 0 naruszeń, 0 unconnected nets** (obecnie: 63 / 31 — NIEZGODNE)
- [ ] 0 ostrzeżeń o bibliotece NIR_Draft (obecnie: 49)
- [ ] 0 ostrzeżeń o nadruku na masce (obecnie: 13)
- [ ] 0 ostrzeżeń o odstępie nadruku od krawędzi (obecnie: 1)
- [ ] Gerbery + drill wygenerowane i spakowane w ZIP (TYLKO po czystym DRC)
- [ ] GerbView / PCBView.io potwierdza: otwory na padach, kontur zamknięty

---

## Co NIE robić (bezwzględnie)

- ❌ Nie oznaczać pliku jako „gotowy do produkcji” przed ukończeniem **wszystkich** punktów checklisty
- ❌ Nie generować Gerberów przed uruchomieniem DRC i naprawieniem **wszystkich** błędów (63 naruszeń + 31 niepołączonych)
- ❌ Nie pomijać wycięć GND pod węzłami sumowania (kluczowe dla stabilności TIA)
- ❌ Nie łączyć obu stron jakiegokolwiek rezystora do tej samej sieci (zwarcie!)
- ❌ Nie łączyć S1 bezpośrednio z GPIO32 — S1 jest tylko w INTERLOCK_LOOP (sprzętowy interlock lasera)
- ❌ Nie prowadzić ścieżek przez węzły SUM automatycznym routerem
- ❌ Nie zostawiać błędnych połączeń na PCB (przykład: wycofana próba routingu AIN na F.Cu造成ła zwarcia przy U3)

---

## Jeśli nie masz KiCad lokalnie

Jeśli nie masz zainstalowanego KiCad / kicad-cli / pcbnew:

1. Szukaj rozwiązania w internecie: narzędzia online importujące netlist KiCad, wykonujące routing, DRC i eksportujące Gerbery
2. Sprawdź: https://tools.snapcircuits.tech/, https://tools.koppar.ai/, https://www.pcbjam.com/, https://pcbeditor.com/
3. **Nie wysyłaj plików projektu** dopóki nie zweryfikujesz, że serwis spełnia wszystkie wymagania (poprawny routing analogowy, DRC, Gerber RS-274X + Excellon)
4. Weryfikacja DRC odbywa się przez CI (nie lokalnie)

---

## Gdzie zapisać wyniki (po ukończeniu Punktu 1)

1. Zaktualizowany plik: `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` (pełny routing)
2. Raport DRC: `nir_tia_pcb/reports/DRC_report.txt` (musi pokazać 0/0)
3. Gerbery: `nir_tia_pcb/gerbers/` (pliki .gbr)
4. Drill: `nir_tia_pcb/gerbers/*.drl` (Excellon)
5. ZIP: `nir_tia_pcb/gerbers/NIR_TIA_PCB_v1.zip`

Wszystkie pliki wypchnąć na swoją gałąź roboczą (np. `arena/e444d442-sterownik-pieca-c-o`).

---

## Kiedy Punkt 1 jest zakończony

Punkt 1 uznaje się za zakończony dopiero gdy **WSZystkie** poniższe warunki są spełnione:

1. Plik `.kicad_pcb` ma pełny routing wszystkich sieci
2. DRC przechodzi bez błędów: **0 naruszeń, 0 unconnected nets**
3. 0 ostrzeżeń o brakujących bibliotekach footprintów
4. 0 ostrzeżeń o masce i krawędzi
5. Gerbery + Excellon drill są wygenerowane i spakowane w ZIP
6. GerbView / PCBView.io potwierdza poprawność

Dopiero wtedy przechodzimy do Punktu 2 (obudowa .stl / .step).

Odpowiedz po polsku.
