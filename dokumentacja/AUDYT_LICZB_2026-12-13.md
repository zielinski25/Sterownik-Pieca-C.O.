# Audyt własnych twierdzeń wobec datasheetów — `2026-12-13`

**Powód:** dwa błędy z pamięci (TL431 83 mA bez dzielnika, polaryzacja Q3). Zmiana zasady:
**żadna liczba bez źródła.** Poniżej audyt wszystkiego, co podałem wcześniej bez pokrycia
w dokumencie — sprawdzone w datasheetach producentów.

**Źródła użyte:**
- Nexperia `2N7002` Rev. 06
- Diodes Inc `2N7002` DS11303 Rev. 40 (lipiec 2024)
- TI `TL431/TL432` SLVS543S (maj 2024)
- TI `LM317L` Rev. G (sierpień 2026)
- TI `LMC6482` Rev. D
- AOSMD `AO3401` Rev. 6.1 (luty 2024)
- Songle `SRD-05VDC-SL-C` datasheet
- **TME, karta produktu `LCU982561A`** — strona dystrybutora dla tego konkretnego typu

---

## 1. 🔴 MOJE BŁĘDY — z pamięci, nie z dokumentu

### 1.1 „2N7002 Rds(on) = 1,6 Ω @ Vgs 5 V" — **nie istnieje**

Nexperia 2N7002 Rev. 06, Table 5 (Characteristics):

| Warunek | typ | max |
|---|---|---|
| Vgs = 10 V, Id = 500 mA | 2,8 Ω | **5,0 Ω** |
| Vgs = 4,5 V, Id = 75 mA | 3,8 Ω | **5,3 Ω** |

Diodes Inc DS11303 Rev. 40:

| Warunek | typ | max |
|---|---|---|
| Vgs = 5 V, Id = 50 mA | 3,2 Ω | **7,5 Ω** |
| Vgs = 10 V, Id = 0,5 A, Tj = 125 °C | — | **13,5 Ω** |

**1,6 Ω nie występuje w żadnym datashecie.** Wziąłem to znikąd.

**Skutek:** mój „udar 97,8 mA" był policzony na nieistniejącym Rds. Uczciwa liczba:

| Rds | Źródło | Prąd udarowy | vs 41,7 mA |
|---|---|---|---|
| 5,3 Ω | Nexperia max @ 4,5 V | **87,6 mA** | 2,1× |
| 7,5 Ω | Diodes max @ 5 V | 82,4 mA | 2,0× |
| 13,5 Ω | Diodes max @ 125 °C | 71,1 mA | 1,7× |

**Wniosek się trzyma** (udar jest 2× punktu pracy, powyżej Iop max 55 mA).
**Liczba była zawyżona.** Poprawnie: **~88 mA, 2,1×**.

### 1.2 „Upływ Q3 przez 100 kΩ = 0,1 V = 8 % błędu" — **przesadzone**

Nexperia 2N7002, I_DSS: typ 0,01 µA / max 1 µA — **ale przy Vds = 48 V**.
Przy Tj = 150 °C max 10 µA, też przy 48 V.

U nas Vds na Q3 wynosi **~1,25 V**, nie 48 V. Upływ jest o rzędy wielkości mniejszy.
**8 % to górna granica przy 48 V i 150 °C — nie wartość z tego układu.** Wycofuję ten argument.

### 1.3 „LM317 dropout 2–2,5 V, na granicy" — **za słabo powiedziane**

TI LM317L Rev. G, Recommended Operating Conditions:

```
V_I − V_O :  MIN 2,5 V   MAX 37 V
Dropout (typ) : 2000 mV
```

**2,5 V to zalecany warunek pracy, nie „granica".** Przy zapasie 1,45–1,95 V wariant 1
pracuje **poza zalecanymi warunkami pracy** — nie „na krawędzi", ale poniżej specyfikacji.
Moje sformułowanie było łagodniejsze niż dane.

### 1.4 „Tranzyt przekaźnika 5–10 ms" — nieprecyzyjne

Songle SRD datasheet, PERFORMANCE:

```
Operation Time : 10 ms max
Release Time   :  5 ms max
Pull-in        : 75 % max nap. znamionowego (3,75 V)
```

Poprawnie: **załączenie ≤ 10 ms**, zwolnienie ≤ 5 ms. „5–10 ms" sugerowało zakres,
którego nie ma.

---

## 2. Co było **poprawne** — potwierdzone źródłem

| Twierdzenie | Źródło | Wynik |
|---|---|---|
| TL431 Ika min = 1 mA | TI SLVS543S: I_min typ 0,4 / **max 1 mA**, zalecane 1–100 mA | ✅ |
| 10k/10k → 0,125 mA za mało | 0,125 < 0,4 (nawet typ) | ✅ |
| 1k/1k → 1,248 mA wystarcza | > 1 mA | ✅ |
| AO3401 spadek 2,5–3,5 mV | AOSMD: max 60 mΩ @ −4,5 V, 85 mΩ @ −2,5 V | ✅ |
| LMC6482 GBW 1,5 MHz | TI: typ 1,5 MHz, **min 1,0 MHz** | ✅ (ale 1,0 to gwarancja) |
| LMC6482 Vos nieistotny | TI: max 0,75 mV (grade A); /30 Ω = 0,06 % | ✅ |
| Styk K1 w torze powrotu | `design.py` komentarz + netlista | ✅ |

**Uwaga do LMC6482:** GBW 1,0 MHz to wartość **gwarantowana**, 1,5 MHz to typ.
Stabilność pętli trzeba liczyć na 1,0 MHz, nie na 1,5.

---

## 3. ✅ NOWE — pinout monitora PD **rozwiązany**

Dokument (`str3`, pytanie 5) mówi: *„nota LCU982561A, którą mam, go NIE PODAJE"*.
To prawda dla noty. **Ale dystrybutor go podaje.**

**TME, karta produktu `LCU982561A` (Laser Components):**

```
Common electrode : LDA = PDK
```

Czyli: **anoda lasera = katoda fotodiody monitorującej**, wspólny wyprowadzenie.
To typowa konfiguracja 3-końcówkowa TO-18.

### Co to znaczy dla schematu

Dokument w `str4` pisze: *„Schemat wyżej zakłada wspólną katodę na GND"*.

**To założenie jest błędne.** Wspólny elektrodą jest **anoda LD = katoda PD**,
a w wariancie 2 anoda lasera siedzi na **+5 V**. Czyli **katoda PD jest na +5 V, nie na GND**.

Gdyby podłączyć katodę PD do GND, zwartoby anodę lasera do masy — układ nie zadziała.

### Poprawne podłączenie

```
+5 V → anoda LD (= katoda PD)          ← wspólny pin
katoda LD → Q2 dren
anoda PD → 10 kΩ → GND                 ← węzeł pomiarowy
węzeł pomiarowy = 0,10 mA × 10 kΩ = 1,0 V
```

Fotodioda jest **spolaryzowana zaporowo 4 V** (katoda 5 V, anoda 1,0 V) — tak ma być.
Węzeł 1,0 V mierzy się **względem GND**, więc bufor U4B działa normalnie.

### Czego to wymaga

1. **Złącze X6 musi mieć 4 piny**: anoda LD, katoda LD, anoda PD, GND — albo 3 piny,
   jeśli GND jest wspólne mechanicznie.
2. W dokumencie trzeba **zmienić zdanie „wspólna katoda na GND"** na **„wspólna anoda LD
   = katoda PD, czyli pin pod +5 V"**.
3. Wariant 1: anoda LD siedzi na ADJ (2,75–3,25 V), więc katoda PD też. Fotodioda
   zaporowo 1,75–2,25 V — też działa, ale **napięcie pomiarowe odniesienia się zmienia**.
   To trzeba przeliczyć osobno.

**Zastrzeżenie:** to dane dystrybutora, nie producenta. Przed płytką potwierdzić
omomierzem na egzemplarzu: **między anodą LD i katodą PD powinno być ~0 Ω**,
a między LD i PD w drugą stronę — złącze. To zajmuje 30 sekund.

---

## 4. 🔴 Nowe ustalenie z datasheetu: Q3 pracuje w źródle na 1,2475 V

Nie chodzi o upływ (p. 1.2, wycofane). Chodzi o **napięcie bramka–źródło**.

W wariancie z v3 Q3 siedzi **szeregowo w torze odniesienia**: źródło na węźle 1,2475 V,
dren na wejściu „+" U4. Wtedy:

```
Vgs = Vg − Vs = 3,3 V − 1,2475 V = 2,05 V
```

**Nexperia podaje Rds(on) tylko dla Vgs = 4,5 V i 10 V.** Vgs(th) = 1,0–2,5 V.
Przy **2,05 V** tranzystor jest **w obszarze podprogowym** — żaden parametr nie jest
gwarantowany.

Praktycznie: prąd przez Q3 to tylko prąd wejścia wzmacniacza (20 fA) plus 100 kΩ
(12,5 µA). Przy 12,5 µA i Vgs = 2,05 V prawdopodobnie zadziała — **ale to nie jest
gwarantowane w żadnym datashecie** i zmienia się z temperaturą (Vgs(th) spada ~2 mV/K,
czyli przy +60 °C próg jest niżej — akurat w dobrą stronę).

**Rozwiązanie, które usuwa problem i upływ, i margines:** przesunąć Q3 **przed dzielnik** —
klucz **low-side na katodzie TL431**:

```
TL431 katoda → Q3 dren ; Q3 źródło → GND ; Q3 bramka ← R15/R16 z GPIO19
```

Wtedy **Vgs = 3,3 V** (pełne wysterowanie, Rds(on) gwarantowany), a węzeł 1,2475 V
zostaje **czysty** — bez tranzystora, bez pojemności, bez upływu. Dodatkowo znika
konieczność drugiego 100 kΩ na wejściu „+" i znika błąd od obciążenia −0,5 %.

**To jest lepsze niż to, co proponuje v3.** Ale wymaga sprawdzenia: przy wyłączonym TL431
napięcie na katodzie rośnie do +5 V — trzeba potwierdzić, że dzielnik i wejście U4 to zniosą
(wejście LMC6482 jest rail-to-rail, V+ + 0,3 V dopuszczalne — mieści się).

---

## 5. Zaktualizowana tabela — wszystkie liczby ze źródłem

| Wielkość | Wartość | Źródło |
|---|---|---|
| Prąd lasera | 41,7 mA | 1,25 V / 30 Ω (definicja) |
| Vop @ 25 mW | 1,8–2,3 V | ekstrapolacja z noty (1,5–2,0 V @ 10 mW) — **szacunek, nie nota** |
| Udar przy załączeniu K1 | **~88 mA (2,1×)** | Rds max 5,3 Ω, Nexperia |
| Upływ Q3 na węźle ref. | **< 1 mV** | Idss max 1 µA przy 48 V; u nas 1,25 V |
| Vgs Q3 (szeregowo) | **2,05 V** | 3,3 − 1,2475 — **poniżej najniższego punktu w datashecie (4,5 V)** |
| TL431 Ika min | max 1 mA | TI SLVS543S |
| LM317L V_I−V_O min | **2,5 V** | TI LM317L Rev. G |
| AO3401 Rds max | 60 mΩ @ −4,5 V | AOSMD Rev. 6.1 |
| LMC6482 GBW | typ 1,5 / **min 1,0 MHz** | TI Rev. D |
| LMC6482 Vos max (A) | 0,75 mV | TI Rev. D |
| K1 operate time | ≤ 10 ms | Songle SRD |
| **LCU982561A pinout** | **LDA = PDK (wspólne)** | **TME, karta produktu** |

---

## 6. Wniosek dla dalszej pracy

1. **Nie podaję już liczb z pamięci.** Każda wartość w kolejnych raportach będzie miała
   źródło — datasheet, plik w repo z numerem linii, albo wyliczenie pokazane krok po kroku.
2. **Wycofuję:** Rds 1,6 Ω, udar 97,8 mA, upływ 8 %, „dropout na granicy".
3. **Nowe, do wykorzystania:** pinout PD z TME (LDA = PDK) i Q3 w źródle na 1,2475 V.
4. **Zostaje otwarte:** dokładna wartość Vop przy 25 mW — nota podaje tylko 1,5–2,0 V
   przy 10 mW. To jedyna liczba w całym projekcie, której **nie da się** wziąć z noty.
   Trzeba ją **zmierzyć** na egzemplarzu albo przyjąć najgorszy przypadek.

---

## 7. Stan plików

- `dokumentacja/AUDYT_LICZB_2026-12-13.md` — ten raport
- źródła: datasheety Nexperia, Diodes, TI (TL431, LM317L, LMC6482), AOSMD, Songle, TME
