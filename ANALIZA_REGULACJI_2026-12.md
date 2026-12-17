# Analiza pracy regulatorów — dane 1–16 grudnia 2026

## Zakres i metoda

Eksport minutowy: 21 696 rekordów, od 1.12 01:00:28 do 16.12 05:26:36 (Europe/Warsaw). To nie jest pełny miesiąc. Zarejestrowano 105 przerw ponad 90 s, najdłuższa 660 s. Historia nastaw pochodzi z dostarczonego `log_ustawien-5.txt`: ostatni poprzedzający wpis stosowany do każdej próbki, zakładając czas lokalny Warszawy. Log może nie obejmować wszystkich zmian, restartów ani sytuacji awaryjnych. Dane źródłowe nie są dodane do repozytorium.

Próbki temperatury z oznaczeniem złej jakości, wartościami specjalnymi lub symulacją kanału są pomijane. Wystąpienie `zd_u` traktowane jest jako dowód dostępności diagnostyki PI; `zd_tf` bez `zd_u` w połączeniu z ostatnim wpisem trybu 1 traktowane jest jako wskazanie regulatora zdarzeniowego. Brak pól diagnostycznych **nie dowodzi** trybu 0. Zgodność diagnostyki z logiem nie potwierdza aktywności AUTO, braku alarmu lub ręcznej ingerencji. Dodatkowo porównanie ograniczono do ostatniego zapisanego `trybSerwa=1`; nie daje to pewności co do rzeczywistego stanu każdej próbki.

## Zaobserwowana regulacja (nie jest to losowy eksperyment)

| Grupa | Próbki | Zadana | Średni błąd bezwzględny | Próbki w ±2°C |
|---|---:|---|---:|---:|
| Zdarzeniowy, `zd_tf` bez `zd_u`, log tryb 1 | 1 219 | przeważnie 55°C | 7,80°C | 9,8% |
| PI, `zd_u` i log tryb 2 | 17 421 | 52, 55 i 58°C | 2,65°C | 50,5% |

Są to **próbki minutowe, a nie niezależne eksperymenty**; porównywane okresy różnią się czasem, nastawami, zasypem, temperaturą otoczenia, odbiorem ciepła i udziałem rozpalania/wygasania. W zdarzeniowym 364 próbki mają mniej niż 45°C, co istotnie wpływa na wynik. Dla podzbioru z temperaturą trocin ≥65°C: zdarzeniowy 643 próbki, błąd 4,47°C; PI 16 541 próbek, 2,37°C. To nadal nie jest porównanie przy identycznych warunkach, a temperatura trocin nie dowodzi jednakowego zasypu. Wyniki wspierają dalsze badanie PI, nie dowodzą że zawsze jest najlepszy.

## Test prognozy na odłożonych dniach

Uczono prosty model regresji z regularyzacją na oknach z 3–10 grudnia, testowano na 11–15 grudnia. Osobno dla 10, 30 i 60 minut przewidywano zmianę temperatury na podstawie **wyłącznie wcześniejszych danych**: temperatury kotła i jej ostatnich zmian, trzech pozycji klapy, różnic temperatury powrotu i trocin oraz udziału pracy pompy w poprzednich 30 minutach. Każde okno musi mieścić się w jednym dniu, mieć ciągłe pomiary i diagnostykę PI; tym samym trening i test nie dzielą obserwacji wokół północy. Próbki okien w obrębie każdego dnia silnie się nakładają, nie należy traktować ich liczby jako niezależnych eksperymentów. Do porównania użyto prognozy „temperatura pozostanie taka sama”.

| Horyzont | Testowe okna | MAE stałej temperatury | MAE modelu | 95. percentyl błędu modelu |
|---|---:|---:|---:|---:|
| 10 min | 5 642 | 2,03°C | 1,77°C | 4,61°C |
| 30 min | 5 137 | 3,52°C | 2,68°C | 6,68°C |
| 60 min | 4 417 | 2,67°C | 2,45°C | 6,47°C |

MAE 30-minutowej prognozy wynosiło od 1,78°C (11.12) do 3,42°C (13.12). Powyższa selekcja używa historycznej informacji o ciągłości i diagnostyce także w horyzoncie prognozy: ocenia zatem tylko wybrane, stabilnie zarejestrowane okresy PI, a nie wszystkie sytuacje w praktyce. Nie jest to test alarmu, skuteczności bezpieczeństwa ani autonomicznego sterownika.

## Wnioski i następny etap

1. Wynik historyczny nie jest dowodem przyczynowym wyższości PI — dostępne okresy nie są równoważne.
2. Prognoza z typowych wcześniejszych wartości jest lepsza od stałej w badanym zbiorze, ale duże błędy w ogonie dyskwalifikują traktowanie jej jako zweryfikowanego modelu bezpieczeństwa.
3. **Nie przeprowadzono jeszcze wiarygodnej symulacji kontrfaktycznej regulatorów**: dane historyczne to praca w zamkniętej pętli, nie mamy pomiaru strumienia paliwa ani wszystkich zakłóceń. Bez identyfikacji wpływu zmiany powietrza i walidacji modelu przy różnych sterowaniach taka symulacja mogłaby fałszywie wskazywać zwycięzcę.
4. Następny etap: dobrać porównywalne okresy obciążenia, przeanalizować reakcje na naturalne zmiany położenia klapy, zbudować kilka modeli o różnej dynamice i przedziałach niepewności; walidować ich wielokrokowe zachowanie na odłożonych dniach, także po zmianie regulatora. Dopiero jeśli modele wiarygodnie odtwarzają reakcje i ograniczenia, porównywać obecne PI, PI z innym filtrowaniem i inne wersje w symulacji dla tych samych zakłóceń.
5. Nie modyfikowano oprogramowania centrali ani nastaw, nie zaproponowano prób fizycznych ani wyłączania zabezpieczeń. Przed wdrożeniem wymagane niezależne zabezpieczenia i bezpieczne testowanie z osobą odpowiedzialną za instalację.

Powtarzalne narzędzie: `narzedzia/analiza-regulacji/analiza.py`, Python 3.9+ z `numpy`; ścieżki do własnych plików należy podać jako dwa argumenty. Testy `test_analiza.py` nie wymagają danych użytkownika. Źródła metodologiczne: https://skoge.folk.ntnu.no/prost/proceedings/ifac2002/data/content/01625/1625.pdf (identyfikacja w pętli zamkniętej), https://oulurepo.oulu.fi/server/api/core/bitstreams/c653875e-3c78-4de2-9cbb-ba9be035951a/content (wpływ błędu modelu na sterowanie predykcyjne; obiekt inny niż analizowany kocioł).

## Kolejny etap: replay dynamiczny i naturalne ruchy klapy

Zbudowano osobny, jednominutowy model liniowy zmian temperatury z opóźnionymi pozycjami klapy (0, 10, 30 i 60 minut), poprzednim trendem temperatury, powrotem, trocinami i stanem pompy. Trening: 7 072 par minutowych z 3–10.12, 26 ciągłych fragmentów. Badanie: 11–15.12, 383 okna; początek okna co 10 minut. Całe okno było w jednym dniu i w ciągłym fragmencie z diagnostyką PI. Okna nadal się nakładają, nie są niezależne.

To **replay z wiedzą o przyszłości**: w kolejnych minutach model otrzymuje faktycznie zarejestrowane w przyszłości pozycje klapy, temperatury powrotu i trocin oraz stan pompy, ale nie rzeczywistą przyszłą temperaturę kotła. Dlatego wynik nie jest predykcją online ani symulacją wpływu nowego regulatora. W porównaniu zastosowano na tych samych oknach prostą prognozę stałej temperatury.

| Horyzont | MAE replayu | MAE stałej temperatury | 95. percentyl błędu replayu |
|---|---:|---:|---:|
| 10 min | 1,68°C | 2,00°C | 4,15°C |
| 30 min | 3,39°C | 3,48°C | 7,92°C |
| 60 min | 4,08°C | 2,68°C | 10,91°C |

Przy 60 minutach nawet z informacją o przyszłych zmiennych pomocniczych replay wypada gorzej od utrzymania ostatniej temperatury — we wszystkich pięciu badanych dniach. To inny eksperyment niż bezpośrednia prognoza 60-minutowa z pierwszej sekcji; wyniki nie są sprzeczne, bo model, horyzont, selekcja i próbki są różne. Wniosek: **tego modelu nie można użyć jako wiarygodnego wirtualnego pieca do oceny nowych regulatorów**.

Dodatkowo poszukano możliwie izolowanych, naturalnych ruchów klapy: zmiana co najmniej 10°; klapa i syberek bez zmian przez 15 min przed i 30 min po, niezmieniona ostatnia znana zadana, ciągły fragment PI. W długich ciągłych fragmentach wyszły tylko **dwa otwarcia i jedno zamknięcie**, wszystkie 10.12. Po otwarciach temperatura po 30 min zmieniła się o +1,0 i +2,3°C; po zamknięciu o −0,5°C. To nie jest dowód reakcji na klapę: wybór zdarzeń, zwrotne sterowanie, paliwo i pompa zakłócają porównanie. Sama mała liczba oznacza, że nie można oszacować niezawodnego opóźnienia i wzmocnienia z tych izolowanych zdarzeń. Nie sugeruje się wywoływania takich zdarzeń na pracującym piecu.

Wykonano 100-krotny bootstrap blokami dni treningowych jako test wrażliwości estymacji, a nie przedział przyczynowy. Współczynniki opóźnień klapy mają mieszane znaki i mogą zależeć od współliniowości oraz pętli sprzężenia zwrotnego; nie wolno interpretować ich jako wpływu fizycznego ani dobierać z nich nastaw.

Kody: `dynamika.py` i `zdarzenia.py` w `narzedzia/analiza-regulacji/`; oba korzystają z tych samych lokalnych danych i nie wysyłają poleceń do centrali. Cztery testy jednostkowe obejmują selekcję danych i podstawowe własności replayu. Wyniki nie zostały wykorzystane do wgrania zmian lub testów fizycznych.

### Kontrola wpływu fazy pompy na odczyt (opisowa)

W tych samych odłożonych ciągłych fragmentach PI policzono różnicę temperatury kotła pomiędzy kolejnymi minutowymi próbkami: dla 272 przejść 0→1 pompy mediana wyniosła +0,5°C, dla 270 przejść 1→0 −0,2°C, a dla 5 240 par bez zmiany stanu 0,0°C. Odsetek zmian bezwzględnych większych niż 1°C wyniósł odpowiednio 7,4%, 0% i 0,6%. Chodzi o stany w próbkach, a nie precyzyjnie zmierzony moment przełączenia, ani kontrolowany eksperyment. Wynik wspiera hipotezę znaczenia fazy pompy dla sygnału; nie dowodzi osobno artefaktu czujnika i zmian temperatury wody. Przy dalszej identyfikacji należy uwzględnić czas od impulsu pompy zamiast reagować na każdą zmianę pomiaru jako na zmianę spalania.

## Kolejny eksperyment: faza pompy i sprawdzenie poza okresem PI

Rozszerzono poprzedni model jednominutowy o wcześniejsze stany pompy (1, 2, 4, 8, 15, 30 minut) i czas trwania obecnej fazy, ograniczony do 30 minut. Dane treningowe (7 072 par z 3–10.12), 383 okna testowe (11–15.12) i pozostałe cechy są takie same jak w powyższym replayu. Oba modele symulują kolejne minuty, ale korzystają z **rzeczywistych przyszłych danych pomocniczych**: klapy, pompy, powrotu i trocin. Tym samym jest to test odtwarzania historii przy znanych wejściach, nie prognoza dostępna w przyszłości i nie symulacja innego regulatora.

| Horyzont | Model poprzedni MAE | Model z fazą pompy MAE | Stała temperatura MAE | Model z pompą: 95. percentyl błędu |
|---|---:|---:|---:|---:|
| 10 min | 1,68°C | 1,44°C | 2,00°C | 3,76°C |
| 30 min | 3,39°C | 2,78°C | 3,48°C | 6,17°C |
| 60 min | 4,08°C | 2,84°C | 2,68°C | 6,53°C |

Włączenie cech pompy zmniejszyło MAE w każdym z pięciu odłożonych dni i każdym z trzech horyzontów. Przy 60 minutach model nadal wypadł nieco gorzej od ostatniej temperatury; w poszczególnych dniach bywał zarówno lepszy, jak i gorszy. Orientacyjny bootstrap blokami pięciu dni dla różnicy MAE (poprzedni minus z pompą) dał zakres percentyli 5–95%: 0,176–0,294°C po 10 min, 0,522–0,696°C po 30 min i 1,070–1,434°C po 60 min. **To tylko wrażliwość wyniku na pięć dostępnych dni**, a nie gwarancja dla przyszłych warunków, przedział przyczynowy ani dowód bezpiecznego działania.

### Próba uogólnienia na okres bez pól diagnostyki PI

Ten sam model trenowany wyłącznie na danych PI sprawdzono także na wycinkach 15.12 po 19:44 i 16.12 do 05:26 bez pól `zd_*`, zachowując pozostałe kryteria. Wyszło jedynie 28 nakładających się okien, a brak pól nie identyfikuje z pewnością trybu regulatora. Replay nadal korzysta ze znanych przyszłych danych pomocniczych.

| Horyzont | Model z fazą pompy MAE | Stała temperatura MAE | 95. percentyl błędu modelu |
|---|---:|---:|---:|
| 10 min | 1,57°C | 1,78°C | 3,52°C |
| 30 min | 4,20°C | 3,68°C | 7,50°C |
| 60 min | 7,16°C | 6,82°C | 15,96°C |

Model z fazą pompy jest więc obiecujący do **odtwarzania okresów PI**, ale nie przeszło sprawdzenie uogólnienia na ten inny okres przy 30/60 minutach. W szczególności nie ma podstaw do stosowania go jako wirtualnego pieca do oceny nowego regulatora. Duże błędy oraz brak pomiaru paliwa i innych zakłóceń pozostają przeszkodą.

Kody: `pompa.py`, `generalizacja.py`. Sześć testów jednostkowych sprawdza m.in. brak wykorzystania przyszłych obserwacji w cechach i zerowy model replayu. Nie badano rzeczywistego działania pieca w pętli zamkniętej i nie zmieniono centrali.

## Analiza istniejącego PI i przykładowego przeregulowania 15.12

W kodzie dostępnym w repozytorium (`firmware-patch/v3.58.43-mozliwe-wygasanie/src/main_centrala.cpp`) PI już ma: korektę wpływu pompy, EMA (α=0,4), 30-minutowe nachylenie, opcjonalne wyprzedzenie, anty-windup na granicach, próg ruchu 10° oraz co najmniej 5 minut między zleceniami. Regulator zdarzeniowy ma własny minimalny odstęp ruchów. To analiza kodu repozytorium, nie dowód, że centrala ma dokładnie tę wersję. Stan bezpieczeństwa i blokady w centrali pozostają nadrzędne.

Log podaje `wyprzedzenieServo=0` od 5.12 13:36:09 bez późniejszego wpisu do końca dostarczonego logu. Jeśli nie ma nieodnotowanej zmiany, `Tpred=Tf` i trend wyliczany przez PI nie wyprzedza decyzji. W próbkach z 15.12 16:00–17:55 pola `zd_pred` i `zd_tf` są takie same, co jest zgodne z zerowym wyprzedzeniem, ale zbieżność samych pól nie udowadnia pełnej konfiguracji.

Przykładowa sekwencja (odczyty minutowe, nie dokładny czas ruchu):

| 15.12 | Surowa temperatura | `zd_tf` | `zd_v` K/h | Klapa | `zd_u` |
|---|---:|---:|---:|---:|---:|
| 16:50 | 47,3°C | 47,6°C | −13,7 | 77° | 100% |
| 16:55 | 47,8°C | 47,5°C | −8,9 | 81° | 99% |
| 17:00 | 53,8°C | 51,4°C | −2,5 | 66° | 72% |
| 17:05 | 60,8°C | 58,4°C | +11,9 | 9° | 11% |
| 17:10 | 60,5°C | 60,9°C | +27,9 | 0° | 4% |

W tej sekwencji klapa była wysoko otwarta przy niskiej temperaturze, a kilka minut później PI szybko ją przymykał podczas gwałtownego wzrostu. O 17:00 temperatura surowa była powyżej zadanej 52°C, natomiast filtr i 30-minutowy trend wciąż wskazywały poniżej zadanej/spadek. Nie wiadomo z samych tych próbek, jaki był udział zasypu, pompy, opóźnienia spalania lub innych zakłóceń, ani jakie byłyby temperatury przy innym działaniu klapy.

### Niesymulowane obliczenie poglądowe wyprzedzenia

W pokazanym kodzie dla PI efektywny horyzont to `W * min(1, u/0,5)`. Gdyby wyłącznie dla ilustracji, bez zmiany sterowania, policzyć W=10 min z zapisanych wartości: o 17:00 otrzymalibyśmy około `51,4 + (−2,5 × 10/60) = 50,98°C` (u=72%, pełny horyzont); o 17:05 około `58,4 + (11,9 × 2,2/60) = 58,84°C` (u=11%, horyzont 2,2 min). To **nie jest symulacja PI ani propozycja ustawienia 10 minut**: po zmianie sterowania inne byłyby także kolejne obserwacje, pozycje, u, filtrowanie i stan opału. Przykład pokazuje, że samo włączenie wyprzedzenia z wolno reagującym trendem może początkowo wzmocnić błędną ocenę kierunku i wymaga testów.

Kierunki badań offline: ocenić opóźnienie i odporność estymatorów trendu względem fazy pompy, ograniczanie narastania powietrza i niepewność stanu spalania, a następnie porównać je z niezmienionym kodem PI. Mniejsze wahania wykresu nie wystarczą: trzeba oceniać też przeregulowanie, czas poniżej zadanej, ryzyko wygaśnięcia, liczbę ruchów i ograniczenia mechaniczne. Żaden wariant nie został jeszcze zweryfikowany w zamkniętej pętli ani zaproponowany do wdrożenia.

## Test obserwacyjny: czy krótszy trend ostrzega przed wzrostem?

Pytanie brzmiało: czy w historycznych odłożonych danych PI krótki trend temperatury bywał dodatni **zanim** kocioł przekroczył ostatnią znaną z logu zadaną o 5°C? To nie jest symulacja regulatora. Z góry przyjęto wyłącznie do eksperymentu granicę +6°C/h i strefę sygnału temperatura surowa ≥ zadana − 2°C. Sprawdzono: 5-minutowy przyrost surowej temperatury, 5-minutowy przyrost `zd_tf`, 30-minutowy `zd_v` centrali oraz sam warunek strefy bez trendu. Warunek oparty wyłącznie na `zd_v` **nie jest implementacją ani pełnym testem istniejącego regulatora PI** — PI reaguje także na błąd temperatury, nie tylko na znak trendu.

Dobór danych: ciągłe fragmenty PI, ostatni zapisany tryb serwa AUTO, ważna temperatura i `zd_*`, niezmieniona znana zadana, bieżąca temperatura w zakresie zadana −5°C do zadana +1°C. Próbki są wybierane również na podstawie późniejszej ciągłości i diagnostyki PI; wynik nie uogólnia się automatycznie na stany awarii, inne tryby, ani brak danych. Okresy treningowe 3–10.12 i odłożone testowe 11–15.12. Progi nie są nastawami do wgrania i nie zostały tu optymalizowane.

### Minuty obserwacyjne (test: 3 176 nakładających się okien)

Za wynik pozytywny przyjęto przekroczenie ≥ zadana+5°C w dowolnej kolejnej minucie w ciągu 20 minut. „Fałszywy” znaczy, że w tym horyzoncie taki próg nie wystąpił — nie znaczy, że ograniczenie powietrza było fizycznie niepotrzebne.

| Sygnał w danej minucie | Liczba sygnałów | Z nich poprzedzały przekroczenie w 20 min | Odsetek z 154 pozytywnych okien z sygnałem |
|---|---:|---:|---:|
| Strefa bez trendu | 1 752 | 96 (5,5%) | 62,3% |
| Surowy przyrost 5 min | 598 | 41 (6,9%) | 26,6% |
| Przyrost `zd_tf` 5 min | 584 | 34 (5,8%) | 22,1% |
| `zd_v` 30 min jako samodzielny test | 558 | 1 (0,2%) | 0,6% |

Okna nakładają się minuta po minucie — to nie są niezależne przypadki ani prawdopodobieństwo skuteczności przyszłego sterowania. Dużo sygnałów bez przekroczenia może oznaczać nieprzydatność progu, ale też inne działanie sterownika lub zakłóceń.

### Epizody

Dodatkowo zgrupowano przekroczenia zadana+5°C: maksymalnie jedno zdarzenie w 90 minut, ciągły pomiar i stała zadana, co najmniej jedna kwalifikująca się minuta w poprzedzających 20 minutach. Na odłożonych danych powstało **8 kwalifikujących się epizodów**, nie wszystkie możliwe sytuacje na piecu. Przynajmniej jeden sygnał 5-minutowego trendu surowego był w poprzedzających 20 minutach przy 8/8 epizodów (mediana wyprzedzenia 7 minut); trendu 5-minutowego `zd_tf` przy 7/8 (mediana 7 minut); osobnego warunku 30-minutowego `zd_v ≥ 6` przy 0/8. Sama strefa temperatury występowała przy 8/8 (mediana 18 minut), ale generowała wiele sygnałów bez przekroczenia w najbliższych 20 minutach. Na starszych danych odpowiednio 7/10, 4/10, 1/10 i 10/10. Dobór epizodów zależy od progu, 90-minutowego grupowania i dostępności diagnostyki; wynik 8/8 nie gwarantuje wykrycia nowych zdarzeń.

Wniosek: krótki trend może mieć wartość jako **sygnał do dalszego badania**, ale sam ustalony tu próg bardzo często występował bez późniejszego przekroczenia i nie stanowi bezpiecznej decyzji o zmianie klapy. Dane nie mówią, czy reakcja na ten sygnał rzeczywiście zmniejszyłaby przeregulowanie lub spowodowałaby niedogrzanie/wygaszenie. Potrzebne testy łączące fazę pompy, stan paliwa i ograniczenia oraz wiarygodny model przyczynowy; bez takiego modelu nie rekomenduje się nastaw ani wgrania.

Odtwarzalny program: `trendy.py`; osiem testów jednostkowych obejmuje między innymi brak korzystania z przyszłości przez funkcję sygnału. Nie przeprowadzono testu na kotle i nie zmieniono centrali.
