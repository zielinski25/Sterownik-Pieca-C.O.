# LISTA ZAKUPOWA — DO ZŁOŻENIA OD ZERA

**Stan: 8.12.2026. Koszyk w TME usunięty, oferta NIE złożona.**
Wcześniejsza proforma 36140757 (179,42 zł) jest **nieaktualna** — nie ma
czego porównywać, trzeba zamówić od początku według tej listy.

Ceny: TME brutto, za sztukę, stan z grudnia 2026. Kwoty orientacyjne.

---

## 1. Co trzeba kupić w TME (zamówienie główne)

### 1a. Półprzewodniki

| Symbol TME | Element | Szt. | Cena | Uwaga |
|---|---|---|---|---|
| **BPW34** | fotodioda PIN, 430–1100 nm | **1** | 4,43 | jeden detektor wspólny — NIE dwa |
| **LMC6482IN/NOPB** | wzmacniacz 2× CMOS DIP-8 | **1** | 23,42 | jeden TIA, nie cztery |
| **TSHF5410** | LED IR 890 nm | 1 | ~2,20 | Ch1 |
| **TSAL6400** | LED IR 940 nm | 2 | 2,12 | Ch2 + zapas |
| **LCU982561A** | laser 975 nm, 25 mW, TO-18 | **1** | 33,46 netto | **KLASA 3B** |
| **LM317BT** | stabilizator prądowy, TO-220 | 1 | ~1,50 | źródło prądowe lasera |
| **ADS1115** (moduł) | ADC 16 bit, I²C | 1 | ~20 | albo msalamon 19,99 |
| **DS18B20 hermetyczny** | termometr 1-Wire | **1** | 8–12 | **nowe w wer. 8b** |

### 1b. Rezystory

| Symbol TME | Wartość | Szt. | Do czego |
|---|---|---|---|
| **PR01-36R** | 36 Ω / 1 W | **1** | napęd Ch1/Ch2 → 94 mA. **NIE 10 Ω — spali diodę** |
| **PR02-15R** | 15 Ω / 2 W | **2** | szeregowo = 30 Ω, nastawa lasera |
| **PR02-22R** | 22 Ω / 2 W | 2 | równolegle = 11 Ω, napęd Ch4 |
| R 4,7 kΩ 1 % | 0,25 W | **2** | Rf TIA + podciągający 1-Wire |
| R 1 kΩ, 100 Ω, 10 kΩ | 0,25 W | po 2 | dzielniki, zworki Rf |
| R 270 Ω, 36 Ω | 0,25 W | po 2 | bazy kluczy |

### 1c. Kondensatory i pozostałe

| Element | Wartość | Szt. | Uwaga |
|---|---|---|---|
| **Cf 220 pF C0G** | kompensacja TIA | 2 | **C0G/NP0 obowiązkowo**, nie X7R |
| 100 nF | odsprzęganie | 8 | |
| 10 µF, 100 µF/25 V | filtrowanie | 4 + 2 | |
| **BC337-40** | NPN klucz LED | 4 | Ch1/Ch2 |
| **IRLZ44N** | MOSFET klucz Ch4 | 1 | |
| **BC547B** | NPN pomocniczy | 2 | |
| **BAT85S** | Schottky 30 V | 2 | klamra na wyjściu TIA |
| **BAT42** | Schottky 30 V | 2 | zabezpieczenie lasera |
| **AO3401A** | P-MOSFET, ochrona polaryzacji | 1 | |
| **1N4007** | 1000 V / 1 A | 2 | |
| **L7805ACV** | 5 V / 1 A | 1 | |
| **SS-5GL** | mikroprzełącznik dźwigniowy | 1 | interlock klapki |
| **RLB0912** | koralik ferrytowy | 2 | tłumienie dzwonienia |
| **ICM-308-1-GT** | podstawka DIP-8 | 2 | |

---

## 2. Czego NIE kupować (i dlaczego)

| Kuszące | Dlaczego nie |
|---|---|
| **Rezystory 10 MΩ / 20 MΩ** | Rf to **4,7 kΩ**. 10 MΩ = zatkanie TIA. Usunięte z BOM |
| **Soczewka + oprawka** | ray tracing 400 000 promieni: 0,86×, czyli **pogarsza** |
| **Drugi laser 980 nm** | 25 mW żyje >10 000 h, pomiar trwa sekundy |
| **Miernik mocy optycznej** | fotodioda monitorująca w laserze daje 1,0 V przy 25 mW |
| **Chłodzenie Peltiera / wentylator** | przyrost w obudowie 3,6 K, straty 1,65 W |
| **Lepszy wzmacniacz / ADC 24-bit** | zapas 2404×, nie jest wąskim gardłem |
| **PR02-27R** | MOQ 1000 szt. w TME. Zamiennik: 2 × 15 Ω |
| **Drugi BPW34** | przewidzieć **pad i miejsce** (darmo), kupić gdy kalibracja nie wyjdzie |

---

## 3. Poza TME

| Co | Ile | Koszt | Gdzie | Kiedy |
|---|---|---|---|---|
| **Waga 0,1 g** (jubilerska, ≥200 g) | 1 | ~60 zł | Allegro | **etap 2 — warunek poprawności** |
| **Folia PTFE 0,1–0,25 mm** | arkusz | 5–10 zł | sklep techniczny | etap 2 |
| Miarka / suwmiarka, docisk, słoiki | — | ~40 zł | masz / market | etap 2 |
| **Waga 0,01 g** | 1 | ~120 zł | Allegro | etap 3, nie teraz |
| Zawiasy, uszczelka EPDM, magnesy, śruby, farba | kpl | 50–85 zł | Allegro / Castorama | etap 5 |
| LED 1000–1010 nm (opcjonalnie) | 2 | ~4 zł | TME | gdy kompensacja DS18B20 nie wystarczy |

**Uwaga o folii PTFE:** w BOM jest PTFE 1 mm i 4 mm — to **za grube** na
dyfuzor transmisyjny (przepuszcza 9 %). Potrzebna osobna cienka folia.
Tego nie ma w TME.

---

## 4. Dwie rzeczy, w których łatwo się pomylić

### 4a. Rezystor napędu Ch1/Ch2

W starych dokumentach figuruje **PR01-10R (10 Ω)**. Przy 5 V:

| R | Prąd | Moc | Wniosek |
|---|---|---|---|
| **10 Ω** | **340 mA** | **1,16 W** | dioda 3,4× ponad limit, rezystor 1 W **spali się** |
| **36 Ω** | 94 mA | 0,32 W | **tak ma być** |
| 40 Ω (4 × 10 Ω szeregowo) | 85 mA | 0,29 W | akceptowalne |

### 4b. Rezystor Rf

**Jeden, wspólny, 4,7 kΩ** — dla wszystkich czterech kanałów. Nie cztery,
nie 10 MΩ. Pomyłka o trzy rzędy wielkości była już w tym projekcie raz.

---

## 5. Koszt

| Grupa | Kwota |
|---|---|
| TME, zamówienie główne | **~180 zł** brutto |
| Poza TME — etap 2 (waga 0,1 g, PTFE, drobne) | **~122 zł** |
| Etap 3 — waga 0,01 g | ~120 zł |
| Etap 5 — obudowa, montaż | 50–85 zł |

---

## 6. Co jest rozstrzygnięte, a co nie

1. **Ch3 na 80 % zakresu (411 mV z 512 mV) — ROZSTRZYGNIĘTE: nie kombinować.**
   Zworka Rf 3,9 kΩ dałaby 341 mV (67 %) za 0,10 zł, ale **nie zamawiamy jej**.
   Decyzja: jeden wspólny Rf 4,7 kΩ + automatyczne przełączanie zakresu PGA
   w firmware. Uzasadnienie w `DECYZJE_Rf_i_SENS.md`. Przy 10 % wilgotności
   411 mV rośnie do 451 mV, a z laserem ×1,20 do 542 mV = **106 % zakresu** —
   i właśnie dlatego auto-gain jest potrzebny, a nie mniejszy Rf.
2. **Ch4: 13,7 µA, SNR 24** (nie 44 — poprawione 8.12.2026; 44 było liczone
   z zawyżoną czułością widmową). To **najsłabszy kanał w torze** i nie
   nadaje się na wzorzec mocy lasera. Wciąż działa jako kanał pomiarowy,
   ale bez zapasu — przy słabszej diodzie trzeba będzie `GAIN_SIXTEEN`.
3. Wszystkie liczby powyżej pochodzą z **modelu**, nie z pomiaru.
