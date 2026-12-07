# PLAN BUDOWY CZUJNIKA NIR — ETAPY, KOSZTY, KOLEJNOŚĆ

Stan na 7.12.2026, po turze 49. Dokument żywy — aktualizować po każdym etapie.

## ⚠ ZMIANA NAJWAŻNIEJSZA — PRZECZYTAJ PRZED ZAMÓWIENIEM PŁYTKI

W turze 50 wyszło, że **symulacja optyczna przyjmowała plamkę fi 30 mm dla
wszystkich czterech kanałów — a taka plamka nie istnieje.** Realnie:

| Kanał | Kąt z noty | Plamka | Fotoprąd realny | U @ Rf 4,7 kΩ |
|---|---|---|---|---|
| Ch1 | ±22° | fi 9,7 mm | 351 µA | **1,65 V — przesterowanie** |
| Ch2 | ±25° | fi 11,2 mm | 230 µA | **1,08 V — przesterowanie** |
| Ch3 | 35° | fi 16,8 mm | 79 µA | 0,37 V — OK |
| Ch4 | ±60° | fi 41,6 mm | 45 µA | 0,21 V — OK |

**Rf = 4,7 kΩ dla wszystkich kanałów jest błędne.** Poprawnie — osobny Rf na
kanał (układ jest multipleksowany, więc to nic nie komplikuje):

| Kanał | Rf | U | SNR na 1 % |
|---|---|---|---|
| Ch1 | 2,4 kΩ | 844 mV | 6942 |
| Ch2 | 3,0 kΩ | 689 mV | 5639 |
| Ch3 | 4,7 kΩ | 371 mV | 3093 |
| Ch4 | 4,7 kΩ | 212 mV | 1878 |

Szczegóły i rachunki: `03_BILANS_DOKLADNOSCI.pdf`, rozdz. 8–9.

**Sprawność zbioru — poprawiona druga wersja.** Pierwsze podejście (1,216 /
1,145 / 0,876 / 0,319 %) skalowało wynik dla fi 30 mm kwadratem stosunku
średnic. To było złe: sprawność spada jak 1/(H²+R²), nie jak 1/R².
Poprawnie 1,228 / 1,173 / 0,958 / 0,357 %, potwierdzone trzema metodami
(`dokumentacja/mc_plamka.py`). Wpływ na decyzję: żaden — Ch1 i Ch2 są
przesterowane na wspólnym Rf nawet przy błędzie 10 % w sprawności.
**Płytki nie zamawiać według wer. 3** — najpierw wer. 4 dokumentów 00 i 02.

## Gdzie jesteśmy

| Obszar | Stan | Pewność |
|---|---|---|
| Model optyczny (MC, 400 tys. promieni) | gotowy | wysoka — 2 niezależne rachunki zgodne w 2 % |
| Budżet elektryczny (fotoprądy, Rf, Cf) | gotowy | wysoka — przeliczone 3× |
| Dobór części (BOM, 29 pozycji) | gotowy, zamówienie opłacone | wysoka |
| Projekt obudowy + kubka | gotowy (12 s. PDF) | średnia — do weryfikacji po wydruku |
| Bilans dokładności | gotowy (ten tydzień) | średnia — oparty na literaturze, nie na pomiarze |
| Firmware | **naprawiony w tej turze** (był pod Rf 10 MΩ) | średnia — nieskompilowany na sprzęcie |
| Kalibracja | **nie rozpoczęta** | — to jest następny krok |

## Kolejność prac — dlaczego właśnie taka

Kolejność wynika z jednego faktu z bilansu dokładności: **elektronika ma 5486×
zapasu na szum, a ubicie próbki wnosi ±1,5 pp wilgotności.** Dokładanie
precyzji do toru analogowego nie da nic. Trzeba najpierw opanować próbkę.

### Etap 1 — uruchomienie na stole (1–2 dni, koszt 0 zł)

Cel: sprawdzić, czy płytka w ogóle żyje i czy firmware wer. 3 liczy sensownie.

1. Zmontować tor TIA z Rf = 4,7 kΩ **przed** wlutowaniem lasera.
2. Zasilić, zmierzyć napięcie na wyjściu TIA bez światła — powinno być ~0 mV
   (offset LMC6482 do ±4,5 mV).
3. Podłączyć ADS1115, uruchomić firmware, wpisać `d` — odczyt diagnostyczny.
4. Włączyć laser, zamknąć klapkę, wpisać `r` na wzorcu PTFE.
5. Wsypać ziarno, wpisać `m` — sprawdzić, czy A wychodzi w zakresie 0,10–0,20.
   **Jeśli A > 1 — coś jest źle z normalizacją albo Rf.**
6. Wpisać `g` — potwierdzić, że firmware widzi Rf = 4700 Ω.

Kryterium przejścia dalej: A stabilne co do ±0,002 przy 5 kolejnych pomiarach
tej samej próbki.

### Etap 2 — opanowanie próbki (3–5 dni, koszt ~50 zł)

To jest etap, który decyduje o dokładności. Bez niego reszta nie ma sensu.

1. Zrobić **miarkę objętościową** — ta sama ilość ziarna za każdym razem
   (np. kubek 100 ml napełniany po krawędź, bez strząsania).
2. Zrobić **docisk** — płytka 200 g na wierzchu próbki, zawsze ta sama.
3. Wykonać **20 nasypywań** tej samej próbki i policzyć rozrzut A.
   Oczekiwane: ±0,01 → ±1,5 pp. Jeśli więcej — zmienić procedurę.
4. Zbadać wpływ **kierunku nasypywania** (od środka / od brzegu).

Kryterium: rozrzut A przy 20 nasypach < 0,005 (czyli < 0,8 pp).

### Etap 3 — wzorce wilgotności (3–4 dni, koszt ~100 zł)

Potrzebne 20–30 próbek o **znanej** wilgotności. Metoda:

1. Wziąć 1 kg ziarna, podzielić na 6 porcji.
2. Jedną wysuszyć w piekarniku 105 °C do stałej masy (norma ISO 712) —
   to daje punkt 0 %.
3. Pozostałe nawilżać wodą (0,5 / 1 / 2 / 3 / 5 ml na 100 g), zamknąć
   w słoikach, odczekać 3 dni na wyrównanie.
4. Każdą porcję zważyć i policzyć wilgotność z bilansu masy.
5. **Kontrola:** zmierzyć wilgotność suszarką do zbóż albo oddać do skupu.

Kryterium: 6 poziomów wilgotności w zakresie 10–20 %, każdy potwierdzony
dwiema metodami.

### Etap 4 — kalibracja (1 dzień + obliczenia, koszt 0 zł)

1. Zmierzyć każdą próbkę 5×, uśrednić.
2. Dopasować wielomian `MC = c0 + c1·A0 + c2·A1 + c3·dA + c4·(T−20)`
   regresją najmniejszych kwadratów (albo PLS na 4 kanałach).
3. Sprawdzić **walidacją krzyżową** (leave-one-out) — nie na tych samych
   danych, na których dopasowano.
4. Wpisać współczynniki do firmware (tablica `calPszenica[6]`).

Kryterium: błąd walidacji krzyżowej < 0,5 pp.

### Etap 5 — obudowa i montaż (1 tydzień, koszt wg BOM)

Dopiero teraz, bo obudowa ma sens, gdy wiadomo, jak wygląda procedura
nasypywania. Kolejność: kubek → okno → optyka → elektronika → klapka.

## Czego świadomie NIE robimy

| Pomysł | Dlaczego nie |
|---|---|
| Lepszy wzmacniacz (np. OPA) | szum już 5486× poniżej sygnału |
| Zewnętrzny ADC 24-bit | ADS1115 ma 281 LSB na 1 pp — zapas 100× |
| Soczewka / kolimator | MC pokazał 0,86× — pogarsza |
| Chłodzenie lasera | 386 mW na LM317, laser 23 mW — zimny |
| Kanał 996 nm (izozbestyczny) | **odłożony, nie odrzucony** — patrz niżej |

## Jedna rzecz do rozważenia później

Literatura wskazuje punkt izozbestyczny wody przy **996 nm**, gdzie absorbancja
nie zależy od temperatury. Nasz laser kończy się na 990 nm, więc go nie obejmuje.
LED 1000–1010 nm kosztuje ~2 zł i pozwoliłby korygować temperaturę bez
termometru. **Decyzja: kupić 2 szt. na zapas, wpiąć dopiero, jeśli okaże się,
że kompensacja z DS18B20 nie wystarcza.** Nie zmienia to BOM na tyle, by
wstrzymywać zamówienie.

## Ryzyka

| Ryzyko | Prawdopodobieństwo | Plan B |
|---|---|---|
| Ubicie próbki gorsze niż ±20 % | średnie | kalibracja PLS na 4 kanałach zamiast 2 |
| Pasmo lasera przesunięte (965–990 nm) | niskie | zmierzyć spektrometrem, dobrać filtr |
| Ziarno inne niż pszenica | pewne | osobna kalibracja dla każdego gatunku |
| Wilgotność > 20 % | średnie | rozcieńczyć próbkę suchym ziarnem o znanej masie |

## Koszty — podsumowanie

| Etap | Koszt | Uwaga |
|---|---|---|
| 1. Uruchomienie | 0 zł | części już zamówione (proforma 179,42 zł) |
| 2. Opanowanie próbki | ~50 zł | miarka, docisk, słoiki |
| 3. Wzorce | ~100 zł | piekarnik jest, potrzebna waga 0,01 g |
| 4. Kalibracja | 0 zł | obliczenia |
| 5. Obudowa | wg BOM | wydruk / sklejka |
| **RAZEM dodatkowo** | **~150 zł** | plus to, co już zamówione |

Najdroższym elementem projektu nie jest elektronika (179 zł), a **waga
laboratoryjna 0,01 g** (~120 zł), jeśli jej nie masz. Bez niej etap 3
nie ma sensu.
