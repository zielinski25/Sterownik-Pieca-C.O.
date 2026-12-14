# KONFRONTACJA: dokument referencyjny vs TWÓJ moduł

**Data:** 2026-12-07
**Dokument:** „ESP32-WROOM-32 DEV BOARD (ESP32 DEVKIT V1, 30-pin) — TECHNICAL REFERENCE"
**Moduł:** dwa zdjęcia użytkownika (`IMG20261212220700.jpg`, `IMG20261212220651.jpg`)

---

## WERDYKT W JEDNYM ZDANIU

**Dokument jest poprawny dla standardowego DevKit V1.
Twój moduł różni się od niego JEDNĄ rzeczą: `VIN` i `VN` są zamienione miejscami.**

Po normalizacji nazw (`Dn` → `n`, `TX2` → 17, `RX2` → 16):

```
LEWY rzad od anteny w dol:
  dokument : EN  36  39  34  35  32  33  25  26  27  14  12  13  GND  VIN
  moduł    : EN  36  VIN 34  35  32  33  25  26  27  14  12  13  GND  39
                    ^^^                                           ^^^^
  różnice  : 2  (pozycje 3 i 15)

PRAWY rzad od anteny w dol:
  dokument : 23  22  1  3  21  19  18  5  17  16  4  2  15  GND  3V3
  moduł    : 23  22  1  3  21  19  18  5  17  16  4  2  15  GND  3V3
  różnice  : 0
```

**Prawy rząd: 15/15 identyczne.** Lewy: 13/15, różni się tylko para `VIN ↔ VN`.

---

## GDZIE MÓJ POPRZEDNI WNIOSEK BYŁ BŁĘDNY

Napisałem wcześniej „lewy rząd odwrócony". **To było fałszywe.**
Właściwa przyczyna rozbieżności to **dwie różne konwencje opisu**, nie odwrócenie:

| Dokument | Zdjęcie |
|---|---|
| opisuje rząd **od anteny w dół** (EN pierwsze) | czytane **od USB w górę** (EN ostatnie) |
| podaje numery bez prefiksu: `34`, `25`, `5` | sitodruk ma `D34`, `D25`, `D5` |
| podaje `TX2`, `RX2` | sitodruk ma `D17`, `D16` — **to te same piny** |

Po przeliczeniu jednej konwencji na drugą **zostaje tylko jedna realna różnica: `VIN ↔ VN`.**

---

## REALNA RÓŻNICA — i dlaczego to nie kosmetyka

| Pad | Dokument (podręcznik) | Twój moduł |
|---|---|---|
| pozycja 3 od anteny | `VN` = GPIO39, **ADC1, input only** | **`VIN` = 5 V wejście zasilania** |
| pozycja 15 od anteny | `VIN` = 5 V wejście | **`VN` = GPIO39** |

**Konsekwencja, jeśli footprint powstanie z dokumentu:**

| Pad płytki | Trafi na moduł | Efekt |
|---|---|---|
| `VIN` (5 V) | **VN = GPIO39 (ADC1)** | **5 V na wejściu analogowym** — limit 3,6 V |
| `VN` | **VIN** | moduł **nie jest zasilany** z płytki |

**Dwie możliwe przyczyny — nie do rozstrzygnięcia ze zdjęcia:**
- **(a)** odmiana klonu (ten egzemplarz tak ma),
- **(b)** błąd sitodruku (napisy zamienione, elektrycznie standardowo).

---

## TEST 10 SEKUND — bezpieczny, napięciowy

1. Zasilanie **tylko USB**, nic więcej nie podłączone.
2. Multimetr: **DC, 20 V**. Czarna sonda do GND.
3. Czerwona sonda na pad **`VN`** (pozycja 3 od anteny).
4. Potem na pad **`VIN`** (pozycja 15 od anteny).

| Odczyt | Wniosek | Co robi AI |
|---|---|---|
| `VN` ≈ **5 V**, `VIN` ≈ 0 V | sitodruk zamieniony | footprint: 5 V na padzie podpisanym `VN` |
| `VN` ≈ **0 V**, `VIN` ≈ 5 V | napisy poprawne, odmiana klonu | footprint: 5 V na padzie 15 od anteny |

**Jeden pad naraz.** Nie przykładać sondy do dwóch.

---

## CO DOKUMENT ROZSTRZYGA, A CZEGO NIE

### Rozstrzyga — i zgadza się z moimi wcześniejszymi ustaleniami

| Parametr | Dokument | Moje ustalenie |
|---|---|---|
| Piny 2 × 15 = 30 | ✅ | ✅ policzone ze zdjęcia |
| Raster 2,54 mm | ✅ | ✅ |
| `GPIO34/35/36/39` input-only | ✅ | ✅ |
| `GPIO12` HIGH przy starcie = brak bootu | ✅ | ✅ |
| ADC2 niedostępny przy Wi-Fi | ✅ | ✅ |
| `GPIO1/3` zajęte przez USB-UART | ✅ | ✅ |

**Ważne dla projektu:** użyte GPIO (14, 18, 19, 21, 22, 23, 25, 26, 27, 35, 4, 5)
— **wszystkie są w rodzinie bezpiecznych** wymienionych w dokumencie:
`13, 14, 16, 17, 18, 19, 21, 22, 23, 25, 26, 27, 32, 33`, plus 4 i 5 bezpieczne funkcjonalnie.
`GPIO19 = LASER_EN` ✅, `GPIO35 = ALERT` (input-only — **to jest OK**, ALRT to wyjście z ADS1115,
a ESP32 tylko czyta) ✅.

### Nie rozstrzyga — nadal otwarte

| Kwestia | Stan |
|---|---|
| **Rozstaw rzędów 22,86 czy 25,40** | Dokument mówi **25,4 mm** dla DevKit V1. Ze zdjęć **nie da się zmierzyć** — są pod kątem, drugi rząd poza kadrem |
| Które VIN/VN jest prawdziwe na Twoim egzemplarzu | wymaga testu z góry |

**Uwaga o rozstawie:** dokument podaje 25,4 mm dla DevKit V1, a `bluegrays.com`
(wcześniej cytowane) twierdzi, że **występują oba** i „szeroki jest najczęstszy".
Dokument jest tu **jednoźródłowy** — nie traktuję go jako rozstrzygającego.
**Nie mierzyłem Twojej płytki.** Zostaje: linijka albo podwójne pady (22,86 + 25,40).

---

## CO Z TYM ZROBIĆ

**Dokument jest dobrym punktem wyjścia, ale nie może być źródłem prawdy dla TEGO modułu**
— bo ten moduł ma `VIN`/`VN` inaczej. Jeśli AI zbuduje footprint z dokumentu bez korekty,
**płytka będzie miała 5 V na GPIO39.**

**Kolejność:**
1. Test napięciem → ustala, gdzie naprawdę jest 5 V.
2. Footprint: ten sam porządek co na module, **z VIN tam, gdzie wyjdzie z testu**.
3. Rozstaw: linijka albo podwójne pady.
4. Dopiero potem Gerbery.

---

## STATUS DOSTAWY (bez zmian)

| Element | Status |
|---|---|
| `arena/variant-30pin` / `df10935` | 🔴 **nadal BRAK w bundle v7** |
| Bundle v7 zawiera | `93878ce`, `9ee6142`, `eff7b20`, `50ae25b`, `1300e8f`, `ec7686e`, `94e08f7` |
| Płytka główna `eff7b20` md5 | ✅ `80bc28cbb37024b6d4c14497dddf853d` — zgodne |
| `DRC_report_25.4mm.txt` | ✅ 0/0, `14:08:07` — punkt E1 zamknięty |
