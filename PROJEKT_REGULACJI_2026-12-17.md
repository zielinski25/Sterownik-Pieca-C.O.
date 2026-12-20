# Projekt regulatora — badanie 17.12

## Cel i bezpieczeństwo

Wariant badawczy w oprogramowaniu analitycznym, nie firmware, nie jest gotowy do sterowania piecem. Nie zmieniono centrali, algorytmów zabezpieczeń, sygnalizacji, pompy ani nastaw. Nie ma potwierdzenia, że repozytoryjny firmware jest identyczny z pracującym. Samodzielnie niezależne zabezpieczenia muszą pozostać aktywne. Nie rekomenduje się dziś wgrywania tego wariantu ani nieobserwowanej próby.

## Dane, zastrzeżenia

`akwarium-367be-default-rtdb-12-export (1).json` (1–17.12 09:22 czasu Warszawa) oraz `log_ustawien (6).txt`. Dane prywatne nie są w repozytorium. Wybór na podstawie logu: ostatnia znana zadana 52°C, trybRegSerw=2 i trybSerwa=1, z poprawnym kanałem temperatury i diagnostyką PI; log nie wykazuje wszystkich zmian. Użyto 31 minut historii oraz 10 minut późniejszej diagnostyki dla sprawdzenia wyniku; każdy odstęp 50–70 s, fragment w obrębie jednego dnia. Okna minutowe silnie się nakładają, przez co liczby w tabeli nie są niezależnymi zdarzeniami. Ta selekcja ex post pomija brak danych, awarie i zmianę trybu. Okresy 11–15 i 16–17 były już przeglądane: to eksploracja, nie niezależny ostateczny test. `zd_tf` zawiera rzeczywistą korekcję pompy; wynik porównania do późniejszego czujnika nie jest dowodem lepszego stanu wody kotła.

## Projekt wariantu do badań (nie uruchamiać jako sterowania)

Użyć ostatnich 11 wartości `zd_tf` (ostatnie 10 minut), obliczyć nachylenie metodą najmniejszych kwadratów w K/h. Wyłącznie w PI obliczyć eksperymentalnie `Tpred = Tf + clamp(v10 * W * min(1,u/0.5)/60, -2,+2)`, gdzie W=5 min, u w zakresie 0–1. Pozostałe części istniejącego PI bez zmian: Kp 0,080, Ti 30 min, dotychczasowa korekta pompy, geometryczne mapowanie u, limit skoku 10°, odstęp 5 min, anty-windup i wszystkie bramki. Jest to specyfikacja obliczenia, nie implementacja firmware. Granica ±2°C i W=5 zostały dobrane jako ograniczony wariant eksperymentalny, nie wartości bezpieczne potwierdzone dla tego kotła. Jeśli okresy próbek mają luki, czujnik jest nieprawidłowy lub po restarcie brakuje 11 ważnych pomiarów, nie korzystać z tego wariantu; dopiero osobno zaprojektować bezpieczny powrót. Nie używać tej prognozy do blokowania zabezpieczeń. Wdrożenie powinno najpierw obliczać ją wyłącznie w cieniu, bez wpływu na serwa, i wskazywać stan jakości, w tym rozruch, alarm i brak próbki.

## Ocena historycznej prognozy, nie symulacja sterowania

Porównano archiwalny `zd_pred`, brak wyprzedzenia `zd_tf`, wariant z 30-min trendem i stałym W=5, oraz 10-min trend W=5 z limitem ±2°C. Wszystkie używają faktycznej historycznej trajektorii i faktycznych stanów, na które wpłynął istniejący regulator. Cel: przyszły odczyt surowej temperatury za 5 min. Mniejszy błąd tego zadania sam w sobie nie dowodzi lepszej regulacji. Odczyty przyszłe nigdy nie służą do wyznaczenia sygnału bieżącego, ale używane są w ocenie i selekcji ciągłości.

| Okres / n okien | Zapisany MAE 5 min | Bez wyprzedzenia | Trend 30 min W5 | Trend 10 min W5 ±2°C |
|---|---:|---:|---:|---:|
| 08–10.12 / 3345 | 0,890 | 0,890 | 0,928 | 0,933 |
| 11–15.12 / 5676 | 1,493 | 1,493 | 1,762 | 1,372 |
| 16–17.12 / 1390 | 1,991 | 1,544 | 1,947 | 1,544 |

Dla 16–17.12 podczas spadku >=0,5°C w ostatnich 5 minutach MAE wynosi odpowiednio 1,976 / 1,556 / 1,937 / 1,263°C. Podczas wzrostu >=0,5°C odpowiednio 2,268 / 1,777 / 2,211 / 1,960°C. Krótki trend pomagał w podzbiorze spadków, ale przegrywał z brakiem wyprzedzenia przy wzrostach. To selekcja obserwacyjna, nie test skutku zmiany klapy. W zapisie 17.12 05:40: surowy 51,0°C, Tf 51,3°C, zd_pred 52,0°C; szybki trend dawałby 50,96°C. Po 5 minutach odczyt wynosił 50,0°C, po 10 minutach 48,3°C. Sam przykład nie oznacza, że przy wdrożeniu powtórzyłaby się ta sama trajektoria.

## Zamknięta pętla — modele sztuczne

`symulacja_syntetyczna.py` uruchamia dwa uproszczone warianty PI: trend 30 min i trend 10 min ograniczony do ±2°C. Porównuje identyczne zakłócenia dla 108 kombinacji arbitralnie wybranych opóźnień 3/10/18 min, bezwładności 15/35/60 min, wzmocnienia 8/16/24 i artefaktu pompy 0/1,5°C oraz dwóch faz. Regulator zawiera uproszczone mapowanie geometrii, anty-windup i ograniczenia ruchu; nie odtwarza całej centrali, korekty pompy, blokad, spalania ani bezpieczeństwa. Model obiektu nie został zidentyfikowany ani zwalidowany na kotle użytkownika. Liczby są odpowiedzią WYMYŚLONYCH modeli, nie prognozą temperatury pieca.

| Metryka po rozgrzaniu (10 h na model) | 30 min | 10 min ±2°C |
|---|---:|---:|
| Mediana MAE | 1,398°C | 1,365°C |
| Najwyższe maksimum z modeli | 56,527°C | 56,705°C |
| Najniższe minimum z modeli | 44,837°C | 45,865°C |
| Mediana liczby ruchów (w tym rozgrzewanie) | 36,5 | 36 |

Krótki wariant miał mniejsze MAE w 90 ze 108 modeli, większe w 18, większe maksimum w 19, więcej ruchów w 27. To nie są prawdopodobieństwa dla kotła. Zakres i konstrukcja tych modeli narzucają wynik i nie dają gwarancji bezpieczeństwa.

## Kolejny etap

Potwierdzić wersję firmware, konfigurację i położenie / kontakt czujników. Sprawdzić kod bezpieczeństwa na rzeczywiście używanej wersji. Przeprowadzić diagnostykę w cieniu: zalogować oba trendy, obie prognozy, hipotetyczne żądanie u, rzeczywiste u, klapę, syberek, pompę i wszystkie bramki wraz z flagami danych; wariant eksperymentalny nie może wysyłać żadnych poleceń. Dopiero po weryfikacji niezależnych zabezpieczeń, testach hostowych i docelowych oraz przeglądzie instalacji można planować nadzorowaną próbę. Przy nowym trybie potrzebny natychmiastowy powrót do dotychczasowego PI i jasno opisane warunki awaryjne zgodne z instrukcją kotła; próg temperatury bezpieczeństwa nie może pochodzić ze statystycznej analizy danych.

Źródła: https://controlguru.com/using-signal-filters-in-our-pid-loop/ (filtracja tłumi szum, ale wnosi opóźnienie); https://www.mathworks.com/help/simulink/slref/anti-windup-control-using-a-pid-controller.html (ograniczenia aktuatora i anty-windup); https://www.uponor.com/getmedia/5e11945c-5496-4d3a-9de8-e89262319743/up36-manual.pdf?sitename=UK (znaczenie przepływu koło czujnika w danej konfiguracji hydronicznej; nie jest dowodem przyczyny w tej instalacji).

Uruchomienie przy zainstalowanym Pythonie i numpy: `python narzedzia/analiza-regulacji/projekt_trendu.py <eksport.json> <log.txt>` oraz `python narzedzia/analiza-regulacji/symulacja_syntetyczna.py`. Testy: `python -m unittest discover -s narzedzia/analiza-regulacji -p 'test*.py' -v` — 13 testów przeszło 17.12 w środowisku analizy.

## Kontynuacja — niezależny cień offline

Na Dysku znajdowała się paczka źródła 3.61.4 NVS-guard, zawierająca plik C++ i poprawkę, a nie pełny projekt. Starszy dostarczony status podaje `v3.61.1`; nie potwierdza wersji uruchomionej 17.12. W źródle 3.61.4 sprawdzono zgodność głównych wzorów PI i mapowania z użytymi w analizie. Nie uznaje się przez to automatycznie tego pliku za aktualny działający firmware.

Narzędzie `cien_offline.py` bierze bieżący i poprzedni zarejestrowany stan, wylicza dwa hipotetyczne pojedyncze kroki — PI z zapisaną predykcją i PI z trendem 10 min — ze wspólnego poprzedniego `zd_u`, nie steruje niczym. Wymaga 12 ciągłych punktów i diagnostyki PI, odrzuca przerwy >70 s, przeskok zegara `mono` wstecz i stosuje tę samą selekcję logu co `projekt_trendu.py`. Wzór przyjmuje stale Kp=80, Ti=30, zadana 52°C, klapa max=81 i syberek min=0. Dopasowanie do bieżącego `zd_u` jest tylko kontrolą przybliżenia; `zd_u` jest skwantowane do 1 punktu procentowego, predykcja do 0,1°C, a próbki mogą być przesunięte względem kroku regulatora. Program nie odtwarza blokad, ruchu silników, czasu od ruchu, bieżącej całki alternatywnego regulatora ani nie liczy zamkniętej pętli.

Dla 15.12 12:17–19:44 (435 próbek) mediana / p90 bezwzględnej różnicy odtworzonego zwykłego kroku od `zd_u` wynosi 0,31 / 0,80 punktu procentowego; dla 16.12 16:03–17.12 09:09 (978) 0,33 / 0,88 p.p. W drugim okresie różnica eksperyment minus odtworzony zwykły krok miała p10 -1,89, medianę 0,00, p90 +2,14 p.p. (2 odczyty >+5 p.p.; 0 <-5 p.p.). To rozkład hipotetycznych pojedynczych kroków, nie liczba realnych ruchów ani przewidywana poprawa. Np. o 05:40: 51,0°C, klapa 38°, zarejestrowane u=67%; dla wspólnego poprzedniego stanu zwykły krok ~67,8%, cień ~68,8%. Późniejsza sekwencja nowego regulatora mogłaby być inna, a ruch wymaga również spełnienia progów i bramek.

Do prawdziwego cienia na centrali potrzebne jest potwierdzenie aktualnego projektu, bo źródło 3.61.4 nie jest potwierdzone jako uruchomione. Wynik analizy nie jest paczką do wgrania. Testy analityczne: 15/15 OK (Python, środowisko hosta); nie zbudowano firmware i nie przeprowadzono testów na centrali.

## Sześć cieni porównanych z istniejącej historii

Na życzenie użytkownika uruchomiono offline sześć kombinacji: okno trendu 5 lub 10 min × wyprzedzenie 3, 5 lub 8 min, każda z limitem korekty ±2°C. Porównanie jest na tych samych, silnie nakładających się 1390 oknach z 16–17.12 (warunki i wykluczenia jak poprzednio); nie odtwarza zamkniętej pętli. W kolejności wyprzedzenie 3/5/8 min wyniosło MAE prognozy za 5 min: okno 5 min: **1,312 / 1,290 / 1,319°C**; okno 10 min: **1,480 / 1,544 / 1,652°C**. Zapisana predykcja 1,991°C, samo Tf 1,544°C. Wynik nie wybiera najlepszego regulatora: przyszłość pochodzi z rzeczywistego sterowania, a nie z alternatywnej klapy, próba była oglądana i zawiera zakłócenia od pompy. Ponownie należy sprawdzić zwłaszcza działanie przy wzrostach i maksima temperatury.

Narzędzie `wiele_cieni.py` wykonuje tę analizę na istniejącym eksporcie. Szkic 3.61.0 zawiera sześć cieni, które nie sterują serwami, oraz tablice `cn_pred` i `cn_u` do bocznego ringu 64 próbek w RAM, skąd mogą trafić do Firebase `/piec/telemetry/1m/v1` wraz z bieżącym rekordem; nie są dodane do trwałego formatu lokalnego spoola. Utrata sieci przez więcej niż pojemność ringu lub restart może sprawić, że dodatkowe pola nie dotrą do Firebase, choć podstawowe próbki mogą zostać dosłane osobno. Przed wdrożeniem sprawdzić zachowanie bufora JSON i transportu z większą liczbą pól; szkic nie jest skompilowany ani uruchomiony na ESP32.
