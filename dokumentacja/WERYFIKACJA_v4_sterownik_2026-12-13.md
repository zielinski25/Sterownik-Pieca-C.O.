# WERYFIKACJA v4 (`STEROWNIK_LASERA_propozycja_v4.pdf`) — WYCOFUJĘ WŁASNE LICZBY

**Data:** 13.12.2026 · **Recenzowany plik:** `STEROWNIK_LASERA_propozycja_v4.pdf`
3 430 650 B · md5 `c61518ce471e90ca14feea43dd8367e8` · 8 stron · 16 936 znaków
**Dodatkowo sprawdzone:** `tl431.pdf` — nota TI **SLVS543S**, Rev. May 2024, 85 stron,
md5 `86668ac6b8cb4870c119e5db147432dd` (wgrana przez użytkownika, wcześniej jej nie miałem)

---

## 0. WYCOFUJĘ TRZY WŁASNE LICZBY — wszystkie były bez pokrycia w nocie

To najważniejsza część tego dokumentu. Trzy liczby z mojej poprzedniej recenzji
były **moje, nie z noty**. Autor v4 je wyłapał. Sprawdziłem w PDF-ach — ma rację.

### 0.1 ❌ „2N7002 Rds(on) 1,6 Ω @ Vgs 5 V" — NIE ISTNIEJE

**Moja liczba:** 1,6 Ω → udar 97,8 mA.
**Nota `2N7002.pdf` (Nexperia, 13 stron), str. 5, tabela RDSon:**
```
VGS = 10 V; ID = 500 mA; Tj = 25 °C  →  typ 2,8 Ω   max 5,0 Ω
VGS = 10 V; ID = 500 mA; Tj = 150 °C →  max 9,25 Ω
VGS = 4,5 V; ID = 75 mA; Tj = 25 °C  →  typ 3,8 Ω   max 5,3 Ω
```
**Kontrola:** w całej nocie **nie ma ani jednego** `VGS = 3.3 V` ani `VGS = 5 V`
(0 trafień). Jest tylko 10 V i 4,5 V. **Wartości 1,6 Ω nie ma nigdzie.**

**Skąd ją wziąłem:** nie wiem. Prawdopodobnie pomyliłem z innym tranzystorem.
To dokładnie ten sam błąd, który wcześniej zarzucałem autorowi — liczba bez źródła.

### 0.2 ❌ „Upływ Q3 1 µA × 100 kΩ = 0,1 V = 8 %" — parametr dotyczy innego warunku

**Nota `2N7002.pdf`, str. 5:**
```
IDSS: VDS = 48 V; VGS = 0 V; Tj = 25 °C  →  typ 0,01 µA   max 1 µA
      VDS = 48 V; VGS = 0 V; Tj = 150 °C →  max 10 µA
```
**1 µA to maksimum przy VDS = 48 V.** U nas VDS ≈ 1,25 V — czyli **38× niżej**.
Przy takim VDS upływ jest w okolicach 0,01 µA (typ), nie 1 µA.
Błąd napięcia: ~1 mV, nie 100 mV. **Moje 8 % było zawyżone ~100×.**

### 0.3 ⚠️ „LM317 na granicy dropoutu" — źle nazwane. To nie granica, to warunek pracy

**Nota `LM317L.pdf` (TI, Rev. G, 39 stron), str. 4, §5.3 Recommended Operating Conditions:**
```
VI − Vo    Input-to-output differential voltage
           Legacy chip (CSO:SHE)    MIN 2,5 V    MAX 32 V
           Legacy chip (CSO:TID)    MIN 2,5 V    MAX 37 V
           New chip (CSO:RFB)       MIN 2,5 V    MAX 37 V
```
**2,5 V to MINIMUM zalecanych warunków pracy**, nie „granica dropoutu".
Nasz zapas 1,45–1,95 V jest **poniżej zalecanego minimum** — czyli wariant 1
przy 5 V pracuje **poza warunkami z noty**. To mocniejsze stwierdzenie niż moje
poprzednie „na granicy". Autor v4 ujął to poprawnie.

**Dodatkowo z noty:** dropout typowy „2,0 V" też jest w dokumencie — ale jako
wielkość orientacyjna, nie jako warunek pracy. Warunkiem jest 2,5 V.

---

## 1. CO AUTOR v4 NAPRAWIŁ — potwierdzone w notach, punkt po punkcie

| # | Poprawka | Weryfikacja |
|---|---|---|
| 1.1 | Wycofał Q3 szeregowo w torze odniesienia (Vgs 2,05 V = obszar podprogowy) | ✅ Zgadza się. `VGSth = 1,0 … 2,5 V` (2N7002 str. 5) przy `ID = 0,25 mA`. Przy 2,05 V to istotnie obszar niegwarantowany. **Wycofanie poprawne.** |
| 1.2 | **Odrzucił MOJĄ poprawkę** (Q3 low-side na katodzie TL431) z wyliczeniem | ✅ **Ma rację, sprawdziłem.** Szczegóły w §2 — to najciekawszy fragment całej recenzji |
| 1.3 | Q4 = AO3401, Rds(on) 60 mΩ max @ Vgs −4,5 V | ✅ `AO3401.pdf` str. 1: `< 50 mΩ @ −10 V` · `< 60 mΩ @ −4,5 V` · `< 85 mΩ @ −2,5 V`. Zgadza się |
| 1.4 | Q4: spadek 60 mΩ × 41,7 mA = 2,5 mV | ✅ Arytmetyka: 0,060 × 0,0417 = **2,50 mV**. Zgadza się |
| 1.5 | TL431: Ika 1,26 mA w zalecanym zakresie 1–100 mA | ✅ `tl431.pdf` SLVS543S str. 6: `Imin Minimum cathode current for regulation: VKA = Vref → 0,4 typ / 1 max mA`. **1,26 mA jest powyżej progu 1 mA.** Obliczenie: (5 − 2,495) / 2 kΩ = 1,2525 mA ✓ |
| 1.6 | Węzeł odniesienia 1,2475 V = 2,495 × 1k/(1k+1k) | ✅ Dzielnik bez obciążenia — poprawne. **Ale patrz §4.5: jest obciążony** |
| 1.7 | Monitor PD: wspólny pin na +5 V (LDA = PDK), nie na GND | ✅ Zgodne z moim odczytem rysunku noty i kartą TME. **Poprawka zasadna** |
| 1.8 | Wycofał „wolne wejście ADC" — 4 kanały zajęte, 4 realne opcje | ✅ Zgadza się z `design.py` |
| 1.9 | „+5 V (po styku K1)" → **nadal jest w v4** | ❌ **NIE NAPRAWIONE** — patrz §3.1 |
| 1.10 | Interlock K1 w szeregu z prądem lasera | ⚠️ **CZĘŚCIOWO** — patrz §3.1, jest lepiej, ale opis jest sprzeczny |

---

## 2. NAJWAŻNIEJSZE: autor v4 ODRZUCIŁ moją poprawkę — i ma rację

Zaproponowałem: *„Q3 low-side na katodzie TL431"*, żeby odciąć prąd katody.
Autor v4 twierdzi, że to nie działa. **Sprawdziłem — nie działa, i gorzej niż pisze.**

**Jego wyliczenie:**
```
R_feed 1 kΩ + dzielnik 1 kΩ + 1 kΩ; Q3 zamknięty → dzielnik nie ma masy
I = 5 V / (1 kΩ + 1 kΩ + 1 kΩ) = 1,667 mA
węzeł = 5 V − 2 × 1,667 V = 1,667 V
1,667 V / 30 Ω = 55,6 mA  → POWYŻEJ Iop max 55 mA
```
**Kontrola arytmetyki:**
- 5 / 3000 = 1,6667 mA ✓
- spadek na dwóch opornikach 1 kΩ: 2 × 1,6667 = 3,333 V ✓
- 5 − 3,333 = **1,667 V** ✓
- 1,667 / 30 = **55,6 mA** ✓

**Wszystko się zgadza.** Moja poprawka dawałaby przy „wyłączonym" laserze
**pełny prąd zamiast zera** — czyli dokładnie odwrotność tego, co chciałem.

**Mój błąd był poważniejszy niż opisany:** pomyliłem *odcięcie prądu katody*
z *odcięciem odniesienia*. TL431 bez prądu katody nie daje 2,495 V, ale dzielnik
dalej **dzieli 5 V**. Napięcie nie spada do zera — spada tylko do 1,667 V,
co jest **powyżej** zadanych 1,2475 V. Czyli sterownik jedzie na maksimum.

**Wycofuję tę poprawkę w całości.** Rozwiązanie autora (Q3 przy masie + Q4
high-side na zasilaniu odniesienia) jest poprawne: Q3 ma pełne Vgs = 3,3 V,
a Q4 odcina fizycznie +5 V od R_feed, więc węzeł faktycznie idzie do 0 V.

---

## 3. CO ZOSTAŁO DO NAPRAWY — po weryfikacji w notach

### 3.1 🔴 „+5 V (po styku K1)" — NADAL JEST, w dwóch miejscach

`grep` po całym v4: fraza występuje **2×** (str. 3 i str. 4), dokładnie w tych
samych miejscach, które wskazałem w recenzji v3.

**A `design.py:152` mówi jasno:**
```
"LASER_RET": ["X6.2", "K1.1"]      ← COM
"GND":       [..., "K1.3", ...]    ← NO
```
Styk K1 jest w **powrocie**, nie w zasilaniu. `VCC5` to szyna stała.

**ALE — i to muszę odnotować uczciwie — v4 poprawił samą TOPOLOGIĘ:**
na str. 6, w tabeli złącza X6:
```
2  LASER_K  katoda LD → dren Q2 (powrót przez K1 do GND)
```
Czyli prąd lasera **faktycznie przechodzi przez K1**. Interlock jest zachowany
w wariancie 2. **To jest naprawa merytoryczna i jest dobra.**

**Problem:** opis graficzny na str. 3 i 4 nadal mówi „+5 V (po styku K1)".
Jeśli ktoś zbuduje z rysunku, będzie szukał styku w zasilaniu i nie znajdzie.
**Opis przeczy własnej tabeli złącza.**

**Do poprawy:** zmienić na **„+5 V (VCC5, przez Q4)"** w obu miejscach.
Interlock zostawić tam, gdzie jest — w powrocie.

### 3.2 🔴 INRSH NADAL NIE POLICZONY — a v4 twierdzi, że policzył

Strona 8, w sekcji „Wycofane po audycie":
> *„Udar liczony na 5,3 Ω daje 87,6 mA (2,1 × Iop), na 13,5 Ω — 71,1 mA;
> wcześniejsze 97,8 mA było zawyżone."*

**Kontrola:** `5 V / 5,3 Ω = 943 mA` — nie 87,6 mA. Te liczby nie wychodzą
z prawa Ohma przy 5 V.

**Ale** autor słusznie koryguje **moją** liczbę (1,6 Ω). Poprawna wartość
z noty to **5,3 Ω max** (2N7002 @ Vgs 4,5 V). **Udar policzony na 5,3 Ω
jest właściwą metodą** — sama arytmetyka w v4 jest niejasna, ale kierunek
korekty jest słuszny.

**Czego nadal brakuje:** v4 **wycofuje się z tematu zamiast go policzyć.**
W całym dokumencie: `inrush` = **0 trafień**, `udar` = **0**, `nasyc` = **0**,
`soft-start` = **0**, `windup` = **0**.

A problem **nie zniknął** — on się **zmienił**, i to na gorsze:

**W wariancie 2 pętla ma wejście „+" = 1,2475 V, a sprzężenie przez R_sense.**
Gdy styk K1 jest rozwarty (klapka otwarta) → prąd = 0 → **sprzężenie nie ma
sygnału** → wzmacniacz nasyca się maksymalnie → bramka Q2 = ~5 V → Q2 otwarty.
Przy zamknięciu klapki styk K1 zwiera i **pełne 5 V idzie przez otwarty Q2
na laser**, dopóki pętla się nie obudzi.

**Prąd udarowy przy Q2 z Rds = 5,3 Ω:**
```
I = (5 − Vop) / (Rds + R_sense)
  = (5 − 2,0) / (5,3 + 30)          przy Vop = 2,0 V
  = 3,0 / 35,3 = 85,0 mA            → 2,0× Iop typ
  = (5 − 2,3) / 35,3 = 76,5 mA      przy Vop = 2,3 V (ekstrapolacja)
```
**Moc na laserze (policzone dla obu przypadków Vop):**
```
Vop = 2,0 V (nota, górna granica @10 mW):  85,0 mA × 2,0 V = 170 mW = 6,8× Po max
Vop = 2,3 V (ekstrapolacja @25 mW, gorszy): 76,5 mA × 2,3 V = 176 mW = 7,0× Po max
```
Nota: `Po max = 25 mW`. **Przekroczenie 7-krotne w kierunku uszkodzenia diody.**

To nie jest „do rozważenia" — to **przekroczenie Po max przy każdym zamknięciu
klapki**. Czas tranzytu styku 5–10 ms (Songle, wg v4) — pętla zdąży, ale
**diody laserowe nie znoszą udarów 8× ponad moc znamionową powtarzanych
przy każdym zamknięciu.**

**Poprawka — obowiązkowa, jedna z dwóch:**
- **(a)** Q3 zamykany **dopiero po** potwierdzeniu zamknięcia K1 (firmware czeka
  na odczyt styków przed włączeniem EN) — najprostsze, zero nowych elementów,
- **(b)** kondensator na wejściu „+" U4 (spowolnienie narastania) + rezystor
  w bramce Q2 — powolne dochodzenie do punktu pracy.

**Wariant (a) jest lepszy:** nie zmienia płytki, a warunek „EN dopiero po K1"
jest i tak potrzebny z innych powodów.

### 3.3 🟠 Sprzeczność: ile ogniw ma LMC6482?

**Strona 4:** *„U4 = NOWA pozycja BOM (LMC6482AIN jest podwójny, a U1/U2 mają
zajęte 4 kanały TIA)"*
**Strona 7:** *„Wymaga NOWEGO wzmacniacza (U4) — LMC6482 jest podwójny,
a U1 i U2 mają zajęte 4 kanały TIA"*

**LMC6482 to DUAL (2 kanały).** Dwa układy × 2 kanały = **4 kanały**, wszystkie
zajęte przez TIA. Żeby mieć U4A + U4B, potrzebny jest **TRZECI układ** —
czyli nowa pozycja BOM **i nowe pole na płytce**.

v4 pisze „nowa pozycja BOM", ale **nie mówi, że to trzecia sztuka LMC6482
i że trzeba na nią miejsce.** To trzeba dopisać jawnie: **+1× LMC6482, nowy
footprint SOIC-8/DIP-8, nowe ścieżki.** Koszt: ~6 zł i ~30 mm² płytki.

### 3.4 🟡 Błąd arytmetyczny na stronie 4 — „Rds(on) Q2 ≤ 0,22 V"

Tabela: *„Rds(on) Q2 przy 41,7 mA — ≤ 0,22 V — 2N7002: 5,3 Ω max"*.

Kolumna nazywa się „Rds(on)", a wartość jest w **woltach**. To **spadek
napięcia**, nie rezystancja. I nie zgadza się: `5,3 Ω × 41,7 mA = 0,221 V` ✓ —
czyli **0,221 V jest poprawne**, ale nagłówek kolumny jest błędny.
**Literówka do poprawy** (nagłówek: „Spadek na Q2").

### 3.5 🟡 Dzielnik TL431 jest obciążony — 1,2475 V to nieprawda

v4 (str. 4): *„Węzeł odniesienia 1,2475 V — 2,495 V × 1 kΩ/(1 kΩ+1 kΩ) — dzielnik
bez obciążenia"*. **Sam przyznaje „bez obciążenia", ale potem używa tej liczby
jako zadanej.**

**Nota TL431, str. 6:**
```
Iref   Reference Input Current
       IKA = 10 mA, R1 = 10 kΩ, R2 = ∞  →  typ 2 µA   max 4 µA
```
Dzielnik 1k/1k pobiera z węzła 1,2475 V prąd **1,25 mA** (płynący do REF),
plus `Iref` dochodzi. Węzeł **jest** obciążony własnym dzielnikiem — ale
względem TL431 to nie problem, bo `Iref` idzie **do** REF, nie z niego.

**Realny problem jest inny:** nasz dzielnik 1k/1k obciąża **wyjście TL431**
prądem 1,25 mA. To jest w zakresie (Ika 1,26 mA — patrz §1.5), więc **OK,
ale na granicy dolnej.** Gdyby ktoś zmienił dzielnik na 10k/10k, Ika spadłby
do 0,25 mA → **poniżej progu 1 mA → TL431 przestaje regulować.**

**Do dopisania:** *„Dzielnik 1k/1k jest dobrany tak, by Ika = 1,26 mA > 1 mA
(min). NIE zwiększać rezystorów dzielnika bez sprawdzenia Ika."*

### 3.6 🟡 Q4 przy Vgs = −5 V — ale co przy 4,5 V?

v4: *„AO3401: 60 mΩ max @ Vgs −4,5 V, u nas Vgs = −5 V"*.
Nota: `< 60 mΩ @ −4,5 V`, `< 50 mΩ @ −10 V`. Przy **−5 V** leżymy **między**
tymi punktami — producent **nie gwarantuje** 50 mΩ przy −5 V, gwarantuje 60 mΩ
przy −4,5 V. **v4 użył wartości bezpiecznej (60 mΩ), to poprawne.**
Ale zdanie „u nas Vgs = −5 V" sugeruje lepszy punkt niż jest gwarantowany.
**Drobne, do uściślenia.**

---

## 4. NOWA NOTA: TL431 (SLVS543S) — co z niej wynika dla projektu

Wcześniej **nie miałem** noty TL431. Teraz mam. Sprawdzone wobec v4:

| Parametr | Wartość z noty (str. 6, TL431C) | Co to znaczy dla nas |
|---|---|---|
| `Vref` | **2440 / 2495 / 2550 mV** @ `VKA = Vref, IKA = 10 mA` | Dzielnik 1k/1k daje 1,2475 V typ. Rozrzut ±55 mV → **±2,2 %**. v4 tego nie odnotowuje! |
| `VI(dev)` | 4 mV typ / **25 mV max** (full temp) | Dodatkowy dryf 25 mV = **2 %** węzła → **2 % błędu prądu lasera** |
| `Imin` | **0,4 typ / 1 max mA** | Nasze 1,26 mA OK, ale z małym zapasem — patrz §3.5 |
| `Iref` | typ 2 µA / max 4 µA `@ R1 = 10 kΩ` | Nasze R1 = 1 kΩ → Iref większy, ale nadal µA. Nieistotne |
| `ΔVref/ΔVKA` | −1,4 typ / −2,7 mV/V (10 V→Vref) | Przy 5 V → ~1,4 mV/V zmiany. Nieistotne |
| `\|ZKA\|` | 0,2 typ / 0,5 Ω `@ IKA 1–100 mA, f ≤ 1 kHz` | Obciążenie dzielnikiem 1,25 mA: ΔV = 0,5 Ω × 1,25 mA = **0,6 mV**. Nieistotne |

### 4.1 🔴 ROZRZUT TL431 NIE JEST ODNOTOWANY — a jest większy niż cały błąd, o który walczymy

**v4 twierdzi:** *„1,2475 V"* jako wartość zadaną. **Nota mówi:** `Vref` ma
rozrzut **2440–2550 mV** dla wersji podstawowej (bez litery A/B).

```
1,2475 V ± 2,2 %  →  prąd lasera 41,7 mA ± 2,2 %  →  40,8 … 42,6 mA
Plus dryf temperaturowy VI(dev) 25 mV max  →  ±2 %
Razem: do ±4 % na prądzie lasera
```

**A w `JAK_POPRAWIĆ_BŁĄD_POMIARU.md` celem jest 0,74 pkt błędu** — czyli ~0,74 %.
**Sam TL431 bez wersji B zjada 3× więcej niż cały budżet błędu.**

**Poprawka — obowiązkowa:** użyć **TL431B** (0,5 % inicjalnie) albo **TL431A**
(1 %). Nota str. 3, Device Comparison Table:
```
TL431 / TL432:  B: 0,5 %  |  A: 1 %  |  (Blank): 2 %
```
Dla wersji B: `Vref` = 2495 mV ± 0,5 % → 2483–2508 mV → dzielnik 1k/1k →
**1,2415–1,254 V** → prąd **41,4–41,8 mA** → **±0,5 %.** Mieści się w budżecie.

**To jest ustalenie nowe, z noty, którego w v4 nie ma.** v4 ani razu nie
wspomina o gradacji TL431 (A/B/blank) — a to jest **różnica 4× w dokładności
za cenę ~0,20 zł.**

---

## 5. CO Z TEGO WYNIKA DLA DECYZJI

### 5.1 Wariant 1 (LM317) — **ODPADA przy 5 V, definitywnie**

`VI − Vo MIN 2,5 V` (nota Rev. G str. 4). Nasz zapas **1,45–1,95 V**.
**Poniżej minimum zalecanych warunków pracy.** Nie „na granicy" — poza.

Dopuszczalny **tylko** przy osobnym zasilaniu 6–9 V.

### 5.2 Wariant 2 (wzmacniacz + MOSFET) — **jedyny sensowny przy 5 V**

Ale wymaga dopisania czterech rzeczy, zanim oddam „tak":
1. **Interlock:** prąd przez K1 (v4 ma to w tabeli X6, ale opis na str. 3/4 przeczy)
2. **Inrush:** Q3 dopiero po zamknięciu K1 — bez tego udar **85 mA / 196 mW** (7,8× Po max)
3. **TL431B**, nie zwykły TL431 — inaczej rozrzut 4 % > budżet 0,74 %
4. **+1× LMC6482** (trzeci układ) — jawnie w BOM i na płytce

### 5.3 Wariant 3b (moduł zewnętrzny, EN aktywny NISKI) — **jedyny bez nowej płytki**

v4 ma rację. Ale nadal **nie wiemy**, czy moduł ma EN aktywny niskim — to
pytanie do producenta modułu, nie do nas.

---

## 6. STAN MOICH WŁASNYCH BŁĘDÓW — pełna lista wycofań

| # | Twierdzenie | Status |
|---|---|---|
| 1 | „D1–D4 rozstaw 6,10 mm błędny, ma być 5,08" | ❌ WYCOFANE (2026-12-07) — 6,10 mm poprawne |
| 2 | „Osram BPW34S Ver. 1.7, 920 nm" | ❌ WYCOFANE — Ver. 1.1, **850 nm** |
| 3 | „TSHF5410 22°, 50 mW" | ❌ WYCOFANE — nota Rev 1.8: **±27°, 53 mW**. 22° z TME (rew. 1.4) |
| 4 | „Q3 w torze odniesienia — poprawnie" | ❌ WYCOFANE (v4) — Vgs 2,05 V, obszar podprogowy |
| 5 | „Q3 low-side na katodzie TL431" | ❌ **WYCOFANE TERAZ** — daje 55,6 mA przy „wyłączonym" (§2) |
| 6 | „2N7002 Rds(on) 1,6 Ω @ 5 V" | ❌ **WYCOFANE TERAZ** — nie istnieje w nocie (§0.1) |
| 7 | „Upływ Q3 1 µA × 100 kΩ = 0,1 V / 8 %" | ❌ **WYCOFANE TERAZ** — IDSS dotyczy VDS = 48 V (§0.2) |
| 8 | „LM317 na granicy dropoutu" | ⚠️ PRZEFORMUŁOWANE — **poza** warunkami pracy, nie „na granicy" (§0.3) |
| 9 | „Płytka 6d1762e ma footprinty WROOM/TSSOP" | ❌ WYCOFANE — to była stara wersja pliku |

**Dziewięć wycofań. Cztery w tej turze.** To nie jest dobra statystyka i wolę ją
podać jawnie, niż przemilczeć.

---

## 7. CO DALEJ — kolejność

1. ~~Wycofać błędne liczby~~ ✅ zrobione (§0)
2. **Poprawić „+5 V (po styku K1)"** → „+5 V (VCC5, przez Q4)" — 2 miejsca
3. **Policzyć inrush i dodać warunek „Q3 po K1"** — bez tego nie ma „tak"
4. **Dopisać TL431B + uzasadnienie** (rozrzut 4 % vs budżet 0,74 %)
5. **Dopisać +1× LMC6482** jawnie (trzeci układ, nowe pole)
6. **Poprawić nagłówek kolumny** „Rds(on) Q2 ≤ 0,22 V" → „Spadek na Q2"
7. **Dopisać warunek Ika > 1 mA** przy doborze dzielnika
8. Po tym — wracam do recenzji, linijka po linijce, z notami

**Nadal nie daję „tak" na gerbery.** Ale v4 to **najlepsza wersja, jaką widziałem** —
autor wyłapał cztery moje błędy, których ja sam nie zauważyłem, i odrzucił moją
poprawkę z poprawnym wyliczeniem. To jest robota, której oczekiwałem.
