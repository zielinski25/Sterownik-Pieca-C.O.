# SterownikCO — indeks aktualnego wydania

**Wydanie:** centrala 3.58.43 · Android 0.31.133

**Gałąź:** `arena/fd188517-sterownik-pieca-c-o` · **PR:** [#24](https://github.com/zielinski25/Sterownik-Pieca-C.O./pull/24)

## Co zawiera

- Ostrzeżenie „Możliwe wygasanie” jest informacyjne i niezależne od alarmów dymu/przegrzania.
- Aplikacja pokazuje osobny ekran pełnoekranowy z czterema krótkimi piknięciami; sterownik ponawia ostrzeżenie co 15 minut do wspólnego potwierdzenia `wygasanie_mute`.
- Potwierdzenie przyjęte przez centralę synchronizuje wyciszenie między monitorowanymi telefonami.
- Telegram pozostaje powiadomieniem wysyłanym na czat właściciela skonfigurowany w centrali. Ostrzeżenie nie używa brzęczyka centrali i nie zmienia pracy PI, serw ani pompy.

## Źródła i kopie

Wszystkie źródła są w Git na powyższej gałęzi. Najważniejsze pliki:

- `android/` — aplikacja 0.31.133.
- `firmware-patch/v3.58.43-mozliwe-wygasanie/src/` — `main_centrala.cpp` i `WygasanieRule.h`.
- `firmware-patch/v3.58.43-mozliwe-wygasanie/tests/` — testy reguły i integracji.
- `podglad-wygasanie-telefon.html` — podgląd ekranu ostrzeżenia.

Kopie wydania na Google Drive:

- [Android 0.31.133 — pełny projekt ZIP](https://drive.google.com/file/d/1P1c9Z5hMrWnb4K4J9hDoHXZPCfsTUS3F/view?usp=drivesdk)
- [Centrala 3.58.43 — pakiet z przypomnieniem co 15 min](https://drive.google.com/file/d/1ZQHWz_-zFrUu1uMYPQClQ_J7hZol9uRd/view?usp=drivesdk)
- [Centrala 3.58.43 — plik źródłowy do PlatformIO](https://drive.google.com/file/d/1BXEohfLNLqSYUkTuY4V1yZ2T-a8kVQVM/view?usp=drivesdk)

## Budowa Androida w PowerShell

Z katalogu głównego sklonowanego repozytorium:

```powershell
git pull
cd .\android
powershell -NoProfile -ExecutionPolicy Bypass -File .\BUDUJ-ANDROID.ps1
$apk = Get-ChildItem "$env:USERPROFILE\Downloads\SterownikCO-0.31.133-debug.apk"
Copy-Item $apk.FullName "$env:USERPROFILE\Desktop\SterownikCO-0.31.133.apk" -Force
```

Skrypt wykonuje testy jednostkowe i buduje APK. Jeżeli test lub kompilacja zakończy się błędem, nie kopiuje nieudanego APK.

## Weryfikacja i ograniczenia

- Test firmware’u `firmware-patch/v3.58.43-mozliwe-wygasanie/tests/uruchom_test_wygasanie.sh` przechodzi w środowisku hostowym.
- Testy Androida wcześniej wykryły błędne założenie o poprawnym trybie PI; test poprawiono i wypchnięto na tę samą gałąź. Pełny lokalny build Gradle po tej poprawce wymaga ponownego uruchomienia przez użytkownika.
- Pełnego PlatformIO build centrali nie wykonano w sandboxie. Powiadomienie aplikacji zostało potwierdzone na telefonie; dotarło około minutę po Telegramie, zgodnie z odpytywaniem stanu w tle co ok. 60 s.
