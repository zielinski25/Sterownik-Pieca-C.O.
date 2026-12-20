# Zmiany w 0.31.159

- **`TelemetryChartTest`**: test `forecastSeriesExposeWeatherValuesAndUseUnitAwareAxes` włącza (`on = true`) serię `meteo_gust` przed sprawdzeniem zakresu osi wiatru — domyślnie w `ChartSeries.WEATHER` porywy są wyłączone (`on = false`), więc `buildChartView` słusznie skalował oś tylko do `meteo_wind` (`27.0 < 31.0`), co przerywało `testDebugUnitTest` podczas budowania APK.
- **`BUDUJ-ANDROID.ps1`**: kopiuje gotowy plik APK zarówno do `Downloads\SterownikCO-0.31.159-debug.apk`, jak i na Pulpit (`Desktop\SterownikCO-0.31.159-debug.apk`).
