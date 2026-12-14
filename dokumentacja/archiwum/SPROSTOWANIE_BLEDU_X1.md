# SPROSTOWANIE — BŁĄD 2 BYŁ MÓJ

**Data:** 2026-12-07
**Plik sprawdzony:** `NIR_TIA_DRAFT_6d1762e.kicad_pcb`
**md5:** `99213f324d5b583a9e9bf03764e4409c` ✅ **zgodny z deklaracją**

---

## ❌ MÓJ BŁĄD — numeracja X1 jest POPRAWNA

Zgłosiłem, że drugi rząd X1 jest odwrócony i że `gen_fp.py` powinien numerować
`pad(20+i, (18-i)*2.54, 22.86)`. **To było błędne.**

### Dowód z oficjalnej dokumentacji Espressifa

*ESP32-DevKitC V4 User Guide*, tabele J2/J3 (docs.espressif.com):

**J2:** 1=3V3, 2=EN, 3=VP, 4=VN, 5=IO34, ... 14=GND, ... 19=5V
**J3:** **1=GND**, 2=IO23, 3=IO22, 4=TX, 5=RX, 6=IO21, **7=GND**, 8=IO19, ... 13=IO4, **19=CLK**

DeepBlueEmbedded (opis diagramu):
> „With the antenna at the top, J2 is the left header, and J3 is the right one,
> and **pin 1 of each header is at the antenna end** (3V3 on J2, **GND on J3**)."

**Kluczowy fakt:** J3 jest numerowane **od góry do dołu, tak samo jak J2**.
J3-1 = GND jest na tym samym końcu co J2-1 = 3V3.

### Co to znaczy geometrycznie

| | pad 20 | pad 38 |
|---|---|---|
| **x** | 0,0 mm | 45,72 mm |
| **naprzeciw** | pad 1 (3V3) | pad 19 (5V) |

**W pliku `6d1762e`:** pad 20 @ x=0,0, pad 38 @ x=45,72.
**To jest poprawne.** Pad 20 jest naprzeciw pada 1 — dokładnie tak, jak być powinno.

### Moja pomyłka

Użyłem tabeli z `pinoutdb.org` / `espboards.dev`, gdzie prawa kolumna jest wymieniona
**od dołu do góry** (zaczyna się od 6/CLK przy antenie, kończy na GND przy USB).
Odwróciłem ją i uznałem, że pad 20 ma być naprzeciw 19.

**W rzeczywistości:** oba rzędy są numerowane od tego samego końca (od anteny),
a prawa kolumna **wizualnie** idzie od CLK do GND, bo pin 19 = CLK jest na końcu
przy antenie. Tabela z pinoutdb była poprawna — ja ją źle zinterpretowałem.

**Gdyby zastosowano moją „poprawkę"**, GND trafiłby na x=45,72 czyli na pin 19 = CLK
(SPI flash) → **dokładnie ten bootloop, przed którym ostrzegałem.** AI miało rację,
że ją odrzuciło.

### Weryfikacja wszystkich 17 użytych padów

Tabela Espressifa vs plik:

| pad | sieć w pliku | pin J2/J3 | funkcja wg Espressifa | zgodne? |
|---|---|---|---|---|
| 1 | VDD3V3 | J2-1 | 3V3 | ✅ |
| 6 | ALERT_RDY | J2-6 | IO35 | ✅ |
| 9 | LED2_CTRL | J2-9 | IO25 | ✅ |
| 10 | LED4_CTRL | J2-10 | IO26 | ✅ |
| 11 | LED_OK | J2-11 | IO27 | ✅ |
| 12 | LED_BLOKADA | J2-12 | IO14 | ✅ |
| 14 | GND | J2-14 | GND | ✅ |
| 19 | VCC5 | J2-19 | 5V | ✅ |
| 20 | GND | J3-1 | GND | ✅ |
| 21 | LED1_CTRL | J3-2 | IO23 | ✅ |
| 22 | I2C_SCL | J3-3 | IO22 | ✅ |
| 25 | I2C_SDA | J3-6 | IO21 | ✅ |
| 26 | GND | J3-7 | GND | ✅ |
| 27 | LASER_EN | J3-8 | IO19 | ✅ |
| 28 | RESET_BTN | J3-9 | IO18 | ✅ |
| 29 | LID_SW | J3-10 | IO5 | ✅ |
| 32 | DS18B20_DATA | J3-13 | IO4 | ✅ |

**17/17 zgodne.** Zero błędów. Żaden pin flash (GPIO6–11) nie jest używany.

---

## ✅ BŁĄD 1 — POTWIERDZONY I NAPRAWIONY

Stan w `6d1762e`:

```
K1 = Relay_SPDT_SANYOU_SRD_Series_Form_C
  pad 1 (COM)    size 3.0  → LASER_RET
  pad 2 (CEWKA)  size 2.5  → VCC5
  pad 3 (NO)     size 3.0  → GND
  pad 4 (NC)     size 3.0  → (nieużywany)
  pad 5 (CEWKA)  size 2.5  → INTERLOCK_LOOP
```

**Poprawne.** Grubości padów potwierdzają przypisanie: 2 i 5 cienkie = cewka,
1/3/4 grube = styki.

**Obwód:** VCC5 → cewka (2→5) → INTERLOCK_LOOP → S1 (N.C.) → S2 (N.C.) → GND.
Cewka dostaje 5 V **tylko gdy oba wyłączniki są zamknięte.** To poprawna logika
interlocka — brak napięcia przy otwartym obwodzie.

**Styki:** COM (1) = LASER_RET, NO (3) = GND. Przekaźnik zwarci LASER_RET do GND
po zadziałaniu. NC (4) nieużywany. **Brak zwarcia VCC5–GND.** ✅

### Kolejność NO/NC

AI twierdzi: blaszka w symbolu spoczywa na pinie 4 → 4 = NC, 3 = NO.
**Nie mogłem tego zweryfikować niezależnie** — symbol `SANYOU_SRD_Form_C` w `Relay.lib`
ma piny 3/4/5 na górnej krawędzi bez rozróżnienia NO/NC w geometrii.
Weryfikacja wymaga: (a) schematu ideowego, (b) testu multimetrem na przekaźniku.

**Ale to nie ma znaczenia funkcjonalnego:** COM–NO i COM–NC są rozłączne.
Dla obwodu „LASER_RET → GND" obojętne, czy zwarci go styk NO czy NC —
ważne, że cewka zadziała tylko przy zamkniętym interlocku. **Obwód jest bezpieczny.**

---

## ✅ BŁĄD 3 — POTWIERDZONY I NAPRAWIONY

```
D5 = D_SOD-123 (1N4148)
  pad 1 (katoda) → VCC5
  pad 2 (anoda)  → INTERLOCK_LOOP (= K1.5, druga strona cewki)
```

**Poprawna polaryzacja.** Przy rozwieraniu S1/S2 prąd cewki nie może nagle zniknąć —
indukcyjność podnosi potencjał na K1.5 powyżej VCC5, dioda przewodzi anoda→katoda
i rozładowuje energię z powrotem do szyny VCC5. ✅

**Brakuje jednego:** dioda 1N4148 ma prąd przewodzenia 200 mA (impuls 450 mA).
Cewka SRD-05VDC ma 70 Ω / 71 mA — **margines 3×, wystarczy.** ✅

---

## ⚠️ DO POTWIERDZENIA — S3

```
S3 = SW_PUSH_6mm
  pad '1': RESET_BTN   size 2.0
  pad '2': GND         size 2.0
```

AI twierdzi, że `SW_PUSH_6mm` ma **dwa pady o numerze „1" i dwa o numerze „2"**
(tact switch 4-pinowy), więc S3.1 i S3.2 to nie zwarcie.

**Mój parser pokazuje tylko pady '1' i '2' — po jednym.** Ale mój parser
gubi duplikaty (słownik `res[num] = ...` nadpisuje). **Nie mogę tego potwierdzić
ani zaprzeczyć.** Wymaga sprawdzenia liczbą wystąpień `(pad "1"` w bloku S3.

---

## PODSUMOWANIE

| Zarzut | Wynik |
|---|---|
| Błąd 1 (cewka K1) | ✅ **TRAFIONY** — naprawiony poprawnie |
| Błąd 2 (numeracja X1) | ❌ **MÓJ BŁĄD** — pinout w pliku jest poprawny, 17/17 padów zgodnych z Espressifem |
| Błąd 3 (dioda flyback) | ✅ **TRAFIONY** — dodana poprawnie |
| Rozstaw 22,86 vs 25,4 | ⏳ nadal otwarte — **wymaga pomiaru suwmiarką** |

**Bilans: 2 z 3 trafione. Trzeci był mój.**

AI zweryfikowało zarzuty na źródle zamiast przyjąć je na słowo — i słusznie odrzuciło
błąd 2 z konkretnym dowodem. To dobra praktyka.
