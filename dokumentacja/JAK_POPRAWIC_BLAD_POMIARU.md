# JAK POPRAWIĆ BŁĄD POMIARU — BUDŻET BŁĘDU

Data: 8.12.2026. Odpowiedź na pytanie „jak to poprawić".

**Kluczowa myśl:** nie ma jednego „błędu pomiaru". Jest ich sześć i jeden z nich
zjada 90 % całości. Poprawianie pozostałych pięciu to strata czasu, dopóki
ten jeden nie jest opanowany.

---

## BUDŻET BŁĘDU — POLICZONY, NIE OSZACOWANY

Punkt odniesienia: 16,00 % wilgotności, R(975 nm) = 0,6389.
Czułość Ch3: **−1,359 % sygnału na 1 punkt wilgotności**.

| # | Źródło błędu | Wartość | Błąd [pkt m.c.] | Proc. całości |
|---|---|---|---|---|
| **1** | **Ubicie / gęstość nasypowa** | S = 2,00 → 2,16 | **±1,19** | **~90 %** |
| 2 | Brak kalibracji doświadczalnej | nieznany | **nie da się policzyć** | — |
| 3 | Temperatura ziarna | 0,63 / 10 K (literatura) | do potwierdzenia | ~2 % |
| 4 | Grubość nasypu < 30 mm | 20 mm | −1,07 | kilka % |
| 5 | Czułość detektora (E1) | 0,109 vs 0,275 | 0 po kalibracji | 0 |
| 6 | Szum, ADC, dryf lasera | — | **< 0,01** | ~0 % |

---

## POZYCJA 1: UBICIE — TU JEST 90 % PROBLEMU

**Co się dzieje po ludzku.** Ziarno w kubku można nasypać luźno albo ubić.
Woda jest ta sama, ale światło rozprasza się inaczej — w luźnym nasypie
jest więcej pustych przestrzeni między ziarnami.

**Liczby.** Zmiana gęstości nasypowej o 8 % (realny zakres: 718–805 kg/m³
dla pszenicy, Kansas State) zmienia sygnał tak, jakby wilgotność zmieniła się
o **1,19 punktu**. A my chcemy mierzyć z dokładnością do 0,5.

Czyli samo ubicie daje **2,4× większy błąd niż cały nasz cel**.

**Jak to naprawić — TRZY WARSTWY, każda działa:**

**(a) Waga — najskuteczniejsze.** 40 zł.
Ważymy kubek z ziarnem, znamy objętość → znamy gęstość nasypową →
znamy rozpraszanie S → błąd spada z 1,19 do **0,18 pkt** (6,7×).
Masa 195 g ±0,1 g to błąd masy 0,05 %, a to już wystarcza.

**(b) Procedura — darmowa, ale trzeba jej przestrzegać.**
Kubek nasypywany **zawsze z tej samej wysokości** (swobodny opad 2–3 cm),
bez stukania, bez przyklepywania, bez potrząsania. Wtedy rozrzut S spada
z ±8 % do ±3 % i błąd z 1,19 do ~0,45 pkt. Nie znamy jeszcze dokładnej
liczby — to trzeba **zmierzyć** (patrz niżej).

**(c) Kalibracja na różnych gęstościach.** Przy 100–150 próbkach robimy
część z lekkim, część z ubitym nasypem. Model uczy się, że gęstość wpływa,
i koryguje. To jest właściwie to samo co (a), tylko bez wagi — słabsze,
ale darmowe.

**Czego NIE robi żaden kanał referencyjny.** Sprawdzone liczbowo w rozdz. C2
symulacji: stosunek dwóch kanałów wodnych (975/1050) daje **3,04710 niezależnie
od ubicie i niezależnie od wilgotności**. To znaczy, że ten stosunek **nie
niesie żadnej informacji** — jest stały. Nie da się tego naprawić elektroniką.
Cztery kanały to przy zerowej absorpcji suchej masy jeden pomiar, nie cztery.

---

## POZYCJA 2: BRAK KALIBRACJI — TEGO NIE DA SIĘ POLICZYĆ

Nasz model mówi, co *powinno* wyjść. Ale nie wie, jak naprawdę wygląda
widmo naszej pszenicy z naszego skupu w tym roku.

Literatura: modele NIR wymagają **100–150+ próbek** ważonych suszarkowo,
i mimo to wymagają **przeliczenia po zmianie roku zbioru** — dokładność
spada, gdy ziarno pochodzi z innego sezonu (model z 2006 działał gorzej
na 2007, dopóki nie dodano danych).

**Jak to naprawić:** to nie jest poprawka w kodzie, to **etap w planie budowy**.
PLAN_BUDOWY musi zaczynać się od 100–150 próbek, nie od lutowania.

---

## POZYCJA 3: TEMPERATURA — POLICZONA, ALE NIE POTWIERDZONA

**KOREKTA MOJEJ POPRZEDNIEJ WYPOWIEDZI.** Napisałem wcześniej, że temperatura
„nie jest policzona" i że to luka. To było **nieścisłe** — dokument 03
rozdz. 5 liczy ją od początku. Sprawdziłem:

- przesunięcie piku wody: **0,3 nm/K** (Kelly 1995, Libnau 1994, McCabe 1970,
  Merritt 2005 — cytowane w dok. 03)
- efekt: **0,86 % sygnału na 10 K**
- przy czułości 1,359 %/pkt → **0,63 pkt wilgotności na 10 K bez korekcji**
- po korekcji z DS18B20 (resztka 2 K) → **0,13 pkt**

Czyli temperatura jest **oszacowana z literatury**, a nie zignorowana.
Czego naprawdę brakuje: **potwierdzenia doświadczalnego dla naszej geometrii**
(refleksja 45 mm, nie transmisja). Literaturowy 0,3 nm/K dotyczy wody, nie
naszego nasypu.

**Co mówi literatura** (nie o NIR, ale o miernikach wilgotności ziarna):

- Purdue Extension: „Temperatura ziarna ma **duży wpływ** na odczyty
  wilgotności. Mierniki **nie są w stanie** mierzyć ziarna powyżej 32 °C
  z jakąkolwiek dokładnością." (90 °F)
  https://www.extension.purdue.edu/extmedia/GQ/GQ-14.html
- Gorące ziarno: mierniki **zaniżają o 1–2 punkty**, dopóki ziarno nie
  osiągnie równowagi.
- USDA Handbook 44 dla analizatorów NIR ziarna wymaga podania zakresu
  temperatur; **minimum 10–30 °C**, i zabrania pokazywania wyniku poza tym
  zakresem. https://www.nist.gov/system/files/documents/2023/01/30/5-57-23-HB44.pdf

**Wniosek dla nas:** DS18B20 **dodany do BOM** (dok. 00 rozdz. 11b,
PLAN_BUDOWY etap 2.7) plus blokada wyniku poza 10–30 °C w firmware.
Zrobione 8.12.2026.

**Uwaga o błędzie, który przy tym wyszedł:** dokument 03 od wersji 8a
powoływał się na „DS18B20, który już jest w BOM" — a **nie było go na liście
zakupowej**. To ten sam typ błędu co wcześniej: dokument obiecuje element,
którego nie ma. Teraz pozycja istnieje, więc zdanie jest prawdziwe.

---

## POZYCJA 4: GRUBOŚĆ NASYPU — JUŻ ROZWIĄZANE

Kubek ma 50 mm. Model pokazuje, że powyżej 35 mm warstwa jest „nieskończenie
gruba" optycznie (błąd 0,07 pkt). Przy 20 mm byłoby −1,07 pkt.

**Warunek:** kubek musi być **pełny**. Nie „nasypane trochę". To trzeba
zapisać w instrukcji obsługi jako twardy wymóg: *poniżej 35 mm wynik jest
nieważny*.

---

## POZYCJA 5: CZUŁOŚĆ DETEKTORA (E1) — ZNIKA SAMA

To jest ważne i chcę to powiedzieć wprost, bo wcześniej tego nie dopowiedziałem.

Nasze 0,275 vs literaturowe 0,25 vs notowe 0,109 — **ta różnica nie psuje
pomiaru**, jeśli kalibrujemy doświadczalnie. Bo kalibracja to nic innego jak
„dopasuj współczynnik tak, żeby zgadzało się z suszarką". Każda stała
czułości zostaje wchłonięta.

**Znaczenie ma tylko w dwóch miejscach:**
1. przed kalibracją — żeby wiedzieć, czy sygnał w ogóle wejdzie w zakres ADC
2. przy sprawdzaniu zapasu — czy najgorszy egzemplarz się nie przesteruje

Dlatego poprawka E1 (0,275 → 0,25) jest **kosmetyczna dla dokładności**,
ale **potrzebna dla uczciwości dokumentu**. Nie udawajmy, że wiemy więcej,
niż wiemy.

---

## POZYCJA 6: SZUM I ELEKTRONIKA — NIE MA CZEGO POPRAWIAĆ

Policzone:

| źródło | błąd [pkt] |
|---|---|
| szum (SNR 169) | 0,070 |
| dryf lasera 1 % | 0,74 → **0 po korekcji monitor PD** |
| rozdzielczość ADC | 0,003 |
| dryf długości fali lasera | 0,002 |

Suma poniżej 0,01 pkt po korekcji. **To nie jest problem.**
Dlatego nie proponuję lepszego wzmacniacza, lepszego ADC ani droższego
lasera — to byłoby wydawanie pieniędzy na coś, co nie zmieni wyniku.

Jedyny wyjątek: dryf mocy lasera (0,74 pkt przy 1 %) **musi** być korygowany
monitor-fotodiodą. Ta fotodioda **jest już w laserze** — wystarczy rezystor
10 kΩ i linijka w firmware. Darmowe.

---

## CO ZROBIĆ — KOLEJNOŚĆ, KTÓRA MA SENS

**Najpierw (zanim cokolwiek zbudujesz):**
1. Kupić wagę 0,1 g — 40 zł. Bez niej reszta nie ma sensu.
2. Kupić DS18B20 — 8 zł. Temperatura to norma, nie opcja.

**Potem (w trakcie budowy):**
3. Zapisać procedurę nasypu (z wysokości 2–3 cm, bez stukania) i **ją zmierzyć**:
   20 pomiarów tego samego ziarna, policzyć rozrzut. To jedna godzina pracy,
   a daje liczbę, której teraz nie znam.
4. Zworka Rf 3,9 kΩ dla Ch3 — 10 groszy.
5. Monitor PD lasera → wejście do firmware — darmowe, chroni 0,74 pkt.

**Na końcu (etap kalibracji):**
6. 100–150 próbek ważonych suszarkowo, w tym część o różnej gęstości nasypu.
7. Sprawdzić na osobnej próbce, czy SEP faktycznie wychodzi 0,8–1,5 pkt.

---

## CZEGO NIE PROPONUJĘ I DLACZEGO

| Pomysł | Dlaczego nie |
|---|---|
| Lepszy wzmacniacz / ADC | szum daje 0,07 pkt — 17× mniej niż ubicie |
| Droższy laser, stabilizowany | dryf koryguje monitor PD za darmo |
| Więcej kanałów (5, 6...) | przy S znanym z wagi dodatkowe kanały nic nie wnoszą |
| Detektor InGaAs na 1450 nm | 20–50× droższy; sensowne tylko gdyby reszta była opanowana |
| Soczewka ogniskująca | odrzucona w ray tracingu, 400 000 promieni |

---

## JEDNO ZDANIE PODSUMOWANIA

> Błąd pomiaru to w 90 % **ubijanie ziarna w kubku**, a nie elektronika.
> Waga za 40 zł i konsekwentna procedura nasypu robią sześć razy więcej
> niż jakakolwiek zmiana w układzie elektronicznym.
