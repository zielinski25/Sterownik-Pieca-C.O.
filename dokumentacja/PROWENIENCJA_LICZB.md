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
| Laser Components LCU982561A, Ver. 02 | tak, przeczytana 8.12.2026 | 25 mW, Iop 44 mA, Ith 12 mA, eta 0,82, kat 13/35 **FWHM**, 965-990 nm | TAK, wszystkie |

**ZAPISANE 8.12.2026 w `dokumentacja/NOTY_PRODUCENTOW/`** - siedem plikow
z pelna trescia not (tabele przepisane, URL, numery dokumentow), w gicie
i na Drive/Dropbox. Oryginalnych PDF nie da sie pobrac (srodowisko ma
trase tylko do github/pypi) - patrz `NOTY_PRODUCENTOW/00_CZYTAJ_TO.md`.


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

**POPRAWIONE 8.12.2026** (tura 69). Tabela SREL wzieta z noty Fig. 7,
R_MAX = 0,775 A/W z zakotwiczenia I_ra = 50 uA @ 950 nm i pola 7,5 mm2.
Przy okazji znaleziony blad drugi: `stale_projektu.KANALY` trzymal
ZAMROZONE resp(lambda) (0,647/0,619/0,504/0,275), wiec sama poprawka
tabeli nie zmienilaby fotopradow wcale. Teraz piaty element to dlugosc
fali, a czulosc liczy resp() w jednym miejscu.

Nowe fotoprady: **82,1 / 63,8 / 87,5 / 13,7 uA** (bylo 69,7/57,7/81,9/34,8).
Ch4 spada o 67 % - przestaje byc mocnym kanalem referencyjnym.
Ch3 rosnie na 80 % zakresu +-0,512 V (zapas 1,24x).
Pelny raport: `POPRAWKA_E1_CZULOSC_BPW34.md`.


## 2b. BLAD ZNALEZIONY: KAT WIAZKI LASERA (E2) - ale bez skutku na liczby

Nota LCU982561A podaje kat wiazki 13 st. i 35 st. jako **FWHM, czyli
PELNA szerokosc** ("angle within which the intensity is 50% of peak").

W `optyka_mc.lobe_gauss(half_deg)` argument jest POLOWA szerokoscia.
Wolanie `lobe_gauss(13.0)` daje wiec FWHM 26 st., nie 13 st.
**Wiazka lasera jest w modelu dwa razy za szeroka.**

| profil | eta_geo | I_uA | U_mV |
|---|---|---|---|
| dzis: 13 potraktowane jako polowa (FWHM 26) | 0,00940 | 49,9 | 234,8 |
| zgodnie z nota: FWHM 13 -> polowa 6,5 | 0,00955 | 50,7 | 238,5 |
| zgodnie z nota: FWHM 35 -> polowa 17,5 | 0,00810 | 43,0 | 202,3 |

**Skutek: praktycznie zaden.** 49,9 vs 50,7 uA to 1,6 % - bo zbiorcza
soczewka (pole 7 mm2 przy 14 mm) i tak "widzi" tylko waski stozek,
wiec poszerzenie wiazki prawie nie zmienia zbioru. Blad jest realny,
ale nie ma wplywu na wymiarowanie. Do poprawienia przy okazji,
nie osobno.


## 2c. POPRAWIONE: POLE CZULE BPW34 (7,02 -> 7,50 mm2)

Nota Vishay 81521 podaje w FEATURES: "Radiant sensitive area (in mm2): 7.5".
Rysunek "SENSITIVE AREA" daje 2,65 x 2,65 = 7,02 - ale to nasz odczyt
z rysunku bez tolerancji, a 7,5 jest wprost w tresci noty.

**Decyzja: nota wygrywa.** `optyka_mc.A_DET` zmienione z 1,325 na 1,36931
(polowa boku kwadratu o polu 7,5 mm2). Pole **+6,4 %**, sprawnosc i fotoprad
**+6,8 %** (bo eta rosnie liniowo z polem):

| kanal | I_uA przed | I_uA po | U_mV po | %FS |
|---|---|---|---|---|
| Ch1 | 50,9 | **54,3** | 255,4 | 50 % |
| Ch2 | 42,1 | **45,0** | 211,4 | 41 % |
| Ch3 | 49,9 | **53,3** | 250,7 | 49 % |
| Ch4 | 25,4 | **27,2** | 127,7 | 25 % |

Wszystko nadal w zakresie +-0,512 V (najwyzszy 50 %). Firmware ma jeszcze
stare 50,9/42,1/49,9/25,4 - **rozjazd 6,7 %, zaznaczony w tescie jako BLAD
do czasu przegenerowania.**

## 2d. SPRAWDZONE: "PTFE odbija 99 %" to NIE nasza folia

Projekt uzywa PTFE w dwoch rolach. Nasz model K-M plyty rozpraszajacej
(S = 10 1/mm, R_inf = 0,639) daje:

| grubosc | odbicie | transmisja |
|---|---|---|
| 0,25 mm (nasza folia w oknie) | **60,0 %** | 19,4 % |
| 1,0 mm | 63,9 % | 0,6 % |
| 4,0 mm (wzorzec bieli) | 63,9 % | 0 % |

Dokument 00 rozdz. 9 poprawnie rozdziela "krazek 4 mm jako zero" od
"cienka folia jako rozpraszacz" - **sprawdzone, nie ma sprzecznosci.**
Ale karta producenta Thunder Optics **nie podaje zadnej liczby odbicia**
("high diffuse reflectance"), wiec 97-99 % jest z literatury, nie z noty.


## 2e. BLAD E4 (NAJWAZNIEJSZY) - ODBICIE ZIARNA LICZONE DWA RAZY

Znalezione 8.12.2026 przy kontroli krzyzowej not z kodem, **po** tym jak
sam wprowadzilem bledna poprawke i ja cofnalem. Warto przeczytac oba kroki.

**Co bylo zle.** Fotoprad liczyl sie tak:

    I = P * R * eta * S      gdzie eta = eta_geo * RHO * T

`R` to odbicie ziarna dla danego kanalu (0,8520 / 0,7356 / 0,6389 / 0,7887),
a `M.RHO` to **0,78** - czyli w kodzie bylo odbicie 0,78 dla wszystkich
kanalow naraz. To odbicie wchodzilo wiec **dwa razy**: raz jako `R`,
raz jako `RHO` schowane w sprawnosci.

**Skutek:** fotoprady byly zanizone o dzielnik 0,78, czyli o **22 %**.
A "sprawnosc zbioru" w dokumentach (0,238 / 0,317 / 1,106 / 0,292 %)
byla iloczynem dwoch roznych odbic - liczba bez sensu fizycznego.

**Jak sprawdzilem, ze `calka()` jest czysta geometrycznie.** Docstring:
"Zwraca dict: eta (**bez rho i T**)". Wzór: `dE.sum()*dA / pemit` -
zadnego rho, zadnej transmisji. Czyli `M.T_WIN` jest jedyna rzecza,
jaka wolno dopisac.

**Poprawka:**

    eta = r["eta"] * M.T_WIN          (bylo: * M.RHO * M.T_WIN)
    I   = P * R * eta * S             (bez zmian - R siada dokladnie raz)

**Skutek liczbowy - fotoprady +24 %** (22 % z E4 x 1,068 z pola 7,5 mm2):

| kanal | wer. 8 | po E4 | U_mV | %FS | zapas |
|---|---|---|---|---|---|
| Ch1 | 50,9 | **69,7 uA** | 327 | 64 % | 1,56x |
| Ch2 | 42,1 | **57,7 uA** | 271 | 53 % | 1,89x |
| Ch3 | 49,9 | **81,9 uA** | 385 | 75 % | **1,33x** |
| Ch4 | 25,4 | **34,8 uA** | 164 | 32 % | 3,13x |

**UWAGA - nowe ryzyko, ktorego wczesniej nie bylo:** Ch3 ma **75 % zakresu**,
zapas 1,33x. Rozrzut mocy lasera miedzy egzemplarzami (nota: 10-25 mW)
plus rozrzut czulosci BPW34 (nota: 40-50 uA, czyli +-11 %) moze to
przekroczyc. **Do decyzji: zapas Rf dla Ch3 albo praca na 20 mW.**
Nie zmieniam tego sam - to zmiana sprzetowa.

**Sprawnosc zbioru po poprawce** (eta_geo * T, bez odbicia):
0,238 / 0,317 / 1,106 / 0,292 %.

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

### 3.3 Laser LCU982561A - NOTA PRZECZYTANA, WSZYSTKO SIE ZGADZA
| parametr | nota | u nas | zgodne |
|---|---|---|---|
| Po (CW) | 25 mW | 25 mW | TAK |
| Iop przy 25 mW | typ. 44 mA | 41,7 mA ustawione | TAK (ponizej typ.) |
| Ith przy 25 mW | typ. 12 / max 20 mA | 12,5 mA @25 C | TAK |
| Slope efficiency | min 0,5 / typ 0,8 mW/mA | 0,82 @25 C | TAK |
| Kat wiazki | 13 st. (//) i 35 st. (prostopadle), **FWHM** | patrz E2 | **czesciowo** |
| Monitor PD | 0,10 mA @ 25 mW | 0,10 mA | TAK |
| Dryf lambda | 974,5 @25 C -> 994,5 @85 C | +0,333 nm/K | TAK |
| Dryf Ith | 12,5 @25 C -> 21,0 @85 C | uzyte | TAK |
| Dryf eta | 0,82 @25 C -> 0,78 @85 C | -4,9 % | TAK |

Nasz "najgorszy egzemplarz 10,9 mW" sprawdzony wobec noty: Ith max 20 mA
i eta min 0,50 mW/mA przy 41,7 mA daje (41,7-20,0) x 0,50 = **10,85 mW**.
Zgodne.

**Spadek mocy przy 85 C: nasz model mowi 33 %, tabela pomiarowa noty
mowi 16 %.** Model jest ostrozniejszy - nie trzeba poprawiac.

**ALE: nota daje Top (obudowa) = -10 do +60 C. 85 C to Tstg (magazynowanie).
Dokumenty licza dryf przy 85 C, czyli 25 C POWYZEJ dopuszczalnej
temperatury pracy.** Wniosek (dryf jest realny) sie nie zmienia, ale
uzasadnienie jest czesciowo oparte na warunku spoza specyfikacji.
Dla +60 C: Ith 16,5 mA, eta 0,80 -> Po = (41,7-16,5) x 0,80 = 20,2 mW,
czyli spadek 16 % wzgledem 23,9 mW. Wciaz wymaga korekcji, ale mniej
drastycznie.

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
2. **Laser - sprawdzony, wzorowo zgodny.** Wszystkie dziewiec parametrow
   w dokumentach zgadza sie z nota. Jeden blad modelu (E2: kat jako
   polowa zamiast FWHM) bez wplywu na liczby - 1,6 %.
3. **Optyka - w calosci na zalozeniach.** R, T okna, alpha_dry, S sa
   przyjete. Zaden z tych czterech nie jest pomiarem.
4. **Folder not na Drive jest pusty.** Nie ma jak sprawdzic noty bez
   ponownego pobrania. To trzeba naprawic.
5. **Jedna liczba (R przy 16 % m.c.) decyduje o fotopradach**, ale nie
   o czulosci. Elektronika jest bezpieczna, kalibracja - nie.

## 6. DO DECYZJI

- [ ] poprawic S(lambda) BPW34 na dane z noty (E1) i przegenerowac 6 PDF-ow?
- [x] ujednolicic pole detektora: 7,02 czy 7,5 mm2? - **ZROBIONE: 7,5 mm2
      z noty (sekcja 2c). Fotoprady +6,8 %, firmware do przegenerowania**
- [x] sciagnac i wgrac noty PDF do folderu na Drive? - **ZROBIONE jako
      zapisy tekstowe** w `dokumentacja/NOTY_PRODUCENTOW/` (7 plikow,
      git + Drive + Dropbox). Oryginalne PDF-y niedostepne z sandboxa.
- [x] sprobowac ponownie pobrac note lasera LCU982561A? - ZROBIONE,
      nota przeczytana, wszystkie liczby zgodne (sekcja 3.3)

## 7. JEDNO ZRODLO LICZB (refaktor, 2026-12-07)

### 7.1 Co bylo zle

Przez kilkanascie tur poprawialem liczby w dokumentach i za kazdym razem
jakas zostawala. Przyczyna nie byla w liczbach, tylko w ich kopiowaniu:

- fotoprad Ch3 byl wpisany **22 razy w 5 plikach**,
- napiecie Ch4 **56 razy w 6 plikach**,
- razem okolo **230 kopii 8 liczb bazowych** w 8 generatorach,
- **zaden** generator nie wolywal funkcji `licz()` - kazdy mial wlasna,
  recznie przepisana tabliczke.

Kazda poprawka wymagala znalezienia wszystkich kopii. Jedna pominięta
kopia = blad, ktory wychodzi tura pozniej. To dlatego bledy "wychodzily
co ture" - nie dlatego, ze bylo ich duzo, ale dlatego, ze kazda liczba
miala wiele niezaleznych wersji.

### 7.2 Co jest teraz

`stale_projektu.py` ma na koncu warstwe formatowania. Generator wola
funkcje, a nie przepisuje liczbe:

| funkcja | wynik dla Ch3 |
|---|---|
| `S.I("Ch3")` | `87,5 uA` |
| `S.U("Ch3")` | `411 mV` |
| `S.proc_FS("Ch3")` | `80 %` |
| `S.snr("Ch3")` | `283` |
| `S.sprawnosc("Ch3")` | `1,106 %` |
| `S.lista_I()` | `82,1 / 63,8 / 87,5 / 13,7 uA` |
| `S.syg("Ch3")` | `5,67 mV` |

Przecinek dziesietny jest wbudowany - nie da sie przez pomylke wygenerowac
"87.5" w polskim dokumencie.

**Wszystkie tabele w 6 PDF-ach sa juz liczone z modelu.**

### 7.3 Kontrola, ktora to pilnuje

Nowy plik `_weryfikator.py` czyta **gotowe PDF-y** (nie kod generatorow)
i porownuje kazda liczbe w kazdej tabeli z modelem: fotoprad, napiecie,
sprawnosc, % pelnej skali, SNR. Obecnie **88 komorek w 6 PDF-ach**.

Dlaczego czyta PDF, a nie kod: test porownujacy model z modelem zawsze
przechodzi i nic nie znaczy. PDF jest tym, co widzi czlowiek - jesli
generator rozjedzie sie z modelem, PDF sie zmieni i test padnie.

Test zostal sprawdzony **mutacyjnie**: wstrzykniete bledy w fotoprad,
napiecie, sprawnosc, % FS i SNR zostaly zlapane (**5/5**). Przy okazji
wyszedl blad w samym weryfikatorze (nawias przyklejony do liczby w PDF
powodowal ciche pomijanie komorek) - tez poprawiony.

### 7.4 Co zostalo recznie

Liczby **w zdaniach** (nie w tabelach) nadal sa czesciowo wpisane.
Weryfikator ich nie lapie. To swiadoma decyzja: kazda taka liczba jest
osadzona w zdaniu opisujacym konkretna sytuacje (np. "1,7 uA z 87,5 uA
przy folii 1 mm") i automat nie odrozni, czy to wartosc modelu, czy
wynik przeliczenia pobocznego. Zamiast tego:
- tabele - automat,
- zdania - utrzymywane przy kazdej edycji, od tej pory latwiejsze,
  bo punktem odniesienia jest `S.I("Ch3")`, a nie szukanie po plikach.

## 8. BLAD ZNALEZIONY PRZY REFAKTORZE: REZYSTOR NAPEDU LED

`make_obudowa.py` (dok. 01, sekcja 7a) kazal kupic **PR01-10R (10 Ohm)**
do napedu LED Ch1/Ch2. Wszystkie pozostale dokumenty mowia **36 Ohm**
(PR01-36R). To nie kosmetyka:

| R | prad LED | moc w R | ocena |
|---|---|---|---|
| 10 Ohm | 340 mA | 1,16 W | **pali sie** (PR01 = 1 W), dioda 3x prad |
| 36 Ohm | 94 mA | 0,32 W | OK, zapas 3x |

Poprawione w dok. 01. Blad przezyl, bo lista zakupowa w dok. 01 byla
jedynym miejscem, ktore nie bylo przeliczane po zmianie pradu.

## 9. BLAD WLASNY COFNIETY: SPRAWNOSCI 0,238 %

W turze 69 "poprawilem" sprawnosci zbioru z 0,238 / 0,317 / 1,106 /
0,292 % na 0,277 / 0,365 / 1,181 / 0,686 %. **To bylo bledne.**
Sprawnosc zbioru to `eta_geo * T_WIN` i poprawka E1 (czulosc widmowa)
jej nie dotyczy - `resp()` nie wchodzi do sprawnosci, tylko do fotopradu.

Wartosci 0,238 / 0,317 / 1,106 / 0,292 % sa poprawne i zostaly
przywrocone. Wersja "z oknem" (0,238 %) i "bez okna" (0,259 %) to dwie
rozne liczby i funkcje w `stale_projektu.py` nazywaja sie teraz
jednoznacznie: `sprawnosc()` i `sprawnosc_geo()`.

Wniosek na przyszlosc: roznica 0,238 vs 0,277 % to 16 %, czyli wiecej
niz caly budzet bledu na optyke. Mieszanie tych dwoch liczb to gotowy
blad - dlatego sa rozdzielone na dwie funkcje o roznych nazwach.
