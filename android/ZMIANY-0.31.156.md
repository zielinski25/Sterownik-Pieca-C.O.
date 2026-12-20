# Android 0.31.156 — meteo na wykresie do bieżącej chwili

- Seria pogodowa na wykresie nie pokazuje już godzin z przyszłości. Dla wybranego zakresu pobierane są godzinowe wartości Open-Meteo wstecz, od początku zakresu do teraz.
- Punkty meteo są nakładane na tę samą oś czasu co telemetria pieca; zachowane są temperatury, wiatr/porywy, zachmurzenie, wilgotność, opad, dostępne prawdopodobieństwo opadu, ciśnienie i UV.
- Prawdopodobieństwo opadu pozostaje puste, gdy źródło nie zwraca historycznej wartości — nie podstawiamy sztucznego 0%.
- Oś X na krótkim zakresie pokazuje zwarte etykiety HH:mm; daty początku i końca są pod suwakiem.

Dane pogodowe pochodzą z godzinowego modelu Open-Meteo i nie są pomiarami czujników pieca. Wymagane: JDK 17 i Android SDK Platform 35. Kompilacji nie można uruchomić w środowisku bez JDK.
