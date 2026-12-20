# Android 0.31.151 — płynniejsze przewijanie

- Animowane SVG odświeżają klatki maksymalnie 30 razy/s zamiast 60 razy/s.
- Animacja jest zatrzymywana dla ilustracji poza ekranem i wznawiana, gdy wracają do widoku.
- Ogranicza zbędne rysowanie wielu Canvasów podczas przewijania długiego dashboardu; nie zmienia zachowania sterownika ani telemetrii.

Zmianę sprawdzono statycznie oraz `git diff --check`. Nie wykonano builda ani testów Gradle, ponieważ środowisko nie ma JDK; płynność trzeba potwierdzić na telefonie.
