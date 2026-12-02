# Android 0.31.125 — nastawy serw pokazywane według trybu regulatora (02.12)

Do pary z centralą **3.58.35** (która robi to samo w Telegramie `/nastawy`, dialogu „Serwa” i zakładce Ustawienia na WWW).
Zmiana czysto prezentacyjna — aplikacja wysyła te same komendy `ustaw <pole> <wartość>` co dotąd.

## Zmiany
- **Serwa → „Regulator i automatyka (tryb Auto)”** — jedna sekcja zamiast dwóch: najpierw **Tryb regulatora**
  (Jak dawniej / Zdarzeniowy / PI powietrze), pod nim tylko nastawy, które wybrany tryb naprawdę czyta:

  | nastawa | 0 jak dawniej | 1 zdarzeniowy | 2 PI |
  |---|:-:|:-:|:-:|
  | zadana, kąt klapy = 100 %, kąt syberka = 0 % | ✔ | ✔ | ✔ |
  | wyprzedzenie | — | ✔ | ✔ (opis: „przy PI zalecane 10”) |
  | minimalny odstęp ruchów | — | ✔ | — |
  | histereza, skok klapy, skok syberka, odchylenie, mnożnik | ✔ | ✔ | — |

- Pod wyborem trybu notka „Bez znaczenia tutaj (schowane, wrócą po zmianie trybu): …” — żeby było wiadomo, czego brakuje.
  Schowane nastawy nie są kasowane; centrala trzyma je w NVS.
- Tabela w jednym miejscu: `regNastawaUzywana(pole, tryb)` na końcu `Control.kt` — identyczna z C++ `nastawaRegUzywana`
  (3.58.35) i JS `regNastawaUzywana`. Brak pola `trybRegSerw` w JSON (starsza centrala) → wszystkie wiersze widoczne.
- Kolejność wierszy: zadana, histereza, wyprzedzenie, odstęp, kąty, skoki, odchylenie, mnożnik (jak w PWA 3.58.35).

## Build
`cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug` →
`copy .\app\build\outputs\apk\debug\app-debug.apk "$env:USERPROFILE\Desktop\SterownikCO-0.31.125-debug.apk"`.
