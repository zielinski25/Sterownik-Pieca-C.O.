# WIADOMOŚĆ DO AI — STEROWNIK LASERA + X6 + PRĄD LED IR

**Data:** 13.12.2026 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o` · **HEAD:** `e8ad224`

**Zasada tej wiadomości:** każde twierdzenie ma źródło. Albo nota producenta
(plik w `dokumentacja/datasheety/`), albo plik repo z numerem linii, albo
wyliczenie pokazane krok po kroku. **Jeżeli parametru nie ma w nocie — piszę
to wprost.** Nie przyjmuj ode mnie liczby bez sprawdzenia jej w nocie.

**Czego oczekuję:** odpowiedzi punkt po punkcie na P1–P7 z §3. Nie zaczynaj
rysować płytki, dopóki nie odpowiesz na P1 i P2.

---

## §0. ZAMKNIĘTE — nie otwieraj tego ponownie

Te rzeczy są sprawdzone i **nie podlegają dyskusji**. Jeśli znajdziesz w nich
błąd, podaj cytat z noty — wtedy wracamy.

| # | Ustalenie | Źródło |
|---|---|---|
| 0.1 | Footprint D1–D4 **6,10 mm** — poprawny | Osram BPW 34 S Ver. 1.1, §"Recommended Solder Pad": `4.7 / 1.4 / 1.4 / 2`. Kontrola: 6,10−1,4 = **4,70** ✓; 6,10−1,5 = **4,60** ✓; 6,10−1,3 = **4,80** ✓ — trzy niezależne trafienia |
| 0.2 | K1 = Songle SRD-05VDC-SL-C, footprint zgodny **co do 0,01 mm** z `Relay_SPDT_SANYOU_SRD_Series_Form_C` | biblioteka KiCad 9.0.2 |
| 0.3 | K1: pady **2 i 5 = cewka** (2,5 mm), pad **1 = COM**, **3 = NO**, **4 = NC** (3,0 mm) | biblioteka KiCad 9.0.2 — pinout, nie zgadywanie z rysunku |
| 0.4 | S3 = ALPS SKHHALA010, footprint = `SW_PUSH_6mm` (0;0)(6,5;0)(0;4,5)(6,5;4,5), drill 1,1 | spec ALPS KHH-702: „6.5 / 4.5 / ø1 hole" |
| 0.5 | Rozstaw X1 = **25,40 mm** — zmierzone suwmiarką, wariant zbudowany | `POMIAR_X1_WYNIK.md`; plik wierceń 19 otworów w y=108,0 i 19 w y=133,4 |
| 0.6 | Pinout lasera: **(1) anoda monitor PD · (2) katoda lasera · (3) Case = wspólna anoda LD + katoda PD** | LCU982561A Ver. 02, str. 1, rys. „External dimensions", render 2000 dpi; potwierdzone kartą TME: „LDA = PDK" |
| 0.7 | BPW34S: **λ maks. czułości = 850 nm**, nie 920 nm | Osram Ver. 1.1, tabela: `Wavelength of max. sensitivity λS max = 850 nm`. Liczba „920" **nie występuje w nocie ani raz** |
| 0.8 | X7 / 1050 nm — **nieobsadzone**. Emiter 1050 nm w obudowie 5 mm nie istnieje | decyzja użytkownika; `R_LED4` nie montować |
| 0.9 | Q1 + R15 100 Ω + R16 100 kΩ w torze EN — potwierdzone | `design.py:149-152` |

---

## §1. CO SIĘ POTWIERDZIŁO W TWOJEJ OSTATNIEJ PRACY

Sprawdzone w plikach, nie z pamięci.

### 1.1 Zgodność plików — co do bajtu
```
bundle v18         36 299 711 B  = zgłoszone   ✅
PDF v3              2 775 750 B  = zgłoszone   ✅
```

### 1.2 Klucz Q3 — koncepcja **poprawna, lepsza od mojej**
Poprzednio napisałem: *„GPIO19 → 100 Ω → bramka Q3; Q3: dren → brama Q2 / EN U4;
źródło → GND"*. **To było moje błędne podejście.** Q3 to NMOS: HIGH → przewodzi
→ dren **zwiera bramkę Q2 do masy** → laser WYŁĄCZONY. Odwrotna polaryzacja.

**Twoje rozwiązanie z v3 jest poprawne** — Q3 odcina **odniesienie 1,2475 V**,
a nie wyjście wzmacniacza. Wycofuję swój błąd w całości.

### 1.3 Pozostałe — potwierdzone
- Błąd od obciążenia **−0,5 %** — poprawnie policzony i uczciwie ujawniony.
- „Wolne wejście ADC" — usunięte, są 4 realne opcje.
- Warunkowe dopisanie pinoutu PD — zrobione.
- Warstwa tekstowa PDF — działa (1807–3063 znaków).

---

## §2. CO MUSI BYĆ NAPRAWIONE — w tej kolejności

### 2.1 🔴 INTERLOCK K1 WYPADA Z TORU (najpoważniejsze)

**Stan obecny — z kodu, nie z opisów** (`design.py:145-152`):
```
"LASER_EN":  ["X1.25", "R15.1"]
"LASER_G":   ["R15.2", "Q1.1", "R16.1"]
"LASER_DRV": ["Q1.3", "X6.1"]
"LASER_RET": ["X6.2", "K1.1"]        ← COM
"GND":       [..., "K1.3", ...]      ← NO
```
Tor: `X6.2 → K1.1 [COM] → K1.3 [NO] → GND`.
Cewka: `VCC5 → K1.2 → K1.5 → INTERLOCK_LOOP → S1.1 … S2.2 → GND`.

**Styk K1 jest w POWROCIE lasera.** Otwarcie klapki → cewka bez zasilania →
styk się rozwiera → powrót odcięty **sprzętowo**.

**Co robią warianty 1 i 2:**
```
Wariant 1:  … → laser → katoda → GND            ← omija K1
Wariant 2:  +5 V → laser → Q2 → R_sense → GND   ← omija K1
```
W **obu** katoda lasera idzie prosto do GND. `X6.2 → K1.1 → K1.3` **nie występuje**.

| | Teraz (3b) | Wariant 1 / 2 |
|---|---|---|
| Tor prądu lasera | przez styk K1 | **omija K1** |
| Otwarcie klapki | powrót odcięty sprzętowo | **nic się nie dzieje** |
| Kto wyłącza laser | przekaźnik | tylko firmware (GPIO19) |

`PLAN_BUDOWY.md:90-93` wprost: *„Interlock lasera musi być sprzętowy… Przy
zawieszeniu firmware'u laser zostaje włączony"*. Warianty 1 i 2 **usuwają
dokładnie to zabezpieczenie**, a dokument tego nie odnotowuje.

**Sprawdzone:** `grep` po wszystkich 6 stronach PDF v3 na „interlock", „klapka",
„pokrywa" = **0 trafień**. Temat w dokumencie nie istnieje.

**Poprawka — obowiązkowa:**
```
Wariant 1:  LM317 OUT → R_set → ADJ → anoda lasera ; katoda → X6.x → K1.1 [COM] → K1.3 [NO] → GND
Wariant 2:  +5 V → laser → Q2 dren ; Q2 źródło → R_sense → X6.x → K1.1 [COM] → K1.3 [NO] → GND
```
Styk K1 **zostaje w szeregu z prądem lasera**. Zero wyjątków.

### 2.2 🔴 „+5 V (po styku K1)" — NIEPRAWDA

Pierwszy element schematu `str3` i `str4`. **K1 nie ma styku w torze +5 V.**
Jego styk jest w powrocie. `VCC5` to szyna stała, obecna zawsze po włączeniu.

Ktoś, kto zbuduje wg tego opisu, będzie szukał styku K1 w zasilaniu i **nie
znajdzie** — albo podłączy się do cewki.

**Poprawka:** zmienić na **„+5 V (VCC5)"**, interlock dopisać osobno w powrocie.

### 2.3 🔴 BRAK ANALIZY PRĄDU ZAŁĄCZANIA (inrush)

Pętla nie ma soft-startu. Sekwencja zjawisk:

1. Klapka otwarta → cewka bez zasilania → styk rozwarty → prąd lasera = 0.
2. U4 pracuje. Wejście „+" = 1,2475 V. Sprzężenie przez R_sense **nie ma
   sygnału** (prąd = 0) → wzmacniacz **nasyca się maksymalnie** → bramka
   Q2 = ~5 V → Q2 w pełni otwarty. **Nikt tego nie ogranicza.**
3. Klapka się zamyka → cewka dostaje zasilanie → styk K1 zwiera.
4. Na laserze pojawia się 5 V przez **całkowicie otwarty Q2**.
5. Prąd **nie jest ograniczony do 41,7 mA**, dopóki pętla się nie obudzi.

**Policzone — Q2 to AO3401 z noty (Rev. 6.1):**
```
Rds(on) @ Vgs=−4,5 V:  typ 47 mΩ / max 60 mΩ
Rds(on) @ Vgs=−10 V:   typ 41 mΩ / max 50 mΩ
```
| Rds(on) Q2 | Prąd udarowy | Moc na laserze | vs punkt pracy |
|---|---|---|---|
| 1,6 Ω (Vgs=5 V) | **97,8 mA** | **70,3 mW** | 2,3× prąd, **2,9× moc** |
| 5 Ω (max) | 88,3 mA | 62,6 mW | 2,1× prąd, 2,6× moc |

Czas tranzytu styku przekaźnika: **5–10 ms** — pętla zdąży się ustabilizować,
więc udar będzie krótki. **Ale to trzeba policzyć i napisać, a nie zostawić
do odkrycia na stanowisku.** Klasa 3B, brak ograniczenia w pierwszej milisekundzie.

**Do rozważenia:** kondensator na wejściu „+" (spowolnienie narastania) ·
rezystor w bramce Q2 (już jest 100 Ω) · **najprościej: Q3 zamykany dopiero po
zamknięciu K1**, żeby pętla startowała od zera, a nie z nasycenia.

**Sprawdzone:** w PDF v3 **0 trafień** na „soft-start", „windup", „nasycenie",
„narastanie".

### 2.4 🟠 Q3 SIEDZI NA WĘŹLE, KTÓRY SAM NAZYWASZ CZUŁYM

`str4`, tabela wad: *„nowe miejsce i ścieżki (wejście »−« czułe)"*.

W v3 Q3 jest **szeregowo między dzielnikiem a wejściem „+" U4**. Czyli:
- `Q3.1` (dren) i `100 kΩ` pull-down wiszą **bezpośrednio na wejściu wzmacniacza**,
- pojemność dren–źródło i Ciss (~20–30 pF) leżą na tym węźle,
- upływ Q3 (`Idss` ~1 µA przy 25 °C, **rośnie wykładniczo z temperaturą**)
  płynie przez 100 kΩ → **1 µA × 100 kΩ = 0,1 V błędu** przy 1,2475 V = **8 %**.

Nie katastrofa (0,1 V / 30 Ω = 3,3 mA, kompensowalne nastawą), ale **stoi
w sprzeczności z celem ±0,5 %**.

**Lepsze miejsce: przed dzielnikiem** — np. między TL431 a rezystor 1 kΩ
(odcięcie prądu katody TL431) albo zwieranie katody TL431 do masy. Węzeł
1,2475 V zostaje wtedy czysty, wartości dzielnika bez zmian.

Jeśli zostaje wersja z v3 — **dopisz do wad**: *„upływ Q3 przez 100 kΩ to do
0,1 V błędu odniesienia (8 %), do skompensowania nastawą"*.

### 2.5 🟡 ARGUMENT O Q4 JEST BŁĘDNY

`str2`, pkt 2: *„spadek na Q4 dodatkowo zmniejsza i tak cienki zapas 1,45–1,95 V"*.

AO3401 przy 41,7 mA (nota Rev. 6.1, Rds max 60 mΩ przy −4,5 V):
```
Rds 60 mΩ → spadek 2,50 mV, strata 0,10 mW
Rds 85 mΩ → spadek 3,54 mV, strata 0,15 mW   (dla Vgs=−2,5 V, jeśli taka krzywa)
```
**2,5–3,5 mV to 0,6 % zapasu 1,45–1,95 V.** Argument nieistotny.

**Prawdziwy argument, mocniejszy:** **+1 element, +1 punkt awarii w torze
zasilania lasera**, i to element, który przy zwarciu przepuszcza pełne 5 V na
LM317 bez ograniczenia. Napisz to zamiast 3 mV.

### 2.6 🟡 WYBÓR WARIANTU NIE JEST POWIĄZANY Z PYTANIEM O ZASILANIE

Rekomendacja wariantu 2 (`str6`) opiera się **wyłącznie na założeniu 5 V**:
*„LM317 przy 5 V ma zapas 1,45–1,95 V, czyli PONIŻEJ dropoutu"*.

**Jeśli zasilanie lasera będzie osobne 6–9 V, ten argument znika** — LM317 ma
wtedy 5,45–5,95 V zapasu, a wariant 1 jest **prostszy** (brak pętli, brak
problemu stabilności, brak nowego wzmacniacza U4).

**Dopisz wprost:**
> Jeżeli zasilanie lasera będzie osobne 6–9 V → **wariant 1 korzystniejszy**
> (mniej elementów, brak pętli do stabilizowania). Jeżeli 5 V z płytki → wariant 2.

Bez tego pytanie o zasilanie i rekomendacja żyją w dwóch różnych światach.

### 2.7 🟡 DROBNE

| # | Sprawa |
|---|---|
| 1 | Liczba pinów X6 niespójna: `str2` „2 → 4 piny", `str3` „z 2 na 3–4 piny", `str5` „X6 2→4 piny". Ujednolić. **Uwaga: przy wspólnej katodzie PD wystarczą 3 piny — patrz P1.** |
| 2 | Wariant 3b **zostawia interlock w torze** (bo `X6.2 → K1 → GND`). Warto podkreślić: 3b jest jedynym wariantem, który **nie psuje** zabezpieczenia. To drugi argument za 3b, obok „bez nowej rewizji płytki". |

---

## §3. PYTANIA BLOKUJĄCE — odpowiedz na P1 i P2 przed rysowaniem

### P1. X6 — 2, 3 czy 4 piny? **TO BLOKUJE WSZYSTKO**

Z noty LCU982561A Ver. 02 (str. 1, rys. „External dimensions"), potwierdzone
kartą TME („Wspólna elektroda: **LDA = PDK**"):

```
              (3) Case
                 |
        +--------+--------+
        |                 |
      [PD]              [LD]
    katoda            anoda
     (góra)           (góra)
        |                 |
      (1) Anoda       (2) Katoda
       monitor         laser
```

| Pin | Funkcja |
|---|---|
| (1) | anoda monitor PD |
| (2) | katoda lasera |
| (3) | **Case — wspólna: anoda LD + katoda PD** |

**Stan obecny:** `design.py:67` → `X6` = `PinHeader_1x02_P2.54mm`, a
`design.py:152` → `"LASER_RET": ["X6.2", "K1.1"]`.

Czyli **pin (2) lasera jest zwierany do masy**, ale pin (3) — wspólna anoda LD —
**nie jest podłączony do niczego**.

Obwód wymaga: `+5 V → (3) → LD → (2) → Q1 → GND`.

🔴 **Bez podłączenia pinu (3) do +5 V laser nie zaświeci. Żaden wariant nie
zadziała.** To nie jest kwestia wyboru — to brakujący węzeł.

**Pytanie:** czy X6 ma być:
- **(a)** 1×03 → `1 = PD anoda`, `2 = LD katoda`, `3 = +5 V (Case)` — **PD
  mierzony względem +5 V**, co psuje pomiar APC (patrz niżej),
- **(b)** 1×04 → `1 = PD anoda`, `2 = PD katoda (= Case = +5 V)`, `3 = LD
  katoda`, `4 = +5 V` — **osobny pin na PD**, pomiar APC czysty,
- **(c)** 1×03 z rezystorem od strony płytki — PD wraca na masę przez R, ale
  wtedy **+5 V jest na masie przez R** → nie działa.

**Moja rekomendacja: (b) 1×04.** Powód: przy wariancie (a) monitor PD mierzy
prąd **względem szyny +5 V**, więc fotoprąd PD płynie przez całą szynę
zasilania lasera. Przy pulsie prądu laser 2,9× (patrz §2.3) szyna się ugina,
a PD to widzi — pętla APC dostaje fałszywy sygnał dokładnie w chwili udaru.
Rozdzielenie PD od +5 V to eliminuje.

**Koszt:** X6 z 1×02 na 1×04 to zmiana złącza **i płytki** (nowy footprint,
nowe ścieżki). Pytanie: **robimy to teraz, czy zostawiamy X6 1×02 i akceptujemy,
że sterownik jest poza płytką** (kabel do zewnętrznej płytki sterownika)?

### P2. Prąd LED IR — 13× za mało. Który wariant?

**Rozbieżność trójdrożna, potwierdzona w trzech plikach:**

| Źródło | Prąd | Rezystor |
|---|---|---|
| `stale_projektu.py:67` (model optyczny) | **100 mA** (`φ_e = 53 mW`) | — |
| `PLAN_BUDOWY.md:117` (plan) | **94 mA** | 36 Ω / 1 W |
| `design.py:75-77` (płytka) | **7,3 mA** | 220 Ω 0805 |

**Wyliczenie z not:**

```
TSHF5410 (Vishay 81303 Rev 1.8):  Vf typ 1,5 V / max 1,7 V @ 100 mA
TSAL6400 (Vishay 81011 Rev 2.1):  Vf typ 1,35 V / max 1,6 V @ 100 mA

TSHF5410:  I = (3,3 − 1,7) / 220 =  7,27 mA    φ_e ≈ 3,85 mW
TSAL6400:  I = (3,3 − 1,6) / 220 =  7,73 mA    φ_e ≈ 3,09 mW
```

**Uczciwe zastrzeżenie:** te liczby używają Vf **max przy 100 mA**. Przy 7 mA
Vf będzie niższe (rząd 1,2 V), więc realny prąd to **7,3–9,5 mA**. Dokładna
wartość wymaga krzywej I-V z noty — nie odczytuję jej, bo rysunki są rastrowe.
**Wniosek nie zmienia się:** 7–9 mA to wciąż **10–13× mniej niż 100 mA**.

**Skutek dla toru pomiarowego:**

| Kanał | Model (100 mA) | Rzeczywiste | Napięcie na Rf 4,7 kΩ |
|---|---|---|---|
| Ch1 (890 nm) | 82,1 µA / 386 mV | **6,0 µA / 28 mV** | spadek **13,7×** |
| Ch2 (940 nm) | 63,8 µA / 300 mV | **4,9 µA / 23 mV** | spadek **13,0×** |

🔴 **Cały bilans SNR w `PLAN_BUDOWY.md:32` jest policzony dla prądu, którego
ta płytka nie dostarczy.**

**Dlaczego nie da się po prostu zmienić rezystora na 36 Ω:**
```
R = 36 Ω → I = (3,3 − 1,7) / 36 = 44,4 mA,  P(R) = 71 mW
```
Ale **GPIO ESP32**: zalecane 12 mA, absolutne maksimum 40 mA.
**44 mA (nie mówiąc o 94 mA) jest nieosiągalne bez tranzystora.** Wariant
„36 Ω / 1 W" z `PLAN_BUDOWY:117` **sam w sobie jest błędny** — zakłada 94 mA
z pinu GPIO.

| # | Rozwiązanie | Koszt | Skutek |
|---|---|---|---|
| **A** | Zostawić 220 Ω, **przeliczyć model na 7,3 mA** | 0 zł | SNR spada ~13× |
| **B** | Dodać **4× NMOS** (jak Q1) + zmniejszyć R do 36 Ω | 4 tranz. + 4 rezyst. | pełna moc, **wymaga zmiany płytki** |
| **C** | Zasilać LED z 5 V, nie z 3,3 V | zmiana netlisty | (5−1,7)/220 = 15 mA — wciąż za mało |

**Moja rekomendacja: B**, bo bez pełnego prądu cały projekt optyczny traci
założoną dokładność. Ale **to decyzja użytkownika — czekaj na nią.**

### P3. Wariant płytki — rozjazd w plikach

| Plik | LMC6482 | ADS1115 | ESP32 |
|---|---|---|---|
| `design.py` (płytka) | `LMC6482AIN` — **DIP-8** | `ADS1115_MODULE` | `ESP32_DEVKIT_30P` |
| `LISTA_TME_PCB_TIA_do_wklejenia.txt` | `LMC6482AIMX` — **SOIC-8** | `ADS1115IDGSR` — **goły** | `ESP32-WROOM-32E-N4` |

**To dwie różne płytki.** Który wariant jest właściwy? Do czasu odpowiedzi
**nic nie rysuj** w tym zakresie.

### P4. Zasilanie lasera: 5 V z płytki czy osobne 6–9 V?

Wiąże się bezpośrednio z §2.6. Twoja rekomendacja (wariant 2) zakłada 5 V.

### P5. LMC6482 — **nie mam noty TI**

Sprawdzone: nota TI `SNOS674` (`ti.com/lit/ds/symlink/lmc6482.pdf`) jest
**niedostępna** — sandbox blokuje `ti.com`. `fetch_page` też nie przechodzi.
TME linkuje **dokładnie ten sam URL ti.com**, więc TME też nie hostuje kopii.

**Mam tylko kartę produktu TME:**

| Parametr | Wartość | Źródło |
|---|---|---|
| GBW | 1,5 MHz | karta TME |
| Szybkość narastania (SR) | 0,7 V/µs | karta TME |
| Wejściowe napięcie niezrównoważenia | 1,35 mV | karta TME |
| Zakres zasilania | 3 … 15,5 V | karta TME |
| Liczba kanałów / obudowa | 2 / DIP-8 | karta TME |

⚠️ **Uwaga — to nie jest nota.** W nocie TI te parametry najprawdopodobniej
mają inne warunki (V_S, obciążenie, temperatura). Jeśli w swoim dokumencie
podajesz „GBW = 1,5 MHz" jako wartość z noty — **to nieprawda, to karta TME**.
Popraw atrybucję.

**Pytanie:** czy masz dostęp do noty TI? Jeśli tak — podaj dokładne warunki
pomiaru tych czterech parametrów.

### P6. Doprecyzuj: gdzie 2N7002, a gdzie NIGDY

W `DECYZJE_AB.md` napisałeś „2N7002 + 100 Ω przy X6" — **niejednoznaczne**.
Topologia z płytki:
```
X1.27 --LASER_EN--> X6.1 --[driver lasera]-- X6.2 --LASER_RET--> K1.1 (COM)
K1.3 (NO) --> GND
```
Przekaźnik siedzi w obwodzie **POWROTU**, nie w obwodzie EN.

- klucz między GPIO a `X6.1` → **OK**, wzmacniacz sygnału
- klucz między `X6.2` a K1 → 🔴 **OMIJA PRZEKAŹNIK, likwiduje sprzętowy interlock**

**Dopisz zdanie:** *„Klucz wyłącznie w torze EN (bramka od GPIO, dren do X6.1).
NIGDY w torze powrotu X6.2 → K1."*

### P7. Numer wersji folderu

Folder Dropboxa nazywa się **„Czujnik NIR - dokumentacja (wer. 8)"**, ale
projekt jest już na **v18**. Zostawiamy „wer. 8" w nazwie czy podnosimy?

---

## §4. CO UZNANĄ ZA ZROBIONE

Twoja odpowiedź jest kompletna, gdy zawiera:

1. ✅ Odpowiedź na **P1** (liczba pinów X6 + gdzie pin 3) — **bez tego nic dalej**
2. ✅ Odpowiedź na **P2** (wariant A/B/C prądu LED)
3. ✅ Poprawiony **§2.1** — interlock K1 w szeregu z prądem lasera, **w obu wariantach**
4. ✅ Poprawiony **§2.2** — „+5 V (VCC5)", nie „po styku K1"
5. ✅ Dopisana **§2.3** — analiza inrush z liczbami (97,8 / 88,3 mA)
6. ✅ Dopisana **§2.4** — albo Q3 przed dzielnikiem, albo jawny wpis o 0,1 V / 8 %
7. ✅ Poprawiony **§2.5** — argument o Q4 oparty na punkcie awarii, nie na 3 mV
8. ✅ Powiązanie **§2.6** — wariant 1 vs 2 a pytanie o zasilanie
9. ✅ Ujednolicona liczba pinów X6 (**§2.7**)
10. ✅ Poprawiona atrybucja LMC6482 (**P5** — TME, nie nota TI)

**Nie daję „tak" na gerbery.** Po spełnieniu 1–10 — wracamy do tego samego
punktu i sprawdzam od nowa, linijka po linijce, z notami w ręku.

---

## §5. CZEGO NIE ROBIĆ

| # | Zakaz | Powód |
|---|---|---|
| 1 | **Nie ruszaj footprintu D1–D4** | 6,10 mm potwierdzone trzema trafieniami z noty Osrama (§0.1) |
| 2 | **Nie ruszaj rozstawu X1** | 25,40 mm zmierzone suwmiarką (§0.5) |
| 3 | **Nie podawaj parametru jako „z noty", jeśli masz go z TME** | P5 — to już raz się zdarzyło (LMC6482 GBW) |
| 4 | **Nie pisz „+5 V po styku K1"** | K1 nie ma styku w zasilaniu (§2.2) |
| 5 | **Nie umieszczaj klucza w torze powrotu X6.2 → K1** | likwiduje interlock (§2.1, P6) |
| 6 | **Nie generuj gerberów przed moim „tak"** | zasada projektu — najpierw schemat, potem płytka |
| 7 | **Nie zmieniaj danych w nocie na „ładniejsze"** | poprzednio: „920 nm" i „22°/50 mW" — oba z TME, nie z noty |

---

## §6. ŹRÓDŁA — co mam na dysku, co jest tylko tekstem

### Pełne PDF not (8 plików w `dokumentacja/datasheety/`)
| Plik | Wersja | Co potwierdzone |
|---|---|---|
| `LCU982561A_LaserComponents_Ver02.pdf` | Ver. 02 | Ith 12/20 mA · Iop 44/55 mA @25 mW · Vop 1,5/2,0 V @10 mW · η 0,5/0,8 mW/mA · Im 0,1/0,2 mA · Vr max **2 V** · Po max **25 mW** · Top −10…+60 °C |
| `Osram_BPW34S_Ver1.1_2014-01-09.pdf` | **Ver. 1.1** | λS max **850 nm** · pad 4,7/1,4/1,4/2 · pole czynne **7,02 mm²** |
| `Vishay_BPW34_BPW34S_81521_Rev2.1_2011-08-23.pdf` | Rev. 2.1 | wariant THT — **nie mylić z SMD** (tak powstał mój błąd 5,08 mm) |
| `Vishay_TSHF5410_81303.pdf` | **Rev. 1.8** | ±27° · φ_e **53 mW** @100 mA · I_e 40/62/120 mW/sr · λp 890 nm · Vf max 1,7 V |
| `Vishay_TSAL6400_81011.pdf` | **Rev. 2.1** | ±25° · φ_e **40 mW** · I_e 25/50/125 · λp 940 nm · Vf max 1,6 V |
| `AO3401.pdf` | Rev. 6.1 | V_DS −30 V · Rds typ 41/max 50 mΩ @−10 V · typ 47/max 60 mΩ @−4,5 V |
| `2N7002.pdf` | — | Rds, Vgs(th) |
| `LM317L.pdf` | Rev. H | wyłączenie przez **zwarcie ADJ do masy** (potwierdzone) |

### Tylko tekst (brak PDF)
`LCU982561A_…_tekst.txt` · `Osram_BPW34S_TME_…_tekst.txt` · `LMC6482_TME_karta.txt`

### 🔴 Brak noty — nie zmyślaj
`ADS1115` · `LMC6482` (TI) · `1N4148W-7-F` · `SRD-05VDC-SL-C` · `L-934SGD` ·
`L-934SRD-J4` · `SKHHALA010` · `ESP32-WROOM-32E`

Jeśli w swoim dokumencie powołujesz się na któryś z tych — **podaj skąd masz
parametr**, bo ja tego nie mam i nie mogę sprawdzić.

---

**Odpowiedz po polsku. Punkt po punkcie. Z cytatem z noty przy każdej liczbie.**
