# Centrala 3.58.37 — powietrze regulatora PI na wykresie (`zd_u` w rekordzie telemetrii)

**Baza:** 3.58.36 (`../v3.58.36-dziennik-nastaw-firebase`). Zmiana tylko w `src/main_centrala.cpp` (patch 5 kawałków: nagłówek,
wersja, ring, zapis, rekord — każdy oznaczony `[v3.58.37]`). Wszystko poza tym — regulatory 0/1/2, `servo()`, serwa, WWW, Telegram,
`sendStatusToFirebase`, dziennik nastaw, `TelemetrySample` (ABI spoola 80 B) — bajt w bajt jak 3.58.36 (sprawdza
`tests/uruchom_testy.sh`). Para: **Android 0.31.128** (`android/ZMIANY-0.31.128.md`). Instrukcja: `CZYTAJ-NAJPIERW.txt`.

## Powód
W trybie Ciągły PI (`trybRegSerw 2`, od 3.58.34) wykres w aplikacji pokazywał tylko *że* regulator ruszył serwami (`zd_ruch`), a nie
*ile* powietrza zadał. `u` (0..1) był tylko w statusie na żywo (`"zd":{"u":..}`). Po fakcie nie dało się zobaczyć, kiedy PI dał
100 % i piec mimo to nie grzał (koniec paliwa), ani jak schodził do zera po przestrzale (wykres 02.12 15:32–16:51).

## Zmiana
| miejsce | co |
|---|---|
| `struct ZdProbkaBoczna` (boczny ring 64 próbek z 3.58.33) | `uint8_t uProc = 255` (0..100, 255 = brak) + bit 2 flag „u obecne”. `sizeof` = 12 B (było 11 B wyrównane do 12) → RAM bez zmian. |
| `zdBocznyZapisz()` (co 60 s z `historiaZapiszProbke`) | `if (trybRegSerw == 2 && zd.u >= 0 && isfinite(zd.u)) { flagi |= 4; uProc = lroundf(constrain(u,0,1)*100); }` — przed sekcją krytyczną. Tryb 0/1 i `u == -1` (przed inicjalizacją z pozycji serw): bit nieustawiony. |
| `telemetryAppendPathForSample()` | `if ((flagi & 4) && uProc <= 100) "zd_u":<n>,` tuż za `zd_ruch`, przed `age`. Rekord bez wpisu w ringu / inna sesja / starsze firmware → pola nie ma. |

Przykład rekordu (test A4): `…,"zd_tkor":62.2,"zd_tf":61.8,"zd_pred":65.2,"zd_ruch":1,"zd_u":37,"age":[…]`.

## Testy (`tests/uruchom_testy.sh` → `WYNIKI/testy-pc.txt`, 111 OK)
A regulator PI (50 OK, ASan+UBSan) + **[3.58.37]** `zdBocznyZapisz` w trybie 2: bit 2 + `uProc = round(u·100)`, `u=1 → 100`,
`u=0 → 0` (zero to wartość), `u=-1 → brak`, tryb 1 → brak; A2 zdarzeniowy (regresja + tryb 1 bez bitu); A3 Telegram (regresja);
**A4 telemetria**: `zd_u` tylko z bitem 4, za `zd_ruch`/przed `age`, 255 i >100 pominięte, JSON poprawny (node);
A5 dziennik nastaw (regresja); B `node --check` WWW, znaczniki, bloki nietknięte identyczne z 3.58.36, patch 5 kawałków;
B2 generator = patch = plik, SHA.
