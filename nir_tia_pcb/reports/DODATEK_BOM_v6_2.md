# BOM — dodatek v6.2 (klucz lasera)

Zmiana dotyczy **jednej** rzeczy: toru EN lasera (`GPIO19 → X6.1`).
Do BOM v6.1 dochodzą **3 pozycje / 3 elementy**. Nic innego się nie zmienia.

| # | Ref | Wartość | Obudowa | Szt | Do czego | TME |
|---|---|---|---|---|---|---|
| 28 | `Q1` | **2N7002** | SOT-23 | 1 | klucz NMOS: bramka ← GPIO19 (przez 100 Ω), dren → `X6.1`, źródło → GND | symbol do potwierdzenia przy zamówieniu (2N7002 jest u wielu producentów: Nexperia, ON Semi, Diodes) |
| 29 | `R15` | **100 Ω** 1 % | 0603 | 1 | szeregowo z bramką | jak pozostałe 0603 (grupa RoyalOhm 0603 1 %) |
| 30 | `R16` | **100 kΩ** 1 % | 0603 | 1 | pull-down bramka–GND | jak pozostałe 0603 |

**Razem po zmianie:** 30 pozycji BOM, 54 elementy na płytce, 52 do zamówienia
(wcześniej: 27 / 51 / 49). Pozycje DNP bez zmian: `X7`, `R_LED4`.

## Uwagi praktyczne

1. **2N7002 — obudowa SOT-23, pinout 1 = G, 2 = S, 3 = D.** Tak jest w footprintcie
   `Package_TO_SOT_SMD:SOT-23` użytym na płytce. Jeśli kupisz inny typ w SOT-23
   (np. BSS138 — też się nada, ma nawet lepsze Rds(on)), **sprawdź pinout w nocie** —
   większość jest zgodna, ale nie wszystkie.
2. **Napięcie Vgs:** każde z tych MOSFET-ów jest w pełni otwarte przy 3,3 V z GPIO19
   (2N7002: Rds(on) podawany przy 4,5 V i 10 V, ale próg Vgs(th) ≤ 2,5 V —
   przy prądzie bramki laserowego sterownika to wystarczy z dużym zapasem).
   Jeśli laser ma pobierać >100 mA, lepszy będzie BSS138 lub BC337 — daj znać, sprawdzę.
3. **Logika:** po zmianie `X6.1` jest **drenem** klucza. Stan „laser ma szansę świecić"
   = GPIO19 **HIGH** (klucz zamknięty, `X6.1` zwierany do masy). Przy `GPIO19 = LOW`
   lub przy resecie (pull-down R16) klucz jest **zamknięty**, czyli `X6.1` „wisi" —
   sterownik lasera nie dostaje masy. To stan bezpieczny.
4. **Interlock bez zmian:** powrót `X6.2 → K1.1 (COM) → K1.3 (NO) → GND`. Przekaźnik
   nadal odcina powrót, gdy klapka lub E-stop są otwarte. Klucz jest **tylko w torze EN**.
