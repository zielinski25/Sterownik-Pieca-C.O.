# Firmware centrali 3.58.24 — mieszadło w telemetrii minutowej (bit 3 pola `state`)

Data: 2026-11-30 · następna po **3.58.23** (`firmware-patch/v3.58.23-dht22-u2/`, wgrana 28.11), zawiera wszystko, co ona.

Zmienia się **jeden plik**: `src/main_centrala.cpp` (SHA-256 w `SHA256SUMS.txt`). Patch względem 3.58.23:
**8 hunków, 13 linii kodu** (reszta komentarze). Dla pieca działa **tak samo jak 3.58.23**.

> **Ten plik nie był kompilowany w PlatformIO ani uruchamiany na płytce.** Instrukcja: `CZYTAJ-NAJPIERW.txt`.

## Po co
Aplikacja pokazuje na wykresie pompę (bit 0 `state`). Użytkownik chce tak samo widzieć mieszadło.
Dotąd stan mieszadła był tylko w `/piec/status` (`"mieszadlo": true/false`), nie w próbkach minutowych.

## Zmiany
1. `static volatile bool g_mieszadloByloOdProbki` + `mieszadloZanotujZalaczenie()` — zatrzask ustawiany w **każdym**
   miejscu, które włącza przekaźnik: automatyka `mieszadlo()`, `/api/mieszadlo-manual stan=wl`, komenda Firebase
   `mieszadlo_wl` (3 miejsca; test B pilnuje, że żadne `digitalWrite(mieszadlo_przekaznik, HIGH)` nie zostało bez zatrzasku).
2. `telemetryMieszadloBit(aktywnyTeraz, zatrzask)` → `TELEMETRY_STATE_MIESZADLO_ON = 1<<3`, gdy mieszadło pracuje
   w chwili próbki **lub** pracowało od poprzedniej; kasuje zatrzask. Dzięki temu cykl ON 30 s przy próbce co 60 s
   trafia do dokładnie jednej próbki (bez zatrzasku: losowo co druga).
3. `telemetryBuildSnapshot()`: `out.stateBits |= telemetryMieszadloBit(...)`. Bity 0–2 i ABI 80 B bez zmian.

## Testy na PC (`tests/uruchom_testy.sh`, wynik w `WYNIKI/testy-pc.txt`)
- **A** wycinek bloku `MIESZADLO-TELEMETRIA` + fragment `telemetryBuildSnapshot()` (stateBits) 1:1 z pliku:
  11 sprawdzeń, 0 błędów (także ASan+UBSan): spoczynek 0, ON teraz → 8, pompa+mieszadło → 9, krótki cykl między
  próbkami → bit w następnej próbce i skasowany zatrzask, ON przez dwie próbki → obie, bity 1–2 nietknięte.
- **B** znaczniki `[v3.58.24` ×8, 3.58.23 + patch = ten plik (SHA), HTML WWW identyczny, 8 hunków, jedyna usunięta
  linia kodu = `FIRMWARE_VERSION`, każda dodana linia kodu dotyczy zatrzasku/bitu.
- **C** pełne testy paczki 3.58.23 na tym pliku: A/B/B2 w 100 % (ZEW2 130, WILGOTNOSC 87, TELEMETRIA-DHT 25),
  D zaliczone; w C dokładnie 4 oczekiwane niezaliczenia (SHA, nagłówek, dwa „kod identyczny jak 3.58.22” — bo
  doszedł zatrzask/bit).

## Kiedy mieszadło rusza (automatyka — bez zmian)
`mieszadloWlaczony` (auto-ON gdy trociny > 30 °C) **i** brak override **i** (`t_ogrz ≥ 55 °C` **lub** Rozpalanie)
→ odliczanie „Czas OFF” (dom. 10 min, od nowa po każdym spełnieniu warunków) → ON na „Czas ON” (dom. 30 s) → OFF …
