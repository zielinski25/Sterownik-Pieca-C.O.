# CO PROPONUJĘ — PODPARTE LITERATURĄ

Data: 8.12.2026. Dokument odpowiedzi na pytanie „co proponujesz, podpieraj się literaturą".
Wszystkie twierdzenia mają źródło. Gdzie literatura mówi coś przeciwnego niż projekt — mówię to wprost.

---

## 0. NAJWAŻNIEJSZE ODKRYCIE: PROJEKT ROBI REFLEKSJĘ, LITERATURA DLA ZIARNA — TRANSMISJĘ

To nie jest drobiazg. To zmienia sposób, w jaki wolno nam opisywać dokładność.

**Co mówi literatura:**

- Oficjalna metoda USDA FGIS i kanadyjska dla **białka i wilgotności pszenicy**
  to NIR **transmission** w zakresie **900–1050 nm**, próbka 150–250 g,
  pomiar ~45 s. Instrument: Trebor GT-90.
  Źródło: Williams, Norris, Sobering (1985), *J. Agric. Food Chem.* 33(2), 239–244,
  DOI 10.1021/jf00062a021 — cytowane w
  https://www.spectroscopyonline.com/view/karl-norris-a-pioneer-in-optical-measurements-and-near-infrared-spectroscopy-part-ii

- 15 mm warstwy pszenicy ma **gęstość optyczną 4–5**, czyli transmitancję
  10⁻⁴…10⁻⁵. Dla kukurydzy jest znacznie mniejsza, dlatego Trebor miał
  dwa wzmocnienia elektroniczne.
  Źródło: patent US4692620 (Trebor Industries),
  https://www.freepatentsonline.com/4692620.html

- Pasmo 970 nm przenika **głęboko** przez całe, niezmielone ziarno —
  właśnie dlatego 970–980 nm jest właściwym pasmem dla całego ziarna
  (w przeciwieństwie do 1450 nm).
  Źródło: symulacja_czujnik.py, rozdz. B1 — cytat z literatury już w projekcie.

**Co robi projekt:** mierzy **odbicie** od warstwy 45 mm nasypu.

**Dlaczego to ważne liczbowo.** W transmisji sygnał to exp(−α·d) po drodze
przez *całą* warstwę. W refleksji efektywna droga optyczna to ~2 mm
(głębokość wnikania), nie 45 mm. Czterdzieści pięć milimetrów materiału
absorpcyjnego versus dwa — stąd przemysł używa transmisji dla całego ziarna,
a refleksji dla mąki.

**Konsekwencja, którą trzeba zapisać w dokumentach:** nie wolno powoływać się
na SEP 0,24–0,34 % z Infratecu jako na „to samo, co my". To inne zjawisko
fizyczne, inna droga optyczna i 30 000 próbek kalibracji.
Dokument 05 już to częściowo rozróżnia („NIR transmission, całe ziarno" —
rozdz. H), ale nie mówi wprost, że **nasz układ jest refleksyjny**.

**PROPOZYCJA 1:** dopisać w dokumencie 03 i 05 jedno zdanie:

> „Projekt mierzy odbicie, a nie transmisję. Literaturowe SEP 0,24–0,34 %
> dotyczą transmisji przez całe ziarno (Trebor GT-90, Infratec) i **nie
> przenoszą się** na ten układ. Nasza realna ocena: ±0,8…±1,5 pkt (rozdz. H)."

To nic nie psuje, a zamyka największą dziurę w uzasadnieniu dokładności.

---

## 1. E1 — CZUŁOŚĆ BPW34 PRZY 1050 nm: MAMY NAJOPTYMISTYCZNIEJSZĄ Z TRZECH LICZB

Trzy niezależne źródła, trzy różne wartości:

| źródło | S(1050) | skąd |
|---|---|---|
| **nota Vishay 81521, Fig. 7** | **0,109 A/W** | S_rel = 0,14 × R_peak 0,776 |
| literatura: standardowy Si PIN | **0,25 A/W** | tabela producentów, https://photo-detector.com/silicon-photodiode/ |
| literatura: Si IR-enhanced | 0,32 A/W | ta sama tabela |
| **kod projektu** | **0,275 A/W** | stale_projektu.py, KANALY[3][4] |

R_peak wyliczony z noty: I_ra = 50 µA przy 1 mW/cm² i polu 7,5 mm²
→ 0,667 A/W przy 950 nm → dzieląc przez S_rel(950) = 0,86 → **0,776 A/W**.

Przeliczenie E = hc/λ daje granicę krzemu ~1,11 µm
(1,124 eV, https://iopscience.iop.org/article/10.1088/1681-7575/ad310d).
Przy 1050 nm jesteśmy **60 nm od krawędzi pasma** — i tam każde źródło
podaje inną liczbę. To nie błąd kalkulacji, to realny rozrzut.

**Wpływ na Ch4** (55 mW, pole 7,5 mm²):

| S(1050) | Ch4 | % FS |
|---|---|---|
| 0,109 (nota) | ~55 µA | 50 % |
| 0,250 (literatura) | ~126 µA | — |
| **0,275 (kod)** | **138 µA** | **podnosi się** |
| 0,320 (IR-enhanced) | ~161 µA | — |

*(liczby orientacyjne przy η_geo = 1,26 %; dokładne po pełnym przeliczeniu)*

**PROPOZYCJA 2 (decyzja):** przyjąć **S(1050) = 0,25 A/W** — wartość
z literatury dla standardowego krzemu, zgodna z tabelą producentów,
**nie** z ekstrapolacji naszej figury 7.

Uzasadnienie: 0,275 jest wyższe niż podaje sama nota BPW34 (0,109)
i wyższe niż typowy krzem (0,25). Przyjmowanie najwyższej z trzech liczb
bez pomiaru to dokładnie ten błąd, który tępimy. 0,25 leży pośrodku
rozrzutu i jest obronne.

**Koszt:** Ch4 spada o ~9 %. Ch4 i tak nie jest kanałem wilgotnościowym
(1050 nm to nie pasmo wody) — służy do korekcji rozpraszania. Spadek
sygnału o 9 % jest bez znaczenia przy SNR 110.

---

## 2. CH3 NA 75 % ZAKRESU — CO MÓWI LITERATURA O ZAPASIE

Nota LCU982561A: Po 10–25 mW między egzemplarzami, Iop typ 44 / max 55 mA.
Nota BPW34: I_ra 40 µA (min) … 50 µA (typ) — czyli **±11 %** na czułości.

Najgorszy przypadek dla Ch3: laser 25 mW + dioda +11 % → sygnał ×1,36
→ **385 mV × 1,36 = 524 mV**, czyli **powyżej 512 mV zakresu**.

**PROPOZYCJA 3 (decyzja sprzętowa, tania):** dodać zworkę **Rf = 3,9 kΩ**
dla Ch3 obok istniejącej 4,7 kΩ. Koszt: jeden rezystor ~0,10 zł, jeden pad.
Wtedy przy nominale 385 × (3,9/4,7) = **319 mV (62 % FS)**, a w najgorszym
przypadku 434 mV (85 % FS) — mieści się z zapasem.

Alternatywa bez zmian sprzętowych: praca na 20 mW zamiast 23 mW
(R = 33 Ω zamiast 30 Ω, nota dopuszcza). Sygnał spada do 335 mV.
Kosztuje 13 % sygnału i nic nie kosztuje w złotówkach.

**Rekomendacja:** zworka 3,9 kΩ. Jest tańsza w sensie utraty sygnału
(0 % przy nominale) i daje zapas 1,5× na najgorszy egzemplarz.

---

## 3. CZY NASZE 4 KANAŁY MAJĄ SENS — LITERATURA MÓWI: TAK, ALE…

**Dobra wiadomość — potwierdzenie konstrukcji.** Praca o 16-pikselowym
czujniku dyskretnym (SpectraPod) versus spektrometr pełnospektralny NIRscan:
RPD 5,0 vs 7,3 dla wilgotności ryżu. Czyli **kilkanaście dyskretnych
długości fal daje wynik tylko nieco gorszy od pełnego widma**.
Źródło: https://pmc.ncbi.nlm.nih.gov/articles/PMC9501814/

Druga praca (czujnik LED do gleby): „diminishing returns beyond five LEDs",
a najbardziej informatywna jest **kombinacja pasma mocnego i słabego
absorbera**. Źródło: https://www.sciencedirect.com/science/article/abs/pii/S0168169926005430

To dokładnie nasza filozofia: 975 nm (mocna woda) + 890/940/1050 (słabe,
do korekcji). Konstrukcja jest w nurcie literatury.

**Zła wiadomość — brakuje nam najlepszego pasma.** Literatura zgodnie
wskazuje **1450 nm** jako najlepsze pojedyncze pasmo dla wilgotności ziarna:
samo 1450 nm daje R² = 0,936 dla ryżu 13–30 % wilgotności.
Źródło: https://www.mdpi.com/2076-3417/9/8/1654

**Nie możemy go użyć** — krzem jest ślepy powyżej ~1100 nm. InGaAs kosztuje
20–50× więcej. To jest realne ograniczenie fizyczne, nie przeoczenie.

**PROPOZYCJA 4:** zapisać to w dokumencie 05 jako **jawne ograniczenie**,
nie przemilczeć. Zdanie:

> „Literatura wskazuje 1450 nm jako najlepsze pasmo wilgotności
> (R² = 0,936 dla samego pasma). Używamy 975 nm, bo 1450 nm wymaga
> detektora InGaAs. To świadomy kompromis: 975 nm przenika głębiej
> i jest dostępne na krzemie, kosztem czułości."

---

## 4. GĘSTOŚĆ NASYPOWA — LITERATURA POTWIERDZA, ŻE TO GŁÓWNY PROBLEM

Nasz model [C1]: S ±15 % daje błąd **±1,15 pkt** wilgotności.
[Kansas State dane w symulacji: ρ_b 718–805 kg/m³, ściśliwość zasypu 4,84–7,99 %]

Literatura niezależnie: próbki całego ziarna mają **2,9× większą
zmienność widmową** niż próbki mielone (wsp. zmienności 17,47 % vs 5,95 %
dla pszenicy). Źródło: https://www.mdpi.com/2304-8158/15/17/3093

Czyli: całe ziarno jest z natury niestabilne optycznie i **temu nie da się
zaradzić elektroniką**. Trzeba ważyć.

**PROPOZYCJA 5:** waga jest już w PLAN_BUDOWY (etap 2). Potwierdzam —
**bez wagi nie ma sensu budować dalej**. To nie jest opcja, to warunek.
Koszt: waga 0,1 g to ~40 zł. Bez niej błąd 1,2 pkt, z nią 0,18 pkt — **6,7×**.

---

## 5. PODSUMOWANIE — CO PROPONUJĘ, W KOLEJNOŚCI

| # | Co | Koszt | Efekt | Literatura |
|---|---|---|---|---|
| **1** | Dopisać zdanie o refleksji vs transmisji | 0 zł | zamyka dziurę w uzasadnieniu SEP | Williams 1985, US4692620 |
| **2** | S(1050): 0,275 → **0,25 A/W** | 0 zł | Ch4 −9 %, liczba obronna | photo-detector.com |
| **3** | Zworka **Rf 3,9 kΩ** dla Ch3 | 0,10 zł | zapas 1,5× na najgorszy laser | noty Vishay + LCU |
| **4** | Zapisać ograniczenie 1450 nm | 0 zł | uczciwość, nie obietnica | MDPI 2019 |
| **5** | Waga 0,1 g — bez tego nie ma sensu iść dalej | ~40 zł | błąd 1,2 → 0,18 pkt | MDPI 2026 |

**Czego NIE proponuję:** zmiany 4 kanałów na inne, dodawania InGaAs,
kupowania spektrometru. Literatura pokazuje, że dyskretne pasma działają
(SpectraPod: RPD 5,0), a problemem nie jest optyka, tylko **powtarzalność
nasypu i brak kalibracji**.

**Jedna rzecz, którą literatura mówi wprost i która boli najbardziej:**
nasz układ ma 4 kanały i zero próbek kalibracyjnych. Infratec ma 10 572
próbki wilgotności i SEP 0,24 %. Dystans nie jest w elektronice —
jest w kalibracji. Dlatego PLAN_BUDOWY powinien zaczynać się od
**100–150 próbek ważonych suszarkowo**, a nie od lutowania.

---

## ŹRÓDŁA (wszystkie sprawdzone 8.12.2026)

1. Williams, P.C., Norris, K.H., Sobering, D.C. (1985). *Determination of
   protein and moisture in wheat and barley by near-infrared transmission.*
   J. Agric. Food Chem. 33(2), 239–244. DOI 10.1021/jf00062a021
2. Patent US4692620, Trebor Industries — gęstość optyczna 4–5 dla 15 mm pszenicy.
   https://www.freepatentsonline.com/4692620.html
3. Patent US5319200A — wielopunktowy pomiar transmitancji, matryca detektorów Si.
   https://patents.google.com/patent/US5319200A/en
4. Tabela czułości Si PIN (0,25 A/W @1050 nm standard, 0,32 IR-enhanced).
   https://photo-detector.com/silicon-photodiode/
5. Granica pasma krzemu 1,123 eV / 1,11 µm.
   https://iopscience.iop.org/article/10.1088/1681-7575/ad310d
6. Czujnik dyskretny 16-pikselowy vs pełne widmo, RPD 5,0 vs 7,3.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC9501814/
7. Czujnik LED wielopasmowy — „diminishing returns beyond five LEDs".
   https://www.sciencedirect.com/science/article/abs/pii/S0168169926005430
8. 1450 nm jako najlepsze pasmo wilgotności ryżu, R² = 0,936.
   https://www.mdpi.com/2076-3417/9/8/1654
9. Zmienność widmowa całego ziarna 2,9× większa niż mąki (pszenica).
   https://www.mdpi.com/2304-8158/15/17/3093
10. EN 15948:2020, SEP 0,24 % dla wilgotności (Infratec, 10 572 próbki).
    https://www.lammashow.com/exhibitor-blog/what-is-actually-inside-a-grain-result
11. USDA Handbook 44, 5.57 — wymagania dla analizatorów NIR ziarna
    (min. próbka 20 g, zakres temperatur 10–30 °C).
    https://www.nist.gov/system/files/documents/2023/01/30/5-57-23-HB44.pdf
