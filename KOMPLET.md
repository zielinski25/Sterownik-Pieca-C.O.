# KOMPLET — SterownikCO

## 2026-12-07 — centrala 3.58.43 / Android 0.31.131

- Zakres firmware 3.58.43: wyłącznie informacyjne „Możliwe wygasanie / Dołóż”; brak zmian sterowania PI, serw i pompy. Poprawka geometrii klapy/szpulki nie wchodzi w skład tego wydania i pozostaje dla 3.58.44 po podaniu wymiarów.
- Zakres Android 0.31.131: osobny baner i pojedyncze powiadomienie informacyjne, parser statusu, nastawy ostrzeżenia oraz usunięte przestarzałe podpowiedzi PI „Wyprzedzenie: przy PI zalecane 10” i „Ti 50–90 spokojniej”.
- Baza: centrala `main_centrala-3.58.42-DO-WGRANIA-03.12.cpp` (Drive ID `1NBAnwpiuyMJ5vXG5q5r8XWqudgLfd-gK`); Android `SterownikCO-Android-0.31.130-PELNY-PROJEKT.zip` (Drive ID `1QSogva82r5mcrXEIXCsCaFRqv9_xNAno`).
- Pełne artefakty w Drive `01-Aktualne`: `SterownikCO-Centrala-3.58.43-PELNY-PAKIET.zip`, `main_centrala-3.58.43-DO-WGRANIA-2026-12-07.cpp`, `SterownikCO-Android-0.31.131-PELNY-PROJEKT.zip` i ten plik `KOMPLET.md`. Poprzednie pliki centrali 3.58.42 (ZIP + CPP) i Android 0.31.130 zostały przeniesione do `02`.
- Nastawy `dolozU` (70–100%, domyślnie 90) i `dolozMin` (5–240 min, domyślnie 30) dostępne w aplikacji / WWW / Telegram i zapisywane w NVS.
- Weryfikacja wykonana: C++11 test maszyny stanów z ASan/UBSan; testy statycznych punktów integracji firmware; `node --check` dla PWA i strony WWW; symulacja obu dostępnych eksportów historycznych. Eksporty nie zawierają wszystkich sygnałów wejściowych (braki `zd_u`, trybu i temperatury zadanej), więc symulacja nie rozstrzyga, czy obejmują zgłoszony epizod.
- Ograniczenie środowiska: pełny Gradle/Android build nie doszedł do kompilacji — wrapper nie może pobrać Gradle z `services.gradle.org` w tym sandboxie. Pełnego PlatformIO ESP32 build nie wykonano w sandboxie. APK buduje użytkownik lokalnie poleceniem niżej; centralę kompiluje sam w PlatformIO `esp32-s3-ota`.
- Zmiany źródłowe sesji pozostają na aktywnej gałęzi Arena `arena/fd188517-sterownik-pieca-c-o`; tej sesji nie wolno przełączać na inną gałąź.

## Polecenie PowerShell — Android 0.31.131

```powershell
$d="$env:USERPROFILE\Desktop"; $r="C:\SterownikCO-git"; if(!(Test-Path $r)){git clone -b arena/fd188517-sterownik-pieca-c-o https://github.com/zielinski25/Sterownik-Pieca-C.O. $r}; cd $r; git checkout arena/fd188517-sterownik-pieca-c-o; git pull; cd android; .\gradlew clean assembleDebug; Copy-Item app\build\outputs\apk\debug\app-debug.apk "$d\SterownikCO-0.31.131.apk" -Force; explorer $d
```
