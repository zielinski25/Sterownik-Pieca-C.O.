# ETAP 1 — URUCHOMIENIE NA STOLE, KROK PO KROKU

Dokument roboczy do trzymania przy płytce. Każdy krok ma **co zrobić**,
**co powinieneś zobaczyć** i **co zrobić, jeśli jest inaczej**.

Czas: 1–2 dni spokojnej pracy. Koszt poza zamówieniem: 0 zł.
Warunek wejścia: zamówienie z `LISTA_TME_do_wklejenia.txt` dotarło.

> **Bezpieczeństwo — przeczytaj raz, zapamiętaj.**
> Laser LCU982561A to **klasa 3B**. 25 mW w wiązce skupionej uszkadza
> wzrok **bez bólu** — nie ma odruchu obronnego, bo siatkówka nie ma
> czucia. **Okulary na oczy zanim podasz zasilanie.** Nigdy nie patrz
> w wiązkę ani w jej odbicie od metalu. Klapka z interlockiem ma być
> zamknięta przy każdym pomiarze — firmware sam odmówi pomiaru po 'r' i 'm',
> jeśli klapka jest otwarta.

---

## 1. Co musisz mieć na stole

| Element | Skąd | Do czego |
|---|---|---|
| Płytka / protoboard | — | montaż TIA |
| BPW34 | TME | detektor |
| LMC6482IN | TME | wzmacniacz TIA |
| Rf 4,7 kΩ 1 % | TME | sprężenie zwrotne |
| Cf 220 pF **C0G** | TME | kompensacja (nie X7R!) |
| ADS1115 | TME/Allegro | przetwornik |
| ESP32 | masz | mikrokontroler |
| Zasilacz 5 V | masz | zasilanie |
| **Kawałek PTFE 4 mm** | masz | wzorzec bieli |
| **Multimetr** | masz | pomiary napięć |
| **Pilot od telewizora** | masz | test czy fotodioda w ogóle widzi |

**NIE wkładaj jeszcze lasera.** Krok 5 to sprawdzenie toru bez źródła
światła — najpierw elektronika, potem optyka.

---

## 2. Kolejność montażu (i dlaczego właśnie taka)

### Krok 1 — sam wzmacniacz, bez diody

Zmontuj TIA: LMC6482, Rf 4,7 kΩ, Cf 220 pF. **Wejście zostaw wolne**
(nie podłączaj jeszcze BPW34).

**Dlaczego tak:** jeśli coś jest źle w samym wzmacniaczu (złe zasilanie,
odwrócona polaryzacja), dowiesz się tego teraz, a nie po wlutowaniu
delikatnej fotodiody.

**Sprawdź multimetrem:**
- Zasilanie: **5,0 V ±0,25 V** na pinie 8 względem pinu 4.
- Napięcie na wyjściu (pin 1) względem masy: **0 mV ±5 mV**.

**Co jeśli nie:**
| Objaw | Przyczyna |
|---|---|
| 0 V na zasilaniu | zwarcie / zły biegun |
| wyjście przyklejone do 5 V lub 0 V | Rf nie podłączony albo zwarcie wejścia |
| wyjście „pływa" | wejście niepodłączone (to normalne przy wolnym wejściu — idź dalej) |

### Krok 2 — dodaj fotodiodę BPW34

Wlutuj BPW34. **Katoda do wejścia odwracającego, anoda do masy**
(tryb fotowoltaiczny, 0 V polaryzacji — tak jak w modelu).

**Sprawdź:** wyjście nadal **~0 mV**. To jest **offset** wzmacniacza.
Model zakłada ±4,5 mV. Jeśli masz więcej niż **±10 mV**, zapisz to —
będzie potrzebne przy interpretacji wyników.

### Krok 3 — podłącz ADS1115 i ESP32

| ADS1115 | ESP32 |
|---|---|
| VDD | 3,3 V |
| GND | GND |
| SCL | GPIO 22 |
| SDA | GPIO 21 |
| ADDR | GND (adres 0x48) |
| A0 | wyjście TIA |

Wgraj `firmware_nir_wer4.ino`. **Sprawdź, jaki profil jest aktywny** —
na etapie 1 ma być `PROFILE_PL_ETAP1` (2 kanały: 880 i 940 nm).

Otwórz monitor portu szeregowego: **115200 baud**.

**Powinieneś zobaczyć:**
```
=== NIT Analizator Zboz — PL ETAP 1 (TME: 880 + 940 nm) ===
Komendy: 'r' = wzorzec PTFE | 'm' = pomiar ziarna | 'g' = konfiguracja | 'd' = test ciemny
CSV_HDR;T_C;mV_880nm;mV_940nm;mV_-;mV_-;A0;A1;A2;A3;dA_H2O;MC_pct
```

**Jeśli zamiast tego:**
```
BLAD: Nie wykryto ADS1115 pod adresem 0x48!
```
→ sprawdź SDA/SCL (częsta pomyłka: zamienione), zasilanie ADS1115
i czy ADDR jest na GND.

### Krok 4 — wpisz `d` (test ciemny) i **sprawdź pilotem**

To najważniejszy krok całego etapu i najłatwiejszy do pominięcia.

Wpisz **`d`**. Powinieneś zobaczyć:
```
DIAG: AIN0=0.0000 V | AIN1(V_bias)=0.0000 V | (AIN0-AIN1)=0.00 mV | klapka=OTWARTA
```

**Teraz weź pilot od telewizora, wyceluj w BPW34 i naciśnij przycisk.**

Wartość `AIN0` **musi drgnąć**. Pilot to dioda IR 940 nm — dokładnie
w paśmie Ch2. To dowód, że fotodioda żyje i że tor wzmacnia.

| Co widzisz | Co to znaczy |
|---|---|
| AIN0 drga przy pilocie | **tor działa** — idź dalej |
| AIN0 stoi w miejscu | fotodioda odwrotnie / zimny lut / Rf niepodłączony |
| AIN0 = 5 V na stałe | fotodioda odwrócona (anoda/katoda zamienione) |

**Dlaczego pilot, a nie laser:** laser jest niebezpieczny i wymaga
zamkniętej klapki. Pilot sprawdza to samo (czy dioda widzi IR) przy
zerowym ryzyku. Ten test kosztuje 5 sekund i oszczędza godziny szukania.

### Krok 5 — teraz dopiero laser

**Załóż okulary. Zamknij klapkę. Dopiero teraz podłącz laser.**

Sprawdź prąd lasera multimetrem: **ma być 41,7 mA ±2 mA**.
Rezystor nastawy: **2 × PR02-15R szeregowo = 30 Ω**.

Wpisz **`g`**. Powinieneś zobaczyć:
```
--- KONFIGURACJA SPRZETOWA ---
  Rf (TIA)        = 4700 Ohm (jeden, wspolny - dokument 03, rozdz. 9.4)
  Fotoprady typowe i napiecia:
    880nm        82 uA ->   386 mV
    940nm        64 uA ->   300 mV
  PGA             = +-0,512 V (dobierany automatycznie)
  Ilosc kanalow   = 2
  Klapka          = ZAMKNIETA
```

**Sprawdź, że Rf = 4700.** Jeśli pokazuje 10000000 albo inną wartość —
firmware nie zgadza się z płytką. To najczęstsza pomyłka w tym projekcie
(była już raz: firmware „myślał", że ma 10 MΩ).

### Krok 6 — pomiar wzorca PTFE (`r`)

Klapka zamknięta. Połóż **krążek PTFE 4 mm** na oknie. Wpisz **`r`**.

**Powinieneś zobaczyć** (profil ETAP1 = kanały 880 i 940 nm):
```
--- POMIAR WZORCA PTFE ---
  880nm: 540.xxxx mV
  940nm: 420.xxxx mV
```

**Skąd te liczby.** Model: ziarno 890 nm daje 386 mV, a PTFE odbija ok. 1,4×
więcej niż ziarno, czyli ~540 mV. Dla 940 nm: 300 mV × 1,4 ≈ 420 mV.
(Uwaga na częstą pomyłkę: 576 mV to **Ch3 — laser 975 nm**, nie profil
ETAP1. Nie porównuj tych dwóch liczb.)

**Jak to ocenić.** Model mówi, że PTFE odbija **63,9 %** (płytka 4 mm,
model K-M — nie jest to pomiar, patrz `PROWENIENCJA_LICZB.md` §2d).
Stosunek PTFE/ziarno w modelu to około 1,4.

Wartości **bezwzględne** zależą od realnej mocy diod (±20 %) i od tego,
jak dobrze dokręciłeś optykę. **Nie panikuj, jeśli wyjdzie 500 albo 650 mV.**
Panikuj, jeśli wyjdzie **poniżej 100 mV** (ledwo widzi) albo **firmware
zgłasza PRZESTEROWANIE** (za jasno — wtedy sprawdź Rf).

**Zapisz te dwie liczby.** To pierwszy realny pomiar w całym projekcie.

### Krok 7 — pomiar ziarna (`m`) i sprawdzenie A

Wsyp ziarno do kubka (bez strząsania, po krawędź). Zamknij klapkę. Wpisz **`m`**.

**Powinieneś zobaczyć:**
```
--- POMIAR ZIARNA (T = BRAK DS18B20!) ---
    UWAGA: bez temperatury blad wynosi do +-0,9 % wilgotnosci
  880nm:  386.xxxx mV | R = 0.70163 | A = 0.15389
  940nm:  300.xxxx mV | R = 0.60534 | A = 0.21807
  WILGOTNOSC = brak kalibracji (wspolczynniki zerowe)
```

**Uwaga — te A są CELOWO inne niż w modelu.** Model daje A = 0,0696 dla
890 nm i 0,1334 dla 940 nm. Powyższe 0,154 i 0,218 to **przykład liczbowy**
pokazujący format wydruku, a nie przewidywana wartość. **Twoje A wyjdzie
inne** — i właśnie o to chodzi (patrz ostatni akapit tego kroku).

**Kryterium przejścia dalej (z `PLAN_BUDOWY.md`):**
> **A stabilne co do ±0,002 przy 5 kolejnych pomiarach tej samej próbki.**

Wpisz `m` pięć razy i zapisz A dla każdego kanału. Policz rozrzut
(max − min). Jeśli **> 0,002** — nie idź dalej, tylko szukaj przyczyny:

| Rozrzut duży, kiedy | Prawdopodobna przyczyna |
|---|---|
| przy każdym pomiarze inny | niestabilne zasilanie / zimny lut |
| zmienia się po dotknięciu kubka | ziarno się przesypuje — docisk |
| rośnie z czasem | nagrzewanie diod (normalne — zapisz czas) |
| skacze skokowo | przesterowanie PGA — sprawdź `g` |

**Uwaga o modelu:** A w modelu dla 890 nm to **0,0696**, dla 940 nm
**0,1334**, dla 975 nm **0,1946**. Jeśli zmierzysz A **10× większe**,
to nie znaczy, że masz złe ziarno — znaczy, że **model ma za mało
rozpraszania** i to jest właśnie ta informacja, po którą tu przyszedłeś.
**Zapisz, nie poprawiaj modelu pod pomiar.**

---

## 3. Co zapisać (to jest wynik etapu 1)

Wypełnij i wklej do `WYNIKI_ETAP1.md`:

| Pomiar | Wartość | Model | Różnica |
|---|---|---|---|
| Offset bez światła | ______ mV | 0 ±4,5 mV | ______ |
| PTFE 880 nm | ______ mV | 540 mV | ______ % |
| PTFE 940 nm | ______ mV | 420 mV | ______ % |
| A ziarno 880 nm | ______ | 0,0696* | ______ % |
| A ziarno 940 nm | ______ | 0,1334 | ______ % |
| Rozrzut A (5 pomiarów) | ______ | < 0,002 | OK / NIE |
| Prąd lasera | ______ mA | 41,7 mA | ______ % |

\* model liczy dla 890 nm, a profil ETAP1 ma diodę 880 nm — różnica
czułości BPW34 między 880 i 890 nm to ok. 2 %, mniej niż rozrzut mocy diod.
Model dla 880 nm da się policzyć, ale nie warto: niepewność diody jest większa.

**Różnica w A to najcenniejsza liczba w całym projekcie.** Jeśli wyjdzie
np. +40 %, to znaczy, że współczynnik rozpraszania S = 2,0 1/cm jest
za mały — i **wtedy etap 2 (waga) ma sens**. Jeśli wyjdzie +5 %, model
jest lepszy niż myśleliśmy i można iść szybciej.

---

## 4. Czego etap 1 NIE rozstrzyga

- **Nie mierzy wilgotności.** Współczynniki kalibracji są zerowe.
  „WILGOTNOŚĆ = brak kalibracji" to poprawna odpowiedź, nie błąd.
- **Nie sprawdza Ch3 ani Ch4.** Profil ETAP1 ma 2 kanały (880 + 940).
- **Nie zamyka założenia S = 2,0 1/cm.** Do tego potrzebne są próbki
  o znanej wilgotności (etap 3).
- **Nie sprawdza powtarzalności nasypywania.** To etap 2 (waga).

---

## 5. Jeśli coś nie działa — kolejność diagnozy

Zawsze w tej kolejności, bo każdy krok wyklucza połowę możliwości:

1. **Zasilanie** — 5,0 V i 3,3 V, multimetrem, nie „na oko".
2. **`d` bez światła** — offset ~0 mV?
3. **Pilot w fotodiodę** — AIN0 drga?
4. **`g`** — Rf = 4700?
5. **`r` na PTFE** — sygnał > 100 mV?
6. **`m` na ziarnie** — A w rozsądnym zakresie?

Jeśli utkniesz na którymś kroku — **zapisz, na którym**, i tyle.
To jest informacja diagnostyczna, nie porażka.

---

## 6. Ryzyko, o którym trzeba wiedzieć

**Pomiar może wyjść zupełnie inny niż model i to jest oczekiwane.**
Model nigdy nie był porównany z rzeczywistością (patrz
`STAN_PRZEKAZANIA.md` §4). Pierwszy pomiar to nie „sprawdzenie, czy
model miał rację" — to **pierwsze dane wejściowe** do projektu.
Dlatego w kroku 7 jest napisane „zapisz, nie poprawiaj".
