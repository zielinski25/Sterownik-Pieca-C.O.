# SterownikCO — KOMPLET (stan na 1.12.2026, wyd. 13)

Jedno miejsce z wszystkim, co potrzebne do odtworzenia każdego elementu systemu.
Źródłem prawdy jest **to repozytorium** (`zielinski25/Sterownik-Pieca-C.O.`, gałąź
`arena/f170eab1-sterownik-pieca-c-o`, PR #22). Kopia offline:
`SterownikCO-KOMPLET-2026-12-01.zip` na Google Drive → `01-Aktualne`.

| element | wersja | gdzie w repo | gdzie w ZIP-ie KOMPLET | stan na sprzęcie |
|---|---|---|---|---|
| Aplikacja Android | **0.31.120** (`com.sterownikco.pro`) | `android/` | `android-0.31.120/` | 0.31.119 zbudowana 1.12 na PC (debug); zbuduj i zainstaluj 0.31.120 (wykres: „Kocioł wg reg.” kreskowana, „Oczekiwana” kropkowana, „Ruchy reg.” pionowe kreski, pasmo zadana ± histereza; Serwa → karta „REGULATOR TERAZ”) — pełne dane dopiero z centralą 3.58.33; zawiera 0.31.103–119 |
| Centrala ESP32-S3 | **v3.58.33** (`main_centrala.cpp`) | `firmware-patch/v3.58.33-wykres-regulatora/` | `centrala-3.58.33/` | **WGRANA 1.12 ~14:04 OTA** — potwierdzona eksportem telemetrii (pola `zd_*` w rekordach od 14:06); (rekord telemetrii 1 min: `zd_tkor`/`zd_tf`/`zd_pred`/`zd_ruch` z bocznego ringu 64 min, próbka 80 B nietknięta; obiekt `zd` w statusie Firebase; zawiera 3.58.32 — przyciski − / + w Telegramie — i 3.58.24–31); `platformio.ini` bez zmian (`-mtext-section-literals`) |
| Centrala — 3.58.32 | v3.58.32 | `firmware-patch/v3.58.32-telegram-przyciski/` | — | niewgrana (zastąpiona przez 3.58.33); baza 3.58.33 |
| Centrala — 3.58.31 | v3.58.31 | `firmware-patch/v3.58.31-telegram-nastawy/` | — | **wgrana 1.12 ~12:35 OTA** (Telegram `/ustaw`, `/nastawy`, `/regulator`, linia Regulator w `/status`); regulator zdarzeniowy WŁĄCZONY (wyprzedzenie 30, odstęp 15); baza 3.58.32 |
| Centrala — 3.58.30 | v3.58.30 | `firmware-patch/v3.58.30-regulator-zdarzeniowy/` | — | wgrana 1.12 ~11:30 (regulator zdarzeniowy); baza 3.58.31 |
| Centrala — 3.58.29 | v3.58.29 | `firmware-patch/v3.58.29-zakres-serw/` | — | baza 3.58.30 (zakres roboczy serw); ZIP zastąpiony przez 3.58.30 |
| Centrala — poprzednia | v3.58.23 | `firmware-patch/v3.58.23-dht22-u2/` | `centrala-3.58.23-WGRANA/` | **wgrana** (potwierdzona telemetrią 28.11) |
| Panel LCD (ESP32 + ILI9341) | **v1.5.20** | `LCD-Centrali/` (pełny projekt PlatformIO) | `panel-lcd-1.5.20/` | wgrana v1.5.20 (test dźwięku — czeka na raport) |
| Strona WWW centrali | wbudowana w firmware; kopia robocza | `Piec.html` | `www/Piec.html` | — |
| Mapa czujników | — | `MAPA_CZUJNIKOW.md` | `dokumenty/` | — |

## Jak zbudować

**Android** — w folderze projektu: `powershell -NoProfile -ExecutionPolicy Bypass -File .\BUDUJ-ANDROID.ps1`
(APK trafia do `Downloads\SterownikCO-<wersja>-debug.apk`). Potrzebne: Android Studio (SDK 35) + jego JDK.

**Centrala** — skopiuj `src/main_centrala.cpp` do projektu PlatformIO
`Documents\PlatformIO\sterownik-co-esp32\src\` (środowisko `esp32-s3-n16r8`), Upload.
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
- `01-Aktualne/SterownikCO-KOMPLET-2026-12-01.zip` — ten komplet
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
