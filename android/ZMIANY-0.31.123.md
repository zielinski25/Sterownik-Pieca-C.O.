# Android 0.31.123 — celownik wie, że serwa są na granicy (01.12, ~18:00)

Poprawki po obserwacji 01.12 16:32–17:48: klapa 36/36° i syberek 90/90° (wszystko na 100 %),
a celownik na wykresie dalej pisał „celuje za nisko → otworzy”.

## Zmiany
- **Celownik**: gdy klapa i syberek stoją na górnej granicy zakresu roboczego (katMaxKlapy / 90°),
  podpis brzmi „celuje za nisko — **wszystko już otwarte (100 %)**”; analogicznie na dolnej granicy
  „— wszystko już domknięte”. Nowa funkcja `AppModel.regulatorRoom()` (+1 / −1 / 0) z pozycji serw w statusie.
- **Analiza → „Różnica temperatur A − B”**: dla serii regulatora (Kocioł wg reg., Oczekiwana, Po filtrze)
  wartość brana z ostatniej próbki wykresu — wcześniej „— °C”, bo tych pól nie ma w `/piec/status`.
  W podpisie widać oba składniki.
- (z 0.31.122, po 16:30) pamięć `TelemetryCache` zapisuje pola regulatora; jednostki wszędzie °C.

## Build
`cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug` → `app\build\outputs\apk\debug\app-debug.apk`.

## Dopisek 21:55 — procenty serw na wykresie
- **Błąd:** wykres rysował klapę jako % pełnego zakresu serwa (0–180°), więc klapa 36/36° (100 % w Dashboardzie
  i arkuszu Serwo) wyglądała jak **20 %**, a po zmianie katMaxKlapy na 72 — jak 40 %. Syberek analogicznie
  (ale przy katMinSyberka 45 i pozycji 90° wychodziło 100 %, więc nie rzucało się w oczy).
- **Teraz:** `ChartSeries.value()` przelicza na % **zakresu roboczego** (0..katMaxKlapy / katMinSyberka..90) —
  te same liczby co na Dashboardzie. Pamięć telefonu i archiwum bez zmian (trzymają % pełnego zakresu),
  przeliczenie jest tylko przy rysowaniu, wg **bieżących** nastaw — dlatego historia sprzed zmiany katMaxKlapy
  36 → 72 pokaże dawne „100 %” jako 50 % (co fizycznie jest prawdą: połowa powietrza).
- Podpis przy „Kąt klapy = 100 %” poprawiony (36 ≈ połowa powietrza, 72 ≈ 90 %, 81 = pełny otwór).
