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
| — | `X6` | `PinHeader_1x02` → **`PinHeader_1x04`** | THT 2,54 | 1 = anoda lasera (= `VCC5`), 2 = katoda (`LASER_K`), 3 = fotodioda (`PD_MON`), 4 = `GND` |

Uwaga o liczeniu: wierszy tabeli jest **12**, ale nowych refdes **14** — wiersze 8 i 9
zawierają po dwa elementy (`R_REF1`+`R_REF2`). `X6` to istniejący
refdes (zmiana symbolu 1x02 → 1x04, liczba się nie zmienia), a `Q3` to zmiana nazwy
`Q1`, nie nowy element.

`Q3` = dotychczasowy `Q1` (zmiana nazwy, nie elementu). `K1` bez zmian, ale
łańcuch powrotu dopisany wprost: **`X6.2 → K1.1 (COM) → K1.3 (NO) → Q2.drain →
Q2.source → R_SENSE → GND`**.

## 2. Nowe i zmienione sieci — stan ZMIERZONY (nie plan)

**NETS 38 → 47: +11 dodanych, −2 usunięte.** To jest liczba z importu, nie szacunek.

Dodane (11), z pełną listą pinów:

| sieć | piny | rola |
|---|---|---|
| `LASER_K` | `X6.2`, `K1.1` | katoda lasera do styku COM przekaźnika |
| `LASER_SW` | `K1.3`, `Q2.3` | styk NO → dren `Q2` (tego węzła plan nie nazywał) |
| `SENSE_TOP` | `Q2.2`, `R_SENSE1.1`, `U4.2` | źródło `Q2` + wejście odejmujące pętli |
| `SENSE_MID` | `R_SENSE1.2`, `R_SENSE2.1` | środek 2 × 15 Ω (30 Ω szeregowo) |
| `U4_OUT` | `U4.1`, `R_G2.1` | wyjście wzmacniacza błędu |
| `GATE2` | `R_G2.2`, `Q2.1` | druga strona `R_G2` = bramka `Q2` |
| `REF_GATE` | `Q3.3`, `Q4.1`, `R_PU_Q4.2` | dren klucza EN + bramka `Q4` + pull-up |
| `REF_SUP` | `Q4.3`, `R_FEED.1` | dren klucza high-side → `R_FEED` |
| `REF_2V5` | `R_FEED.2`, `D6.1`, `R_REF1.1` | katoda TL431 = 2,495 V |
| `REF_1V25` | `D6.2`, `R_REF1.2`, `R_REF2.1`, `U4.3`, `C_REF.1` | 1,2475 V do wejścia nieodwracającego |
| `PD_MON` | `X6.3`, `R_PD.1`, `X1.13` | fotodioda monitorująca → ADC1 (VN, GPIO39) |

Usunięte (2): `LASER_DRV` (dren klucza EN nie steruje już `X6.1`), `LASER_RET`
(ta sama para pinów, nowa nazwa `LASER_K`). 38 + 11 − 2 = **47**.

**Dwie nazwy z wcześniejszego planu nie są osobnymi sieciami** — są tym samym węzłem:

- `PD_AN` = `PD_MON` — fotodioda, `R_PD` i `X1.13` leżą na jednym węźle; dwie nazwy
  dla jednego połączenia to duplikat, nie sieć.
- `LASER_AN` = `VCC5` — anoda lasera siedzi na szynie +5 V (`X6.1`), a interlock
  jest w powrocie (`LASER_K` → `K1`), więc osobnej nazwy nie ma.

Zmienione istniejące (bez zmiany liczby sieci): `LASER_G` (`Q1.1`→`Q3.1`),
`GND` (`Q1.2`→`Q3.2`; **`K1.3` wychodzi** do `LASER_SW`; dochodzą `U4.4`, `U4.5`,
`U4.6`, `D6.3`, `R_REF2.2`, `C_REF.2`, `R_SENSE2.2`, `R_PD.2`, `X6.4`),
`VCC5` (dochodzą `Q4.2`, `R_PU_Q4.1`, `U4.8`, `X6.1`).

**Dlaczego 47, a nie 45 — rozliczenie różnicy wobec planu z v19:** plan liczył 7 nazw
i nie przewidział `REF_SUP` (dren `Q4` + `R_FEED`), `REF_2V5` (katoda TL431 to inny
węzeł niż 1,2475 V), `SENSE_MID` (środek dwóch rezystorów), `U4_OUT`, `GATE2`
(dwie strony `R_G2`) i `LASER_SW`. Decyzja użytkownika (v20): **47 zostaje** —
redukcja przez jeden rezystor 30 Ω skasowałaby `SENSE_MID`, ale zamieniła 36 %
zapasu mocy w awarii na 72 %. Liczymy zapas, nie sieci.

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
2. `X6` = `PinHeader_1x04_P2.54mm_Vertical`; `X1.13` poza `NC_PINS`, a **`U4.7`
   (nieużywane wyjście `U4B`) w `NC_PINS`** → NC_PINS **15** (15 − 1 + 1).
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
