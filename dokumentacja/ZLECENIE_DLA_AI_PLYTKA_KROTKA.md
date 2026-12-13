# ZLECENIE — WERSJA KRÓTKA (do wklejenia w czacie z AI)

Cześć. Projektujesz płytkę `NIR_TIA_DRAFT.kicad_pcb` dla sterownika NIR (TIA + ADS1115 + ESP32).
Projekt jest w repozytorium `Sterownik-Pieca-C.O.`, gałąź `arena/b6b60e59-sterownik-pieca-c-o`.

**Dwie rzeczy zmieniły się w BOM od czasu Twojej pracy — sprawdź, czy masz je w pliku:**

1. **ADS1115 to GOTOWY MODUŁ z Allegro** (HW-198, 27,5 × 17 mm, goldpin 1×10),
   a NIE goły układ TSSOP-10. Footprint powinien być `PinHeader_1x10_P2.54mm_Vertical`,
   pinout modułu: 1=VDD, 2=GND, 3=SCL, 4=SDA, 5=ADDR, 6=ALRT, 7=A0, 8=A1, 9=A2, 10=A3.

2. **ESP32 to GOTOWA PŁYTKA DevKit 38-pin** (54,4 × 27,9 mm, 2×19 pinów, rozstaw rzędów 25,4 mm),
   a NIE moduł WROOM-32 SMD. Potrzebne 2× gniazdo `PinSocket_1x19_P2.54mm_Vertical`.

**Nie ma stabilizatora 3,3 V na płytce** — DevKit ma własny AMS1117-3.3 na pinie 3V3 (pin 1).

---

## ODPOWIEDZ NA TE PYTANIA (numerami, konkretnie):

### A. Dostęp do pliku — NAJWAŻNIEJSZE
- A1. Na jakiej gałęzi i jakim commicie jest aktualny `NIR_TIA_DRAFT.kicad_pcb`?
- A2. Czy jest wypchnięty na GitHub? Jeśli nie — czy możesz wypchnąć na `arena/b6b60e59-sterownik-pieca-c-o`?
- A3. Jeśli nie możesz — jak go udostępnisz? (Google Drive / ZIP / wklejenie)

### B. DRC — surowe dane, nie deklaracja
- B1. Wklej **pełny tekst** wyniku DRC (nie streszczenie).
- B2. Jaka była dokładna komenda i **kod wyjścia**?
- B3. Ile unconnected items? Ile violations? Jaka wersja KiCad?
- B4. Czy DRC było robione **po** zmianie U3 i X1 na moduły? (data)
- B5. Czy są jakieś **wykluczenia (exclusions)** w DRC?

### C. Te 7 zwarć — czy je naprawiłeś?
W netliście (commit ec441a4) te rezystory mają **oba piny w tej samej sieci**:

```
R11       -> I2C_SDA
R12       -> I2C_SCL
R_LED1    -> LED1_CTRL
R_LED2    -> LED2_CTRL
R_LED4    -> LED4_CTRL
R_OK      -> LED_OK
R_BLOKADA -> LED_BLOKADA
```
Plus **R10.2** jest w dwóch sieciach: `GND` i `ADDR_GND`.

- C1. Czy w Twoim pliku te rezystory też są zwarte?
- C2. Jeśli nie — jak je rozwiązałeś? (który pin do której sieci)
- C3. Czy poprawiłeś **netlistę**, czy tylko plik .kicad_pcb? Jeśli netlistę — wklej diff.

### D. Placement — czy uwzględnia nowe obudowy
- D1. Wymiar płytki (Edge.Cuts) w mm?
- D2. Czy jest miejsce na moduł ADS 27,5 × 17 mm? Gdzie?
- D3. Czy jest miejsce na DevKit 54,4 × 27,9 mm? Gdzie?
- D4. Rozstaw gniazd X1 — powinno być 25,4 mm. Ile jest?
- D5. Czy jest dostęp do USB micro i przycisków BOOT/EN DevKitu?
- D6. Czy K1 i SS-5GL nie wystają poza krawędź płytki?
- D7. Procent zapełnienia płytki?

### E. Sieci i połączenia
- E1. Ile sieci w pliku? (powinno być 30: 29 nazwanych + pusta)
- E2. Czy wszystkie 49 komponentów ma footprint i pozycję?
- E3. Podaj listę padów **bez sieci** + uzasadnienie dla każdego.

### F. Płaszczyzna GND i węzły SUM (krytyczne dla TIA)
- F1. Czy na B.Cu jest płaszczyzna GND?
- F2. Czy pod SUM1-SUM4 są **wycięcia**? Jaki odstęp (wymagane ≥ 3 mm)?
- F3. Czy ścieżki SUM1-SUM4 są krótsze niż 8 mm?
- F4. Czy Rf i Cf leżą bezpośrednio przy pinach IN−/OUT?
- F5. Czy masa analogowa i cyfrowa schodzą się w jednym punkcie gwiazdy?

### G. Gerbery
- G1. Czy wygenerowane? Czy w ZIP? Nazwa pliku i rozmiar?
- G2. Podaj **listę warstw w ZIP**.
- G3. Czy jest Excellon drill (.drl) i .gbrjob?
- G4. Czy Gerbery są z **po** ostatniego DRC?
- G5. Czy możesz wypchnąć ZIP na GitHub lub udostępnić linkiem?

### H. Zasilanie i interlock
- H1. Czy sieć VDD3V3 idzie na pin 1 (3V3) DevKitu?
- H2. Czy VCC5 idzie na pin 19 (5V) DevKitu?
- H3. Czy jest **klucz (MOSFET/BC337)** dla LASER_EN, czy GPIO steruje laserem bezpośrednio?
- H4. Czy interlock S1+S2+K1 jest w szeregu N.C. i sprzętowy (nie firmware)?

### I. Przekazanie plików
- I1. Lista wszystkich plików, które stworzyłeś (ścieżki).
- I2. Czy są na origin? Jeśli nie — jak je przekażesz?
- I3. Wklej zawartość `DRC_report.txt` i `CHECKLIST_produkcja.md`, jeśli istnieją.

---

**Format odpowiedzi:** numerami (A1, A2, B1…). Przy każdym: konkretna wartość, TAK/NIE,
albo **„nie sprawdzałem"**. Nie pisz ogólników typu „wszystko działa".
Nie pisz „0 naruszeń" bez wklejenia surowego outputu.

**Jeśli możesz odpowiedzieć tylko na 5 rzeczy, odpowiedz na te:**
A1, A2, B1, B2, C1 — plus G5 (czy możesz udostępnić ZIP).
