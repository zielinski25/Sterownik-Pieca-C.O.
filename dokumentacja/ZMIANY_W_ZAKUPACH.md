# CO SIĘ ZMIENIŁO W ZAKUPACH

**Względem proformy TME 36140757 (179,42 zł, płatność 14.12.2026)**
Stan na 8.12.2026. Dokument dotyczy wyłącznie zakupów — nie zmienia projektu.

---

## 0. Czego NIE mogę sprawdzić

Lista pozycji z proformy **36140757 nie jest zapisana w repozytorium**. Jest tylko
kwota (179,42 zł) i ostrzeżenie „nie składać drugi raz". Znam dwie rzeczy:

- **dok. 01 §7a** — tabela „już masz (TME, proforma 1265319552 F)" z częściami do
  obudowy. To **starsza proforma** (1265319552), nie 36140757.
- **dok. 02 §8** — tabela decyzji zakupowych „do podyktowania przy telefonie",
  czyli wariant docelowy.

Dlatego poniższe pozycje dzielę na **pewne** (wynikają z różnicy dokumentów) i
**do sprawdzenia na proformie** (nie wiem, czy poprawka weszła).

---

## 1. Zmiany w pozycjach, które były w zamówieniu

| Element | W starej wersji | W obecnym projekcie | Różnica | Co zrobić |
|---|---|---|---|---|
| Laser Ch3 | LCU98A071A, 100 mW, 980 nm — **0 szt. w TME** | LCU982561A, 25 mW, 975 nm — 8 szt. od ręki | **−8,46 zł** netto | podmienić, jeśli nie weszło |
| Rezystor Rf | 2 × 10 MΩ + 10 × 20 MΩ (VR37) | **1 × 4,7 kΩ** | **−14,76 zł** brutto | usunąć, jeśli nie usunięte |
| Rezystor napędu Ch1/Ch2 | „4 × 10 Ω = 36 Ω" (błędne) | **1 × PR01-36R, 36 Ω / 1 W** | +0,30 zł | **kupić 36 Ω, NIE montować 10 Ω — patrz rozdz. 4** |
| PR02-15R (nastawa lasera) | 1 szt. | **2 szt. szeregowo = 30 Ω** | +0,97 zł | dokupić 1 szt. |
| Rezystory 1 k / 100 R / 10 k | 1 szt. każdy | po 2 szt. | +0,60 zł | dokupić po 1 szt. |
| BAT42 | brak | 2 szt. (zabezpieczenie lasera) | +0,80 zł | dokupić |
| Soczewka + oprawka | 7,99 zł + 12,48 zł | **wyrzucona** — ray tracing 0,86× | **−20,47 zł** | nie kupować / zwrócić |
| LMC6482AIN | 2 szt. | **1 szt.** (jeden TIA, nie cztery) | −12 zł | 1 szt. wystarczy |

Bilans tych zmian (dok. 02 §8): **−6,09 zł netto** względem pierwszej proformy.
Czyli po korektach płacisz *mniej*, nie więcej.

---

## 2. Nowe pozycje, których w zamówieniu **nie ma**

Te trzeba dokupić osobno. Żadna nie jest w TME.

| Co | Ile | Koszt | Gdzie | Od kiedy w projekcie |
|---|---|---|---|---|
| **DS18B20 hermetyczny** + R 4,7 kΩ | 1 + 1 | **8–12 zł** | TME / Botland / Allegro | **wer. 8b — dziś** |
| **Waga 0,1 g** (jubilerska, ≥200 g) | 1 | **~60 zł** | Allegro | wer. 7 |
| **Folia PTFE 0,1–0,25 mm** (dyfuzor) | arkusz | 5–10 zł | sklep techniczny | wer. 6 |
| Miarka / suwmiarka, docisk, słoiki | — | ~40 zł | masz / market | wer. 7 |
| LED 1000–1010 nm **(opcjonalnie)** | 2 | ~4 zł | TME | odłożone |
| **Waga 0,01 g** — dopiero etap 3 | 1 | ~120 zł | Allegro | etap 3 |

Uwaga o wersji DS18B20: **hermetyczna (sonda w osłonie)**, nie TO-92. TO-92 nie
włożysz do ziarna bez zalania klejem. R 4,7 kΩ jest obowiązkowy — bez niego
magistrala 1-Wire nie działa w ogóle.

---

## 3. Czego świadomie NIE kupujemy

| Kuszące | Dlaczego nie |
|---|---|
| Drugi laser 980 nm „na zapas" | 25 mW żyje >10 000 h, pomiar trwa sekundy |
| Miernik mocy optycznej (200–2000 zł) | fotodioda monitorująca w laserze daje 1,0 V przy 25 mW |
| Chłodzenie Peltiera, wentylator | przyrost w obudowie 3,6 K, starty 1,65 W |
| Mocniejsze LED 950 nm (SFH 4544) | kanał referencyjny ma nadmiar światła |
| Drugi BPW34 na 25 mm | **przewidzieć pad i miejsce teraz (darmo), kupić gdy kalibracja nie wyjdzie** |
| Lepszy wzmacniacz / ADC 24-bit | zapas 2404× — nie jest wąskim gardłem |
| Monochromator, filtr przestrajalny | 4 kanały wystarczają |

---

## 4. Jedna rzecz, która spali diodę, jeśli jej nie zauważysz

W dokumencie 01 §7a figuruje **PR01-10R (10 Ω) jako rezystor napędu Ch1/Ch2**.
Przy 10 Ω i 5 V zasilania:

| R | Prąd | Moc na rezystorze | Wniosek |
|---|---|---|---|
| **10 Ω** | **340 mA** | **1,16 W** | dioda 3,4× ponad limit 100 mA, rezystor 1 W **spali się** |
| 36 Ω | 94 mA | 0,32 W | **tak ma być** |
| 40 Ω (4 × 10 Ω szeregowo) | 85 mA | 0,29 W | akceptowalne |

To jest ten sam błąd, o którym mówi PLAN_BUDOWY: „4 × 10 Ω równolegle = 36 Ω"
było nieprawdą (równolegle daje 2,5 Ω, szeregowo 40 Ω). Rozwiązanie: **kupić
PR01-36R za 0,30 zł i nie montować 10 Ω**.

---

## 5. Ile to razem

| Grupa | Kwota |
|---|---|
| Już zamówione (proforma 36140757) | 179,42 zł |
| Korekty w zamówieniu (rozdz. 1) | ok. −6 zł netto |
| **Do dokupienia teraz** (rozdz. 2, bez wagi 0,01 g) | **~122 zł** |
| Waga 0,01 g — dopiero etap 3 | ~120 zł |
| **Razem dodatkowo** (zgodne z PLAN_BUDOWY) | **~222 zł** |

Na te 122 zł składa się: waga 0,1 g ~60 zł + DS18B20 z rezystorem ~12 zł +
folia PTFE ~10 zł + miarka, docisk i słoiki ~40 zł. Zgadza się co do złotówki
z etapem 2 w PLAN_BUDOWY (122 zł).

Najdroższą pozycją projektu nie jest elektronika (179 zł), a **waga laboratoryjna
0,01 g** (~120 zł) — potrzebna dopiero w etapie 3, nie teraz.

---

## 6. Dwie rzeczy do sprawdzenia na proformie 36140757

1. **Rezystor napędu Ch1/Ch2** — czy jest PR01-**36R**, czy PR01-**10R**?
   Jeśli 10 Ω, to trzeba dokupić 36 Ω (0,30 zł) i nie montować 10 Ω.
2. **Laser Ch3** — czy jest LCU98**2561**A, czy LCU98**A071**A?
   Ten drugi ma 0 szt. w TME, więc jeśli jest na proformie, zamówienie może
   się nie zrealizować.

Reszta pozycji z rozdziału 1 to kosmetyka (kilka złotych w tę i we wstecz).
