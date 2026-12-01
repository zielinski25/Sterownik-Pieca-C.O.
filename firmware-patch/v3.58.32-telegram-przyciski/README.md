# Centrala 3.58.32 — Telegram: nastawy przyciskami − / +

**Baza:** 3.58.31 (`../v3.58.31-telegram-nastawy`). Zmiana tylko w `src/main_centrala.cpp` (patch 229 linii). Regulator, serwa, pompa,
WWW, Firebase, LAN API, alarmy, `ustawParametrPieca()` — bajt w bajt jak 3.58.31 (sprawdza `tests/uruchom_testy.sh`).

## Jak to działa
* `/nastawy` (oraz przycisk „🧰 Nastawy − / +” w podmenu **Sterowanie** i **Tryb Serwa**) → `sendTelegramNastawyMenu(1)`:
  raport `buildTelegramNastawyReport()` + klawiatura inline.
* Wiersz nastawy: `tgWierszPM()` → `[-krok] [etykieta: wartość] [+krok]`. Przyciski −/+ niosą **gotową wartość docelową**
  (`callback_data = ust_<pole>_<wartość>`, np. `ust_tempZadServo_56`), przyciętą do zakresu pola. Środkowy przycisk = odśwież.
* Callback `ust_*` → `tgParsujUstawPrzycisk()` (pole `[A-Za-z0-9]{1,24}`, wartość `[0-9]{1,4}`) → `tgQueuedUstaw = "pole wartość"` →
  kolejka `TG_USTAW_BTN` → w `tgTaskFn` **ten sam kod co `/ustaw`**: `wykonajKomendePanelu("ustaw pole wartość")` →
  `ustawParametrPieca()` (walidacja + NVS). Odpowiedź: jedna wiadomość = `✅ Ustawiono …` / `❌ Odrzucone …` + menu tej samej strony
  (`tgMenuNastawDlaPola()`) ze świeżymi wartościami.
* Strony: 1 = regulator WŁ/WYŁ (`ust_trybRegSerw_1|0`), `tempZadServo` ±1, `histerServo` ±1, `wyprzedzenieServo` ±5, `minOdstepServo` ±5,
  `odchylTemp` ±1, `mnoznik` ±1, `progAlarmTemp` ±5; 2 = `katMaxKlapy` ±3, `katMinSyberka` ±5, `skokKlapy` ±3, `skokSyberka` ±2,
  `tempMinTrociniak` ±1, `wybor` 1/2/3. Nawigacja: `nast_reg`, `nast_kat`, `tryb_menu`, `menu`.
* Nowe wpisy kolejki: `TG_USTAW_BTN`, `TG_NAST_MENU_REG`, `TG_NAST_MENU_KAT`.

## Pliki
`src/main_centrala.cpp`, `main_centrala-v3.58.31-do-v3.58.32.patch`, `SHA256SUMS.txt`, `CZYTAJ-NAJPIERW.txt`,
`tests/` (`zastosuj_zmiany.py` generator, `wytnij_telegram.py` + `test_telegram_przyciski.cpp`, `wytnij_regulator.py` + `test_regulator_zd.cpp`,
`uruchom_testy.sh`), `WYNIKI/testy-pc.txt`.
