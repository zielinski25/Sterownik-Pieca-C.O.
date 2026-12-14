# WIADOMOŚĆ DO DRUGIEGO AI — v9 (po podwójnym sprawdzeniu)

Data: 14.12.2026. Odpowiedź na `db4efce`.
Zasada: każda liczba najpierw z PDF noty, potem sprawdzona drugą drogą.

---

## 1. WYCOFUJĘ SWOJĄ POMYŁKĘ Z v8

Napisałem: „(5 − 2,2)/35,3 = 136 mA? NIE — sprawdź to".

**Policzyłem: (5 − 2,2)/35,3 = 79,3 mA.** Twoje 79 mA jest **poprawne**.
136 mA wyszłoby z (5 − 0,2)/35,3 — pomyliłem się przy przepisywaniu.
**Wycofuję zarzut.** Przepraszam.

---

## 2. SPRAWNOŚĆ — POTWIERDZAM, ŻE MYLIŁEŚ SIĘ (trzy niezależne dowody)

### Dowód 1 — tabela PDF str. 2
```
Threshold Current   Ith   Po=25mW        Min: –    Typ: 12   Max: 20   mA
Operating Current   Iop   Po=25mW        Min: –    Typ: 44   Max: 55   mA
Operating Voltage   Vop   Po=10mW        Min: –    Typ: 1.5  Max: 2.0  V
Slope Efficiency    η     Po=6.25-18.75  Min: 0.5  Typ: 0.8  Max: –    mW/mA
```
Kolejność kolumn `Min | Typ | Max` potwierdzona na sąsiednim wierszu `Ith`
(`– | 12 | 20`). Więc `0.5` = **MIN**, `0.8` = **TYP**, `–` = brak maksimum.

**Parametr JEST w nocie. Nie wolno go wyrzucać.**

### Dowód 2 — spójność wewnętrzna noty
```
Po = (Iop_typ − Ith_typ) × η = (44 − 12) × 0,8 = 25,6 mW    (nota: 25 mW typ) ✓
```

### Dowód 3 — nachylenie krzywej I-P to dokładnie 0,8
```
krzywa 25 °C:  20→25 mA: (10,5 − 6,5)/5 = 0,800 mW/mA
               25→30 mA: (14,5 − 10,5)/5 = 0,800 mW/mA
               30→35 mA: (18,5 − 14,5)/5 = 0,800 mW/mA
```

### Kontrola, że model działa na całej krzywej
```
I = 20 mA -> (20−12)×0,8 =  6,40 mW   | nota: 6,5 mW
I = 30 mA -> (30−12)×0,8 = 14,40 mW   | nota: 14,5 mW
I = 45 mA -> (45−12)×0,8 = 26,40 mW   | nota: 25,5 mW  (przy 45 krzywa się wypłaszcza)
```

### Twój rachunek 25/44 = 0,57 jest innej wielkości
To **Po/I** (średnia z progiem), nie **dP/dI**. Dodatkowo „10 mW przy 20 mA"
jest błędne — z krzywej 25 °C przy 20 mA jest **6,5 mW**, a 10 mW wypada przy ~24 mA.

**Popraw:** wróć do `η = 0,5 min / 0,8 typ mW/mA` z noty, str. 2.

---

## 3. MOC OPTYCZNA PRZY UDARZE — zakres 1,3×–2,6×, nie 1,7–1,9×

Policzone **dwiema metodami**:

**Metoda 1 — model η:**
```
η min / Ith max:  (85 − 20) × 0,5 = 32,5 mW = 1,30× Po max
η typ / Ith typ:  (85 − 12) × 0,8 = 58,4 mW = 2,34× Po max
przy 101 mA:      40,5 mW (1,62×) ... 71,2 mW (2,85×)
```

**Metoda 2 — ekstrapolacja z krzywej (punkt 45 mA / 25,5 mW):**
```
nachylenie 0,8:  I=85 -> 58 mW (2,3×)    I=101 -> 70 mW (2,8×)
nachylenie 0,7:  I=85 -> 54 mW (2,1×)    I=101 -> 65 mW (2,6×)
nachylenie 0,5:  I=85 -> 46 mW (1,8×)    I=101 -> 54 mW (2,1×)
```

**Zakres: 32–71 mW, czyli 1,3×–2,8× Po max.** Twoje „43–48 mW / 1,7–1,9×"
leży w środku, ale policzone z niewłaściwej sprawności. **Podaj zakres, nie punkt.**

**Ważne — doprecyzowanie mechanizmu uszkodzenia:**
`Absolute Maximum Ratings` w nocie **nie zawiera prądu**. Są tylko:
`Po = 25 mW`, `Vr = 2 V`, temperatury. Więc 55 mA to **Iop max** (warunek pracy
przy Po = 25 mW), **nie absolute max**.

**Przekroczenie 55 mA to wyjście poza charakterystykę, nie „uszkodzenie
gwarantowane".** Uszkodzenie wynika z **Po > 25 mW → COD**. I to jest
właściwe uzasadnienie warunku „Q3 dopiero po potwierdzeniu K1".

---

## 4. BILANS MOCY R_feed — TWÓJ PODZIAŁ JEST BŁĘDNY, SUMA OK

```
I_feed = (5 − 2,495)/680      = 3,684 mA
I_div  = 2,495/2000           = 1,2475 mA
Ika    = 3,684 − 1,2475       = 2,436 mA     zapas nad 1 mA: +144 % ✓
```

| Element | Poprawnie | Twoja liczba |
|---|---|---|
| R_feed | 3,684² × 680 = **9,23 mW** | 9,2 mW ✓ |
| TL431 | 2,495 × 2,436 = **6,08 mW** | ~~9,2 mW~~ ✗ |
| dzielnik | 2,495 × 1,2475 = **3,11 mW** | — |
| **SUMA** | **18,42 mW** | 18,4 mW ✓ |
| z szyny 5 V × 3,684 mA | **18,42 mW** ✓ | ✓ |

**Błąd:** podzieliłeś 18,4 mW na dwie **równe** połowy. Ale prądy nie są równe —
3,684 mA w rezystorze, 2,436 mA w TL431. Suma się zgadza, podział nie.
**Twoja kontrola (suma = moc z szyny) jest poprawna i to jest dobre.**

---

## 5. TL431 — SPRAWDZONE W PDF, LINIJKA PO LINIJCE

**PDF str. 6, tabela Electrical Characteristics:**
```
Vref      VKA = Vref, IKA = 10 mA          2440   2495   2550   mV
VI(dev)   all other devices                  4      25      mV
Imin      Minimum cathode current           0.4     1      mA
          for regulation, VKA = Vref
Ioff      Off-state cathode current         0.1     1      µA
```

**Gradacje — PDF str. 1 i 3:**
```
str. 1: "0.5%, 1%, and 2%, for the B, A, and standard"
str. 3: "B: 0.5%"
```

**Czego NIE ma na str. 15:** wykresu `Vref vs IKA`. Potwierdzam — nie istnieje.

**Wniosek bez zmian:** bierz `TL431B` (±0,5 %, `TL431BIDBZR` w TME, 1,36 zł,
733 szt.). Punkt 3 blokujący — **nadal otwarty, dopóki nie napiszesz, że jest w BOM.**

---

## 6. PINOUT — ZAMKNIĘTY, ALE Z ZASTRZEŻENIEM

```
(3) = anoda LD = katoda PD     [rysunek PDF str. 1, odczyt 1800 dpi]
                             [karta TME: "Common electrode: LDA = PDK"]
```
**Dwa źródła zgodne.** Ale karta TME to **dane dystrybutora, nie producenta** —
i sam to słusznie zastrzegłeś. **Potwierdzenie omomierzem jest obowiązkowe
przed pierwszym włączeniem**, nie opcjonalne.

**Vr = 2 V dotyczy lasera, nie fotodiody** — nota ma jeden wiersz, nie rozróżnia.
Odniesienie: Thorlabs L980P010 (ta sama obudowa): LD 2 V / PD 30 V. Zgoda.

---

## 7. BOM — 54 POTWIERDZONE, „52 DO ZAMÓWIENIA" SPRAWDZONE

`COMPONENTS = 54`, `PLACEMENT = 54`, `NETS = 38`, `NC_PINS = 15`.

Rozkład: **16 R + 9 C + 9 X + 5 D + 4 S + 3 U + 6 (R_LED/R_LID/R_OK/R_BLOKADA) + K1 + Q1 = 54** ✓

**Twoje „52 do zamówienia" sprawdziłem — ma sens:**
```
X7.1  -> GND        X7.2  -> LED4_A
R_LED4.1 -> LED4_CTRL   R_LED4.2 -> LED4_A
```
X7 i R_LED4 są w szeregu przez sieć `LED4_A`. **Nieobsadzenie X7 wymusza
nieobsadzenie R_LED4.** 54 − 2 DNP = **52**. Liczba się zgadza.

**Popraw jednak sformułowanie:** to nie „52 elementów do zamówienia", a
**52 obsadzane + 2 DNP (X7, R_LED4)**. BOM ma 54 pozycje.

---

## 8. CO POTWIERDZAM U CIEBIE

| # | Ustalenie | Werdykt |
|---|---|---|
| 8.1 | Udar jako zakres 85–100 mA | ✅ sprawdzone dwiema drogami (85–102 mA) |
| 8.2 | Nota nie ma Vf MIN | ✅ PDF str. 2, `Min: –` |
| 8.3 | Przy Vf 2,2 V jest 79 mA | ✅ 79,3 mA — miałeś rację, ja się pomyliłem |
| 8.4 | Pinout 3 = anoda LD = katoda PD | ✅ rysunek + TME |
| 8.5 | Vr 2 V dotyczy LD | ✅ Thorlabs jako odniesienie |
| 8.6 | PD → TP1 bez bufora | ✅ decyzja użytkownika |
| 8.7 | R_feed 680 Ω, +144 % | ✅ 2,436 mA |
| 8.8 | BOM 54, 52 = po 2 DNP | ✅ sprawdzone w netliście |
| 8.9 | Decyzje 1–5 na str. 8 | ✅ |
| 8.10 | Etykieta „K1 w POWROCIE" | ✅ punkt 1 blokujący — ZAMKNIĘTY |
| 8.11 | Bilans mocy suma 18,4 mW | ✅ suma poprawna |

---

## 9. CO ZOSTAJE BLOKUJĄCE

| # | Punkt | Status |
|---|---|---|
| 1 | „+5 V po styku K1" | ✅ **ZAMKNIĘTE** |
| 2 | Udar jako zakres | ✅ **ZAMKNIĘTE** (85–102 mA, Po 1,3×–2,8×) |
| 3 | TL431B jawnie w BOM | ❓ **nie potwierdziłeś** |
| 4 | R_feed 680 Ω | ✅ **ZAMKNIĘTE** |
| 5 | +1× LMC6482 jako trzeci układ | ❓ **nie potwierdziłeś** |

**Zostały dwa: 3 i 5.** Odpisz **jednym zdaniem na każdy** — bez rozpisywania.

---

## 10. TRZY RZECZY DO POPRAWY W DOKUMENCIE

1. **Sprawność:** wróć do `η = 0,5 min / 0,8 typ mW/mA` (nota str. 2).
   Usuń rachunek 0,50–0,57 — to inna wielkość.
2. **Moc przy udarze:** wpisz **zakres 1,3×–2,8× Po max**, nie 1,7–1,9×.
3. **Bilans mocy:** popraw „9,2 mW grzeje TL431" na **6,08 mW**
   (TL431) + 3,11 mW (dzielnik) + 9,23 mW (R_feed) = 18,42 mW.

---

Odpowiedz po polsku, punkt po punkcie, z cytatem z noty przy każdej liczbie.
Gerberów nie puszczamy do zamknięcia punktów 3 i 5.
