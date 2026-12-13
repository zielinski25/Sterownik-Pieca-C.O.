# SPECYFIKACJA KOSZYKA TME — KROK C (KOREKTA BŁĘDU ARYTMETYCZNEGO)

**Status:** GOTOWY DO REALIZACJI (po zatwierdzeniu Kroku B — płytka optyki wer. 6).  
**Temat:** Krok C — korekta koszyka TME przed zamówieniem.  
**Źródło:** `dokumentacja/ZMIANY_W_ZAKUPACH.md`, `dokumentacja/LISTA_TME_do_wklejenia.txt`, `dokumentacja/PLAN_BUDOWY.md`.

---

## 1. Błąd do poprawienia

**Zła pozycja (w PLAN_BUDOWY.md, rozdział BOM):**

> „4 × 10 Ω równolegle = 36 Ω”

To jest **błąd arytmetyczny**:

| Połączenie | Wynik | Czy 36 Ω? |
|---|---|---|
| 4 × 10 Ω **równolegle** | **2,5 Ω** | ❌ NIE |
| 4 × 10 Ω **szeregowo** | **40 Ω** | ❌ NIE |

**Skutek przy 5 V:**
- Przy 2,5 Ω (błędne równoległe): prąd = 5 V / 2,5 Ω = **2 A** — moc na rezystorach 10 W, spalenie diody i rezystorów.
- Przy 40 Ω (szeregowo): prąd = 5 V / 40 Ω = 85 mA — akceptowalne, ale to nie 36 Ω.

**Właściwa część:**
> **1 × rezystor 36 Ω / 1 W (PR01-36R)**

Przy 5 V: prąd = 5 V / 36 Ω = **94 mA**, moc = 0,32 W — bezpieczne dla rezystora 1 W i diody.

---

## 2. Poprawka w koszyku TME

| Pozycja | Stan przed | Stan po | Uwaga |
|---|---|---|---|
| Rezystor napędu Ch1/Ch2 | „4 × 10 Ω równolegle = 36 Ω” | **1 × PR01-36R (36 Ω / 1 W)** | PR01-36R już jest na liście TME (poz. 8) |
| Ilość PR01-36R | — | **1 szt.** | już poprawnie na liście |
| Cena orientacyjna | — | ~0,60 zł brutto | TME, grudzień 2026 |

**Koszyk TME (32 pozycji, z LISTA_TME_do_wklejenia.txt) — bez zmian, z wyjątkiem potwierdzenia PR01-36R x1.**

Pełna lista symboli do wklejenia w TME:

```
BPW34, LMC6482IN/NOPB, TSHF5410, TSAL6400, LCU982561A
LM317BT, DS18B20, PR01-36R, PR02-15R, PR02-22R
4,7k 1%, 1k 1%, 100R 1%, 10k 1%, 270R 1%
36R 1%, 220p C0G, 100n, 10u, 100u 25V
BC337-40, IRLZ44N, BC547B, BAT85S, BAT42
AO3401A, 1N4007, L7805ACV, SS-5GL, RLB0912
ICM-308-1-GT, ADS1115
```

**Uwagi do zamówienia:**
- Pierwsze 10 i ostatnie 2 pozycje to prawdziwe symbole TME.
- Reszta to opisy wartości — trzeba wybrać konkretny wariant (obudowa, tolerancja, moc) na stronie TME.
- TME nie obsługuje importu listy tekstowej — wklejać po jednym lub w polu „szukaj wielu”.
- LCU982561A podawane NETTO (33,46 zł) — po VAT więcej.
- Ceny drobnicy to szacunki, nie odczyt z TME (strony TME niedostępne z piaskownicy — HTTP 000).

---

## 3. Czego NIE zamawiać (z LISTA_TME_do_wklejenia.txt)

| Pozycja | Dlaczego nie |
|---|---|
| Rezystory 10 MΩ / 20 MΩ | Rf to 4,7 kΩ; 10 MΩ zatyka TIA |
| Soczewka + oprawka | Ray tracing 400 000 promieni: 0,86× — pogarsza |
| Drugi laser 980 nm | 25 mW żyje >10 000 h; pomiar trwa sekundy |
| Miernik mocy optycznej | Fotodioda monitorująca w laserze daje 1 V przy 25 mW |
| Peltier / wentylator | Przyrost w obudowie 3,6 K; straty 1,65 W |
| Lepszy wzmacniacz / ADC 24-bit | Zapas 24–283×; nie jest wąskim gardłem |
| PR02-27R | MOQ 1000 szt. w TME; zamiennik: 2 × PR02-15R (30 Ω szeregowo) |
| Drugi BPW34 | Przewidzieć pad i miejsce (darmo), kupić gdy kalibracja nie wyjdzie |
| Zworka Rf 3,9 kΩ | Decyzja: jeden wspólny Rf 4,7 kΩ + auto-gain PGA |

---

## 4. Poprawka w PLAN_BUDOWY.md

W sekcji BOM (rozdział „Błąd arytmetyczny do poprawienia w koszyku”):

**Przed:**
> Pozycja „4 × 10 Ω równolegle = 36 Ω” była **błędna**: 4 × 10 Ω równolegle to 2,5 Ω (prąd 1,44 A zamiast 100 mA — spalona dioda), a szeregowo 40 Ω. Właściwa część: **1 × rezystor 36 Ω / 1 W** (PR01-36R). Sprawdzić koszyk.

**Po (zgodne z faktem):**
> Pozycja „4 × 10 Ω równolegle = 36 Ω” była **błędna**: 4 × 10 Ω równolegle to **2,5 Ω** (prąd **2 A** przy 5 V — spalenie diody i rezystorów), a szeregowo **40 Ω** (85 mA). Właściwa część: **1 × rezystor 36 Ω / 1 W (PR01-36R)** — prąd 94 mA, moc 0,32 W, bezpieczne. PR01-36R jest już na liście TME (poz. 8). Sprawdzić koszyk przed zamówieniem.

---

## 5. Decyzja końcowa Kroku C

| # | Decyzja | Wartość |
|---|---|---|
| 1 | Rezystor napędu Ch1/Ch2 | 1 × PR01-36R (36 Ω / 1 W), nie „4 × 10 Ω równolegle” |
| 2 | Koszyk TME | 32 pozycje z LISTA_TME_do_wklejenia.txt, bez zmian poza potwierdzeniem PR01-36R x1 |
| 3 | Oferta TME | Nie złożona (koszyk usunięty 8.12.2026) — składać od zera według listy |

**Krok C wykonany — korekta koszyka TME gotowa. Czekam na zatwierdzenie przed przejściem do Kroku D (zamówienie płytek).**
