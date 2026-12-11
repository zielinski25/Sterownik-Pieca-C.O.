# Noc 04/05.12 i przedpołudnie 05.12 — eksport `akwarium-367be-default-rtdb-12-export.json` (Dysk, 05.12 13:00)

Nowe dane: 04.12 15:52 → 05.12 12:59 (1260 min). Razem 01–05.12: 6428 min.

## Co było ustawione (odczytane z telemetrii, nie z pamięci)
Regresja Δzd_u = Kp·Δ(−zd_pred) + Ki·(zadana − zd_pred) na danych (R² 0,88–0,98):
| okres | Kp (piKp) | Ti | zadana | uwaga |
|---|---|---|---|---|
| 03.12 18:00 – 04.12 07:00 | 0,077 (80) | 54 | 55,0 | zgodne z wiadomym 80/50/55 ✓ |
| 04.12 07:30 – 09:15 | 0,049 (50) | 57 | 54,4 | zgodne z 50/50/55 ✓ |
| 04.12 09:40 – 14:30 | 0,049 (50) | 52 | 58,0 | zgodne z 50/50/58 ✓ |
| **04.12 16:30 – 05.12 13:00** | **0,13–0,15 (130–150)** | 38–58 | 55,0 | **użytkownik podniósł piKp do ~130–150 (Ti 50, zadana 55)** |
Pompa: bez zmian, 1 min ON (2 próbki) / 21 min okres — po teście wróciła na normalne.

## Noc 22:00–06:00 — porównanie trzech nocy (miary jak w siatce, zadana 55)
| noc | nastawy | T śr | std | pasmo | huśt. | 1h | ±2 | max | min | u śr | u=4 % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 02/03 | 80/20 | 56,2 | 1,91 | 1,49 | 1,43 | 3,4 | 70 % | 63,0 | 52,8 | 15 % | 23 % |
| 03/04 | 80/50 | 56,1 | 1,83 | **0,86** | 1,14 | 2,1 | 71 % | 61,8 | 52,8 | 25 % | 9 % |
| **04/05** | **~140/50** | 55,4 | 1,93 | **1,58** | 1,61 | 3,4 | 69 % | 60,5 | 51,5 | 40 % | 7 % |

Powietrze: noc 03/04 zd_u 4–57 % (std 10 %), noc 04/05 **4–100 % (std 30 %)**; corr(u, T) = −0,93 przy opóźnieniu 0 ⇒ powietrze
jest lustrzanym odbiciem temperatury (czysta reakcja proporcjonalna na dołki po pompie), ogień odpowiada ~30 min później,
okres wahań 48 min (było 43). Temperatura nie jest spokojniejsza — jest trochę gorzej (pasmo 1,58 vs 0,86), przy
podobnej średniej. Zastrzeżenie: ogień był słabszy (u śr 40 % vs 25 %), więc część różnicy to paliwo, nie nastawa.

Przedpołudnie 05.12: 06:00–10:00 T 59–66 (max 65,8 o 10:00) przy u 10–15 % — znów ucieczka w górę przy prawie zamkniętym
powietrzu; pokój 15,0 → 16,2 °C (zewn. +3,5 → +6), bojler 53,8 → 50,3 (noc) → 53,1.

## Wniosek — korekta zalecenia z siatki 1092 nastaw
Symulacja mówiła „większe Kp = lepiej” (pasmo o połowę). **Dane z nocy 04/05 tego nie potwierdzają**: przy piKp ~140 regulator
macha powietrzem 4–100 % w rytm dołków po pompie, a pasmo temperatury jest większe. Przyczyna rozjazdu: w modelu dołek
po pompie ma kształt, który regulator umie skorygować (poprawka D), więc wysokie Kp było „za darmo”; prawdziwy dołek
(mieszanie wody, −3…−5 °C w dzień) jest większy i inny, a Kp go wzmacnia.
**Zalecenie: wrócić do piKp 80 / piTi 50 / wyprzedzenie 10** (najlepsza zmierzona noc 03/04: pasmo 0,86). Nie 130, nie 200.
Reszta bez zmian: huśtawka 20-minutowa i przegrzania przy 4 % powietrza to hydraulika (gałąź bojlera / grzejniki nie
odbierają), nie nastawy.
