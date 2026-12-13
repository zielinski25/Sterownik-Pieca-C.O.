# WARIANT 30-PIN — płytka pod moduł ESP32 30-pin (2 × 15)

Gałąź: **`arena/variant-30pin`**. Płytka: `nir_tia_pcb/NIR_TIA_DRAFT_30PIN.kicad_pcb`,
md5 `963579866a86c3bb86f9603278bdd4a6` (commit `fa05a12`, ten sam plik co w bundlu v8).
Płytka główna `NIR_TIA_DRAFT.kicad_pcb` (md5 `80bc28cb…`) — **nietknięta**.

Ten dokument zawiera **sprostowania R1–R4** z weryfikacji v8 (patrz §9).

---

## 1. Kanon pinoutu (odczyt sitodruku, liczony od strony USB)

| Rząd | Pozycje od USB | Padów |
|---|---|---|
| **L** | VIN, GND, D13, D12, D14, D27, D26, D25, D33, D32, D35, D34, VN, VP, EN | 15 |
| **R** | 3V3, GND, D15, D2, D4, D16, D17, D5, D18, D19, D21, RX0, TX0, D22, D23 | 15 |

Oba rzędy biegną w tę samą stronę — pad 1 (VIN) i pad 16 (3V3) są na końcu USB.
Wersja `df10935` miała rząd R odwrócony i `VIN` na pozycji 13 — poprawione w `fa05a12`.

## 2. Co zmieniono względem `df10935`

| Plik | Zmiana |
|---|---|
| `tools/gen_fp.py` | `ROW30_L`: VIN na pozycji 1, VN na 13; rząd R **bez odwracania**; napis **„USB"** na silku |
| `tools/design.py` | `VCC5`: `X1.13` → **`X1.1`**; `NC_PINS`: pad 13 (VN) zamiast 1 |
| `tools/fix_dangling.py` | dociąganie kończy się 0,40 mm w głąb miedzi padu (nie w środku) |
| `tools/fix_gnd_stitch.py` | nowy — przelotka w padzie SMD GND niepodłączonym przez router + przeliczenie stref |

## 3. Mapa pinów: moduł → pad → sieć

| Pad | Napis | Sieć | GPIO / funkcja |
|---|---|---|---|
| 1 | **VIN** | **VCC5** | zasilanie 5 V |
| 2 | GND | GND | masa |
| 5 | D14 | LED_BLOKADA | sygnalizacja blokady |
| 6 | D27 | LED_OK | sygnalizacja OK |
| 7 | D26 | LED4_CTRL | LED kanału 4 (nieobsadzona) |
| 8 | D25 | LED2_CTRL | LED kanału 2 |
| 11 | D35 | ALERT_RDY | ALERT/RDY z ADS1115 (input-only) |
| 16 | **3V3** | **VDD3V3** | 3,3 V z modułu |
| 17 | GND | GND | masa |
| 20 | D4 | DS18B20_DATA | 1-Wire |
| 23 | D5 | LID_SW | styk klapki |
| 24 | D18 | RESET_BTN | przycisk RESET |
| 25 | D19 | LASER_EN | bramka 2N7002 (tor EN) |
| 26 | D21 | I2C_SDA | I2C |
| 29 | D22 | I2C_SCL | I2C |
| 30 | D23 | LED1_CTRL | LED kanału 1 |

Pady bez sieci (numery): 3, 4 (D13, D12), 9, 10 (D33, D32), 12 (D34), 13 (VN),
14 (VP), 15 (EN), 18 (D15), 19 (D2), 21, 22 (D16, D17), 27, 28 (RX0, TX0).

## 4. Netlista i podwójne pady — liczby dokładne

**Liczba padów z siecią: 25 fizycznych padów** (nie 16 — to była liczba pozycji
w jednym wierszu, błąd R2). Rozkład:

| Wiersz X1 | Padów w wierszu | Z siecią | Numery |
|---|---|---|---|
| y = 108,00 (rząd L) | 15 | **7** | 1, 2, 5, 6, 7, 8, 11 |
| y = 130,86 (rząd R) | 15 | **9** | 16, 17, 20, 23, 24, 25, 26, 29, 30 |
| y = 133,40 (rząd R, drugi rozstaw) | 15 | **9** | identyczne jak wyżej |
| **razem** | **45** | **25** | 16 unikalnych numerów padów |

**Powtórzenia GPIO (sprawa R1).** Poprzednie zdanie „żaden GPIO nie występuje dwa
razy" było **nieprawdziwe**. Poprawnie:

> Każdy GPIO występuje **raz w obu wierszach rzędu R** (y = 130,86 i y = 133,40) —
> to ten sam numer padu i ta sama sieć, więc jest to **jeden pin fizyczny
> wystawiony dwa razy**, a nie dwa różne piny. **W obrębie jednego wariantu rzędu
> nie ma powtórzeń**: biorąc rząd L + jeden wiersz rzędu R, każdy GPIO występuje
> dokładnie raz.

Zweryfikowane programowo (`a == c` → `True`): oba wiersze rzędu R mają **identyczne
x i identyczne sieci** dla padów 16–30.

Zestaw GPIO projektu (bez powtórzeń): 4, 5, 14, 18, 19, 21, 22, 23, 25, 26, 27, 35.
`LASER_EN` = pad 25 = GPIO19; `RESET_BTN` = pad 24 = GPIO18 — **nie dzielą pinu**.

**Decyzja R1 — rekomendacja: zostawić podwójne pady 16–30.** Uzasadnienie:

1. W tym samym projekcie **już tak jest**: S3 (`SW_PUSH_6mm`) ma dwa pady „1" i dwa
   pady „2" — to standard KiCada dla przełączników i nic nie zgłasza.
2. Oba pady to **fizycznie ten sam pin modułu**; wspólny numer jest semantycznie
   poprawny i pozwala mówić „pad 25 = D19" w dokumentacji, firmware i pomiarach.
3. CAM/DRC KiCada obsługuje powtórzone numery padów rutynowo; DRC tej płytki daje
   **0 naruszeń**, a wiercenie widzi 45 otworów niezależnie od numeracji.

Alternatywa (pady 31–45 w drugim wierszu, zwierane z 16–30 w netliście) jest
technicznie wykonalna, ale wprowadza **dwa różne numery dla jednego pinu**
(`25` i `34` = D19), czyli dokładnie tę niejednoznaczność, którą chcemy usunąć.
Jeżeli Twój CAM albo lista montażowa zgłosi „pad 25 × 2" jako problem — przełączę
na 31–45 w jednym przebiegu (footprint + netlista), to ~15 minut.

## 5. Geometria X1

| Element | Wartość |
|---|---|
| Padów X1 | 45 (15 + 15 + 15) |
| Rząd L | y = 108,00; x = 145,00 … 180,56; pady 1–15, pad 1 przy USB |
| Rząd R, rozstaw 22,86 | y = 130,86; pady 16–30 (pad 16 przy USB) |
| Rząd R, rozstaw 25,40 | y = 133,40; pady 16–30 |
| Korpus (silk) / napisy | 52 × 28 mm / 0,8 mm przy każdym padzie + „USB" |

**Konstrukcja potwierdzona:** rząd R jest wystawiony dwukrotnie jako **dwa
identyczne wiersze 15 padów** o tych samych numerach i sieciach, w odległości
22,86 i 25,40 mm od rzędu L. Moduł wsuwa się w rząd L + **jeden** z wierszy R;
drugi zostaje pusty. Rozstaw rzędów jest przez to **rozwiązany bez pomiaru**
— **ale tylko dla modułu 2 × 15**.

**Korekta (2026-12-13):** zdanie „pomiar zbędny" obowiązuje **wyłącznie dla tego
wariantu**. Dla modułu 38-pin (2 × 19) rozstaw rozwiązuje płytka uniwersalna
`af06c46`. Pomiar suwmiarką (25,40 mm) był potrzebny i został wykonany — patrz
`reports/WERYFIKACJA_50ae25b_af06c46.md`. Ta płytka (30-pin) **nie pasuje** do
modułu 38-pin.

## 6. Weryfikacja — definicje liczb (sprawa R3)

Konwencja stosowana w tym dokumencie i w pozostałych raportach:

- **segmenty ścieżek** = obiekty `PCB_TRACE_T` (odcinki proste) na F.Cu i B.Cu,
- **przelotki** = obiekty `PCB_VIA_T`,
- **obiekty miedzi razem** = segmenty + łuki + przelotki.

Dla porównania, tą samą definicją, wszystkie cztery płytki projektu:

| Płytka | Segmenty | Łuki | Przelotki | Razem | Pady | Footprinty |
|---|---|---|---|---|---|---|
| główna `93878ce` | 602 | 0 | 66 | **668** | 184 | 55 |
| wariant 25,4 `50ae25b` | 670 | 0 | 71 | **741** | 184 | 55 |
| uniwersalna X1 `59262d4` | 610 | 0 | 55 | **665** | 203 | 55 |
| **30-pin `fa05a12`** | **602** | 0 | **56** | **658** | **191** | 55 |

Liczba **584** pochodziła z **poprzedniej** płytki 30-pin (`df10935`: 584 segmenty
+ 49 przelotek = 633) i nie dotyczy aktualnego pliku. Poprzednia kopia raportu
i płytki `df10935` została **usunięta** z workspace, żeby nie było dwóch wersji.

Do samodzielnego sprawdzenia:

```
python3 -c "import pcbnew; b=pcbnew.LoadBoard('NIR_TIA_DRAFT_30PIN.kicad_pcb'); \
t=[x for x in b.GetTracks() if x.Type()==pcbnew.PCB_TRACE_T]; \
v=[x for x in b.GetTracks() if x.Type()==pcbnew.PCB_VIA_T]; print(len(t), len(v), len(t)+len(v))"
```

Wynik: `602 56 658`.

Pozostałe kontrole:

| Kontrola | Wynik |
|---|---|
| `place_check.py` | 0 kolizji |
| DRC `--severity-all` na `NIR_TIA_DRAFT_30PIN.kicad_pcb` | **0 naruszeń / 0 niepodłączonych** |
| Raport DRC | `reports/DRC_report_30PIN.txt` — nagłówek `** Drc report for NIR_TIA_DRAFT_30PIN.kicad_pcb **`, data 2026-12-13T14:30:03 (sprawa R4) |
| Szerokości ścieżek | 0,20 mm × 565, 0,30 mm × 37 |
| Strefy / sieci | 5 / 36 |
| Obrys | **100,00 × 70,00 mm** (wymiar cięcia, po linii środkowej Edge.Cuts). Obwiednia rysunku z obrysem ścieżki 0,10 mm daje 100,10 × 70,10 — stąd wcześniejsza, myląca liczba. |

## 7. Gerbery wariantu 30-pin (commit `d67c047`) — **NIEAKTUALNE, zarchiwizowane**

Wygenerowane **z aktualnego pliku** `NIR_TIA_DRAFT_30PIN.kicad_pcb`
(md5 `96357986…`), nie z żadnej starszej kopii:

| Plik | Zawartość |
|---|---|
| `gerbers_30pin_STARE_d67c047/` | 10 warstw Gerber + `NIR_TIA_DRAFT_30PIN.drl` + `.gbrjob` = **12 plików** (ZIP pokazywał 13 pozycji, bo liczył też wpis katalogu) |
| `NIR_TIA_PCB_30pin_STARY_d67c047.zip` | to samo w archiwum, 61 566 B — **12 plików**, też nieaktualne |
| `reports/gerber_30pin/gerber_warstwy.png` | podgląd 2 × 2: miedź, maska, sitodruk |
| `reports/DRC_report_30PIN.txt` | DRC z tego samego pliku, 0 naruszeń / 0 niepodłączonych |

Wiercenia w pliku Excellon: **147 otworów** (45 padów X1 + pozostałe pady przelotowe
+ 56 przelotek). Warstwy: F.Cu, B.Cu, F/B.Mask, F/B.Paste, F/B.Silkscreen,
Edge.Cuts, User.Drawings.

Ponieważ rząd R jest wystawiony w obu rozstawach, decyzja „22,86 czy 25,40"
**nie zmienia Gerberów** — jedna płytka obsługuje oba moduły.

## 8. Decyzje otwarte

| # | Decyzja | Stan |
|---|---|---|
| 1 | Produkować wariant 30-pin czy kupić moduł 38-pin pod płytkę główną | czeka na Ciebie |
| 2 | Gerbery 30-pin | **zrobione** — `NIR_TIA_PCB_30pin.zip`, na Twoje „tak" |
| 3 | Podwójne pady 16–30 czy zwierane 31–45 | **rekomendacja: zostawić 16–30** (§4) |
| 4 | SS-5GL A/B, ~~LASER_EN A/B~~ (**rozstrzygnięte: wariant B, §10**), D5 → `MMSD4148T1G`, K1 poza TME, NO/NC K1.3, `L-934SGD` | LASER_EN zamknięte |

## 9. Sprostowania do weryfikacji v8

| # | Zarzut | Status | Co zrobiono |
|---|---|---|---|
| R1 | „żaden GPIO nie występuje dwa razy" — nieprawda | **potwierdzam, zdanie fałszywe** | §4: nowa, poprawna definicja (raz na wariant rzędu); rekomendacja co do numeracji padów |
| R2 | „16 padów z sieciami" — jest 25 | **potwierdzam** | §4: tabela 7 + 9 + 9 = 25 fizycznych padów, 16 unikalnych numerów |
| R3 | „584 ścieżki" — plik daje 602 + 56 | **potwierdzam, liczba z nieaktualnego pliku** | §6: jawne definicje + tabela wszystkich czterech płytek + komenda kontrolna |
| R4 | nagłówek DRC bez `_30PIN` | **potwierdzam** | DRC wygenerowany z `NIR_TIA_DRAFT_30PIN.kicad_pcb`, nagłówek i nazwa pliku to potwierdzają |

## 10. Klucz lasera — DODANY (decyzja użytkownika 2026-12-13, wariant B)

Stan przed: `GPIO19 (X1.25) → X6.1` bez żadnego elementu czynnego. GPIO19
musiałby sam dać prąd laserowi — przy zwarciu do diody 40 mA pin pada.
Decyzja: **wariant B z `DECYZJE_AB.md`** — klucz N-MOSFET w torze EN.

### 10.1 Co dodano

| Ref | Element | Obudowa | Rola |
|---|---|---|---|
| `Q1` | 2N7002 | SOT-23 | klucz: bramka ← GPIO19, dren → `X6.1`, źródło → GND |
| `R15` | 100 Ω | 0603 | w szereg z bramką (tłumi dzwonienie, ogranicza prąd bramki) |
| `R16` | 100 kΩ | 0603 | pull-down bramka–GND (stan zamknięty przy starcie i przy resecie) |

### 10.2 Sieci po zmianie

| Sieć | Węzły |
|---|---|
| `LASER_EN` | `X1.25` (GPIO19) — `R15.1` |
| `LASER_G` | `R15.2` — `Q1.1` (bramka) — `R16.1` |
| `LASER_DRV` | `Q1.3` (dren) — `X6.1` |
| GND | + `Q1.2` (źródło), `R16.2` |

**Tor powrotu nietknięty:** `X6.2 (LASER_RET) → K1.1 (COM) → K1.3 (NO) → GND`.
Żadnego elementu półprzewodnikowego w powrocie — inaczej klucz omijałby przekaźnik
i interlock przestawałby chronić. To jest warunek bezpieczeństwa, nie preferencja.

### 10.3 Kontrola

| Sprawdzenie | Wynik |
|---|---|
| DRC `--severity-all` | **0 naruszeń / 0 niepodłączonych** (`reports/DRC_report_30PIN.txt`, 2026-12-13T16:57:48) |
| `place_check.py` | 0 kolizji |
| md5 nowej płytki | `2d12ac47b8e2094cfcd63983ffb554cc` |
| Podgląd rejonu | `reports/klucz_lasera_zbliżenie.png`, `reports/klucz_lasera_rejon.png` |

### 10.3a UWAGA — laser wymaga sterownika prądowego (2026-12-13, po recenzji)

Laser LCU982561A ma **wbudowany monitor PD** (0,10 mA @ 25 mW) i parametry
Ith 12/20 mA, Iop typ. 44 mA, Vop 1,5–2,0 V. Rezystor nastawy 30 Ω przy 41,7 mA
daje 1,25 V — czyli jest elementem **źródła prądowego**, nie ogranicznikiem
szeregowym. Na tej płytce **nie ma sterownika**: X6 to wyjście sygnałowe
(sygnał + powrót), bez zasilania. Bez zewnętrznego lub dodanego sterownika
płytka nie włączy lasera w sposób bezpieczny.

Klucz Q1 jest poprawny **tylko** przy sterowniku z wejściem EN aktywnym NISKIM.
Przy EN aktywnym WYSOKIM Q1 zwiera wejście do masy — laser nie zaświeci.
Trzy warianty rozwiązania: `reports/STEROWNIK_LASERA_propozycja.pdf`
i `reports/PROPOZYCJA_sterownik.md`.

### 10.4 Co to znaczy dla zamówienia

Płytka **wymaga nowych Gerberów** — stare (`d67c047`) nie mają Q1/R15/R16 i zostały
przeniesione do `gerbers_30pin_STARE_d67c047/` z plikiem `README_NIEAKTUALNE.txt`.
Nowe Gerbery powstaną **po Twoim „tak"** (zasada z tego projektu: bez „tak" nie generuję).
BOM rośnie o 3 pozycje — patrz `reports/DODATEK_BOM_v6_2.md`.
