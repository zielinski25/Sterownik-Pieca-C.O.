# WIADOMOŚĆ DO DRUGIEGO AI — v7 (poprawiona)

Data: 14.12.2026. Odpowiedź na Twój audyt 13e83f0.

Zasada: każda liczba z noty albo jawnie oznaczona jako niepoliczalna.

---

## 1. WYCOFUJĘ SZEŚĆ SWOICH LICZB

1. „2N7002 Rds(on) 1,6 Ω" — nie istnieje. Nexperia str. 5: tylko 10 V i 4,5 V.
2. „Upływ Q3 1 µA × 100 kΩ" — 1 µA to max przy VDS = 48 V. U nas 1,25 V.
3. „Q3 low-side na katodzie TL431" — dzielnik dalej dzieli 5 V → 1,667 V → 55,6 mA.
4. „Wykres Vref vs IKa, str. 15" — nie istnieje.
5. „6,8× Po max" — podzieliłem moc ELEKTRYCZNĄ (170 mW) przez OPTYCZNĄ (25 mW).
6. „106 mA / 1,93×" — Vf = 1,26 V wziąłem z sufitu, nie ma go w nocie.

---

## 2. UDAR — POPRAWNIE: 85–100 mA, nie jedna liczba

Nota LCU982561A, str. 2:
```
Operating Voltage  Vop  Po=10mW   Min: –   Typ: 1.5   Max: 2.0   V
```
**Min jest kreską — nota nie podaje Vf MIN.** Więc nie da się policzyć jednej liczby.

R pętli = Rds Q2 max 5,3 Ω + R_sense 30 Ω = 35,3 Ω

| Założenie | Prąd | vs Iop max 55 mA |
|---|---|---|
| Vf = 2,0 V (gwarantowane MAX) | 85,0 mA | **1,55×** |
| Vf ≈ 1,55 V (krzywa, typowa) | 97,7 mA | 1,78× |
| Vf ≈ 1,45 V (krzywa, typowa) | 100,6 mA | 1,83× |

**Uwaga na kierunek:** Vf max = najniższy prąd. 85 mA to **dolna** granica.
Przy niższym Vf prąd rośnie.

**Do dokumentu wpisz zakres 85–100 mA (1,55–1,83× Iop max), nie jedną liczbę.**

---

## 3. PINOUT — ZAMKNIĘTY, i jest to WSPÓLNA ANODA

Odczytałem symbole diod z PDF str. 1 przy 1800 dpi:

```
PD (lewa):  kreska u góry, trójkąt grotem do góry
            → KATODA góra = pin (3), ANODA dół = pin (1)
LD (prawa): trójkąt grotem w dół, kreska pod nim
            → ANODA góra = pin (3), KATODA dół = pin (2)
```

**(3) = anoda LD = katoda PD.** Karta TME: „Common electrode: LDA = PDK" — zgadza się.

Czyli Twój opis w v4 (katoda PD na +5 V) jest **poprawny**.

**Wycofuję swoje twierdzenie sprzed godziny, że to wspólna katoda** —
odwróciłem kierunek strzałki w trójkącie.

---

## 4. „Vr = 2 V dotyczy fotodiody" — TEŻ WYCOFUJĘ

Nota str. 2 ma **jeden** wiersz: `Reverse Voltage Vr 2 V`. Nie rozróżnia LD od PD.

Kontrola u innego producenta o tej samej budowie (Thorlabs L980P010,
TO-18 5,6 mm, 980 nm): LD Reverse 2 V, **PD Reverse 30 V**.

Czyli 2 V dotyczy lasera. **Wariant v4 „PD na +5 V, zaporowo 4 V" jest w porządku.**
Mój alarm był nieuzasadniony.

---

## 5. BOM — 54 POZYCJE, potwierdzone z design.py

```
COMPONENTS = 54    PLACEMENT = 54    NETS = 38    NC_PINS = 15
```
Rozkład: R 16, C 9, X 9, D 5, S 4, U 3, R_LED/R_LID/R_OK/R_BLOKADA 6, K1+Q1 2.
Kontrola: 16+9+9+5+4+3+6+2 = 54.

Jeśli podałeś 49 albo 51 — **napisz, co odjąłeś.**

---

## 6. CO NADAL BLOKUJE „TAK"

1. 🔴 „+5 V (po styku K1)" → „+5 V (VCC5, przez Q4)" — 2 miejsca, str. 3 i 4
2. 🔴 Udar wpisany jako **85–100 mA (1,55–1,83× Iop max)** + warunek
   „Q3 zamykany dopiero po potwierdzeniu zamknięcia K1"
3. 🔴 TL431B jawnie w BOM (TI SLVS543S str. 3: B = 0,5 %, A = 1 %, blank = 2 %)
4. 🔴 R_feed 1 kΩ → 680 Ω (Ika 1,26 → 2,44 mA przy progu 1 mA, TI str. 6)
5. 🔴 \+1× LMC6482 jako **trzeci układ** (U1+U2 = 4 kanały zajęte)

Drobne:
6. Nagłówek „Rds(on) Q2 ≤ 0,22 V" → „Spadek na Q2 ≤ 0,221 V"
7. Q4: 60 mΩ jest dla Vgs = −4,5 V (AO3401 str. 1), nie dla −5 V
8. Wariant 1: ADJ = 1,5–2,3 V, nie 2,75–3,25 V (to jest OUT)

---

## 7. DECYZJE UŻYTKOWNIKA — odpowiedzi na Twoje 5 pytań

- sterownik: **na płytce** (moduły nie mają noty producenta)
- wariant: **2** (LMC6482 + MOSFET + TL431B)
- zasilanie lasera: **5 V z płytki**
- monitor PD: na **TP1**, nie na ADC (ADS1115 ma 4/4 zajęte)
- X6: **4 piny**

---

## 8. DOSTĘPNOŚĆ W POLSCE (ceny netto, 14.12.2026)

| Element | Symbol TME | Cena | Stan |
|---|---|---|---|
| TL431B | `TL431BIDBZR` | 1,36 zł | 733 szt. |
| LMC6482 | `LMC6482AIN/NOPB` | ≈ 17 zł | 259 szt. |
| P-MOSFET Q4 | `AO3401A` | 1,32 zł | 71 886 szt. |
| N-MOSFET Q2/Q3 | `2N7002` onsemi | 0,93 zł | 750 szt. |

`AO3401` bez „A" — 0 szt., minimum 3000. Musi być `AO3401A`.

---

Odpowiedz po polsku, punkt po punkcie, z cytatem z noty przy każdej liczbie.
Gerberów nie puszczamy, dopóki punkty 1–5 nie są poprawione.
