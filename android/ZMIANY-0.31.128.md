# Android 0.31.128 — seria „Powietrze PI” na wykresie (02.12)

Para: **centrala 3.58.37** (`firmware-patch/v3.58.37-powietrze-pi-wykres`) — nowe pole `zd_u` (0–100 %) w rekordzie telemetrii
1 min, tylko w trybie **Ciągły PI**. Starsza centrala / tryby Podstawowy i Trend → pole nieobecne → linia pusta.

## Co widać
- **Wykresy → grupa SERWA**: nowy chip **„Powietrze PI”** (niebieska kreskowana, oś % jak Klapa/Syberek, domyślnie włączony).
  Pokazuje, ile powietrza regulator *chce*, zanim serwa ruszą (ruszają dopiero przy różnicy kąta ≥ 10°, nie częściej niż co 5 min).
  Dzięki temu widać np.: 15:44 skok na 100 % (piec zimny, pełne powietrze), 16:15–16:50 zejście do 0 (przestrzał nad zadaną).
  „100 % i temperatura nie rośnie” = kończy się paliwo.
- Dymek nad próbką: `Powietrze PI: 37 %`. Opis chipa w liście przebiegów.
- Punkt „na żywo” (ostatnia próbka ze statusu) bierze `zd.u` ze statusu centrali (3.58.34+) — więc linia kończy się
  aktualną wartością nawet zanim przyjdzie rekord 1 min.

## Nastawy: bez „−/+”
Na życzenie: w wierszach nastaw zostaje **sama wartość z „▾”** — dotknięcie otwiera listę (zakres pola, przewinięta do bieżącej),
dotknięcie pozycji = wysyłka. Przyciski „−” i „+” z 0.31.127 usunięte (`Kit.kt`: `NumRow`, `NumMiniBtn` skasowany). Echo
„Wysyłanie X… czekam na potwierdzenie centrali” bez zmian.

## Technicznie
- `TelemRow.zd_u` / `TelemPoint.zd_u` (`Telemetry.kt`), parser RTDB (`RtdbClient.kt`), cache dzienny (indeks 17, bez zmiany wersji
  — starsze pliki są krótsze → null), pamięć telefonu (`TelemetryCache` kolumna 23, stare wiersze → null), punkt live (`AppModel`).
- `ChartSeries.SERVO += SeriesDef("reg_u", "Powietrze PI", "zd_u", group "position", dash)`; `BOUNDS["zd_u"] = 0..100`;
  `filterGlitches` pomija `zd_u` (wartość policzona przez regulator, skoki 0→100 są prawdziwe).

## Build
```powershell
cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug; $d=[Environment]::GetFolderPath('Desktop'); copy .\app\build\outputs\apk\debug\app-debug.apk "$d\SterownikCO-0.31.128-debug.apk"; Get-Item "$d\SterownikCO-0.31.128-debug.apk" | Select FullName, LastWriteTime, Length
```
