# Android 0.31.140 — Trociniak obok pieca C.O. na pulpicie

- W ilustracji głównego obiegu pulpitu pokazano Trociniak obok pieca C.O.; oba korzystają z istniejących, już wyświetlanych ilustracji SVG, połączonych schematycznym tunelem paleniskowym.
- Pod ilustracją Trociniaka pokazuje się bieżący odczyt z `t_trociny` / `ogrz_trociny`; brak danych wyświetla `—°C`, bez wartości przykładowej.
- Piec C.O. i bojler zachowują dotychczasową ilustrację, odczyty oraz obsługę. Nie zmieniono nastaw, sterowania ani firmware.
- Układ dopasowuje szerokość grafiki do dostępnego miejsca.

Poprzednią próbę połączenia obu urządzeń w jeden szeroki SVG zastąpiono układem Compose z istniejącymi ilustracjami, aby uniknąć problemu renderowania.

Pełny build/test APK wymaga Gradle na Windows z Android SDK i JDK; wynik musi zostać potwierdzony lokalnie.
