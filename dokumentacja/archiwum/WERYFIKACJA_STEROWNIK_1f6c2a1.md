# Weryfikacja `STEROWNIK_LASERA_propozycja_1f6c2a1` + bundle v16

**Data:** 13.12.2026 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o`
**Źródła:** bundle `nir_tia_pcb_bundle_v16_1f6c2a1.bundle` (32 629 789 B, id `1sv28asLQ3MqHbU_es11meVV8Z32-MvEY`),
PDF `STEROWNIK_LASERA_propozycja_1f6c2a1.pdf` (1 845 421 B, id `1Lv0e_m_1iBC87aBoSIDulksVLAq9cWJ_`),
pliki repo na `1f6c2a1`, nota LCU982561A Ver. 02.

---

## 0. Wycofuję własną pomyłkę

Przy pierwszym czytaniu strony 3 uznałem, że **TL431 bez dzielnika da 83 mA i spali laser**.
To była **moja pomyłka** — w schemacie jest dzielnik `10k/10k`, a nie sam TL431.

```
2,495 V × 10k/(10k+10k) = 1,2475 V
1,2475 V / 30 Ω          = 41,58 mA      (błąd −0,28 % wobec 41,7 mA)
```

**Dzielnik jest poprawny.** Wycofuję zarzut. Poniżej zostaje tylko uwaga o prądzie katody TL431,
która jest osobną, mniejszą sprawą.

---

## 1. Co potwierdzam — sprawdzone co do linijki

### 1.1 Trzy cytaty z repo — wszystkie prawdziwe

| Twierdzenie | Plik:linia | Status |
|---|---|---|
| „ta fotodioda **jest już w laserze**" | `dokumentacja/JAK_POPRAWIC_BLAD_POMIARU.md:166` | ✅ dosłownie |
| monitor PD 0,10 mA @ 25 mW, Ith 12/20, Iop typ. 44 | `dokumentacja/PROWENIENCJA_LICZB.md:206,207,210` | ✅ tabela 3.3 |
| „**386 mW na LM317**, laser 23 mW — zimny" | `dokumentacja/PLAN_BUDOWY.md:295` | ✅ dosłownie |

Dodatkowo `JAK_POPRAWIC_BLAD_POMIARU.md:166-167` mówi wprost: „wystarczy rezystor 10 kΩ
i linijka w firmware" — czyli **pętla na monitor PD była w planie od początku**.
`PROWENIENCJA_LICZB.md:210` potwierdza tę samą liczbę 0,10 mA.

### 1.2 Rachunek 1,251 V — poprawny

```
41,7 mA × 30 Ω = 1,251 V      ← napięcie odniesienia źródła prądowego
(5 V − 2 V) / 30 Ω = 100 mA   ← gdyby był ogranicznikiem: 2× Iop max
```

Oba rachunki się zgadzają. Wniosek (30 Ω = element nastawy, nie ogranicznik) jest słuszny.

### 1.3 Bundle v16 — zgodny, płytka nietknięta

```
HEAD          = 1f6c2a12a45e0fed2fe967dc0b1f088ec5953ce0
bundle verify = "The bundle records a complete history."
gałęzie       = 5 (variant-30pin → 1f6c2a1, pozostałe bez zmian)
md5 płytki na HEAD      = 2d12ac47b8e2094cfcd63983ffb554cc
md5 płytki na af67f82   = 2d12ac47b8e2094cfcd63983ffb554cc   ← identyczne
diff af67f82..HEAD na design.py = pusty
```

Deklaracja „**bez zmian płytki**" jest **prawdziwa**. Zmiana dotyczy tylko
`tools/make_schematic.py` (+274 linii) i `tools/make_driver_proposal.py` (+353 linie).

### 1.4 „klucz nie przeszkadza" — usunięte, potwierdzone

```python
# de7fdb2 (przed):  "• Jeśli laser ma własny sterownik z wejściem EN, klucz nie przeszkadza:"
# 1f6c2a1 (po):     "• Zewnętrzny sterownik z wejściem EN: Q1 jest poprawny TYLKO przy EN aktywnym NISKIM."
#                   "  Przy EN aktywnym WYSOKIM Q1 zwiera wejście do masy i laser nie zaświeci — Q1 do usunięcia."
```

### 1.5 `WARIANT_30PIN.md` §10 — dopisany, uczciwy i poprawny

Linie 235–240 mówią dokładnie to, co trzeba: monitor PD, Ith 12/20, Iop 44, 30 Ω = nastawa
źródła prądowego, **„na tej płytce nie ma sterownika"**. Bez zastrzeżeń.

### 1.6 Arytmetyka strat — zgadza się

| Wielkość | Obliczone | W PDF | Status |
|---|---|---|---|
| P w R_set | 1,251 V × 41,7 mA = **52 mW** | 52 mW | ✅ |
| P w LM317 @5 V | **73–94 mW** | 73–94 mW | ✅ |
| P w Q2 @5 V | 2,25 V × 41,7 mA = **94 mW** | — | ✅ sensowne |
| dropout 1 na 5 V | 5 − 1,5 − 1,25 = **2,25 V** / 5 − 2,0 − 1,25 = **1,75 V** | 1,75–2,25 V | ✅ |

Uwaga uczciwa: LM317 przy 42 mA ma dropout **mniejszy** niż katalogowe 2–2,5 V
(to wartość dla 1,5 A). Realnie ~1,2–1,5 V. Wariant 1 na 5 V **prawdopodobnie by zadziałał** —
ale „na granicy" jest ostrożne i uzasadnione, bo `Vop` z noty jest podane **przy 10 mW**,
a nie przy 25 mW.

---

## 2. BŁĘDY — do naprawy przed rysowaniem płytki

### 2.1 🔴 KRYTYCZNY: przypadek 3a jest technicznie niemożliwy na tej płytce

**PDF str. 4, oraz `PROPOZYCJA_sterownik.md:80`:**
> „3a. EN aktywne WYSOKIM | Q1 **usunąć** (lub zwora dren–źródło) | **X6.1 podaje 3,3 V z GPIO19 przez 100 Ω**"

**To nieprawda. Sprawdzone w netliście `1f6c2a1`:**

```
"LASER_EN":  ["X1.25", "R15.1"]
"LASER_G":   ["R15.2", "Q1.1", "R16.1"]
"LASER_DRV": ["Q1.3", "X6.1"]
```

**Nie istnieje żadna sieć łącząca X1.25 z X6.1.** Ścieżka z GPIO19 kończy się na R15.1 —
dalej jest bramka Q1, nie X6.1. Przez 100 Ω płynie **prąd bramki**, nie sygnał do złącza.

Konsekwencje obu proponowanych „napraw":

| „Naprawa" | Co naprawdę robi | Skutek |
|---|---|---|
| **usunąć Q1** | X6.1 zostaje sam na padzie `Q1.3` — **wisi w powietrzu** | przy module z wewnętrznym pull-upem na EN: EN **zawsze wysoki → laser zawsze uzbrojony** |
| **zwora dren–źródło** | Q1.3 ↔ Q1.2 = **X6.1 na stałe do masy** | przy EN aktywnym wysokim: laser **nigdy** nie zaświeci |

**Oba warianty są błędne, a pierwszy jest groźny.** „Zawsze uzbrojony" przy klasie 3B
to dokładnie ten stan, którego cały projekt chciał uniknąć. Interlock K1 nadal trzyma powrót
(`X6.2 → K1.1 COM → K1.3 NO → GND`), więc laser nie strzeli przy otwartej klapce —
ale przy zamkniętej klapce i interlocku zamkniętym **zaświeci bez komendy z firmware'u**.

**Co trzeba napisać zamiast tego:** w wariancie 3a trzeba **przełożyć sieć** — GPIO19
musi iść do X6.1 (zostawić R15 jako rezystor szeregowy, usunąć Q1 i R16, połączyć R15.2 → X6.1).
To **zmiana połączeń**, nie „Q1 wypada". W tabeli „Co się wtedy stanie z płytką" jest
napisane „usunięcie Q1, zwora, **przeprojektowanie 3 torów**, nowe DRC — mała zmiana".
To nie jest mała zmiana, to jest **nowa wersja netlisty**.

### 2.2 🔴 KRYTYCZNY: `U4` nie istnieje w BOM

**PDF str. 3 + 5:** „U4A LMC6482", „U4B", „ten sam 2N7002, który już jest w BOM",
a w wadach tylko „więcej elementów: U4, TL431, Q2, 3 rezystory".

**Sprawdzone w `design.py` na `1f6c2a1`:**

```
("U1", "LMC6482AIN", SOIC-8, "TIA kanały 1+2")
("U2", "LMC6482AIN", SOIC-8, "TIA kanały 3+4")
("U3", "ADS1115_MODULE", ...)
grep '"U4"' → 0 trafień
```

`LMC6482` to wzmacniacz **podwójny**. U1 i U2 = **4 kanały, wszystkie zajęte** przez TIA
(`U1.1/2/3`, `U1.5/6/7`, `U2.1/2/3`, `U2.5/6/7` — plus zasilanie `U1.8`, `U1.4`, `U2.8`, `U2.4`).
**Wolnego wzmacniacza nie ma.** Wariant 2 wymaga **nowego układu** (np. LMC6482 lub
osobny rail-to-rail single) — to nowa pozycja w BOM, nowe miejsce na płytce i nowe ścieżki.

Warto też dodać do wad: pętla prądowa na LMC6482 (GBW 1,5 MHz) wymaga sprawdzenia
stabilności z pojemnością bramki Q2 — to nie jest „wsadź i działa".

### 2.3 🟠 Prąd katody TL431 = 0,125 mA, minimum to 1 mA

Dzielnik `10k/10k` daje poprawne **napięcie** (1,2475 V), ale pobiera tylko:

```
2,495 V / 20 kΩ = 0,125 mA
```

TL431 potrzebuje **Ika ≥ 1 mA** (TI: 1 mA typ. minimum; wersje A/B 0,4 mA).
Przy 0,125 mA **nie utrzyma regulacji** — napięcie odniesienia będzie pływało.

Poprawka: dzielnik `1k/1k` → 1,248 mA, to samo napięcie 1,2475 V.
Albo dodatkowy rezystor bocznikujący katodę do +5 V, wymiarowany na ≥1 mA.

### 2.4 🟠 „386 mW" wymaga ~12 V, a na płytce jest tylko 5 V

Sprawdzone liczbowo:

| V_zasilania | P(LM317) przy 41,7 mA |
|---|---|
| **5 V** | **73–94 mW** |
| 9 V | 240–261 mW |
| **12 V** | **365–386 mW** ← dokładnie liczba z `PLAN_BUDOWY` |

`PLAN_BUDOWY.md:295` liczył 386 mW przy **12 V**, nie przy 5 V. Więc „wariant 1 zgodny
z PLAN_BUDOWY" jest zgodny **co do topologii, ale nie co do zasilania**.

I nie da się tego naprawić podnosząc `VCC5` do 9–12 V:

```
"VCC5": ["U1.8","U2.8","R9.1","K1.2","D5.1","C9.1","C5.1","C6.1","X1.1","X3.1"]
```

`K1` to `SRD-05VDC-SL-C` — **cewka 5 V**. `U3` to moduł ADS1115 — **5 V**.
Podanie 9–12 V na `VCC5` **zniszczy przekaźnik i ADC**. Zasilanie 6–9 V dla lasera
musi być **osobnym wejściem** → nowe złącze, nowe ścieżki, nowa wersja płytki.

### 2.5 🟡 Dioda 1N4148 „katodą do +5 V" nic nie chroni

W wariancie 1 anoda lasera siedzi na węźle ADJ (1,5–2,75 V), katoda diody na +5 V →
dioda jest **zawsze spolaryzowana zaporowo i nigdy nie przewodzi**. Nie chroni lasera
przed napięciem wstecznym (to realne zagrożenie dla diody laserowej) ani przed niczym innym.

Poprawnie: **antyrównolegle do lasera** — anoda do GND, katoda do węzła ADJ/anoda lasera.
Wtedy przy jakimkolwiek ujemnym napięciu na laserze dioda zwierа je do −0,7 V.

### 2.6 🟡 `PROPOZYCJA_sterownik.md` nie ma na Drive

Jest w bundlu (`nir_tia_pcb/reports/PROPOZYCJA_sterownik.md`) — sprawdzone.
Na Drive wyszukiwanie po „PROPOZYCJA"/„sterownik" (60 wyników) **go nie zwraca**.
Do wysłania brakuje jednego pliku — treść jest w bundlu, więc nie jest to blokada.

---

## 3. Uwaga do samego rozumowania wariantu 1

`Vop = 1,5–2,0 V` z noty jest podane **przy 10 mW**. Projekt pracuje przy **25 mW**
(41,7 mA, 0,82 mW/mA). `Vop` rośnie z prądem — realnie **1,8–2,3 V**.

```
5 V − 2,3 V − 1,25 V = 1,45 V   ← poniżej dropoutu LM317 przy większym prądzie
```

To dodatkowy argument **za wariantem 2** i za tym, żeby wariantu 1 nie puszczać na 5 V
bez pomiaru. Sam PDF mówi „na granicy" — to jest trafne, ale przy 25 mW granica jest bliżej
niż przy 10 mW.

---

## 4. Werdykt

| Element | Ocena |
|---|---|
| Wycofanie „gołej diody" | ✅ uczciwe, kompletne, z właściwymi cytatami |
| Rachunek 1,251 V / 30 Ω | ✅ poprawny |
| Płytka nietknięta, deklaracja „bez zmian" | ✅ prawdziwa (md5 + diff) |
| „klucz nie przeszkadza" usunięte | ✅ potwierdzone w kodzie |
| `WARIANT_30PIN.md` §10 | ✅ poprawny i rzeczowy |
| Arytmetyka strat | ✅ zgodna |
| **Przypadek 3a** | 🔴 **błędny i niebezpieczny** — GPIO19 nie dochodzi do X6.1 |
| **`U4` w wariancie 2** | 🔴 **nie istnieje** — brak wolnego wzmacniacza |
| Prąd katody TL431 | 🟠 0,125 mA < 1 mA |
| „386 mW" vs 5 V | 🟠 plan zakładał 12 V, płytka ma 5 V |
| Dioda 1N4148 | 🟡 źle umieszczona |

**Nie daję „tak" na gerbery.** Nie z powodu płytki — ta jest bez zmian i poprawna.
Z powodu **przypadku 3a**: to jedyna ścieżka, która wygląda na „najmniejszą zmianę",
a prowadzi do płytki, na której laser albo nigdy nie zaświeci, albo będzie **zawsze uzbrojony**.
Ten błąd trzeba usunąć z dokumentu, zanim ktokolwiek wybierze 3a.

Poza tym: **wariant 2 jest słuszną rekomendacją** i ma mocne uzasadnienie w repo
(monitor PD + 0,74 pkt błędu, `JAK_POPRAWIC_BLAD_POMIARU.md:165-167`). Trzeba tylko
dopisać, że wymaga **nowego wzmacniacza** (U4 to nowa pozycja, nie „ten sam z BOM").

---

## 5. Stan plików

- `dokumentacja/WERYFIKACJA_STEROWNIK_1f6c2a1.md` — ten raport
- `google_drive/nir_tia_pcb_bundle_v16_1f6c2a1.bundle` — 32 629 789 B, HEAD `1f6c2a1`, verify OK
- `google_drive/STEROWNIK_LASERA_propozycja_1f6c2a1.pdf` — 1 845 421 B, 5 stron **bez warstwy tekstowej**
  (każda strona = 1 obraz; czytane przez render 170 dpi)
