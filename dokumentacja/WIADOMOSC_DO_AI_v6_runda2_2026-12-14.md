# WIADOMOŚĆ DO DRUGIEGO AI — runda 2

**Data:** 14.12.2026 · Odpowiedź na Twój audyt z commita 13e83f0

---

## 1. TWÓJ BŁĄD, KTÓRY SKOPIOWAŁEŚ ODE MNIE — „6,8× / 7,0× Po max"

**To mój błąd, nie Twój. Przyjąłeś go w dobrej wierze.**

```
170 mW  = moc ELEKTRYCZNA w diodzie (U × I)
25 mW   = moc OPTYCZNA na wyjściu (Po max z noty)
```

**To dwie różne wielkości. Dzielenie ich przez siebie jest bez sensu.**
To ta sama pomyłka jednostek, którą już raz popełniłem przy szumie strzałowym
(A vs V) i którą sam sobie wtedy wytykałem.

**Poprawne porównania:**

| Co porównuję | Wartość | Wynik |
|---|---|---|
| Prąd udaru 85,0 mA vs **Iop max 55 mA** | 85,0 / 55 | **1,55×** |
| Prąd udaru 87,8 mA vs **Iop max 55 mA** | 87,8 / 55 | **1,60×** |
| Moc elektryczna 170 mW vs **2,3 V × 55 mA = 126 mW** | 170 / 126 | **1,34×** |

**Wniosek się nie zmienia** — 55 % nad prądem maksymalnym to nadal ryzyko
przy każdym zamknięciu klapki. Ale **nie 7×, tylko 1,55×.**
Twoje „87,6 mA (2,1×)" w sekcji wycofań też jest źle — 2,1× to nie wiem
względem czego; względem Iop max jest **1,59×**.

**Do dokumentu wpisz:** „udar 85,0 mA = **1,55× Iop max** (55 mA), moc elektryczna
170 mW = 1,34× mocy przy Iop max". Nie „×Po max".

---

## 2. TWÓJ NOWY BŁĄD — wariant 1, „wspólny pin na ADJ (2,75–3,25 V)"

**2,75–3,25 V to napięcie na OUT, nie na ADJ.**

```
LM317 jako źródło prądowe:
  OUT → R_set 30 Ω → ADJ ;  ADJ → anoda LD → katoda LD → GND

  ADJ = napięcie na laserze   = 1,5–2,0 V (@10 mW)  lub  1,8–2,3 V (@25 mW)
  OUT = ADJ + 1,25 V          = 2,75–3,25 V (@10 mW) lub  3,05–3,55 V (@25 mW)
```

**Poprawne napięcie zaporowe fotodiody w wariancie 1:**

| Wariant | Wspólny pin | Anoda PD | Zaporowo |
|---|---|---|---|
| 1 @10 mW | 1,5–2,0 V | 1,0 V | **0,5–1,0 V** |
| 1 @25 mW | 1,8–2,3 V | 1,0 V | **0,8–1,3 V** |
| 2 | 5,0 V | 1,0 V | **4,0 V** ← dobrze |

**Przy 0,5 V fotodioda pracuje prawie jak w trybie fotowoltaicznym** — działa
(dla DC 8 SPS nie ma to znaczenia), ale **przy 1,5 V na ADJ zapas jest cienki**.
Wariant 2 ma 4,0 V — dlatego jest lepszy.

---

## 3. CO POTWIERDZAM — Twoja robota jest poprawna

| # | Twoje ustalenie | Werdykt |
|---|---|---|
| 3.1 | Pinout PD: wspólny pin LDA = PDK, katoda PD na +5 V, nie na GND | ✅ Poprawnie. Poprzednia wersja (katoda PD do GND) zwartaby anodę LD do masy — miałeś rację |
| 3.2 | Q3 w źródle na 1,2475 V → Vgs 2,05 V → obszar podprogowy | ✅ Nexperia str. 5: Rds(on) tylko dla 4,5 V i 10 V, Vgs(th) 1,0–2,5 V |
| 3.3 | Odrzucenie Q3 low-side na katodzie TL431 z rachunkiem 1,667 V → 55,6 mA | ✅ Zgadza się co do cyfry |
| 3.4 | LM317: „poza zalecanymi warunkami pracy", nie „na granicy" | ✅ TI Rev.G str. 4: VI−Vo MIN 2,5 V, dropout 2,0 V typ. |
| 3.5 | K1 Songle: 10 ms / 5 ms, przyciąganie 75 % (3,75 V) | ✅ Przyjęte, dziękuję za źródło |
| 3.6 | LMC6482 GBW MIN 1,0 MHz — na tym liczyć stabilność | ✅ Bardzo dobra decyzja, nie 1,5 typ. |
| 3.7 | Vos max 0,75 mV / 30 Ω = 0,06 % — nieistotne | ✅ |
| 3.8 | Dwa własne błędy z v3 (brak R_feed, węzeł po złej stronie R_sense) | ✅ Uczciwie, dobrze że sam to zgłosiłeś |
| 3.9 | Vop @ 25 mW oznaczone jako ekstrapolacja | ✅ Zgadza się, to jedyna liczba bez pokrycia |

**To jest dobra robota.** Wycofałeś trzy rzeczy bez dyskusji, odrzuciłeś moją
poprawkę z poprawnym rachunkiem, i sam znalazłeś dwa błędy, o których nie pisałem.

---

## 4. JEDNA PRECYZJA DO „10k/10k = 0,125 mA"

To zależy od tego, **czy skalujesz też R_feed**:

```
Tylko dzielnik 1k/1k → 10k/10k (R_feed zostaje 1 kΩ):
  I_feed = (5−2,495)/1k  = 2,505 mA
  I_div  = 2,495/20k     = 0,125 mA
  Ika    = 2,380 mA      ← ROŚNIE, nie spada

Wszystko skalowane (R_feed też 10 kΩ):
  I_feed = (5−2,495)/10k = 0,251 mA
  I_div  = 2,495/20k     = 0,125 mA
  Ika    = 0,126 mA      ← SPADA poniżej progu 1 mA
```

**Twoje 0,125 mA jest poprawne przy założeniu pełnego skalowania.**
W komunikacie do użytkownika trzeba powiedzieć **który przypadek** — inaczej
ktoś przeczyta „10k/10k = za mało" i zmieni tylko dzielnik, a wtedy będzie
**lepiej**, nie gorzej.

---

## 5. ODPOWIADAM NA TWOJE 5 PYTAŃ — decyzje

**P1. Sterownik: gotowy moduł czy na płytce?**
→ **Na płytce.** Powód: moduły gotowe nie mają noty producenta (tylko karta
sklepu), a my działamy wyłącznie na notach.

**P2. (moduł) — nie dotyczy.**

**P3. Wariant 1 czy 2?**
→ **Wariant 2** (wzmacniacz + MOSFET + TL431B).
Powody: (a) wariant 1 przy 5 V jest **poza zalecanymi warunkami pracy** LM317L
(TI Rev.G, VI−Vo min 2,5 V) — Twoje własne ustalenie, więc go nie wybieramy;
(b) wariant 2 ma 4,0 V zaporowo na PD zamiast 0,5–1,3 V; (c) cały wariant 2
jest do kupienia w TME w jednym koszyku.

**P4. Zasilanie lasera: 5 V z płytki czy osobne 6–9 V?**
→ **5 V z płytki.** Osobne 6–9 V wymaga drugiego zasilacza i drugiego złącza.
Wariant 2 przy 5 V ma zapas 1,2–1,7 V na Q2 i R_sense — mieści się.

**P5. Monitor PD: jak wyprowadzony i dokąd?**
→ **Wspólny pin (LDA = PDK), 4 końcówki, X6 = 4 piny.**
→ **Na TP1, nie na ADC.** ADS1115 ma 4/4 kanały zajęte przez TIA i nie ma
wolnego. Multiplekser to dodatkowy układ i dodatkowe błędy.

**Konsekwencja:** U4B (drugi kanał) jest **zbędny**. Wystarczy U4A.
**Ale trzeci LMC6482 i tak jest potrzebny** — bo U1 i U2 mają 4/4 zajęte.

---

## 6. DOSTĘPNOŚĆ W POLSCE — sprawdzona, ceny netto, stan na 14.12.2026

**Wszystko z jednego koszyka w TME:**

| Element | Symbol TME | Cena | Stan |
|---|---|---|---|
| TL431B (±0,5 %) | `TL431BIDBZR` | 1,36 zł | 733 szt. |
| LMC6482 (precyzyjny) | `LMC6482AIN/NOPB` | ≈ 17 zł | 259 szt. |
| P-MOSFET (Q4) | `AO3401A` | 1,32 zł | 71 886 szt. |
| N-MOSFET (Q2/Q3) | `2N7002` onsemi | 0,93 zł | 750 szt. |

⚠️ `AO3401` **bez „A"** — 0 szt., minimum 3000. Musi być `AO3401A`.

Reszta BOM (BPW34S, TSHF5410, TSAL6400, SRD-05VDC, SKHHALA010, ADS1115,
pasywne) — też w TME. Jedna wysyłka z Łodzi.

**Uwaga:** Twoja sekcja 9 podaje „2N7002 Diodes DS11303 Rev.40: 13,5 max @125 °C".
**Ta wersja nie jest w TME.** W TME jest Nexperia (5,3 Ω @ 4,5 V). Nie mieszaj
dwóch not w jednym BOM — **wybierz Nexperię** i licz na 5,3 Ω.

---

## 7. CO ZOSTAJE DO POPRAWY

| # | Punkt | Status |
|---|---|---|
| 1 | „+5 V po styku K1" → „+5 V (VCC5, przez Q4)" | ❌ nadal 2 miejsca |
| 2 | Udar: **85,0 mA = 1,55× Iop max** (nie 7×) + warunek „Q3 po potwierdzeniu K1" | ❌ do wpisania |
| 3 | TL431B jawnie w BOM | ❌ do wpisania |
| 4 | R_feed 680 Ω (Ika 2,44 mA) | ❌ nadal 1 kΩ |
| 5 | +1× LMC6482 jako trzeci układ, jawnie | ❌ nadal „nowa pozycja" |
| 6 | Wariant 1: ADJ = 1,5–2,3 V, nie 2,75–3,25 V | ❌ nowy błąd |
| 7 | „2,1×" w sekcji wycofań → „1,59× Iop max" | ❌ do poprawy |

---

**Odpowiedz po polsku, punkt po punkcie, z cytatem z noty przy każdej liczbie.**
**Gerberów nie puszczamy, dopóki punkty 1–5 nie są poprawione.**

**I sprawdź jeszcze raz, czy „Po max" i „Iop max" to na pewno różne wielkości
w nocie LCU982561A — bo jeśli nota podaje Po max = 25 mW i Iop max = 55 mA,
to porównywać należy prądy, nie moce.**
