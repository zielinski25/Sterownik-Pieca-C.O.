# Symulator regulacji klapa/syberek (trociniak) – 01.12.2026

```
python3 narzedzia/symulator-serw/symulator.py --png symulacja-warianty.png
```
Wymaga `numpy` (+ `matplotlib` do wykresu). `model.py` – ładowanie eksportu RTDB i odtworzenie nocy.

## Model kotła

Krok 1 min. `u` = „powietrze” 0..1 z geometrii (klapa 16×7 cm na zawiasie, syberek pół‑motylek):

```
u     = (leak + (1-leak)·A_klapy(k)) · D_syberka(s)^q      A = min(1, 161·sin k / 112),  D = 1 − ½·cos s
F    += (u − F)/τ                                           ogień nadąża za powietrzem, τ = 10 min
dT/dt = a·F·(1+z) − b·(T − Tref)   [K/h]                    a = 10,9  b = 0,55  Tref = 42  leak = 0,45  q = 3
```
`z` = wolne zakłócenie mocy (paliwo, ciąg, wilgotność trocin) ±15 % / ±30 % + skok +30 % po 6 h; szum czujnika
0,3 / 0,7 K. Odbiór przez pompę 1/20 siedzi w `b` – jest taki sam we wszystkich wariantach.

Kalibracja: 34 cykle pompy z nocy 30.11→1.12 (ΔT na cykl vs pozycje serw). R² ≈ 0,36 – reszta to szum
czujnika (±1 K na 21 min = ±3 K/h) i paliwo. Model trafia w trend i w punkt równowagi (u* ≈ 0,66 → klapa ≈ 15°),
nie w każdy cykl. `kalibracja-noc-30-11.png` – odtworzenie nocy z prawdziwymi pozycjami serw.

**Uwaga do czujnika `ogrz`:** między impulsami pompy odczyt spada o 2–5 K (stojąca woda w rurze) i wraca przy
impulsie. Wiarygodny jest tylko odczyt przy pracującej pompie (`temperaturaOgrzewaniaSrednia`) – dlatego
regulator ma sens **raz na cykl pompy**, a nie co 5 min na surowym `ogrz`.

## Warianty

| | regulator | decyzja |
|---|---|---|
| A | obecny `servo()`, nastawy nocne 30 %/30 %, odchył 5, ×2, hist 3 | co cykl pompy (21 min) |
| B | obecny `servo()`, nastawy 01.12: 5 %/10 %, odchył 4, ×2, hist 2 | 21 min |
| B3 | obecny `servo()`, nastawy 01.12 + **limity zakresu AUTO: klapa ≤ 45°, syberek ≥ 45°** (start ze 180°) | 21 min |
| C | obecny `servo()` + kroki po **powierzchni** (10 % otworu) + **blokada trendu** (nie otwieraj gdy T rośnie > 1 K/h, nie zamykaj gdy spada) + syberek nie niżej 45° | 21 min |
| D | **PI w dziedzinie powierzchni z predykcją** (T + nachylenie·30 min), odwrotna geometria → (k, s) | 21 min |
| E | jak D | co 5 min (timer) |

## Wyniki (8 losowań, 12 h, ocena po 2 h rozruchu)

```
scenariusz łagodny (zakł. ±15 %, szum 0,3 K)
wariant                                   w±2K[%]  RMS[K]    min    max    śr.  ruchy
A obecny, nastawy nocne (start 180°)           47    2.43   50.0   60.7   55.3     10
A2 obecny, nastawy nocne (start 27°)           54    2.26   50.8   60.3   55.3      9
B obecny, nastawy 01.12 (start 180°)           43    3.42   50.0   63.9   56.8     20
B2 obecny, nastawy 01.12 (start 27°)           69    1.78   51.3   59.6   55.3     12
B3 obecny 5/10, limity k≤45 s≥45               72    1.67   51.9   59.3   55.3     11
C obecny + powierzchnia + trend                72    1.72   52.5   58.8   56.1      7
D PI+predykcja, co cykl pompy (21)            100    0.66   53.0   56.5   55.1     28
E PI+predykcja, co 5 min (timer)               93    0.78   51.8   56.2   54.9    133

scenariusz ostry (zakł. ±30 %, szum 0,7 K)
A obecny, nastawy nocne (start 180°)           57    2.52   49.3   61.2   55.2     10
A2 obecny, nastawy nocne (start 27°)           58    2.43   49.2   61.2   55.2     10
B obecny, nastawy 01.12 (start 180°)           48    4.07   49.6   66.1   56.9     20
B2 obecny, nastawy 01.12 (start 27°)           65    2.14   50.5   60.2   55.3     15
B3 obecny 5/10, limity k≤45 s≥45               68    1.94   50.6   59.7   55.1     14
C obecny + powierzchnia + trend                55    2.14   52.0   59.7   55.6     10
D PI+predykcja, co cykl pompy (21)             88    1.07   51.8   57.6   54.7     31
E PI+predykcja, co 5 min (timer)               62    2.20   49.0   57.4   53.4    138
```

Odporność D na błąd modelu (τ 10→30 min, a ±40 %, leak 0,3–0,6): RMS 0,5–1,0 K, max ≤ 57,7 – regulator
nie zależy od dokładnych parametrów, bo człon całkujący sam znajduje punkt równowagi.

## Wnioski

1. **Obecny algorytm z dowolnymi nastawami nie utrzyma pasma ±2 K** – to regulator dwustawny z krokiem na
   opóźnionym obiekcie: zawsze cykl graniczny (A: 50–61). Mniejsze kroki (B2) zawężają go do 51–60 i tylko
   gdy klapa startuje blisko równowagi; **ze 180° wariant B jest gorszy od A** (15 cykli = 5 h schodzenia).
   Jeśli zostajesz przy 5 %/10 % – **ustaw najpierw ręcznie klapę na ~25°** i dopiero włącz AUTO.
2. **Timer co 5 min nic nie daje** (E ≤ D), a przy szumie czujnika szkodzi – pomiar jest wiarygodny tylko przy
   impulsie pompy. Cykl 21 min wystarcza, bo stała czasowa kotła to ~1,8 h, a ognia ~10–30 min.
3. **Zysk daje struktura regulatora, nie częstotliwość**: (a) sterowanie *powierzchnią*, nie kątem (klapa jest
   liniowa tylko w 0–45°, syberek tylko w 45–90°), (b) predykcja o 30 min kasuje opóźnienie, (c) całka znajduje
   równowagę i trzyma ją przy zmianie paliwa (skok +30 % po 6 h: D wraca w ≤ 1 h bez przestrzału).
4. **Limity zakresu (B3)** – klapa nie wyżej niż 45°, syberek nie niżej niż 45° – to najtańsza zmiana firmware
   (2 stałe + 2 parametry): ze startu 180° daje wynik jak B2 ze startu 27°, usuwa 5‑godzinne schodzenie ze 180°
   i ×2 nie dusi już syberkiem do 36°. Nie zmienia natury regulatora (dalej huśtawka 51–60), ale usuwa jej
   najgorsze przypadki. Syberek przy limicie klapy 45° rusza się po 5 wywołaniach (105 min) zamiast po 20.
5. Koszt: ~30 ruchów serw na noc zamiast 10 – ale ruchy po 2–5°, nie po 54°.

## Propozycja do firmware 3.58.29 (TrybSerwa = 1, AUTO)

```cpp
// nowe parametry (NVS, ustawParametrPieca): kpServo=0.04, kiServo=0.025, predServo=30 (min),
// przeciekKlapy=45 (%), wykladnikSyberka=3, klapaMaxAuto=45 (°), syberekMinAuto=45 (°)
static float uServo = -1, ePoprz = 0, tPoprz = NAN; static unsigned long tsPoprz = 0;

void servoPI(float T /* temperaturaOgrzewaniaSrednia */) {
  unsigned long teraz = millis();
  if (uServo < 0) { uServo = uZPozycji(pozycjaKlapa, pozycjaSyberek); tPoprz = T; tsPoprz = teraz; ePoprz = 0; }
  float dtMin = (teraz - tsPoprz) / 60000.0f; if (dtMin < 1) return;
  float nach = (T - tPoprz) / dtMin;                      // K/min
  float Tp = T + nach * predServo;                        // predykcja
  float e = tempZadServo - Tp;
  float du = kpServo * (e - ePoprz) + kiServo * e * (dtMin / 21.0f);
  uServo = constrain(uServo + du, uMin(), 1.0f);          // uMin = leak * D(syberekMinAuto)^q
  ePoprz = e; tPoprz = T; tsPoprz = teraz;
  int k, s; mapujU(uServo, k, s);                         // odwrotna geometria, patrz symulator.py
  if (abs(k - pozycjaKlapa) >= 2 || k == 0 || k == klapaMaxAuto) zlecServoRuch(ruchKlapy, ..., k, ...);
  if (abs(s - pozycjaSyberek) >= 3 || s == 90 || s == syberekMinAuto) zlecServoRuch(ruchSyberka, ..., s, ...);
}
// mapujU: if (u >= leak) { A = (u-leak)/(1-leak); k = asin(A*112/161) [°], s = 90; }
//         else           { D = pow(u/leak, 1.0/q); s = max(syberekMinAuto, acos(2*(1-D)) [°]); k = 0; }
```
Wywołanie: w tym samym miejscu co dziś `servo()` (przejście pompy ON→OFF), żadnych nowych timerów.
Tryb ręczny i zakres 0–180° bez zmian. Ochrona: przy T > 70 °C natychmiast k = 0, s = syberekMinAuto, reset całki.

## Strojenie nastaw pod 3.58.29 „zakres roboczy serw” (`strojenie.py`, 01.12)

Zmiana w firmware: 100 % klapy = `katMaxKlapy` (zamiast 180°), 0 % syberka = `katMinSyberka` (zamiast 0°).
Skoki w % liczą się od nowego zakresu, AUTO nie wychodzi poza zakres, klapa stojąca powyżej `katMaxKlapy`
(np. 180° po rozpalaniu) wraca jednym ruchem na `katMaxKlapy`. `ServoSkalowany` w `strojenie.py` = ta logika 1:1.

Siatka: katMax {18…180} × katMin {0…60} × skokKlapy {5…100 %} × skokSyberka {5…33 %} × hist {1,2,3} ×
odchył {3…6} × mnożnik {1,2} – ok. 2000 konfiguracji, każda 8 losowań × 2 scenariusze (łagodny/ostry), start ze 180°.

Co wyszło (RMS = odchylenie od 55 °C po 2 h rozruchu, uśrednione po scenariuszach):

| | katMax | katMin | skok klapy | skok syberka | hist | odchył | ×  | RMS | w ±2 K | max |
|---|---|---|---|---|---|---|---|---|---|---|
| **K3 – rekomendacja** | **36** | **45** | **33 % (11°)** | **10 % (4°)** | **1** | **3** | 2 | 1,18 | 88 % | 58,0 |
| K1 | 45 | 45 | 50 % (22°) | 20 % (9°) | 1 | 3 | 1 | 1,09 | 93 % | 58,2 |
| K2 | 45 | 45 | 33 % (14°) | 10 % (4°) | 1 | 4 | 2 | 1,21 | 90 % | 58,5 |
| K5 „ostrożny” | 45 | 45 | 20 % (9°) | 10 % (4°) | 2 | 4 | 2 | 1,67 | 73 % | 59,2 |
| K0 dzisiejsze skalowanie, 5 %/10 %, hist 2 | 180 | 0 | 5 % (9°) | 10 % (9°) | 2 | 4 | 2 | 3,74 | 44 % | 66,1 |

Odporność (11 przypadków: klapa nasyca się przy 35° lub 60° zamiast 44°, moc +40 %/−25 %, ogień τ 30 min,
przeciek 0,30/0,60, szum czujnika 1,2 K, start przegrzany 62 °C ze 180°, start zimny 45 °C z 0°):

| | średni RMS | najgorszy max | średnio w ±2 K |
|---|---|---|---|
| K3 | 1,44 | **59,7** | 81 % |
| K1 | 1,43 | 60,9 | 82 % |
| K2 | 1,49 | 60,4 | 80 % |
| K5 | 1,79 | 61,1 | 69 % |
| K0 (dziś) | 3,70 | 70,8 | 44 % |

Wnioski ze strojenia – wbrew intuicji „małe kroki = stabilniej”:
1. **Histereza 1 K i odchył 3** wygrywają zawsze – regulator ma reagować od razu, bo i tak działa raz na 21 min
   i kocioł ma 20 min opóźnienia; czekanie, aż odjedzie o 2–3 K, tylko powiększa huśtawkę. Szum czujnika
   (nawet 1,2 K) nie szkodzi, bo decyzja idzie ze średniej przy pracującej pompie.
2. **Krok klapy ~1/3 zakresu roboczego** (11–14°) jest lepszy niż 9° i dużo lepszy niż 2–5°: przy decyzji co 21 min
   regulator musi w 1–2 ruchach przejść przez punkt równowagi (≈15–20°), inaczej goni kocioł z opóźnieniem.
   Skok 5 % w nowym skalowaniu (2°) byłby za drobny.
3. **Mnożnik ×2 nie ma znaczenia** (×1 ≈ ×2) – przy odchyle 3 i zakresie 36° i tak nie ma czego podwajać. Zostaje 2.
4. **Syberek prawie nie pracuje** (klapa 0…36° pokrywa równowagę), więc jego skok i dolny kąt mało ważą;
   45° / 10 % trzyma go w strefie, gdzie coś zmienia, i nie pozwala ×2 zdusić do 36°.
5. Zakres klapy 36 vs 45 – różnica w granicach szumu; 36 ma najmniejszy najgorszy przypadek. Jeśli przy piecu
   `klapa 36` nie jest jeszcze pełnym otworem – ustawić 45 (K2) bez innych zmian.
6. Przy mocy −25…−40 % (mało paliwa) żaden regulator nie trzyma 55 – kocioł nie dociąga; to nie jest problem nastaw.

**Nastawy po wgraniu 3.58.29:** `katMaxKlapy 36`, `katMinSyberka 45`, `skokKlapy 33`, `skokSyberka 10`,
`histerServo 1`, `odchylTemp 3`, `mnoznik 2`, `tempZadServo 55`, pompa 1/20 bez zmian.

## Rezerwa poza zakresem roboczym? (`rezerwa.py`, 01.12)

Pytanie: czy gdy temperatura ucieka poza histerezę / odchył, regulator powinien móc zejść syberkiem poniżej
`katMinSyberka` (do 0°) albo otworzyć klapę powyżej `katMaxKlapy` (do 63° / 180°)? `rezerwa.py` dokłada taką
regułę do semantyki 3.58.29 (próg uruchomienia 1 / 3 / 5 / 8 K, krok zwykły albo jeden skok) i porównuje na
nastawach K3 w 10 przypadkach odporności + 4 „ogień poza kontrolą”. Wynik w `rezerwa-wynik.txt`: **brak poprawy**
(średni RMS 1,71 we wszystkich wariantach; max temperatury identyczne). W realistycznych przypadkach syberek nie
dochodzi nawet do 45°; przegrzania biorą się z opóźnienia ognia, nie z braku „siły domykania”. Skrajne przegrzania
obsługuje alarm (`progAlarmTemp`, oba serwa do 0 + pompa), nie regulator.

## Eksploracja pomysłów (`eksploracja.py`, 01.12) – 37 000 symulacji, 12 rodzin pomysłów

Każdy pomysł ma własną siatkę nastaw (etap 1, ocena nominalna 12 dób), top każdej rodziny + kombinacje idą do
12 przypadków odporności (etap 2). Baza: 3.58.29 z K3. Wynik: `eksploracja-wynik.txt`, wykres `eksploracja-predykcja.png`.

| pomysł | nominalnie RMS | odporność RMS (12 przyp.) | ruchy/12 h | uwagi |
|---|---|---|---|---|
| 3.58.29 K3 (baza) | 1,16 | 1,56 | 15 | |
| **predykcja 30 min** (decyzja na T + nachylenie·30 min) | **0,71** | **1,00** | 17 | jedna linijka w `servo()`, bez timera; max 60,3→58,5 |
| blokada trendu + hist 0 | 0,78 | 1,16 | 19 | gorzej przy szumie/tau 30 |
| timer 5 min + hist 0 | 0,83 | 1,21 | ~100 | serwa chodzą co 5 min |
| timer 7 min + trend + predykcja 10 + krok prop. | 0,60 | 0,86 | 73 | = PI, ale 5× więcej ruchów |
| PI + predykcja (3.58.30) | 0,70 | 0,89 | 30 | |
| asym. histereza / asym. kroki / debounce / min. uchylenie / kolejność serw / „powrót do równowagi” / krok proporcjonalny | 1,04–1,50 | 1,31–1,87 | — | bez istotnego zysku lub gorzej |

Wniosek: **predykcja** to jedyna pojedyncza cecha, która daje duży zysk (−40 % błędu nominalnie, −36 % w odporności,
niższe maksima w każdym przypadku poza szumem 1 K) kosztem ~2 ruchów serw więcej na dobę i jednej zmiennej
(poprzednia temperatura) w firmware. Reszta pomysłów albo nic nie daje, albo wymaga timera i mnoży ruchy serw.

## Eksploracja 2 – struktury regulatora, timer, sprzęt (`eksploracja2.py`, 01.12) – 40 000 symulacji

Wspólny język „otwarcie” o = 0…100 (0–50 syberek 45→90°, 50–100 klapa 0→36°) pozwala porównać 12 STRUKTUR:
dwustan (+predykcja, +min. odstęp, +regresja 3 próbek, +timer 5/7/10 min), asymetryczne wyprzedzenie, 3-progowy,
momentum, tablica rozmyta, PI/PID na otwarciu, regulator modelowy (moc ognia z nachylenia → potrzebne otwarcie),
MPC-lite, PWM klapy, oraz sprzęt: czujnik spalin (kaskada) i wentylator nadmuchu. Każda struktura ma siatkę nastaw,
4 najlepsze dostraja Nelder–Mead, finaliści idą do 12 przypadków odporności + dodatek z błędnym modelem w regulatorze.
Pełny wynik: `eksploracja2-wynik.txt`. Ruchy = ruchy obu serw razem na 12 h.

| budżet ruchów serw | najlepszy wariant | RMS odporność | najgorsze max | ruchy/12 h |
|---|---|---|---|---|
| jak dziś (15) | 3.58.29 K3 | 1,56 | 60,9 | 15 |
| ~17 | **K3 + predykcja 30 min** (jedna linijka w `servo()`) | 0,99 | 58,5 | 17 |
| ~25 | **regulator modelowy przy cyklu pompy** (Kc 0,08, Ki 0,003, lead 20, min. ruch 8) | 0,85 | 58,4 | 26 |
| ~25 | PI na otwarciu (Kp 2, Ki 0,4, lead 20, min. ruch 8) | 0,88 | 57,1 | 24 |
| ~70 | modelowy co 10 min (timer) | 0,79 | 57,3 | 66 |
| ~120 | PI co 5 min | 0,77 | 56,6 | 126 |
| sprzęt | czujnik spalin, kaskada (co 2 min) | 0,66 (0,79 przy 126 ruchach) | 56,8 | 126–274 |
| sprzęt | wentylator nadmuchu | 0,80 – **jedyny, który trzyma 55 °C przy słabym paliwie** (moc −40 %: 1,0 zamiast 2,1) | 59,3 | 49 |

Nie opłaca się: PWM klapy (1,38, max 65), momentum (1,1–1,2), tablica rozmyta (≈1,0), 3-progowy (≈1,0), MPC-lite
(0,94–1,02 – nie lepszy od prostego modelowego), sam timer bez dodatkowych ruchów (min. odstęp 15 min → 0,98 = tyle,
co predykcja przy cyklu pompy). Regulator modelowy jest odporny na błędny model (b ×0,6/×1,5, Tref 36/48, a i b ×0,6,
tau 5, q 2 – dodatek na końcu wyniku), bo człon całkujący koryguje punkt równowagi.

## Eksploracja 2 – „sky is the limit” (`eksploracja2.py`, 01.12) – 1878 konfiguracji, 26 000 symulacji, 16 rodzin

Symulator krokowy co 1 min (regulator sam decyduje, kiedy działać), 14 przypadków odporności (dodane: paliwo
wypalające się −40 %/12 h, dwa dosypania). Rodziny: predykcja kwadratowa / asymetryczna, **zdarzeniowy** (pomiar co
minutę, ruch gdy przewidywana T wyjdzie z pasma, minimalny odstęp), okres adaptacyjny, krok adaptacyjny (Rprop),
PD przyrostowy, PID pozycyjny, MPC-lite (model kotła w firmware), uczące się wyprzedzenie, przycisk „dołożyłem”
(feedforward), czujnik spalin (kaskada i predykcja z mocy), PWM klapy, kombinacje. Wyniki: `eksploracja2-wynik.txt`,
wykres `eksploracja2-zdarzeniowy.png`.

| regulator | odporność RMS (14 przyp.) | najgorsze max | ruchy/12 h | wymaga |
|---|---|---|---|---|
| 3.58.29 K3 | 1,51 | 60,3 | 15 | — |
| K3 + predykcja 30 (co 21 min) | 1,01 | 58,3 | 17 | 1 zmienna w servo() |
| **zdarzeniowy** (co 1 min, EMA 0,3, nachylenie z 20 min, lead 30, ruch co ≥10 min, kroki K3) | **0,76** | **56,9** | 29 | timer 1 min + bufor 20 odczytów |
| PD przyrostowy co 7 min | 0,84 | 57,0 | 70 | timer |
| MPC-lite co 7 min | 0,91 | 57,8 | 66 | model kotła w firmware |
| PI + predykcja (3.58.30 wg planu) | 0,89 | 59,4 | 30 | timer/PI |
| czujnik spalin (kaskada) | 0,95 | 58,1 | 60 | **nowy czujnik** – w tym modelu nic nie daje ponad nachylenie T |
| przycisk „dołożyłem” | 1,01 (+zdarzeniowy: 0,76) | — | — | zysk ≈ 0 |
| PWM klapy | 1,32 | 65,4 | 84 | nie |

Wniosek: **regulator zdarzeniowy** bije zaplanowany PI (0,76 vs 0,89) przy tej samej liczbie ruchów, zachowuje
logikę kroków i nastawy z 3.58.29 (zrozumiałe dla użytkownika) i ma płaskie optimum (tabela wrażliwości w wyniku).
To jest kandydat na 3.58.30 zamiast PI.

## Eksploracja 3 – ulepszenia regulatora zdarzeniowego (`eksploracja3.py`)

Punkt wyjścia: zwycięzca rundy 2 (zdarzeniowy co 1 min, lead 30, odstęp 10/10, okno 20, EMA 0,3, kroki K3).
Pytanie: da się go jeszcze poprawić? 11 pomysłów (Z0–Z10), 19 przypadków odporności (14 z rundy 2 + rozpalanie
od 30 °C, zmiana zadanej 55→60, podmuchy wiatru ±25 %, czujnik zamrożony 30 min, szum 1,5 K + zakłócenia ±45 %).
Uruchomienie: `python3 eksploracja3.py > eksploracja3-wynik.txt` (~19 min, 8 rdzeni; `--szybko` ~3 min).

| lp | wariant | RMS (19 przyp.) | najgorsze max | ruchy/12 h |
|---|---|---|---|---|
| 1 | **Z4 kompensacja własnych ruchów (Smith)** lead 45, odstęp 5/5, wzmocnienie ×1,5, tau 15 | **0,73** | 60,6 | 48 |
| 3 | Z4 Smith na nastawach rundy 2 (odstęp 10/10) | 0,78 | 60,9 | 27 |
| 4 | Z3 filtr alfa-beta zamiast EMA+regresji | 0,80 | 61,1 | 29 |
| 7 | **Z0 zdarzeniowy (runda 2) – odniesienie** | **0,80** | 60,9 | 31 |
| – | Z2 odstęp zależny od błędu, Z5 dwa horyzonty, Z7 ochrona czujnika | 0,80 | – | 31–32 |
| 11 | Z8 strojenie odpornościowe (500 losowych nastaw) | 0,81 | 61,1 | 70 |
| 12 | Z6 pozycja docelowa (PD) | 0,81 | 61,1 | 47 |
| 14 | Z9 tablica decyzyjna 7×5 nauczona (hill-climbing) | 0,82 | 61,5 | 21 |
| 15 | Z1 krok proporcjonalny do błędu | 0,83 | 60,8 | 33 |

Wnioski:
* **Regulator zdarzeniowy z rundy 2 jest już blisko optimum.** Żadna zmiana nie daje skoku – najlepsza (Smith)
  poprawia RMS o 9 % kosztem +55 % ruchów serw. Strojenie losowe (Z8) i uczenie tablicy (Z9) nie znalazły nic
  lepszego niż nastawy ręczne – to dobry znak, że nastawy nie są przypadkowe.
* Kompensacja własnych ruchów (Smith) = do przewidywania dodajemy skutek ruchów, które już wykonaliśmy, a których
  czujnik jeszcze nie widzi (0,14 K/h na 1° klapy, 0,10 K/h na 1° syberka, zanik 15 min). Dzięki temu regulator
  nie "dokłada" drugiego kroku, zanim pierwszy zadziała. Zysk głównie przy dużej mocy (+80 %: 0,34 vs 0,50)
  i po dosypaniu (0,36 vs 0,46). Kandydat na 3.58.31, jeśli zdarzeniowy w praktyce będzie "dokładał" za dużo.
* **Zadana 60 °C jest na granicy klapy 36°** – równowaga przy klapie 36 i syberku 90 to w modelu 60,1 °C;
  dojście 55→60 trwa ~3 h dla każdego regulatora. Kto chce 60 °C, musi podnieść `katMaxKlapy` do ~45–50.
* Rozpalanie od 30 °C: 3,5 h do 55 °C, bez przeregulowania (max 55,3–55,7).
* Czujnik zamrożony (stała wartość 30 min): zdarzeniowy sam przestaje ruszać serwami (nachylenie 0) –
  osobna ochrona niepotrzebna. Dodatkowo: warto w firmware traktować brak zmiany odczytu >20 min jako
  usterkę czujnika i przejść na bezpieczne 0/90.
* Moc −40 % (2,1–2,3) i wypalanie paliwa (1,2) pozostają nierozwiązywalne regulacją – to brak paliwa/ciągu.

Wykres: `eksploracja3-smith.png` (nominalnie, zmiana zadanej, rozpalanie od 30 °C).
Rekomendacja dla 3.58.30 bez zmian: regulator zdarzeniowy z rundy 2 (prostszy, 31 ruchów); Smith jako opcja później.

## Eksploracja 4 – pompa 1/20 i artefakt czujnika `ogrz` (`eksploracja4.py`)

Pytanie użytkownika: „czy bierzesz pod uwagę pracę pompy?". W rundach 1–3 pompa była tylko uśredniona w odbiorze `b`,
a czujnik `ogrz` był idealny. Tu dochodzi: (a) jawny impuls pompy – 1 min ON co 21 min zabiera 1,5 K (lub 2,5 K) naraz;
(b) **artefakt czujnika**: między impulsami woda w pionie stoi i stygnie, odczyt opada o 2–5 K (tau ~8 min) i wraca przy
włączeniu pompy – tak wygląda prawdziwy `ogrz` w nocy 30.11→1.12. 10 wariantów × 12 przypadków × 12 dób.

| wariant | RMS (12 przyp.) | najgorsze max | ruchy/12 h |
|---|---|---|---|
| **P4 zdarzeniowy + korekta artefaktu** (uczy się skoku odczytu przy włączeniu pompy) | **0,97–0,99** | 58,3 | 54 (po dostrojeniu odstęp 15/15, okno 30: 0,93 / 30) |
| P1 predykcja 30 min co cykl pompy (runda 1) | 1,33 | 60,1 | 17 |
| P3 zdarzeniowy na odczycie zatrzaśniętym (tylko przy pompie ON) | 1,48 | 59,3 | 43 |
| P0 baza 3.58.29 K3 (co cykl pompy) | 1,75 | 62,7 | 14 |
| **P2 zdarzeniowy NAIWNY na surowym odczycie co minutę** | **1,76** (idealny czujnik 0,78 → artefakt 3,5 K 1,85 → 5 K 2,19) | 61,0 | 46 |
| P7 per-cykl z nachyleniem z 3 impulsów | 2,2–2,8 | 66 | 37 |

Wnioski:
* **Zdarzeniowy co 1 min na surowym `ogrz` NIE DZIAŁA** – artefakt czujnika (spadek 3,5 K między impulsami) wygląda
  dla niego jak „temperatura leci 10 K/h w dół" i otwiera klapę bez powodu. Wynik gorszy niż obecna baza.
  To jest realne zagrożenie dla planu 3.58.30 i trzeba je obsłużyć w firmware.
* **Korekta artefaktu ratuje sprawę**: `T_kor = ogrz + D̂·(1 − exp(−τ/8 min))`, gdzie τ = minuty od końca impulsu
  pompy, a D̂ = uczony (EMA 0,1–0,3) skok odczytu przy włączeniu pompy. Działa przy złym kształcie (tau 5 lub 12
  zamiast 8), przy artefakcie 2–5 K, przy zmienności ±60 %. Z korektą zdarzeniowy = 0,93–0,99 vs idealny czujnik 0,78–0,88.
* Sam impuls pompy (piła 1,5 K co 21 min) kosztuje: zdarzeniowy z idealnym czujnikiem 0,78 zamiast 0,53 z rund 2–3.
  Większy impuls (2,5 K) pogarsza wszystkich o ~0,3.
* Alternatywa sprzętowa: czujnik w płaszczu/króćcu kotła (bez stojącej wody) – wtedy korekta zbędna.
* Dla 3.58.30: zdarzeniowy **musi** dostać korektę artefaktu (kilkanaście linii: licznik minut od impulsu pompy,
  skok przy włączeniu, EMA, poprawka) albo pracować wyłącznie na odczytach przy pompie ON (wariant P1 – gorszy, 1,33).
  Nastawy: lead 30, odstęp 15/15, okno 30, EMA 0,2, tempo uczenia 0,1.

Wykres: `eksploracja4-pompa.png` (surowy odczyt vs prawda vs korekta; baza / naiwny / z korektą; czujnik idealny).

## Eksploracja 5 (02.12) – regulator 3.58.33 na prawdziwych danych z działającą klapą (`eksploracja5.py`)

Dane: eksporty RTDB 01.12 14:05–20:37 i 02.12 01:00–05:08 (pola `zd_*`, pozycje serw). Wynik: `eksploracja5-wynik.txt`,
wykres pętli zamkniętej `eksploracja5-petla.png`.

**A. Kopia regulatora** (`Regulator` = `regulatorZdarzeniowy()` + `servoKrokAuto()` 1:1) karmiona zapisanym czujnikiem
odtwarza noc 02.12 co do minuty: Tf ±0,2 °C, prognoza ±0,2 °C, 6/6 ruchów (01:00/01:15/02:19/02:34/02:49/03:04 vs
zapisane 01:06/01:21/02:20/02:35/02:51/03:06 – przesunięcie to faza zegara minutowego). Kopia jest wiarygodna.

**B. Kontrfakty na zapisie** (decyzje wariantów w tych samych minutach, piec jak był): ruch „pod prąd” 02:35
(domknięcie 49→3° przy czujniku spadającym 0,5 °C/min, prognoza 59,7 vs realne 52,3) **robi każdy wariant nastaw**
(mnożnik 1, W 10/30, odstęp 20, skoki) – bo to wada estymatora trendu (regresja 31 min Tf), nie nastaw.
Usuwa go tylko firmware: hamulec kierunku (nie domykaj, gdy surowy czujnik spadł ≥ 0,5 °C w 3 min) albo okno 10 min
+ hamulec (wtedy o 02:36 regulator **otwiera** z powrotem – poprawnie). Trend z surowego Tkor (bez EMA) = fałszywe
domknięcie 02:03 na garbie po pompie – odrzucone.

**C. Model pieca** z asymetrią żaru: τ_up 35 min (rozpalanie po otwarciu), τ_dn 4 min (gaśnięcie po domknięciu),
a=15, b=0,6, przeciek 0,3; RMS dopasowania 1,44 °C na 01:00–03:30. Zgrubny – scenariusz „dołożenie” jest wymyślony.

**D. Pętla zamknięta** (8 h, 6 losowań × 2 scenariusze; D2 = ten sam ranking na 4 „innych piecach”):

| wariant | w ±2 °C | RMS | śr. RMS na 4 piecach | pod prąd |
|---|---|---|---|---|
| V0 3.58.33 jak teraz | 73 % | 1,74 | 2,06 | 2,0 |
| V1 mnożnik 1 | 72 % | 1,71 | 2,00 | 2,6 |
| V2 W 10 | 79 % | 1,57 | 2,05 | 1,7 |
| G7 W 15 | 80 % | 1,57 | 1,98 | 1,4 |
| **V5 skok klapy 20 %** | 79 % | 1,53 | **1,88** | 2,8 |
| F3 hamulec kierunku (fw) | 75 % | 1,68 | 2,04 | **0** |
| **F4 krok domykania ×0,5 (fw)** | **85 %** | **1,38** | **1,90** | 1,7 |
| **G3 hamulec + domykanie ×0,5 (fw)** | **86 %** | **1,41** | **1,89** | **0** |
| F7 hamulec + mn 1 + klapa przed syberkiem | 80 % | 1,53 | 1,92 | 0 |

Przypadek „moc −30 %” (za mało paliwa): **każdy** wariant 27–37 % w paśmie – regulator stoi na 100 % i czeka.

**Wnioski.** (1) Nastawami da się ugrać ~10 % (RMS 2,06 → 1,88): najodporniejsza pojedyncza zmiana to
**skok klapy 33 → 20 %**; W 15 i mnożnik 1 są lekko na plus, W 10 neutralne, odstęp 20 / skok syberka 45 na minus.
(2) Większy i odporny zysk to firmware: **domykanie połową kroku** (piec gaśnie 8× szybciej, niż się rozpala)
+ **hamulec kierunku** (zero ruchów pod prąd, zero kosztu). (3) Dołożenie zawsze da przestrzał do 58–60 °C
(regulator potrzebuje 30–45 min, by zejść ze 100 %), a brak paliwa – nic nie da się zrobić.
(4) Jak w rundach 1–3: to regulator krokowy na obiekcie z 35‑min opóźnieniem – pasma ±1 °C nie utrzyma; to potrafi
dopiero struktura z całką (D/PI z rundy 1: 100 % w ±2 °C).

## Eksploracja 6 (02.12) — `eksploracja6.py`: rodziny regulatorów poza nastawami („sky the limit”)

Na modelu z eksploracji 5 (zweryfikowana kopia 3.58.33 + piec dopasowany do nocy 01/02.12). Uruchomienie:
`python3 narzedzia/symulator-serw/eksploracja6.py --png narzedzia/symulator-serw/eksploracja6-sky.png` (~6 s) → `eksploracja6-wynik.txt`,
`eksploracja6-sky.png`. Kolumny: % czasu w ±1 °C / ±2 °C, RMS, maks, min, ruchy serw na 8 h, ruchy „pod prąd”.

| wariant | ±1 °C | ±2 °C | RMS | max | ruchy | pod prąd | śr. RMS 4 piece |
|---|---|---|---|---|---|---|---|
| Z0 3.58.33 jak teraz | 47 | 73 | 1,74 | 58,6 | 15 | 2,0 | 2,06 |
| Z1 hamulec + domykanie ×0,5 | 51 | 86 | 1,41 | 59,9 | 17 | 0 | 1,89 |
| R1 krok adaptacyjny (Rprop) + hamulec | 39 | 77 | 1,59 | 58,9 | 17 | 0 | 2,19 |
| P1 krok ∝ błąd (8 %/°C) + hamulec | 55 | 81 | 1,43 | 59,8 | 21 | 0 | 1,95 |
| **PI1 PI na powietrzu co 1 min (kp 0,08 ki 0,004 W 10)** | 68 | **98** | **0,92** | **57,3** | 56 | 2,8 | **1,46** |
| PI2 PI co cykl pompy (kp 0,04) | 43 | 84 | 1,39 | 58,1 | 14 | 7,2 | 1,81 |
| FF Z1 + przycisk „dołożyłem” (klapa 30 %) | 60 | 91 | 1,14 | 57,7 | 16 | 0 | 1,67 |
| FFPI PI1 + „dołożyłem” | 66 | 96 | 0,97 | 56,4 | 54 | 3,1 | 1,54 |

Koszt ruchów PI (progi ruchu klapa/syberek + minimalny odstęp):

| wariant | ±2 °C | RMS | max | ruchy/8 h | śr. RMS 4 piece |
|---|---|---|---|---|---|
| progi 3°/5°, bez odstępu | 98 | 0,92 | 57,3 | 56 | 1,53 |
| progi 5°/8°, odstęp 3 min | 97 | 0,96 | 57,4 | 24 | 1,58 |
| **progi 5°/8°, odstęp 5 min** | 97 | 0,95 | 57,4 | 24 | 1,57 |
| progi 8°/10°, odstęp 5 min | 95 | 1,04 | 57,4 | 14 | 1,57 |
| progi 5°/8°, odstęp 10 min | 96 | 0,99 | 57,6 | 22 | 1,62 |
| kp 0,04 | 93 | 1,07 | 58,5 | 19 | 1,77 |
| ki 0,002 | 95 | 1,07 | 57,7 | 22 | 1,69 |

Wnioski: (1) regulator PI w dziedzinie **powietrza** (ciągłe u → kąty z odwrotnej geometrii) bije każdy wariant krokowy
i jest najodporniejszy na inny piec; co 1 min zdecydowanie lepiej niż co cykl pompy; (2) progi 5–10° + odstęp 5 min tną ruchy
do 15–25 na 8 h bez straty jakości; (3) „dołożyłem” pomaga regulatorowi krokowemu (91 %), przy PI mało dokłada; (4) Rprop gorszy
od Z1, krok ∝ błąd ≈ Z1; (5) „moc −30 %” nadal ≈ 3,0–3,4 RMS dla wszystkich — to brak paliwa, nie regulator.
→ Wdrożone jako **centrala 3.58.34** (`firmware-patch/v3.58.34-regulator-pi`, `trybRegSerw 2`; w firmware geometria klapy
ze skalą 100/180 — przez to progi 10°/10°, co w teście PC daje 95 % / RMS 1,04 / 29 ruchów vs 84 % / 1,43 / 12 dla trybu 1).
