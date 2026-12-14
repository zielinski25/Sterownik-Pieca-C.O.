# Decyzje A/B do wyboru przez użytkownika — 2026-12-11

Dwie pozycje, które nie są błędami, tylko **brakującymi decyzjami projektowymi**.
Każda ma dwie opcje. Nie wybieram za użytkownika, bo zmieniają BOM i sposób montażu.

---

## 1. Czujnik klapki — SS-5GL (mikroprzełącznik) czy goldpin?

Dziś w projekcie: `S1`, `S2`, `S4` to **złącza goldpin 1×2** (2,54 mm) — do
wkręcenia przewodów od zewnętrznych styków. Osobnego footprintu SS-5GL nie ma.

| | **A) Zostaje goldpin 1×2 (stan obecny)** | **B) Dodać footprint SS-5GL na płytce** |
|---|---|---|
| Montaż | mikroprzełącznik przykręcany do obudowy, 2 przewody do złącza | SS-5GL lutowany bezpośrednio na płytce |
| Miejsce | 0 mm² dodatkowo | ~20 × 10 mm na parę pinów + dźwignia ~15 mm; **na 100×70 jest 46 % zapełnienia, więc wejdzie**, ale trzeba przesunąć S1/S2/S4 i reroutować |
| Elastyczność | dowolny typ stycznika (SS-5GL, krańcówka, kontaktron) | tylko SS-5GL i podobne o tym samym rastrze |
| BHP / interlock | bez zmian — styk N.C. w szeregu z cewką K1 | bez zmian |
| Praca | 0 (gotowe) | regeneracja footprints + placement + reroute + nowe Gerbery (~1 sesja) |

**Pytanie do użytkownika:** czy klapka ma mieć mikroprzełącznik **lutowany na płytce**
(wtedy B), czy **mechaniczny w obudowie, podłączany przewodami** (wtedy A)?

---

## 2. Sterowanie laserem — bezpośrednio z GPIO czy przez klucz?

Dziś: `GPIO19 (X1.27) → X6.1 (LASER_EN)`, powrót `X6.2 → K1 COM → K1 NO → GND`.
Brak tranzystora.

| | **A) GPIO → złącze bezpośrednio (stan obecny)** | **B) Dodać klucz N-MOSFET (np. 2N7002) + rezystor 100 Ω** |
|---|---|---|
| Obciążalność | ~12 mA (limit GPIO) — tylko dla sterownika z wejściem logicznym | do ~300 mA (2N7002) lub więcej (BC337) |
| Poziom logiczny | wymaga, by wejście lasera było 3,3 V-compatible | dowolny, klucz separuje |
| Miejsce | 0 mm² | ~6 mm² (SOT-23 + 0603) przy X6; **wejdzie bez przesuwania czegokolwiek**, reroute tylko 2 krótkich odcinków |
| Odwrócenie logiki | nie | tak — łatwo zrobić aktywny-LOW |
| Praca | 0 (gotowe) | ~30 min: nowy element w `design.py`, placement przy X6, reroute, DRC, Gerbery |

**Pytanie do użytkownika:** jaki moduł lasera 980 nm ma być sterowany?
Jeśli to **gotowy sterownik z wejściem TTL/EN** → wystarczy A.
Jeśli to **goła dioda laserowa albo driver wymagający >20 mA** → trzeba B.

**WYMAGANA PRECYZJA (dopisane 2026-12-07 po recenzji użytkownika).**
Klucz wyłącznie w torze **EN** (sygnałowym): bramka od `GPIO19` (`X1.27`), **dren do `X6.1`**,
źródło do `GND`; w szereg z bramką 100 Ω, pull-down 100 kΩ bramka–GND.
**NIGDY w torze powrotu `X6.2 → K1`** — klucz wstawiony w powrót **omija przekaźnik**
i likwiduje sprzętowy interlock (laser mógłby świecić przy zwarciu łańcucha interlocku).
Tor `X6.2 (LASER_RET) → K1.1 (COM) → K1.3 (NO) → GND` zostaje **nietknięty** i nie wolno
w nim umieszczać żadnego elementu półprzewodnikowego.

---

## Czego NIE ruszam bez decyzji

**Rozstaw rzędów X1 = 22,86 mm.** Czekam na pomiar suwmiarką:
- **22,86 mm (0,9")** → płytka gotowa, nic nie zmieniam.
- **25,4 mm (1,0")** → regeneruję `ESP32_DEVKIT_38P` (rzędy +2,54 mm w osi Y),
  przesuwam U3 o ~1,3 mm, reroutuję, nowe DRC i Gerbery.
