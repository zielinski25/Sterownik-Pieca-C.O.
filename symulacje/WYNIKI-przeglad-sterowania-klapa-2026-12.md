# Przegląd możliwości poprawy sterowania klapą — 13.12.2026

## Podsumowanie

Nie ma podstaw, by ogłosić nową parę PI jako „lepszą” dla temperatury kotła. Poprzedni model zamkniętej pętli nie odtwarzał temperatury pomiarowej (RMSE około 12–13°C), a więc jego rankingi nastaw są niewiarygodne. Nie proponuję wprowadzać nastaw na podstawie tych symulacji.

Można natomiast odpowiedzieć częściowo na cel **mniej ruchów klapy**: prosty replay algorytmu PI na prawdziwym `zd_pred` niemal dokładnie odtwarza liczbę znaczników ruchu z telemetrii. Przy niezmienionej, zmierzonej trajektorii większy odstęp między poleceniami lub większy próg ruchu wyraźnie zmniejsza liczbę komend. To test wpływu na aktywność serwa — **nie dowód zachowania temperatury ani spalania przy nowych nastawach**.

Nie zmieniano firmware’u ani nastaw pieca.

## Co mówią źródła

1. **National Instruments — IMC autotuning.** Strojenie PI metodą IMC zakłada przybliżony model procesu z wzmocnieniem, stałą czasową i opóźnieniem. Metoda wymaga więc wiarygodnej identyfikacji obiektu; sam wzór strojenia nie naprawi złego modelu. [Dokumentacja NI](https://www.ni.com/docs/en-US/bundle/labview/page/internal-model-control-autotuning-method.html)
2. **U.S. Department of Energy — spalanie w kotłach.** Nadmiar powietrza zwiększa straty kominowe, a niedobór sprzyja niezupełnemu spalaniu, sadzy i CO. DOE wskazuje analizę O₂/CO₂ spalin jako podstawę oceny nadmiaru powietrza i opisuje O₂-trim przy zmiennym paliwie. Arkusz dotyczy głównie kotłów przemysłowych; jego wartości liczbowe **nie są nastawami dla tego kotła na paliwo stałe**. [DOE, Steam Tip Sheet #4](https://www.energy.gov/sites/prod/files/2014/05/f16/steam4_boiler_efficiency.pdf)
3. **Badania biomasy i drewna.** Prace nad biomasą opisują potrzebę odróżniania pętli temperatury wody od regulacji jakości spalania; do oceny spalania wykorzystują m.in. O₂ i CO, bo sama temperatura nie jest pełną miarą składu spalin. To kierunek pomiarowy, nie gotowy algorytm do wgrania w ten sterownik. [Badanie kotłów na biomasę, *Processes* (2021)](https://www.mdpi.com/2227-9717/9/11/2030) · [Brookhaven/DOE, AIMS (2023)](https://www.osti.gov/servlets/purl/2437739)
4. **National Instruments — ograniczenia wyjścia i anti-windup.** Regulator powinien uwzględniać ograniczenia wyjścia i zachowanie całki przy nasyceniu. W analizowanym firmware jest już warunkowe ograniczenie całkowania na granicach wyjścia; nie widzę podstaw, by przypisać częste ruchy prostemu „rozkręcaniu się całki”. [Dokumentacja NI: implementacja PID](https://www.ni.com/docs/en-US/bundle/labview/page/implementing-the-pid-algorithm-with-the-pid-vis.html)

Wniosek z literatury: przy sterowaniu samą temperaturą wody regulator widzi łączny efekt powietrza, zmiennej porcji/ jakości paliwa i odbioru ciepła. Lepszy algorytm matematyczny może ograniczyć ruchy, ale **nie rozpozna pewnie dobrej jakości spalania bez właściwego pomiaru spalin**. Dodanie sond O₂/CO wymaga projektu, doboru czujników i weryfikacji przez instalatora; nie jest bezpieczną „zmianą nastawy”.

## Replay ruchów na nowej telemetrii

Wejście: nowy eksport RTDB, próbki od końca planowanego czyszczenia, **12.12 10:50–13.12 14:52 czasu lokalnego**. To 1 679 próbek, około 28,0 h; `zd_pred` z pomiaru i `zd_u` z telemetrii. Stan z eksportu `/piec/status`: tryb PI, zadana 52°C, `piKp=80`, `piTi=30`, wyprzedzenie 0, `katMaxKlapy=180`, `katMinSyberka=0`.

| Wariant | Polecenia w replayu | Średnio/h | Różnica względem 80/30/10°/5 min |
|---|---:|---:|---:|
| Aktualne 80/30, próg 10°, odstęp 5 min | 227 | 8,10 | — |
| Kp 60 / Ti 30 | 210 | 7,49 | −8% |
| Kp 60 / Ti 45 | 201 | 7,17 | −12% |
| Kp 80 / Ti 60 | 225 | 8,03 | −1% |
| Odstęp 10 min | 145 | 5,17 | −36% |
| Próg 20° | 172 | 6,14 | −24% |
| Próg 20° + odstęp 10 min | 121 | 4,32 | −47% |

Rzeczywista telemetria miała 229 znaczników `zd_ruch`, czyli 8,17/h. Odtworzenie aktualnego algorytmu daje 227 poleceń, 8,10/h. Bliskie dopasowanie jest kontrolą implementacji replayu. W źródle PI minimum między poleceniami wynosi 5 minut; `minOdstepServo=15` dotyczy innego trybu.

**Granica wniosku:** replay podaje tym samym algorytmom ten sam rzeczywisty przebieg `zd_pred`. Nie liczy, jak temperatura zmieniłaby się po ograniczeniu ruchów. Dlatego wynik „5,17/h” dla odstępu 10 min oznacza tylko prognozowany spadek liczby poleceń na *tej samej historycznej trajektorii*. Nie ocenia odchylenia temperatury, bezpieczeństwa ani emisji. Większy odstęp/prog może oznaczać wolniejszą reakcję na rzeczywistą zmianę spalania.

Skrypt jest powtarzalny: `symulacje/replay_ruchy_pi.py <eksport.json>`. W domyślnym zakresie wyłącza planowane czyszczenie przez start 12.12 10:50.

## Co bym uznał za sensowny następny test

- Jeśli priorytetem jest **mniej ruchów**, potraktować odstęp 10 min albo próg 20° wyłącznie jako kandydatów do kontrolowanego porównania, nie gotową rekomendację. Porównywać w podobnych fazach spalania i z zapisem temperatury, `zd_pred`, `zd_u`, faktycznych pozycji oraz znaczników ruchu; nie wymuszać cykli ani nie zostawiać testu bez nadzoru.
- Jeśli priorytetem jest **lepsza regulacja temperatury**, najpierw potrzeba dłuższych, ciągłych danych obejmujących podobne zasypy/obciążenie, a następnie modelu zweryfikowanego na osobnym okresie. Dopiero model, który odtwarza temperaturę pod aktualnymi nastawami, nadaje się do porównania nastaw kontrfaktycznych.
- Jeśli priorytetem jest **jakość i bezpieczeństwo spalania**, potrzebna jest analiza spalin zgodnie z dokumentacją producenta (co najmniej profesjonalny pomiar O₂ i CO); nie wolno optymalizować powietrza wyłącznie pod temperaturę wody.

Na tę chwilę pozostawiłbym 80/30/0 jako bazę i **nie zmieniał niczego w ciemno**. Dane wskazują na możliwość ograniczenia samej częstości poleceń, ale nie rozstrzygają jeszcze, jaki wariant zachowa lub poprawi temperaturę kotła.
