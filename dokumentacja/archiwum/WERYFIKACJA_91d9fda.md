# Weryfikacja `91d9fda` + bundle v17 + PDF v2

**Data:** 13.12.2026 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o`
**Źródła:** bundle `nir_tia_pcb_bundle_v17_91d9fda.bundle` (34 393 273 B, id `1CNcCoYPoHHF_4J1FuLLgxCKVC-6zpStE`),
`STEROWNIK_LASERA_propozycja_v2.pdf` (2 030 669 B, id `1wdWzmVlsZZklQ6O1Y4iED5S7RXRP8MsH`),
pliki repo na `91d9fda`, nota LCU982561A Ver. 02.

---

## 0. Co sprawdzone i potwierdzone

### 0.1 Zgodność plików

```
HEAD                     = 91d9fda8a91f55a67e84573361708b250c8f1ffa
bundle verify            = "The bundle records a complete history."
bundle na Drive          = 34 393 273 B          = zgłoszone 34 393 273 B   ✅
PDF na Drive             = 2 030 669 B
PDF w repo (91d9fda)     = 2 030 669 B
md5 PDF Drive            = 30e1998f924a30657cf694a2defe3f96
md5 PDF z git            = 30e1998f924a30657cf694a2defe3f96              ✅ identyczne
md5 płytki na HEAD       = 2d12ac47b8e2094cfcd63983ffb554cc  (bez zmian)   ✅
```

Ten sam plik leży na Drive i w repo — nie ma rozjazdu.

### 0.2 Błąd 3a — poprawiony prawidłowo

Poprzednia wersja mówiła „usunąć Q1, X6.1 podaje 3,3 V z GPIO19". Nowa (PDF str. 4 + `PROPOZYCJA_sterownik.md:26-34`):

```
X1.25 (GPIO19) → R15 100 Ω → X6.1     (sieć przeniesiona z bramki na złącze)
R16 100 kΩ z X6.1 do GND              (pull-down: przy resecie EN = 0)
Q1 usunięty

To jest NOWA NETLISTA i nowy reroute dwóch odcinków — nie zwora i nie „mała zmiana".
```

**To jest poprawne rozwiązanie.** R15 zostaje jako rezystor szeregowy na sygnale,
R16 pełni rolę pull-downu na EN, Q1 wypada. Sieć rzeczywiście musi powstać od nowa —
i dokument to mówi. W tabeli zmian jest teraz „nowa netlista: GPIO19 → R15 → X6.1 + R16
pull-down; Q1 out; reroute; DRC", a nie „mała zmiana". **Zamknięte.**

### 0.3 Błąd U4 — poprawiony prawidłowo

`PROPOZYCJA_sterownik.md:119` i PDF str. 3:

> „**U4 to NOWA pozycja BOM** — brak wolnego kanału w U1/U2"

Plus sprawdzenie stabilności pętli z Ciss Q2 przy GBW 1,5 MHz. **Zamknięte.**

### 0.4 Pozostałe poprawki — wszystkie trafione

| Poprawka | Weryfikacja |
|---|---|
| TL431 `1 kΩ / 1 kΩ` | `PROPOZYCJA:49,115`, PDF str.3 „1 kΩ / 1 kΩ: Ika 1,25 mA (minimum 1 mA)" ✅ |
| Sama 1,2475 V bez zmian | `1,2475 / 30 = 41,58 mA` — nadal poprawne ✅ |
| 1N4148 antyrównolegle | `PROPOZYCJA:109-110`, PDF str.3 „anoda do GND, katoda do węzła z laserem (góra)" ✅ |
| 386 mW ≈ 12 V | `PROPOZYCJA:66` „to ~12 V, przy 5 V się nie zgadza" ✅ |
| Vop 25 mW = 1,8–2,3 V | `PROPOZYCJA:101`, zapas 1,45–1,95 V < dropout ✅ |
| Data 2026-12-10 | PDF metadata `D:20261213191035Z` — utworzony 13.12, treść datowana 10.12 |
| Nachodzące komórki | str. 2, 3, 4, 5 sprawdzone wizualnie — tabele równe, nic nie nachodzi ✅ |

**Poprawki nie są kosmetyczne.** Wycięto wadliwą treść i wpisano prawdziwą, z zachowaniem
tego, co było dobre.

---

## 1. 🔴 NOWY BŁĄD KRYTYCZNY: warianty 1 i 2 nie mają wejścia sterującego

To nie jest zarzut do poprzedniej wersji — tego nikt nie zauważył, także ja.
Wynika z przebudowy 3a.

### Co pokazuje schemat

**Wariant 1** (`PROPOZYCJA:95`, PDF str. 2):
```
+5 V → IN LM317; OUT → R_set 30 Ω → ADJ; ADJ → anoda lasera; katoda → GND
```

**Wariant 2** (`PROPOZYCJA:114`, PDF str. 3):
```
+5 V → laser → dren Q2; źródło Q2 → R_sense 30 Ω → GND;
U4A porównuje spadek na R_sense z 1,2475 V i steruje bramką przez 100 Ω
```

**Sprawdzone: `grep GPIO19` w całym `PROPOZYCJA_sterownik.md` → 3 trafienia:**

```
:29   X1.25 (GPIO19) → R15 100 Ω → X6.1     ← tylko przypadek 3a
:84   X1.25 (GPIO19) → R15 → bramka Q1 → X6.1   ← opis stanu obecnego
:134  GPIO19 = HIGH → X6.1 do masy           ← tylko przypadek 3b
```

**W wariantach 1 i 2 nie ma ani jednego odwołania do GPIO19.**

### Dlaczego to jest krytyczne

Po przebudowie 3a **GPIO19 jest przeznaczony na X6.1** — dokument sam to ustala.
Jeśli wybierzesz wariant 1 albo 2, X6 jest twoim wyjściem na laser i GPIO19 go nie dotyka.
Wtedy **sterownik nie ma żadnego wejścia włączającego**:

| Wariant | Stan po resecie | Przez cały czas pracy |
|---|---|---|
| **1** — LM317 | X6 dostaje 3,05–3,55 V od razu | **laser świeci pełną mocą 41,7 mA** |
| **2** — U4 + Q2 | U4 bez zasilania → bramka Q2 = 0 V → Q2 zamknięty | **laser zgaszony (dobrze)** — ale po włączeniu zasilania **pętla od razu wymusza 41,7 mA**, bez komendy |

Dla wariantu 1 to **dokładnie ten sam problem, który dokument potępił w przypadku 3a**:
„laser uzbrojony bez komendy (klasa 3B, nie do przyjęcia)". Tym razem nie przez Q1,
ale przez brak klucza.

Do tego: przy resecie ESP32 pad X1.25 jest w stanie wysokiej impedancji. Obecny tor
(R15 + R16 100 kΩ) **celowo trzyma bramkę Q1 na masie** — po to, żeby przy resecie
laser był wyłączony. Żaden z wariantów 1/2 tego nie odtwarza.

### Co trzeba dopisać

**Klucz w zasilaniu lasera, sterowany z GPIO19.** Dla wariantu 2 wystarczy:

```
GPIO19 → R 100 Ω → bramka Q3 (2N7002) ; R 100 kΩ bramka–GND (pull-down przy resecie)
Q3: dren → brama Q2 / wejście EN U4 ; źródło → GND
```

Czyli Q1 **nie znika** — przenosi się z toru sygnału na tor zasilania. Rynek elementów
bez zmian (2N7002 + 100 Ω + 100 kΩ). Dla wariantu 1 trzeba klucza **high-side**
(P-MOSFET albo obcięcie przez EN samego LM317 — LM317 nie ma EN, więc P-MOSFET).

Bez tego wybór wariantu 1 daje płytkę, na której laser włącza się sam w chwili
podania 5 V. To trzeba rozstrzygnąć **przed** rysowaniem.

---

## 2. 🔴 NOWY BŁĄD: „wolne wejście ADC" nie istnieje

PDF str. 3: „1,0 V przy 25 mW → bufor U4B → **TP1 (lub wolne wejście ADC)**"

**Sprawdzone w `design.py` na `91d9fda`:**

```
"AIN1": ["R5.2", "U3.7"]     ← kanal 0
"AIN2": ["R6.2", "U3.8"]     ← kanal 1
"AIN3": ["R7.2", "U3.9"]     ← kanal 2
"AIN4": ["R8.2", "U3.10"]    ← kanal 3
```

**Wszystkie 4 kanały ADS1115 zajęte przez TIA.** Wolnego nie ma.

Sensowne wyjście, które nie wymaga nowego ADC: **TP1 jako punkt pomiarowy + firmware
przełącza multiplekser ADS1115** na TP1 wtedy, gdy laser jest wyłączony (kalibracja dryftu).
Wymaga to jednak **jednego dodatkowego wejścia multipleksera** — albo osobnego ADC,
albo rezygnacji z jednego kanału TIA. To decyzja projektowa, nie detal.

Zdanie „lub wolne wejście ADC" trzeba usunąć albo zamienić na konkret.

---

## 3. 🟡 Dwie mniejsze uwagi

### 3.1 Monitor PD podłączony do GND — trzeba potwierdzić wyprowadzenie

Schemat (PDF str. 3, sekcja „Monitor PD"):
```
PD → 10 kΩ → GND, odczep 1,0 V → bufor U4B → TP1
```

To zakłada, że **katoda monitor PD jest już w laserze połączona z GND** i że laser ma
**3 wyprowadzenia** (anoda LD, katoda LD, PD). Typowe TO-18 z monitor PD ma **4 wyprowadzenia**
albo 3 z wspólną katodą — a nota LCU982561A, którą mam, **nie podaje pinoutu**.

Zanim to wejdzie na płytkę: **potwierdzić pinout z noty albo omomierzem na egzemplarzu.**
Jeśli PD jest izolowane, potrzebny rezystor od katody PD do GND i pomiar różnicowy.
To pytanie 5 na liście („monitor PD: na złącze czy niepodłączony?") — ale trzeba je
rozszerzyć: **„i jak jest wyprowadzony?"**

### 3.2 PDF nadal bez warstwy tekstowej

5 stron, każda = 1 obraz, `get_text()` zwraca 0 znaków. To nie błąd merytoryczny,
ale przy każdej weryfikacji trzeba renderować do PNG i czytać wzrokiem.
Gdyby generator dopisywał tekst niewidoczny (render mode 3), weryfikacja byłaby
szybsza i pewniejsza.

### 3.3 Data w treści 2026-12-10, PDF utworzony 2026-12-13

Metadane: `creationDate D:20261213191035Z`. Treść datowana 10.12. Drobiazg,
ale przy łańcuchu wersji warto, żeby data w treści = data wydania.

---

## 4. Werdykt

| Element | Ocena |
|---|---|
| Zgodność bundle/PDF/płytka | ✅ wszystko się zgadza co do bajtu |
| Błąd 3a | ✅ **naprawiony prawidłowo** — nowa netlista, jawnie opisana |
| Błąd U4 | ✅ **naprawiony prawidłowo** — nowa pozycja BOM |
| TL431 1k/1k | ✅ poprawne, Ika 1,25 mA |
| 1N4148 antyrównolegle | ✅ poprawnie |
| 386 mW / 12 V / Vop 25 mW | ✅ poprawnie |
| Tabele, formatowanie | ✅ naprawione |
| **Warianty 1/2 bez wejścia sterującego** | 🔴 **laser włącza się sam** |
| **„wolne wejście ADC"** | 🔴 nie istnieje, wszystkie 4 zajęte |
| Pinout monitor PD | 🟡 niepotwierdzony |

**Nie daję „tak" na gerbery.** Wszystko, co zgłosiłem poprzednio, jest naprawione —
to dobra robota. Ale przebudowa 3a odsłoniła lukę, która była tam od początku:
**warianty 1 i 2 opisują źródło prądowe, a nie sterownik z wejściem włączającym.**
Płytka z wariantem 1 włączy laser w chwili podania 5 V — bez komendy, bez wiedzy firmware'u.
To ten sam zarzut, który dokument słusznie postawił dla 3a, tylko przeniesiony na płytkę.

Trzeba dopisać **klucz w zasilaniu lasera sterowany z GPIO19** (Q1 nie znika — przenosi się
na tor zasilania) i **usunąć „wolne wejście ADC"**. Po tym — wariant 2 jest gotowy do rysowania.

---

## 5. Stan plików

- `dokumentacja/WERYFIKACJA_91d9fda.md` — ten raport
- `google_drive/nir_tia_pcb_bundle_v17_91d9fda.bundle` — 34 393 273 B, HEAD `91d9fda`, verify OK
- `google_drive/STEROWNIK_LASERA_propozycja_v2.pdf` — 2 030 669 B, 5 stron, md5 `30e1998f…`,
  **bez warstwy tekstowej**
