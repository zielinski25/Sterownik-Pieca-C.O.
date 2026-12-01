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
