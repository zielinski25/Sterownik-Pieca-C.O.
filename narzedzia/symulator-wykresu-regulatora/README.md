# Symulator wykresu regulatora (poglądowy)

Otwórz `index.html` w przeglądarce (razem z `sim.js` w tym samym katalogu) — bez instalacji.

Pokazuje ten sam przebieg kotła i te same decyzje regulatora zdarzeniowego (algorytm 1:1 z centrali
3.58.30–3.58.33: poprawka czujnika, EMA 0,2, regresja 31 min, prognoza `Tf + v·W/60`, histereza,
minimalny odstęp) narysowane na kilka sposobów:

- **A** — jak teraz w aplikacji (prognoza w chwili decyzji),
- **B** — prognoza przesunięta w prawo o wyprzedzenie (porównanie z rzeczywistością),
- **C** — strzałki Tf → prognoza,
- **A + B** razem,
- **E** — słupki błędu prognozy pod wykresem.

Druga strona: `propozycja.html` — makieta telefonu z proponowanym widokiem 0.31.122 (celownik, ▲▼, kreski pompy, włącznik B, karta Analiza).

Suwaki: „teraz”, wyprzedzenie, histereza, odstęp; opcja zmiany wyprzedzenia w trakcie (pułapka
przesuwania B o zapisane vs. aktualne W). Model kotła jest umowny — chodzi o kształt wykresu.
