# Centrala ESP32-S3 — v3.58.31 „Telegram: nastawy zdalnie” (/ustaw, /nastawy, /regulator, przyciski; linia regulatora w /status)

**Start: `CZYTAJ-NAJPIERW.txt`.** Zmienia się tylko `src/main_centrala.cpp` (= 3.58.30 + patch; SHA-256 w `SHA256SUMS.txt`).
`platformio.ini` jak dla 3.58.30 (`build_flags` z `-mtext-section-literals`).

| Plik | Co |
|---|---|
| `src/main_centrala.cpp` | pełny plik 3.58.31 |
| `main_centrala-v3.58.30-do-v3.58.31.patch` | `patch -p1` na plik 3.58.30 → identyczny wynik |
| `tests/zastosuj_zmiany.py` | generator (10 zmian jako pary stary→nowy fragment), `python3 zastosuj_zmiany.py <3.58.30.cpp> <wyjście>` |
| `tests/uruchom_testy.sh`, `test_telegram_nastawy.cpp`, `wytnij_telegram.py`, `test_regulator_zd.cpp`, `wytnij_regulator.py` | testy PC |
| `WYNIKI/testy-pc.txt` | `WSZYSTKO OK` |

## Telegram
| komenda / przycisk | działanie |
|---|---|
| `/status` | + linia `🧭 Regulator: …` (jak w raporcie Serwa) |
| `/ustaw pole wartość` | `wykonajKomendePanelu("ustaw pole wartość")` → `ustawParametrPieca()` — **ta sama ścieżka co Firebase/aplikacja** (walidacja zakresów, NVS); wykonanie w `tgTaskFn` (kontekst komend Firebase/LAN); odpowiedź ✅/❌ |
| `/nastawy` | raport: tempZadServo, histerServo, katMaxKlapy, katMinSyberka, skokKlapy, skokSyberka, odchylTemp, mnoznik, trybRegSerw, wyprzedzenieServo, minOdstepServo, linia regulatora, pozycje serw, wybor, tempMinTrociniak, progAlarmTemp |
| `/regulator`, `/regulator 1`, `/regulator 0` | stan / włącz zdarzeniowy / jak dawniej |
| `/menu → 📐 Tryb Serwa` | przyciski `reg_zd_wl` / `reg_zd_wyl` (zależnie od stanu) i `nastawy` |

Implementacja: enum `TG_USTAW / TG_NASTAWY / TG_REG_ZD_WL / TG_REG_ZD_WYL`, bufor `tgQueuedUstaw` (wzorzec `tgQueuedText`
z `/fbprov`), `buildTelegramNastawyReport()`. Pola `/ustaw` = dokładnie te z `ustawParametrPieca()`; echo bez `<>&` (parse_mode HTML).
Log: `tag=TG akcja=ustaw pole=… wartosc=… wynik=ok|odrzucone powod=…` (+ dotychczasowy `tag=FB akcja=ustaw`).

## Bez zmian względem 3.58.30
Regulator zdarzeniowy, `servo()`/`servoKrokAuto()`, WWW, `/api/*`, Firebase, LAN API, pompa, mieszadło, alarmy, Rozpalanie
(test B sprawdza bajt w bajt identyczność bloków servo/regulator, WWW i `ustawParametrPieca`).
