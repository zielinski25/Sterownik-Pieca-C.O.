# LISTA ZAKUPOWA — PŁYTKA TIA + RESZTA PROJEKTU

**Data:** 2026-12-07
**Źródła:** `netlist_TIA.kicad_net` (49 komp.), `LISTA_TME_do_wklejenia.txt`, `SPEC_PLYTKA_OPTYKA_WER6.md`, `SPEC_KOSZYK_TME_KROK_C.md`

---

## Część A — sama płytka TIA (do wklejenia w TME)

Pełna lista w pliku **`dokumentacja/LISTA_TME_PCB_TIA_do_wklejenia.txt`**.
Skrót — jedna linia do pola „szukaj wielu pozycji”:

```
LMC6482AIMX/NOPB, ADS1115IDGSR, ESP32-WROOM-32E-N4, BPW34
4k7 0805 1%, 49R9 0603 1%, 220R 0805 1%, 47k 0805 1%, 1k 0805 1%
220p C0G 0603, 100n 0603, 10u 0805
SRD-05VDC-SL-C, SS-5GL, 3mm LED zielona, 3mm LED czerwona
PinHeader 2x01, goldpin 1x3
```

Wersja tabelaryczna:

| # | Symbol | Ilość | Rola | Uwaga |
|---|---|---|---|---|
| 1 | LMC6482AIMX/NOPB | 2 | TIA U1+U2 | SOIC-8 — **nie** DIP-8 |
| 2 | ADS1115IDGSR | 1 | ADC U3 | VSSOP-10 — **nie** moduł |
| 3 | ESP32-WROOM-32E-N4 | 1 | X1 | moduł SMD 18×25,5 — **nie** DevKit |
| 4 | BPW34 | 4 | D1–D4 | stara lista miała x1 |
| 5 | SRD-05VDC-SL-C | 1 | K1 | = footprint „Shrl-05VDC-SL-C” |
| 6 | SS-5GL | 3 | S1, S2, S4 | mikroprzełącznik N.C. |
| 7 | 4k7 0805 1% | 8 | Rf + pull-upy | |
| 8 | 49R9 0603 1% | 4 | Rs | dokładnie 49,9 Ω |
| 9 | 220R 0805 1% | 5 | R_LED | |
| 10 | 47k 0805 1% | 1 | R9 | |
| 11 | 1k 0805 1% | 1 | R10 | |
| 12 | 220p C0G 0603 | 4 | Cf | **tylko C0G/NP0** |
| 13 | 100n 0603 | 4 | C5–C8 | |
| 14 | 10u 0805 | 1 | C9 | |
| 15 | goldpin 1×3 | 1 | X2 | DS18B20 |
| 16 | PinHeader 2×01 | 2 | X3, X6 | |
| 17 | LED 3 mm zielona | 1 | X8 | LED_OK |
| 18 | LED 3 mm czerwona | 1 | X9 | LED_BLOKADA |
| 19–21 | LED 3 mm IR 880/940/1050 nm | po 1 | X4, X5, X7 | opcjonalnie — patrz ostrzeżenie 4 |

**Czego brakuje (dokupić):** AMS1117-3.3 + 2× 10 µF ceramiczny (stabilizator VDD3V3 — netlista go nie ma!), klucz lasera (MOSFET), śruby M3 ×4, złącze zasilania.

---

## Część B — reszta systemu (driver LED/laser, optyka, obudowa)

Ze starej listy `LISTA_TME_do_wklejenia.txt` — to **inny układ**, nie płytka TIA:

| # | Symbol | Ilość | Rola |
|---|---|---|---|
| 1 | TSHF5410 | 1 | LED IR 890 nm (Ch1) |
| 2 | TSAL6400 | 2 | LED IR 940 nm (Ch2 + zapas) |
| 3 | LCU982561A | 1 | **laser 975 nm 25 mW — KLASA 3B, okulary!** |
| 4 | LM317BT | 1 | stabilizator prądowy lasera |
| 5 | DS18B20 (hermetyczny) | 1 | temperatura ziarna |
| 6 | PR01-36R | 1 | 36 Ω / 1 W — napęd Ch1/Ch2 (94 mA) |
| 7 | PR02-15R | 2 | 15 Ω / 2 W — szeregowo 30 Ω, nastawa lasera |
| 8 | PR02-22R | 2 | 22 Ω / 2 W — równolegle 11 Ω, Ch4 |
| 9 | BC337-40 | 4 | klucze NPN |
| 10 | IRLZ44N | 1 | MOSFET Ch4 |
| 11 | BC547B | 2 | pomocnicze |
| 12 | BAT85S | 2 | klamra wyjścia TIA |
| 13 | BAT42 | 2 | zabezpieczenie lasera |
| 14 | AO3401A | 1 | ochrona polaryzacji |
| 15 | 1N4007 | 2 | diody |
| 16 | L7805ACV | 1 | stabilizator 5 V |
| 17 | RLB0912 | 2 | koraliki ferrytowe |
| 18 | ICM-308-1-GT | 2 | podstawki DIP-8 |
| 19 | 100n | 8 | odsprzęganie |
| 20 | 10u | 4 | filtrowanie |
| 21 | 100u 25V | 2 | filtrowanie |
| 22 | 1k / 100R / 10k / 270R / 36R 1% | po 2 | drobnica drivera |

**Koszt orientacyjny części B:** ~124 zł (szacunek, ceny drobnicy przybliżone — patrz `LISTA_TME_do_wklejenia.txt`).

**Uwaga:** jeśli lutujesz TIA na SOIC (płytka), z części B potrzebujesz jeszcze **podstawek/przejściówek? Nie** — U1/U2 są SMD. Z części B odpada LMC6482IN i ICM-308 (podstawki DIP) — chyba że budujesz wersję THT na płytce uniwersalnej.

---

## Część C — spoza TME (etap 2 i 3)

| Element | Koszt | Gdzie | Kiedy |
|---|---|---|---|
| Waga 0,1 g (jubilerska ≥200 g) | ~60 zł | Allegro | ETAP 2 |
| Folia PTFE 0,1–0,25 mm | 5–10 zł | sklep techniczny | ETAP 2 |
| Suwmiarka, docisk, słoiki | ~40 zł | masz / market | ETAP 2 |
| Waga 0,01 g | ~120 zł | Allegro | ETAP 3 |

**PTFE 1 mm i 4 mm z BOM są ZA GRUBE** — potrzebna cienka folia 0,1–0,25 mm (1 mm przepuszcza tylko 9 % światła).

---

## Kolejność działań

1. **Najpierw napraw netlistę** — 7 zwartych rezystorów (R11, R12, R_LED1, R_LED2, R_LED4, R_OK, R_BLOKADA) + duplikat R10.2 (GND/ADDR_GND). Bez tego płytka nie działa, a DRC zgłosi błędy.
2. **Dodaj brakujące elementy do schematu:** stabilizator 3,3 V, klucz lasera.
3. **Zamów część A** (płytka TIA) — po poprawieniu netlisty.
4. **Zamów część B** (driver + optyka) — niezależnie od części A.
5. **Część C** — przed etapem 2 pomiarów.

> **Zasada:** nie zamawiać płytek według wer. 3 ani wer. 5 — obowiązuje wer. 6 (R = 10 mm, okno fi 40 mm).
