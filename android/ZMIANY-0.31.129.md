# Android 0.31.129 — widżet: KLAPA · SYBEREK zamiast PANELU w trybie Trociniak (03.12)

Życzenie: w widżecie na ekranie głównym, gdy piec pracuje jako **Trociniak**, kolektor słoneczny nic nie wnosi —
w jego miejscu mają być **pozycje klapy i syberka w %** ze **strzałkami kierunku ruchu**, i ma to zadziałać
**samo po wgraniu APK**, bez przestawiania widżetu.

## Co widać
- Każdy wariant widżetu (2×2, kompaktowy, szeroki), kafelek z czujnikiem **PANEL** → gdy w statusie `wybor = 1`
  (Trociniak), kafelek pokazuje:

  ```
  KLAPA · SYBEREK        (kompakt/szeroki: KLAPA · SYB.)
   28%↑ 100%
  ruch 3 min temu
  ```
  pierwsza liczba = klapa, druga = syberek. Procenty jak w aplikacji i Telegramie: klapa = kąt/1,8 (0–180°),
  syberek = kąt/0,9 (0–90°).
- **Strzałka**: ↑ otwieranie, ↓ zamykanie — przy tej pozycji, która ostatnio się zmieniła. Serwo pokonuje pełen zakres
  w ~3,6 s, więc „w trakcie ruchu” nigdy nie trafi w migawkę (widżet odświeża się ≤ 1/min); kierunek liczony jest
  z porównania kolejnych migawek i pokazywany przez **10 min** od zaobserwowanej zmiany. Brak strzałki = od 10 min
  bez ruchu. Pierwsza migawka po instalacji — bez strzałek (nie ma z czym porównać).
- Mała linijka „ruch N min temu” — ze statusu `zd.ost_ruch_min` (centrala ≥ 3.58.33, ruchy regulatora). Starsza
  centrala lub ruch ręczny → linijka znika. Powyżej 99 min — znika.
- **Kopciuch / Auto** (`wybor` 2/3) lub stara centrala bez pola → kafelek jak dawniej: temperatura PANELU.
  Przełączenie trybu zmienia kafelek przy najbliższym odświeżeniu (pole `wybor` weszło do sygnatury odświeżania).
- Kolory kafelka neutralne (etykieta szara, wartość biała) — pozycje serw nie mają „ciepło/zimno”.

## Technicznie
- Nowy `widget/WidgetServoTile.kt` (czysta logika, bez Androida): `active(wybor, klapa, syberka)`, `klapaPct/syberekPct`,
  `update(prev, klapa, syberek, now)` → `Motion(klapa, syberek, dirK, tsK, dirS, tsS)`, `arrow`, `valueText`, `lastMoveText`,
  `encode/decode` (Prefs `piec_widget_servo_motion`, format `k;s;dirK;tsK;dirS;tsS`).
- `PiecWidget.push()`: sygnatura + `wybor`, `klapa`, `syberka`; przed zapisem migawki aktualizacja `Motion`
  (porównanie z poprzednią). `clear()` kasuje także `Motion`.
- `PiecWidget.views()`: slot z kluczem `t_panel` → gdy `WidgetServoTile.active(...)` rysowany kafelek serw;
  rozmiar tekstu wartości ustawiany jawnie (`setTextViewTextSize`): serwa 13/10/10 sp, temperatura 17/14/13 sp
  (`WidgetSpec.valueSp/servoSp`), bo RemoteViews nie wraca sam do rozmiaru z układu.
- Testy: `app/src/test/.../widget/WidgetServoTileTest.kt` (tryb, zakresy, procenty, kierunek z kolejnych migawek,
  wygaszenie strzałki po 10 min, brakująca pozycja bez fałszywego ruchu, round-trip Prefs, etykiety, „ruch N min temu”).
- Bez zmian w firmware — używa pól `wybor`, `klapa`, `syberka`, `zd.ost_ruch_min` obecnych w statusie Firebase.

## Build
```powershell
cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug; $d=[Environment]::GetFolderPath('Desktop'); copy .\app\build\outputs\apk\debug\app-debug.apk "$d\SterownikCO-0.31.129-debug.apk"; Get-Item "$d\SterownikCO-0.31.129-debug.apk" | Select FullName, LastWriteTime, Length
```
Testy jednostkowe: `.\gradlew testDebugUnitTest --tests "com.sterownikco.pro.widget.WidgetServoTileTest"`.
