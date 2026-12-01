# Centrala 3.58.33 — wykres regulatora: `zd_tkor` / `zd_tf` / `zd_pred` / `zd_ruch` w rekordzie telemetrii 1 min

**Baza:** 3.58.32 (`../v3.58.32-telegram-przyciski`). Zmiana tylko w `src/main_centrala.cpp` (patch 139 linii). Regulator (poza jedną linią
ustawiającą flagę ruchu), serwa, pompa, Telegram, WWW, spool, `TelemetrySample`, `ustawParametrPieca()` — bajt w bajt jak 3.58.32
(sprawdza `tests/uruchom_testy.sh`). Para: **Android 0.31.120** (`android/ZMIANY-0.31.120.md`).

## Kontrakt rekordu (dla aplikacji)
Rekord `piec/telemetry/1m/<rrrr/mm/dd>/<nonce>-<seq>` dostaje po `t_zewn_2`/`dht_*`, przed `"age"`, pola opcjonalne:

| pole | znaczenie | kiedy |
|---|---|---|
| `"zd_tkor":NN.N` | `zd.Tkor` — odczyt kotła + poprawka artefaktu | `trybRegSerw==1` i `zd.Tf` gotowe |
| `"zd_tf":NN.N` | `zd.Tf` — po filtrze EMA (z tego liczony trend) | j.w. |
| `"zd_pred":NN.N` | `zd.Tpred` — przewidywanie za `wyprzedzenieServo` min | j.w.; pominięte gdy NaN |
| `"zd_ruch":1` | regulator wykonał ruch serw od poprzedniej próbki | przy ruchu, niezależnie od wartości |

Zakres kodowania `int16 ×10` (−200…200 °C; poza = pole pominięte). Brak pól = rekord identyczny z 3.58.32.

## Jak to działa
* `struct ZdProbkaBoczna {seq, tkorX10, tfX10, predX10, flagi}` × 64 = `g_zdBoczny` (768 B RAM, `portMUX`), indeksowany `sampleSeq % 64`.
* `historiaZapiszProbke()` → po `telemetryBuildSnapshot()` (`telemetryBuilt`), **przed** `g_telemetryRing.push()`: `zdBocznyZapisz(sampleSeq)`
  (wartości tylko przy `trybRegSerw==1 && !isnan(zd.Tf)`; bit ruchu z latcha `g_zdRuchOdProbki`, który ustawia `regulatorZdarzeniowyKrok()`
  zaraz po `zd.ruchy++`, a `zdBocznyZapisz` zeruje).
* `telemetryAppendPathForSample()` → `zdBocznyOdczyt(sessionNonce, sampleSeq)`: pola tylko gdy `g_telemetrySessionNonceReady`,
  nonce próbki == nonce bieżącej sesji i slot ringu ma ten sam `seq` (próbki ze spoola po restarcie lub starsze niż 64 min → bez pól).
* Status Firebase `/piec/status` (`zbudujJsonStatusPelny`) dostaje obiekt `"zd":{tryb,tkor,tf,v,pred,d,tau,n,ruchy,ost_ruch_min}`
  (= `regulatorZdarzeniowyJson()`, dotąd tylko w LAN `/api/status`) — aplikacja czyta z niego punkt „na żywo” i diagnostykę w arkuszu Serwa.
* **80‑bajtowa `TelemetrySample` i format spoola nietknięte** (świadoma decyzja: zero ryzyka dla odtwarzania spoola i R143/R170).
* Bufor JSON partii: 10 rekordów × (+≈60 B) mieści się w `TELEMETRY_JSON_BUFFER_BYTES = 8192` z dużym zapasem (test „za mały bufor” → `false`, bez przepełnienia).

## Pliki
`src/main_centrala.cpp`, `main_centrala-v3.58.32-do-v3.58.33.patch`, `SHA256SUMS.txt`, `CZYTAJ-NAJPIERW.txt`,
`tests/` (`zastosuj_zmiany.py` generator 3.58.32→33, `wytnij_telemetria.py` + `test_telemetria_zd.cpp` (serializator 1:1),
`wytnij_regulator.py` + `test_regulator_zd.cpp` (regulator + `zdBocznyZapisz`), `wytnij_telegram.py` + `test_telegram_przyciski.cpp` (regresja),
`uruchom_testy.sh`), `WYNIKI/testy-pc.txt`.
