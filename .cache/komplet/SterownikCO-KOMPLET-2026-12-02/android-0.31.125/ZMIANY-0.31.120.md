# SterownikCO Android 0.31.120 — wykres „jak regulator widzi piec” (centrala 3.58.33)

Baza: 0.31.119. `versionCode = 31120`, `versionName = "0.31.120"`. Para: **centrala 3.58.33** (`firmware-patch/v3.58.33-wykres-regulatora/`).
Ze starszą centralą aplikacja działa jak 0.31.119 (nowe serie są po prostu puste, karta w Serwach pokazuje notkę).

## Co widać
**Wykres → grupa TEMPERATURA** ma 4 nowe serie (chipsy nad wykresem / arkusz „Wybór serii”):

| seria | styl | skąd | znaczenie |
|---|---|---|---|
| **Kocioł wg reg.** (biała) | kreskowana | `zd_tkor` | czujnik Ogrz. + poprawka artefaktu czujnika na pionie — temperatura, na której regulator naprawdę pracuje |
| **Oczekiwana** (różowa) | kropkowana | `zd_pred` | przewidywana temperatura za `wyprzedzenie` min (dziś 30) |
| Kocioł filtr. (szara, domyślnie wył.) | kropkowana | `zd_tf` | po filtrze EMA — z tego liczony jest trend |
| **Ruchy reg.** (niebieskie) | pionowe kreskowane linie przez cały wykres + strzałka u dołu | `zd_ruch` | minuta, w której regulator ruszył serwami |

Do tego **pasmo „zadana ± histereza”** (jasny pas + kreskowana linia środkowa, np. 54–56 °C) z nastaw `tempZadServo` / `histerServo`
ze statusu — wyłączane w „Narzędziach wykresu” (checkbox „Pasmo regulatora”). Dymek kursora pokazuje wartości serii i „RUCH SERW”;
„Analiza” ma kartę **Ruchy regulatora** (liczba ruchów, ruchów/h, odstępy min/średni/max).

**Serwa → Automatyka → Regulator zdarzeniowy**: karta **REGULATOR TERAZ** (czujnik / wg regulatora / za N min, trend K/min,
poprawka czujnika, licznik ruchów, ostatni ruch) — z obiektu `zd` statusu Firebase, który 3.58.33 dodaje do `/piec/status`.

## Skąd dane i ograniczenia
* Rekord 1 min `piec/telemetry/1m` od 3.58.33 ma opcjonalne pola `zd_tkor`, `zd_tf`, `zd_pred` (°C, 1 miejsce) i `zd_ruch:1`
  — tylko gdy regulator ZDARZENIOWY jest WŁ i ma estymatę. Centrala trzyma je w bocznym buforze 64 min: próbki dosłane
  ze spoola (po utracie internetu > 64 min / po restarcie) ich nie mają → w liniach regulatora będą dziury; czujniki — komplet.
* Historia linii regulatora zaczyna się od chwili wgrania 3.58.33. Rekord bez pól = „brak informacji” (nie „bez ruchu”).
* Punkt „na żywo” (między próbkami) bierze wartości z obiektu `zd` statusu; „ruch” = licznik `ruchy` wzrósł od poprzedniego punktu.
* Cache dnia telemetrii: **v2** (pliki zapisane przez 0.31.119 nie miały pól regulatora) — po aktualizacji dni pobiorą się
  jednorazowo ponownie z chmury.

## Pliki
* `core/Telemetry.kt` — `TelemRow.zd_tkor/zd_tf/zd_pred/zd_ruch`, `TelemPoint.zd_*`/`regMoveOn`, `toPoint()` (zakres `REG_TEMP_RANGE` −20…150 °C),
  `SeriesDef.dash`, 4 nowe `SeriesDef` w `ChartSeries.TEMP` (`reg_ruch` ma `group="pump"` — rysowany jak znacznik, nie skaluje osi °C),
  `BOUNDS`, `value()`, `REG_MOVE_LEVEL`.
* `core/RtdbClient.kt` — `parseRecord` czyta pola `zd_*` (teraz `internal`, pod test kontraktu).
* `core/TelemetryDayCache.kt` — indeksy 13–16, `CACHE_VERSION = 2`.
* `core/PiecState.kt` — `zdTkor/zdTf/zdPred/zdV/zdD/zdRuchy/zdOstRuchMin`, `hasData("zd")`.
* `core/AppModel.kt` — punkt live z `zd`, `liveZdRuchy`, `regulatorBand()`, pref `chartRegBand` (`regBand` w `K_CHART_PREFS`).
* `ui/chart/ChartEngine.kt` — `ChartCanvas(regBand=…)`: pas zadana ± histereza; style `dash`/`dot`; gałąź `reg_ruch` (pionowe kreski);
  serie kreskowane bez wypełnienia gradientem; kursor pomija `reg_ruch`.
* `ui/screens/Charts.kt` — przekazanie `regBand`, opisy serii, checkbox w Narzędziach, dymek „RUCH SERW”, karta analizy ruchów.
* `ui/screens/sheets/Control.kt` — karta „REGULATOR TERAZ” / notka o 3.58.33.
* `app/build.gradle.kts` — 31120 / 0.31.120.
* Testy: `RegulatorChartSeriesTest` (rekord 3.58.33 1:1 z testu PC firmware'u → pola i punkt; rekord 3.58.32 → null/„brak informacji”;
  zakresy/symulacja; `hasValues`; katalog serii i style; skala osi °C z liniami regulatora, bez znaczników; cache v2 round-trip,
  odrzucenie v1, krótki wiersz v2; status `zd` z null-ami i bez obiektu). `OutdoorDiagnosticTemperatureTest` — pliki cache `v:2`.

## Budowa (PC, JDK 21)
```powershell
cd C:\SterownikCO-git; git pull
cd android; .\gradlew assembleDebug
copy .\app\build\outputs\apk\debug\app-debug.apk "$env:USERPROFILE\Desktop\SterownikCO-0.31.120-debug.apk"
```
(`assembleRelease` daje APK niepodpisany — nie zainstaluje się „po” debugowej 0.31.118/119.)
