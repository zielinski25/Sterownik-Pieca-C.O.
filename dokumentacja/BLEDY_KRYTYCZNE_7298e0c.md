# BŁĘDY KRYTYCZNE ZNALEZIONE W PŁYTCE 7298e0c

**Data:** 2026-12-07
**Plik:** `NIR_TIA_DRAFT_7298e0c.kicad_pcb` (md5 `8d70ee99961883130b2499c81ea636d6` — potwierdzony)
**Metoda:** Parsowanie S-expression + oficjalna biblioteka KiCad z GitHub

---

## 🔴 BŁĄD 1 — KRYTYCZNY: cewka przekaźnika na 2 pinach złącza J3

### Co jest w pliku

```
K1 = Relay_SPDT_SANYOU_SRD_Series_Form_C
  pad 1  ( 0.00,   0.00)  →  VCC5
  pad 2  ( 1.95,   6.05)  →  INTERLOCK_LOOP
  pad 3  (14.15,   6.05)  →  LASER_RET
  pad 4  (14.20,  -6.00)  →  GND
  pad 5  ( 1.95,  -5.95)  →  (brak sieci)
```

### Co mówi oficjalna biblioteka KiCad

**Symbol `SANYOU_SRD_Form_C`** (`Relay.lib`, wiersze 3258–3262):
```
X ~ 1 200 -300 100 U  ...   <- dolna strona, blisko lewej
X ~ 2 -200 -300 100 U  ...   <- dolna strona, blisko prawej
X ~ 3 300 300 100 D  ...
X ~ 4 100 300 100 D  ...
X ~ 5 -200 300 100 D  ...
```

**Footprint `Relay_SPDT_SANYOU_SRD_Series_Form_C`** (KiCad/kicad-footprints):
```
pad 2: at (1.95, 6.05)   size 2.5 x 2.5  drill 1.0   <- CIENKI pad = cewka
pad 5: at (1.95, -5.95)  size 2.5 x 2.5  drill 1.0   <- CIENKI pad = cewka
pad 3: at (14.15, 6.05)  size 3.0 x 3.0  drill 1.3   <- GRUBY = styk
pad 4: at (14.20, -6.00) size 3.0 x 3.0  drill 1.3   <- GRUBY = styk
pad 1: at (0.00, 0.00)   size 3.0 x 3.0  drill 1.3   <- GRUBY = styk COM
```

**Forum KiCad (forum.kicad.info #27410):**
> „As you can see from the footprint, **the relay coil is connected to pins 2 and 5**."

### Wniosek

**Cewka przekaźnika = pady 2 i 5, NIE 1 i 2.**

W pliku 7298e0c:
- pad 1 → VCC5 (powinien być stykiem)
- pad 2 → INTERLOCK_LOOP (to cewka!)
- pad 5 → brak sieci (to cewka!)
- pad 4 → GND

**Realny skutek: TRWAŁE ZWARCIE VCC5 DO GND.**

Geometria padów mówi, co jest czym:
- cewka: pady 2 @ (1,95; 6,05) i 5 @ (1,95; −5,95) → środek między nimi = (1,95; 0,05)
- pad 1 @ (0,00; 0,00) — jedyny pad w tym rejonie → **COM**
- pady 3 @ (14,15; 6,05) i 4 @ (14,20; −6,00) → **NO i NC**

**COM zawsze łączy się z NC albo NO — w każdym stanie przekaźnika.**
Skoro COM = VCC5 (K1.1), a jeden ze styków = GND (K1.4), to:

| stan przekaźnika | połączenie | skutek |
|---|---|---|
| spoczynkowy (cewka bez prądu) | COM → NC | VCC5 na NC: jeśli NC = GND → **zwarcie**; jeśli NC = LASER_RET → **5 V na linii powrotu lasera** |
| wzbudzony | COM → NO | VCC5 na NO: jeśli NO = GND → **zwarcie** |

**Niezależnie od tego, który z padów 3/4 jest NO a który NC — VCC5 jest zwierane do GND
albo podawane na powrót lasera.** Ścieżka zasilania ma 0,20 mm (0,5 A przy 1 oz) —
zwarcie z zewnętrznego zasilacza 5 V wypali ścieżkę.

**Dodatkowo cewka jest odłączona:** pad 5 nie ma sieci (AI wpisało go w `NC_PINS`
z komentarzem „styk N.C. przekaźnika — zapas"). Cewka ma więc **tylko jedno
wyprowadzenie podłączone** (pad 2 → INTERLOCK_LOOP). **Cewka nigdy nie zadziała.**

**Brak diody flyback** — w całym pliku nie ma ani jednej diody poza fotodiodami D1–D4
(`grep 1N4148|1N4007|LL4148` → zero trafień). Cewka 70 Ω bez tłumienia
przepięcia indukcyjnego.

### Jak powinno być (zgodnie z intencją z `design.py`)

Intencja była dobra: cewka w szereg z pętlą N.C. (S1 → S2), styki w obwodzie powrotu lasera.
Źle są tylko numery padów:

| pad | jest | powinno być |
|---|---|---|
| 1 (COM) | VCC5 | **LASER_RET** |
| 2 (cewka) | INTERLOCK_LOOP | **VCC5** |
| 3 (NO/NC) | LASER_RET | **GND** (NO) |
| 4 (NO/NC) | GND | **wolny** (NC) |
| 5 (cewka) | *brak sieci* | **INTERLOCK_LOOP** |

Plus **dodać diodę flyback** (1N4148 / LL4148) równolegle do cewki 2–5.

**Uwaga:** przyczyną jest błędne założenie AI. W `design.py` linia 81:
```
#   VCC5 -> K1.1 [cewka] K1.2 -> INTERLOCK_LOOP -> S1.1 | S1.2 -> IL_SEG2
```
AI uważało, że **pady 1 i 2 to cewka**. To nieprawda — cewka to **2 i 5**.
Komentarz w `NC_PINS`: `"K1.5"  # styk N.C. przekaźnika — zapas` — też błędny,
pad 5 to cewka.

### Potwierdzenie w naszym własnym pliku

`dokumentacja/netlist_TIA.kicad_net` linia 27:
```
(node (ref K1) (pin 3)) ; Cewka przekaźnika safety, koniec do GND
```
**Nasza netlista ma ten sam błąd** — też traktuje pin 3 jako cewkę.

### Poprawka

W `design.py` linia 92–93 i 133:
```python
"GND": ["K1.4", ...]              # → powinno być K1.5 (cewka) + K1.4 (styk)
"INTERLOCK_LOOP": ["K1.2", "S1.1"] # → cewka powinna być na K1.5
```

**Poprawne przypisanie (wg KiCad):**
| pad | funkcja | sieć |
|---|---|---|
| 1 | COM (styk) | LASER_RET ← przez styk |
| 3 | NO (styk) | VCC5 lasera? |
| 4 | NC (styk) | — |
| **2** | **cewka** | VCC5 lub GND |
| **5** | **cewka** | INTERLOCK_LOOP → GND |

**Do przemyślenia:** cewka musi być sterowana tranzystorem, nie pętlą N.C.
W obecnej topologii (bez klucza) przekaźnik **nigdy nie zadziała**.

---

## 🔴 BŁĄD 2 — KRYTYCZNY: numeracja padów X1 obrócona w drugim rzędzie

### Co jest w pliku

`gen_fp.py` linia 38–42:
```python
# rząd J2: piny 1..19 (y=0), rząd J3: piny 20..38 (y=22.86)
for i in range(19):
    s += pad(i + 1, round(i * 2.54, 2), 0)      # pady 1-19, x = 0..45.72
for i in range(19):
    s += pad(20 + i, round(i * 2.54, 2), 22.86) # pady 20-38, x = 0..45.72
```

**Oba rzędy numerowane od lewej do prawej.** Pad 20 jest naprzeciw pada 1, pad 38 naprzeciw pada 19.

### Co jest w rzeczywistości

Realny moduł 38-pin ma **oba rzędy numerowane od tego samego końca** (pin 1 i pin 20 przy antenie
albo przy USB — zależy od producenta, ale **zawsze oba od tego samego końca**).

Z oficjalnego pinoutu (pinoutdb / espboards):
```
lewa kolumna (góra→dół):  3V3, EN, 36, 39, 34, 35, 32, 33, 25, 26, 27, 14, 12, GND, 13, 9, 10, 11, 5V
prawa kolumna (góra→dół): 6, 7, 8, 15, 2, 0, 4, 16, 17, 5, 18, 19, GND, 21, 3, 1, 22, 23, GND
```

### Skutek — 5 błędnych przypięć

| pad | sieć | fizyczny pin który tam wejdzie | efekt |
|---|---|---|---|
| 20 | GND | **pin 38 = GPIO6 (flash)** | **ZWARCIE FLASH DO GND** |
| 21 | LED1_CTRL | pin 37 = GPIO7 (flash) | sygnał na pin flash |
| 22 | I2C_SCL | pin 36 = GPIO8 (flash) | **I²C na pin flash** |
| 26 | GND | pin 32 = GPIO4 | **GPIO4 zwarte do GND** |
| 32 | DS18B20_DATA | pin 26 = GND | **czujnik zwary do GND** |

**Moduł ESP32 nie wystartuje.** GPIO6–11 to linie SPI flash — podanie GND na GPIO6
przy starcie = brak odczytu flash = bootloop. I²C na GPIO8 też nie zadziała.

### Dlaczego DRC tego nie wykrył

DRC sprawdza **sieci w pliku**, nie rzeczywisty pinout modułu. Pad 20 ma sieć GND,
pad 22 ma I2C_SCL — formalnie wszystko się zgadza. **DRC nie wie, co jest wlutowane w gniazdo.**

### Poprawka

W `gen_fp.py`:
```python
for i in range(19):
    s += pad(i + 1, round(i * 2.54, 2), 0)
for i in range(19):
    s += pad(20 + i, round((18 - i) * 2.54, 2), 22.86)   # ODWRÓCONY drugi rząd
```

Po tej zmianie pad 20 będzie naprzeciw pada 19, a pad 38 naprzeciw pada 1.

**Albo** — jeśli moduł użytkownika ma piny numerowane jak w pliku (oba rzędy od lewej),
to numeracja jest OK, ale wtedy **trzeba przerobić mapowanie sieci** na pady 20–38.
To trzeba **potwierdzić fizycznie na zakupionym module**.

---

## 🟡 BŁĄD 3 — rozstaw rzędów 22,86 vs 25,4 mm

Już znane, ale teraz z pełnym kontekstem:

| Źródło | Rozstaw |
|---|---|
| Footprint w pliku | **22,86 mm** |
| Espressif DevKitC V4 (oficjalny) | **25,4 mm** |
| NodeMCU-32S / klony 38-pin | **22,86 mm** |
| ESP32-S3-DevKitC-1 | **22,86 mm** |

**Uwaga:** `/tmp/NIR_TIA_DRAFT.kicad_pcb` (stary plik na Drive) miał
**X1 = ESP32-WROOM-32** z rzędami 17,5 mm — jeszcze gorzej.

**Trzeba zmierzyć suwmiarką kupiony moduł.** To jedyne wiarygodne źródło.
- Jeśli 25,4 mm → AI musi regenerować footprint (deklaracja D wcześniej: „22,86, sprawdź suwmiarką")
- Jeśli 22,86 mm → footprint jest OK, ale **BŁĄD 2 nadal obowiązuje**

---

## 🟡 BŁĄD 4 — BOM vs płytka: niezgodności

| Element | BOM v5 | Płytka | Uwaga |
|---|---|---|---|
| D1–D4 | `BPW34` (THT DIP-2) | `Osram_BPW34S-SMD` (SMD 6 padów) | **inna obudowa, inny montaż** |
| X4, X5, X7 | LED 3 mm | `LED_D5.0mm` | 5 mm, nie 3 mm |
| S1, S2, S4 | `SS-5GL` (mikroprzełącznik) | `PinHeader_1x02` (goldpin) | brak przełącznika na płytce |

**D1–D4:** BPW34S to obudowa SMD (jak sama nazwa wskazuje). W koszyku TME jest `BPW34` THT.
Jeśli zostaje SMD — trzeba kupić BPW34S. Jeśli THT — trzeba zmienić footprint.

---

## PODSUMOWANIE

| # | Błąd | Waga | Wykrywalny przez DRC? |
|---|---|---|---|
| 1 | **Cewka K1 na padach 1-2 zamiast 2-5 → zwarcie VCC5 do GND** | 🔴 **ZWARCIE ZASILANIA** | ❌ NIE |
| 2 | **Numeracja X1: drugi rząd odwrócony → GND na GPIO6** | 🔴 KRYTYCZNY | ❌ NIE |
| 3 | Rozstaw rzędów X1 22,86 vs 25,4 | 🟡 BLOKUJĄCY | ❌ NIE |
| 4 | BOM vs footprinty (BPW34 SMD, LED 3/5 mm, SS-5GL) | 🟡 | ❌ NIE |
| 5 | Brak diody flyback na cewce K1 | 🟡 | ❌ NIE |

**Wszystkie pięć błędów jest niewykrywalnych przez DRC.**
**Dlatego „DRC 0/0" nic nie znaczy w tym projekcie.**

Płytka **nie nadaje się do produkcji**:
- błąd 1 = zwarcie zasilania + cewka nigdy nie zadziała
- błąd 2 = ESP32 nie wystartuje (GND na linii flash)

### Dlaczego DRC tego nie złapał — i dlaczego nie złapie

DRC porównuje **sieci w pliku z sieciami w pliku**. Jeśli projektant zadeklarował
`K1.1 = VCC5` i `K1.4 = GND`, to DRC widzi „dwie różne sieci, brak zwarcia".
Fizyczne zwarcie powstaje **wewnątrz elementu** (przez styk przekaźnika i cewkę) —
a DRC modelu wewnętrznego elementu nie zna.

To samo z X1: DRC nie wie, że w gniazdo zostanie wpięty moduł, który zwierze pady 20–38.
**Jedyne wyjście:** ręczna weryfikacja pinoutów wobec datasheetów — albo test
na zmontowanej płytce przed produkcją seryjną.
