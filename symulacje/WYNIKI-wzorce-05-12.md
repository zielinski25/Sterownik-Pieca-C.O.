# Szukanie wzorców we wszystkich danych (01.12 01:00 → 05.12 12:59, 6428 min, 11 czujników + serwa + regulator)

Narzędzia: `symulacje/_wsp.py` (wczytanie wszystkich kanałów), obliczenia w sesji 05.12. Kanały: zewn, bojler, kocioł (`ogrz`),
powrót, pokój, trociny (płaszcz paleniska), rh, ciśnienie, **dym (spaliny, °C)**, klapa °, syberek °, pompa, zd_*.

## 1. SPALINY: 330 °C średnio i rosną z dnia na dzień — największy znaleziony wzorzec
* Dym: średnia **328 °C**, 5 % czasu < 233, 5 % czasu > 455, 12 % czasu > 400. Dla kotła na paliwo stałe typowo 150–250 °C.
* **W porównywalnych warunkach** (T 53–58, powietrze 15–45 %, bez pompy) dym rośnie dzień po dniu:
  | dzień | 01.12 | 02.12 | 03.12 | 04.12 | 05.12 |
  |---|---|---|---|---|---|
  | dym śr | 303 | 289 | 317 | 351 | **389** |
  | trociny − kocioł | +18,8 | +18,3 | +19,9 | +19,4 | **+20,9** |
  Te same warunki, +90 °C spalin w 4 dni, a płaszcz paleniska coraz gorętszy względem wyjścia z kotła ⇒ ciepło coraz gorzej
  przechodzi z ognia do wody w części konwekcyjnej. To obraz **zarastającego wymiennika** (popiół/smoła z trocin) albo zmiany
  paliwa. Noce: 02/03 dym 303 → 03/04 360 → 04/05 395 (max 875, 18 % czasu > 450).
* **Gorętsze spaliny ≠ cieplejsza woda.** Przy dym 550–900 °C woda **spada** −2,6…−3,5 °C/h (ciepło idzie w komin, nie w wodę);
  epizody: 05.12 02:38 (875 °C przez 48 min, przy 86 % powietrza), 05.12 10:11 (668 przez 55 min, T 65→57), 04.12 17:22, 21:59.
* Szacunek strat kominowych (wzór Siegerta, CO₂ nieznane, ~10 %): 180 °C ≈ 11 %, 330 °C ≈ 22 %, 390 °C ≈ 26 % paliwa w komin.
  Ciąg 30–34 Pa (zmierzony) przy zalecanych 14–20 pogarsza to dodatkowo. **Czyszczenie wymiennika + ogranicznik ciągu** dadzą
  więcej niż jakakolwiek nastawa regulatora. Pokój 11,8→16,2 °C w 5 dni przy kotle 55 °C potwierdza, że ciepło ucieka.

## 2. KLAPA DZIAŁA, SYBEREK DZIAŁA ODWROTNIE NA SPALINY — a regulator przez 62 % czasu rusza tylko syberkiem
* Zdarzenia (serwo ruszyło, reszta spokojna):
  | ruch | n | Δdym po 5 / 10 / 20 min | ΔT po 20 / 40 min |
  |---|---|---|---|
  | klapa +≥20° | 36 | +7 / **+17** / +13 | **+2,6 / +2,8** |
  | klapa −≥20° | 27 | −12 / −5 / −12 | +0,9 / −0,4 |
  | syberek +≥15° (otwarcie) | 198 | **−10 / −20 / −23** | −0,8 / −0,2 |
  | syberek −≥15° (zamknięcie) | 125 | **+31 / +39 / +27** | −1,4 / −1,4 |
  Klapa: więcej powietrza pierwotnego → spaliny +17 °C w 10 min → woda +2,6 °C w 20–40 min. Czytelna, szybka odpowiedź.
  Syberek: otwarcie **chłodzi** spaliny o 20 °C (przy ciągu 30 Pa dociąga zimne powietrze obok ognia), zamknięcie grzeje je o 39 °C;
  na wodę efekt w ciągu godziny niewidoczny (w pętli zamkniętej — do potwierdzenia testem).
* Regulator: klapa = 0° przez **62 % czasu** (noce 91 / 71 / 56 %) — wtedy steruje wyłącznie syberkiem (dolne 30 % zakresu `u`).
  323 ruchów syberka vs 63 ruchów klapy. **Większość pracy regulatora to narzędzie, którego skutek dla wody jest niejasny.**
* Odcinki ze stałymi serwami (otwarta pętla) — kierunek się zgadza, ale paliwo dominuje:
  klapa 0/syb 36: −6,9 °C/h · syb 63: −4,8 · syb 76: +2,1 · syb 90: +0,8 · klapa 54: +3,9 · klapa 72: +3,1 i **−1,2 (388 min, paliwo
  się kończyło)** · klapa 180: 0,0 (330 min, dym 306→210, trociny 63→55 — pełne powietrze i piec stygnie).

## 3. CO PRZEWIDUJE TEMPERATURĘ ZA 10–60 MIN (korelacje z wyprzedzeniem, 6428 min)
* **Nic poza samą temperaturą** (odwrót do średniej: −1,9 °C/h na każde 5 °C powyżej 55 w nocy). Dym: |r| ≤ 0,10. Trociny: ≤ 0,28
  (tylko bieżąca faza pompy). Powietrze: r 0,20 przy lagu 0 i 0 po 20 min. Zewn/wiatr/rh/ciśnienie: brak.
* T − powrót: r −0,56 z ΔT10 przy lagu 5 — to **zegar pompy** (powrót stygnie w rurze przez 20 min postoju, pompa rusza, dołek),
  nie informacja o ogniu.
* Okres oscylacji T nocą: 02/03 42 min · 03/04 20 min (pompa) · 04/05 **43 min przy std powietrza 31 %** — przy Kp 140 regulator
  sam generuje cykl ~43 min (2× opóźnienie ognia ≈ 20 min). Zgodne z wycofaniem wysokiego Kp.

## 4. PORA DNIA
std T co 2 h: noc 2,5 · 04–06 4,6 · 08–10 5,4 · **12–14 8,5** · 14–16 7,3 · 18–20 3,9. Dzień = dokładanie/obsługa (15 pików dymu
> 480 °C, 11 z nich 04–05.12), regulator nie ma na to wpływu. Nastawy oceniać tylko nocami.

## 5. BOJLER / POKÓJ (bez zmian wobec 04–05.12)
Bojler: z pompą przy T−bojler ≥ 10: +4,1 °C/h; grawitacyjnie +1,7 °C/h; przy T−bojler < 6 bojler traci 0,5–1,1 °C/h nawet
z pompą. Pokój: +0,02 °C/h przy kotle 50–55, +0,076 °C/h przy 58–62; w 5 dni 11,8 → 16,2 °C.

## 6. Co z tego robić (kolejność wg zysku)
1. **Fizycznie:** sprawdzić/wyczyścić kanały konwekcyjne wymiennika (spaliny +90 °C w 4 dni); rozważyć ogranicznik ciągu
   (30 Pa → 15–20). Po czyszczeniu dym w warunkach z pkt 1 powinien wrócić do ~290.
2. **Test na jedną noc (prosty, do decyzji):** tryb ręczny, stałe pozycje po 45 min każda: (a) klapa 0 / syberek 90, (b) klapa 0 /
   syberek 40, (c) klapa 0 / syberek 90, (d) klapa 30 / syberek 90, (e) klapa 0 / syberek 90. Odczyt dymu i T co minutę
   rozstrzygnie, czy syberek w ogóle ma sterować i jaki jest prawdziwy przyrost na klapie. Dopiero na tym zbuduję model
   „dym = szybki wskaźnik ognia” i symulację regulatora kaskadowego (klapa → dym w 10 min → woda w 30 min).
3. **Firmware (po teście):** jeśli syberek nie grzeje — zakres regulatora od klapy (syberek stały), plus bezpiecznik
   „dym > 450 °C ⇒ nie otwieraj więcej” (dziś przy 875 °C regulator trzymał 86 % powietrza).
4. Nastawy dziś: `wyprzedzenieServo 0`, `piKp 80–130`, `piTi 50` (bez zmian wobec poprzedniej notatki).
