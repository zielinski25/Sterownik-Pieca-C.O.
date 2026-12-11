# Android 0.31.126 — potwierdzenie zmiany trybu regulatora + „Dziennik nastaw” (02.12)

Do pary z centralą **3.58.36** (`firmware-patch/v3.58.36-dziennik-nastaw-firebase`). Powód: 02.12 o 05:21 regulator serw
został wyłączony przypadkowym kliknięciem w Telegramie i przez 4 godziny nikt o tym nie wiedział — Firebase nie trzymał
żadnej historii nastaw. Aplikacja wysyła te same komendy `ustaw <pole> <wartość>` co dotąd.

## Zmiany
- **Serwa → Tryb regulatora** — segment nie zmienia trybu od razu: otwiera dialog „Zmienić tryb regulatora?” z obecnym
  i nowym trybem oraz krótkim opisem skutków. Wyłączenie (0 „Jak dawniej”) jest czerwone („Wyłączyć regulator serw?”,
  przycisk „Tak, wyłącz”). Dopiero potwierdzenie wysyła `ustaw trybRegSerw N`. Kliknięcie w już aktywny tryb nic nie robi.
  (`Control.kt`: `RegTrybConfirmDialog`, `regTrybNazwa`).
- **Więcej → Dziennik nastaw** (nowy arkusz `ustlog`, `UstLog.kt`): lista zmian nastaw z Firebase
  `/piec/ustawienia_log/<RRRR-MM-DD>/<GG-MM-SS>-<pole>` (zapisuje centrala 3.58.36+): dzień, godzina, czytelna nazwa pola,
  nowa wartość z jednostką, plakietka źródła (aplikacja / Telegram / WWW / LAN), wersja centrali. Wyłączenie regulatora
  (`trybRegSerw = 0`) podświetlone na czerwono, inna zmiana trybu na żółto. Zakres 3 / 7 / 30 dni (`orderBy=$key` +
  `limitToLast` po kluczach dni — bez indeksu), przycisk Odśwież, czytelny komunikat gdy brak wpisów (starsza centrala).
  (`AppModel.kt`: `UstLogWpis`, `ustLog`, `loadUstLog(dni)`).
- Starsza centrala: dialog działa tak samo, dziennik jest pusty z informacją „pojawi się po pierwszej zmianie nastawy
  na 3.58.36”.

## Build
`cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug` →
`copy .\app\build\outputs\apk\debug\app-debug.apk "$env:USERPROFILE\Desktop\SterownikCO-0.31.126-debug.apk"`.
(JDK 21 + `JAVA_HOME`; `assembleRelease` daje niepodpisany APK — nie używać.)
