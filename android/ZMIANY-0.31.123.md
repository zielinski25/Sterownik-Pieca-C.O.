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
