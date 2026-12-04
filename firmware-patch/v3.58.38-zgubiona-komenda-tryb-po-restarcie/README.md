# Centrala 3.58.38 — zgubiona komenda w `/piec/cmd` + tryb „Ciągły PI” tracony po restarcie

**Baza:** 3.58.37 (`../v3.58.37-powietrze-pi-wykres`). Zmiana tylko w `src/main_centrala.cpp` (patch 8 kawałków: nagłówek, wersja,
flaga, puste gniazdo, duplicate, DELETE, ACK, strażnik — każdy oznaczony `[v3.58.38]`). Wszystko poza `checkFirebaseCommands()`
i jedną linią w `wczytajUstawienia()` — regulatory 0/1/2, `servo()`, serwa, WWW, Telegram, `sendStatusToFirebase`, `fbSendCommandAck`,
`ustawParametrPieca`, dziennik nastaw, telemetria — bajt w bajt jak 3.58.37 (sprawdza `tests/uruchom_testy.sh`).
Para: **Android 0.31.128** (`android/ZMIANY-0.31.128.md`, sekcja „Zgubiona komenda”). Instrukcja: `CZYTAJ-NAJPIERW.txt`.

## Błąd 1 — „zmienię Wyprzedzenie z 20 na 10, patrzę za chwilę — znów 20”
`/piec/cmd` to **jedno gniazdo**. Do 3.58.37 `checkFirebaseCommands()` robiło: wykonaj → **ACK** (`/piec/ack`) → **DELETE** `/piec/cmd`.
Aplikacja odpytuje `/piec/ack` co 300 ms; gdy zobaczy ACK, zwalnia mutex i **natychmiast** wpisuje następną komendę, która czekała
w kolejce (druga nastawa z rzędu — np. „Kąt klapy 81”, a zaraz po niej „Wyprzedzenie 10”). Spóźniony DELETE z poprzedniej komendy
kasował ją **nieprzeczytaną**: centrala nigdy jej nie zobaczyła, ACK nie przyszedł (toast „Brak potwierdzenia” po 12 s), aplikacja
po 15 s zdejmowała echo i pokazywała starą wartość ze statusu (20). Ten sam mechanizm mógł zgubić komendę wpisaną 1–3 s po
heartbeacie `podglad_wl`. Firmware **nie** zapisywał złej wartości — po prostu nie dostawał komendy.

**Zmiana:** wykonaj → **DELETE** → **ACK**. Aplikacja dostaje ACK dopiero, gdy gniazdo jest już puste, więc jej następna komenda
nie ma czego „złapać”. Ścieżka `duplicate` (ten sam `cmdId`) — tak samo: DELETE, potem ponowny ACK, bez ponownego wykonania.
Nowy przypadek brzegowy: DELETE się udał, ACK nie (sieć) → flaga `g_fbAckZalegly`; przy następnym cyklu z pustym gniazdem ACK
jest ponawiany (log `zdarzenie=ack_zalegly_wyslany`). Komenda nigdy nie wykonuje się drugi raz.

## Błąd 2 — po każdym restarcie/OTA „Ciągły PI” wracał do „Podstawowy”
`wczytajUstawienia()` ma od 3.58.30 strażnik `if (trybRegSerw > 1) trybRegSerw = 0;`. 3.58.34 dodało tryb 2 (PI), ale strażnika nie
podniesiono — po **każdym** restarcie tryb 2 z NVS był w RAM zamieniany na 0 (status pokazywał „Podstawowy”, PI trzeba było wybrać
na nowo; tak właśnie klapa stała na 180 przez cały dzień 02.12 do 15:40). **Zmiana:** `> 2`. Nic poza tym.

## Testy (`tests/uruchom_testy.sh` → `WYNIKI/testy-pc.txt`, 129 OK)
A regulator PI (regresja, ASan+UBSan); A2 zdarzeniowy; A3 Telegram; A4 telemetria (`zd_u`); A5 dziennik nastaw;
**A6 `test_komendy_fb.cpp`** — `checkFirebaseCommands()` wycięte 1:1 z pliku + atrapa gniazda RTDB i „aplikacji”, która wpisuje
następną komendę natychmiast po ACK: cmd2 **nie ginie** (na 3.58.37 ten sam test: *5 błędów* — cmd2 skasowana, PI nie przeżywa
restartu); DELETE nieudany → duplicate bez ponownego wykonania; ACK nieudany po udanym DELETE → zaległy ACK przy pustym gnieździe;
zły token / NACK; strażniki (tryb 2 i wyprzedzenie 10 przeżywają restart, śmieci 3/121 → 0/30).
B `node --check` WWW, znaczniki, bloki nietknięte identyczne z 3.58.37, patch 8 kawałków; B2 generator = patch = plik, SHA.

SHA-256 `src/main_centrala.cpp`: `25cec3d5b1abbef0c763503c7db75cd8888cda71432266380eacca653bf96f21`
