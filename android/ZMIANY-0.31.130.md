# Android 0.31.130 — nastawy regulatora PI (Kp, Ti) z aplikacji (03.12)

Życzenie: „czy nie można tego ustawiać z aplikacji, a nie ciągle wgrywać”. Centrala **3.58.42** zamienia stałe `ZD_PI_KP`/`ZD_PI_KI`
na nastawy `piKp` (Kp × 1000) i `piTi` (czas całkowania, min; Ki = Kp/Ti). Aplikacja je pokazuje i ustawia.

## Co widać
- Arkusz **Serwo → „Regulator i automatyka (tryb Auto)”**, tylko gdy tryb regulatora = **Ciągły PI** (w trybach Podstawowy/Trend
  schowane i wymienione w napisie „schowane: … wzmocnienie Kp, czas całkowania Ti”):
  - **Wzmocnienie Kp (×1000)** — 5–250; 80 = 0,080 (dotychczas). Mniej = spokojniej, więcej = ostrzej.
  - **Czas całkowania Ti** — 5–240 min; 20 = dotychczas. Piec odpowiada po ~15 min i dochodzi > 1 h, więc 50–90 spokojniej.
- Starsza centrala (≤ 3.58.41) nie zgłasza pól → wiersze „brak odczytu”, jak przy każdej nowej nastawie.
- Dziennik nastaw: „Wzmocnienie Kp (×1000) 80 (= 0.080)”, „Czas całkowania Ti 50 min”.

## Zmiany w kodzie
- `PiecState.kt`: pola `piKp`, `piTi` (+ reset, + `intField` z zakresami 5–250 / 5–240).
- `Control.kt`: dwa `NumRow` za „Minimalny odstęp ruchów” (`commitNum` → `ustaw piKp N` / `ustaw piTi N`); `regNastawaUzywana`
  `"piKp","piTi" -> tryb == 2` (ta sama tabela co C++ `nastawaRegUzywana` i JS); `REG_NASTAWY_OPIS` + 2 pozycje.
- `UstLog.kt`: nazwy i format wartości.
- `build.gradle`: 31130 / 0.31.130.

Budowa: `cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug` (JDK 21).
