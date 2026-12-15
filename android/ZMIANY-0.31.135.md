# Android 0.31.135 — „Logi panelu LCD" w aplikacji

Bazuje na 0.31.134. Jeden nowy blok funkcji: przełącznik zapisu logów panelu
pokojowego i ich podgląd — z aplikacji, a nie tylko z Telegrama.

## Dlaczego

Do tej pory zapis logów panelu był przełączalny wyłącznie w Telegramie
(`/panel_log_wlacz` / `/panel_log_wylacz`) oraz przez endpointy HTTP, ale
zaden interfejs ich nie pokazywał. Teraz: **Serwis & Diagnostyka → Logi panelu LCD**.

## Co jest w arkuszu

* Stan z centrali na żywo: `Zapis: WŁĄCZONY/WYŁĄCZONY`, rozmiar `panel_log_a.txt`
  i `panel_log_b.txt`, liczba odebranych porcji, duplikatów i błędnych.
* Przełącznik **„Zapisuj logi panelu na centrali"** — to **ten sam** stan NVS,
  co przycisk w Telegramie (nie kopia, jedno ustawienie). Przeżywa restart.
* **Odśwież** — pobiera stan i ostatnie 100 linii po LAN.
* **Kopiuj pełne logi** — cały `panel_log_a.txt` + `panel_log_b.txt` (do 64 kB) do schowka.
* **Wyczyść logi panelu** — kasowanie z potwierdzeniem (dwustopniowe „TAK — wyczyść").

## Jak działa

Aplikacja rozmawia z centralą bezpośrednio po LAN (`http://<ip>/api/panel-log-*`) —
tam same endpointy, które zna WWW. Nic po stronie firmware nie trzeba zmieniać.
Wymaganie: **telefon w tej samej sieci co centrala** (albo w zasięgu jej AP).
Gdy centrala nie zgłosi prywatnego IPv4 albo jest starsza niż 3.59.0 —
apka zaznacza to jawnie, nigdy nie udaje sukcesu.

Stan przełącznika nie leci w `/piec/status`, więc aplikacja odpytuje
`/api/panel-log-status` przy wejściu do arkusza i po każdej zmianie.

## Szczegół techniczny

Logika parsowania odpowiedzi centrali jest w `core/PanelLog.kt` jako czyste
funkcje (`parsePanelLogStatus/Toggle/Clear`, `formatPanelLogSize`) —
7 testów jednostkowych w `PanelLogTest`. `POST /api/panel-log-toggle`
wymaga jawnego parametru `wlacz=0|1` (aplikacja NIGDY nie przełącza „na ślepo").

## Czego świadomie NIE zrobiono

* Nie dodano komendy Telegrama do listy terminala — terminal i tak nie obsługuje
  `panel_log_*` po stronie centrali (przełącznik celowo jest tylko w NVS Telegrama).
* Panel LCD (1.5.21) nie został zmieniony.
* `/api/panel-log-reset` (czyszczenie + licznik porcji) — tylko „Wyczyść pliki", jak w Telegramie.

## Wersje

* `versionCode` 31135, `versionName` **0.31.135**.
