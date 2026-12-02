# SterownikCO — KOMPLET (stan na 30.11.2026)

Jedno miejsce z wszystkim, co potrzebne do odtworzenia każdego elementu systemu.
Źródłem prawdy jest **to repozytorium** (`zielinski25/Sterownik-Pieca-C.O.`, gałąź
`arena/f170eab1-sterownik-pieca-c-o`, PR #22). Kopia offline:
`SterownikCO-KOMPLET-2026-11-30.zip` na Google Drive → `01-Aktualne`.

| element | wersja | gdzie w repo | gdzie w ZIP-ie KOMPLET | stan na sprzęcie |
|---|---|---|---|---|
| Aplikacja Android | **0.31.117** (`com.sterownikco.pro`) | `android/` | `android-0.31.117/` | 0.31.102 zbudowana 28.11 na PC; zbuduj i zainstaluj 0.31.117 („Temp MIN cyklu” pompy, prawdziwy opis trybów, ikona trociniaka, mieszadło na wykresie, warunki pracy) |
| Centrala ESP32-S3 | **v3.58.28** (`main_centrala.cpp`) | `firmware-patch/v3.58.28-trociniak-prog-40/` | `centrala-3.58.28/` | dostarczona 30.11 (Trociniak cyka od ustawialnego progu, dom. **40 °C** + zatrzask pompy w telemetrii; zawiera 3.58.24–27), **nie wgrana** — wgrać tę, 3.58.24–27 pominąć |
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
- `01-Aktualne/SterownikCO-KOMPLET-2026-11-30.zip` — ten komplet
- `03-Android/SterownikCO-Android-0.31.117-PELNY-PROJEKT.zip` — https://drive.google.com/file/d/1zExiVl_olDFU3xedPYZQn1CcFa6I8qr-/view
- `03-Android/SterownikCO-Android-0.31.102-PELNY-PROJEKT.zip` — https://drive.google.com/file/d/1toCtj8TsqSIhhdWGdGDoX10EPc6WA0jx/view
- `03-Android/SterownikCO-Android-0.31.101-PELNY-PROJEKT.zip` — https://drive.google.com/file/d/1FJFGy05z8NHuWZuLoMSlTaio84GXphAa/view
- centrala 3.58.28 (próg cyklu Trociniaka dom. 40 °C + telemetria pompy + 3.58.24–27) — https://drive.google.com/file/d/1mhp1X150Hn_prpeedHKgnJ5556smSfDz/view
- centrala 3.58.27 (jak 3.58.28, ale domyślnie 30 °C; zastąpiona) — https://drive.google.com/file/d/12HzNTum8uAxi7CPbpv0Rf_5I4EOpPDbI/view
- centrala 3.58.26 (ikona trociniaka WWW; zastąpiona przez 3.58.27) — https://drive.google.com/file/d/1WnSbIigLRFvp7g0U4geu05kpdfD9rVCP/view
- centrala 3.58.25 (mieszadło: trociny > 35 °C + telemetria; zastąpiona przez 3.58.26) — https://drive.google.com/file/d/16POK-l9J2NV2JJkTr7XJpFdWlV0wuMun/view
- centrala 3.58.24 (tylko telemetria; zastąpiona przez 3.58.25) — https://drive.google.com/file/d/1mY3Wx1Kj3ELiL27IaFB5Pq7zSGFiZ4YI/view
- centrala 3.58.23 (wgrana) — https://drive.google.com/file/d/17O3jMP5VaUH4AiLQzUrD38VnGd9MsJjK/view
- centrala 3.58.22 (wgrana) — https://drive.google.com/file/d/1WRhl6mJILSxPY1HII7Qv5omfDtFuhjLE/view
- panel LCD 1.5.20 — https://drive.google.com/file/d/1oZ20ikweYvjiMFakWOawafZ7OQq9V16V/view
