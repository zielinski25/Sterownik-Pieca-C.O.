# PRZEKAZANIE DO NOWEGO WĄTKU — jak pracujemy, co mamy, czego nie powtarzać

Stan na **30.11.2026**. Ten plik jest „pamięcią" poprzedniego wątku (projekt *Sterownik Pieca C.O.*),
napisaną tak, żeby w **nowym wątku, przy nowej aplikacji** agent od pierwszej minuty wiedział:
jak Rafał lubi pracować, jakie ma środowisko, gdzie leżą rzeczy na Google Drive i jakie błędy już
raz popełniliśmy. Czytaj w całości; sekcje 1–4 są obowiązkowe dla KAŻDEGO nowego projektu,
sekcje 5–9 przydadzą się, jeśli nowa aplikacja ma cokolwiek wspólnego z piecem / Firebase / ESP32.

---

## 1. Zasady pracy (obowiązują ZAWSZE — wynegocjowane i potwierdzone przez użytkownika)

1. **Dostarczamy kompletne paczki, nigdy łatki / overlay'e / „podmień te 3 pliki".**
   Każda wersja aplikacji = pełny projekt w repo + pełny ZIP na Drive. Użytkownik powiedział wprost:
   *„cały pakiet, żeby później nie szukać"*. Dostawa overlay'em została ODRZUCONA.
2. **Jedno znane miejsce na Drive**: folder projektu → podfolder `01-Aktualne` zawiera **jeden**
   plik `…-KOMPLET-<data>.zip` (z gwiazdką, publiczny). Poprzedni KOMPLET i poprzednie ZIP-y wersji
   lecą do kosza (`trash_file`) od razu po wgraniu nowego. W repo leży `KOMPLET.md` z tabelą
   „co / wersja / gdzie / stan na sprzęcie" — kopiowany do ZIP-a jako `CZYTAJ-MNIE.md`.
3. **Komendy dla PC z konkretnymi ścieżkami** — żadnych `<ścieżka>` ani `C:\...\twoj-folder`.
   Używamy `$env:USERPROFILE\Downloads\…`, `$env:USERPROFILE\Documents\<Projekt>-<wersja>`.
   Placeholdery już raz zawiodły użytkownika.
4. **Pliki na Drive zawsze `make_public` (anyone with link, reader) + SHA256 w odpowiedzi.**
   Bez `make_public` link `uc?export=download&id=…` zwraca HTML zamiast pliku i skrypt PowerShell
   „pobiera" śmieci. Suma SHA256 jest sprawdzana w komendzie pobierania (`Get-FileHash`).
5. **Po polsku**, konkretnie, bez lania wody. Użytkownik pisze z telefonu, często dyktuje
   (literówki typu „rubel" = research, „Jezus" = jest) — czytaj intencję, nie dopytuj o oczywistości.
6. **Wersjonowanie**: każda zmiana = podbicie wersji (`versionCode`/`versionName`), wpis w
   `ZMIANY-<wersja>.md` (plik jest przemianowywany `git mv` na nową wersję, sekcje dopisywane na górę),
   aktualizacja `KOMPLET.md`, commit + push, ZIP, KOMPLET, upload, kosz dla starych.
   **Nigdy dwa różne buildy pod jednym numerem wersji.**
7. **Wartości z internetu** (np. prognoza zamiast czujnika) muszą być **widocznie oznaczone**
   (mały globus 🌐 / plakietka PROGNOZA). Użytkownik nie chce mylić pomiaru z prognozą.
8. Gdy użytkownik mówi „w tym miejscu nic nie zmieniaj" — to jest zamrożone na stałe.
9. Odpowiedź na „gdzie to jest w aplikacji?" → wskaż ścieżkę w UI **i** rozważ, czy nie dodać
   tego ustawienia tam, gdzie użytkownik intuicyjnie szukał (tak zrobiliśmy z zadaną temperaturą).
10. Sandbox agenta **nie ma JDK/Android SDK/PlatformIO** — pierwszym kompilatorem jest PC
    użytkownika. Dlatego: pisz kod ostrożnie, dodawaj testy jednostkowe (JVM, bez Androida),
    sprawdzaj nazwy symboli grepem zanim ich użyjesz, nie zgaduj API.

## 2. Środowisko użytkownika (PC, telefon, konta)

- **PC Windows**, użytkownik `Rafcio` → `C:\Users\Rafcio\`. PowerShell. Projekty Androida rozpakowujemy
  do `C:\Users\Rafcio\Documents\<Projekt>-<wersja>`; APK ląduje w `C:\Users\Rafcio\Downloads\`.
- **Android Studio** z SDK 35 w `C:\Users\Rafcio\AppData\Local\Android\Sdk`; JDK: Adoptium 17
  (`JAVA_HOME`) albo JBR z Android Studio (`C:\Program Files\Android\Android Studio\jbr`).
  Gradle 8.9, AGP 8.7.3, Kotlin 2.0.21 + Compose plugin, `compileSdk 35`, `minSdk 26`, `jvmTarget 17`,
  OkHttp 4.12.0 — sprawdzony, działający zestaw. Build: `gradlew.bat --no-daemon :app:testDebugUnitTest :app:assembleDebug`.
- **Skrypt `BUDUJ-ANDROID.ps1`** w katalogu projektu: wykrywa SDK, ustawia `local.properties`, JDK,
  buduje, kopiuje APK do `Downloads\<Projekt>-<wersja>-debug.apk`, drukuje SHA256. Warto skopiować
  do nowego projektu (jest w `android/BUDUJ-ANDROID.ps1` w repo pieca).
- **PlatformIO** (VS Code) — projekty w `C:\Users\Rafcio\Documents\PlatformIO\`.
- **Telefon Android** (OPPO/Realme-podobny UI, Android 13+), widżety na pulpicie, usługa w tle z
  powiadomieniem. Zwróć uwagę na agresywne usypianie aplikacji przez producenta.
- **Google Drive** (konto użytkownika; connector `google_drive`). Folder projektu pieca:
  `12mi44TeZFlcVOc8qw1NPBOH5nSP0mHgz` z podfolderami `01-Aktualne` (`176PEGsj3tyEVu4BWVzUmyr7quQhycNcp`),
  `03-Android` (`1zvrd8_4M6Lkw6oYL091Qx-zp4nNk1RlT`). **Dla nowej aplikacji utwórz analogiczną
  strukturę: `<NazwaApki>/01-Aktualne`, `<NazwaApki>/03-Android` (lub inne numerowane).**
  Na Drive są też niepowiązane projekty (Amberis R2.7, Orca 253) — nie ruszać.
- **Firebase**: projekt nazywa się **`akwarium-367be`** (historycznie od akwarium), ale Realtime
  Database `akwarium-367be-default-rtdb` trzyma telemetrię **pieca**. Logowanie e-mail/hasło przez
  `identitytoolkit`, odświeżanie przez `securetoken` — token odświeżania trzymany w prefs aplikacji.
  Jeśli nowa aplikacja ma używać Firebase, prawdopodobnie ten sam projekt (zapytaj).
- **GitHub**: `zielinski25/Sterownik-Pieca-C.O.` (gałąź robocza `arena/f170eab1-sterownik-pieca-c-o`,
  PR #22) oraz `zielinski25/ryby-led` (stare łatki Androida w `dodatki/temperatury-zew/`).
  Nowa aplikacja → **nowe repo** (poproś użytkownika o utworzenie albo zrób `gh repo create` po zgodzie).
- **Sieć domowa**: centrala ESP32 pod `http://192.168.100.151`; panel LCD w AP centrali
  `192.168.4.50` (OTA port 3232). Lokalizacja do pogody: **51.066389, 21.509167** (okolice Radomia),
  Open-Meteo bez klucza.
- Użytkownik ma też **drukarkę Ender 3** (hobby) — pojawiało się w rozmowie.

## 3. Przepis „wydanie wersji" (sprawdzony dziesiątki razy — kopiuj 1:1 do nowego projektu)

```
1. bump wersji w app/build.gradle.kts (plik ma CRLF — zapisuj z newline='' w Pythonie, nie sed -i)
2. git mv ZMIANY-<stara>.md ZMIANY-<nowa>.md  + sekcja "## <nowa> — co i dlaczego" na górze
3. KOMPLET.md: wersja + stan na sprzęcie
4. git add -A && git commit -m "Android <nowa>: <jedno zdanie>" && git push origin <gałąź>
5. (cd android && zip -qr ../.cache/pak/<Projekt>-Android-<nowa>-PELNY-PROJEKT.zip . -x "*/build/*" ".gradle/*")
6. KOMPLET: katalog .cache/komplet/<Projekt>-KOMPLET-<data>/ z: android-<nowa>/ (git archive HEAD android),
   inne komponenty, dokumenty/, CZYTAJ-MNIE.md (= KOMPLET.md) → zip
7. sha256sum obu zipów
8. Drive: upload_file (ZIP wersji → 03-Android; KOMPLET → 01-Aktualne, starred=true),
   make_public oba, trash_file poprzedniego KOMPLETU i poprzedniego ZIP-a wersji
9. Odpowiedź: link view, SHA256, gotowa komenda PowerShell (wzór niżej), co się zmieniło w 3 zdaniach
```

Wzór komendy dla użytkownika (zmień tylko ID, wersję, sumę — wielkie litery w sumie!):

```powershell
$u="https://drive.google.com/uc?export=download&id=<ID_PLIKU>"
$z="$env:USERPROFILE\Downloads\<Projekt>-Android-<wersja>-PELNY-PROJEKT.zip"
$d="$env:USERPROFILE\Documents\<Projekt>-<wersja>"
Invoke-WebRequest -Uri $u -OutFile $z -UseBasicParsing
if ((Get-FileHash $z -Algorithm SHA256).Hash -ne "<SHA256 WIELKIMI>") { throw "Zla suma ZIP" }
Remove-Item $d -Recurse -Force -ErrorAction SilentlyContinue
Expand-Archive -LiteralPath $z -DestinationPath $d -Force
powershell -NoProfile -ExecutionPolicy Bypass -File "$d\BUDUJ-ANDROID.ps1"
```

Uwaga: ZIP-y rozpakowane z Drive w sandboxie potrafią mieć katalogi read-only i ścieżki z backslashem
→ `chmod -R u+rwX`. Pliki >100 MB nie przejdą przez `upload_file`.

## 4. Lekcje / pułapki (żeby nie tracić czasu drugi raz)

**Kotlin / Compose / Android**
- `var x` + `fun setX(...)` w jednej klasie → „Platform declaration clash". Nazywaj `chooseX`.
- W testach nie używaj `contains("odcz")`, gdy inny tekst też to zawiera — asertuj dokładne stringi.
- Prefs tekstowe (`get/set/getInt/getLong`) — jeden wspólny `Prefs(ctx)`, klucze `const val K_…`.
- Widżet AppWidget: `updatePeriodMillis=0`, odświeżanie wyłącznie przez usługę w tle
  (foreground service z pętlą 60 s) + `renderAll(ctx)`. Dane, które widżet ma pokazywać, gdy
  aplikacja jest zamknięta, **musi zapisywać usługa**, nie Activity (bug `--` na widżecie, 0.31.110).
- Jeden `OkHttpClient` na komponent, timeouts 8/10/15 s, bez redirectów; Open-Meteo zwraca JSON,
  parsujemy ręcznie (bez bibliotek), cache ostatniej odpowiedzi w prefs z czasem pobrania.
- Pełny projekt w repo = `settings.gradle.kts`, `build.gradle.kts`, `gradle/wrapper/*`, `gradlew.bat`,
  `app/**`, `BUDUJ-ANDROID.ps1`, `ZMIANY-<ver>.md`. Bez `build/`, `.gradle/`, `local.properties`.

**ESP32 / firmware**
- `-Werror=format`: `%u` wymaga rzutowań; testy hosta kompilują `main_*.cpp` z atrapami — każda
  nowa funkcja użyta w teście potrzebuje stubu. Wstawki w firmware oznaczamy znacznikiem
  `[wersja NAZWA]` w komentarzu, test sprawdza, że wszystkie wstawki mają znacznik.
- DHT22 na mrozie pada (szron na elemencie) i wraca po stopnieniu — patrz `ANALIZA-DHT22-MROZ.md`.
  Przy ujemnych temp. dekoduj bit znaku (raw `-3276.x` = błąd dekodera U2).
- Panel i centrala: nigdy nie wysyłaj dwóch buildów pod jedną wersją; panel flashujemy
  `pio run -e esp32dev_wifi -t upload`, nie przez `/update_panel`.

**Drive / Git / proces**
- `/tmp` w sandboxie nie przetrwa — wszystko do workspace (`.cache/` na artefakty).
- Szukanie „gdzieś na Drive/PC" starych wersji = ślepa uliczka; jeśli czegoś nie ma w repo, odtwarzamy
  i od tej pory trzymamy w repo.
- Użytkownik buduje sam; jeśli build padnie, przysyła log — nie zakładaj, że przeszło.

## 5. Co istnieje w projekcie pieca (gdyby nowa aplikacja miała z nim rozmawiać)

| element | wersja | gdzie |
|---|---|---|
| Aplikacja Android `com.sterownikco.pro` (Compose, 1 Activity, usługa monitoringu, 3 widżety) | **0.31.111** | repo `android/`, Drive `03-Android` |
| Centrala ESP32-S3 (`esp32-s3-n16r8`, `main_centrala.cpp`, ~35 k linii) | **3.58.23** (wgrana) | `firmware-patch/archiwum/v3.58.23-dht22-u2/` |
| Panel LCD ESP32 + ILI9341 (PlatformIO, testy hosta) | **1.5.20** | `LCD-Centrali/` |
| WWW centrali | — | `Piec.html` |
| Dokumenty: `MAPA_CZUJNIKOW.md`, `ANALIZA-DHT22-MROZ.md`, audyty, raporty | — | katalog główny repo |
| KOMPLET 30.11.2026 (wszystko w jednym ZIP) | — | Drive `01-Aktualne/SterownikCO-KOMPLET-2026-11-30.zip` (`1l5yliFmuwV21OuJOQ07LoRMVh9SBf5u1`) |

**Realtime Database (ścieżki):**
- `/piec/status.json` — bieżący stan (pola m.in. `t_ogrz`, `t_bojler`, `t_zewn`, `t_zewn_2`, `wilgotnosc`,
  `pompa`, `tryb_serwa` 1/2/3, `klapa` 0–180°, `syberka` 0–90°, `tempZadServo`, `histerServo`, `mieszadlo`,
  `dym_alarm`, `alarm_ogrzewanie`, `fw`, `ip`, `sim`, `online`).
- `/piec/cmd.json` + `/piec/ack.json` — komendy tekstowe (`tempZadServo 55`, `klapa 40`, `trybserwa 1`,
  `ustaw zewnZrodlo 2` …) i potwierdzenia.
- `/piec/telemetry/1m/v1/<rok>/<mm>/<dd>/` — próbki minutowe; klucz `<boot>-<seq hex>`; rekord:
  `a[11]` (×10: ZEWN,BOJLER,OGZ,OGZ_SR,POWROT,PANEL,POKOJ,TROCINY,RH,PRESSURE,DYM), `age[11]` s,
  `dht_kod`, `dht_surowa`, `t_zewn_2`, `ts`, `mono`, `q`, `s`, `k`, `state`, `sim`.
- `/piec/telemetry/diagnostics`, `/piec/devices/<uid>/telemetry/diagnostics`.
- Eksporty RTDB użytkownik wrzuca na Drive jako `akwarium-367be-default-rtdb-<dzień>-export.json`;
  analizujemy Pythonem (sortuj po `ts`, segmentuj po zmianie stanu).

**Czujniki fizyczne:** DS18B20 (piec, bojler, zewn 1, powrót, panel solarny…), DHT22 (zewn 2 + RH,
pada przy szronie), MQ-2 dym, serwa klapy i syberka, pompa C.O., mieszadło, Telegram-bot do alertów.

## 6. Architektura aplikacji pieca — wzorce do powielenia w nowej aplikacji

- `core/AppModel.kt` — jeden model stanu (Compose state), `S: PiecState` (parsowanie statusu,
  `hasData(key)`, `symAktywna`), `commitNum(label,key,min,max,v)` → komenda + toast + log.
- `core/Prefs.kt` — SharedPreferences z `K_…`; `core/RtdbClient.kt` — REST do RTDB (OkHttp, token).
- `core/Weather.kt` + `WeatherCache.kt` + `OutdoorSource.kt` — Open-Meteo, świeżość ≤ 2 h, fallback.
- `service/AlarmMonitorService.kt` — foreground service, pętla 60 s: status → alarmy → widżet →
  historia w tle → prognoza dla widżetu.
- `widget/PiecWidget.kt` (+ `WidgetForecastRefresher.kt`) — 3 layouty (pełny/kompakt/pasek),
  `push()` z usługi, `renderAll()` po zmianach prefs.
- `ui/screens/Dashboard.kt` (pulpit: hero + kafelki), `ui/screens/sheets/*.kt` (arkusze dolne:
  Pompa, Serwo, Mieszadło, Czas, Sensors…), `ui/components/Kit.kt` (`NumRow`, `SectionHeader`,
  `Seg`, `UstBtn`, `Note`, `Pill`), `ui/theme` (`Pal`, `Txt`), `ui/art/Ilu.kt` (SVG + animacje).
- Testy JVM w `app/src/test/...` — czysta logika bez Androida (~200 testów, uruchamiane w buildzie).
- Styl UI: ciemny granat, cyjan jako akcent, duże liczby mono, plakietki LIVE/PROGNOZA/SYMULACJA,
  każdy odczyt ma opis źródła („DS18B20 płaszcza kotła · 1-Wire").

## 7. Sprawy otwarte w projekcie pieca (NIE dotykaj w nowym wątku, chyba że użytkownik poprosi)

- Centrala **3.58.24** (wygaszanie RH po 5 min, licznik ramek zerowych DHT, Telegram „DHT22 nie
  odpowiada / wrócił") — zaproponowana, czeka na „rób".
- Buzzer panelu v1.5.20 → 1.5.21 (POZAR = rezonans, OGRZEWANIE ciszej) — czeka na raport z testu.
- Nagłówek: bateria `--`; Archiwum: zakres wykresu; RTDB: usunięcie bootów DevKit
  (`D4AA18D4706C8D80`, `F4DF5CE76E9E20E7`, `E44C700356916471`) po zgodzie; `SECRET_FIREBASE_WYLACZONY`;
  GitHub Release tagi; LAN probe; LCD `zewnZrodlo`; `scal_historie.py --na-teraz`; kosz dla ZIP 1.5.6.
- Sprzęt: DHT22 — daszek/osłona radiacyjna, lakier konformalny, docelowo SHT31 z grzałką.

## 8. Linki (Drive: `https://drive.google.com/file/d/<ID>/view`)

- KOMPLET 30.11.2026 — `1l5yliFmuwV21OuJOQ07LoRMVh9SBf5u1` (SHA256 `7872f4897fe52e82b0c3fd55156f290edc908e34cbbedc24755dad220849333c`)
- Android 0.31.111 pełny projekt — `1UGD-eb5CrHdHMQ9kQawaU95lALYx0TBk` (SHA256 `70753d08a918d325aa1e5e8ffd2cad0d225634030d0da2e6045348a68353b0f4`)
- Centrala 3.58.23 — `17O3jMP5VaUH4AiLQzUrD38VnGd9MsJjK`; 3.58.22 — `1WRhl6mJILSxPY1HII7Qv5omfDtFuhjLE`
- Panel LCD 1.5.20 — `1oZ20ikweYvjiMFakWOawafZ7OQq9V16V`
- Eksporty RTDB: 26 `1C1s3dG6l3hgFM9kkpI_iaw20IFmmNd9_`, 27 `1fX98KuXkA6TsBezYIMqh7Ju4nbdJE7pd`,
  28 `1G3Db_V8GVNmES8UGB3K7LTcLJE_XBMPh`, 30 `1BRu3JWKAA11nbxdgbw0Q5HSamWBsEWrL`
- Repo: https://github.com/zielinski25/Sterownik-Pieca-C.O. (PR #22: /pull/22)

## 9. Checklista startu NOWEJ aplikacji (dla agenta w nowym wątku)

1. Przeczytaj ten plik. Potwierdź użytkownikowi w 5 linijkach, co z niego wynika (zasady 1–4).
2. Zapytaj TYLKO o to, czego tu nie ma: nazwa aplikacji, do czego służy, czy używa Firebase
   `akwarium-367be` / centrali / nowych urządzeń, czy ma widżet i usługę w tle.
3. Utwórz na Drive folder `<NazwaApki>` z `01-Aktualne` i `03-Android` (poproś o zgodę na nowe repo GitHub).
4. Szkielet projektu: skopiuj sprawdzony zestaw Gradle/Kotlin/Compose (sekcja 2) i `BUDUJ-ANDROID.ps1`
   z projektu pieca (jest w KOMPLET ZIP → `android-0.31.111/BUDUJ-ANDROID.ps1`), zmień nazwę pakietu
   i produktu. Pierwsza wersja = `0.1.0`, `versionCode 100`.
5. Od pierwszej wersji: `ZMIANY-<ver>.md`, `KOMPLET.md`, pełny ZIP, KOMPLET ZIP, publiczne linki,
   SHA256, komenda PowerShell z sekcji 3, testy JVM.
6. Pisz po polsku, krótko, konkretnie. Nie dostarczaj łatek.
