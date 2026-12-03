# Pełne pakiety (ZIP) — kopie 1:1 tego, co leży na Google Drive `01-Aktualne`

Nie łatki — kompletne, samowystarczalne paczki. Każda nowa wersja dokłada tu swój ZIP (stare zostają w historii gita,
w folderze trzymamy tylko aktualne). Opis całości i stan na sprzęcie: `../KOMPLET.md`.

| plik | zawartość | SHA-256 |
|---|---|---|
| `SterownikCO-KOMPLET-2026-12-02-w15.zip` | wyd. 15: `android-0.31.126/` (pełny projekt Gradle), `centrala-3.58.36/`, `centrala-3.58.35/`, `centrala-3.58.33-WGRANA/` (każda: `src/main_centrala.cpp` + README + CZYTAJ-NAJPIERW + patch + testy + WYNIKI), `panel-lcd-1.5.20/` (pełny projekt PlatformIO), `www/Piec.html`, `dokumenty/` (analizy, symulatory, mapa czujników), `CZYTAJ-MNIE.md` | patrz `SHA256SUMS.txt` |
| `SterownikCO-Android-0.31.130-PELNY-PROJEKT.zip` | pełny projekt Androida 0.31.130 (03.12) — rozpakuj i `.\gradlew assembleDebug` (JDK 21); zawiera 0.31.127–130 (wykres PI, naprawa komend, widżet KLAPA · SYBEREK, nastawy PI Kp/Ti). Drive `01-Aktualne`: https://drive.google.com/file/d/1QSogva82r5mcrXEIXCsCaFRqv9_xNAno/view | patrz `SHA256SUMS.txt` |
| `SterownikCO-Centrala-3.58.42-PELNY-PAKIET.zip` | pełna centrala 3.58.42 (03.12) — `src/main_centrala.cpp` do PlatformIO (`esp32-s3-ota`), README, CZYTAJ-NAJPIERW, patch 3.58.41→42, testy PC. Drive `01-Aktualne`: https://drive.google.com/file/d/1m-p45CTWVxqZn1xPyUdSc9pytFf8tKxv/view | patrz `SHA256SUMS.txt` |

Bez `secrets.h` i bez `platformio.ini` centrali (hasło OTA) — te zostają tylko na PC / prywatnie na Drive.
