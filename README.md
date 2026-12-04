# Sterownik Pieca C.O.

Sterownik pieca C.O. na ESP32-S3 (centrala), panel LCD na ESP32 + ILI9341 i aplikacja Android.
**Co jest aktualne i jak to zbudować: [`KOMPLET.md`](KOMPLET.md).** Zasada: każda wersja każdego
elementu jest w repo w całości (pełny `main_centrala.cpp` / pełny projekt Gradle / pełny projekt
PlatformIO) — łatki (`*.patch`) są tylko pomocą do przeglądu zmian.

## Struktura repozytorium

| katalog | co zawiera |
|---|---|
| `firmware-patch/v3.58.3x-*`, `v3.58.40-*` | **Centrala** — każda wersja od 3.58.30 jako kompletna paczka: `src/main_centrala.cpp`, `README.md`, `CZYTAJ-NAJPIERW.txt`, `SHA256SUMS.txt`, `tests/` (generator zmian + testy PC), `WYNIKI/`, patch względem poprzedniej |
| `firmware-patch/archiwum/` | starsze paczki centrali (v3.53.1 … v3.58.29) — bez zmian, tylko przeniesione |
| `android/` | **Aplikacja Android** `com.sterownikco.pro` — pełny projekt Gradle (aktualnie 0.31.128) + `ZMIANY-*.md` |
| `LCD-Centrali/` | **Panel LCD** v1.5.20 — pełny projekt PlatformIO, `testy_host/`, dokumentacja |
| `pakiety/` | ZIP-y 1:1 z Dysku Google `01-Aktualne` (KOMPLET, Android, Centrala) + `SHA256SUMS.txt` |
| `narzedzia/` | skrypty analityczne (`analiza_pieca.py`, `pamiec_centrali.py`, …), `symulator-serw/`, `symulator-wykresu-regulatora/`, `historia-na-esp/` |
| `symulacje/` | model pieca i symulacje regulatora PI/ZD na danych z Firebase (`dane.py`, `model_pieca.py`, `sym_pi.py`, `siatka.py`, `WYNIKI-*.txt`) |
| `docs/analizy/` | analizy pracy pieca (trociniak, DHT22 na mrozie, klapa/syberek, bezwładność, model solarny) |
| `docs/audyty/` | audyty bezpieczeństwa/pamięci/baterii, raporty (OTA panelu, Firebase, RAM), `BEZPIECZENSTWO_HASLA.md` |
| `docs/www/Piec.html` | kopia robocza strony WWW centrali (wbudowana w firmware) |
| `docs/PRZEKAZANIE-NOWY-WATEK-2026-11-30.md` | dokument przekazania z 30.11 (historyczny; stan bieżący → `KOMPLET.md`) |
| `MAPA_CZUJNIKOW.md` | mapa czujników i wejść/wyjść centrali |
| `archiwum/` | stare łatki Androida (`android-sync/`, do 0.31.22) i `*-controller-simulation.patch` — tylko historia |
| `google_drive/` | **lokalne, poza gitem** — eksporty Firebase RTDB `akwarium-*-export*.json` dla `symulacje/` |

## Google Drive — folder „Sterownik Pieca C.O.”

```
01-Aktualne                               cpp aktualnej centrali (+ wgrana), platformio.ini, najnowszy KOMPLET.zip
02-Centrala-historia-i-starsze-komplety   starsze cpp/zip centrali 3.58.6 … 3.58.38, KOMPLET wyd. 13–14
03-Android                                pełne projekty 0.31.101 … 0.31.120 (nowsze: pakiety/ w repo)
  starsze-0.31.34-0.31.91                 wszystkie starsze paczki/APK Androida (0.31.34 … 0.31.91, PELNY-0.31.47 bin)
04-Panel-LCD                              paczki v1.2.0 … v1.5.20, schematy zasilania, podglądy ekranów
05-Analizy-i-raporty                      analizy, symulatory, dokument przekazania, audyt 23.10
06-PRYWATNE-hasla                         tylko hasła — nie udostępniać
07-Etapy-raporty-i-logi-pazdziernik-2026  notatki ETAP-124…254, RAPORT_*, ESP-PROBA-*, coredump, logi, backupy workspace
08-Firebase-eksporty                      eksporty RTDB akwarium-367be-*export*.json + panel HTML (dane dla symulacje/)
99-Archiwum-pazdziernik-2026              v3.47–3.55, Android 0.31.12–33, raporty AI z października
```

Katalog główny Dysku (po porządkach 3.12.2026 — 0 luźnych plików): `Sterownik Pieca C.O.`, `Ryby LED`,
`PiCommander`, `Drukarka 3D (Ender, Amberis, Orca)`, `Ender-3 V2 - profile i archiwum`,
`Fantastic Amberis – obudowa panelu LCD`, `Szkola (angielski, polski)`, `Angielski`, `Inne (luzne z glownego katalogu)`.

## Budowanie (skrót — szczegóły w `KOMPLET.md`)

- **Centrala:** `src/main_centrala.cpp` z paczki → projekt PlatformIO `sterownik-co-esp32`, Build + Upload (`esp32-s3-ota`). Przed wgraniem przeczytaj `CZYTAJ-NAJPIERW.txt`. Testy PC: `cd firmware-patch/<wersja>/tests && bash uruchom_testy.sh`.
- **Android:** `cd android; .\gradlew assembleDebug` (JDK 21, SDK 35) → `app\build\outputs\apk\debug\app-debug.apk`.
- **Panel LCD:** `cd LCD-Centrali; pio run -e esp32dev_wifi -t upload`; testy: `testy_host/uruchom_testy.sh`.

## Zasady

- Jednostki: tylko °C (trend w °C/h). Komunikaty, dokumentacja i kod — po polsku.
- `secrets.h`, `platformio.ini` centrali (hasło OTA) i hasła nie trafiają do repo (`.gitignore`).
- Nic nie kasujemy — stare wersje idą do `archiwum/` (repo) lub `02-…`/`99-…` (Dysk).
