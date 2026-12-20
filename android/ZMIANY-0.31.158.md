# Android 0.31.158 — pulpit bez sekcji „Analiza i system”

- Usunięta z pulpitu sekcja **„Analiza i system”** wraz z kartami **WYKRESY** i **zegar / RTC** („oczekiwanie na odczyt RTC”).
- Kafelek WYKRESY dublował dolną nawigację, a karta zegara pokazywała czas telefonu i stan RTC, który jest już opisany w arkuszu „Data i czas”.
- Nic nie zniknęło z zasięgu: **Wykresy** otwiera dolna nawigacja, a **Data i czas (RTC)** są w zakładce **Więcej → Data i czas zegara RTC**.
- Usunięty nieużywany komponent `AnalysisCard` i stała `Dimens.analysisH`.

Zawiera wcześniejsze zmiany z 0.31.157 (płomień w szybie, żar na ruszcie, szybszy render SVG) i 0.31.156 (historia pogody na wykresie kończy się na teraz).
