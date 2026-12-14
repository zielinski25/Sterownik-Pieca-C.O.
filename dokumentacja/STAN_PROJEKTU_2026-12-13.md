# STAN PROJEKTU — 13.12.2026

**Dokument zbiorczy, zastępuje rozproszone raporty.** Poprzednie wersje
w `archiwum/`. Każda liczba ma źródło: nota producenta (plik w
`datasheety/`), plik repo, albo wyliczenie — jawnie oznaczone.

---

## 1. Pinout lasera — ROZSTRZYGNIĘTY z rysunku noty

**Źródło:** `datasheety/LCU982561A_LaserComponents_Ver02.pdf`, str. 1,
schemat „External dimensions", odczytany z renderu 600–2000 dpi
i potwierdzony niezależnie przez kartę TME (`LDA = PDK`).

```
              (3) Case
                 |
        +--------+--------+
        |                 |
      [PD]              [LD]
    katoda            anoda
     (góra)           (góra)
        |                 |
      (1) Anoda       (2) Katoda
       monitor         laser
```

| Pin | Funkcja | Uwaga |
|---|---|---|
| **(1)** | anoda monitor PD | fotodioda, katoda wspólna z LD |
| **(2)** | katoda lasera | prąd roboczy wypływa tędy |
| **(3)** | **Case — wspólna: anoda LD + katoda PD** | |

**Potwierdzenie:** TME, karta LCU982561A → „Wspólna elektroda: **LDA = PDK**"
(anoda laser diody = katoda fotodiody). Zgadza się z odczytem rysunku.

### ⚠️ Konsekwencja dla projektu — DO DECYZJI

`design.py:152` → `"LASER_RET": ["X6.2", "K1.1"]` · `K1.1` = COM, `K1.3` = NO
→ GND gdy cewka zasilona.

Czyli **pin (2) lasera jest zwierany do masy**. Ale pin (3) jest wspólną
anodą LD — a on **nie jest podłączony do niczego**.

**Jeśli pin (3) nie zostanie podłączony do +5 V, laser nie zaświeci.**
Obwód wymaga: `+5 V → (3) → LD → (2) → Q1 → GND`.

**Pytanie do użytkownika:** czy X6 ma być 3-pinowy
(`1`=PD, `2`=LD katoda, `3`=anoda +5 V)? To zmiana złącza **i płytki**.
Bez tego sterownik nie zadziała — niezależnie od wybranego wariantu.

---

## 2. 🔴 Prąd diod IR — model zakłada 100 mA, płytka daje 7,3 mA

**Rozbieżność trójdrożna, potwierdzona w trzech plikach:**

| Źródło | Prąd | Rezystor |
|---|---|---|
| `stale_projektu.py:67` (model optyczny) | **100 mA** (`φ_e = 53 mW`) | — |
| `PLAN_BUDOWY.md:117` (plan) | **94 mA** | 36 Ω / 1 W |
| `design.py:79` (płytka) | **7,3 mA** | 220 Ω 0805 |

**Wyliczenie z not** (Vishay 81303 Rev1.8 / 81011 Rev2.1):

```
TSHF5410:  Vf max 1,7 V → I = (3,3 − 1,7)/220 =  7,27 mA   φ_e ≈ 3,85 mW
TSAL6400:  Vf max 1,6 V → I = (3,3 − 1,6)/220 =  7,73 mA   φ_e ≈ 3,09 mW
```

### Skutek dla toru pomiarowego

Model liczy fotoprądy przy 100 mA:

| Kanał | Model | Rzeczywiste | Napięcie na Rf 4,7 kΩ |
|---|---|---|---|
| Ch1 (890 nm) | 82,1 µA / 386 mV | **6,0 µA / 28 mV** | spadek **13,7×** |
| Ch2 (940 nm) | 63,8 µA / 300 mV | **4,9 µA / 23 mV** | spadek **13,0×** |

**Cały bilans SNR w `PLAN_BUDOWY.md:32` jest policzony dla prądu, którego
ta płytka nie dostarczy.**

### Dlaczego nie da się po prostu zmienić rezystora na 36 Ω

```
R = 36 Ω → I = (3,3 − 1,7)/36 = 44,4 mA,  P(R) = 71 mW
```

Ale **GPIO ESP32**: zalecane 12 mA, absolutne maksimum 40 mA.
**44 mA (nie mówiąc o 94 mA) jest nieosiągalne bez tranzystora.**

Więc wariant „36 Ω / 1 W" z `PLAN_BUDOWY:117` **sam w sobie jest błędny** —
zakłada 94 mA z pinu GPIO.

### Trzy możliwe rozwiązania

| # | Rozwiązanie | Koszt | Skutek |
|---|---|---|---|
| **A** | Zostawić 220 Ω, **przeliczyć model na 7,3 mA** | 0 zł | SNR spada ~13× |
| **B** | Dodać 4× NMOS (jak Q1) + zmniejszyć R do 36 Ω | 4 tranz. + 4 rezyst. | pełna moc, wymaga zmiany płytki |
| **C** | Zasilać LED z 5 V, nie z 3,3 V | zmiana netlisty | (5−1,7)/220 = 15 mA — wciąż za mało |

**Rekomendacja: B**, bo bez pełnego prądu cały projekt optyczny traci
założoną dokładność. Ale to decyzja użytkownika.

---

## 3. Noty — stan i potwierdzone liczby

### Na dysku: 8 PDF (`datasheety/`)

| Plik | Nota | Kluczowe liczby (odczytane z PDF) |
|---|---|---|
| `LCU982561A_LaserComponents_Ver02.pdf` | Ver.02 | Ith 12/20 mA, Iop 44/55 mA, Im 0,1/0,2 mA, Vr max **2 V**, η 0,5–0,8 mW/mA |
| `Osram_BPW34S_Ver1.1_2014-01-09.pdf` | **Version 1.1** | λ_max **850 nm**, pole **7,02 mm²**, C₀ **72 pF**, ±60°, V_R 32 V |
| `Vishay_BPW34_BPW34S_81521_Rev2.1_2011-08-23.pdf` | Rev 2.1 | λ_max 900 nm, pole 7,5 mm², C₀ 70 pF, ±65°, V_R 60 V |
| `Vishay_TSHF5410_81303.pdf` | **Rev 1.8** | **±27°**, I_e 40/62/120, φ_e 53 mW, V_f max 1,7 V (`'22'` = 0 trafień) |
| `Vishay_TSAL6400_81011.pdf` | **Rev 2.1** | ±25°, I_e 25/50/125, φ_e 40 mW, V_f max 1,6 V |
| `2N7002.pdf` | **Nexperia Rev. 7** | R_DSon 2,8/**5 Ω** @10 V; 3,8/**5,3 Ω** @4,5 V; V_GS(th) 1–2,5 V |
| `AO3401.pdf` | Rev 6.1 | R_DSon 41/**50**, 47/**60**, 60/**85** mΩ; V_GS max ±12 V |
| `LM317L.pdf` | Rev. H (39 str.) | V_ref 1,25 V, R_thJA TO-92 180 °C/W, I_O 2,5–100 mA |

### Wyciągi tekstowe (`archiwum/noty_tekstowe/`)
ADS1115 (SBAS444E), LMC6482 (SNOS674 Rev.G), DS18B20, PTFE —
zapisane z odczytu, bez oryginału PDF.

### Nadal brak PDF
`ADS1115` · `1N4148W` · `SRD-05VDC-SL-C` · `L-934SGD` · `L-934SRD-J4` ·
`SKHHALA010` · `DS18B20` · `ESP32-WROOM-32E`

---

## 4. Błędy wykryte w dokumentacji — do poprawy

| # | Co | Gdzie | Status |
|---|---|---|---|
| 1 | „GBW nie ma w tabeli TI" — **jest**, 1,5 MHz typ / 1,0 min | `SCHEMAT_TIA_C_O.md:136,249,258` | 🔴 fałsz, potwierdzone też kartą TME |
| 2 | Nota **Vishaya** zamiast Osram | `SCHEMAT_TIA_C_O.md:259` | 🟠 zła nota |
| 3 | Pole **7,5 mm²** zamiast 7,02 mm² | `INSTRUKCJA_DLA_AI_OBUDAWA_STL.md:37` | 🟠 −6,4 %, potwierdzone w PDF |
| 4 | TSHF5410 „22°" zamiast **±27°** | `BOM_v6_zrodla.md:18` | 🔴 źródło = karta TME (stara rew. 1.4) |
| 5 | X4 opisany „880 nm", element **890 nm** | `design.py:65,75` | 🔴 pomyłka montażowa |
| 6 | Cf,min z wymyślonych 1,2 MHz | `SCHEMAT_TIA_C_O.md:133` | 🟠 uzasadnienie |
| 7 | **Prąd LED 100/94/7,3 mA** | patrz §2 | 🔴 najpoważniejsze |
| 8 | **Brak +5 V na pin (3) lasera** | `design.py:152` | 🔴 blokuje działanie |

### Moje własne błędy, wycofane
- **„Osram λ_max 920 nm, Ver. 1.7"** — PDF podaje **850 nm, Ver. 1.1**;
  `'920'` = 0 trafień. Wycofane.
- **R_DSon 1,6 Ω** — wycofane (poprawnie 2,8/5 Ω).
- **„Upływ Q3 8 %"** — wycofane (I_DSS dotyczy 48 V, u nas ≈1,25 V).
- **„LM317 dropout na granicy"** — skorygowane (2,5 V to ROC).
- **„7,5 mm² dla BPW34S"** — błędne dla Osrama (7,02 mm²).

---

## 5. Sterownik lasera — warianty

**Stan:** płytka ma `X6` 1×02 + `Q1` 2N7002 (klucz low-side na X6.1).
Nota LM317L (Rev. H) potwierdza: **wyłączenie przez zwarcie ADJ do masy**
— wariant 1 nie potrzebuje Q4 (AO3401).

**Ale:** żaden wariant nie zadziała bez rozwiązania z §1 (pin 3 = +5 V).

| Wariant | Elementy | Zaleta | Wada |
|---|---|---|---|
| 1 | LM317L + R_set | prosty, liniowy | straty, wymaga 2,5 V zapasu |
| 2 | Q2 + R_sense + APC z PD | wykorzystuje monitor PD, kompensuje η 0,5–0,8 | złożony |

**Rekomendacja: 2** — bo nota podaje η rozrzut 0,5–0,8 mW/mA i Ith 12–20 mA.
Przy stałym prądzie moc optyczna waha się **ponad 2×**.

---

## 6. Struktura katalogu po porządkach

```
dokumentacja/
├── STAN_PROJEKTU_2026-12-13.md   <- ten plik (jedyne źródło prawdy)
├── datasheety/                   <- 8 oryginalnych PDF + _archiwum/
├── archiwum/                     <- 11 starszych raportów + noty tekstowe
├── _archiwum_patchy/             <- 12 patchy (nie używać)
├── _materialy_zrodlowe/          <- 5 plików źródłowych
├── 42 pliki .md                  <- dokumentacja robocza
└── 20 plików .py                 <- generatory
```

Usunięte duplikaty katalogów: `DATASHEETY/`, `NOTY_PRODUCENTOW/`,
`dokumentacja/dokumentacja/`.
