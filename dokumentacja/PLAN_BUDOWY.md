# PLAN BUDOWY CZUJNIKA NIR — ETAPY, KOSZTY, KOLEJNOŚĆ

Stan na 7.12.2026, po turze 55 (wer. 6 - przebudowa optyki). Dokument żywy — aktualizować po każdym etapie.

## ⚠ ZMIANA NAJWAŻNIEJSZA — PRZECZYTAJ PRZED ZAMÓWIENIEM PŁYTKI

**Wersja po przeliczeniu optyki (tura 55, 7.12.2026).** Cztery rzeczy
zmieniły się względem tego, co było wcześniej w tym planie — pierwsza jest
krytyczna dla całej budowy:

### 1. JEDEN rezystor Rf, nie cztery

Wcześniejsza wersja mówiła „osobny Rf na kanał". **To było niepotrzebne.**
ADS1115 ma pięć zakresów PGA (±0,256 / 0,512 / 1,024 / 2,048 / 4,096 V),
a firmware dobiera zakres automatycznie. Przy jednym Rf = 4,7 kΩ:

| Kanał | Fotoprąd | U | Zakres PGA | % skali | SNR/1 % |
|---|---|---|---|---|---|
| Ch1 890 nm | 52,9 µA | 248 mV | ±0,512 V | 49 % | 128 |
| Ch2 940 nm | 45,3 µA | 213 mV | ±0,512 V | 42 % | 110 |
| Ch3 978 nm | 55,6 µA | 261 mV | ±0,512 V | 51 % | 134 |
| Ch4 1050 nm | 26,9 µA | 127 mV | ±0,512 V | 25 % | 65 |

**Wszystkie kanały na JEDNYM zakresie** — firmware nie przełącza PGA między
kanałami. Najgorszy SNR to 65 (36 dB), czyli 1,5 rzędu wielkości zapasu nad
błędem próbkowania ziarna (1,2 pkt proc.).

### 2. OPTYKA PRZEBUDOWANA: pierścień R = 10 mm, nie 33-34 mm

**To jest zmiana konstrukcyjna, nie kosmetyczna.** Do wer. 5 dokument 01
opisywał diody na okręgu R = 33-34 mm pod 45°, a wszystkie rachunki zakładały
diodę NA OSI detektora, 12,25 mm nad ziarnem. Monte Carlo
(`dokumentacja/optyka_mc.py`) pokazał, że pierścień R = 33,5 mm wysyła
**89 % światła poza okno** — na ramkę. Fotoprądy byłoby 9,0 / 7,9 / 24,0 /
4,7 µA, a SNR 22 / 19 / 58 / 11. Czujnik zmierzyłby praktycznie tylko laser.

Nowa geometria: **pierścień R = 10 mm, 4 mm nad oknem, kąt 35,5°**,
okno fi 40 mm (zamiast fi 50). Fotoprądy wracają do 53 / 45 / 56 / 27 µA.
Kąt 35,5° nadal eliminuje odbicie lustrzane (odbicie idzie w bok).

**Co to zmienia przy budowie:** płytka optyki ma otwory na okręgu R = 10 mm
(ciaśniej!), okno ma fi 40 mm, górna komora jest niższa o 20 mm.
Kubek bez zmian.

### 3. Wzór na sprawność zbioru był 3× za duży

`η = A·T/(π(H²+R²))` zakłada **równomierne oświetlenie plamki**. Dioda świeci
kosinusowo, więc poprawnie `η = ρ·T·A/(3πh²)`. Sprawdzone trzema metodami
(MC foton po fotonie, całka po siatce, analityka) — zgodność 1,2 %.

### 4. Geometria detektora: 12,25 mm, i ziarno MUSI dotykać okna, i ziarno MUSI dotykać okna

Dokumentacja podawała jednocześnie „BPW34 10 mm nad szybą" i H = 12 mm,
a rysunki dawały trzy różne odczyty (14 / 22,6 / 12 mm). Rozstrzygnięcie:

```
ziarno styka się z PTFE      0,00 mm
folia PTFE 0,25 mm           0,25 mm
szkło 2 × 1 mm               2,00 mm
szczelina powietrzna        10,00 mm
-----------------------------------
RAZEM H =                   12,25 mm
```

**Ziarno musi dotykać okna.** Gdyby leżało 10 mm pod szybą (jak na starym
rysunku 1), między ziarnem a szybą byłaby szczelina powietrzna i zostałoby
45 % sygnału (0,932 % → 0,42 %). Detektor widziałby odbicie od szybki,
nie od ziarna.

### 3. Interlock lasera musi być sprzętowy

Wcześniejszy opis (mikroprzełącznik → ESP32 → firmware) **nie spełnia
wymogów klasy 3B**. Przy zawieszeniu firmware'u laser zostaje włączony.
Potrzebny przekaźnik safety w obwodzie cewki, przełącznik RESET bez
automatycznego wznowienia i kontrola przerwania przewodu. Szczegóły:
`01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf` rozdz. 4c.

### Sprawność zbioru — dwie poprawki w jednej turze

| Wersja | Wartości | Co było źle |
|---|---|---|
| pierwotna | 1,216 / 1,145 / 0,876 / 0,319 % | skalowanie kwadratem stosunku średnic |
| pośrednia | 0,553 % dla wszystkich | plamka fi 30 mm, która nie istnieje |
| wer. 4-5 | 1,185 / 1,134 / 0,932 / 0,353 % | wzór 3× za duży + pierścień R 33,5 mm |
| **aktualna (wer. 6)** | **0,174 / 0,231 / 0,674 / 0,213 %** | **MC dla prawdziwej geometrii** |

Wszystko z jednego miejsca: `dokumentacja/stale_projektu.py`, który woła
`optyka_mc.py` (Monte Carlo foton po fotonie + całka po siatce + analityka).
Trzy metody zgodne do 1,2 %. **Żadna liczba optyczna nie jest wpisywana do
dokumentów ręcznie.**

### BOM — błąd arytmetyczny do poprawienia w koszyku

Pozycja „4 × 10 Ω równolegle = 36 Ω" była **błędna**: 4 × 10 Ω równolegle
to 2,5 Ω (prąd 1,44 A zamiast 100 mA — spalona dioda), a szeregowo 40 Ω.
Właściwa część: **1 × rezystor 36 Ω / 1 W** (PR01-36R). Sprawdzić koszyk.

**Płytki nie zamawiać według wer. 3 ANI wer. 5.** Płytka optyki musi być
przeprojektowana: otwory na okręgu R = 10 mm zamiast 33-34 mm, okno fi 40 mm.
Reszta elektroniki bez zmian.

## Gdzie jesteśmy

| Obszar | Stan | Pewność |
|---|---|---|
| Model optyczny | **przebudowany (wer. 6)** | **wysoka** — 3 niezależne metody zgodne, pierścień R 10 mm |
| Budżet elektryczny (fotoprądy, Rf, Cf) | gotowy | wysoka — jeden Rf 4,7 kΩ, jeden zakres PGA |
| Dobór części (BOM) | **wymaga korekty koszyka** | 1 × 36 Ω zamiast „4 × 10 Ω" |
| Projekt obudowy + kubka | gotowy (14 s. PDF) | średnia — **geometria optyki zmieniona, płytka do przeprojektowania** |
| Interlock lasera | **zaprojektowany sprzętowo** (rozdz. 4c) | wysoka — do zbudowania i przetestowania |
| Bilans dokładności | gotowy | średnia — oparty na literaturze, nie na pomiarze |
| Firmware | wer. 4, jeden Rf, **jeden zakres PGA** | **skompilowany** (stuby), niesprawdzony na sprzęcie |
| Kalibracja | **nie rozpoczęta** | — to jest następny krok |

### Czego nadal NIE ma i bez czego nie wolno deklarować dokładności

Audyt zewnętrzny słusznie to wytknął — poniższe jest nadal otwarte:

- **Schemat ideowy.** Dokumentacja opisuje bloki, ale nie ma rysunku
  połączeń (piny BPW34, Rf, Cf, ADC, zasilanie, stany przełączania).
  Bez tego płytki nie można zamówić.
- ~~**Widma źródeł.**~~ **ZROBIONE w turze 55** (`dokumentacja/widma_zrodel.py`):
  całka po widmie źródeł (FWHM 40/30/3/60 nm z not) zamiast linii widmowych.
  Różnica względem rachunku monochromatycznego: 0,1–5 % — rzędu wielkości nie
  zmienia. Parametry potwierdzone u producenta: TSHF5410 ±27° (nie ±22°,
  PCN-OPT-1275-2023), Δλ 40 nm, 53 mW.
- **Gęstość nasypowa.** `S = 2,0 1/cm` jest parametrem modelu, nie
  zmierzoną własnością pszenicy. Tak jest oznaczony w dokumencie 03.
- **Procedura próbki.** Dokumenty podają docisk 200 g i nasypywanie
  z 2–3 cm w różnych miejscach. Musi być jedna procedura.
- **Pomiar PTFE i szybki** dla czterech kanałów (jest tylko literatura).
- **Walidacja na próbkach niezależnych** (ISO 12099).

## Kolejność prac — dlaczego właśnie taka

Kolejność wynika z jednego faktu z bilansu dokładności: **elektronika ma 65–134×
zapasu na szum, a ubicie próbki wnosi ±1,5 pp wilgotności.** Dokładanie
precyzji do toru analogowego nie da nic. Trzeba najpierw opanować próbkę.

### Etap 1 — uruchomienie na stole (1–2 dni, koszt 0 zł)

Cel: sprawdzić, czy płytka w ogóle żyje i czy firmware wer. 4 liczy sensownie.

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

**Uwaga po wer. 6:** płytkę optyki trzeba przeprojektować przed drukiem —
otwory na okręgu **R = 10 mm** (nie 33-34 mm), okno **fi 40 mm** (nie 50),
górna komora niższa o 20 mm. Płytka elektroniki bez zmian. Sprawdzić
w `01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf` rozdz. 3 przed wysłaniem
do druku — to najdroższy element całej budowy po laserze.

## Czego świadomie NIE robimy

| Pomysł | Dlaczego nie |
|---|---|
| Lepszy wzmacniacz (np. OPA) | szum już 65–134× poniżej sygnału |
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
