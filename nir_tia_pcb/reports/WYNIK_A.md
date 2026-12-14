# Runda A — wynik zmierzony (14.12.2026)

Wszystko poniżej pochodzi z `import design` na pliku po zmianach, nie z szacunku.
Płytka i PDF **nietknięte**.

## 1. Liczby

```
$ python3 -c "import design; print(len(design.COMPONENTS), len(design.PLACEMENT), len(design.NETS), len(design.NC_PINS))"
COMPONENTS 67   PLACEMENT 67   NETS 47   NC_PINS 15
$ python3 -c "import design; print(len(design.niepodlaczone()))"
0                      ← każdy pin jest w sieci albo w NC_PINS
$ python3 -c "import design; print(design.validate())"
[]                     ← zero błędów modelu
```

| parametr | przed A | plan (v19) | **zmierzone** | różnica |
|---|---|---|---|---|
| COMPONENTS | 54 | 67 | **67** | 0 |
| PLACEMENT | 54 | 67 | **67** | 0 |
| NETS | 38 | 45 | **47** | **+2** |
| NC_PINS | 15 | 14 | **15** | **+1** |

## 2. Dlaczego NETS = 47, a nie 45

Plan liczył 7 nowych nazw. Rzeczywistość: **+11 dodanych, −2 usunięte (zmiana nazwy)**.

Dodane (11): `LASER_K`, `LASER_SW`, `SENSE_TOP`, `SENSE_MID`, `U4_OUT`, `GATE2`,
`REF_GATE`, `REF_SUP`, `REF_2V5`, `REF_1V25`, `PD_MON`.
Usunięte (2): `LASER_DRV` (dren klucza EN nie steruje już X6.1), `LASER_RET`
(ta sama para pinów, nowa nazwa `LASER_K`).
38 + 11 − 2 = **47**.

Pięć nazw, których plan nie przewidywał, i powód każdej:

| sieć | piny | dlaczego musi istnieć |
|---|---|---|
| `REF_SUP` | `Q4.3`, `R_FEED.1` | dren klucza high-side i rezystor zasilania TL431 to dwa piny — muszą mieć nazwę |
| `REF_2V5` | `R_FEED.2`, `D6.3`, `R_REF1.1` | katoda TL431 (2,495 V) to węzeł odniesienia — nie da się jej „przypisać” do 1,2475 V |
| `SENSE_MID` | `R_SENSE1.2`, `R_SENSE2.1` | 2 × 15 Ω **szeregowo** = 30 Ω; połączenie dwóch oporników to węzeł |
| `U4_OUT` | `U4.1`, `R_G2.1` | wyjście wzmacniacza i rezystor bramki |
| `GATE2` | `R_G2.2`, `Q2.1` | druga strona `R_G2` — bramka `Q2` |
| `LASER_SW` | `K1.3`, `Q2.3` | styk NO przekaźnika i dren `Q2` (plan zakładał ten łańcuch, ale go nie nazwał) |

Dwie nazwy z planu **zniknęły** jako osobne sieci, bo są tym samym węzłem:
`PD_AN` = `PD_MON` (fotodioda, `R_PD` i `X1.13` to jeden węzeł) oraz
`LASER_AN` = `VCC5` (anoda lasera jest na szynie +5 V, interlock siedzi w powrocie).

## 3. Nowe sieci — pełna lista pinów (do przepisania do schematu)

```
LASER_K    X6.2, K1.1
LASER_SW   K1.3, Q2.3
SENSE_TOP  Q2.2, R_SENSE1.1, U4.2
SENSE_MID  R_SENSE1.2, R_SENSE2.1
U4_OUT     U4.1, R_G2.1
GATE2      R_G2.2, Q2.1
REF_GATE   Q3.3, Q4.1, R_PU_Q4.2
REF_SUP    Q4.3, R_FEED.1
REF_2V5    R_FEED.2, D6.3, R_REF1.1
REF_1V25   D6.1, R_REF1.2, R_REF2.1, U4.3, C_REF.1
PD_MON     X6.3, R_PD.1, X1.13
```

Zmienione istniejące: `LASER_G` (`Q1.1`→`Q3.1`), `GND` (`Q1.2`→`Q3.2`; **`K1.3`
wychodzi** do `LASER_SW`; dochodzą `U4.4`, `U4.5`, `U4.6`, `D6.2`, `R_REF2.2`,
`C_REF.2`, `R_SENSE2.2`, `R_PD.2`, `X6.4`), `VCC5` (dochodzą `Q4.2`, `R_PU_Q4.1`,
`U4.8`, `X6.1`).

## 4. Dlaczego NC_PINS = 15, a nie 14

15 − 1 (`X1.13` wchodzi do `PD_MON`) = 14, ale dochodzi **`U4.7`** — wyjście
nieużywanego `U4B` (wejścia `U4.5`/`U4.6` są na `GND`). Pad bez sieci trzeba
wpisać jawnie, inaczej DRC zgłosi go jako niepodłączony.

## 5. Co jest PROWIZORYCZNE i wymaga decyzji przy routingu

13 nowych pozycji stoi w wolnym pasie `x 104–131, y 161–168` — czyli **45–55 mm
od `X6`**. To nie jest rozmieszczenie docelowe: prawy dolny obszar (przy `X6`, `K1`)
ma tylko 27 wolnych komórek 5 × 5 mm (`ANALIZA_MIEJSCA.md`). Przy routingu trzeba
przenieść `U4` + `Q2` + `R_SENSE1/2` blisko `X6` i skrócić pętlę `SENSE_TOP`
(kelvin) — inaczej pętla prądowa zbiera zakłócenia z toru lasera.

## 6. Czego runda A nie zrobiła (świadomie)

Nie ruszyła `NIR_TIA_DRAFT_30PIN.kicad_pcb` (md5 `2d12ac47…`), nie wygenerowała
Gerberów, nie przeliczyła PDF-a (md5 `3cc11ac2…`), nie zmieniła BOM-u cenowego.
Schemat do zatwierdzenia przez użytkownika — dopiero potem DRC i routing (4.2).
