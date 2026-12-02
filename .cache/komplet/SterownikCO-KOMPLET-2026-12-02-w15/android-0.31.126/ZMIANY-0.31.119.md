# SterownikCO Android 0.31.119 — regulator zdarzeniowy w arkuszu Serwa (centrala 3.58.30+)

Baza: 0.31.118. `versionCode = 31119`, `versionName = "0.31.119"`. Zmiana tylko w aplikacji.

## Co robi
Arkusz **Serwa → Automatyka** ma nową sekcję **„Regulator zdarzeniowy (centrala 3.58.30)”**:

| wiersz | komenda do centrali | zakres |
|---|---|---|
| **Regulator zdarzeniowy** (kwadracik z echem, jak Antystop/Mieszadło) | `ustaw trybRegSerw 1|0` | WŁ = co minutę trend + przewidywanie, jeden krok, przerwa; WYŁ = ruch przy zmianie fazy pompy (jak dawniej) |
| **Wyprzedzenie** | `ustaw wyprzedzenieServo N` | 0–120 min (zalecane 30) |
| **Minimalny odstęp ruchów** | `ustaw minOdstepServo N` | 1–60 min (zalecane 15) |

Komendy idą tą samą drogą co pozostałe nastawy (`/piec/cmd` przez Firebase albo LAN) — dokładnie to, co dotąd
trzeba było wpisywać ręcznie w Terminalu. Wartości czytane z `/piec/status` (`PiecState.trybRegSerw /
wyprzedzenieServo / minOdstepServo`, `intField`). Starsza centrala (≤ 3.58.29) nie zgłasza pól → kwadracik „?”,
wiersze „brak odczytu”; reszta arkusza bez zmian.

## Pliki
* `core/PiecState.kt` — 3 pola + reset + parsowanie z zakresami (0–1, 0–120, 1–60).
* `ui/screens/sheets/Control.kt` — sekcja w `ServaSheet` po „Mnożnik korekty” (`CheckRowEcho` + 2 × `NumRow`).
* `app/build.gradle.kts` — 31119 / 0.31.119.
* Test: `PiecStateRegulatorFieldsTest` (parsowanie, brak pól na starszej centrali, odrzucenie wartości poza zakresem).

## Nastawy zalecane (symulator, eksploracja 4)
Regulator zdarzeniowy WŁ, wyprzedzenie 30, odstęp 15 + K3 z 0.31.118 (kąt klapy 36, kąt syberka 45, skok klapy 33,
skok syberka 10, histereza 1, odchylenie 3, mnożnik 2, zadana 55). Próg alarmu przegrzania: 70 °C.
