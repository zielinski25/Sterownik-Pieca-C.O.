# Android 0.31.139 — wizualizacja Trociniaka obok pieca C.O.

## Pulpit

- Rozszerzono ilustrację głównego obiegu: obok istniejącego pieca C.O. i bojlera widać Trociniak z zasobnikiem, paleniskiem oraz łącznikiem prowadzącym do paleniska pieca C.O.
- Temperatura podpisana przy Trociniaku jest pobierana z istniejącej telemetrii `ogrz_trociny` / `t_trociny`. Gdy brak odczytu, ilustracja pokazuje `—°C`; nie wstawia przykładowej wartości.
- Zachowano istniejące wartości pieca i bojlera, alarmy i obsługę pulpitu. Grafika jest schematyczna; nie dodano nowego sterowania ani nie zmieniono nastaw czy firmware.
- Szerokość ilustracji dopasowuje się do węższych ekranów.

## Test

- `HeroBoilerTrociniakTest`: sprawdza połączenie obu elementów i tunelu oraz wyświetlanie rzeczywistej temperatury / braku danych.

Pełny build APK i testy Gradle wymagają Android SDK/JDK; nie są tu potwierdzone.
