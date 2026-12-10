# KROK 1 — ROZWIĄZANIE ONLINE: plik .kicad_pcb bez instalacji KiCad

**Problem:** W środowisku nie ma zainstalowanego KiCad / kicad-cli, więc nie można uruchomić DRC ani wygenerować Gerberów lokalnie.

**Rozwiązanie:** Użycie darmowych narzędzi online (w przeglądarce, bez instalacji), które importują nasz netlist KiCad, robią placement, routing, DRC i eksportują Gerbery.

## Opcje narzędzi online (wybrać jedną)

### Opcja A: SnapCircuits (zalecane — najprostsze)
- **Co robi:** Otwiera KiCad netlist w przeglądarce, placement, auto-routing, DRC, eksport Gerberów, IPC-2581, ODB++
- **Rejestracja:** Nie wymagana
- **Koszt:** Darmowy
- **Link:** https://tools.snapcircuits.tech/
- **Jak użyć:** Wgraj `dokumentacja/netlist_TIA.kicad_net` → obtenu routed PCB → DRC → eksport Gerberów

### Opcja B: Koppar (z DRC i autorouterem)
- **Co robi:** Netlist → routed PCB layout (z placementem), PCB DRC check, KiCad PCB → Gerbery, online Gerber viewer
- **Rejestracja:** Darmowe konto opcjonalne (pierwsze 3 projekty za darmo)
- **Koszt:** Darmowy (pliki usuwane po 24h)
- **Link:** https://tools.koppar.ai/
- **Narzędzia:**
  - Netlist to routed PCB layout: https://tools.koppar.ai/netlist-to-routed-pcb
  - PCB DRC check: https://tools.koppar.ai/kicad-drc
  - KiCad PCB to Gerber: https://tools.koppar.ai/kicad-to-gerber
  - Online PCB viewer: https://tools.koppar.ai/kicad-pcb-viewer

### Opcja C: PCBJam (pełny KiCad online)
- **Co robi:** Pełny KiCad w przeglądarce (WebAssembly), natywne formaty .kicad_pcb, DRC, 3D view, Gerber export
- **Rejestracja:** Wymagana (darmowy dla publicznych projektów)
- **Link:** https://www.pcbjam.com/

### Opcja D: PCBEditor
- **Co robi:** Pełny edytor PCB w przeglądarce, import/export KiCad, DRC, 3D, Gerbery
- **Rejestracja:** Darmowe konto opcjonalne
- **Link:** https://pcbeditor.com/

---

## Proces krok po kroku (dla dowolnego z powyższych narzędzi)

### KROK 1: Przygotuj netlist
Upewnij się, że masz najnowszą wersję netlistu z naszego repo:
```
https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/netlist_TIA.kicad_net
```
Netlist ma **49 komponentów, 30 sieci nazwanych + pusta sieć 0, 123 węzły**.

### KROK 2: Import do narzędzia online
- SnapCircuits: Wgraj netlist → obtienes PCB z placementem
- Koppar: Użyj „Netlist to routed PCB layout” → wgraj netlist → obtienes routed PCB
- PCBJam: Stwórz projekt → importuj netlist lub utwórz schematic z netlistu

### KROK 3: Placement (sprawdź i popraw jeśli trzeba)
Współrzędne z `dokumentacja/LAYOUT_PCB_TIA.md`:
- D1-D4 (BPW34) jak najbliżej U1/U2 (węzeł sumowania ≤ 5-8 mm)
- U3 (ADS1115) blisko U1/U2
- Rf i Cf bezpośrednio przy wyjście/IN- LMC6482
- Wymiary płytki: 80 × 60 mm

### KROK 4: Routing (priorytety)
1. **SUM1-SUM4 (węzły sumowania)** — ścieżki ≤ 5-8 mm, **wycięcie GND pod węzłem** (≥ 3 mm odstęp w B.Cu), Rf i Cf bezpośrednio między OUT a IN- LMC6482
2. **V_BIAS** — dzielnik 47k+1k, ścieżka do IN+ LMC6482
3. **I²C** — SDA/SCL z pull-up 4k7 (R11, R12)
4. **Wyjścia TIA** — Rs 49R9 przed AINx ADS1115
5. **LED z rezystorami** — GPIO → R_LED (220 Ω) → anoda LED → katoda → GND
6. **S4 (odczyt klapki)** — GPIO32 → R_LID (4k7) → S4.1 → S4.2 → GND

### KROK 5: Płaszczyzna GND
- B.Cu: płaszczyzna GND z wycięciami pod węzłami SUM (±3 mm keepout)
- Masa analogowa i cyfrowa w jednym punkcie gwiazdy

### KROK 6: DRC (wymagane przed Gerberami)
- Min. ścieżka: 0,2 mm, min. odstęp: 0,2 mm, min. otwór PTH: 0,3 mm
- **Zero unconnected nets**
- Jeśli DRC znajduje błędy — napraw WSZystkie

### KROK 7: Eksport Gerberów
- Warstwy: F.Cu, B.Cu, F.Silkscreen, B.Silkscreen, F.Mask, B.Mask, Edge.Cuts
- Format: Gerber RS-274X (X2 zalecane)
- Drill: Excellon, ten sam origin
- Wszystko do jednego ZIP

### KROK 8: Weryfikacja w GerbView lub PCBView.io
- https://pcbview.io/ — darmowy viewer, lokalne parsowanie, nic nie uploaduje
- Sprawdź: otwory na padach, kontur zamknięty, wszystkie warstwy

---

## Checklista ukończenia KROKU 1 (WSZYSTKIE MUSZĄ BYĆ ODHAKOWANE)

- [ ] 49 komponentów z netlistu mają footprinty w pliku
- [ ] 30 sieci nazwanych + pusta sieć 0 (34 wpisy total) — poprawna liczba
- [ ] Routing wykonany według priorytetów (SUMx najpierw)
- [ ] Płaszczyzna GND na B.Cu z wycięciami pod węzłami SUM (±3 mm)
- [ ] Footprinty K1/S1–S4 zweryfikowane gegenüber częściami z listy TME
- [ ] DRC przechodzi bez błędów (zero unconnected nets)
- [ ] Gerbery + drill wygenerowane i spakowane w ZIP
- [ ] GerbView / PCBView.io potwierdza: otwory na padach, kontur zamknięty

## Co NIE robić (bezwzględnie)

- ❌ Nie oznaczać pliku jako „gotowy do produkcji” przed ukończeniem **wszystkich** punktów checklisty
- ❌ Nie generować Gerberów przed uruchomieniem DRC i naprawieniem wszystkich błędów
- ❌ Nie pomijać wycięć GND pod węzłami sumowania (kluczowe dla stabilności TIA)
- ❌ Nie łączyć obu stron jakiegokolwiek rezystora do tej samej sieci (zwarcie!)
- ❌ Nie łączyć S1 bezpośrednio z GPIO32 — S1 jest tylko w INTERLOCK_LOOP (sprzętowy interlock lasera)

## Linki źródłowe
- Netlist: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/netlist_TIA.kicad_net
- Schemat: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/SCHEMAT_TIA_C_O.md
- Plan layoutu: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/LAYOUT_PCB_TIA.md

## Kiedy Krok 1 jest zakończony
Krok 1 uznaje się za zakończony dopiero gdy:
1. Plik `.kicad_pcb` (lub odpowiednik) ma pełny routing wszystkich sieci
2. DRC przechodzi bez błędów (zero unconnected nets)
3. Gerbery + drill są wygenerowane i spakowane w ZIP
4. GerbView / PCBView.io potwierdza poprawność

Dopiero wtedy przechodzimy do Kroku 2 (obudowa .stl / .step).

Odpowiedz po polsku.
