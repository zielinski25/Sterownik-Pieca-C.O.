# PLAN BUDOWY CZUJNIKA NIR — ETAPY, KOSZTY, KOLEJNOŚĆ

Stan na 7.12.2026, po turze 56 (wer. 7 — waga próbki, koniec z 4 niezależnymi kanałami). Dokument żywy — aktualizować po każdym etapie.

> **ZMIANA WER. 7 — przeczytaj przed etapem 2.** Badanie modelu (dokument
> `05_RAPORT_BADANIA_MODELU.pdf`) wykazało, że **cztery kanały NIR nie dają
> czterech niezależnych informacji o próbce.** Przy założeniu, że pochłania
> tylko woda, układ jest *dokładnie* zdegenerowany (kąt między wektorem
> „wilgotność" a „upakowanie" = 180°). Realna sucha masa ratuje go przed
> dokładną degeneracją, ale zostawia uwarunkowanie 114 — czyli szum jest
> mnożony 110×. Policzone: sam dryft źródeł 1,5 % daje błąd ±7,6 pp
> wilgotności. **Rozwiązaniem nie jest lepszy detektor ani piąty kanał, tylko
> zważenie próbki** — wtedy gęstość nasypowa jest drugą zmienną niezależną,
> a wilgotność wychodzi z jednego kanału wprost, bez wzmocnienia szumu.
> Cztery kanały zostają, ale jako redundancja i kompensacja dryftu, nie jako
> cztery równania.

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
| Ch1 890 nm | 82,1 µA | 386 mV | ±0,512 V | 75 % | 96 |
| Ch2 940 nm | 63,8 µA | 300 mV | ±0,512 V | 59 % | 143 |
| Ch3 975 nm | 87,5 µA | 411 mV | ±0,512 V | 80 % | 283 |
| Ch4 1050 nm | 13,7 µA | 65 mV | ±0,512 V | 13 % | 24 |

*(Tabela przeliczona 8.12.2026 ze `stale_projektu.py` — wcześniej stały tu
wartości sprzed poprawki E4 i przed poprawką SNR per kanał: 52,9 / 45,3 /
55,6 / 26,9 µA i SNR 128 / 110 / 134 / 65. Liczby w tamtej wersji były
zaniżone o dzielnik 0,78, a SNR zawyżony, bo czułość widmową Ch3 mnożono
przez wszystkie kanały. Patrz PROWENIENCJA_LICZB.md §2e i §7.)*

**Wszystkie kanały na JEDNYM zakresie** — firmware nie przełącza PGA między
kanałami. Najgorszy SNR to **24 (27,6 dB) na Ch4**. To nadal zapas nad błędem
próbkowania ziarna, ale **Ch4 nie nadaje się na wzorzec mocy lasera** — jest
najsłabszym ogniwem toru i tak trzeba go traktować przy kalibracji.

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
| wer. 4-5 | 1,185 / 1,134 / 0,932 / 0,353 % (wartosci HISTORYCZNE, wycofane) | wzór 3× za duży + pierścień R 33,5 mm |
| **aktualna (wer. 6)** | **0,174 / 0,231 / 0,674 / 0,213 %** | **MC dla prawdziwej geometrii** |

Wszystko z jednego miejsca: `dokumentacja/stale_projektu.py`, który woła
`optyka_mc.py` (Monte Carlo foton po fotonie + całka po siatce + analityka).
Trzy metody zgodne do 1,2 %. **Żadna liczba optyczna nie jest wpisywana do
dokumentów ręcznie.**

### BOM — błąd arytmetyczny do poprawienia w koszyku

Pozycja „4 × 10 Ω równolegle = 36 Ω" była **błędna**: 4 × 10 Ω równolegle
to **2,5 Ω** (prąd **2 A** przy 5 V — spalona dioda i rezystory po 2,5 W
na każdy z czterech 0,25 W), a szeregowo **40 Ω** (85 mA). Właściwa część:
**1 × rezystor 36 Ω / 1 W (PR01-36R)** — prąd 94 mA, moc 0,32 W, bezpieczne.
PR01-36R jest już na liście TME (poz. 8 w LISTA_TME_do_wklejenia.txt).
Sprawdzić koszyk przed zamówieniem.
**Płytki nie zamawiać według wer. 3 ANI wer. 5.** Płytka optyki musi być
przeprojektowana: otwory na okręgu R = 10 mm zamiast 33-34 mm, okno fi 40 mm.
Reszta elektroniki bez zmian.

## Gdzie jesteśmy

| Obszar | Stan | Pewność |
|---|---|---|
| Model optyczny | **przebudowany (wer. 6)** | **wysoka** — 3 niezależne metody zgodne, pierścień R 10 mm |
| Budżet elektryczny + schemat TIA (fotoprądy, Rf, Cf, połączenia) | gotowy — schemat w `dokumentacja/SCHEMAT_TIA_C_O.md` | wysoka — jeden Rf 4,7 kΩ, jeden zakres PGA; schemat pozwala zamówić płytkę; GBW LMC6482 do weryfikacji na stoisku (rozdz. 13 schematu) |
| Dobór części (BOM) | **wymaga korekty koszyka** | 1 × 36 Ω zamiast „4 × 10 Ω" |
| Projekt obudowy + kubka | gotowy (14 s. PDF) | średnia — **geometria optyki zmieniona, płytka do przeprojektowania** |
| Interlock lasera | **zaprojektowany sprzętowo** (rozdz. 4c) | wysoka — do zbudowania i przetestowania |
| Bilans dokładności | gotowy | średnia — oparty na literaturze, nie na pomiarze |
| Firmware | wer. 4, jeden Rf, **jeden zakres PGA** | **skompilowany** (stuby), niesprawdzony na sprzęcie |
| Kalibracja | **nie rozpoczęta** | — to jest następny krok |

### Czego nadal NIE ma i bez czego nie wolno deklarować dokładności

Audyt zewnętrzny słusznie to wytknął — poniższe jest nadal otwarte:

- ~~**Schemat ideowy.**~~ **ZROBIONE w tej turze** — `dokumentacja/SCHEMAT_TIA_C_O.md`: rysunek połączeń TIA (piny BPW34, Rf 4,7 kΩ, Cf 220 pF, ADC ADS1115 0x48, zasilanie 5 V/3,3 V, stany przełączania GPIO) + interlock lasera sprzętowy (klasa 3B, przekaźnik K1 w obwodzie cewki, RESET bez auto-wznowienia). Schemat pozwala zamówić płytkę; pozostała tylko weryfikacja GBW LMC6482 i kompensacja offsetu na stoisku (rozdz. 13 schematu).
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

Kolejność wynika z jednego faktu z bilansu dokładności: **elektronika ma 24–283×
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

### Etap 2 — opanowanie próbki: WAGA + objętość + TEMPERATURA (3–5 dni, koszt ~120 zł)

To jest etap, który decyduje o dokładności. Bez niego reszta nie ma sensu —
i to nie jest ostrożność, to wynik obliczenia z dokumentu 05.

**2.1 Waga (nowe w wer. 7, BOM +1 poz.)**
Kupić wagę 0,1 g (kuchenna, ~60 zł). Ważyć **każdą** próbkę przed nasypaniem.
Masa próbki w kubku ~195 g → błąd 0,1 g to 0,05 %. To 8× lepszy zapas niż
potrzeba.

**2.2 Objętość**
Zmierzyć realną objętość kubka do kreski (woda z biurety albo strzykawki,
albo obliczyć z wymiarów i sprawdzić wodą). Zapisać jako `V_KUBKA`.
Gęstość nasypowa: `rho_b = m / V_KUBKA`.

**2.3 Wyliczenie S**
```
porowatosc  eps = 1 - rho_b / 1.37        (1,37 g/cm3 = gestosc wlasciwa)
S           = S_0 * (rho_b / 0.78)        (S_0 = 2,0 1/cm dla rho_b = 0,78)
```
Literatura (Kansas State): rho_b pszenicy 718–805 kg/m³, ściśliwość zasypu
4,84–7,99 %. Skrajne ubicie zmienia S o 8 % → bez wagi to **1,2 pp**
wilgotności, czyli 2,4× więcej niż cały budżet błędu.

**2.4 Procedura nasypywania (nadal obowiązuje)**
Ta sama ilość ziarna, kubek napełniany po krawędź, bez strząsania, docisk
200 g na wierzchu. Waga **nie zastępuje** powtarzalności — ona ją *mierzy*
i pozwala ją skorygować w obliczeniach.

**2.5 Test powtarzalności**
20 nasypywań tej samej próbki, dla każdego: masa, objętość, A na wszystkich
kanałach. Policz rozrzut A **przy skorygowanej gęstości** (nie surowego A).

Kryterium: po korekcie o gęstość rozrzut MC < 0,3 pp. Surowy rozrzut A może
być większy — to jest oczekiwane i właśnie dlatego jest waga.

**2.6 Czego NIE robić**
Nie próbować „naprawiać" rozrzutu przez zmianę kanałów, uśrednianie
czterech kanałów ani stosunki typu R890/R975. Sprawdzone: przy α_dry = 0
stosunki są **identyczne** dla próbek 12,8 % i 20 % (dokument 05, rozdz. 1).

**2.7 Temperatura ziarna — DS18B20 (nowe w wer. 8b, BOM +2 poz.)**

**Dlaczego.** Audyt 8.12.2026 wykazał, że temperatura ziarna nie była w projekcie
mierzona w ogóle. To luka, nie drobiazg:

- USDA Handbook 44 (5.57) wymaga zakresu min. **10–30 °C** i zakazuje
  pokazywania wyniku poza nim.
- Purdue Extension: powyżej 32 °C mierniki nie mają żadnej dokładności;
  gorące ziarno jest zaniżane o **1–2 punkty**, zanim ostygnie.

**Co kupić.** DS18B20 w obudowie **hermetycznej** (sonda stalowa z kablem) —
8–12 zł. Plus rezystor 4,7 kΩ podciągający linię 1-Wire.

**Gdzie zamontować.** W ziarnie, ~20 mm głęboko, przy ściance kubka po stronie
przeciwnej do Ch3 — z dala od okna i od diod. Sonda fi 6 mm w kubku fi 80 mm
to <1 % przekroju, ale jej objętość **odjąć** przy liczeniu gęstości nasypowej.

**Czego to NIE robi.** Nie koryguje temperatury automatycznie. Nie znamy
współczynnika dla naszego układu (refleksja 45 mm) — nie ma go w żadnej nocie.
DS18B20 jest po to, żeby **zmierzyć** temperaturę przy każdej próbce w etapie 3,
a korektę dopasować z danych. Dokładnie ta sama logika co waga: najpierw
mierzyć, potem korygować.

**Dodatkowo w firmware.** Blokada wyniku poza 10–30 °C (wymóg HB44) —
zamiast liczby pokazać „T poza zakresem". To 5 linijek kodu i zero kosztu.

**Test (etap 2.7).** Zmierzyć tę samą próbkę w ~15 °C i ~25 °C (np. ziarno
przechłodzone w zamrażarce vs w pokoju, wyrównane w zamkniętym słoiku po 2 h).
Różnica w odczycie da **pierwsze oszacowanie** współczynnika temperaturowego.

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
2. Dopasować model **z gęstością jako jawną zmienną** (wer. 7):
   `MC = c0 + c1·A0 + c2·A1 + c3·dA + c4·(T−20) + c5·rho_b`
   regresją najmniejszych kwadratów. Człon `c5·rho_b` jest tym, który
   rozdziela wilgotność od upakowania — bez niego regresja wpasuje
   upakowanie w wilgotność i błąd walidacji wyjdzie fałszywie mały.
   Alternatywa: model fizyczny `MC = f(F(R), S)` z S z wagi (dok. 05, §6.1).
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
| Lepszy wzmacniacz (np. OPA) | szum już 24–283× poniżej sygnału |
| Zewnętrzny ADC 24-bit | ADS1115 ma 281 LSB na 1 pp — zapas 100× |
| Soczewka / kolimator | MC pokazał 0,86× — pogarsza |
| Chłodzenie lasera | 386 mW na LM317, laser 23 mW — zimny |
| Kanał 996 nm (izozbestyczny) | **odłożony, nie odrzucony** — patrz niżej |
| Piąty kanał optyczny zamiast wagi (wer. 7) | nie rozdzieli wilgotności od upakowania — oba zależą od tej samej kombinacji K/S |
| Ratowanie upakowania stosunkami kanałów | przy α_dry = 0 stosunki są **identyczne** dla 12,8 % i 20 % (dok. 05, rozdz. 1) |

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
| Ubicie próbki gorsze niż ±20 % | **niskie po wer. 7** | waga mierzy gęstość wprost — ubicie przestaje być zakłóceniem, staje się zmienną |
| Waga niedokładna / kubek o złej objętości | niskie | błąd S 1 % → 0,18 pp; kubek sprawdzić wodą z biurety |
| Dryft źródeł > 0,3 %/K | średnie | monitor fotodioda + tablica Vf(T) w firmware; bez tego ±7,6 pp (dok. 05, §5.4) |
| Pasmo lasera przesunięte (965–990 nm) | niskie | zmierzyć spektrometrem, dobrać filtr |
| Ziarno inne niż pszenica | pewne | osobna kalibracja dla każdego gatunku |
| Wilgotność > 20 % | średnie | rozcieńczyć próbkę suchym ziarnem o znanej masie |

## Koszty — podsumowanie

| Etap | Koszt | Uwaga |
|---|---|---|
| 1. Uruchomienie | 0 zł | **części NIE są zamówione** — koszyk w TME usunięty 8.12.2026, trzeba złożyć zamówienie od zera (lista: ZMIANY_W_ZAKUPACH.md) |
| 2. Opanowanie próbki | ~122 zł | **waga 0,1 g (~60 zł, wer. 7)**, **DS18B20 + R (~12 zł, wer. 8b)**, miarka, docisk, słoiki |
| 3. Wzorce | ~100 zł | piekarnik jest, potrzebna waga 0,01 g |
| 4. Kalibracja | 0 zł | obliczenia |
| 5. Obudowa | wg BOM | wydruk / sklejka |
| **RAZEM dodatkowo** | **~222 zł** | + zamówienie główne TME wg ZMIANY_W_ZAKUPACH.md |

Najdroższym pojedynczym elementem projektu nie jest elektronika, a **waga
laboratoryjna 0,01 g** (~120 zł), jeśli jej nie masz. Bez niej etap 3
nie ma sensu.

**Waga 0,1 g do etapu 2 to nie dodatek — to warunek poprawności.** Bez niej
cztery kanały próbują wyliczyć dwie niewiadome z tych samych danych
(uwarunkowanie 114, dryft 1,5 % → ±7,6 pp). Z nią wilgotność wychodzi
z jednego kanału wprost, a błąd spada do ±0,3 pp. Koszt 60 zł wobec
ryzyka, że cała kalibracja pójdzie do kosza — najlepszy stosunek
w całym projekcie.
