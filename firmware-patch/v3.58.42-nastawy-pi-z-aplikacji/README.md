# Centrala 3.58.42 — nastawy regulatora PI z aplikacji: `piKp` (Kp × 1000) i `piTi` (czas całkowania, min)

**Baza:** 3.58.41 (`../v3.58.41-telemetria-nauki-regulatora`). Patch 24 kawałków (nagłówek, wersja, WWW ×2, zmienne, tabela
użycia wg trybu, komenda `ustaw`, dziennik nastaw, `/api/status`, Telegram ×2, Firebase `/piec/ustawienia`, NVS odczyt + strażnik,
regulator). **Domyślne 80 / 20 = dotychczasowe stałe → samo wgranie nie zmienia regulacji.**

## Dlaczego
`ZD_PI_KP` 0,08 i `ZD_PI_KI` 0,004 były stałymi w kodzie — każda próba innej nastawy = nowy firmware. Przegląd grudnia
(`symulacje/WYNIKI-przeglad-grudzien.md`) i test skokowy 03.12 (odpowiedź po ~15 min, dochodzenie do poziomu > 1 h, +2 °C/80 min
przy syberku 27° → 76°) wskazują, że całka 20 min jest za szybka (oscylacja 60 min w nocy PI), ale pewną wartość trzeba dobrać na
piecu. Stąd dwie nastawy jak `wyprzedzenieServo`/`minOdstepServo`:

| Nastawa | Znaczenie | Zakres | Domyślnie | NVS |
|---|---|---|---|---|
| `piKp` | wzmocnienie Kp × 1000 (80 = 0,080 1/°C) | 5–250 | 80 | `piKp` |
| `piTi` | czas całkowania Ti [min]; **Ki = Kp / Ti** (0,080/20 = 0,004) | 5–240 | 20 | `piTi` |

`regulatorPiKrok()`: `du = kp·(e − e_poprz) + (kp/Ti)·e` z bieżących nastaw — zmiana działa od następnego kroku (1 min), **bez resetu
całki u**. Anty-windup bez zmian. Nastawy używane **tylko w trybie 2** (schowane w trybach 0/1, w raporcie Telegrama „bez znaczenia”).

Gdzie ustawisz: aplikacja Android **0.31.130** (arkusz Serwo → sekcja regulatora, wiersze „Wzmocnienie Kp (×1000)” i „Czas całkowania
Ti”), WWW pulpit/Ustawienia, Telegram (przyciski krok 10), komenda `ustaw piKp N` / `ustaw piTi N`. Zmiany trafiają do dziennika
nastaw (`log_ustawien`, `/piec/ustawienia_log`).

## Propozycja pierwszej zmiany (po wgraniu, przed nocą)
`piTi` **20 → 50** (Ki 0,004 → 0,0016), `piKp` bez zmian. Oczekiwane: mniej ruchów serw, słabsza huśtawka 60-minutowa; wolniejsze
doganianie po zasypie. Jeśli noc spokojna — kolejny krok 50 → 80; jeśli piec „odpływa” od zadanej na długo — wrócić do 30.

## Testy (`tests/uruchom_testy.sh` → `WYNIKI/testy-pc.txt`, WSZYSTKO OK, 165 [OK])
A sekcja E (nowa): domyślne 80/20 → Kp 0,080 / Ki 0,004; e = +3 K stałe → du/min 0,012 (80/20), 0,004 (80/60), 0,006 (40/20);
zmiana `piTi` 20 → 120 w locie → następny krok 0,002, u bez resetu; `piTi` 0 → dzielnik 1. A3: menu PI 19 przycisków (+Kp 70/90,
+Ti 10/30), linia raportu, parser `ust_piTi_120`, tryb 1 → „bez znaczenia: piKp, piTi”. B: znaczniki (nastawy, zakresy, NVS,
regulator bez `ZD_PI_KP/KI`, komenda, dziennik, status, Firebase, Telegram, WWW ×3), każda różnica względem 3.58.41 dotyczy
piKp/piTi (29 bloków), geometria i reszta regulatora bajt w bajt jak 3.58.41. B2: generator = patch = plik, SHA.

SHA-256 `src/main_centrala.cpp`: `108e79a173d1bc7338e48d08211edecd0f1745450862a94857434bbcaa2c8000`
