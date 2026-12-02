# SterownikCO — KOMPLET (stan na 2.12.2026, wyd. 15)

Jedno miejsce z wszystkim, co potrzebne do odtworzenia każdego elementu systemu.
Źródłem prawdy jest **to repozytorium** (`zielinski25/Sterownik-Pieca-C.O.`, gałąź
`arena/f170eab1-sterownik-pieca-c-o`, PR #22). **Pełne pakiety (ZIP) są też w repo — folder `pakiety/`** — i na
Google Drive → `01-Aktualne` (`SterownikCO-KOMPLET-2026-12-02-w15.zip`). Żadnych samych łatek: każda wersja centrali
to kompletny `src/main_centrala.cpp` + README + CZYTAJ-NAJPIERW + testy (patch jest tylko dodatkiem do przeglądu zmian),
każda wersja aplikacji to pełny projekt Gradle.

| element | wersja | gdzie w repo | gdzie w ZIP-ie KOMPLET | stan na sprzęcie |
|---|---|---|---|---|
| Aplikacja Android | **0.31.126** (`com.sterownikco.pro`) | `android/` (+ `pakiety/SterownikCO-Android-0.31.126-PELNY-PROJEKT.zip`) | `android-0.31.126/` | do zbudowania (`assembleDebug`, JDK 21); dialog potwierdzenia przed zmianą trybu regulatora + „Więcej → Dziennik nastaw” (Firebase `/piec/ustawienia_log`); zawiera 0.31.121–125 (tryb PI, wykres %, karta REGULATOR TERAZ, nastawy wg trybu) |
| Centrala ESP32-S3 | **v3.58.36** (`main_centrala.cpp`) | `firmware-patch/v3.58.36-dziennik-nastaw-firebase/` (+ `pakiety/SterownikCO-Centrala-3.58.36-PELNY-PAKIET.zip`) | `centrala-3.58.36/` | dostarczona 2.12 — dziennik nastaw w Firebase, zmiana trybu regulatora w Telegramie tylko przez menu wyboru (+ TAK/NIE przy wyłączeniu), ostrzeżenie Telegram przy każdej zmianie trybu; zawiera 3.58.34 (PI) i 3.58.35 (nastawy wg trybu); **nie wgrana** (po wgraniu nic się samo nie zmienia); `platformio.ini` bez zmian |
| Centrala — 3.58.35 | v3.58.35 | `firmware-patch/v3.58.35-nastawy-wg-trybu/` | `centrala-3.58.35/` | nastawy wg trybu; nie wgrana (zastąpiona przez 3.58.36, która ją zawiera) |
| Centrala — 3.58.34 | v3.58.34 | `firmware-patch/v3.58.34-regulator-pi/` | — | regulator PI na powietrzu; wgranie niepotwierdzone (zawarta w 3.58.35/36) |
| Centrala — 3.58.33 | v3.58.33 | `firmware-patch/v3.58.33-wykres-regulatora/` | `centrala-3.58.33-WGRANA/` | **WGRANA 1.12 ~14:04 OTA** — potwierdzona telemetrią (pola `zd_*`); zawiera 3.58.24–32 |
| Centrala — 3.58.30–32 | — | `firmware-patch/v3.58.3x-*/` | — | wgrane 1.12 kolejno (regulator zdarzeniowy, Telegram `/nastawy`, przyciski − / +) |
| Centrala — poprzednia | v3.58.23 | `firmware-patch/v3.58.23-dht22-u2/` | — | wgrana 28.11, zastąpiona |
| Panel LCD (ESP32 + ILI9341) | **v1.5.20** | `LCD-Centrali/` (pełny projekt PlatformIO) | `panel-lcd-1.5.20/` | wgrana v1.5.20 (test dźwięku — czeka na raport) |
| Strona WWW centrali | wbudowana w firmware; kopia robocza | `Piec.html` | `www/Piec.html` | — |
| Analizy i symulatory | — | `analizy/`, `narzedzia/symulator-serw/`, `narzedzia/symulator-wykresu-regulatora/` | `dokumenty/` | — |
| Mapa czujników | — | `MAPA_CZUJNIKOW.md` | `dokumenty/` | — |

## Jak zbudować

**Android** — `cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug` (JDK 21 w `JAVA_HOME`), APK:
`app\build\outputs\apk\debug\app-debug.apk` (albo `BUDUJ-ANDROID.ps1`). Potrzebne: Android Studio (SDK 35).

**Centrala** — skopiuj `src/main_centrala.cpp` do projektu PlatformIO
`Documents\PlatformIO\sterownik-co-esp32\src\`, Build + Upload w środowisku `esp32-s3-ota` (zdalnie); NIE używaj `/update` z Telegrama.
Przed wgraniem przeczytaj `CZYTAJ-NAJPIERW.txt` danej wersji.

**Panel LCD** — folder `LCD-Centrali/` jest kompletnym projektem PlatformIO:
`pio run -e esp32dev_wifi -t upload` (OTA 192.168.4.50:3232) albo `esp32dev` po kablu.
Testy hosta: `testy_host/uruchom_testy.sh`.

## Historia odtworzenia źródeł Androida
Wersje 0.31.92–0.31.101 istniały tylko jako łatki w repo `zielinski25/ryby-led`
(`dodatki/temperatury-zew/`); folder roboczy na PC skasował „SprzatanieDysku" 27.11.
Odtworzono je 28.11 (patrz `android/REKONSTRUKCJA-0.31.101.md`). **Od teraz każda
wersja aplikacji = pełny projekt w `android/` + pełny ZIP na Drive. Żadnych łatek.**

## Linki Google Drive (folder projektu `12mi44TeZFlcVOc8qw1NPBOH5nSP0mHgz`)
- `01-Aktualne/SterownikCO-KOMPLET-2026-12-02-w15.zip` — ten komplet (wyd. 15; w repo: `pakiety/`) — https://drive.google.com/file/d/1oBsm7kamIcd8iXObXhH9Q0EC_jpNOBGb/view
- `01-Aktualne/SterownikCO-KOMPLET-2026-12-02.zip` — poprzedni komplet (wyd. 14) — https://drive.google.com/file/d/10SuG0okNCZRIWafvGN269GhDn0PatqjC/view
- centrala 3.58.35 (nastawy wg trybu; zawiera 3.58.34 PI) — https://drive.google.com/file/d/1RPtRIw5nFs8LxtMCZxYTP8ycnbeDnisj/view
- centrala 3.58.34 (regulator PI) — https://drive.google.com/file/d/1yN2beWQ_ChR8J0LTQi9CCMnHQZIv2ZBh/view
- `01-Aktualne/SterownikCO-KOMPLET-2026-12-01.zip` — poprzedni komplet (wyd. 13)
- `01-Aktualne/SterownikCO-Android-0.31.120-PELNY-PROJEKT.zip` — https://drive.google.com/file/d/1Q8PMBNkMhRAqpqDax7_nqo-mmdfobi7C/view
- `03-Android/SterownikCO-Android-0.31.119-PELNY-PROJEKT.zip` — https://drive.google.com/file/d/1YDwvuG_hm5LP5iilAhYKC4KFszU2fEyH/view
- `03-Android/SterownikCO-Android-0.31.118-PELNY-PROJEKT.zip` — https://drive.google.com/file/d/1713ymAvgzYAflMa_6CsD571mh6txqpif/view
- `03-Android/SterownikCO-Android-0.31.102-PELNY-PROJEKT.zip` — https://drive.google.com/file/d/1toCtj8TsqSIhhdWGdGDoX10EPc6WA0jx/view
- `03-Android/SterownikCO-Android-0.31.101-PELNY-PROJEKT.zip` — https://drive.google.com/file/d/1FJFGy05z8NHuWZuLoMSlTaio84GXphAa/view
- centrala 3.58.33 (wykres regulatora; zawiera 3.58.32 przyciski − / + i 3.58.24–31) — https://drive.google.com/file/d/1w7P6oo1c9OCHjZS5zCpROWeIYRhoUqWH/view
- `01-Aktualne/platformio.ini` (centrala, z `-mtext-section-literals`; prywatny — hasło OTA) — https://drive.google.com/file/d/1eOx7c8VAJ9u_yHTxn4zIk5rHSUbPbxjV/view
- centrala 3.58.23 (wgrana) — https://drive.google.com/file/d/17O3jMP5VaUH4AiLQzUrD38VnGd9MsJjK/view
- centrala 3.58.22 (wgrana) — https://drive.google.com/file/d/1WRhl6mJILSxPY1HII7Qv5omfDtFuhjLE/view
- panel LCD 1.5.20 — https://drive.google.com/file/d/1oZ20ikweYvjiMFakWOawafZ7OQq9V16V/view
