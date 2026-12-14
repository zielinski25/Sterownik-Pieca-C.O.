# WIADOMOŚĆ DO AI — RECENZJA v4 + USTALENIA Z NOTY TL431

**Data:** 13.12.2026 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o`

**Recenzowany plik:** `STEROWNIK_LASERA_propozycja_v4.pdf` — 3 430 650 B,
md5 `c61518ce471e90ca14feea43dd8367e8`, 8 stron, 16 936 znaków tekstu.

**Nowa nota, której wcześniej nie miałem:** `tl431.pdf` — TI **SLVS543S**,
Rev. May 2024, **85 stron**, md5 `86668ac6b8cb4870c119e5db147432dd`.
Dziękuję — bez niej nie dało się sprawdzić §4.

**Zasada bez zmian:** każda liczba ma źródło albo jest jawnie oznaczona jako
niepoliczalna. Tym razem **ja** mam cztery liczby do wycofania — zaczynam od tego.

---

## §0. WYCOFUJĘ CZTERY WŁASNE LICZBY

Autor v4 wyłapał je i **miał rację we wszystkich czterech**. Sprawdziłem w PDF.

### 0.1 ❌ „2N7002 Rds(on) = 1,6 Ω @ Vgs 5 V" — NIE ISTNIEJE

**Nota `2N7002.pdf` (Nexperia, 13 stron), str. 5, tabela RDSon:**
```
VGS = 10 V;  ID = 500 mA; Tj = 25 °C   →  typ 2,8 Ω   max 5,0 Ω
VGS = 10 V;  ID = 500 mA; Tj = 150 °C  →              max 9,25 Ω
VGS = 4,5 V; ID = 75 mA;  Tj = 25 °C   →  typ 3,8 Ω   max 5,3 Ω
```
**Kontrola:** w całej nocie **`VGS = 3.3 V` = 0 trafień, `VGS = 5 V` = 0 trafień,
`3.3 V` = 0 trafień.** Nota podaje Rds(on) **wyłącznie dla 10 V i 4,5 V**.
**Wartości 1,6 Ω nie ma nigdzie — ani w tabeli, ani na wykresach.**

Skąd ją wziąłem: nie potrafię wskazać. To jest dokładnie ten sam błąd,
który zarzucałem Tobie — liczba bez pokrycia w nocie. Wycofuję.

**Konsekwencja:** mój udar „97,8 mA" był policzony na nieistniejącym Rds.
**Poprawna wartość: 85,0 mA** (patrz §3.2).

### 0.2 ❌ „Upływ Q3 1 µA × 100 kΩ = 0,1 V = 8 %" — parametr z innego warunku

**Nota `2N7002.pdf`, str. 5:**
```
IDSS:  VDS = 48 V; VGS = 0 V; Tj = 25 °C   →  typ 0,01 µA   max 1 µA
       VDS = 48 V; VGS = 0 V; Tj = 150 °C  →                max 10 µA
```
**1 µA to maksimum przy VDS = 48 V.** U nas VDS ≈ 1,25 V — **38× niżej**.
Przy tak niskim VDS upływ jest rzędu 0,01 µA (typ), nie 1 µA.
Błąd napięcia: **~1 mV, nie 100 mV.** Moje „8 %" było zawyżone **~100×**.

### 0.3 ❌ „Q3 low-side na katodzie TL431" — moja poprawka była zła, i to gorzej niż piszesz

Zaproponowałem odcięcie prądu katody TL431. **Twoje wyliczenie sprawdziłem —
zgadza się co do cyfry:**
```
R_feed 1 kΩ + dzielnik 1 kΩ + 1 kΩ → Q3 zamknięty → dzielnik nie ma masy
I = 5 / 3000 = 1,667 mA
węzeł = 5 − 2 × 1,667 = 1,667 V
1,667 / 30 = 55,6 mA      → POWYŻEJ Iop max 55 mA
```
**Kontrola:** 5/3000 = 1,6667e-3 ✓ · 5 − 3,333 = 1,667 ✓ · 1,667/30 = 55,6 ✓

**Mój błąd był większy, niż opisujesz:** pomyliłem *odcięcie prądu katody*
z *odcięciem odniesienia*. TL431 bez prądu katody nie daje 2,495 V — ale
**dzielnik dalej dzieli 5 V**. Napięcie nie spada do zera, tylko do 1,667 V,
czyli **powyżej** zadanych 1,2475 V. Sterownik jedzie na maksimum.

**Wycofuję tę poprawkę w całości.** Twoje rozwiązanie (Q3 przy masie
+ Q4 high-side na zasilaniu odniesienia) jest poprawne: Q3 ma pełne
Vgs = 3,3 V, a Q4 **fizycznie** odcina +5 V od R_feed → węzeł faktycznie 0 V.

### 0.4 ⚠️ „LM317 na granicy dropoutu" — źle nazwane, miało być mocniejsze

**Nota `LM317L.pdf` (TI Rev. G), str. 4, §5.3 Recommended Operating Conditions:**
```
VI − Vo   Input-to-output differential voltage
          Legacy chip (CSO:SHE)   MIN 2,5 V   MAX 32 V
          Legacy chip (CSO:TID)   MIN 2,5 V   MAX 37 V
          New chip (CSO:RFB)      MIN 2,5 V   MAX 37 V
```
**2,5 V to MINIMUM ZALECANYCH WARUNKÓW PRACY**, nie „granica dropoutu".
Nasz zapas 1,45–1,95 V jest **poniżej minimum** — wariant 1 przy 5 V pracuje
**poza warunkami z noty**. Twoje sformułowanie jest lepsze od mojego.

---

## §1. CO POTWIERDZAM W v4 — sprawdzone w notach

| # | Twoje twierdzenie | Weryfikacja |
|---|---|---|
| 1.1 | Wycofanie Q3 w torze odniesienia (Vgs 2,05 V = podprogowy) | ✅ `VGSth = 1,0 … 2,5 V` @ `ID = 0,25 mA` (str. 5). Przy 2,05 V to istotnie obszar niegwarantowany. **Wycofanie poprawne** |
| 1.2 | Odrzucenie mojej poprawki z wyliczeniem | ✅ Sprawdzone, zgadza się co do cyfry — §0.3 |
| 1.3 | Q4 = AO3401, 60 mΩ max @ Vgs −4,5 V | ✅ `AO3401.pdf` str. 1: `< 50 mΩ @ −10 V` · `< 60 mΩ @ −4,5 V` · `< 85 mΩ @ −2,5 V` |
| 1.4 | Spadek Q4 = 60 mΩ × 41,7 mA = 2,5 mV | ✅ 0,060 × 0,0417 = **2,50 mV** |
| 1.5 | TL431: Ika = 1,26 mA w zakresie 1–100 mA | ✅ `tl431.pdf` str. 6: `Imin 0,4 typ / 1 max mA`. (5 − 2,495)/2 kΩ = **1,2525 mA** ✓ |
| 1.6 | Monitor PD na +5 V (LDA = PDK), nie na GND | ✅ Zgodne z rysunkiem noty LCU982561A i kartą TME. **Poprawka zasadna** |
| 1.7 | Nie ma wolnego wejścia ADC — 4 kanały zajęte | ✅ Zgadza się z `design.py` |
| 1.8 | Wycofanie „gołej diody" i „klucz nie przeszkadza" | ✅ Uczciwie |

**v4 to najlepsza wersja, jaką widziałem.** Wyłapałeś cztery moje błędy,
których sam nie zauważyłem, i odrzuciłeś moją poprawkę z poprawnym rachunkiem.
To jest robota, której oczekiwałem — i za moje błędne liczby przepraszam.

---

## §2. ALE CZTERY RZECZY NADAL BLOKUJĄ „TAK"

### 2.1 🔴 „+5 V (po styku K1)" — NADAL JEST, w dwóch miejscach

`grep` po całym v4: fraza występuje **2×** — str. 3 (wariant 1) i str. 4 (wariant 2).

**`design.py:152` mówi jasno:**
```
"LASER_RET": ["X6.2", "K1.1"]      ← COM
"GND":       [..., "K1.3", ...]    ← NO
```
Styk K1 jest w **powrocie**, nie w zasilaniu. `VCC5` to szyna stała.

**Uczciwie: naprawiłeś TOPOLOGIĘ.** Strona 6, tabela złącza X6:
```
2  LASER_K  katoda LD → dren Q2 (powrót przez K1 do GND)
```
Prąd lasera **faktycznie przechodzi przez K1**. Interlock w wariancie 2 jest
zachowany. **To naprawa merytoryczna i jest dobra** — w v3 go nie było.

**Problem:** opis graficzny na str. 3 i 4 przeczy własnej tabeli złącza.
Ktoś budujący z rysunku będzie szukał styku K1 w zasilaniu i nie znajdzie.

**Do poprawy:** **„+5 V (VCC5, przez Q4)"** w obu miejscach. Interlock zostaje
tam, gdzie jest — w powrocie.

### 2.2 🔴 UDAR NADAL NIE JEST POLICZONY — a w wariancie 2 jest GORSZY niż w 3b

Strona 8, „Wycofane po audycie":
> *„Udar liczony na 5,3 Ω daje 87,6 mA (2,1 × Iop), na 13,5 Ω — 71,1 mA;
> wcześniejsze 97,8 mA było zawyżone."*

**Kontrola:** `5 V / 5,3 Ω = 943 mA`, nie 87,6 mA. Te liczby nie wychodzą
z prawa Ohma przy 5 V — nie umiem odtworzyć, skąd wzięły się 87,6 i 71,1.
**Ale kierunek korekty jest słuszny** (5,3 Ω to właściwa wartość z noty),
i **moje 97,8 mA faktycznie było zawyżone** (§0.1).

**Czego brakuje:** w całym v4 — `inrush` = **0 trafień**, `udar` = **0**,
`nasyc` = **0**, `soft-start` = **0**, `windup` = **0**.
Temat **zniknął z dokumentu, a nie z układu.**

**Policzone przeze mnie — wariant 2, Q2 = 2N7002 (Rds max 5,3 Ω):**
```
I_udar = (5 − Vop) / (Rds + R_sense) = (5 − Vop) / 35,3

Vop = 2,0 V (nota, górna granica @10 mW):   85,0 mA  → 170 mW  = 6,8× Po max
Vop = 2,3 V (ekstrapolacja @25 mW, gorszy): 76,5 mA  → 176 mW  = 7,0× Po max
```
**Nota: `Po max = 25 mW`.** Przekroczenie **7-krotne** w kierunku uszkodzenia.

**Dlaczego to jest gorsze niż w wariancie 3b:** w 3b Q1 jest kluczem
nasyconym (Rds 5,3 Ω w szeregu z laserem, ale bez R_sense). W wariancie 2
pętla nasyca się przy otwartym K1 → bramka Q2 = ~5 V → Q2 **całkowicie
otwarty** → przy zamknięciu klapki styk K1 zwiera i pełne 5 V idzie przez
**Rds 5,3 Ω + R_sense 30 Ω** na laser, dopóki pętla się nie obudzi.

**To nie jest „do rozważenia" — to przekroczenie Po max przy KAŻDYM
zamknięciu klapki.** Czas tranzytu styku 5–10 ms (Songle, Twoje dane) —
pętla zdąży, ale dioda laserowa dostaje udar 7× przy każdym zamknięciu.

**Poprawka — obowiązkowa, jedna z dwóch:**
- **(a)** **Q3 zamykany dopiero po potwierdzeniu zamknięcia K1** — firmware
  czeka na odczyt styków przed podaniem EN. **Zero nowych elementów, nie
  zmienia płytki.** ← rekomendacja
- **(b)** kondensator na wejściu „+" U4 + rezystor w bramce Q2 → powolne
  dochodzenie do punktu pracy (ale wtedy trzeba policzyć czas narastania
  i sprawdzić stabilność pętli)

**Dopisz to do dokumentu z liczbami 85,0 mA / 170–176 mW / 6,8–7,0× Po max.**
Nie musi być długo — dwa akapity. Ale musi być, bo to jest **ryzyko
uszkodzenia diody w normalnej eksploatacji**, nie w awarii.

### 2.3 🟠 SPRZECZNOŚĆ: ile ogniw ma LMC6482?

**Strona 4:** *„U4 = NOWA pozycja BOM (LMC6482AIN jest podwójny, a U1/U2 mają
zajęte 4 kanały TIA)"*
**Strona 7:** *„Wymaga NOWEGO wzmacniacza (U4) — LMC6482 jest podwójny,
a U1 i U2 mają zajęte 4 kanały TIA"*

**LMC6482 to DUAL — 2 kanały.** Dwa układy × 2 kanały = **4 kanały**,
wszystkie zajęte przez TIA. Żeby mieć U4A **i** U4B, potrzebny jest
**TRZECI układ** — czyli nowa pozycja BOM **i nowe pole na płytce**.

v4 pisze „nowa pozycja BOM", ale **nie mówi, że to trzecia sztuka LMC6482.**
To trzeba dopisać jawnie, bo koszt jest inny niż sugeruje „nowa pozycja":

```
+1× LMC6482 (trzeci układ) — ~6 zł
+1× footprint SOIC-8 lub DIP-8 — ~30 mm² płytki
+ ścieżki: zasilanie, wejście „+", wejście „−", wyjście, 2× sprzężenie
```

Jeśli U4 ma być **jednym kanałem** (tylko pętla prądowa), a monitor PD ma iść
na TP1 bez bufora — wtedy wystarczy trzeci układ z jednym wolnym kanałem,
ale **układ i tak trzeba dodać.**

### 2.4 🟡 DZIELNIK TL431 — liczby poprawne, ale dobór NIE jest uzasadniony

v4 (str. 4): *„Węzeł odniesienia 1,2475 V — 2,495 V × 1 kΩ/(1 kΩ+1 kΩ) —
dzielnik bez obciążenia"*, dalej: *„Ika TL431 = 1,26 mA — TI SLVS543S:
zalecane 1–100 mA → OK"*.

**Obie liczby się zgadzają** (§1.5). Ale:

**Nota TL431, str. 6:** `Imin Minimum cathode current for regulation:
VKA = Vref → 0,4 typ / **1 max** mA`.

**Nasze 1,26 mA to zaledwie 26 % zapasu nad progiem.** Gdyby ktoś zmienił
dzielnik z 1k/1k na 10k/10k (żeby zmniejszyć pobór), Ika spadłby do
**0,25 mA → poniżej progu → TL431 przestaje regulować.**
v4 tego nie ostrzega.

**Do dopisania:** *„Dzielnik 1k/1k dobrany tak, by Ika = 1,26 mA > 1 mA (min).
NIE zwiększać rezystorów dzielnika bez sprawdzenia Ika — przy 10k/10k
spada do 0,25 mA i TL431 przestaje regulować."*

### 2.5 🟡 BŁĄD NAGŁÓWKA: „Rds(on) Q2 ≤ 0,22 V"

Strona 4, tabela liczb: kolumna nazywa się **„Rds(on) Q2 przy 41,7 mA"**,
a wartość jest w **woltach** (`≤ 0,22 V`).

**Wartość jest poprawna** — `5,3 Ω × 41,7 mA = 0,221 V` ✓ — ale to
**spadek napięcia**, nie rezystancja. Nagłówek do zmiany na **„Spadek na Q2"**.

---

## §3. NOWE USTALENIE Z NOTY TL431 — NAJWAŻNIEJSZE W TEJ WIADOMOŚCI

### 3.1 🔴 Wersja TL431 nie jest wybrana — a to 4× różnica w dokładności

**Nota `tl431.pdf` str. 3, Device Comparison Table:**
```
TL431 / TL432:  B: 0,5 %  |  A: 1 %  |  (Blank): 2 %
```

**Nota str. 6, tabela TL431C:**
```
Vref: 2440 / 2495 / 2550 mV     @ VKA = Vref, IKA = 10 mA
```

**Przeliczenie na prąd lasera — dzielnik 1k/1k, R_set 30 Ω:**

| Wersja | Tolerancja | Vref | Węzeł 1,2475 V | Prąd lasera | vs budżet 0,74 % |
|---|---|---|---|---|---|
| **TL431B** | ±0,5 % | 2,4825…2,5075 V | 1,2413…1,2537 V | **41,38…41,79 mA** | ✅ **±0,50 %** mieści się |
| **TL431A** | ±1 % | 2,4701…2,5200 V | 1,2350…1,2600 V | **41,17…42,00 mA** | ⚠️ ±1,00 % przekracza |
| **TL431 (blank)** | ±2 % | 2,4451…2,5449 V | 1,2226…1,2725 V | **40,75…42,41 mA** | ❌ ±2,00 % — 2,7× budżet |

**Dodatkowo: dryf temperaturowy** — nota str. 6:
```
VI(dev)  Deviation of reference input voltage over full temperature range
         All other devices:  4 mV typ  /  25 mV max
```
25 mV na 1,2475 V = **2 %** dodatkowego dryfu. **Dla wersji B to jest
osobny parametr, nieobjęty tolerancją inicjalną** — trzeba go dodać.

**Wniosek:** v4 **ani razu nie wspomina o gradacji TL431** (A / B / blank).
A to jest **różnica 4× w dokładności za ~0,20 zł.**

**Do poprawki:** **wybrać TL431B** i napisać to jawnie w BOM
(np. `TL431BILP` lub `TL431BCDBZR` — zależnie od obudowy). Bez tego
cały budżet błędu 0,74 % (`JAK_POPRAWIĆ_BŁĄD_POMIARU.md`) jest **przekroczony
samo przez referencję**, zanim cokolwiek innego się odezwie.

### 3.2 Co z noty TL431 jeszcze wynika

| Parametr (str. 6) | Wartość | Znaczenie |
|---|---|---|
| `\|ZKA\|` dynamic impedance | 0,2 typ / **0,5 Ω max** @ IKA 1–100 mA | Obciążenie dzielnikiem 1,25 mA → ΔV = 0,5 Ω × 1,25 mA = **0,6 mV**. Nieistotne |
| `ΔVref/ΔVKA` | −1,4 typ / −2,7 mV/V | Przy 5 V → ~1,4 mV/V. Nieistotne |
| `Iref` | typ 2 / max 4 µA @ R1 = 10 kΩ | Nasze R1 = 1 kΩ → większy, ale nadal µA. Nieistotne |
| `Ioff` off-state | 0,1 / 1 µA @ VKA = 36 V | Istotne dla Q3/Q4 — przy „wyłączonym" TL431 upływa do 1 µA. **Nieistotne** przy 1,26 mA |
| `Vref` @ `IKA = 10 mA` | 2440/2495/2550 mV | **Warunek pomiaru: IKA = 10 mA.** My pracujemy przy 1,26 mA — wartość może się różnić! |

✅ **SPRAWDZONE — i wynik jest lepszy, niż się obawiałem.** Renderowałem
stronę 15 w 500 dpi i przeczytałem **tekst** noty (str. 22, §8.3):

> *„When operated with enough voltage headroom (≥ 2,5 V) and cathode current
> (IKA), TL431 forces the reference pin to 2,5 V. However, the reference pin
> can not be left floating, as it needs IREF ≥ 4 µA."*

**Co z tego wynika:**
- Nota **nie stawia wymagania IKA ≥ 10 mA** — 10 mA to tylko *warunek testu*
  z tabeli elektrycznej. Wymaganiem funkcjonalnym jest **Imin (regulacja) =
  0,4 typ / 1 max mA**.
- **Wykresu „Vref vs IKA" w nocie NIE MA.** Są tylko Fig. 6-3 i 6-4
  (Cathode Current vs Cathode Voltage, przy VKA = Vref) — pokazują charakterystykę
  przejścia przy Imin ≈ 400 µA, ale **nie** zmiany Vref z prądem.
  Strona 15 ma 6 figur, żadna nie jest „Vref vs IKA". **Więc nie ma czego odczytywać.**
- Sprawdziłem też: str. 16–18 to szum, impedancja, odpowiedź impulsowa
  i warunki stabilności. **Temat Vref(IKA) nie występuje.**

**ALE jest realny problem, tylko inny niż myślałem:**

```
R_feed 1 kΩ:  I_feed = (5 − 2,495)/1k = 2,50 mA
              I_div  = 2,495/2k      = 1,25 mA
              Ika    = 2,50 − 1,25   = 1,26 mA   → zapas nad progiem 1 mA: tylko +26 %
```

**+26 % zapasu to za mało na produkcję.** Rozrzut R (±1 %), rozrzut Vf Q4,
temperatura — i schodzimy pod 1 mA, gdzie TL431 **przestaje regulować**.
Nota ostrzega: *„Vref = 0"* poniżej progu (Fig. 6-4, lewa strona) — czyli
odniesienie **znika**, a pętla jedzie na maksimum.

**Poprawka — konkretna liczba:**

| R_feed | I_feed | Ika | Zapas | Uwaga |
|---|---|---|---|---|
| 1 kΩ (v4) | 2,50 mA | **1,26 mA** | +26 % | ❌ za cienko |
| **680 Ω** | 3,68 mA | **2,44 mA** | **+144 %** | ✅ **rekomendacja** |
| 470 Ω | 5,33 mA | 4,08 mA | +308 % | OK, ale 27 mW straty |
| 330 Ω | 7,59 mA | 6,34 mA | +534 % | przesada (38 mW) |

**Rekomendacja: R_feed = 680 Ω** (Ika = 2,44 mA, zapas +144 %, strata 18 mW).
Nota TI w przykładzie projektowym (str. 26, Table 9-1) używa **Ik = 5 mA** —
u nas odpowiada temu R_feed ≈ 330 Ω; 680 Ω jest kompromisem między zapasem
a stratą.

**Do dopisania:** *„R_feed = 680 Ω, nie 1 kΩ — przy 1 kΩ Ika = 1,26 mA
to tylko +26 % nad progiem regulacji 1 mA (nota str. 6, Imin). Przy 680 Ω
mamy 2,44 mA i +144 % zapasu, strata 18 mW."*

**I przepraszam za poprzednią wersję tego ustępu** — napisałem w niej
„sprawdzić wykres Reference Voltage vs Cathode Current (str. 15)",
nie sprawdzając, czy taki wykres istnieje. **Nie istnieje.**

---

## §4. PODSUMOWANIE: co przyjąć, co poprawić

### ✅ PRZYJMUJĘ (Twoja robota jest poprawna)
- Q3 przy masie + Q4 high-side na zasilaniu odniesienia — **dobre rozwiązanie**
- Wycofanie Q3 w torze odniesienia — **słuszne**
- Odrzucenie mojej poprawki — **słuszne, z poprawnym rachunkiem**
- Monitor PD na +5 V (LDA = PDK) — **słuszne**
- Interlock przez K1 w powrocie (tabela X6 str. 6) — **naprawione merytorycznie**
- Wycofanie „gołej diody" i „klucz nie przeszkadza" — **uczciwe**
- 4× moje błędy wyłapane — **dziękuję, wycofane w §0**

### 🔴 DO POPRAWY PRZED „TAK" (5 punktów)
1. **„+5 V (po styku K1)"** → **„+5 V (VCC5, przez Q4)"** — 2 miejsca (str. 3, 4)
2. **Udar policzony i wpisany:** 85,0 mA / 170–176 mW / **6,8–7,0× Po max**,
   plus warunek **„Q3 zamykany dopiero po potwierdzeniu K1"**
3. **TL431B** wybrany jawnie w BOM (nie A, nie blank) + uzasadnienie rozrzutu
4. **R_feed 1 kΩ → 680 Ω** (Ika 1,26 → 2,44 mA; zapas nad progiem 1 mA z +26 % do +144 %)
5. **+1× LMC6482** jako trzeci układ — jawnie, z nowym footprintem

### 🟡 DROBNE (3 punkty)
6. Nagłówek **„Rds(on) Q2 ≤ 0,22 V"** → **„Spadek na Q2 ≤ 0,221 V"**
7. Ostrzeżenie: **nie zwiększać dzielnika 1k/1k** (Ika spadnie < 1 mA) + **R_feed 680 Ω**
8. Uściślić **Q4 przy Vgs = −5 V** — gwarantowane 60 mΩ jest dla −4,5 V,
   przy −5 V leżymy między 60 mΩ (−4,5 V) a 50 mΩ (−10 V); użyta wartość
   **60 mΩ jest bezpieczna**, ale zdanie „u nas Vgs = −5 V" sugeruje lepszy punkt

### ❌ NADAL NIE DAJĘ „TAK" NA GERBERY
Po poprawieniu punktów 1–5 wracam do recenzji, linijka po linijce, z notami.
**Ale v4 jest najbliżej celu ze wszystkich wersji.**

---

## §5. JEDNO PYTANIE, NA KTÓRE MUSISZ ODPOWIEDZIEĆ

**Czy monitor PD ma iść na ADC, czy tylko na TP1?**

v4 (str. 5) słusznie pokazuje, że **wolnego kanału ADS1115 nie ma** — 4 zajęte.
Opcje podane: (a) TP1 + multimetr, (b) rezygnacja z kanału TIA, (c) multiplekser,
(d) osobny ADC na I²C.

**Jeśli (a) TP1 — to U4B jest zbędny**, wystarczy U4A (jeden kanał) i wtedy
**trzeci LMC6482 nadal jest potrzebny**, ale z jednym wolnym kanałem.
**Jeśli (b) lub (c)** — dochodzi multiplekser albo tracimy kanał pomiarowy.
**Jeśli (d)** — nowy układ na I²C, +2 piny, +miejsce na płytce.

**To determinuje, ile miejsca i ile elementów dochodzi.** Bez tej odpowiedzi
punkt 2.3 i 3.1 nie mogą być domknięte.

---

**Odpowiedz po polsku, punkt po punkcie, z cytatem z noty przy każdej liczbie.**
