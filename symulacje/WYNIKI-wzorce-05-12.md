# Szukanie wzorców we wszystkich danych (01.12 01:00 → 05.12 12:59, 6428 min, 11 czujników + serwa + regulator)

Narzędzia: `symulacje/_wsp.py` (wczytanie wszystkich kanałów), obliczenia w sesji 05.12. Kanały: zewn, bojler, kocioł (`ogrz`),
powrót, pokój, trociny (płaszcz paleniska), rh, ciśnienie, **dym (spaliny, °C)**, klapa °, syberek °, pompa, zd_*.

## 1. SPROSTOWANIE: `dym` (a[10]) to czujnik dymu MQ (ADC 0–4095) w kanale kominowym, NIE temperatura spalin
W pierwszej wersji tej notatki potraktowałem kanał `dym` jako temperaturę spalin w °C i wyciągnąłem z tego wnioski o „330 °C”,
stratach kominowych i zarastaniu wymiennika. **To był błąd — użytkownik nie ma czujnika temperatury spalin** (`MAPA_CZUJNIKOW.md`:
a[10] = czujnik dymu MQ, 0…4095, próg alarmu 500). Wszystkie te wnioski są WYCOFANE. Co z tego kanału da się uczciwie odczytać:
* Odczyt MQ rośnie z dnia na dzień (śr. 303 → 296 → 326 → 340 → 415), ale razem z wilgotnością zewnętrzną (rh 41 → 97 %, r 0,28)
  i temperaturą zewnętrzną (r 0,40) — czujniki MQ są na to czułe; **trend dzień-po-dniu to najpewniej dryf czujnika, nie piec.**
* Piki > 500 (162 min; alarm dymu w `state` nie zapalił się ani razu — bit 1 = 0 przez cały czas, do sprawdzenia w firmware, czy
  próg działa na innej wartości) przypadają na dokładanie/obsługę w dzień i na 05.12 02:38 (875 przez 48 min przy 86 % powietrza):
  dużo dymu = tlenie świeżych trocin; wtedy woda spada −2,6…−3,5 °C/h. To spójne z „świeży zasyp najpierw tli, potem grzeje”.
* Reakcja MQ na serwa (pkt 2) jest szybka (5–10 min) i powtarzalna — może służyć jako **wskaźnik jakości spalania**, nie mocy.

## 2. KLAPA vs SYBEREK (zdarzenia; `dym` = czujnik dymu MQ) — regulator przez 62 % czasu rusza tylko syberkiem
* Zdarzenia (serwo ruszyło, reszta spokojna):
  | ruch | n | Δ czujnik dymu po 5 / 10 / 20 min | ΔT po 20 / 40 min |
  |---|---|---|---|
  | klapa +≥20° | 36 | +7 / **+17** / +13 | **+2,6 / +2,8** |
  | klapa −≥20° | 27 | −12 / −5 / −12 | +0,9 / −0,4 |
  | syberek +≥15° (otwarcie) | 198 | **−10 / −20 / −23** | −0,8 / −0,2 |
  | syberek −≥15° (zamknięcie) | 125 | **+31 / +39 / +27** | −1,4 / −1,4 |
  Klapa +20°: więcej powietrza pierwotnego → więcej dymu (+17 ADC w 10 min — paliwo się rozpala) → **woda +2,6 °C w 20–40 min**.
  Czytelna odpowiedź wody. Syberek: otwarcie **zmniejsza dym** o 20 (więcej ciągu = lepsze dopalenie/rozcieńczenie), zamknięcie
  zwiększa o 39; na wodę w ciągu godziny efektu nie widać (pętla zamknięta — do potwierdzenia testem).
* Regulator: klapa = 0° przez **62 % czasu** (noce 91 / 71 / 56 %) — wtedy steruje wyłącznie syberkiem (dolne 30 % zakresu `u`).
  323 ruchów syberka vs 63 ruchów klapy. **Większość pracy regulatora to narzędzie, którego skutek dla wody jest niejasny.**
* Odcinki ze stałymi serwami (otwarta pętla) — kierunek się zgadza, ale paliwo dominuje:
  klapa 0/syb 36: −6,9 °C/h · syb 63: −4,8 · syb 76: +2,1 · syb 90: +0,8 · klapa 54: +3,9 · klapa 72: +3,1 i **−1,2 (388 min, paliwo
  się kończyło)** · klapa 180: 0,0 (330 min, dym 306→210, trociny 63→55 — pełne powietrze i piec stygnie).

## 3. CO PRZEWIDUJE TEMPERATURĘ ZA 10–60 MIN (korelacje z wyprzedzeniem, 6428 min)
* **Nic poza samą temperaturą** (odwrót do średniej: −1,9 °C/h na każde 5 °C powyżej 55 w nocy). Czujnik dymu: |r| ≤ 0,10. Trociny: ≤ 0,28
  (tylko bieżąca faza pompy). Powietrze: r 0,20 przy lagu 0 i 0 po 20 min. Zewn/wiatr/rh/ciśnienie: brak.
* T − powrót: r −0,56 z ΔT10 przy lagu 5 — to **zegar pompy** (powrót stygnie w rurze przez 20 min postoju, pompa rusza, dołek),
  nie informacja o ogniu.
* Okres oscylacji T nocą: 02/03 42 min · 03/04 20 min (pompa) · 04/05 **43 min przy std powietrza 31 %** — przy Kp 140 regulator
  sam generuje cykl ~43 min (2× opóźnienie ognia ≈ 20 min). Zgodne z wycofaniem wysokiego Kp.

## 4. PORA DNIA
std T co 2 h: noc 2,5 · 04–06 4,6 · 08–10 5,4 · **12–14 8,5** · 14–16 7,3 · 18–20 3,9. Dzień = dokładanie/obsługa (15 pików czujnika dymu
> 480, 11 z nich 04–05.12), regulator nie ma na to wpływu. Nastawy oceniać tylko nocami.

## 5. BOJLER / POKÓJ (bez zmian wobec 04–05.12)
Bojler: z pompą przy T−bojler ≥ 10: +4,1 °C/h; grawitacyjnie +1,7 °C/h; przy T−bojler < 6 bojler traci 0,5–1,1 °C/h nawet
z pompą. Pokój: +0,02 °C/h przy kotle 50–55, +0,076 °C/h przy 58–62; w 5 dni 11,8 → 16,2 °C.

## 6. Co z tego robić (po sprostowaniu)
1. **Test na jedną noc (prosty, do decyzji):** tryb ręczny, stałe pozycje po 45 min każda: (a) klapa 0 / syberek 90, (b) klapa 0 /
   syberek 40, (c) klapa 0 / syberek 90, (d) klapa 30 / syberek 90, (e) klapa 0 / syberek 90. Odczyt T, trociny i czujnika dymu co
   minutę rozstrzygnie, czy syberek w ogóle grzeje wodę (regulator używa go przez 62 % czasu) i jaki jest prawdziwy przyrost na klapie.
2. **Firmware (po teście):** jeśli syberek nie grzeje — zakres regulatora od klapy (syberek stały). Osobno sprawdzić, czemu bit
   ALARM DYMU nie zapalił się przy odczycie 875 (próg 500).
3. Nastawy dziś: `wyprzedzenieServo 0`, `piKp 80–130`, `piTi 50` (bez zmian wobec poprzedniej notatki).
4. Ciąg 30–34 Pa (pomiar z 03.12) pozostaje osobnym, niezależnym faktem — ogranicznik ciągu to nadal rozsądny pomysł, ale **nie**
   wynika z tej analizy.
