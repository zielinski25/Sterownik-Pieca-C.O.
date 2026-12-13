# ZAKUPY W POLSCE — stan i ceny

**Data:** 13.12.2026 · Sprawdzone: TME, Farnell PL, Mouser PL, Micros (Kraków), Allegro

---

## 1. STEROWNIK LASERA — iC-Haus

### 🔴 TME TEGO NIE MA. Sprawdzone.

TME ma **163 pozycje Laser Components**, ale **wyłącznie diody i moduły laserowe** —
**żadnego scalonego sterownika iC-Haus**. TME nie jest dystrybutorem iC-Haus.

**Można zapytać TME o sprowadzenie** (mają formularz „Zapytanie o produkt
spoza oferty"), ale to nie jest ich katalog — nie licz na szybką dostawę.

### ✅ GDZIE KUPIĆ W POLSCE — 4 drogi

| Dystrybutor | Co ma | Cena | Dostawa do PL |
|---|---|---|---|
| **Mouser PL** (mouser.pl) | iC-Haus **jako autoryzowany** (umowa luty 2026) | do sprawdzenia na stronie | **darmowa od 300 zł**, ceny w PLN, cło w cenie |
| **Farnell PL** (pl.farnell.com) | `2011658` = Laser Components iC-WK/L, SOIC-8 | **5,48 USD/szt** (≈22 zł) | **darmowa od 199 zł**, inaczej 15,99 zł. 2–3 dni |
| **RS Components** (pl.rs-online.com) | `IC-WK SO8` nr kat. 288-4594/288-4596 | £2,93–3,87 (≈15–20 zł) | z UK, 2–3 dni |
| **Silicon Ark** (UK, wysyła do PL) | iC-WK SO8, **130 szt. NOS** | **£4,00** | z UK |

**Uwaga do Farnell:** powyżej 199 zł dostawa darmowa, więc **zamówienie na
jedną sztukę za 22 zł + 16 zł wysyłki = ~38 zł**. Lepiej dobić do 199 zł
i zamówić resztę BOM-u razem.

### Moduł gotowy (iCSY WK1D) — tylko z iC-Haus

| Sklep | Cena | Uwaga |
|---|---|---|
| **iC-Haus US shop** | **87,00 USD za panel 10 szt.** (8,70 USD/szt) | wysyłka z USA |
| iC-Haus DE shop | — | **B2B, tylko firmy z adresem w Niemczech** — odpada |

**Panel 10 szt. = 87 USD ≈ 350 zł.** Dla jednej sztuki to dużo.
**Ale:** zostaje 9 sztuk na zapas i na kolejne wersje.

⚠️ **Nie znalazłem iCSY WK1D w żadnym polskim sklepie.** Tylko bezpośrednio
od iC-Haus.

### 🔴 WAŻNE: iC-WK jest WYCOFYWANY

Nota iC-Haus: *„Termination of Product iC-WJx and iC-WKx. **Not recommended
for new designs**."* — dostępne są zapasy (Silicon Ark 130 szt., Newark 100 szt.),
ale to **nie jest część na 10 lat**.

**Alternatywa „na przyszłość":** `iC-NZN` (RS: £11,02, Mouser) — ale to
**QFN24 4×4 mm** (trudne lutowanie ręczne) i **N-type**, a nasz laser to M-type.
Nota iC-NZN sama mówi: dla M-type lepiej `iC-NZP`.

---

## 2. TL431 — TU JEST DOBRZE, TANIO I OD RĘKI

### ✅ W POLSCE, ZA GROSZE

| Sklep | Wersja | Cena | Dostępność |
|---|---|---|---|
| **Micros** (Kraków, micros.com.pl) | **TL431(0.5%) UMW — TO-92, ±0,5 %** | **0,63 zł netto/szt** (5+) | **750 szt. w magazynie** ✅ |
| **Micros** (Kraków) | TL431L SLKOR ±1 %, TO-92 | 0,82 zł netto (5+) | 541 szt. ✅ |
| **Micros** (Kraków) | KA431LZTA = TL431CLP ±2 % | 1,13 zł netto (5+) | 210 szt. |
| **Allegro** | **TL431BCDBZR (SOT-23, ±0,5 %)** | **8,08 zł** | wysyłka z Polski, jutro |
| **Allegro** | TL431BQPK (SOT-23, ±0,5 %) | 8,00 zł | jutro |
| **Farnell PL** | **TL431BCLPG** (TO-92, onsemi, ±0,5 %) | **3,09 zł** (min. 5 szt.) | 1,60 zł przy 100+ |
| **Farnell PL** | TL431BIDBZTG4 (SOT-23, ±0,5 %) | 2,99 zł | 2,36 zł przy 100+ |
| **TME** | **TL431CLP — tylko ±2 %** | — | **0 szt. w magazynie** ❌ |

### 🟢 WNIOSEK: bierz Micros, nie TME

**`TL431(0.5%)` z Micros — 0,63 zł netto, 750 szt. na półce, Kraków,
wysyłka kurierem w 24 h.** To jest **dokładnie wersja B**, której wymagałem
w recenzji v4 — 0,5 % zamiast 2 %.

⚠️ **TME ma tylko TL431CLP (±2 %)** i **akurat zero sztuk**. Czyli **TME
w tym wypadku nie jest dobrym wyborem** — i to jest odwrotność tego,
co myślałem.

⚠️ **Uwaga na Micros:** to sklep głównie B2B, ale sprzedaje też osobom
prywatnym. Płatność przelewem, wysyłka kurierem.

---

## 3. CO JESZCZE W POLSCE — reszta BOM-u

| Element | Sklep | Uwaga |
|---|---|---|
| BPW34S | **TME** | jest, sprawdzone wcześniej (0121-BPW34S) |
| TSHF5410, TSAL6400 | **TME** | są |
| ADS1115 (moduł) | **TME** / Allegro | moduł jest, goły układ `ADS1115IDGSR` też |
| LMC6482AIN (DIP-8) | **TME** | jest |
| SRD-05VDC-SL-C | **TME** | jest |
| SKHHALA010 | **TME** | jest |
| 2N7002, AO3401 | **TME** | są |
| Rezystory/kondensatory 0603/0805 | **TME** | są |
| LM317L | **TME** | jest |
| ESP32 DevKit 30-pin | **Allegro** / AliExpress | TME nie ma modułów devkit |

**Czyli: 90 % BOM-u kupujesz w jednym koszyku w TME.** Problem tylko
z iC-WK i z TL431B — i oba mają rozwiązanie poza TME.

---

## 4. KOSZT CAŁOŚCI — realnie

### Wariant „na płytce" (iC-WK SO8 + 4 elementy)
```
iC-WK SO8 (Farnell, 1 szt.)          22 zł
wysyłka Farnell (poniżej 199 zł)      16 zł
TL431(0.5%) Micros ×5                 3 zł
wysyłka Micros                        15 zł
razem ~56 zł  (albo 0 zł wysyłki, jak dobijesz do 199 zł)
```

### Wariant „moduł" (iCSY WK1D)
```
panel 10 szt. z iC-Haus US           350 zł
wysyłka z USA                        ~80 zł
razem ~430 zł  — ale masz 10 sztuk
```

### Wariant oszczędny — **kup gotowy moduł laserowy z wbudowanym APC**
```
Moduły 980 nm z APC i wbudowanym sterownikiem:
  Allegro/AliExpress, 30–80 zł
```
⚠️ **ale wtedy tracisz monitor PD jako sygnał** i nie wiesz, jaki masz
dokładnie laser w środku. **Nie polecam** — to odbiera całą kontrolę,
którą daje nota LCU982561A.

---

## 5. MOJA REKOMENDACJA ZAKUPOWA

**Kup teraz, w tej kolejności:**

1. **`iC-WK SO8`** — 1 szt. z **Farnell PL** (`2011658`), 22 zł
   *(albo 2–3 szt. na zapas — bo wycofywany)*
2. **`TL431(0.5%)` TO-92** — 5 szt. z **Micros** (Kraków), 3 zł
   *(albo `TL431BCDBZR` SOT-23 z Allegro, 8 zł, jeśli wolisz SMD)*
3. **Reszta BOM-u** — jeden koszyk w **TME**
4. **Dobij Farnell do 199 zł** — dorzuć wszystko, co w TME drogo, i masz
   darmową dostawę

**Nie kupuj:** modułów ACC z Allegro/AliExpress (0–600 mA) — nie mają APC
i nie mają noty. Nie kupuj iC-WK z Allegro — tam prawie na pewno są podróbki.

---

## 6. CZEGO NADAL NIE WIEM

| # | Pytanie | Jak sprawdzić |
|---|---|---|
| 1 | Czy Mouser PL ma **iC-WK** (a nie tylko iC-NZN) | Wejść na mouser.pl i wpisać „iC-WK" |
| 2 | Czy Farnell PL ma iC-WK **na stanie** (a nie „6 tygodni") | Sprawdzić na pl.farnell.com, nr `2011658` |
| 3 | Czy **iCSY WK1D** ma te same 5 pinów co WK2D | Poprosić iC-Haus o notę modułu WK1D |
| 4 | Czy TME sprowadzi iC-WK na zamówienie | Formularz „produkt spoza oferty" na tme.pl |
| 5 | Czy Micros sprzedaje osobom prywatnym | Zapytać: sales@micros.com.pl, tel. +48 12 636 95 66 |
