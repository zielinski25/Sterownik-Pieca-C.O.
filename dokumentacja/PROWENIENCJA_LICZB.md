# PROWENIENCJA LICZB - na czym ten projekt naprawde stoi

Data: 8.12.2026. Cel: odpowiedziec na pytanie "czy to jest z not, czy z symulacji".
Odpowiedz krotka: **w wiekszosci z symulacji.** Ponizej dokladnie, co skad.

Legenda:
- **A** = liczba przepisana wprost z noty producenta (sprawdzone 8.12.2026)
- **B** = z literatury naukowej (nie nasz pomiar, ale cudzy)
- **C** = nasze zalozenie / przyjeta wartosc (NIE zmierzone)
- **D** = wynik naszej symulacji (wynika z A+B+C)
- **E** = BLAD ZNALEZIONY w trakcie tego przegladu


## 1. NOTY, KTORE FAKTYCZNIE PRZECZYTALEM

| Nota | Pobrana | Co z niej wzielismy | Zgodne? |
|---|---|---|---|
| Vishay BPW34, dok. 81521, Rev. 2.1 | tak, pelna | pole 7,5 mm2, kat +-65 st., 430-1100 nm, 70 pF @ 0 V, I_ra 50 uA, NEP, **S(lambda)** | pole i osie TAK; **S(lambda) NIE - patrz E1** |
| Vishay TSAL6400, dok. 81011 | tak, pelna | 40 mW @ 100 mA, kat +-25 st., 940 nm, dlambda 30 nm | TAK (typ. 40 mW) |
| Vishay TSHF5410, dok. 81303, Rev. 1.4 | tak, pelna | 50 mW @ 100 mA, kat +-22 st., 890 nm, dlambda 40 nm | TAK (typ. 50 mW) |
| TI ADS1115, SBAS444 Rev. E | tak | 16 bit, PGA +-0,256 ... +-6,144 V, 860 SPS | TAK |
| TI LMC6482, Rev. G | tak | I_B 20 fA typ., CMRR 82 dB, 3-15,5 V, C_in 3 pF | TAK |
| Laser Components LCU982561A | **NIE UDALO SIE** | 25 mW, Iop 44 mA, kat 13/35 st., dryf 0,33 nm/K | **NIESPRAWDZONE** |

**UWAGA: folder "01 - NOTY PDF producentow" na Drive jest PUSTY.**
Zero plikow PDF. Wszystko, co wiemy o ukladach, pochodzi z tego, co
zapamietalem czytajac noty w poprzednich turach - a nie z plikow,
ktore mozna otworzyc i sprawdzic. To jest realne ryzyko: jesli moje
odczytanie noty bylo bledne, nie ma jak tego sprawdzic bez ponownego
pobrania. **Do uzupelnienia.**


## 2. BLAD ZNALEZIONY: CZULOSC WIDMOWA BPW34 PRZY 1050 nm (E1)

Tabela SREL w `symulacja_czujnik.py` (linia 52) podawala moja wartosc,
nie z noty. Nota BPW34 Fig. 7 podaje wprost:

| lambda | moja tabela | NOTA Fig. 7 | blad |
|---|---|---|---|
| 890 nm | 0,996 | 0,984 | +1 % |
| 940 nm | 0,952 | 0,884 | +8 % |
| 975 nm | 0,800 | 0,695 | +15 % |
| **1050 nm** | **0,422** | **0,140** | **+201 % (3x za wysoko)** |

Zakotwiczenie bezwzgledne jest poprawne: nota podaje I_ra = 50 uA przy
1 mW/cm2 i 950 nm, pole 7,5 mm2 -> R(950) = 0,667 A/W. Moja stala
R_MAX = 0,65 A/W przy 900 nm daje R(950) = 0,619 A/W, czyli 7 % za malo.
Blad jest w KSZTALCIE krzywej, nie w poziomie.

**Skutek - fotoprady po podstawieniu noty:**

| kanal | dzis (I_uA / U_mV) | z noty | zmiana |
|---|---|---|---|
| Ch1 890 | 50,9 / 239 | **60,0 / 282** | +18 % |
| Ch2 940 | 42,1 / 198 | **46,6 / 219** | +11 % |
| Ch3 975 | 49,9 / 235 | **53,4 / 251** | +7 % |
| Ch4 1050 | 25,4 / 120 | **10,0 / 47** | **-60 %** |

Wszystko nadal miesci sie w zakresie: Ch1 po korekcie 282 mV = 55 %
zakresu 512 mV. Nawet z gorszym oknem (T = 0,85 zamiast 0,92) jest
261 mV = 51 %, zapas 2,0x. **Elektronika przezyje, liczby w PDF-ach
sa do poprawy.**

Najgrozniejszy jest Ch4: spada z 119 mV na 47 mV, a jego SNR z 81 na 32.
Ch4 mial byc kanalem referencyjnym przy dryfie mocy lasera - przy 47 mV
i 9 % zakresu wymaga ostrzejszego PGA (GAIN_SIXTEEN zamiast auto).

**NIE POPRAWILEM TEGO** - czekam na decyzje, bo zmiana rusza
fotoprady we wszystkich szesciu PDF-ach.


## 3. CO JEST Z NOT, A CO NIE - PO KOLEI

### 3.1 Detektor BPW34
- pole czule 7,5 mm2 (A) - uzywam 7,02 mm2 jako 2,65 x 2,65 mm (A,
  z rysunku) -> **2 sposoby na to samo pole; 7 % roznicy, do ujednolicenia**
- kat +-65 st. (A) - uzyty
- C = 70 pF @ 0 V (A) - uzyte w warunku stabilnosci (Cf,min = 40 pF)
- **S(lambda) - BLAD, patrz E1**
- NEP 4e-14 W/sqrt(Hz) (A) - nie uzyty w obliczeniach fotopradu,
  ale szum i tak zdominowany przez Rf, nie przez NEP

### 3.2 Diody nadawcze
- TSHF5410 50 mW, TSAL6400 40 mW (A) - **zgodne z notami**
- **Ch4 (LED 3 W, 55 mW) - NIE Z NOTY.** To LED 3535 z Allegro bez
  noty producenta; 55 mW policzone z mocy elektrycznej i zalozonej
  sprawnosci. To klasa C, nie A.

### 3.3 Laser LCU982561A
- 25 mW, Iop 44 mA, kat 13/35 st. - **z pamieci noty, nie sprawdzone
  w tej turze** (pobranie nie powiodlo sie). Klasa A-, do weryfikacji.
- Monitor PD 0,10 mA @ 25 mW - z pamieci.

### 3.4 Elektronika
- ADS1115: 16 bit, PGA +-0,256...+-6,144 V (A)
- LMC6482: I_B 20 fA (A) -> **uzylem 20 nV/sqrt(Hz) jako szum
  napieciowy**. Nota podaje to w wykresie, nie w tabeli; wartosc
  nie sprawdzona wprost w tej turze.
- Rf = 4700 Ohm, PGA = +-0,512 V - **nasza decyzja (C)**

### 3.5 Optyka - tu jest najwiekszy problem
| stala | wartosc | klasa | uwaga |
|---|---|---|---|
| R(16 %) przy 975 nm | 0,639 | **C** | **NIE ZMIERZONE. Patrz sekcja 4.** |
| RHO_ZIARNA | 1,35 g/cm3 | C | wyprowadzone ze skladu ziarna, nie zmierzone |
| T okna (2 x szklo) | 0,92 | **C** | **PRZYJETE, nie z noty szkla** |
| T folii PTFE 0,25 mm | 28,3 % | D | model K-M plyty rozpraszajacej, nie pomiar |
| alpha_w (woda) | 0,0595 / 0,220 / 0,4723 / 0,155 | B | widmo wody z literatury |
| alpha_dry | 0,030 1/cm | **C** | **PRZYJETE** |
| S (rozpraszanie) | 2,0 /cm | **C** | **DOBRANE tak, zeby wyszlo R = 0,639** |
| A ziarna | 6 mm2 | C | przyjete |
| pole czule detektora | 7,02 vs 7,5 mm2 | A | dwie wartosci, 7 % roznicy |

### 3.6 Wyniki (czysta symulacja)
Sprawnosc zbioru eta, fotoprady, napiecia, czulosc %/pkt, budzet szumu,
bledy losowania - **wszystko klasa D**. To sa wyniki modelu, nie pomiary.


## 4. NAJWAZNIEJSZE: CALY MODEL WISI NA JEDNEJ ZALOZONEJ LICZBIE

W `symulacja_czujnik.py` rozdz. B1 jest zapisane wprost:

    S = 2,0 /cm przyjete tak, aby:
      (a) R(975 nm, 12 % m.c.) = 0,678  [typowa refleksja ziarna w pasmie wody]

Czyli **S nie jest zmierzone - S jest dobrane tak, zeby wyszlo R = 0,678**.
R jest wejsciem (zalozeniem "typowa refleksja"), S jest wyjsciem.
Potem z tego S liczy sie cala reszta: R na wszystkich kanalach,
sprawnosci, fotoprady, czulosc.

To znaczy: **nie mamy ani jednego pomiaru odbicia pszenicy.**
Mamy jedno zalozenie (R ~ 0,68 przy 12 % m.c.), wziete z literatury
jako "typowe", i na nim stoi caly lancuch.

**Ale nie jest to katastrofa, i warto wiedziec dlaczego:**
czulosc w %/pkt m.c. to pochodna logarytmiczna. Sprawdzilem numerycznie -
przesuniecie R o +10 % zmienia fotoprad o +10 %, a czulosc o mniej niz
0,5 %. Wiec **wymiarowanie elektroniki (Rf, PGA) jest odporne** na to,
czy pszenica odbija 0,55 czy 0,80 - zapas 2x to pokrywa.
**Odporna nie jest kalibracja bezwzgledna.** Bez pomiaru R na realnej
probce nie ma czego porownac - i to jest jedyna rzecz, ktorej zaden
model nie zastapi.

Praktycznie: pierwszy pomiar na zywo trzeba zrobic nie po to, zeby
"sprawdzic czujnik", ale zeby **zmierzyc R(16 %)** i wpisac te liczbe
do modelu zamiast 0,639.


## 5. WNIOSKI

1. **Fotodiody i przetwornik - solidne.** Cztery noty sprawdzone wprost,
   wartosci zgodne. Jeden blad (S(lambda)) znaleziony i opisany wyzej.
2. **Laser - niesprawdzony w tej turze.** Pobranie noty nie powiodlo sie.
3. **Optyka - w calosci na zalozeniach.** R, T okna, alpha_dry, S sa
   przyjete. Zaden z tych czterech nie jest pomiarem.
4. **Folder not na Drive jest pusty.** Nie ma jak sprawdzic noty bez
   ponownego pobrania. To trzeba naprawic.
5. **Jedna liczba (R przy 16 % m.c.) decyduje o fotopradach**, ale nie
   o czulosci. Elektronika jest bezpieczna, kalibracja - nie.

## 6. DO DECYZJI

- [ ] poprawic S(lambda) BPW34 na dane z noty (E1) i przegenerowac 6 PDF-ow?
- [ ] ujednolicic pole detektora: 7,02 czy 7,5 mm2?
- [ ] sciagnac i wgrac noty PDF do folderu na Drive (teraz pusty)?
- [ ] sprobowac ponownie pobrac note lasera LCU982561A?
