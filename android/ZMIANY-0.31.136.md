# Android 0.31.136 — „Zarządzanie plikami" w aplikacji

Bazuje na 0.31.135. Jeden nowy ekran: kasowanie plików na centrali i plików
panelu, w tej samej konwencji, co „Bufor offline" i „Zapis historii na flash"
(Ustawienia sterownika → **Zarządzanie plikami**).

## Dlaczego

Dotąd aplikacja pozwalała kasować wyłącznie logi panelu (0.31.135) oraz historię
CSV na flash. Teraz wszystkie kasowania plików zebrano w jednym miejscu i
dodano brakujące: logi centrali (dokładnie to samo, co „Wyczyść logi Flash"
w Telegramie), `/log_krytyczny.txt` i `/log_ustawien.txt`.

## Co jest w arkuszu

* **Na centrali (LittleFS):**
  1. Wyczyść logi centrali (log_a.txt + log_b.txt + bufory RAM) — `POST /api/log-clear`.
  2. Usuń `/log_krytyczny.txt` (historia alarmów) — `POST /api/fs-delete?file=/log_krytyczny.txt`.
  3. Usuń `/log_ustawien.txt` (dziennik nastaw) — `POST /api/fs-delete?file=/log_ustawien.txt`.
* **Na panelu pokojowym:**
  1. Wyczyść logi panelu (same pliki `panel_log_a.txt` / `panel_log_b.txt`) — `POST /api/panel-log-clear`.
     Zapis (włącz/wyłącz) zostaje jak był w NVS — to ten sam przełącznik, co w Telegramie i w „Logi panelu LCD".
  2. Pełne kasowanie panelu (pliki + licznik odebranych porcji + sesja odbioru) — `POST /api/panel-log-reset`.
     Przydaje się, gdy centrala „zapomniała" albo porcje się dublują; panel po tym wyśle logiczną historię od zera.

Każda akcja wymaga: sieć LAN, prywatny IPv4 centrali, **dwustopniowego potwierdzenia**
(pierwsze dotknięcie uzbraja, drugie kasuje po czerwonym przycisku). Żadna akcja
nie udaje sukcesu — toast i wpis w dziennik tylko po potwierdzeniu z centrali.

## Czego ten ekran świadomie NIE rusza

* `hist_short.csv` / `hist_long.csv` (historia temperatur) — czyści je wyłącznie
  **„Zapis historii na flash"**, bo tam kasowanie jest powiązane z przełącznikiem zapisu.
  Centrala sama odmawia (HTTP 409 / 503) usunięcia chronionych plików — aplikacja
  pokazuje to jawnie, nigdy nie „udaje" sukcesu.
* `panel_firmware.bin` (oczekujący firmware panelu) — celowo nie wystawiony; jego
  skasowanie to decyzja w zakładce OTA, nie przy porządkowaniu logów.
* Panel LCD (1.5.21) — bez zmian. Panel fizycznie nie ma trwałej pamięci plików;
  jego logi trzyma centrala (dlatego "pliki panelu" są tu na liście centrali).

## Gdzie ląduje log w aplikacji

* `LOGS` — wyczyszczenie logów centrali,
* `FILES` — usunięcie pojedynczego pliku,
* `PANEL_LOG` — operacje na plikach logów panelu.

## Zgodność z centralą

Endpointy są w centrali od dawna (3.59.0+; sprawdzone w 3.61.0) — **bez zmian w
firmware**. `POST /api/fs-delete` wymaga ścieżki z `/` i odrzuca `..`; aplikacja
wysyła tylko trzy stałe, bezpieczne ścieżki.

## Zmiana poboczna

Wpis „Logi panelu LCD" przeniesiony z grupy „Więcej" do **Ustawienia sterownika**,
obok „Zapis historii na flash" — bo to ta sama kategoria operacji na plikach.

## Wersje

* `versionCode` 31136, `versionName` **0.31.136**.
