# Czy 13 nowych elementów zmieści się na płytce 100 × 70 mm?

Odpowiedź na pytanie z v19 §7. **Metoda: szacunek pól courtyardów + mapa zajętości
5 × 5 mm. To nie jest pomiar z KiCad — to rachunek własny, jawnie oznaczony.**

## 1. Dane wejściowe (zmierzone)

```
BOARD_X0, BOARD_Y0 = 100.0, 100.0
BOARD_W, BOARD_H  = 100.0, 70.0          → 7 000 mm²
COMPONENTS = 54, PLACEMENT = 54          → każdy element ma pozycję
bbox rozmieszczenia: x 102,3..172,0   y 103,4..168,8
```

## 2. Zajętość powierzchni (szacunek pól obudów)

| | mm² | % płytki |
|---|---|---|
| 54 elementy dziś | ≈ 1 040 | 14,9 % |
| 13 nowych refdes z A | ≈ 107 | 1,5 % |
| razem po A | ≈ 1 147 | **16,4 %** |

Największe z nowych: `U4` SOIC-8 ≈ 19 mm², `R_SENSE1/2` 2512 ≈ 20 mm² każdy,
`Q2/Q3/Q4/D6` SOT-23 ≈ 7 mm² każdy, siedem elementów 0805 ≈ 2,5 mm² każdy.

## 3. Mapa wolnego miejsca (komórki 5 × 5 mm, z marginesem)

| obszar | mm² | wolne komórki | wolne mm² |
|---|---|---|---|
| całość | 7 000 | 195 / 280 | ≈ 4 875 |
| prawy dół (K1, X6, U3) | 1 800 | **27 / 72** | ≈ 675 |
| lewy górny | 1 600 | 48 / 64 | ≈ 1 200 |
| prawy górny | 2 400 | 87 / 96 | ≈ 2 175 |
| lewy dół | 1 200 | 33 / 48 | ≈ 825 |

## 4. Wniosek

**Miejsce jest — 16,4 % zajętości to nie problem.** Ale jest jedno „ale" i ono jest
ważniejsze od procenta: **wolne miejsce nie leży tam, gdzie potrzebne.**

Sterownik (U4, Q2, D6, R_SENSE, R_FEED, R_REF) musi siedzieć **przy X6 i K1**, czyli
w prawym dolnym obszarze, gdzie wolnych komórek jest 27. Nowe elementy zajmą ~107 mm²
miedzi, ale wraz z odstępami i prowadzeniem `SENSE_TOP` (Kelvin do R_SENSE) realnie
potrzeba **6–9 komórek** — czyli 22–33 % tego, co w tym rejonie zostało. Da się,
ale bez zapasu na błąd.

Uwaga o krawędzi: bbox sięga `y = 168,8` przy dolnej krawędzi `y = 170` — **1,2 mm
marginesu**. Dokładanie elementów „pod" X6 (163,0 / 165,8) jest ryzykowne; realne
kierunki to **góra i lewo od X6** oraz przesunięcie części biernych w lewy dolny
obszar (33 wolne komórki).

**Rekomendacja:** przy A tylko netlista, zgodnie z 4.2. Przy routingu (po zatwierdzeniu
schematu) kolejność: najpierw `R_SENSE1/2` + `Q2` + `U4` (pętla musi być krótka),
potem `D6` + `R_FEED` + `R_REF1/2` przy U4, na końcu bierne 0805 rozrzucone po
wolnych komórkach. Jeśli po tych trzech krokach zostanie mniej niż 3 wolne komórki
w prawym dolnym obszarze — trzeba będzie podnieść `BOARD_H` o 5 mm, i to jest decyzja
użytkownika, nie moja.

## 5. Czego ten dokument NIE twierdzi

Nie twierdzi, że „się zmieści" w sensie DRC — to pokaże dopiero rozmieszczenie i
routing. Nie mierzy realnych courtyardów z biblioteki KiCad, tylko prostokąty
zastępcze. Nie uwzględnia szerokości ścieżek, przelotek ani stref lutowania.

## 6. Pomiar po ustawieniu prowizorycznym (runda v20)

Rozstawy nowej grupy: 2512 co 8 mm, 0805 co 4 mm, SOIC-8 6 mm od sąsiada.
Kontrola obrysów (prostokąty zastępcze, nie courtyardy): **0 nachodzeń** wewnątrz
grupy i **0 kolizji** z istniejącymi 54 pozycjami; wszystkie pozycje w obrysie płytki.

**Odległość od `X6` (163,0 / 165,8): 27,0–57,1 mm** — nie „45–55", jak napisałem
wcześniej; dolny koniec to `C_REF` 27,0 mm, górny `U4` 57,1 mm. To nadal za daleko
dla pętli prądowej i nadal jest to pozycja prowizoryczna.
