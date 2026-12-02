# Pełne pakiety (ZIP) — kopie 1:1 tego, co leży na Google Drive `01-Aktualne`

Nie łatki — kompletne, samowystarczalne paczki. Każda nowa wersja dokłada tu swój ZIP (stare zostają w historii gita,
w folderze trzymamy tylko aktualne). Opis całości i stan na sprzęcie: `../KOMPLET.md`.

| plik | zawartość | SHA-256 |
|---|---|---|
| `SterownikCO-KOMPLET-2026-12-02.zip` | wyd. 14: `android-0.31.125/` (pełny projekt Gradle), `centrala-3.58.35/`, `centrala-3.58.34/`, `centrala-3.58.33-WGRANA/` (każda: `src/main_centrala.cpp` + README + CZYTAJ-NAJPIERW + patch + testy + WYNIKI), `panel-lcd-1.5.20/` (pełny projekt PlatformIO), `www/Piec.html`, `dokumenty/` (analizy, symulatory, mapa czujników), `CZYTAJ-MNIE.md` | patrz `SHA256SUMS.txt` |
| `SterownikCO-Android-0.31.125-PELNY-PROJEKT.zip` | sam projekt Androida 0.31.125 — rozpakuj i `.\gradlew assembleDebug` (JDK 21) | patrz `SHA256SUMS.txt` |
| `SterownikCO-Centrala-3.58.35-PELNY-PAKIET.zip` | sama centrala 3.58.35 — `src/main_centrala.cpp` do PlatformIO (`esp32-s3-ota`), reszta do czytania/testów | patrz `SHA256SUMS.txt` |

Bez `secrets.h` i bez `platformio.ini` centrali (hasło OTA) — te zostają tylko na PC / prywatnie na Drive.
