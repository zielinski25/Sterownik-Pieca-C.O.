# RESEARCH: sterownik lasera + prąd LED IR — WYNIK

**Data:** 13.12.2026 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o`

**Polecenie użytkownika:** *„Nie wiem, rób research w internecie"* (na oba pytania).

**Metoda:** szukałem w sieci, a potem **sprawdziłem w notach, które mam na dysku**.
Nie przyjmuję liczby z ogłoszenia sprzedawcy — tylko z noty producenta.

---

## CZĘŚĆ 1 — STEROWNIK LASERA

### 1.1 ZNALAZŁEM ROZWIĄZANIE: iC-WK — i to jest **dokładnie nasz przypadek**

**iC-WK, iC-Haus** — scalony sterownik lasera CW z APC (automatyczna regulacja mocy).

| Parametr | Wartość z noty | Nasz laser | Zgadza się? |
|---|---|---|---|
| Zakres prądu | **5 … 90 mA** (Tj −40…80 °C) | 41,7 mA | ✅ |
| Napięcie zasilania | **2,4 … 6 V** | 5 V | ✅ |
| Monitor PD | **10 µA … 2,5 mA** | **100–200 µA** | ✅ w środku zakresu |
| Typy laserów | **N / P / M** | M (LDA = PDK) | ✅ |
| Dokładność pętli APC | **lepsze niż 1 %** | budżet 0,74 % | ⚠️ blisko, ale to nie 4 % TL431 |
| Elementy zewnętrzne | **4** (3 kond. + 1 rezystor) | — | ✅ prosto |
| Soft start | **70 µs** | — | ✅ **to rozwiązuje problem udaru!** |
| Zabezpieczenia | odwrotna polaryzacja, ESD, nadprąd, overtemperature, **spike detection** | — | ✅ |

**Cena:** Laser Components **2011658**, Newark: **5,48 USD / 1 szt**, 100 w magazynie.
Silicon Ark (UK): **4,00 GBP**. iC-Haus US: 2,83 USD (opak. 98).
**W TME tego nie ma.** Trzeba zamawiać z Newark/Farnell albo Laser Components.

### 🔴 1.2 ALE — dwie rzeczy, o których muszę powiedzieć JAWNE

**(a) iC-WK jest WYCOFYWANY z produkcji.**
Cytat z karty iC-Haus:
> *„**Termination of Product** iC-WJx and iC-WKx (ASSPs) — **Not recommended
> for new designs.** Please view iC-NZN, iC-NZP, iC-HT, iC-HTP as migration path"*

**To znaczy:** nie projektuj tego do produkcji seryjnej. Dla jednego egzemplarza —
działa i jest dostępny (130 szt. w UK, 100 w Newark). Ale jeśli projekt ma żyć
latami, trzeba iść w iC-NZN/iC-NZP.

**(b) iC-NZN/NZP to NIE jest zamiennik „1 do 1".**
- `iC-NZN` = **N-type**, obudowa **QFN24 4×4 mm** (nie SO8!) — trudny do ręcznego lutowania
- `iC-NZP` = **P-type**, też QFN24
- Nasz laser to **M-type (wspólna anoda LD + katoda PD)**
- Nota iC-NZN: *„Although this kind of laser diodes are supported by iC-NZN,
  it's strongly recommended to use iC-NZP instead since in this configuration,
  all the pulses at LDK will be coupled directly to pin MD"*

**Wniosek:** dla M-type z iC-NZx trzeba by iść w iC-NZP — a to QFN24 i inna
topologia. **Dla jednej sztuki: iC-WK SO8 jest praktyczniejszy.**

### 1.3 Drugie znalezisko: gotowy MODUŁ na płytce, 6,5 × 20 mm

**iC-Haus `iC-WK iCSY WK1D` / `WK2D`** — ten sam układ, ale **na gotowej płytce**:

| Model | Typ lasera | Prąd | Zasilanie | Rozmiar |
|---|---|---|---|---|
| **iCSY WK1D** | **M, P** | 60 mA (90 mA) | 2,4–5,5 V | **6,5 × 20,0 mm** |
| **iCSY WK2D** | **N** | 60 mA (90 mA) | 2,4–5,5 V | 6,25 × 20,0 mm |

Złącze modułu WK2D (z noty):
```
1  +V   zasilanie +5 V
2  -V   masa
3  LK   katoda lasera
4  PD   fotodioda (anoda)
5  C    wspólny pin lasera  ← NASZ PIN 3!
```

**To jest odpowiedź na problem X6.** Moduł ma **5 wyprowadzeń** i **osobno
wyprowadzony wspólny pin (C)** — dokładnie to, czego brakuje na naszej płytce.
**Nie trzeba projektować sterownika. Podłącza się 5 kabelków.**

⚠️ **Czego nie wiem:** czy WK1D (M/P) ma identyczne wyprowadzenia jak WK2D (N).
Nota WK2D którą znalazłem pokazuje 5 pinów — dla WK1D **trzeba potwierdzić
w nocie modułu.** Nie zgaduję.

### 1.4 Trzecia opcja: chińskie moduły — ODRZUCAM, z uzasadnieniem

Znalazłem np. „400–980 nm Constant Current Laser Driver Board 5–24 V 1 A", 9,99 USD.
**Dlaczego nie:**
- To **ACC** (stały prąd), nie APC — nie wykorzystuje monitor PD, więc dryf
  temperaturowy lasera (η 0,5–0,8 mW/mA!) zostaje nietknięty
- Zakres 0–600 mA lub 0–1000 mA — **41,7 mA leży na samym dole skali**,
  gdzie regulacja jest najgorsza
- **Zero danych producenta** — brak noty, brak schematu, brak zabezpieczeń
- Zasilanie 5–24 V, my mamy 5 V — na granicy

**Wniosek: nie.** Za 4–6 USD więcej dostajesz układ z notą i zabezpieczeniami.

### 1.5 REKOMENDACJA — KONKRETNIE

**Kup `iC-WK iCSY WK1D` (moduł dla M/P-type, 6,5 × 20 mm).**

Dlaczego:
1. **Rozwiązuje problem pin 3** — ma osobne wyprowadzenie wspólnego pinu (C)
2. **APC** — wykorzystuje monitor PD, kompensuje η 0,5–0,8 i starzenie
3. **Soft start 70 µs** — **problem udaru 85 mA / 7× Po max znika sam**
4. **Zabezpieczenia** — nadprąd, overtemperature, odwrotna polaryzacja, spike detection
5. **Tylko 5 kabelków** do X6 — **płytka prawie bez zmian** (X6 z 2 na 5 pinów)
6. Cena ~6–8 USD

**Czego to wymaga od płytki:**
- `X6`: 1×02 → **1×05** (nowy footprint, nowe ścieżki) — **to i tak było konieczne**
- `Q1` 2N7002: **do usunięcia albo obejścia** — bo moduł ma własne wejście EN
  (a dokładniej: włączanie przez podanie zasilania, 1 kHz max)
- `K1`: zostaje w torze powrotu — **interlock zachowany**
- `R15/R16`: zostają jako pull-down/limit na linii sterującej

**Alternatywa, jeśli chcesz „na płytce":** `iC-WK SO8` (5,48 USD) + 4 elementy
zewnętrzne. Ale wtedy **projektujesz własną płytkę sterownika** i musisz
rozwiązać pin 3 sam. Więcej pracy, mniejszy zysk.

---

## CZĘŚĆ 2 — CZY 7,3 mA WYSTARCZY? **TAK. I to jest ważne ustalenie.**

### 2.1 Rachunek — sygnał jest 7× mniejszy, ale wciąż ogromny

**ADS1115, 16 bit, PGA ±0,256 V → LSB = 7,812 µV**

| Przypadek | Fotoprąd | Napięcie na Rf 4,7 kΩ | W LSB |
|---|---|---|---|
| 100 mA (model projektu) | 82,1 µA | **385,9 mV** | 49 391 LSB |
| **7,27 mA (TSHF5410, real)** | **6,0 µA** | **28,2 mV** | **3 610 LSB** |
| **7,73 mA (TSAL6400, real)** | **4,9 µA** | **23,0 mV** | **2 948 LSB** |

**3 610 LSB to nie jest „za mało".** To ~12 bitów efektywnej rozdzielczości.
Do pomiaru wilgotności (kilka % zmian) **wystarcza z ogromnym zapasem.**

### 2.2 Szum — policzony, nie zgadywany

```
Rf = 4,7 kΩ, T = 300 K
Szum Johnsona:           17,6 nV  @ 8 SPS (B ≈ 4 Hz)
Szum strzałowy (6 µA):   13,0 nV
SNR = 28,2 mV / 21,9 nV = 1,29 × 10⁶  (122 dB)
```
**124 dB zapasu.** Szum **nie jest** problemem — ani przy 7,3 mA, ani przy 100 mA.

### 2.3 🔴 PRAWDZIWY problem to **DRYF**, nie poziom sygnału

To muszę powiedzieć wprost, bo **to zmienia odpowiedź**:

```
Vf LED zmienia się z temperaturą ok. −2 mV/K
20 K różnicy → Vf −40 mV → prąd +2,6 %
ALE jasność LED spada z temperaturą ok. −0,3 %/K → −6 % za 20 K
```
Te dwa efekty **częściowo się znoszą**, ale **nie dokładnie**.
**Bez kalibracji zostaje błąd systematyczny rzędu kilku %.**
Przy wilgotności 10–30 % to może być więcej niż cały użyteczny sygnał.

**Co to znaczy praktycznie:**
- **Poziom sygnału: OK.** 7,3 mA wystarczy, ADS1115 to odczyta.
- **Stabilność: nie OK.** Trzeba albo (a) kalibrować przy każdej serii pomiarowej,
  albo (b) dodać **fotodiodę referencyjną** mierzącą jasność LED na bieżąco
  (druga BPW34S patrząca w LED), albo (c) PWM + synchronizacja (lock-in).

**Opcja (b) jest najtańsza i najprostsza** — jedna dioda + jeden rezystor + jeden
kanał ADC. Ale ADS1115 **nie ma wolnego kanału** (`design.py`, wszystkie 4 zajęte).

→ **Wraca pytanie o multiplekser albo drugi ADS1115.** To jest realny koszt.

### 2.4 Dwie rzeczy z literatury, które potwierdzają podejście projektu

1. **970/980 nm to właściwy zakres dla ziarna.** Water absorption
   przy 970 nm penetruje **przez całe ziarno**, a 1450 nm tylko **0,4 mm
   powierzchni**. Dla pomiaru wilgotności ziarna **970 nm jest lepsze**.
   *(źródło: tech-led.com, 970 nm LEDs for moisture sensing)*

2. **Są prace, które używają dokładnie naszego zestawu.**
   Sensor wilgotności gleby (PMC13567911) używa **TSAL6400 (940 nm, 40 mW @ 100 mA)**
   + InGaAs — z błędem 3,4 pkt %. A sensor ziarna (PMC9120668) używa
   **LED 780/910/980/1050 nm** z detektorem krzemowym i **"stabilnym sterowaniem
   mocą optyczną"** (optical power feedback) — czyli **APC dla LED**.
   To jest dokładnie to, o czym piszę w 2.3.

---

## CZĘŚĆ 3 — CO TO ZMIENIA W DECYZJACH

### 3.1 Sterownik lasera — decyzja się **uprościła**

Wcześniej wyglądało: „albo prosty LM317 na płytce, albo skomplikowany
wzmacniacz + MOSFET + TL431 + trzeci LMC6482".

**Teraz:** kupujesz **iCSY WK1D za ~6–8 USD**, podłączasz 5 kabelków,
i masz **APC + soft start + zabezpieczenia**, których żaden z własnych
wariantów nie dawał.

**Płytka:** tylko `X6` 1×02 → 1×05, `Q1` do usunięcia/obejścia. **Koniec.**

To jest **znacznie mniej pracy** niż wariant 2 z v4 (nowy LMC6482,
TL431B, Q4, R_sense, R_feed, dzielnik, kompensacja pętli).

### 3.2 Prąd LED IR — decyzja **też się uprościła, ale inaczej**

**Poziom sygnału nie jest problemem.** Wariant B (4× NMOS + 36 Ω) **nie jest
potrzebny z powodu poziomu** — 7,3 mA daje 3 610 LSB.

**Problemem jest dryf.** Więc:
- **Opcja A (zostawić 7,3 mA) jest OK**, ALE trzeba dodać **fotodiodę
  referencyjną** — inaczej błąd kilku % od temperatury
- **Opcja B (4× NMOS + 36 Ω) daje 10× więcej światła**, ale **ten sam dryf** —
  bo to wciąż źródło prądowe bez sprzężenia. **Nie rozwiązuje problemu.**
- **Opcja D (nowa): PWM + synchronizacja (lock-in)** — LED miga, ADC mierzy
  tylko w takt. Eliminuje światło otoczenia **i** dryf DC. **Bez dodatkowych
  elementów analogowych**, tylko firmware.

**Rekomendacja: A + fotodioda referencyjna + (jeśli firmware pozwoli) PWM.**
Nie B — bo B dokłada 8 elementów i **nie naprawia tego, co naprawdę boli.**

⚠️ **Ale to jest moja rekomendacja, nie decyzja.** Nie znam wymagań
dokładnościowych projektu — `JAK_POPRAWIĆ_BŁĄD_POMIARU.md` mówi o 0,74 pkt.
Jeśli to ma być 0,74 %, to bez fotodiody referencyjnej **się nie da**.

---

## CZĘŚĆ 4 — CZEGO NIE WIEM (i nie udaję, że wiem)

| # | Czego nie wiem | Co trzeba |
|---|---|---|
| 1 | Czy `iCSY WK1D` ma te same piny co `WK2D` (5 pinów, C = wspólny) | **Nota modułu WK1D** — nie znalazłem PDF-a. Trzeba pobrać z iC-Haus |
| 2 | Czy iC-WK obsłuży **nasz konkretny** M-type (LDA = PDK) | Nota mówi „M-type supported", ale trzeba sprawdzić rysunek Fig. 3 z Application Notes |
| 3 | Czy 41,7 mA leży w „kontrolowanym" zakresie przy 5 V | Nota: 5–90 mA, ale dla Vop 1,8–2,3 V + VCC 5 V zapas jest 2,7–3,2 V. **Powinno być OK** |
| 4 | Czy TME sprowadzi iC-WK na zamówienie | Sprawdzić w TME. Ja mam tylko Newark/Farnell/Laser Components |
| 5 | Czy fotodioda referencyjna zmieści się mechanicznie | To pytanie do projektu obudowy, nie do elektroniki |

---

## CZĘŚĆ 5 — ŹRÓDŁA

| Źródło | Co z tego wzięte |
|---|---|
| iC-WK datasheet Rev D2 (lc-oe.com PDF) | 5–90 mA, 2,4–6 V, 10 µA–2,5 mA, soft start 70 µs, APC <1 %, piny |
| iC-WK/L Application Notes | Fig. 1–3: konfiguracje N/P/M; RM = V(MDA)/I(MD) |
| iC-Haus US shop, karta iC-WK SO8 | 2,83 USD/szt (opak. 98), **termination notice** |
| Newark, Laser Components 2011658 | 5,48 USD/1, 100 szt. w magazynie, SOIC-8 |
| Silicon Ark (UK) | 4,00 GBP, 130 szt., „NOS z oryginalnych tub" |
| Farnell, iC-WK BMST WK2D package spec | moduł 20 × 6,25 mm, 5 pinów: +V, −V, LK, PD, C |
| Roithner Laser, tabela modułów iC-WK | WK1D = M/P, WK2D = N, 6,5×20 mm, 60 mA (90 mA) |
| iC-NZN / iC-NZP datasheets | QFN24, 300 mA, N-type vs P-type, ostrzeżenie o M-type |
| ADS1115 (SBAS444E) | 16 bit, LSB z PGA |
| `Osram_BPW34S_Ver1.1` — wykres Srel (render 700 dpi) | 940 nm ≈ 88 %; 980 nm ≈ 72 %; 1050 nm ≈ 33 % |
| tech-led.com, 970 nm LEDs | 970 nm penetruje przez ziarno, 1450 nm tylko 0,4 mm |
| PMC13567911 (soil moisture) | używa TSAL6400 — ten sam typ co nasz |
| PMC9120668 (wheat grain) | LED 780/910/980/1050 nm + **optical power feedback** |
