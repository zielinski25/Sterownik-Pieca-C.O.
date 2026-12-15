# Android 0.31.137 — „Zarządzanie plikami” bez duplikatu kasowania panelu

Bazuje na 0.31.136 (wydanej). Jedna profesjonalna zmiana układu, bez nowych funkcji.

## Dlaczego

0.31.136 wystawiał „Wyczyść logi panelu (same pliki)” w **dwóch** arkuszach:
* „Logi panelu LCD” (0.31.135) — przycisk „Wyczyść logi panelu”,
* „Zarządzanie plikami” (0.31.136) — identyczny efekt `POST /api/panel-log-clear`.

Dwukrotne wystawienie tej samej akcji myli („czy to to samo?”).

## Co zmieniono

* **„Zarządzanie plikami”** zostawia tylko to, czego nie ma w „Logi panelu LCD”:
  * Wyczyść logi centrali (`/api/log-clear`),
  * Usuń `/log_krytyczny.txt` i `/log_ustawien.txt` (`/api/fs-delete`),
  * Pełne kasowanie panelu — pliki + licznik porcji + sesja (`/api/panel-log-reset`).
  W arkuszu jest teraz wskazówka, że zwykłe kasowanie samych plików panelu
  (panel_log_a/b) jest w „Logi panelu LCD”.
* Z „Logi panelu LCD” nic nie zniknęło (przełącznik, podgląd 100 linii, kopiowanie całości, kasowanie).
* Usunięto nieużywaną już funkcję `AppModel.clearPanelLogFiles()`.

## Wersje

* `versionCode` 31137, `versionName` **0.31.137**.
