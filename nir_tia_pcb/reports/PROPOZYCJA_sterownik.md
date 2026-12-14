# Sterownik lasera — propozycja przed rysowaniem płytki

Data: 2026-12-10 (treść), stan wiedzy po 2. audycie: 14.12.2026.
Schematy: `reports/STEROWNIK_LASERA_propozycja.pdf` (10 stron, z warstwą tekstową).
Zasada: **żadna liczba bez źródła** — zestawienie w sekcji 9, dostępność w sekcji 10.

## 0. Poprawki po recenzjach (moje błędy)

### 0.1 Przypadek 3a był niemożliwy na tej płytce
Netlista (`design.py`, `1f6c2a1`): `LASER_EN` = X1.25 + R15.1, `LASER_G` = R15.2 + Q1.1 + R16.1,
`LASER_DRV` = Q1.3 + X6.1 — **nie ma sieci X1.25 → X6.1**. Poprawnie: `X1.25 → R15 100 Ω → X6.1`
+ `R16 100 kΩ` do GND, Q1 usunięty = nowa netlista, nie zwora.

### 0.2 Wariant 2 używał U4, którego nie ma w BOM
U1/U2 = LMC6482AIN (4 kanały TIA zajęte), U3 = ADS1115, `grep '"U4"'` = 0 → **trzeci układ**.

### 0.3 Warianty 1 i 2 nie miały wejścia włączającego
Po podaniu 5 V laser dostawał 41,7 mA bez komendy. Poprawka — sekcja 4.

### 0.4 Błędny pinout monitora PD
Karta TME: „Common electrode: LDA = PDK” → **anoda lasera = katoda fotodiody** (3-końcówkowe
TO-18). Katoda PD siedzi na +5 V, nie na GND (dawniej pisałem odwrotnie).

### 0.5 K1 narysowany w zasilaniu — a jest w POWROCIE (poprawione 14.12)
`design.py:152`: `"LASER_RET": ["X6.2", "K1.1"]` (COM), `"GND": [..., "K1.3", ...]` (NO).
Na rysunkach str. 3 i 4 było „+5 V (po styku K1)” — **sprzeczne z netlistą**. Teraz:
„+5 V (VCC5 → Q4; K1 siedzi w POWROCIE, nie tutaj)”. Interlock zostaje w powrocie.

## 1. Korekta wcześniejszego błędu: „goła dioda”

LCU982561A to dioda TO-18 z **wbudowaną fotodiodą monitorującą**; bez ograniczenia prądu
przekracza próg 12–20 mA i ulega zniszczeniu. To samo jest w repo: `JAK_POPRAWIĆ_BŁĄD_POMIARU.md:166`,
`PROWENIENCJA_LICZB.md` (0,10 mA @ 25 mW), `PLAN_BUDOWY.md:295` („386 mW na LM317” ≈ 12 V).

## 2. Rachunek

`41,7 mA × 30 Ω = 1,251 V` → 30 Ω to rezystor **nastawy**, nie ogranicznik.
Jako ogranicznik: (5 − 2)/30 = 100 mA > Iop max 55 mA.

## 3. Stan faktyczny płytki af67f82

`X1.25 (GPIO19) → R15 100 Ω → bramka Q1 → X6.1`, R16 100 kΩ pull-down; interlock
`X6.2 → K1.1 (COM) → K1.3 (NO) → GND`; brak elementu ustalającego prąd lasera; X6 = 2 piny.

## 4. Wejście włączające (klucz): Q3 wysterowuje Q4

1. **Vgs Q3 w torze odniesienia (v3)**: źródło 1,2475 V, bramka 3,3 V → Vgs = 2,05 V; Nexperia
   podaje Rds(on) tylko dla 4,5 V i 10 V przy Vgs(th) 1,0–2,5 V → obszar podprogowy. Wycofane.
2. **Q3 low-side na katodzie TL431 (Twoja poprawka)**: przy wyłączonym TL431 dzielnik nie ma
   masy → węzeł nie schodzi do 0 V. Przy R_feed 680 Ω: `I = 5 V/2,68 kΩ = 1,87 mA → węzeł
   1,26 V → 42,0 mA` (przy 1 kΩ: 1,667 V → 55,6 mA, powyżej Iop max). Odpada.

**Rozwiązanie:** Q3 przy masie (Vgs 3,3 V), kluczem jest **Q4 = AO3401A** na zasilaniu
sieci odniesienia:

```
GPIO19 (X1.25) → R15 100 Ω → bramka Q3 (2N7002)
R16 100 kΩ  bramka Q3 – GND
Q3: źródło → GND, dren → bramka Q4
Q4: źródło → +5 V, bramka → 100 kΩ → +5 V, dren → R_feed 680 Ω → sieć odniesienia
```

| GPIO19 | Q3 | Q4 / sieć odniesienia | Laser |
|---|---|---|---|
| HIGH (komenda) | otwarty | Q4 otwarty → 1,2475 V | świeci 41,7 mA |
| LOW | zamknięty | Q4 zamknięty → 0 V | wyłączony |
| Z (reset, rozruch) | zamknięty (R16) | Q4 zamknięty → 0 V | wyłączony |

**Q4 — uczciwie o gradacji:** 60 mΩ max obowiązuje **w 25 °C** przy Vgs = −4,5 V; w 125 °C ten sam
parametr to **85 mΩ max** (AOSMD Rev.6.1, tabela str. 2). Liczę 85 mΩ jako granicę górną →
spadek 85 mΩ × 41,7 mA = **3,5 mV**, moc 0,15 mW. Zamawiać **AO3401A** — wersja bez „A” ma 0 szt.

**R_feed = 680 Ω, nie 1 kΩ.** Imin TL431 = 0,4 typ. / **1 mA max** (TI SLVS543S). R_feed 1 kΩ
daje Ika = 2,50 − 1,25 = 1,26 mA → zapas tylko +26 % (rozrzut R ±1 %, Vf Q4, temperatura →
schodzimy pod 1 mA i TL431 przestaje regulować). Przy 680 Ω: I_feed 3,68 mA − I_div 1,25 mA =
**Ika 2,44 mA → zapas +144 %**. Straty — obie liczby są prawdziwe: w samym rezystorze oddaje się
(3,684 mA)² × 680 Ω = **9,23 mW**, TL431 2,495 V × 2,436 mA = **6,08 mW**, dzielnik 2,495 V × 1,2475 mA =
**3,11 mW**; suma **18,42 mW** = 5 V × 3,684 mA (kontrola od strony szyny). Prądy nie są równe, więc
podział na dwie równe połowy był błędny. **Nie wolno zwiększać dzielnika 1 kΩ/1 kΩ**: przy 10k/10k Ika
spada do 0,25 mA i TL431 przestaje regulować.

## 5. Udar przy zamykaniu klapki — 85–100 mA (1,55–1,83 × Iop max)

Mechanizm: przy otwartej klapce pętla bez sprzężenia → U4 nasycony → Q2 całkowicie otwarty;
po zwarciu K1 pełne 5 V idzie przez Q2 + R_sense, zanim pętla zareaguje.

W pętli: Rds Q2 5,3 Ω max (Nexperia Rev.06 @ Vgs 4,5 V) + R_sense 30 Ω = **35,3 Ω**.
**Nota nie podaje Vf MIN** (w wierszu „Min” jest kreska) — dlatego to zakres, nie jedna liczba:

| Założenie | Prąd udaru | Do Iop max (55 mA) |
|---|---|---|
| Vf = 2,0 V (nota, gwarantowane MAX) | 85,0 mA | **1,55 ×** |
| Vf ≈ 1,55 V (krzywa, typowa) | 97,7 mA | 1,78 × |
| Vf ≈ 1,45 V (krzywa, typowa) | 100,6 mA | 1,83 × |

Kierunek: **Vf max daje najniższy prąd — 85 mA to dolna granica.** Do dokumentu wchodzi zakres
**85–100 mA = 1,55–1,83 × Iop max**. Zastrzeżenie: Vf rośnie z prądem, więc przy 100 mA jest wyższy
niż 1,45 V; nawet przy 2,2 V dostajemy 79 mA — zakres jest więc zachowawczy (górne oszacowanie).

**55 mA to Iop max przy Po = 25 mW, nie absolute maximum** — w Absolute Maximum Ratings nota nie ma
prądu (tylko Po 25 mW, Vr 2 V, temperatury). Uszkodzenie wynika z Po > 25 mW → COD, nie z samego prądu.

Porównanie mocy: 170 mW (85 mA × 2,0 V) to moc **elektryczna**, a Po max = 25 mW to **optyczna** —
nie dzielę ich („6,8 × Po max" wycofane). Emisja z **η z noty, str. 2: 0,5 min / 0,8 typ mW/mA**
(Slope Efficiency, Po = 6,25–18,75 mW) i modelu Po = (I − Ith) × η:
85 mA → (85−20)×0,5 = 32,5 mW (1,30×) … (85−12)×0,8 = 58,4 mW (2,34×);
101 mA → 40,5 mW (1,62×) … 71,2 mW (2,85×). **Zakres 1,3–2,8 × Po max**, nie punkt — powyżej
25 mW to ekstrapolacja modelu, ryzyko COD. Limitu mocy elektrycznej TO-18 nota nie podaje.

**Poprawka bez nowych elementów:** EN dopiero po potwierdzeniu zamknięcia K1 — firmware czyta
LID_SW (X1.23), czeka ≥ 15 ms (K1 Operation 10 ms max), potem GPIO19 = HIGH.
**Wariant 1 udaru nie ma** (LM317 od razu ogranicza do 41,7 mA) — ale został odrzucony z innego powodu.

## 6. Wariant 1 — LM317 jako źródło prądowe **ODRZUCONY (decyzja 14.12)**

`+5 V (VCC5 → Q4) → Q4 → IN LM317; OUT → R_set 30 Ω → ADJ; ADJ → anoda lasera; katoda → GND`

| Wielkość | Wartość | Uwaga |
|---|---|---|
| Prąd | 41,7 mA | 1,25 V / 30 Ω |
| Moc w R_set | 52 mW | 2 × 15 Ω 0805 0,25 W |
| Napięcie na laserze | **1,49 V (typ.)** | krzywa Vf(I), nota str. 3 przy 41,7 mA; ekstrapolacja 1,8–2,3 V **wycofana** |
| Zapas do 5 V | **2,26 V** | wymagane V_I − V_O MIN 2,5 V → **brakuje 0,24 V** (TI LM317L Rev.G) |
| Napięcie na OUT | 2,74 V | = ADJ 1,49 V + 1,25 V; **ADJ to napięcie na laserze**, nie OUT |
| Moc w LM317 | **94 mW** | 2,26 V × 41,7 mA; bez radiatora |

Dioda 1N4148 **antyrownolegle** (anoda do katody LD, katoda do wspólnego pinu).

## 7. Wariant 2 — wzmacniacz + MOSFET (rekomendacja)

`+5 V → laser → Q2 (2N7002) → R_sense 30 Ω → GND`; U4A porównuje spadek na R_sense z 1,2475 V
(TL431B 2,495 V + dzielnik 1 kΩ/1 kΩ) i steruje bramką Q2 przez 100 Ω; sieć zasilana przez Q4,
R_feed 680 Ω.

| Wielkość | Wartość | Skąd |
|---|---|---|
| Prąd lasera | 41,7 mA | 1,25 V / 30 Ω (1,251 V) |
| Spadek na R_sense | 1,251 V | 41,7 mA × 30 Ω; różnica do 1,2475 V = 3,5 mV |
| Ika TL431 | 2,44 mA | R_feed 680 Ω; Imin 1 mA max → +144 % |
| Węzeł odniesienia | 1,2475 V | 2,495 V × 1 kΩ/(1 kΩ+1 kΩ) |
| **Vds Q2 przy 41,7 mA** | **2,26 V** | Kirchhoff: 5 − Vf 1,49 − 1,2475 — pętla wytraca nadmiar na Q2 |
| Spadek na Q4 | ≤ 3,5 mV | 85 mΩ max (125 °C) × 41,7 mA |
| Moc w Q2 | 94 mW | 2,26 V × 41,7 mA — SOT-23 (~350 mW) OK |

**TL431B jawnie w BOM: TL431BIDBZR (SOT-23, ±0,5 %).** TI SLVS543S, Device Comparison Table:
B = 0,5 %, A = 1 %, blank = 2 %. Przeliczenie na prąd (budżet 0,74 %):

| Wersja | Tolerancja | Prąd lasera | Ocena |
|---|---|---|---|
| B | ±0,5 % | 41,38…41,79 mA | ✅ ±0,50 % — mieści się |
| A | ±1 % | 41,17…42,00 mA | ⚠️ ±1,00 % — przekracza budżet |
| blank | ±2 % | 40,75…42,41 mA | ❌ ±2,00 % — 2,7 × budżet |

**Trzeci układ LMC6482 — jawnie.** LMC6482 jest podwójny: U1 + U2 = 2 układy × 2 kanały = 4 kanały
TIA, wszystkie zajęte. Żeby mieć U4A (pętla) i U4B (bufor PD), potrzebny jest **TRZECI układ**:
+1 × LMC6482AIN/NOPB (≈ 17 zł, TME), +1 footprint SO-8/DIP-8 (~30 mm²), + ścieżki zasilania,
„+”, „−”, wyjścia i sprzężenia.

### Monitor PD

`+5 V (wspólny pin 3: anoda LD = katoda PD) → PD → anoda PD (pin 1) → 10 kΩ → GND`, węzeł 1,0 V
→ **TP1 bezpośrednio** (decyzja 14.12 — bez bufora U4B). Zaporowo 4,0 V.
Wyprowadzenia: **1 = anoda PD, 2 = katoda LD, 3 = wspólny** (nota str. 1, odczyt symboli przy
1800 dpi + karta TME „LDA = PDK”). **Vr 2 V z noty dotyczy lasera, nie fotodiody** (Thorlabs
L980P010, ta sama budowa: LD 2 V / PD 30 V). W wariancie 1 wspólny pin byłby na ADJ (= napięcie
na laserze ≈ 1,49 V, nie na OUT) → zaporowo 0,5–1,0 V. Kontrola: omomierz, 0 Ω w jedną stronę.

### Monitor PD a ADC

AIN1 = U3.7, AIN2 = U3.8, AIN3 = U3.9, AIN4 = U3.10 — 4/4 zajęte. Opcje: TP1 + multimetr,
rezygnacja z kanału TIA, MUX przed ADS1115, osobny ADC.

### Złącze X6 (wariant 2)

| Pin | Nazwa | Co to jest |
|---|---|---|
| 1 | LASER_AN | anoda LD = katoda PD (wspólny pin, +5 V przez Q4) |
| 2 | LASER_K | katoda LD → dren Q2 (**powrót przez K1 do GND**) |
| 3 | PD_AN | anoda PD → 10 kΩ → GND, węzeł 1,0 V → TP1 |
| 4 | GND | masa pomiarowa PD |

## 8. Wariant 3 — gotowy moduł zewnętrzny

| Przypadek | Stan na płytce | Skutek |
|---|---|---|
| 3a. EN aktywne WYSOKIM | nie da się usunięciem Q1 | trzeba przełożyć sieć (0.1) |
| 3b. EN aktywne NISKIM | Q1 zostaje, jak jest | poprawnie |
| 3c. nie wiadomo | zwora 3-pad „prosto / przez Q1” | jedna płytka obsłuży oba |

## 9. Źródło każdej liczby

| Liczba | Wartość | Źródło |
|---|---|---|
| Ith / Iop | 12/20 mA; 44 typ. / 55 max | nota LCU982561A Ver.02 |
| Vop | 1,5–2,0 V @ 10 mW | nota LCU982561A Ver.02 |
| Vop przy 41,7 mA | **1,49 V (typ.)** | krzywa Vf(I), nota str. 3 — ekstrapolacja 1,8–2,3 V wycofana |
| Po max | 25 mW (**optyczna**) | nota LCU982561A Ver.02 — nie porównywać z mocą elektryczną |
| Sprawność (slope) η | **0,5 min / 0,8 typ mW/mA** | nota LCU982561A Ver.02, **str. 2** — Slope Efficiency (Po = 6,25–18,75 mW), maksimum nie podane |
| Po przy udarze | 32,5–71,2 mW = **1,3–2,8 × Po max** | (I − Ith) × η; Ith 12/20 mA, η 0,5/0,8 mW/mA — nota str. 2 |
| Monitor PD | 0,10 mA @ 25 mW | nota LCU982561A Ver.02 |
| Pinout PD | wspólny pin: LDA = PDK | karta TME (dystrybutor) — omomierz |
| TL431 gradacja | B 0,5 % / A 1 % / blank 2 % | TI SLVS543S, Device Comparison Table |
| TL431 Imin | 0,4 typ. / 1 max mA | TI SLVS543S |
| TL431 Vref | 2,495 V | TI SLVS543S |
| 2N7002 Rds(on) | 3,8 typ. / 5,3 max @ 4,5 V | Nexperia Rev.06 (2,8/5,0 @ 10 V) |
| 2N7002 Rds(on) | 3,2 typ. / 7,5 max @ 5 V | Diodes DS11303 Rev.40 (13,5 @ 125 °C) |
| 2N7002 Vgs(th) | 1,0–2,5 V | Nexperia Rev.06 |
| AO3401A Rds(on) | 60 mΩ max @ −4,5 V (25 °C); **85 mΩ max @ 125 °C**; 50 mΩ @ −10 V | AOSMD Rev.6.1, tab. 2 |
| LMC6482 GBW | 1,5 typ. / 1,0 MHz MIN | TI — stabilność liczyć na 1,0 MHz |
| LMC6482 Vos | 0,75 mV max (grade A) | TI — /30 Ω = 0,06 %, nieistotne |
| LM317L | V_I − V_O MIN 2,5 V; dropout 2,0 V typ. | TI Rev.G, Recommended Operating |
| K1 SRD-05VDC | 10 / 5 ms; przyciąganie 75 % (3,75 V) | Songle |

**Wycofane po audytach:** Rds 1,6 Ω (nie istnieje; przy 5,3 Ω udar 87,6 mA, przy 13,5 Ω 71,1 mA);
upływ Q3 1 µA × 100 kΩ (Idss dotyczy Vds 48 V); „LM317 na granicy dropoutu” (2,5 V to warunek
pracy — jesteśmy poza nim); „wykres Vref vs IKA str. 15” (nie istnieje); **„6,8 × Po max”** (moc elektryczna dzielona przez optyczną); **„η = 0,50–0,57 mW/mA”** (moje Po/I — inna wielkość niż dP/dI; nota podaje η = 0,5 min / 0,8 typ, str. 2); „106 mA / 1,93 ×” i Vf 1,26 V (liczba użytkownika, bez źródła — nigdy nie było w tym dokumencie).

**Bez źródła:** Vop @ 25 mW (ekstrapolacja) i pinout PD (dane dystrybutora).

## 10. Dostępność — TME, 14.12.2026 (dane użytkownika)

| Element | Symbol | Cena netto | Stan |
|---|---|---|---|
| TL431 ±0,5 % | TL431BIDBZR | 1,36 zł | 733 szt. |
| LMC6482 (3. układ) | LMC6482AIN/NOPB | ≈ 17 zł | 259 szt. |
| P-MOSFET Q4 | **AO3401A** | 1,32 zł | 71 886 szt. |
| N-MOSFET Q2/Q3 | 2N7002 (onsemi) | 0,93 zł | 750 szt. |

AO3401 **bez „A”**: 0 szt., minimum 3000 — zamawiać AO3401A. Sterownik iC-WK: w TME brak, w Polsce
Semicon Warszawa (iC-WKM M-type, 23,60 zł) i RS (IC-WKL SO8, 16,67 zł); iC-WK jest wycofywany
(EOL) → to niezależny argument za wariantem 2. Pinout WKM inny niż WK (1 CI, 2 GND, 3 AGND,
4 MDK, 5 MDA, 6 VCCA, 7 VCC, 8 LDA) i **brak LDK** — bez noty WKM nie rekomenduję.

## 11. Decyzja z 14.12.2026

| Pytanie | Odpowiedź | Skutek |
|---|---|---|
| Sterownik | **na płytce** | moduły odpadają (brak not producenta) |
| Wariant | **2** (LMC6482 + MOSFET + TL431B) | wariant 1 odrzucony (poza warunkami pracy LM317) |
| Zasilanie lasera | **5 V z płytki** | bez nowego wejścia; nadmiar odkłada Q2 (Vds 2,26 V, 94 mW) |
| Monitor PD | **TP1, nie ADC** | 4/4 kanały ADS1115 zostają dla TIA |
| X6 | **4 piny** | LASER_AN, LASER_K, PD_AN, GND |

Konfiguracja: R_sense 30 Ω, 1,2475 V z TL431BIDBZR + 1 kΩ/1 kΩ, R_feed 680 Ω (Ika 2,44 mA),
Q2 2N7002 (bramka 100 Ω), Q3 2N7002 w miejscu Q1, Q4 AO3401A, **trzeci LMC6482** (U4A pętla,
U4B nieużywany → wejścia do GND), PD → TP1 bez bufora, interlock K1 w powrocie,
warunek EN ≥ 15 ms po zamknięciu K1.

Przed Gerberami: (1) pomiar Vop przy 41,7 mA, (2) pinout omomierzem, (3) strata R_feed —
zamknięta: R_feed 9,23 mW + TL431 6,08 mW + dzielnik 3,11 mW = 18,42 mW z szyny (4) **Twoje „tak”**.

BOM płytki af67f82 bez zmian i bez zmian w liczbie pozycji: `design.py` ma
**COMPONENTS = 54, PLACEMENT = 54, NETS = 38, NC_PINS = 15**; rozkład 16 R + 9 C + 9 X + 5 D +
4 S + 3 U + 6 R_LED/R_LID/R_OK/R_BLOKADA + K1 + Q1 = 54. Jeśli gdzieś podałem 52 „do zamówienia”,
to 54 − 2 DNP (X7, R_LED4) — liczba elementów, nie pozycji.

## 12. Audyt v11–v12 — zwarcie Q2, prąd przejściowy, temperatura

**Trzy rzeczy naraz, każda inna.** Punkt pracy: 41,58 mA = 1,2475 V / 30 Ω, Po = (41,58 − 12) × 0,8 =
23,7 mW = 0,95 × 25 mW (η 0,8 typ, Ith 12 typ — nota str. 2). Przepięcie przy zamknięciu K1:
99,4 mA = (5 − 1,49)/35,3 Ω, ale trwa µs (U4A wychodzi z nasycenia i z ograniczenia prądowego wyjścia
~20–30 mA, a na 100 Ω potrzeba 50 mA), więc termicznie nieistotne. **Przypadkiem obliczeniowym jest
JEDNA awaria: zwarcie Q2 → 109,7 mA** (samouzgadnianie: I = (5 − Vf)/30, Vf = 1,491 + 0,0033 ×
(I − 44 mA) → I = 109,7 mA, Vf = 1,708 V). Zwarcie lasera przy sprawnej pętli daje nadal 41,58 mA,
bo 5 V > 1,2475 V — moje wcześniejsze 141,6 mA wymagało dwóch awarii naraz.

| Element | Obciążenie w awarii | Limit | Werdykt |
|---|---|---|---|
| R_sense 2 × 15 Ω 0805 | 181 mW na szt. (361 mW razem) | 125 mW | 145 % — przerwany |
| R_sense 2 × 15 Ω 1206 | 181 mW na szt. | 250 mW | 72 % — wystarcza |
| R_sense 2 × 15 Ω 2512 | 181 mW na szt. | 500 mW | 36 % — **zapas (wybrane)** |
| ID Q2 — Nexperia | 109,7 mA | 300 mA | OK |
| ID Q2 — onsemi | 109,7 mA | 115 mA | 95 % — bez zapasu |
| Po lasera w tej awarii | 78 mW = 3,1 × 25 mW | 25 mW | COD — ginie laser |

**Monitor PD nie jest w pętli** — w pętli jest R_sense. Tabela wariantów mówi „można domknąć pętlę na
PD", nie że jest domknięta. Koszt: przy 85 °C (Ith 17,2 mA, η 0,778 — odczyt użytkownika z wykresów noty
str. 4) Po = (41,58 − 17,2) × 0,778 = 18,9 mW, czyli −20 % wobec 23,7 mW; pętla prądowa tego nie koryguje.

**Gdzie K1 i co zasila U4:** K1 w POWROCIE — `X6.2 → K1.1 (COM) → K1.3 (NO) → dren Q2 → R_sense → GND`
(`design.py:152`), U4 zasilany z VCC5 bezwarunkowo (`design.py:111`). Dlatego przy otwartym K1 pętla jest
nasycona, a po zamknięciu styków prąd skacze do 99,4 mA i w µs wraca do 41,58 mA. Kondensator na bramce
Q2 tego nie skraca — spowalnia pętlę, więc go nie dodaję.

**Poprawki w tym wydaniu:** str. 3 „dropout 0,3–0,5 V" → Vds 2,26 V / 94 mW; str. 4 wiersz „≤ 0,221 V"
→ 2,26 V (0,221 V tylko przy pełnym otwarciu, czyli w awarii); str. 5 udar oznaczony jako µs–ms;
str. 8 pełny łańcuch powrotu i zasilanie U4; str. 10 koszyk (2N7002 Nexperia, R_sense 2512).

**Do decyzji:** R_sense 2512 i 2N7002 Nexperia w BOM? Nadzór PD — komparator, ręczny TP1, czy pętla na PD?

## 13. Nadzór monitora PD i weryfikacja generatora (v9)

**H — nadzór PD bez nowego elementu.** W pętli jest R_sense, a monitor PD jest tylko pomiarowy
(`+5 V → PD (pin 3 = wspólna anoda) → pin 1 → 10 kΩ → TP1`, 0,10 mA @ 25 mW z noty str. 2 → 1,0 V).
Wolny pin X1, który jest **ADC1**: `X1.13 = VN` (`design.py`, komentarz przy NC_PINS: „pad 1 = VIN,
pad 13 = VN"), a VN w klasycznym ESP32 to **GPIO39 = ADC1_CH3**, wejście tylko-wejściowe.
Ścieżka: `TP1 → X1.13`, firmware: napięcie < progu (np. 0,5 V) przez > 50 ms → `GPIO19 = LOW`.
Koszt: **0 elementów, 1 ścieżka** w tej samej rewizji płytki, w której i tak dochodzi sterownik.
Zastrzeżenie: ADC1 (GPIO32–39), nie ADC2 — ADC2 koliduje z WiFi; GPIO39 nie ma pull-upu, ale dla ADC
to nie problem. Numer pinu na sitodruku potwierdzić na module przed uruchomieniem.

**D — generator jest w gicie, a `cd6d0463…` to commit `610bff1`.** Dowody i komendy z kodami
wyjścia: `reports/WERYFIKACJA_GENERATORA.md`. W skrócie: `git ls-files nir_tia_pcb | wc -l` = 134,
`git status --porcelain` = 0 linii, a md5 generatora w każdym commicie pokazuje, że plik
o md5 `cd6d0463…` to wersja **v4** (bundle v18). Zdanie „Q3 szeregowo w torze odniesienia" dodał
`610bff1`, a **usunął `13e83f0`** (`git log -S`), więc w `HEAD` go nie ma (`git grep` → exit 1).

**TP1 nie jest wyjściem U4B.** Od decyzji z 14.12 bufor PD jest wycofany: `U4B` nieużywany
(wejścia do GND), a TP1 to punkt testowy za rezystorem 10 kΩ. Źródło sygnału ma ~10 kΩ impedancji —
dla ADC w ESP32 dopuszczalne, ale to argument za kondensatorem 100 nF przy pinie, jeśli pomiar
będzie zaszumiony.

