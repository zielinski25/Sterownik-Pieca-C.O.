# „Inteligentniej” niż sztywne trzymanie N minut — sprawdzenie na danych (05.12)

Pliki: `symulacje/estymator.py` (estymator „temperatura bez pompy”), `sym_pompa.py` (warianty), `WYNIKI-pompa2.json`.
Dane rzeczywiste: 164 pełne cykle pompy od 02.12 20:20 (PI, mocne palenie).

## 1. Co naprawdę robi pompa z odczytem (164 cykle)
* Średni ślad pompy: **+1,1 °C** górka w 1–3 min, **−0,55 °C** dołek w 13–15 min, powrót do zera w 19 min. Mediana powrotu do
  poziomu sprzed pompy: **6 min**. Tylko to jest „pompą”.
* Dołek zależy od różnicy zasilanie − powrót (r −0,46: dołek ≈ −0,31·(T−powrót) + 3,7) — przy 15 °C różnicy −1 °C, przy 25 °C −4 °C.
* Ale: po 20 min odczyt jest **średnio 2,8 °C** gdzie indziej niż przed pompą (77 % cykli > 1 °C, 46 % > 2 °C). Po odjęciu
  średniego śladu pompy reszta to prawie czysty **trend liniowy w cyklu** (reszta 0,44) — czyli prawdziwa zmiana temperatury wody,
  nie pompa. **Pompa to ±1 °C; ogień to ±3 °C na cykl.** Sztywne „trzymaj N” zasłania ten 1 °C i jednocześnie ukrywa 3 °C.
* Obecna poprawka D w firmware (`zd_tkor`) nic nie zmienia: ślad pompy w `zd_tkor` = ślad w surowym odczycie (+0,75/−0,55).

## 2. Estymator „inteligentny” (dopasowanie baza + trend + amplituda·kształt pompy, prior z T−powrót) — test uczciwy
Pytanie: z informacji dostępnej w minucie p po starcie pompy, kto najlepiej przewiduje odczyt po zamknięciu dołka (min 19–21)?
| faza p | surowy odczyt | trzymaj (T sprzed pompy) | estymator | estymator + trend do końca |
|---|---|---|---|---|
| 2 | 2,99 | 2,87 | 3,0–3,4 | 3,8–4,8 |
| 8 | 2,63 | 2,86 | 2,6–2,7 | 3,4–3,7 |
| 14 | **1,81** | 2,91 | 2,3–2,5 | 2,7–3,3 |
(RMS °C; cztery nastawy prioru). **Nikt nie bije surowego odczytu.** Trzymanie wartości sprzed pompy jest od fazy 8 wyraźnie
gorsze. Ekstrapolacja trendu zawsze pogarsza — zmiany w cyklu **zawracają**, nie ciągną się.

## 3. Co przewiduje temperaturę za 20–60 min (dane rzeczywiste, RMS °C)
| horyzont | odczyt | `zd_tf` (filtr EMA) | **`zd_pred` (przewidywanie firmware)** | MA 21 min | MA 42 min |
|---|---|---|---|---|---|
| 20 min | 2,43 | 2,44 | **2,89** | 2,15 | **1,87** |
| 40 min | 2,38 | 2,33 | **2,73** | 2,03 | **1,97** |
| 60 min | 2,52 | 2,53 | **2,88** | 2,34 | **2,19** |
* **Człon przewidywania (`wyprzedzenieServo`) szkodzi**: regulator steruje wartością, która przewiduje przyszłość gorzej niż goły
  odczyt. Ruch `zd_pred` z minuty na minutę jest 1,3× większy niż `zd_tf`, a zmiany powietrza korelują z nim −0,76.
* Średnia z cyklu pompy (21 min) / dwóch cykli (42) przewiduje najlepiej — bo usuwa i ślad pompy, i zawracające wahnięcia.

## 4. Symulacja kosztu opóźnienia (4 modele × ślad pompy ×1 / ×2 z losową amplitudą cyklu; std temperatury wody)
| wariant | M1 (5 dni) | M2 (4 dni) | M3 (szybki ogień) | M4 (szybki, mały przeciek) | śr. | ruchy/h |
|---|---|---|---|---|---|---|
| bazowy 80/50/10 | 1,74 / 1,77 | 1,91 / 2,19 | 1,91 / 2,22 | 0,77 / 0,77 | 1,66 | 7,3 |
| 130/50, wyprz 0 (bez firmware) | 1,66 / 1,76 | 1,88 / 2,28 | 1,90 / 2,33 | **0,58** / 0,71 | 1,64 | 8,5 |
| **MA21 130/100, wyprz 0** | 1,67 / 1,64 | 1,73 / 1,75 | 1,71 / 1,72 | 0,84 / 0,86 | **1,49** | **3,3** |
| MA21 130/50, wyprz 0 | 1,71 / 1,67 | 1,80 / 1,80 | 1,74 / 1,76 | 0,79 / 0,83 | 1,51 | 3,9 |
| MA42 200/100, wyprz 0 | 1,66 / 1,66 | 1,78 / 1,81 | 1,71 / 1,73 | 1,84 / 1,83 | 1,75 | 4,6 |
| trzymaj 12 130/50, wyprz 0 | 1,59 / 1,56 | 1,64 / 1,72 | 1,61 / 1,69 | 0,66 / 0,74 | 1,40 | 6,7 |
Model jest spokojniejszy niż rzeczywistość (nie ma ±3 °C/cykl zawracających wahnięć), więc **pokazuje koszt** opóźnienia MA, a nie
jego zysk; zysk widać w pkt 3 na danych. MA42 za wolne przy szybkim ogniu — odpada. „Trzymaj 12” w modelu wygrywa, ale na danych
(pkt 2) trzymanie nie niesie lepszej informacji niż odczyt — jego przewaga w modelu to artefakt zbyt gładkiego modelu. Wycofuję
wcześniejszą propozycję `zdTrzymajMin` jako główną.

## 5. Wniosek — regulator „inteligentny” to regulator, który nie udaje, że wie więcej niż wie
1. **Już dziś, z aplikacji:** `wyprzedzenieServo 0` (człon przewidywania wyłączony — dane: szkodzi), `piKp 130`, `piTi 50`.
   W modelu ±0 wobec dzisiejszego, na danych usuwa główne źródło szarpania (corr −0,76).
2. **Firmware 3.58.43 — jedna nastawa `piFiltrMin` (0–60, domyślnie 21):** regulator PI dostaje średnią kroczącą z N minut
   zamiast EMA(0,4). N = 21 = okres pompy ⇒ ślad pompy znika **dokładnie** (nie trzeba go zgadywać), a wejście regulatora to
   najlepszy znany predyktor (pkt 3). 0 = jak dziś. Zalecane: `piFiltrMin 21`, `piKp 130`, `piTi 100`, `wyprzedzenieServo 0`
   → w modelu std 1,49 vs 1,66 i **2× mniej ruchów serw**; ryzyko: przy bardzo szybkim ogniu (M4) +0,1–0,3 wolniej.
3. Poprawkę D (`zd_tkor`) można zostawić — nic nie robi; przy MA21 jest zbędna.
4. Niezależnie: hydraulika (±3 °C na cykl to prawdziwa woda, nie czujnik) — zdjęcie i dotyk rur po powrocie.
