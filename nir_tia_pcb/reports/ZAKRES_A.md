# Zakres A — zamówienie na netlistę (nie wykonane, czeka na „robimy A")

Ten plik **nie zmienia `design.py`**. To lista zmian do wykonania w rundzie A,
z uzasadnieniami, które mają wejść do `design.py` jako komentarze — żeby za pół
roku nie trzeba było szukać „dlaczego 2512" w mailach.

## 1. Elementy dołożone (**12 pozycji tabeli = 13 nowych refdes** + zmiana obudowy X6)

| # | Ref | Wartość / typ | Obudowa | Funkcja |
|---|---|---|---|---|
| 1 | `U4` | LMC6482AIN/NOPB | SOIC-8 | U4A = pętla prądowa; U4B nieużywany, wejścia do GND |
| 2 | `Q2` | 2N7002 **Nexperia** | SOT-23 | wykonawczy pętli, bramka przez 100 Ω |
| 3 | `Q4` | **AO3401A** | SOT-23 | klucz high-side zasilania sieci odniesienia |
| 4 | `D6` | TL431BIDBZR | SOT-23 | odniesienie 2,495 V (gradacja B, ±0,5 %) |
| 5 | `R_FEED` | 680 Ω | 0805 | Ika 2,44 mA — NIE zwiększać dzielnika 1 kΩ/1 kΩ |
| 6 | `R_SENSE1` | 15 Ω | **2512** | połówka 30 Ω; patrz §3 |
| 7 | `R_SENSE2` | 15 Ω | **2512** | druga połówka |
| 8 | `R_REF1`, `R_REF2` | 2 × 1 kΩ | 0805 | dzielnik 2,495 V → 1,2475 V |
| 9 | `R_PU_Q4` | 100 kΩ | 0805 | **jedyny** rezystor bramki Q4 (pull-up do +5 V) |
| 10 | `C_REF` | 100 nF | 0805 | filtracja węzła odniesienia |
| 11 | `R_G2` | 100 Ω | 0805 | bramka Q2 |
| 12 | `R_PD` | 10 kΩ | 0805 | fotodioda PD → GND; węzeł `PD_MON` 1,0 V → `X1.13` (opcjonalny pad `TP1` — decyzja D-1) |
| — | `X6` | `PinHeader_1x02` → **`PinHeader_1x04`** | THT 2,54 | 1 = LASER_AN, 2 = LASER_K, 3 = PD_AN, 4 = GND |

Uwaga o liczeniu: wierszy tabeli jest **12**, ale nowych refdes **14** — wiersze 8 i 9
zawierają po dwa elementy (`R_REF1`+`R_REF2`). `X6` to istniejący
refdes (zmiana symbolu 1x02 → 1x04, liczba się nie zmienia), a `Q3` to zmiana nazwy
`Q1`, nie nowy element.

`Q3` = dotychczasowy `Q1` (zmiana nazwy, nie elementu). `K1` bez zmian, ale
łańcuch powrotu dopisany wprost: **`X6.2 → K1.1 (COM) → K1.3 (NO) → Q2.drain →
Q2.source → R_SENSE → GND`**.

## 2. Nowe i zmienione sieci

`REF_1V25`, `SENSE_TOP`, `PD_AN`, `PD_MON`, `REF_GATE`, `LASER_AN`, `LASER_K` — **7 nowych**,
czyli NETS 38 + 7 = **45** (szacunek; wynik z importu).

KOREKTA PODWÓJNA (moja własna, runda v18): w v17 listowałem tu **8 nazw, w tym `TP1`**,
i w tym samym akapicie pisałem „7 nowych / 45". Lista była niespójna z liczbą — słusznie
wychwycone. Ale rozstrzygnięcie jest inne niż „46": **`TP1` nie jest siecią.**
`git grep -n "TP1" -- tools/design.py` → exit 1; `grep -n "TestPoint"` → exit 1; w płytce
0 wystąpień. `TP1` to albo etykieta węzła `PD_MON`, albo lutowany pad — i to jest
decyzja użytkownika (§6, decyzja D-1). Siecią pozostaje `PD_MON`, więc **45**, a nie 46.

`LASER_DRV` i `LASER_RET` **już istnieją** i nie dochodzą — zmienia się tylko lista węzłów:

```
$ git grep -n "LASER_DRV\|LASER_RET" -- tools/design.py
151:    "LASER_DRV": ["Q1.3", "X6.1"],
152:    "LASER_RET": ["X6.2", "K1.1"],
```

W A ich przypisania się zmieniają (łańcuch przez K1 i Q2), ale nazwy zostają → 45, nie 46.
`X1.13` dotąd w `NC_PINS` — **wychodzi z listy NC** i wchodzi do `PD_MON`.

## 3. Uzasadnienia, które MUSZĄ być komentarzami w `design.py`

**R_sense 2 × 15 Ω w 2512 — powód jest awarią, nie pracą normalną.**
Praca normalna: I = 41,58 mA → P = I²·R = 51,9 mW razem, **26 mW na rezystor**
(0805 wystarcza). Przypadek obliczeniowy: **zwarcie Q2** → I = 109,7 mA
(samouzgadnianie: I = (5 − Vf)/30, Vf = 1,491 + 0,0033·(I − 44 mA) → Vf = 1,708 V)
→ **361 mW razem, 181 mW na rezystor**: 0805 (125 mW) = 145 % → przerwany;
1206 (250 mW) = 72 % → wystarcza; **2512 (500 mW) = 36 % → wybrane jako zapas.**

**Q2 = Nexperia, nie onsemi.** ID przy zwarciu Q2 = 109,7 mA; ID max: Nexperia
300 mA (37 %), Diodes 170 mA (65 %), **onsemi 115 mA (95 % — bez zapasu)**.
Najtańszy w TME jest onsemi — dlatego ten komentarz jest obowiązkowy.

**PD bez bufora.** `PD → 10 kΩ → TP1`, 0,10 mA @ 25 mW (nota str. 2) → 1,0 V;
`U4B` nieużywany (wejścia do GND). Ścieżka `TP1 → X1.13` (VN = GPIO39 = ADC1_CH3).

**Interlock.** `EN (GPIO19)` dopiero ≥ 15 ms po potwierdzeniu zamknięcia `K1`
(K1: Operation 10 ms max, Songle). U4 zasilany z VCC5 bezwarunkowo.

## 4. Kryteria odbioru rundy A

1. `import design` → **dokładne** COMPONENTS / PLACEMENT / NETS / NC_PINS
   (bez „~65 / ~46" — szacunek nie jest wynikiem). Stan obecny zmierzony:
   COMPONENTS **54**, PLACEMENT **54**, NETS **38**, NC_PINS **15**.
   **WYNIK ZMIERZONY po A (14.12, runda v19): COMPONENTS 67 · PLACEMENT 67 ·
   NETS 47 · NC_PINS 15.** Szczegóły i rozliczenie różnicy wobec planu:
   `reports/WYNIK_A.md`. Kolizji nazw brak — żaden z 13 refdes nie występował
   w dawnych 54 pozycjach.
2. `X6` = `PinHeader_1x04_P2.54mm_Vertical`; `X1.13` poza `NC_PINS` (15 → 14).
3. Każdy z **13 nowych refdes** ma pozycję w `COMPONENTS` **i** w `PLACEMENT`:
   `U4, Q2, Q4, D6, R_FEED, R_SENSE1, R_SENSE2, R_REF1, R_REF2, R_PU_Q4, C_REF,
   R_G2, R_PD`. **`Q3` NIE jest na tej liście** — to zmiana nazwy `Q1`, nie nowy
   element (`Q1` znika z modelu, `Q3` wchodzi na jego miejsce). **`R_PD_EN` skreślony**
   decyzją użytkownika (v19): bramka `Q3` ma już pull-down `R16` 100 kΩ, a dwa
   rezystory 100 kΩ dałyby dzielnik 100k/100k → `Vg` = 2,5 V → `Vgs` = −2,5 V →
   AO3401A (Vth max −1,3 V) **otwarty przy LOW** — błąd projektowy, nie wybór.
4. `kicad_pcb` nietknięty do zatwierdzenia schematu: md5
   `2d12ac47b8e2094cfcd63983ffb554cc`.
5. DRC 0/0 i reroute — **dopiero po** zatwierdzeniu schematu, nie w tej rundzie.
6. Gerbery — dopiero po jawnym „tak" użytkownika.

## 5. Czego runda A NIE robi

Nie rysuje płytki, nie rusza `NIR_TIA_DRAFT_30PIN.kicad_pcb`, nie generuje
Gerberów, nie zmienia PDF-u poza ewentualnym aneksem, nie kupuje nic.

## 6. Decyzje użytkownika — nie rozstrzygam ich sam (3.3)

**D-1. `TP1`: etykieta węzła czy lutowany pad?**
- (a) **etykieta** — `TP1` nie jest refdes, węzeł nazywa się `PD_MON`, pomiar przez `X1.13`
  na złączu. COMPONENTS **67**, PLACEMENT **67**, BOM bez zmian, płytka bez zmian.
- (b) **pad pomiarowy** — `TP1` = 15. refdes, obudowa `TestPoint:TestPoint_Pad_D1.0mm`,
  wpis w `COMPONENTS` i `PLACEMENT`. COMPONENTS **68**, BOM +1 pozycja, potrzeba miejsca
  na płytce (do ustalenia przy routingu).

Konsekwencja dla tekstu: przy (a) zdanie „TP1 to punkt testowy" w
`PROPOZYCJA_sterownik.md:309` trzeba zmienić na „węzeł `PD_MON`, dostępny na `X1.13`";
przy (b) zostaje i dochodzi refdes. Dziś w `design.py` nie ma ani jednego, ani drugiego —
stan jest niespójny z oboma wariantami i tak czy tak wymaga zapisu.

**D-2. „robimy A"** — od użytkownika. Do tego czasu `design.py` nietknięty.
