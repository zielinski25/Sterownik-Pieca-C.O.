# CO JEST W TME — sprawdzone 13.12.2026

## ⚠️ NAJPIERW SPROSTOWANIE — myliłem się

W poprzedniej wiadomości napisałem: **„TME ma tylko TL431CLP ±2 % i 0 szt."**
**To było nieprawdziwe.** Sprawdziłem tylko jedną kartę produktu (`tl431clp`)
i wyciągnąłem wniosek o całej ofercie. Tak nie wolno.

**TME ma TL431 w wersji ±0,5 % (B) na stanie.** Szczegóły niżej.

---

## 1. TL431B — JEST W TME ✅

| Symbol TME | Wersja | Obudowa | Cena netto | Stan |
|---|---|---|---|---|
| **`TL431BIDBZR`** | **±0,5 %**, 2,495 V | SOT-23 | **1,36 zł** (1+) · **0,97 zł** (10+) · 0,86 zł (25+) | **733 szt.** ✅ |
| `TL431ACDBZR` | ±1 % | SOT-23 | 0,70 zł (1+) · 0,59 zł (10+) | 1 243 szt. |
| `TL431AIDBZR` | ±1 % | SOT-23 | 1,05 zł (1+) · 0,86 zł (5+) | 830 szt. |
| `TL431CLP` | **±2 %** | TO-92 | — | **0 szt.** ← tę jedną kartę widziałem wcześniej |

**Wniosek:** bierz **`TL431BIDBZR`** — 0,5 %, 1,36 zł, 733 szt. na półce, TME Łódź.
To domyka **punkt 3 z 5 punktów blokujących v4** — bez Micros, bez Allegro, bez Farnell.

---

## 2. LMC6482 — JEST W TME ✅

| Symbol TME | Obudowa | Stan | Cena (z tme.eu/en, USD) |
|---|---|---|---|
| **`LMC6482AIN/NOPB`** | **DIP-8** | **259 szt.** ✅ | 4,73 USD (1+) · 4,36 (10+) |
| **`LMC6482AIMX/NOPB`** | **SO-8** | **1 357 szt.** ✅ | 1,95 USD (1+) · 1,65 (5+) · 1,49 (10+) |

Uwaga: `LMC6482AIN` (bez „A") jest wersją o gorszym offsetcie (0,11 mV vs 1,35 mV) —
**bierz `AIN` (z „A") = precyzyjny**, tak jak wymagałem w recenzji v4.
To domyka **punkt 5** (potrzebny +1× LMC6482 — dual, więc 4 kanały z jednego układu).

---

## 3. Tranzystory — JEST W TME ✅

| Element | Symbol TME | Cena netto | Stan |
|---|---|---|---|
| **P-MOSFET (Q4)** | **`AO3401A`** | **1,32 zł** (1+) · **0,75 zł** (5+) | **71 886 szt.** ✅ |
| **N-MOSFET (Q2/Q3)** | `2N7002` onsemi | 0,93 zł (1+) · 0,56 zł (5+) | 750 szt. |
| alternatywa tańsza | `2N7002` Luguang | 0,52 zł (1+) · 0,26 zł (10+) | 9 618 szt. |

⚠️ `AO3401` **bez „A"** = **0 szt., min. 3 000 szt.** — nie da się kupić.
`AO3401A` = 71 886 szt. po 1,32 zł. **To ta sama rola, wersja „A" jest lepsza (Rds(on) 60 mΩ).**

---

## 4. Sterownik iC-WK — NIETYPOWE, ALE JEST W POLSCE

### ❌ TME — nie ma iC-Haus
TME ma **163 pozycje Laser Components**, ale **tylko diody i moduły laserowe**.
Zero scalonych sterowników iC-Haus. Fraz „laser driver" → „nie znaleziono".

### ✅ Semicon, Warszawa — MA iC-Haus

**`Sterownik laserowy iC-WKM`** — **12 szt. na stanie, 23,60 zł netto (29,03 zł brutto)**
Semicon sp. z o.o., ul. Zwoleńska 43/43A, 04-761 Warszawa, tel. 22 615 83 40

To jest **wersja M-type** (nasz laser jest M-type) — a nie uniwersalna.

Pozostałe pozycje iC-Haus w Semiconie (stan na 13.12):

| Symbol | Stan | Cena netto |
|---|---|---|
| **iC-WKM** (M-type) | **12 szt.** ✅ | 23,60 zł |
| iC-WKP | 9 szt. | 23,60 zł |
| iC-WJ / iC-WJZ | 7 szt. | — |
| iC-WK / iC-WKL | **0 szt.** | 23,60 zł |
| iC-WJB | **0 szt.** | 23,60 zł |

⚠️ **Do sprawdzenia przed zakupem:** `iC-WKM` to obudowa **SO8tp z padkiem termicznym**
i **inny pinout niż iC-WK**: 1 CI, 2 GND, 3 AGND, 4 MDK, 5 MDA, 6 VCCA, 7 VCC, 8 LDA.
**Nie ma wyprowadzenia LDK** — trzeba sprawdzić w nocie WKM, jak podłącza się katodę
lasera w konfiguracji M. **Nie kupuj, dopóki tego nie sprawdzę.**

### ✅ RS Polska — też ma iC-Haus, wysyłka z PL
| Nr kat. | Symbol | Cena netto |
|---|---|---|
| `288-4596` | IC-WKL SO8 | **16,67 zł** |
| `288-4595` | IC-WKL MSOP8 | 21,86 zł |
| `288-4592` | IC-WJB MSOP8 | 31,45 zł |
| `697-3541` | Eval Laser Driver Kit (Global Laser) | 842,22 zł |

Statusy: „Obecnie niedostępne" przy większości. RS 288-4596 (WKL) — do potwierdzenia.

---

## 5. REKOMENDACJA — bierz wariant 2 z v4, cały z TME

**Wariant „na płytce z iC-WK" traci sens, bo:**
- iC-WK jest **wycofywany** (EOL, „not recommended for new designs")
- w TME go nie ma
- w Semiconie `iC-WK` ma **0 szt.**; jest tylko `WKM` z innym pinoutem
- zostaje import z Farnell/RS/Silicon Ark (UK/USA) — sprzeczne z „kupujemy w Polsce"

**Wariant 2 z v4 (LMC6482 + MOSFET + TL431B) — 100 % w TME, jeden koszyk:**

| Pozycja | Ilość | Cena netto | Suma |
|---|---|---|---|
| `TL431BIDBZR` (±0,5 %, SOT-23) | 5 | 0,97 zł | 4,85 zł |
| `LMC6482AIN/NOPB` (DIP-8) | 1 | ≈ 17,00 zł | 17,00 zł |
| `AO3401A` (P-MOSFET) | 5 | 0,75 zł | 3,75 zł |
| `2N7002` onsemi (N-MOSFET) | 5 | 0,56 zł | 2,80 zł |
| **razem** | | | **≈ 28,40 zł** |

Plus reszta BOM-u (BPW34S, TSHF5410, TSAL6400, SRD-05VDC, SKHHALA010, rezystory,
kondensatory, ADS1115) — **też w TME**, dokładasz do tego samego koszyka.

**Jedna wysyłka, jedna faktura, wszystko z Łodzi.**

---

## 6. Czego nadal nie wiem

| # | Pytanie | Jak sprawdzić |
|---|---|---|
| 1 | Czy `iC-WKM` da się podłączyć do M-type bez LDK | Nota WKM (`Farnell 65640`) — pinout vs schemat aplikacyjny M |
| 2 | Czy RS 288-4596 (`iC-WKL SO8`, 16,67 zł) jest realnie dostępny | pl.rs-online.com — status „Obecnie niedostępne" |
| 3 | Czy TME sprowadzi iC-WK na zamówienie | formularz „produkt spoza oferty" na tme.pl |
| 4 | Cena `LMC6482AIN` w PLN | strona PL pokazała USD — potwierdzić w koszyku |

---

## 7. Co to zmienia w wiadomości do drugiego AI

`WIADOMOSC_DO_AI_v4_2026-12-13.md` — **punkty 3, 4 i 5 są już rozwiązywalne zakupowo:**

- **P3 (TL431B)** → `TL431BIDBZR` w TME, 1,36 zł, 733 szt. ✅
- **P4 (R_feed 680 Ω)** → bez zmian, to obliczenie, nie zakup
- **P5 (+1× LMC6482)** → `LMC6482AIN/NOPB` w TME, 259 szt. ✅

Zostają **P1** („+5 V po styku K1") i **P2** (udar 85 mA / 170 mW) — to poprawki
w tekście noty, nie zakupy. **Wiadomość jest gotowa do wysłania.**
