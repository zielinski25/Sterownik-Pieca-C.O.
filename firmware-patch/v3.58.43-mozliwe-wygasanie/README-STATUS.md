# Wydanie 3.58.43 / Android 0.31.131 — stan

**Zakres 3.58.43:** wyłącznie informacyjne ostrzeżenie „Możliwe wygasanie / Dołóż”. Geometria klapy/szpulki pozostaje dla 3.58.44 po podaniu wymiarów.

## Implementacja i testy

- Maszyna stanów `src/WygasanieRule.h`: aktywacja tylko w PI, `zd.u >= dolozU` (domyślnie 90%) przez `dolozMin` (30 min), kocioł poniżej zadanej, `zd.v <= 0`. Reset: temperatura osiąga zadaną albo powietrze <70% przez 10 min. Brak próbki/luka >90 s przerywa licznik ciągłości.
- Nie ma zapisu do regulatora PI/`zd.u`, serw ani pompy. Status WWW/Firebase, aplikacja i Telegram informują; Telegram ponawia co 60 min tylko gdy przesłanki nadal trwają.
- Nastawy 70–100% i 5–240 min obsługują NVS, WWW/API, Telegram `/ustaw` i aplikacja.
- `tests/uruchom_test_wygasanie.sh` przeszedł: C++11 + ASan/UBSan, test warunków/resetów/przypomnienia oraz statyczne integracje. JS PWA/WWW przechodzi `node --check`.
- Symulacja obu eksportów historycznych została wykonana. Nie rozstrzyga epizodu: eksport (2) ma 0/1046 `zd_u`, eksport (4) ma 339/1428 (maks. 59%); obu brakuje trybu i temperatury zadanej.

## Artefakty źródłowe utworzone w workspace

- `SterownikCO-Centrala-3.58.43-PELNY-PAKIET.zip`
- `main_centrala-3.58.43-DO-WGRANIA-2026-12-07.cpp`
- `SterownikCO-Android-0.31.131-PELNY-PROJEKT.zip`
- `KOMPLET.md`

ZIP-y przeszły kontrolę integralności `unzip -t`. Nie zostały jeszcze wysłane na Drive ani poprzednie pliki nie zostały przeniesione.

## Ograniczenia kompilacji

- Android 0.31.131 bazuje na pełnym projekcie 0.31.130 wskazanym przez użytkownika na Drive (`SterownikCO-Android-0.31.130-PELNY-PROJEKT.zip`, ID `1QSogva82r5mcrXEIXCsCaFRqv9_xNAno`; metadane potwierdzone). JDK 17 udało się uruchomić w sandboxie, ale Gradle wrapper nie pobrał Gradle 8.9 z `services.gradle.org` (SSL/network policy), więc Android build/test nie doszedł do kompilacji. Gotowy one-liner dla aktywnej gałęzi jest w `KOMPLET.md`.
- Pełnego ESP32/PlatformIO build nie wykonano w sandboxie (brak PlatformIO/ESP32 toolchain). Użytkownik buduje i wgrywa centralę sam w env `esp32-s3-ota`.
- Zmiany w źródłach pozostają w roboczym stanie na aktywnej gałęzi Arena `arena/fd188517-sterownik-pieca-c-o`; tej sesji nie wolno przełączać na inną gałąź.
