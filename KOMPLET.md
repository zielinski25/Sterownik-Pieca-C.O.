# SterownikCO — KOMPLET (stan na 3.12.2026; ostatni ZIP: wyd. 15 z 2.12)

Jedno miejsce z wszystkim, co potrzebne do odtworzenia każdego elementu systemu.
Źródłem prawdy jest **to repozytorium** (`zielinski25/Sterownik-Pieca-C.O.`, gałąź
`arena/f170eab1-sterownik-pieca-c-o`, PR #22). **Pełne pakiety (ZIP) są też w repo — folder `pakiety/`** — i na
Google Drive → `Sterownik Pieca C.O./01-Aktualne` (`SterownikCO-KOMPLET-2026-12-02-w15.zip`). Żadnych samych łatek: każda wersja centrali
to kompletny `src/main_centrala.cpp` + README + CZYTAJ-NAJPIERW + testy (patch jest tylko dodatkiem do przeglądu zmian),
każda wersja aplikacji to pełny projekt Gradle.

| element | wersja | gdzie w repo | gdzie w ZIP-ie KOMPLET | stan na sprzęcie |
|---|---|---|---|---|
| Aplikacja Android | **0.31.130** (`com.sterownikco.pro`) | `android/` + **`pakiety/SterownikCO-Android-0.31.130-PELNY-PROJEKT.zip`** (Drive 01: https://drive.google.com/file/d/1QSogva82r5mcrXEIXCsCaFRqv9_xNAno/view) | `android-0.31.126/` (wyd. 15) | do zbudowania (`assembleDebug`, JDK 21); 0.31.127: wykres powietrza PI; 0.31.128: czekanie na puste gniazdo po ACK, ponowna wysyłka zgubionej komendy; 0.31.129: widżet KLAPA · SYBEREK w trybie Trociniak; **0.31.130: nastawy PI `piKp`/`piTi` w arkuszu Serwo (centrala 3.58.42)**, `android/ZMIANY-0.31.130.md` |
| Centrala ESP32-S3 | **v3.58.42** (`main_centrala.cpp`) | `firmware-patch/v3.58.42-nastawy-pi-z-aplikacji/` + **`pakiety/SterownikCO-Centrala-3.58.42-PELNY-PAKIET.zip`** (Drive 01: https://drive.google.com/file/d/1m-p45CTWVxqZn1xPyUdSc9pytFf8tKxv/view) | — | **DO WGRANIA** (03.12 po teście skokowym): `piKp` (Kp×1000, 5–250, dom. 80) i `piTi` (czas całkowania min, 5–240, dom. 20; Ki = Kp/Ti) zamiast stałych `ZD_PI_KP/KI` — ustawiane z aplikacji 0.31.130 / WWW / Telegram / `ustaw piTi N`, NVS, dziennik nastaw; domyślne = dotychczasowe stałe (samo wgranie nic nie zmienia); propozycja na noc: `piTi` 20 → 50; 165 [OK] |
| Centrala — 3.58.41 | v3.58.41 | `firmware-patch/v3.58.41-telemetria-nauki-regulatora/` | — (po wyd. 15) | na piecu 3.12 ok. 13:00–~16:00; **3.12 ~16:00 `/update` z Release 3.58.42 wgrał binarkę 3.58.38** (zbudowaną ze starego źródła na PC — kod w repo ma `FIRMWARE_VERSION = "v3.58.42"`); **3.58.42 NA PIECU od 3.12 16:27** (z danych: boot `BA2EC888…` ma `zd_v`; kroki regulatora od ~17:00 dają Ti ≈ 50 min, w nocy 01–09 Ti = 20 → `piTi` 50 ustawione z aplikacji 0.31.130); **noc 3/4.12 na Ti 50** (`symulacje/WYNIKI-noc-03-04-Ti50.md`): okres wahań 40–60 min bez zmiany → napędza je człon P; propozycja 4.12: `piKp` 80 → 50, Ti 50; **sym3 04.12** (`symulacje/WYNIKI-sym3.md`): w paśmie 20 min–3 h noc Ti 50 miała 0,75 vs 1,48 przy Ti 20 (poziom otwartej pętli); symulacje na 2 modelach + SIMC/ISA → Kp 0,05–0,06, Ti 50–80 dobre na obu; **zależności 04.12** (`symulacje/WYNIKI-zaleznosci-04-12.md`): opóźnienie 12–24 min widoczne w pętli; trociny/dym/mieszadło nie zapowiadają skoków (27 w 4 dni); regulator 15–32 % nocy na dolnym ograniczeniu (u 4 %) przy T 58–63 — połowy przegrzań nie da się skorygować; zadana 58–60 dałaby zapas; (kosz 4–5 worków z mieszadłem — zasyp rzadki, przycisk bez sensu); **pogoda/wiatr 04.12** (`symulacje/WYNIKI-pogoda-wiatr.md`, `sym_wiatr.py`): zewn/ciśn/rh bez związku (jeden wyż); wiatru brak w historii (centrala pobiera porywy, nie loguje → dopisać do `a[11]`); symulacja: wiatr nic nie robi przy powietrzu 7 %, przy otwartej klapie 8 m/s podwaja pasmo; Kp 0,08 przy otwartej klapie sam oscyluje w modelu (przewidywanie 10 min), Kp 0,05 stabilny; **rzeczywisty wiatr 30.11–04.12 z Open-Meteo** (`symulacje/pogoda-trzemcha-2026-11-30_12-04.json`): porywy 8–27 km/h, brak korelacji z rozrzutem/skokami; noc 03/04 najwietrzniejsza i najspokojniejsza; czujnik zewn +4,3 °C vs Open-Meteo; **04.12 dzień** (`symulacje/WYNIKI-dzien-04-12.md`): piKp 50 od 07:15, zadana 58 od 09:20; Kp 50 przez 2 h pasmo bez zmian; od 09:30 T 62–68 przy u 4 % (płaszcz 80 °C — mocny ogień), huśtawka ±5 °C w rytmie pompy, regulator po dołku pompowym otwiera do 40–57 % przez przewidywanie z nachylenia; propozycja: horyzont 0 przez 15 min po pompie; **„jak ogarnąć” 04.12** (`symulacje/WYNIKI-ograc.md`, `sym_ograc.py`): przy u 4 % T rośnie w 9/12 odcinków — ogień na przecieku > odbiór przy pompie 1/20; symulacja: tylko większy odbiór (pompa) i szczelność pomagają, regulator powietrza bez znaczenia; plan: test Czas OFF 20→10, firmware „hamulec pompą” (T > zad+3 → pompa ciągle), sprawdzić szczelność/ciąg (regulator ciągu 10–35 Pa); **test pompy ciągłej 04.12 15:43** (`symulacje/WYNIKI-test-pompy-04-12.md`): obieg 2–3 min, Δ zasilanie−powrót ustala się na 1–1,5 °C ⇒ dom bierze ~2 kW, podejrzenie zaworu ochrony powrotu ~55 °C / bypassu; hamulec pompą bez sensu, dopóki grzejniki nie biorą; pytania do użytkownika otwarte; **siatka 1092 nastaw PI na modelu z 4 dni** (`symulacje/WYNIKI-siatka.md`, `sym_siatka.py`, `okna4d.json`): huśtawka 5–60 min identyczna dla KAŻDEJ nastawy (czujnik/pompa, nie regulator), max+ +7 też; nastawy zmieniają tylko wolne pasmo (0,49→0,26–0,30 przy piKp 130–200, Ti 130–200, wyprz 45); zalecenie 130/130/45 **wycofane 05.12** po nocy 04/05 z piKp ~140 (pasmo 1,58 vs 0,86, powietrze 4–100 %; `symulacje/WYNIKI-noc-04-05-i-05-12.md`) → **wrócić do 80/50/10**; **symulacje „nie reaguj na pompę”** (`symulacje/WYNIKI-pompa.md`, `sym_pompa.py`, `okna5d.json`): wariant „trzymaj 10–15 min” (regulator dostaje T sprzed startu pompy) najodporniejszy — przy dołku dziennym std 1,7 vs 2,1–3,0 bazowego, 2× mniej ruchów; **sprawdzenie na 164 cyklach rzeczywistych (`WYNIKI-pompa-inteligentny.md`, `estymator.py`): ślad pompy to ±1 °C, ogień ±3 °C/cykl; trzymanie/estymator nie przewidują lepiej niż surowy odczyt; `zd_pred` (wyprzedzenie) przewiduje GORZEJ niż odczyt (2,89 vs 2,43), MA21/42 najlepiej → `zdTrzymajMin` WYCOFANE; zalecenie: dziś `wyprzedzenieServo 0`, `piKp 130`; 3.58.43: `piFiltrMin` (MA N min, domyślnie 21) — do decyzji użytkownika; **szukanie wzorców (`WYNIKI-wzorce-05-12.md`, `_wsp.py`): spaliny 328 °C śr., w porównywalnych warunkach 303→389 °C w 4 dni (zarastanie wymiennika?), dym > 550 ⇒ woda −3 °C/h; klapa +20° ⇒ dym +17 w 10 min, T +2,6 w 30 min; syberek otwarcie ⇒ dym −20, zamknięcie +39, bez widocznego zysku na wodzie; klapa = 0 przez 62 % czasu (regulator rusza tylko syberkiem); Kp 140 ⇒ własna oscylacja 43 min; zalecenie: czyszczenie wymiennika / ogranicznik ciągu, test nocny syberek vs klapa, potem kaskada na dymie;** eksport 05.12 13:00 z Dysku (`…-12-export.json`, id `1mwOckfkvsUIe0FUBEX6lE2oAhW-rSsIT`); `firmware.bin` w Release 3.58.42 podmieniony 3.12 16:24 UTC (2 810 432 B; stary 2 804 768 B = 3.58.38) (Drive `01-Aktualne/main_centrala-3.58.41-WGRANA-03.12.cpp`, SHA `8ed37406…`); tylko telemetria: `zd_v` co minutę, `zd_d` + `zd_skok` w próbce po nauce poprawki — regulator identyczny z 3.58.40; 165 [OK]. **Przegląd grudnia 03.12** (`symulacje/WYNIKI-przeglad-grudzien.md`): model „stygnącego czujnika” błędny (D zbędne), trend bez wartości prognostycznej, KI 0,004 prawdopodobnie 4–8× za duże. **Test skokowy 03.12** (Ręczny, klapa 0, syberek 27° → 76° o 12:08): θ ≈ 15 min, +2 °C/80 min, potem zaburzenie paliwa (13:26 +7,5 °C/13 min, 14:08 53 °C) — K/τ niepewne, do powtórki 2–3 h po zasypie; `docs/TEST-SKOKOWY-checklista.md` |
| Centrala — 3.58.40 | v3.58.40 | `firmware-patch/v3.58.40-poprawka-czujnika-start/` | — | WGRANA 3.12 07:42–ok. 13:00, zastąpiona 3.58.41 (Drive `02-Starsze/main_centrala-3.58.40-WGRANA-03.12.cpp`); `ZD_D_START` 3,0→1,0 °C, `ZD_UCZ` 0,1→0,25, Telegram w °C/h; pierwsze 86 min: start bez artefaktu czujnika (u=22 % od 1. minuty), 8,4 ruchu/h, 71 % w ±2 °C — ocena po nocy 03/04.12 |
| Centrala — 3.58.39 | v3.58.39 | `firmware-patch/v3.58.39-pi-horyzont-powietrza/` | — | wgrana 3.12 06:23–07:42 (PI: horyzont powietrza, `zdWyprz`); 74 min: 95 % w ±2 °C, 5,7 ruchu/h; Drive `02-…/main_centrala-3.58.39-WGRANA-03.12.cpp` |
| Centrala — 3.58.38 | v3.58.38 | `firmware-patch/v3.58.38-zgubiona-komenda-tryb-po-restarcie/` | — | wgrana 2.12 (zgubiona komenda w `/piec/cmd`, tryb PI po restarcie); jedyne wydanie na GitHubie (tag `3.58.38`) |
| Centrala — 3.58.37 | v3.58.37 | `firmware-patch/v3.58.37-powietrze-pi-wykres/` | — | powietrze PI na wykresie; zastąpiona |
| Centrala — 3.58.36 | v3.58.36 | `firmware-patch/v3.58.36-dziennik-nastaw-firebase/` (ZIP 3.58.36 w historii gita `pakiety/`) | `centrala-3.58.36/` | dziennik nastaw w Firebase, zmiana trybu w Telegramie przez menu; zawiera 3.58.34–35 |
| Centrala — 3.58.35 | v3.58.35 | `firmware-patch/v3.58.35-nastawy-wg-trybu/` | `centrala-3.58.35/` | nastawy wg trybu; nie wgrana (zastąpiona przez 3.58.36, która ją zawiera) |
| Centrala — 3.58.34 | v3.58.34 | `firmware-patch/v3.58.34-regulator-pi/` | — | regulator PI na powietrzu; wgranie niepotwierdzone (zawarta w 3.58.35/36) |
| Centrala — 3.58.33 | v3.58.33 | `firmware-patch/v3.58.33-wykres-regulatora/` | `centrala-3.58.33-WGRANA/` | wgrana 1.12, zastąpiona 2.12; zawiera 3.58.24–32 |
| Centrala — 3.58.30–32 | — | `firmware-patch/v3.58.3x-*/` | — | wgrane 1.12 kolejno (regulator zdarzeniowy, Telegram `/nastawy`, przyciski − / +) |
| Centrala — poprzednia | v3.58.23 | `firmware-patch/archiwum/v3.58.23-dht22-u2/` | — | wgrana 28.11, zastąpiona (archiwum) |
| Panel LCD (ESP32 + ILI9341) | **v1.5.20** | `LCD-Centrali/` (pełny projekt PlatformIO) | `panel-lcd-1.5.20/` | wgrana v1.5.20 (test dźwięku — czeka na raport) |
| Strona WWW centrali | wbudowana w firmware; kopia robocza | `docs/www/Piec.html` | `www/Piec.html` | — |
| Analizy i symulatory | — | `docs/analizy/`, `symulacje/`, `narzedzia/symulator-serw/`, `narzedzia/symulator-wykresu-regulatora/` | `dokumenty/` | — |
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

## Google Drive — folder „Sterownik Pieca C.O.” (`1vQ2hjtWMl_PLX7OTfeInN6te9UhyU6c4`)
Struktura po porządkach 3.12.2026 (opis w `README.md`):
- `01-Aktualne` — https://drive.google.com/drive/folders/1FBjLH-9Tb7I2CEtzhkulG2CDbjbUAtTX
  - `main_centrala-3.58.42-DO-WGRANIA-03.12.cpp` — https://drive.google.com/file/d/1NBAnwpiuyMJ5vXG5q5r8XWqudgLfd-gK/view (SHA-256 `108e79a173d1bc7338e48d08211edecd0f1745450862a94857434bbcaa2c8000`) — **do wgrania** (nastawy PI z aplikacji; po wgraniu `piTi` 20 → 50)
  - `main_centrala-3.58.41-WGRANA-03.12.cpp` — https://drive.google.com/file/d/1MrHwpyOYALLcrXFh-IJEgrsu5Kg4PjHT/view (SHA-256 `8ed37406bfbe8f304ff335319b91d49eef5fd30f18e19cf3e40e2bb82668a892`) — **na piecu od 3.12 ok. 13:00**
  - `main_centrala-3.58.40-WGRANA-03.12.cpp` (przeniesiona do `02-Starsze`) — https://drive.google.com/file/d/1izZw3y0KGuChs_AVUH9qBB0UTaAYyvAh/view (SHA-256 `f5842cfa367bac553dc45836975b36fd02ff3de35f7045bf746ebcb32b0975e2`)
  - `platformio.ini` (prywatny — hasło OTA; z `-mtext-section-literals`) — https://drive.google.com/file/d/1eOx7c8VAJ9u_yHTxn4zIk5rHSUbPbxjV/view
  - `SterownikCO-KOMPLET-2026-12-02-w15.zip` (wyd. 15; w repo: `pakiety/`) — https://drive.google.com/file/d/1oBsm7kamIcd8iXObXhH9Q0EC_jpNOBGb/view
- `02-Centrala-historia-i-starsze-komplety` — https://drive.google.com/drive/folders/1LTaAe0w5SikS1XClp3xYNc1aO3xcu7BQ
  (cpp 3.58.34/35/37/38/39-WGRANA, zip 3.58.6 … 3.58.33, KOMPLET wyd. 13 i 14, `historia_na_esp`, `repo_root__*`)
- `03-Android` — https://drive.google.com/drive/folders/1pzGGmiCHN8xebum7_Vqt98XI0FB2mFYC (0.31.101, 102, 118, 119, 120; 0.31.22)
  - `starsze-0.31.34-0.31.91` — https://drive.google.com/drive/folders/1YQnCSy7LPQ6l3sO4RSE5msLCCzRbzqlm (wszystkie starsze zipy/APK, `PELNY-0.31.47-czesc0/1.bin`)
- `04-Panel-LCD` — https://drive.google.com/drive/folders/16AEezWWkkpWQOEERiKwmTrI4Jt7Si01Y (v1.4.1 … v1.5.20, schematy, podglądy)
- `05-Analizy-i-raporty` — https://drive.google.com/drive/folders/1Ev5ivvFw_eIKGWKNcLXj0YNjszwsUSZy
- `06-PRYWATNE-hasla` — https://drive.google.com/drive/folders/12mi44TeZFlcVOc8qw1NPBOH5nSP0mHgz (tylko hasła)
- `07-Etapy-raporty-i-logi-pazdziernik-2026` — https://drive.google.com/drive/folders/1xs9Q2VXjpzHDJe89qZOoBeQYotNG7fm7
  (ETAP-124…254 md/zip/sha256, RAPORT_*, ESP-PROBA-*, ODBIOR-*, PAKIET-*, coredump, `piec_log`, `przebieg.log`, backupy workspace)
- `08-Firebase-eksporty` — https://drive.google.com/drive/folders/1QYfc_-chFxyPjiGzkik5MYYcTj1Gay6z
  (20× `akwarium-367be-*export*.json`, `akwarium-firebase-panel-v13.html`; lokalnie `google_drive/` w repo, poza gitem)
- `99-Archiwum-pazdziernik-2026` — https://drive.google.com/drive/folders/1PmEfKaTA1wCVp_l7ni_MyaXARZngN3_h
