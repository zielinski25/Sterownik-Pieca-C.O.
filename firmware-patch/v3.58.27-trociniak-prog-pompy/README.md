# Centrala ESP32-S3 — v3.58.27 „Trociniak cyka od ustawialnego progu (domyślnie 30 °C)”

**Start: `CZYTAJ-NAJPIERW.txt`.** Zmienia się tylko `src/main_centrala.cpp` (SHA-256 w `SHA256SUMS.txt`).

| Plik | Co |
|---|---|
| `src/main_centrala.cpp` | pełny plik 3.58.27 = 3.58.26 + parametr `tempMinTrociniak` + zatrzask pompy w telemetrii |
| `main_centrala-v3.58.26-do-v3.58.27.patch` | `patch -p1` na plik 3.58.26 (SHA `19f546c3…`) → identyczny wynik |
| `tests/uruchom_testy.sh`, `tests/test_trociniak_prog.cpp`, `tests/test_telemetria_pompa.cpp`, `tests/wytnij_*.py` | testy PC (g++ + node + python); C = regresja 3.58.26/3.58.25 |
| `WYNIKI/testy-pc.txt` | `WSZYSTKO OK` |

## Logika (Wybór 1 — tryb czasowy)
```
blokada = trociniakBlokadaZimna(blokadaPoprzednio, t_ogrz, tempMinTrociniak)
   t_ogrz <  prog          → blokada (pompa STOP, cykl od zera)
   blokada ∧ t_ogrz ≤ prog+2 → blokada trzyma (histereza 2 °C)
   inaczej                 → cykl Czas ON / Czas OFF
```
`tempMinTrociniak`: 20–60 °C, domyślnie 30, NVS `tempMinTroc`, `ustaw tempMinTrociniak N` (Firebase / `/api/ustawienia-set`),
w `/api/ustawienia-get` i `/piec/status`. Wybór 2 (Kopciuch: Temp ON/OFF) i Wybór 3 (Auto: > 55 °C) bez zmian.

## Telemetria
Bit 0 `state` (POMPA) = pompa pracuje w chwili próbki **lub** pracowała od poprzedniej próbki (`g_pompaBylaOdProbki`,
ustawiany w `pompaUstaw(true)`, kasowany po próbce) — jak bit 3 mieszadła z 3.58.24. ABI próbki bez zmian.

Aplikacja Android 0.31.116: pole „Temp MIN cyklu” w arkuszu Pompa C.O., poprawiony opis trybów (AUTO ≠ „sam wybiera”).
