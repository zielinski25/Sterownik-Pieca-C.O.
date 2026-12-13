# AUDYT LISTY ZAKUPOWEJ v5 vs RZECZYWISTA PŁYTKA (6d1762e)

**Data:** 2026-12-07
**Podstawa:** `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` z commita `6d1762e` (md5 `99213f32…`)
**Sytuacja:** użytkownik ma **tylko ESP32 38-pin z AliExpress**. Nic więcej nie kupione,
nic nie wydrukowane. Wszystko w fazie projektu — **mamy pełną swobodę zmian.**

---

## WERDYKT

Lista `LISTA_FINALNA_TME_QUICKBUY.txt` **nie wystarczy do zbudowania płytki**.
Brakuje **5 pozycji**, z czego **3 są krytyczne**, i **1 pozycja ma zły typ montażu**.

To nie jest wina AI od płytki — to rozjazd między listą zakupową a płytką.
Lista była aktualizowana (v4 → v5) pod kątem zmiany ESP32, ale **zmiany w płytce
z commitów `7298e0c` → `6d1762e` nie zostały do niej dopisane.**

---

## 🔴 KRYTYCZNE — brakuje w liście, a jest na płytce

### 1. K1 — przekaźnik SRD-05VDC-SL-C

**Status:** jest w liście, ale **tylko w sekcji „POZA TME — kup osobno"** (linia 102).
Nie ma go w polu Quick Buy.

```
K1   SRD-05VDC-SL-C   5 padów THT   Relay_SPDT_SANYOU_SRD_Series_Form_C
```

To **element bezpieczeństwa** — sprzętowy interlock lasera klasy 3B.
Bez niego płytka nie spełnia funkcji ochronnej. **Nie wolno pominąć.**

Do kupienia: Allegro / ABC-RC / Maritex / Gotronik, ~3–10 zł.
**Uwaga z listy:** NIE brać RS-5 (Rayex) — to DPDT, nie pasuje do footprintu.

### 2. D5 — dioda gaszeniowa 1N4148 (SOD-123)

**Status:** **całkowicie nieobecna** w liście (0 wystąpień „1N4148", 0 „D5").

```
D5   1N4148   2 pady SMD   D_SOD-123
      pad 1 (katoda) = VCC5
      pad 2 (anoda)  = INTERLOCK_LOOP
```

Dodana w commicie `6d1762e` razem z poprawką cewki K1. **Bez niej cewka K1
przy wyłączaniu generuje przepięcie** — może uszkodzić GPIO albo sterownik.

Do kupienia: 1N4148W (SOD-123), ~0,30 zł. Są też w TME:
`1N4148W-7-F` (Diodes Inc) — wchodzi do Quick Buy.

### 3. R14 — rezystor 10 kΩ 0805

**Status:** **całkowicie nieobecny** w liście. Jedyne „10k" w pliku to opis
wewnętrznych pull-upów modułu ADS1115 — nie pozycja do zamówienia.

```
R14  10k   2 pady 0805   R_0805_2012Metric
     pad 1 = VDD3V3
     pad 2 = ALERT_RDY
```

To **pull-up wyjścia ALERT** modułu ADS1115. Wyjście ALRT jest **open-drain** —
bez pull-upu nigdy nie podniesie się do stanu wysokiego i firmware nie wykryje
przekroczenia progu. **Funkcja alarmu nie zadziała.**

Do kupienia: `RC0805FR-0710KL` (YAGEO) lub dowolny 10k 0805 1%.

---

## 🟠 WAŻNE — jest na płytce, brak w liście

### 4. S3 — przycisk RESET (SW_PUSH_6mm)

**Status:** **całkowicie nieobecny** (0 wystąpień „SW_PUSH", „tact", „przycisk"
poza zdaniem o przyciskach na DevKicie).

```
S3   RESET_NO   4 pady THT   SW_PUSH_6mm
     pady 1 (×2) = RESET_BTN
     pady 2 (×2) = GND
```

Tact switch 6×6 mm, 4 piny. Do kupienia: `TL1105` / `TS-1088` / dowolny
6×6 mm THT, ~0,50 zł. TME ma np. `DTSM-62N-V-T/R`? — **uwaga: to SMD.**
Potrzebny **THT 6×6**. W TME: `PTS645SM43SMTR92LFS` jest SMD — nie brać.
Szukać „tact switch 6x6 THT" lub kupić na Allegro (5 szt. za 2 zł).

**Bez S3 nie ma przycisku resetu na płytce** — da się żyć (reset przez USB),
ale pady zostaną puste.

### 5. X4 / X5 / X7 — diody 5 mm (880 / 940 / 1050 nm)

**Status:** wspomniane ogólnie w sekcji „POZA TME" (linia 107), **bez konkretnych
symboli i bez ilości**:

> „3) X4, X5, X7 — diody IR 880 / 940 / 1050 nm ~15-25 zł
> TME ma konkretne symbole (TSHA/TSHF/TSAL) ale trzeba wybrać model."

```
X4   LED_880nm    2 pady THT   LED_D5.0mm
X5   LED_940nm    2 pady THT   LED_D5.0mm
X7   LED_1050nm   2 pady THT   LED_D5.0mm
```

**Uwaga:** „1050 nm" jako dioda LED **praktycznie nie istnieje** w obudowie 5 mm.
Dostępne są 1050 nm **lasery** (i to one są w projekcie osobno, X6).
Trzeba zdecydować, co realnie wlutować w X7 — patrz sekcja „DO DECYZJI".

---

## 🔴 ZŁY TYP MONTAŻU — nie wlutuje się

### 6. BPW34-V (THT) vs Osram_BPW34S-SMD (SMD)

**Lista mówi:**
```
| 3 | BPW34-V | 4 | fotodioda PIN THT | D1, D2, D3, D4 |
```

**Płytka ma:**
```
D1–D4   BPW34   Osram_BPW34S-SMD   2 pady elektryczne, layers = F.Cu / F.Mask, ZERO otworów
```

**Weryfikacja z pliku** — pole `descr` footprintu:
```
"PhotoDiode, plastic SMD DIL, 4.5x4mm, area: 2.65x2.65mm,
 https://dammedia.osram.info/.../BPW%2034%20S_EN.pdf"
```

Footprint pochodzi z noty **BPW 34 S** — czyli wersji **SMD**.
Fotodioda THT BPW34 (5×4 mm, rast 2,54, przezroczysty epoxy) **fizycznie nie wejdzie**
w pady SMD.

**Co kupić:** `BPW34S` (SMD) — Osram, ta sama krzemowa struktura, obudowa SMD DIL 4,5×4 mm.

**Konsekwencja:** nagłówek listy mówi „BPW34-V" — trzeba zmienić na `BPW34S`.
Cena podobna (~8–12 zł/szt.).

**Alternatywa (jeśli wolisz THT):** trzeba by przerobić footprint D1–D4 na THT —
to zmiana płytki, reroute czterech ścieżek. **Nie polecam** — SMD jest lepsze
(optyka bliżej, krótsze ścieżki, mniejszy pętla indukcyjna).

---

## 🟡 SPRZECZNOŚCI WEWNĘTRZNE LISTY (pozostałości po v4)

Lista ma **nagłówek v4** i **tabelę v4**, a na końcu doklejoną sekcję v5.
Efekt: plik mówi dwie sprzeczne rzeczy.

| Linia | Co mówi | Sprzeczne z |
|---|---|---|
| 24, 47 | `LD1117S33CTR` ×1 w tabeli TME | v5 linia 152: „USUŃ Z KOSZYKA" — **płytka nie ma LDO** (VDD3V3 z X1.1) |
| 121 | „NIE LM1117MP-3.3/NO → używaj LD1117S33CTR" | j.w. — LD1117 też jest zbędny |
| 119 | „NIE ESP32 DevKit / NodeMCU → na płytce jest WROOM-32 SMD" | v5: **płytka używa DevKit 38-pin** (X1) |
| 1 | nagłówek „LISTA FINALNA (v4)" | plik zawiera v5 |

**Skutek praktyczny:** jeśli wkleisz tabelę z góry pliku do Quick Buy,
**zamówisz LD1117 i zapłacisz za element, którego nie ma gdzie wlutować**
(oraz zabraknie Ci 3 pozycji z sekcji wyżej).

**Do naprawy:** przepisać listę jako czystą v6 — jedna tabela, bez historii.

---

## 🟡 DROBNE — niezgodność pola Value (nie wpływa na montaż)

```
Płytka:  U1, U2  Value = "LMC6482AIN"
Lista:   LMC6482AIMX/NOPB   (SOIC-8)
```

`LMC6482AIN` to **PDIP-8**, `LMC6482AIMX` to **SOIC-8**.
Footprint na płytce to `SOIC-8_3.9x4.9mm_P1.27mm` — czyli **SOIC jest poprawny**.
Błędne jest tylko pole tekstowe Value na płytce (kosmetyka, nie montaż).

**Lista jest tu poprawna** — kupuj `LMC6482AIMX/NOPB`.
AI od płytki powinno poprawić Value na `LMC6482AIMX` przy okazji następnej edycji.

---

## ✅ CO W LIŚCIE JEST POPRAWNE

Sprawdziłem ilości wobec płytki — zgadzają się:

| Pozycja | Lista | Płytka | |
|---|---|---|---|
| LMC6482AIMX/NOPB | 2 | U1, U2 | ✅ |
| 4k7 0805 | 8 | R1–R4, R11–R13, R_LID (8) | ✅ |
| 49R9 0603 | 4 | R5–R8 | ✅ |
| 220R 0805 | 5 | R_LED1/2/4, R_OK, R_BLOKADA | ✅ |
| 47k 0805 | 1 | R9 | ✅ |
| 1k 0805 | 1 | R10 | ✅ |
| 220p C0G 0603 | 4 | C1–C4 | ✅ |
| 100n 0603 | 10 (MOQ) | C5–C8 (4) | ✅ + 6 zapasu |
| 10u 0805 | 2 | C9 (1) | ✅ + 1 zapas |
| LED 3 mm zielona | 1 | X8 | ✅ |
| LED 3 mm czerwona | 1 | X9 | ✅ |
| ZL201-40G (goldpin) | 10 | X2, X3, X6, S1, S2, S4 = 12 pinów | ⚠️ 1 pasek 1×40 wystarczy, 10 szt. to nadmiar |
| ZL262-20SG (gniazdo) | 2 | X1 — **tylko jeśli chcesz wyjmować moduł** | ⚠️ patrz niżej |

### ZL262-20SG — czy w ogóle potrzebne?

Footprint `ESP32_DEVKIT_38P` ma **38 padów THT**. Trzy możliwości montażu:

| Wariant | Co wlutować | Moduł wyjmowalny? | Koszt |
|---|---|---|---|
| **A** | gniazdo ŻEŃSKIE 2×19 (ZL262-20SG ×2, obciąć po 1 pinie) | **tak** | ~4 zł |
| **B** | goldpin MĘSKI 2×19 (ZL201) → moduł na goldpin | tak, ale wysoko | ~2 zł |
| **C** | moduł wlutowany bezpośrednio w pady | **nie** | 0 zł |

**Rekomendacja: wariant A.** Gniazdo żeńskie = moduł wpinasz, wyjmujesz,
wymieniasz bez wylutowywania. Przy prototypie to duża wygoda (a ESP32 z AliExpress
może się okazać wadliwy — wtedy wymiana zajmuje 5 sekund, nie 30 minut odsysania).

**Uwaga:** `ZL262-20SG` ma 20 pinów — **trzeba obciąć po jednym pinie** z każdego
gniazda (20 → 19). Obcinak do nóżek, 10 sekund.

---

## 📋 PLAN DZIAŁANIA — w tej kolejności

### KROK 0 — pomiar suwmiarką (BLOKUJE WSZYSTKO)

Masz ESP32 z AliExpress. **Zanim cokolwiek zamówisz, zmierz:**

**Odległość między środkami skrajnych otworów w poprzek płytki** (między rzędami):

- **22,86 mm** (0,90") → footprint w płytce jest **dobry**, nic nie zmieniamy
- **25,4 mm** (1,00") → AI musi odsunąć rzędy o 1,27 mm, przesunąć U3, reroutować

Dlaczego to blokuje: od tego zależy, czy płytka w ogóle powstała poprawnie.
Jeśli zamówisz elementy i **potem** okaże się 25,4 mm — stracisz tylko czas
(elementy zostają te same), ale Gerbery trzeba przerobić.

**Dodatkowo zmierz:** długość rzędu (czy 19 pinów w rastrze 2,54 → 45,72 mm)
i szerokość całej płytki modułu (27,9 mm dla klonu, ~28 mm dla DevKitC V4).

### KROK 1 — decyzja: SS-5GL na płytce czy w obudowie

Masz **swobodę** — nic nie kupione, płytka jeszcze nie zamówiona.

- **A) goldpin 1×2** → mikroprzełącznik w obudowie na przewodach, **0 pracy**
- **B) SS-5GL na płytce** → ~1 sesja (przesunięcie S1/S2/S4 + reroute)

**Jeśli wybierasz B — zrób to PRZED zamówieniem płytki**, bo zmienia Gerbery.

### KROK 2 — decyzja: klucz LASER_EN

Zależy od tego, **jaki moduł lasera 980 nm kupisz**:

- **A) gotowy driver z wejściem TTL/EN (≤12 mA)** → GPIO19 wprost, **0 pracy**
- **B) goła dioda lub driver >20 mA** → 2N7002 + 100 Ω, ~30 min

**Kupując cokolwiek — kupuj driver z wejściem TTL.** To najprostsza droga.

### KROK 3 — dopiero teraz zamówienie

Po krokach 0–2 lista v6 będzie domknięta:
- v5 + **K1, D5, R14, S3** (braki)
- **BPW34S** zamiast BPW34-V
- **− LD1117** (zbędny)
- + ewentualnie **SS-5GL** i **2N7002** (zależnie od decyzji)

---

## DO DECYZJI — X7 (1050 nm)

Na płytce są trzy gniazda 5 mm: **X4 (880), X5 (940), X7 (1050)**.

Problem: **dioda LED 1050 nm w obudowie 5 mm nie istnieje** — to zakres, w którym
pracują fotodiody i lasery, nie diody elektroluminescencyjne.

Opcje:
- **X7 puste** — zostawiasz pady nieobsadzone (najprostsze)
- **X7 = zwykła LED** — sygnalizacja zamiast źródła IR (jeśli kanał 4 ma być tylko kontrolny)
- **X7 = laser 1050 nm** — ale to już nie w tej obudowie (X6 jest przeznaczone na laser 980)

**Do ustalenia z AI od płytki**, co miało być w kanale 4. W schemacie jest
„LED 4 (1050 nm)" na GPIO14 — czyli zaprojektowano diodę 5 mm, której nie ma
w naturze. To **błąd koncepcyjny schematu**, nie płytki.

---

## PODSUMOWANIE LICZBOWE

| Kategoria | Liczba |
|---|---|
| Pozycji w liście v5 | 16 (TME) + 4 (poza TME) |
| **Brakuje całkowicie** | **3** (D5, R14, S3) |
| **Zły typ montażu** | **1** (BPW34-V → BPW34S) |
| **Zbędne** | **1** (LD1117S33CTR) |
| Sprzeczności w pliku | 4 |
| Płytka: komponentów | 51 |
| Płytka: padów | 184 |
| Płytka: sieci | 37 |
