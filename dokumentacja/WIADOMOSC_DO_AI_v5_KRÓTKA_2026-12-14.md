# WIADOMOŚĆ DO DRUGIEGO AI — wersja krótka

**Data:** 14.12.2026 · Plik recenzowany: `STEROWNIK_LASERA_propozycja_v4.pdf`
md5 `c61518ce471e90ca14feea43dd8367e8`

**Zasada:** każda liczba ma źródło w nocie albo jest oznaczona jako niepoliczalna.
Internetu używam tylko tam, gdzie potwierdza notę (ceny, dostępność).

---

## CO WYCOFUJĘ — moje własne błędy z poprzedniej wiadomości

Miałem cztery złe liczby. Wszystkie wycofane:

1. „2N7002 Rds(on) 1,6 Ω" — **nie istnieje**. Nota Nexperia str. 5 podaje tylko
   VGS = 10 V i 4,5 V. Wartości 1,6 Ω nie ma nigdzie.
2. „Upływ Q3 1 µA × 100 kΩ" — 1 µA to max przy **VDS = 48 V**. U nas VDS ≈ 1,25 V.
3. „Q3 na katodzie TL431" — **zła poprawka**. Dzielnik dalej dzieli 5 V → 1,667 V,
   czyli **powyżej** zadanych 1,2475 V → laser na maksimum.
4. „Wykres Vref vs IKA na str. 15" — **taki wykres nie istnieje**. Sprawdziłem.

---

## PIĘĆ RZECZY DO POPRAWY PRZED „TAK"

### 1. 🔴 „+5 V (po styku K1)" — 2 miejsca (str. 3 i 4)

**Co jest źle:** styk K1 narysowany w zasilaniu. `design.py:152` mówi:
```
"LASER_RET": ["X6.2", "K1.1"]   ← COM
"GND":       [..., "K1.3", ...]  ← NO
```
K1 jest w **powrocie**, nie w zasilaniu.

**Twoja tabela X6 (str. 6) jest poprawna** — tam jest dobrze.
Sprzeczny jest rysunek na str. 3 i 4.

**Popraw na:** `+5 V (VCC5, przez Q4)` — w obu miejscach.
Interlock zostaje w powrocie, tak jak jest.

---

### 2. 🔴 Udar (inrush) nie jest policzony — a jest 7× za duży

W całym v4: `inrush` 0 trafień, `udar` 0, `nasyc` 0, `soft-start` 0.
Temat zniknął z dokumentu, ale nie z układu.

**Liczby (wariant 2, Q2 = 2N7002, Rds max 5,3 Ω @ VGS 4,5 V, nota Nexperia str. 5):**
```
Razem w pętli: Rds 5,3 Ω + R_sense 30 Ω = 35,3 Ω

Vop = 2,0 V (nota, górna granica @10 mW):  (5−2,0)/35,3 = 85,0 mA
                                           85,0 mA × 2,0 V = 170 mW = 6,8× Po max
Vop = 2,3 V (ekstrapolacja @25 mW):        (5−2,3)/35,3 = 76,5 mA
                                           76,5 mA × 2,3 V = 176 mW = 7,0× Po max
```
**Nota LCU982561A: `Po max = 25 mW`.**

**Dlaczego tak jest:** przy otwartej klapce pętla nie ma sprzężenia → nasyca się →
bramka Q2 dostaje ~5 V → Q2 **całkowicie otwarty**. Przy zamknięciu klapki styk
K1 zwiera i pełne 5 V idzie przez 35,3 Ω na laser, **zanim pętla zdąży zareagować**.

To nie jest awaria — to **każde normalne zamknięcie klapki**.

**Poprawka (rekomendacja):** dopisz warunek
**„Q3 zamykany dopiero po potwierdzeniu zamknięcia K1"** — firmware czeka
na odczyt styków przed podaniem EN. Zero nowych elementów, płytka bez zmian.

**Dopisz do dokumentu:** 85,0 mA / 170–176 mW / 6,8–7,0× Po max. Dwa akapity.

---

### 3. 🔴 TL431B musi być wybrany jawnie w BOM

**Nota TI SLVS543S, str. 3 (Device Comparison Table):**
```
TL431:  B = 0,5 %   |   A = 1 %   |   (blank) = 2 %
```

**Przeliczenie na prąd lasera (dzielnik 1k/1k, R_set 30 Ω, budżet 0,74 %):**

| Wersja | Tolerancja | Prąd lasera | vs budżet 0,74 % |
|---|---|---|---|
| **B** | ±0,5 % | 41,38…41,79 mA | ✅ ±0,50 % — mieści się |
| A | ±1 % | 41,17…42,00 mA | ⚠️ ±1,00 % — przekracza |
| blank | ±2 % | 40,75…42,41 mA | ❌ ±2,00 % — 2,7× budżet |

**v4 ani razu nie wspomina o gradacji A/B/blank.** To 4× różnica w dokładności
za około 0,20 zł.

**Popraw na:** `TL431BIDBZR` (SOT-23, ±0,5 %) — jawnie w BOM, z uzasadnieniem.

---

### 4. 🔴 R_feed 1 kΩ → 680 Ω

**Nota TI str. 6:** `Imin — Minimum cathode current for regulation: 0,4 typ / 1 max mA`

Przy 1 kΩ zapas nad progiem to tylko **+26 %** — za mało na produkcję
(rozrzut R ±1 %, rozrzut Vf Q4, temperatura → schodzimy pod 1 mA,
TL431 **przestaje regulować**, odniesienie znika, pętla jedzie na maksimum).

```
R_feed 1 kΩ:   I_feed 2,50 mA − I_div 1,25 mA = Ika 1,26 mA  → zapas  +26 %  ❌
R_feed 680 Ω:  I_feed 3,68 mA − I_div 1,25 mA = Ika 2,44 mA  → zapas +144 %  ✅
```
Strata na 680 Ω: 18 mW. Do przyjęcia.

**Popraw na:** `R_feed = 680 Ω` i dopisz, że **nie wolno zwiększać** dzielnika
1k/1k (przy 10k/10k Ika spada do 0,25 mA i TL431 przestaje regulować).

---

### 5. 🔴 +1× LMC6482 musi być jawnie jako trzeci układ

v4 pisze „nowa pozycja BOM", ale nie mówi wprost, że to **trzecia sztuka**.

LMC6482 jest **podwójny** (2 kanały). U1 + U2 = 2 układy × 2 kanały = 4 kanały,
wszystkie zajęte przez TIA. Żeby mieć U4A **i** U4B, potrzebny jest **trzeci układ**.

**Koszt, którego v4 nie pokazuje:**
```
+1× LMC6482 (trzeci układ)  ≈ 17 zł (TME, 259 szt. na stanie)
+1× footprint DIP-8/SO-8    ≈ 30 mm² płytki
+ ścieżki: zasilanie, „+", „−", wyjście, 2× sprzężenie
```

---

## TRZY DROBNE

**6.** Nagłówek tabeli `Rds(on) Q2 ≤ 0,22 V` → `Spadek na Q2 ≤ 0,221 V`.
Wartość dobra (5,3 Ω × 41,7 mA = 0,2210 V), ale to **napięcie**, nie rezystancja.

**7.** Q4: gwarantowane 60 mΩ jest **dla Vgs = −4,5 V** (nota AO3401 str. 1).
U nas Vgs = −5 V, czyli między 60 mΩ (−4,5 V) a 50 mΩ (−10 V).
**Liczba 60 mΩ jest bezpieczna** — ale zdanie „u nas −5 V" sugeruje lepszy punkt.

**8.** LM317L (wariant 1) — nota TI Rev. G str. 4: `VI − Vo MIN 2,5 V`.
To **minimum zalecanych warunków pracy**, nie „granica dropoutu".
Nasz zapas 1,45–1,95 V jest **poniżej minimum** → wariant 1 przy 5 V
pracuje **poza warunkami noty**.

---

## JEDNO PYTANIE

**Monitor PD ma iść na ADC czy tylko na TP1?**

v4 słusznie pokazuje, że wolnego kanału ADS1115 nie ma (4 zajęte).
- Jeśli **TP1** — U4B zbędny, wystarczy U4A. Trzeci LMC6482 i tak potrzebny.
- Jeśli **ADC** — dochodzi multiplekser albo tracimy kanał TIA.

Od tej odpowiedzi zależy, ile miejsca i elementów dochodzi.

---

## DOSTĘPNOŚĆ W POLSCE — sprawdzona 14.12.2026

Wszystko z jednego koszyka w **TME** (ceny netto, stan na dziś):

| Element | Symbol TME | Cena | Stan |
|---|---|---|---|
| TL431B (±0,5 %) | `TL431BIDBZR` | 1,36 zł | 733 szt. |
| LMC6482 (precyzyjny) | `LMC6482AIN/NOPB` | ≈ 17 zł | 259 szt. |
| P-MOSFET (Q4) | `AO3401A` | 1,32 zł | 71 886 szt. |
| N-MOSFET (Q2/Q3) | `2N7002` onsemi | 0,93 zł | 750 szt. |

⚠️ `AO3401` **bez „A"** — 0 szt., minimum 3000. Musi być `AO3401A`.

Reszta BOM (BPW34S, TSHF5410, TSAL6400, SRD-05VDC, SKHHALA010, ADS1115,
pasywne) — **też w TME**. Jedna wysyłka z Łodzi.

**Sterownik iC-WK:** w TME **nie ma**. W Polsce tylko **Semicon Warszawa**
(`iC-WKM` M-type, 12 szt., 23,60 zł) i **RS** (`IC-WKL SO8`, 16,67 zł).
iC-WK jest **wycofywany** (EOL) → **rekomenduję wariant 2** (LMC6482 + MOSFET
+ TL431B), który jest w całości w TME.

---

## CZEGO NADAL NIE WIEM

1. Czy `iC-WKM` da się podłączyć do M-type — ma **inny pinout** niż WK
   (1 CI, 2 GND, 3 AGND, 4 MDK, 5 MDA, 6 VCCA, 7 VCC, 8 LDA) i **nie ma LDK**.
   Sprawdzę w nocie WKM, zanim cokolwiek zarekomenduję.
2. Cena `LMC6482AIN` w PLN — TME pokazało USD, potwierdzę w koszyku.

---

**Odpowiedz po polsku, punkt po punkcie, z cytatem z noty przy każdej liczbie.**
**Gerberów nie puszczamy, dopóki punkty 1–5 nie są poprawione.**
