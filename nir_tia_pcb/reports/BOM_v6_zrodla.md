# BOM — źródła symboli TME (dowód sprawdzenia)

Data sprawdzenia: **2026-12-11** (tme.eu, wersja PL). Płytka: commit `6d1762e`.
Licznik: **11 symboli sprawdzonych i istniejących** + **2 dowody braku** (K1, X7 1050 nm) + 1 nieistniejąca fraza (TS-1088 — odrzucona, użyto ALPS).
W pliku BOM kolumnę „OK" ma **tylko** tych 11 pozycji; reszta to „?" (konwencja TME do potwierdzenia podpowiedzią).

## 1. Sprawdzone symbole (OK = 11)

| # | Symbol TME | Producent / oznaczenie | Parametry ze strony TME | Stan 2026-12-11 | Link |
|---|---|---|---|---|---|
| 1 | `BPW34S` | ams OSRAM „BPW 34 S" | fotodioda, DIL, **SMD**, 850 nm, 400–1100 nm, 60°, Id=2 nA | 5 914 szt. | https://www.tme.eu/pl/details/bpw34s/fotodiody/ams-osram/bpw-34-s/ |
| 2 | `LMC6482AIMX/NOPB` | Texas Instruments | WO, 2 kan., SO8, 1,5 MHz, 3–15,5 V, rail-to-rail | **1 szt.** | https://www.tme.eu/pl/details/lmc6482aimx_nopb/wzmacniacze-operacyjne-smd/texas-instruments/ |
| 3 | `1N4148W-7-F` | Diodes Incorporated | dioda przełączająca, SMD, 100 V, 0,3 A, 4 ns, **SOD123** | **0 szt.** | https://www.tme.eu/pl/details/1n4148w-7-f/diody-uniwersalne-smd/diodes-incorporated/ |
| 4 | `SMD0805-10K-1%` | RoyalOhm `0805S8F1002T5E` | 10 kΩ, 0805, 0,125 W, ±1%, 150 V | 3 368 530 szt., **MOQ 100** | https://www.tme.eu/pl/details/smd0805-10k-1%25/rezystory-smd/royalohm/0805s8f1002t5e/ |
| 5 | `SMD0603-49R9-1%` | RoyalOhm `0603SAF499JT5E` | 49,9 Ω, 0603, 0,1 W, ±1%, 50 V | 158 700 szt., **MOQ 100** | https://www.tme.eu/pl/details/smd0603-49r9-1%25/rezystory-smd/royalohm/0603saf499jt5e/ |
| 6 | `CC0603KRX7R9BB104` | Yageo | 100 nF, 50 V, X7R, ±10%, 0603 | **1 szt.** | https://www.tme.eu/pl/details/cc0603krx7r9bb104/kondensatory-mlcc-smd/yageo/ |
| 7 | `SKHHALA010` | ALPS | TACT, SPST, 0,05 A/12 V, **THT**, 6×6×3,5 mm, przycisk 4,3 mm | 2 297 szt. | https://www.tme.eu/pl/details/skhhala010/mikroprzelaczniki-tact/alps/ |
| 8 | `TSHF5410` | Vishay | nadajnik IR, **5 mm**, **λd = 890 nm**, 22°, 50 mW, THT, 100 mA | **17 szt., MOQ 1** | https://www.tme.eu/pl/details/tshf5410/diody-led-ir/vishay/ |
| 9 | `TSAL6400` | Vishay | nadajnik IR, 5 mm, 940 nm, 25°, 160 mW, THT | **3 306 szt., MOQ 1** | https://www.tme.eu/pl/details/tsal6400/diody-led-ir/vishay/ |
| 10 | `L-934SRD-J4` | Kingbright | LED 3 mm, czerwona **super**, 600–1500 mcd, 40°, 1,85–2,5 V | 11 079 szt., MOQ 1 | https://www.tme.eu/pl/details/l-934srd-j4/diody-led-tht-okragle/kingbright-electronic/ |
| 11 | `L-934SGD` | Kingbright | LED 3 mm, zielona **super**, 40–60 mcd, 60°, 2,2–2,5 V | **0 szt.** (15 000 w mag. zewn.), MOQ 1 | https://www.tme.eu/pl/details/l-934sgd/diody-led-tht-okragle/kingbright-electronic/ |

## 2. Dowody braku / odrzucenia

| Pozycja | Wynik wyszukiwania na tme.eu | Wniosek |
|---|---|---|
| `SRD-05VDC-SL-C` (K1, SANYOU) | 1 wynik: **MIKROE-3357** — płytka Click z tym przekaźnikiem (85,62 zł); samego przekaźnika brak | K1 → kup osobno (Allegro/Botland/AVT) |
| emiter 1050 nm, obudowa 5 mm (X7) | brak takiego elementu (diody IR w TME kończą się ~950 nm) | X7 → **nieobsadzone (rezerwa)** |
| `TS-1088-AR02016` | „fraza nie została znaleziona w aktualnej ofercie" | odrzucone, S3 = ALPS `SKHHALA010` |
| `RC0805FR-0710KL` (Yageo) | trafienie tylko przez grupę → TME sprzedaje `SMD0805-10K-1%` (RoyalOhm); oznaczenie Yageo nie jest osobną pozycją | w tabeli symbol standaryzowany, Yageo jako odpowiednik |
| `L-934ID` (zwykła czerwona) | istnieje: 8–50 mcd, 60°, 40 061 szt. | **nieużywana** — wybrano `L-934SRD-J4` (~20× jaśniejsza) |
| `L-934SGD` | istnieje, ale **0 szt. w TME** (15 000 w mag. zewn.) | zamówić wcześniej; awaryjnie `L-934GD` |

## 3. Dlaczego S3 = SKHHALA010
Footprint `Button_Switch_THT:SW_PUSH_6mm`: pady w (0,0) i (6,5,0) oraz (0,4,5) i (6,5,4,5), drill 1,1 mm —
rozstaw **6,5 × 4,5 mm** (odczyt z pliku biblioteki KiCad 9). ALPS SKHHALA010 ma dokładnie taki rozstaw
wyprowadzeń (specyfikacja KHH-702: „6.5 / 4.5"), więc wchodzi w istniejące pady bez zmian w płytce.

## 4. Symbole „?" (konwencja TME, do potwierdzenia podpowiedzią)
`SMD0805-4K7-1%`, `SMD0805-47K-1%`, `SMD0805-1K-1%`, `SMD0805-220R-1%` — konwencja `SMD0805-<WARTOŚĆ>-1%`
potwierdzona dwoma trafieniami (`10K`, `49R9`).
`CC0603JRNPO9BN221` (220 pF C0G), `CL21A106KAYNNNE` (10 µF 0805), `ZL262-2SG`/`ZL262-3SG` (goldpin),
`MMSD4148T1G` (zamiennik SOD-123) — do potwierdzenia przed zamówieniem. W razie braku: dowolna listwa
2,54 mm THT, dowolna dioda SOD-123 100 V, dowolny MLCC C0G 220 pF 50 V 0603.
