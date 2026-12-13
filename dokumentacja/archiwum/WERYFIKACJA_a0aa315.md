# WERYFIKACJA COMMITA a0aa315 — DOWODY I OPCJE A/B

**Data:** 2026-12-07
**Metoda:** pobrano bundle v5, wyciągnięto commity, sparsowano S-expression.

---

## ✅ BUNDLE v5 — POTWIERDZONY

```
a0aa315 NIR-TIA: dowod starved_thermal (przed/po) + opcje decyzyjne A/B
6d1762e NIR-TIA KRYTYCZNE: cewka K1 na padach 2/5 + dioda gaszeniowa D5
8b22709 NIR-TIA: checklista - wiersze 8 i 14 zgodne ze stanem faktycznym
7298e0c NIR-TIA: plytka pod moduly uzytkownika (ESP32 DevKit 38-pin + ADS1115 1x10)
```

Wszystkie cztery commity obecne. ✅

**`a0aa315` NIE rusza płytki:**
```
 nir_tia_pcb/reports/DECYZJE_AB.md                  | 50 +++++++++++
 nir_tia_pcb/reports/STARVED_THERMAL_before_after.txt | 51 +++++++++++
 nir_tia_pcb/tools/finalize.py                      | 18 +++---
```
`git diff 6d1762e a0aa315` → **zero zmian w `.kicad_pcb`**. Deklaracja „board bez zmian, md5 99213f32" ✅

---

## ✅ STARVED_THERMAL — DOWÓD SOLIDNY

### Metoda jest poprawna

Ten sam `board.ses`, dwa przebiegi `finalize.py` różniące się **wyłącznie**
zmienną `GND_SOLID`. Wszystko inne identyczne. To prawidłowy eksperyment A/B.

### Przełącznik w `finalize.py` — prawdziwy

```python
-    solid = 0
-    for fp in b.GetFootprints():
-        for pd in fp.Pads():
-            if pd.GetNetname() == "GND":
-                pd.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
+    if os.environ.get("GND_SOLID", "1") == "1":
+        solid = 0
+        for fp in b.GetFootprints():
+            for pd in fp.Pads():
+                if pd.GetNetname() == "GND":
+                    pd.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
+        print(f"4) pady GND ze strefą na stałe: {solid}")
+    else:
+        print("4) pady GND: TERMIKA (tryb porównawczy GND_SOLID=0)")
```

`ZONE_CONNECTION_FULL` = pad łączony ze strefą na całej powierzchni, bez termiki.
Poprawna implementacja. ✅

### Wyniki — potwierdzone wobec pliku

| Przebieg | `starved_thermal` | DRC |
|---|---|---|
| A) `GND_SOLID=0` (termika) | **2** | 2 violations |
| B) `GND_SOLID=1` (na stałe) | **0** | **0 violations, EXIT=0** |

**Współrzędne z raportu — sprawdziłem każdą:**

| Pad | raport | obliczone z pliku | |
|---|---|---|---|
| X1.20 | (140.00, 130.86) | X1 @(140,108) + pad lokalnie (0; 22.86) = **(140.00, 130.86)** | ✅ |
| X2.1 | (165.50, 157.00) | X2 @(165.5,157) + pad lokalnie (0;0) = **(165.50, 157.00)** | ✅ |

**Liczba padów GND:** raport mówi 29, policzyłem w pliku: **29**. ✅

**Werdykt:** dowód jest prawdziwy i sprawdzalny. Termika dawała 2 błędy
w wąskich gardłach (przy wycięciach SUM i przy krawędzi), połączenie na stałe daje 0.

**Ocena inżynierska:** dla płytki 2-warstwowej z jedną strefą GND i prądami
rzędu mA — połączenie na stałe jest **akceptowalne**. Termika ma sens przy
lutowaniu falowym elementów THT o dużych masach cieplnych, ale tu straty
w 29 padach GND są pomijalne. **Decyzja obroniona.**

---

## ✅ OPCJE A/B — TREŚĆ MERYTORYCZNA POPRAWNA, Z JEDNYM BRAKIEM

### SS-5GL (opcja A/B) — poprawnie

| | A) goldpin | B) SS-5GL na płytce |
|---|---|---|
| Miejsce | 0 mm² | ~20×10 mm + dźwignia 15 mm |
| Zapełnienie | 46 % | nadal < 100 %, wejdzie |
| Praca | 0 | ~1 sesja (przesunięcia + reroute) |

**Pytanie do użytkownika jest właściwe.** To rzeczywiście decyzja o montażu, nie błąd.

### Klucz LASER_EN — **UWAGA: raport jest niejednoznaczny**

Raport mówi „2N7002 + 100 Ω **przy X6**". To za mało. Sprawdziłem topologię:

```
X1.27 (GPIO19) --LASER_EN--> X6.1 --- [DRIVER LASERA] --- X6.2 --LASER_RET--> K1.1 (COM)
                                                                                 |
                                                                          K1.3 (NO) --- GND
```

**Przekaźnik siedzi w obwodzie POWROTU, nie w obwodzie EN.**

| gdzie wstawić 2N7002 | skutek |
|---|---|
| **między GPIO19 a X6.1** | ✅ OK — wzmacniacz sygnału, interlock nietknięty |
| **między X6.2 a K1.1** | 🔴 **OMIJA PRZEKAŹNIK = likwiduje interlock** |

Jeśli klucz wstawi się w obwód powrotu, przekaźnik przestaje być jedyną drogą
prądu lasera — **sprzętowy interlock przestaje działać**. To sprzeczne z wymogiem
„interlock musi być sprzętowy, nie tylko firmware" (klasa 3B).

**Raport tego nie precyzuje.** Trzeba dopisać: *klucz wyłącznie w torze EN
(GPIO19 → X6.1), nigdy w torze powrotu (X6.2 → K1).*

### Dodatkowa uwaga: aktywny-LOW

Raport proponuje „łatwo zrobić aktywny-LOW". Przy aktywnym-LOW:
- GPIO19 w stanie niskim → laser włączony
- **Reset ESP32 / utrata zasilania → GPIO w stanie wysokim → laser wyłączony** ✅

Przy aktywnym-HIGH: **reset = laser nieaktywny** też jest OK (bo GPIO startuje w low).
**Oba warianty bezpieczne przy starcie.** Ale aktywny-LOW jest odporniejszy
na przypadkowe załączenie przy zwarciu GPIO do masy.

---

## 📋 CO DALEJ — DECYZJE DO PODJĘCIA

### Dla użytkownika (2 pytania)

**Pytanie 1 — klapka:**
- **A)** goldpin 1×2, mikroprzełącznik w obudowie na przewodach → 0 pracy
- **B)** SS-5GL lutowany na płytce → ~1 sesja

**Pytanie 2 — laser 980 nm:**
- **A)** gotowy sterownik z wejściem TTL/EN (≤12 mA) → 0 pracy
- **B)** goła dioda / driver >20 mA → klucz 2N7002, ~30 min

### Dla AI (1 uzupełnienie)

**Dopisz do `DECYZJE_AB.md` w opcji B (klucz LASER_EN):**
> Klucz 2N7002 wyłącznie w torze EN: GPIO19 → bramka, dren → X6.1.
> **NIGDY w torze powrotu X6.2 → K1** — to ominęłoby przekaźnik i zlikwidowało
> sprzętowy interlock.

### Nadal zablokowane

**Rozstaw X1 = 22,86 mm.** Czeka na pomiar suwmiarką. Bez tego nie ma sensu
ruszać czegokolwiek innego — jeśli okaże się 25,4 mm, trzeba przesuwać U3
i reroutować, więc zmiany w S1/S2/S4 i tak by się rozjechały.

---

## BILANS

| Element | Status |
|---|---|
| Bundle v5, 4 commity | ✅ potwierdzone |
| `a0aa315` nie rusza płytki | ✅ potwierdzone (diff pusty dla .kicad_pcb) |
| `GND_SOLID` w `finalize.py` | ✅ prawdziwy przełącznik |
| Dowód `starved_thermal` 2→0 | ✅ **solidny, współrzędne co do 0,01 mm** |
| 29 padów GND | ✅ potwierdzone |
| Opcje A/B — SS-5GL | ✅ poprawnie |
| Opcje A/B — klucz LASER_EN | ⚠️ **nieprecyzyjne: gdzie klucz?** |

**Zero moich błędów tym razem. Jedno uzupełnienie do raportu AI.**
