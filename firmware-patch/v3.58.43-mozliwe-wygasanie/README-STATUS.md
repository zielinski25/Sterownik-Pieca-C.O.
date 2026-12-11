# Wydanie centrali 3.58.43 / Android 0.31.133 — stan

## Zakres

Informacyjne ostrzeżenie „Możliwe wygasanie / Dołóż”. Ostrzeżenie nie zmienia sterowania PI, serw, pompy ani brzęczyka centrali i pozostaje oddzielone od alarmów dymu oraz przegrzania. Poprawka geometrii klapy/szpulki nie jest częścią tego wydania.

## Zachowanie

- Warunek wygasania jest oceniany przez `src/WygasanieRule.h`; domyślne nastawy progu/długości warunku to 90% i 30 min. Nastawy 70–100% oraz 5–240 min są dostępne dla centrali, WWW, aplikacji i Telegrama.
- Przypomnienia są ponawiane co 15 min. Komenda `wygasanie_mute` zapisuje wspólne potwierdzenie w centrali, aby zatrzymać dalsze powtórki u monitorowanych klientów.
- Android 0.31.133 tworzy osobne pełnoekranowe powiadomienie z czterema piknięciami. W tle status jest odpytywany mniej więcej co 60 s, więc alert telefonu może przyjść później niż wiadomość Telegram.
- Telegram pozostaje kierowany na czat właściciela skonfigurowany w centrali. To ostrzeżenie nie steruje piecem.

## Testy i ograniczenia

- `tests/uruchom_test_wygasanie.sh` przechodzi: test reguły C++11 z ASan/UBSan oraz kontrole punktów integracji, statusu i wspólnego potwierdzenia.
- Poprawiono test Androida, który błędnie klasyfikował tryb PI `2` jako nieprawidłowy; nieprawidłowy jest `3`. Zmiana jest na gałęzi wydania.
- Pełnego PlatformIO build centrali nie wykonano w sandboxie. Pełny build Gradle po poprawce testu wymaga ponownego uruchomienia lokalnie.

## Kanoniczne źródła

- `src/main_centrala.cpp`
- `src/WygasanieRule.h`
- `tests/test_wygasanie_rule.cpp`
- `tests/uruchom_test_wygasanie.sh`

Pełny pakiet i plik źródłowy znajdują się również w Google Drive; linki są w głównym `KOMPLET.md`. Nie dodawaj wygenerowanych ZIP-ów ani kopii `.cpp` do Git — źródła kanoniczne są już śledzone w tym repozytorium.
