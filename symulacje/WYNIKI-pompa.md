# Regulator „nie reaguje na pompę, steruje pomiędzy” — symulacje 05.12

Skrypt `symulacje/sym_pompa.py` → pełny wydruk `symulacje/WYNIKI-pompa.txt`. Dane 01–05.12 (6428 min), ocena od 02.12 20:20.

## Co pompa robi z odczytem (dane, 5 dni, faza od startu pompy)
| min po starcie | zmiana odczytu | zmiany powietrza \|Δu\| | ruchy serw |
|---|---|---|---|
| 0–2 | **+0,27 °C/min** (gorąca woda z góry pieca) | 2,0 %/min | 16 % minut |
| 3–12 | **−0,15…−0,18 °C/min** (dołek) | 1,1 %/min | 15 % |
| 13–20 | +0,04…+0,22 °C/min (powrót) | 1,9 %/min | 15 % |
Regulator rusza serwami równo przez cały cykl — 63 % zmian powietrza przypada na pierwsze 15 min po starcie pompy, czyli
na odcinek, na którym odczyt i tak wróci sam. Test pompy ciągłej (04.12) pokazał, że dołek to **prawdziwe mieszanie wody
kotła z wodą z obiegu** (1 min pompy ≈ 25 l z powrotu 45 °C do ~50 l kotła ⇒ realne −3…−5 °C), a ogień odpowiada na powietrze
po 30–60 min — więc reagowanie na dołek nie ma sensu niezależnie od tego, czy to „artefakt”, czy prawdziwa temperatura.

## Warianty (wszystkie = zmiana w firmware, bez elektroniki)
* **bazowy** — regulator 3.58.42 (80/50/10) z nauką poprawki D;
* **zamroż N** — N min po starcie pompy regulator nic nie robi;
* **trzymaj N** — N min po starcie pompy regulator dostaje temperaturę sprzed startu pompy (filtr/całka pracują, dołka nie widzą);
* **MA21** — regulator dostaje średnią z 21 min (okres pompy); **raz/cykl** — jeden krok PI na cykl ze średniej z cyklu.
Model: jak w siatce (ogień na przecieku 0,67, zwłoka ognia 30/60 min) + wariant „szybki ogień” (zwłoka 10, przeciek 0,5).
Artefakt pompy o zmierzonym kształcie × 1 (noc) / × 2,5 / × 4 (dzień ±4 °C). Miary na temperaturze wody, nie na odczycie.

## Wynik (std temperatury wody; w nawiasie ruchy serw/h)
| wariant | model 5 dni ×1 / ×2,5 / ×4 | model 4 dni, zwłoka 30 ×1 / ×2,5 / ×4 | szybki ogień (śr.) |
|---|---|---|---|
| bazowy 80/50/10 | 1,76 / 1,90 / 2,09 (8–11) | 1,92 / 2,38 / **2,97** (6–11) | **0,75** (7,9) |
| 140/50 (noc 04/05) | 1,64 / 1,85 / 2,11 (9–11) | 1,87 / 2,50 / 3,14 (8–11) | 0,83 (9,5) |
| **trzymaj 15** | 1,72 / 1,67 / 1,67 (6–8) | 1,71 / 1,66 / **1,68** (5–7) | 0,93 (4,4) |
| trzymaj 10 | 1,66 / 1,62 / 1,63 (7–9) | 1,67 / 1,63 / 1,79 (6–9) | 0,93 (5,1) |
| zamroż 15 | 1,70 / 1,58 / 1,55 (3–4) | 1,75 / 1,68 / 1,64 (3–4) | 1,22 (2,1) |
| MA21 | 1,79 / 1,80 / 1,81 (3) | 1,81 / 1,84 / 1,87 (3) | 0,96 (2,1) |
| raz/cykl 80/50 | 2,3–2,5 (1,5–2) | 2,3–2,5 | 2,21 |

* Przy małym dołku (noc, ×1) różnice są małe (±0,1). Przy dołku dziennym (×4) **bazowy regulator psuje sam sobie wynik**
  (2,1–3,0: otwiera powietrze po dołku, ogień dokłada po 30–60 min, średnia ucieka w górę — ±2 °C tylko 19–33 % czasu),
  a „trzymaj 15” / „zamroż 15” trzymają 1,6–1,7 (±2 °C 42–67 % czasu) i ruszają serwami 2× rzadziej.
* W modelu z szybkim ogniem (gdyby regulator miał realną władzę) „trzymaj” traci 0,2 wobec bazowego — koszt niewielki,
  „zamroż” traci 0,5 (za długo ślepy). **„Trzymaj 10–15” jest najodporniejsze**: zysk tam, gdzie boli, mały koszt tam, gdzie nie.
* „Raz na cykl” i MA21 są za wolne (opóźnienie 10–20 min na wolnym obiekcie) — odpadają. Nauka poprawki D (obecny
  mechanizm) daje ±0 (bazowy z D 1,76 vs bez D 1,70) — można ją zostawić, nic nie wnosi.
* Wysokie Kp (140) bez „trzymaj” pogarsza przy dużym dołku (3,14) — zgodne z nocą 04/05. Z „trzymaj 15” Kp 130 wychodzi
  podobnie jak 80 (1,59–1,90) — czyli po wprowadzeniu „trzymaj” Kp przestaje być tak krytyczne.

## Propozycja do firmware (3.58.43)
`zdTrzymajMin` (0–20 min, domyślnie 12, ustawiane z aplikacji / Telegrama / WWW): przez tyle minut od startu pompy regulator
PI liczy na temperaturze **sprzed startu pompy** zamiast bieżącej; po upływie — odczyt bieżący. Zero = jak dziś. Serwa
i tak nie ruszają częściej niż co 5 min, więc koszt = 0; poprawka D zostaje bez zmian (nie koliduje).
Niezależnie: sprawa hydrauliki (gałąź bojlera / grzejniki, pokój 12–16 °C) jest ważniejsza niż każdy wariant z tej tabeli.
