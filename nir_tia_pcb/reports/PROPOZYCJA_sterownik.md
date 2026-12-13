# Sterownik lasera — propozycja przed rysowaniem płytki

Data: 2026-12-10. Podstawa: nota LCU982561A Ver.02 (dane użytkownika) i dokumenty repo.
Schematy: `reports/STEROWNIK_LASERA_propozycja.pdf` (6 stron, z warstwą tekstową).

## 0. Trzy poprawki po recenzjach (moje błędy)

### 0.1 Przypadek 3a był niemożliwy na tej płytce — wycofany w tej formie

Napisałem „EN aktywne WYSOKIM → Q1 usunąć (lub zwora dren–źródło)”. **To nie mogło działać.**
Netlista (`design.py`, `1f6c2a1`):

```
LASER_EN  = X1.25 + R15.1          (to prąd bramki, nie sygnał na X6)
LASER_G   = R15.2 + Q1.1 + R16.1
LASER_DRV = Q1.3 + X6.1
```

**Nie ma sieci X1.25 → X6.1.** Skutki tego, co proponowałem:

| Co napisałem | Co by się stało |
|---|---|
| usunąć Q1 | X6.1 zostaje wiszący (tylko pad). Przy pull-upie EN w module — EN zawsze wysoki, czyli **laser uzbrojony bez komendy** (klasa 3B, nie do przyjęcia) |
| zwora dren–źródło | X6.1 na stałe do masy → **laser nigdy nie świeci** |

**Poprawnie** — i to jest nowa netlista, nie „mała zmiana”:

```
X1.25 (GPIO19) → R15 100 Ω → X6.1     (sieć przeniesiona z bramki na złącze)
R16 100 kΩ z X6.1 do GND              (pull-down: przy resecie EN = 0)
Q1 usunięty
```

To wymaga reroute dwóch odcinków i nowej rewizji płytki. Opis 3a w PDF (str. 4) jest już
przepisany w tej wersji.

### 0.2 Wariant 2 używał U4, którego nie ma w BOM

Napisałem „U4A/U4B LMC6482”. Sprawdzenie repo:

- `U1`, `U2` = LMC6482AIN — **wszystkie 4 kanały zajęte przez TIA**;
- `U3` = ADS1115;
- `grep '"U4"' tools/design.py` → **0 trafień. U4 nie istnieje.**

**Wariant 2 wymaga nowego wzmacniacza** = nowa pozycja BOM, nowe miejsce na płytce, nowe
ścieżki (wejście „−” z R_sense jest bardzo czułe — musi być krótkie i ekranowane masą).
Dopisałem też sprawdzenie stabilności pętli z Ciss bramki Q2 przy GBW 1,5 MHz.

Pozostałe poprawki z recenzji: dzielnik TL431 **1 kΩ / 1 kΩ** (Ika = 1,25 mA ≥ 1 mA;
10 kΩ/10 kΩ dawało 0,125 mA — za mało), 1N4148 **antyrownolegle** do lasera,
386 mW wymaga ~12 V (nowe wejście 6–9 V = nowe złącze), Vop przy 25 mW realnie 1,8–2,3 V.

### 0.3 Warianty 1 i 2 nie miały wejścia włączającego — to był realny błąd

Opisywały **źródło prądowe**, a nie sterownik z wejściem włączającym. Po podaniu 5 V laser
dostawał 41,7 mA bez żadnej komendy — dokładnie ten sam zarzut, który sam stawiam dla
przypadku 3a. Płytka af67f82 celowo trzyma bramkę Q1 na masie (R16), żeby przy resecie
ESP32 laser był wyłączony; warianty 1 i 2 tego nie odtwarzały.

**Poprawka: Q1 nie znika — przenosi się z toru sygnału na tor włączenia.**
Elementy zostają te same (2N7002 + 100 Ω + 100 kΩ), zmienia się tylko węzeł drenu:

```
GPIO19 (X1.25) → R15 100 Ω → bramka Q3 (2N7002)
R16 100 kΩ  bramka Q3 – GND        (pull-down: przy resecie Q3 zamknięty)
Q3: źródło → GND,  dren → WĘZEŁ EN
```

| GPIO19 | Q3 | węzeł EN | Laser |
|---|---|---|---|
| HIGH (komenda) | otwarty | 1,2475 V na „+” U4 | świeci 41,7 mA |
| LOW | zamknięty | 0 V | wyłączony |
| Z (reset, rozruch) | zamknięty (R16) | 0 V | wyłączony |

**Gdzie wpiąć węzeł EN:**
- **wariant 2:** Q3 **szeregowo w torze odniesienia 1,2475 V**, przed wejściem „+” U4, plus
  drugi **100 kΩ z „+” U4 do GND** (bez niego wejście wisi, gdy Q3 zamknięty). Błąd od
  obciążenia dzielnika: 1,2475 × 100k/100,5k = **1,2413 V** → 41,38 mA zamiast 41,58 mA,
  czyli −0,2 mA (−0,5 %) — do przyjęcia, ale trzeba o tym wiedzieć.
- **wariant 1:** LM317 nie ma wyprowadzenia EN, więc klucz musi siedzieć w zasilaniu:
  **P-MOSFET Q4 (np. AO3401)** między +5 V a IN LM317, bramka przez **100 kΩ do +5 V**
  (domyślnie zamknięty), a dren Q3 ściąga bramkę do masy. Koszt: +1 P-MOSFET i +1 100 kΩ,
  a spadek na Q4 zmniejsza i tak cienki zapas 1,45–1,95 V.
- **wariant 3 (moduł):** bez zmian — EN obsługuje Q1 jak dotąd (przypadek 3b).

**Czego nie robię: „dren Q3 → bramka Q2”.** Ta wersja daje odwrotną polaryzację:
GPIO19 = HIGH zwiera bramkę Q2 do masy → laser WYŁĄCZONY, a przy resecie (GPIO19 = Z,
R16 trzyma bramkę Q3 na masie) Q3 jest otwarty, więc pętla U4 sama wysteruje Q2 → laser
WŁĄCZONY. Dlatego dren Q3 odcina samo ODNIESIENIE, a nie wyjście wzmacniacza.

**Netlista i BOM:** Q3 zajmuje miejsce i footprint dotychczasowego Q1; zmienia się tylko
sieć drenu (dziś Q1.3 → X6.1 `LASER_DRV`, po zmianie Q1.3 → węzeł EN). X6.1 przestaje być
wejściem EN, a staje się wyjściem prądu lasera (anoda) — X6 2 → 4 piny. Wariant 2: +1 rezystor
100 kΩ; wariant 1: +P-MOSFET i +100 kΩ.

## 1. Korekta wcześniejszego błędu: „goła dioda”

Napisałem, że laser to „goła dioda (41,7 mA)”. **To nieprawda.** LCU982561A to dioda
w obudowie TO-18 z **wbudowaną fotodiodą monitorującą** i okienkiem z soczewką —
przeznaczona do pracy w pętli sprzężenia ze sterownikiem. Bez ograniczenia prądu
przekracza próg 12–20 mA i ulega zniszczeniu w milisekundach.

Co gorsza: **to samo jest w tym repo** i nie sprawdziłem tego przed dodaniem Q1.

| Dokument | Zapis |
|---|---|
| `dokumentacja/JAK_POPRAWIĆ_BŁĄD_POMIARU.md` | „Ta fotodioda **jest już w laserze** — wystarczy rezystor” |
| `dokumentacja/PROWENIENCJA_LICZB.md` | monitor PD 0,10 mA @ 25 mW; Ith 12/20 mA; Iop typ. 44 mA |
| `dokumentacja/PLAN_BUDOWY.md` | „386 mW na LM317, laser 23 mW — zimny” (to ~12 V, przy 5 V się nie zgadza) |

## 2. Rachunek, który rozstrzyga (potwierdzam Twój)

```
41,7 mA × 30 Ω = 1,251 V
```

1,25 V to typowe napięcie odniesienia źródła prądowego (LM317, TL431 przez 2).
Czyli **30 Ω jest rezystorem NASTAWY**, a nie ogranicznikiem szeregowym.
Gdyby był ogranicznikiem: (5 V − 2 V) / 30 Ω = 100 mA — prawie dwa razy więcej niż
Iop max 55 mA, dioda padłaby natychmiast.

`PLAN_BUDOWY.md` wprost wspomina **LM317** przy chłodzeniu lasera — sterownik był w planie,
tylko nie trafił ani do `design.py`, ani do BOM.

## 3. Stan faktyczny płytki af67f82

- jest: `X1.25 (GPIO19) → R15 100 Ω → bramka Q1 (2N7002) → X6.1`, R16 100 kΩ pull-down;
- jest: interlock `X6.2 → K1.1 (COM) → K1.3 (NO) → GND`;
- **nie ma**: żadnego elementu ustalającego prąd lasera;
- **X6 to złącze sygnałowe** — 2 piny, bez zasilania.

Stąd: „X6 bez zdefiniowanego sterownika to złącze donikąd” — zgoda.

## 4. Trzy drogi (schematy na str. 2–4 PDF)

### Wariant 1 — LM317 jako źródło prądowe (zgodny z PLAN_BUDOWY)

`+5 V → Q4 (P-MOSFET, klucz) → IN LM317; OUT → R_set 30 Ω → ADJ; ADJ → anoda lasera; katoda → GND`
Klucz: Q4 bramka przez 100 kΩ do +5 V (zamknięty domyślnie), dren Q3 ściąga bramkę do masy.

| Wielkość | Wartość |
|---|---|
| Prąd | 1,25 V / 30 Ω = **41,7 mA** |
| Moc w R_set | 52 mW (2 × 15 Ω 0805 0,25 W wystarczy) |
| Napięcie na laserze | **1,8–2,3 V przy 25 mW** (1,5–2,0 V z noty dotyczy 10 mW) |
| Napięcie wyjściowe | 3,05–3,55 V |
| **Zapas do 5 V** | **1,45–1,95 V — PONIŻEJ dropoutu LM317 (2–2,5 V)** |
| Moc w LM317 | 73–94 mW, bez radiatora |

Wniosek: wariant 1 z 5 V **nie utrzyma** 41,7 mA w sposób gwarantowany. Wyjścia:
(a) osobne wejście 6–9 V (nowe złącze, nowa płytka), (b) wariant 2.

Zabezpieczenie: **1N4148 antyrownolegle do lasera** (anoda do GND, katoda do węzła ADJ).
Wersja „katodą do +5 V” byłaby zawsze zaporowa — niczego nie chroni.

### Wariant 2 — wzmacniacz + MOSFET (rekomendacja, ale nowa rewizja)

`+5 V → laser → dren Q2; źródło Q2 → R_sense 30 Ω → GND;`
`U4A porównuje spadek na R_sense z 1,2475 V (TL431 + dzielnik 1 kΩ/1 kΩ) i steruje bramką przez 100 Ω`
`Q3 szeregowo w torze odniesienia (węzeł EN) + 100 kΩ z „+” U4 do GND — klucz z GPIO19`

| Zaleta | Wada |
|---|---|
| dropout 0,3–0,5 V — 5 V wystarcza z zapasem | **U4 to NOWA pozycja BOM** — brak wolnego kanału w U1/U2 |
| 2 piny X6 wystarczą | nowe miejsce i ścieżki (wejście „−” czułe) |
| pętla może domknąć się na monitor PD | nastawa przy pierwszym uruchomieniu |
| monitor PD 0,10 mA × 10 kΩ = **1,0 V** → TP1 (pomiar zewnętrzny) | trzeba sprawdzić stabilność pętli z Ciss Q2 (GBW 1,5 MHz) |

**Wymagania wobec płytki:** nowy wzmacniacz (1 szt.), TL431 (1 szt.), 2 × 1 kΩ, R_sense 30 Ω,
100 nF, Q2 2N7002, +1 rezystor 100 Ω w bramce. To nie jest „drobna korekta”.

### Monitor PD a ADC — „wolnego wejścia” nie ma

ADS1115 ma dokładnie **4 kanały i wszystkie są zajęte**: AIN1 = U3.7, AIN2 = U3.8, AIN3 = U3.9,
AIN4 = U3.10. Zdanie „lub wolne wejście ADC” **usuwam — było nieprawdziwe**.

Realne opcje: (a) TP1 i pomiar multimetrem przy uruchomieniu, (b) rezygnacja z jednego kanału
TIA, (c) multiplekser przed ADS1115, (d) osobny ADC na tej samej magistrali I²C. Przełączanie
MUX-em „tylko gdy laser zgaszony” (kalibracja dryftu) też wymaga (c) albo (b) — ADS1115 nie ma
dodatkowego wejścia. To decyzja projektowa, nie detal.

**Pinout monitora PD:** nota LCU982561A, którą mam, go **nie podaje**. TO-18 z monitor PD bywa
3-końcówkowy (wspólna katoda z laserem) albo 4-końcówkowy; schemat zakłada wspólną katodę na GND.
Przed płytką trzeba to potwierdzić z noty albo omomierzem na egzemplarzu.

### Wariant 3 — gotowy moduł zewnętrzny

Zależy od polaryzacji wejścia EN — **„klucz nie przeszkadza” to za mocne słowo**:

| Przypadek | Stan na płytce | Skutek |
|---|---|---|
| 3a. EN aktywne WYSOKIM | nie da się usunięciem Q1 | trzeba przełożyć sieć (patrz 0.1) |
| 3b. EN aktywne NISKIM | Q1 zostaje, jak jest | poprawnie: GPIO19 = HIGH → X6.1 do masy |
| 3c. nie wiadomo | zwora 3-pad „prosto / przez Q1” | jedna płytka obsłuży oba |

Uwaga: przy pull-upie 1 kΩ na wejściu EN płynie 5 mA przez dren Q1 — do przyjęcia,
ale trzeba znać wartość z noty modułu.

## 5. Co zrobiłem w dokumentach

- `reports/SCHEMAT_30PIN.pdf`, str. 1: „klucz nie przeszkadza” → zależy od polaryzacji EN;
- `reports/WARIANT_30PIN.md` §10: laser ma monitor PD i wymaga sterownika prądowego;
- ten dokument + 6 stron schematów (wersja po drugiej recenzji);
- **nowa strona 2 PDF**: klucz włączający Q3 na GPIO19 (warianty 1 i 2);
- wariant 2: usunięte „wolne wejście ADC” (4/4 kanały zajęte), dopisany pinout monitora PD;
- pytanie 5 rozszerzone o sposób wyprowadzenia monitora PD.

## 6. Pytania, bez których nie ruszam płytki

1. **Sterownik: gotowy moduł (jaki? nota/link) czy budowany na płytce?**
2. Jeśli moduł — **EN aktywne wysokim czy niskim? Jaki pull-up na wejściu?**
3. Jeśli na płytce — **wariant 1 (LM317) czy 2 (wzmacniacz + MOSFET)?**
4. **Zasilanie lasera: 5 V z płytki, czy osobne 6–9 V?**
5. **Monitor PD: (a) jak jest wyprowadzony — 3 czy 4 końcówki, wspólna katoda? (b) na TP1/punkt pomiarowy, na ADC czy niepodłączony?**

Do odpowiedzi: żadnych Gerberów, żadnych zmian w płytce `af67f82`, żadnych nowych pozycji w BOM.
