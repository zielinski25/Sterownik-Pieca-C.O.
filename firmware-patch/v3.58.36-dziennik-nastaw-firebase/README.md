# Centrala 3.58.36 — dziennik nastaw w Firebase + potwierdzenie zmiany trybu regulatora w Telegramie

**Baza:** 3.58.35 (`../v3.58.35-nastawy-wg-trybu`). Zmiana tylko w `src/main_centrala.cpp` (patch 21 kawałków, każdy oznaczony
`[v3.58.36]`). Regulatory 0/1/2, `servo()`, serwa, WWW (PWA + strona), spool, `TelemetrySample`, serializator, parser Telegrama,
`sendStatusToFirebase` — bajt w bajt jak 3.58.35 (sprawdza `tests/uruchom_testy.sh`). `ustawParametrPieca` = 3.58.35 + jedna linia.
Para: **Android 0.31.126** (`android/ZMIANY-0.31.126.md`). Instrukcja: `CZYTAJ-NAJPIERW.txt`.

## Powód
02.12 o 05:21 regulator serw został wyłączony (`trybRegSerw 0`) przypadkowym kliknięciem w Telegramie: w `/nastawy` (strona 1)
pełnoszeroki, cykliczny przycisk „Regulator …” siedział bezpośrednio pod wierszem „mnożnik − / +” i przełączał tryb bez pytania.
Nikt o tym nie wiedział przez 4 godziny, a Firebase nie trzymał żadnej historii nastaw (status nadpisywany, telemetria bez nastaw,
`/piec/cmd` kasowane, `/piec/ack` nadpisywane) — z aplikacji nie dało się ustalić, co się stało. Pomógł dopiero `/log_ustawien.txt`
z centrali.

## Co to zmienia

### 1. Dziennik nastaw w Firebase — `/piec/ustawienia_log/<RRRR-MM-DD>/<GG-MM-SS>-<pole>`
Każda **udana** zmiana w `ustawParametrPieca()` (WWW LAN, `/api/lan/cmd`, aplikacja przez `/piec/cmd`, Telegram) trafia do kolejki
w RAM (`UST_LOG_FB_MAX` = 16 wpisów, portMUX — wołane z obu rdzeni) i jest wysyłana z `tgTaskFn` (Core 0) po jednym wpisie na
iterację, za tą samą bramką `TG_ITER_HAS_BUDGET` / `fbBlockedThisIter` co `sendStatusToFirebase()` / `checkFirebaseCommands()`:

```
/piec/ustawienia_log/2026-12-02/05-21-00-trybRegSerw = { "ts": 1796185260, "pole": "trybRegSerw", "wartosc": 0, "zrodlo": "tg", "fw": "v3.58.36" }
```

* `ts` — unix UTC (0, gdy centrala nie znała czasu; wtedy klucz `bez-czasu/<millis>-<pole>`), `zrodlo`: `www` (LAN
  `/api/ustawienia-set`), `lan` (`/api/lan/cmd`), `app` (`/piec/cmd` — aplikacja albo WWW zdalne), `tg` (Telegram).
* ~90 B na wpis; przy kilku zmianach dziennie to kilka KB rocznie. Bez sieci wpisy czekają w kolejce (po 16 najstarszy jest
  nadpisywany, licznik `g_ustLogFbPominiete`). Błąd wysyłki → `tag=FB-USTLOG lvl=ERR`, `fbAppReady=false`, `FB_NET_FAIL()`, wpis
  **zostaje** i idzie przy następnej próbie (wzorzec 1:1 `fbSendCommandAck()`, osobny `g_fbUstLogResult`, limit 4 s).
* `/log_ustawien.txt` na centrali bez zmian (`zapiszLogUstawien` tuż przed `ustLogFbDodaj`). „rozpalanie” nadal pominięte.
* Reguły bazy: węzeł `/piec/ustawienia_log` musi być zapisywalny dla centrali i czytelny dla aplikacji (jak `/piec/status`).

### 2. Telegram — zmiana trybu regulatora tylko przez menu wyboru (+ TAK/NIE przy wyłączeniu)
* `/nastawy` strona 1 i menu „Tryb Serwa”: zamiast przycisków przełączających od razu (cykliczny `ust_trybRegSerw_N`,
  `reg_zd_wl`/`reg_zd_wyl`, „🧪 PI”) jest **jeden** przycisk `🧭 Regulator: <tryb> — zmień tryb…` (`reg_menu`).
* Nowe menu `sendTelegramRegMenu()`: opis trybów 0/1/2, bieżący oznaczony ✅ (nieaktywny), `reg_wyb_1` / `reg_wyb_2` ustawiają
  od razu (`TG_USTAW_BTN` z `trybRegSerw N` → odświeżone `/nastawy`), `reg_wyb_0` (⛔ wyłącz) otwiera pytanie
  `sendTelegramConfirmRegWyl()` → `reg_wyl_tak` / `reg_wyl_nie` (anulowanie obsłużone od razu, jak `clr_logs_no`), „« Anuluj”.
* Stare przyciski w starych wiadomościach (`reg_zd_wl`, `reg_zd_wyl`, `ust_trybRegSerw_0/1/2`) też przechodzą przez to menu /
  potwierdzenie (`ust_trybRegSerw_0` przechwycone przed ogólną gałęzią `ust_`). `/ustaw trybRegSerw N` i `/regulator N` (tekst) — bez
  zmian. Odpowiedź tekstowa dla trybu 2 poprawiona („PI na powietrzu”, było „jak dawniej”).

### 3. Telegram — głośne ostrzeżenie przy KAŻDEJ zmianie trybu regulatora
W `tgTaskFn` (Core 0, jak alarmy) porównanie `trybRegSerw` z `poprzedniTrybRegSerwTg` (255 = pierwsza iteracja tylko zapamiętuje):
`⚠️ REGULATOR SERW WYŁĄCZONY …` przy 0, `ℹ️ Regulator serw: ZDARZENIOWY / PI NA POWIETRZU` przy 1/2, zawsze z „Było: X → jest: Y,
źródło: tg/app/www/lan” + log `tag=TG akcja=powiadom_tryb_reg`. Działa niezależnie od tego, skąd przyszła zmiana (aplikacja, WWW,
LAN, Telegram, nawet NVS po restarcie jeśli ktoś zmieni wartość).

## Testy (`tests/uruchom_testy.sh` → `WYNIKI/testy-pc.txt`, 108 OK)
A regulator PI (45 OK, ASan+UBSan) i A2 zdarzeniowy (49 OK) — regresja; **A3 Telegram**: menu `reg_menu` w trybach 0/1/2
(bieżący nieaktywny, 4 przyciski, Anuluj), pytanie TAK/NIE nie zmienia nic, `reg_wyl_tak`/`reg_wyb_2` → `TG_USTAW_BTN`, brak
`ust_trybRegSerw_*`/`reg_zd_*` w klawiaturach, regresja 3.58.32–35, JSON klawiatur + `callback_data ≤ 64 B`; A4 telemetria;
**A5 dziennik nastaw**: ścieżka, JSON, ts (CET→UTC), FIFO, przepełnienie 20→16, błąd/timeout zostawia wpis i zeruje `fbAppReady`,
klucz `bez-czasu`, obcięcie pól (ASan+UBSan); B `node --check` WWW, znaczniki, dispatcher callbacków, źródło w 4 miejscach,
identyczność bloków z 3.58.35, patch 21 kawałków; B2 generator = patch = plik, SHA.
