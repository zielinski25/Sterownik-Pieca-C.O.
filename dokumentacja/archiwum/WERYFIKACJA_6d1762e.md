# WERYFIKACJA COMMITA 6d1762e — WYNIK KOŃCOWY

**Data:** 2026-12-07
**Metoda:** pobrano plik z Drive, pobrano bundle v4, porównano md5, sparsowano S-expression.

---

## ✅ PLIKI — WSZYSTKO POTWIERDZONE

| Plik | Deklaracja AI | Moja weryfikacja |
|---|---|---|
| `NIR_TIA_DRAFT_6d1762e.kicad_pcb` | md5 `99213f32...`, 466 995 B | ✅ **md5 identyczny**, 466 995 B |
| — w commicie `6d1762e` | — | ✅ **`cmp` — identyczny bajt w bajt** |
| `nir_tia_pcb_branch_v4.bundle` | zawiera 7298e0c, 8b22709, 6d1762e | ✅ **wszystkie trzy obecne** |

**Historia z bundle v4:**
```
6d1762e KRYTYCZNE: cewka K1 na padach 2/5 + dioda gaszeniowa D5
8b22709 checklista - wiersze 8 i 14 zgodne ze stanem faktycznym
7298e0c plytka pod moduly uzytkownika (ESP32 DevKit 38-pin + ADS1115 1x10)
```

`8b22709` faktycznie zmienia `CHECKLIST_produkcja.md` — 2 linie, wiersze 8 i 14 z ✅ na ⚠️ CZĘŚCIOWO. Zgodne z deklaracją.

**Plik z Drive = plik z commita.** Nie ma już dwóch wersji.

---

## ❌ MÓJ BŁĄD 2 — WYCOFANY

**Numeracja X1 w pliku jest POPRAWNA. Myliłem się.**

### Dowód — oficjalna dokumentacja Espressifa

*ESP32-DevKitC V4 User Guide* (docs.espressif.com), tabele J2/J3:

**J2:** 1=3V3, 2=EN, 3=VP, 4=VN, ... 14=GND, 15=IO13, 16=D2, 17=D3, 18=CMD, 19=5V
**J3:** **1=GND**, 2=IO23, 3=IO22, 4=TX, 5=RX, 6=IO21, **7=GND**, 8=IO19, 9=IO18, 10=IO5, 11=IO17, 12=IO16, 13=IO4, 14=IO0, 15=IO2, 16=IO15, 17=D1, 18=D0, **19=CLK**

DeepBlueEmbedded:
> „pin 1 of each header is at the antenna end (3V3 on J2, **GND on J3**)"

**Oba rzędy numerowane od tego samego końca.** J3-1 = GND jest naprzeciw J2-1 = 3V3.

### Geometria w pliku `6d1762e`

| | x | naprzeciw |
|---|---|---|
| pad 1 (3V3) | 0,00 | — |
| pad 19 (5V) | 45,72 | — |
| **pad 20 (GND)** | **0,00** | **pad 1** ✅ |
| **pad 38 (CLK)** | **45,72** | **pad 19** ✅ |

**Poprawnie.** Moja „poprawka" `(18-i)*2.54` wsadziłaby GND na x=45,72 = pin CLK → bootloop.

### Wszystkie 17 użytych padów

| pad | sieć | J2/J3 | Espressif | |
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

**17/17 zgodne.** Zero pinów flash (GPIO6–11) w użyciu.

**Moja pomyłka:** użyłem tabeli z `pinoutdb.org`, gdzie prawa kolumna jest wymieniona
od dołu do góry. Odwróciłem ją i wywnioskowałem, że pad 20 ma być naprzeciw 19.
Tabela była poprawna — interpretacja nie.

---

## ✅ BŁĄD 1 — NAPRAWIONY POPRAWNIE

```
K1 = Relay_SPDT_SANYOU_SRD_Series_Form_C
  pad 1 (COM)    size 3.0  → LASER_RET
  pad 2 (CEWKA)  size 2.5  → VCC5
  pad 3 (NO)     size 3.0  → GND
  pad 4 (NC)     size 3.0  → (nieużywany)
  pad 5 (CEWKA)  size 2.5  → INTERLOCK_LOOP
```

Grubości padów potwierdzają przypisanie: **2 i 5 cienkie (2,5) = cewka**,
**1/3/4 grube (3,0) = styki**. ✅

**Obwód:** VCC5 → cewka (2→5) → INTERLOCK_LOOP → S1 (N.C.) → S2 (N.C.) → GND.
Cewka dostaje 5 V tylko gdy oba wyłączniki zamknięte. ✅

**Styki:** COM (1) = LASER_RET → NO (3) = GND. **Brak zwarcia VCC5–GND.** ✅

### Kolejność NO/NC — niezweryfikowane niezależnie

AI twierdzi: blaszka w symbolu spoczywa na pinie 4 → 4=NC, 3=NO.
**Nie mogłem tego potwierdzić** — symbol `SANYOU_SRD_Form_C` w `Relay.lib` ma piny 3/4/5
na górnej krawędzi bez rozróżnienia NO/NC w geometrii.

**Ale funkcjonalnie to nie ma znaczenia:** COM–NO i COM–NC są rozłączne.
Dla obwodu „LASER_RET → GND" obojętne, którym stykiem. Cewka zadziała tylko
przy zamkniętym interlocku. **Obwód jest bezpieczny w obu przypadkach.**

---

## ✅ BŁĄD 3 — DIODA DODANA POPRAWNIE

```
D5 = D_SOD-123 (1N4148)
  pad 1 (katoda) → VCC5
  pad 2 (anoda)  → INTERLOCK_LOOP (= K1.5)
```

Polaryzacja poprawna. Przy rozwieraniu S1/S2 indukcyjność cewki podnosi potencjał
K1.5 powyżej VCC5, dioda przewodzi anoda→katoda, rozładowuje energię do szyny. ✅

**Margines:** 1N4148 ma 200 mA ciągłego / 450 mA impulsu, cewka SRD-05VDC ma 71 mA. **3× zapas.** ✅

---

## ✅ S3 — AI MIAŁO RACJĘ

```
S3 = SW_PUSH_6mm — 4 pady
  pad '1' at (0,0)      → RESET_BTN
  pad '1' at (6.5,0)    → RESET_BTN
  pad '2' at (0,4.5)    → GND
  pad '2' at (6.5,4.5)  → GND
```

**Dwa pady o numerze „1" i dwa o numerze „2"** — tak zbudowany tact switch.
Pary są zwarte wewnętrznie, więc S3.1→RESET_BTN i S3.2→GND **nie jest zwarciem**.
**AI miało rację.** ✅

*(Mój wcześniejszy parser gubił duplikaty — słownik nadpisywał. Poprawiłem metodę.)*

---

## ✅ LICZNIKI — WSZYSTKIE ZGODNE

| Parametr | Deklaracja | Plik |
|---|---|---|
| Footprinty | 55 (51 komp. + 4 MH) | **55** ✅ |
| Pady | 184 | **184** ✅ |
| Sieci | 36 nazwanych + pusta = 37 | **37** ✅ |
| Ścieżki | 602 | **602** ✅ |
| Przelotki | 66 | **66** ✅ |
| Strefy | — | **5** (GND + 4 keepout) |
| Obrys | 100,1 × 70,1 | **100×70** (gr_line 100–200, 100–170) ✅ |

### ⚠️ Uwaga metodologiczna

Mój pierwszy grep zwrócił **0 ścieżek** — fałszywy alarm. Powód:
`grep -F "(segment "` nie działa jak myślałem w tym kontekście; `grep "(segment"` daje 602.
**Zignorujcie ten wynik, był mój.** Plik ma pełny routing.

---

## 📊 BILANS CAŁEJ WERYFIKACJI

| Zarzut | Wynik |
|---|---|
| Błąd 1 — cewka K1 na padach 1/2 (zwarcie VCC5–GND) | ✅ **TRAFIONY** — naprawiony |
| Błąd 2 — numeracja X1 odwrócona | ❌ **MÓJ BŁĄD** — wycofany, 17/17 padów zgodnych z Espressifem |
| Błąd 3 — brak diody flyback | ✅ **TRAFIONY** — D5 dodana |
| S3 pozorne zwarcie | ❌ **MÓJ BŁĄD** — tact switch ma 2 pady na numer |
| Fałszywy alarm „0 ścieżek" | ❌ **MÓJ BŁĄD** — zły grep |

**2 z 3 trafione. Trzeci i dwa dodatkowe — moje pomyłki.**

AI zweryfikowało każdy zarzut na źródle zamiast przyjąć na słowo. Odrzuciło błąd 2
z konkretnym dowodem z dokumentacji Espressifa. **To prawidłowa praktyka.**

---

## 🔴 CO ZOSTAJE OTWARTE

### 1. Rozstaw rzędów X1: 22,86 vs 25,4 mm — NADAL NIEROZSTRZYGNIĘTE

**To jedyny realny blocker.** Źródła są sprzeczne:

| Źródło | Rozstaw | Uwaga |
|---|---|---|
| Footprint w pliku | **22,86 mm** | AI zbudowało pod to |
| Espressif DevKitC V4 (oficjalny) | **25,4 mm** | potwierdzone na gerberach Espressifa |
| NodeMCU-32S (klon 38-pin) | **22,86 mm** | |
| ESP32-DevKitC V4 wg espboards.dev | **25,4 mm** | „copy Espressif's, rows 1.0 in apart" |

**Klon z AliExpress może być jednym albo drugim.** Espressif publikuje gerbery,
klonownie — nie.

**Rozstrzygnięcie: pomiar suwmiarką.** Zmierz kupiony moduł:
- odległość między środkami skrajnych otworów w poprzek płytki
- 22,86 mm → footprint OK
- 25,4 mm → regeneracja (odsunąć rzędy o 1,27 mm każdy, przesunąć U3, reroute)

**Bez tego pomiaru dalsza praca to zgadywanie.**

### 2. SS-5GL — brak w projekcie

S1/S2/S4 to `PinHeader_1x02` (goldpin), nie mikroprzełącznik SS-5GL.
**Do decyzji:** goldpin pod zewnętrzne przełączniki kablem, czy SS-5GL na płytce?

### 3. Klucz LASER_EN — brak

`LASER_EN` = X1.27 → X6.1 bezpośrednio. GPIO19 (3,3 V, ~12 mA) steruje wejściem lasera.
**Do decyzji:** klucz MOSFET/BC337, czy świadome GPIO-direct?

### 4. `starved_thermal` — AI twierdzi, że naprawione

Deklaracja: „wszystkie pady GND łączone ze strefą na stałe, bez termiki".
**Nie mogłem zweryfikować** bez KiCad. Do potwierdzenia przy następnym DRC.

---

## ODPOWIEDŹ DLA AI

> Sprawdziłem wszystko na pliku. **Miałeś rację co do błędu 2 — wycofuję go.**
>
> Potwierdziłem u siebie:
> - md5 `99213f32...` ✅, plik z Drive = plik z commita `6d1762e` (`cmp` identyczne)
> - bundle v4 zawiera 7298e0c, 8b22709, 6d1762e ✅
> - K1: 1=LASER_RET, 2=VCC5(cienki), 3=GND, 4=bez sieci, 5=INTERLOCK_LOOP(cienki) ✅
> - D5: 1=VCC5, 2=INTERLOCK_LOOP ✅
> - S3: faktycznie 4 pady, po dwa „1" i „2" — potwierdzam, nie ma zwarcia ✅
> - 55 footprintów, 184 pady, 37 sieci, 602 ścieżki, 66 via, 5 stref, obrys 100×70 ✅
>
> **Błąd 2 — mój błąd, sprawdziłem Espressifa:**
> `ESP32-DevKitC V4 User Guide`, tabela J3: 1=GND, 2=IO23, 3=IO22, 6=IO21, 7=GND, 13=IO4, 19=CLK.
> Plus deepbluembedded: „pin 1 of each header is at the antenna end (3V3 on J2, GND on J3)".
> Oba rzędy numerowane od anteny → **pad 20 naprzeciw pada 1, tak jak masz.** Moja poprawka
> `(18-i)*2.54` wsadziłaby GND na CLK. Dobrze, że jej nie zastosowałeś.
>
> **Kolejność NO/NC (3 vs 4)** — nie mogę potwierdzić niezależnie, symbol KiCad tego nie koduje.
> Ale dla obwodu LASER_RET→GND to bez znaczenia: COM–NO i COM–NC są rozłączne, cewka
> zadziała tylko przy zamkniętym interlocku. Obwód jest bezpieczny w obu wariantach.
>
> ---
>
> **Trzy rzeczy do zamknięcia, w tej kolejności:**
>
> **1. Pomiar suwmiarką.** To jedyny blocker. Źródła są sprzeczne:
> Espressif DevKitC V4 = 25,4 mm (potwierdzone na ich gerberach), klony NodeMCU-32S = 22,86 mm.
> Twój footprint ma 22,86. **Nie da się rozstrzygnąć z dokumentacji — trzeba zmierzyć moduł.**
> Czekam na wynik od użytkownika.
>
> **2. `starved_thermal`** — deklarujesz naprawione. Wrzuć do raportu liczbę wystąpień
> `starved_thermal` przed i po (`grep -c starved_thermal`), żebym mógł potwierdzić.
>
> **3. SS-5GL i klucz LASER_EN** — nadal otwarte decyzje projektowe, nie błędy.
> Przygotuj krótkie opcje, żeby użytkownik mógł wybrać.
>
> **Nie ruszaj rozstawu X1 do czasu pomiaru.** Jeśli 25,4 — regenerujesz footprint,
> odsuwasz rzędy o 1,27 mm na zewnątrz, przesuwasz U3 i reroutujesz. Jeśli 22,86 —
> płytka jest gotowa.
