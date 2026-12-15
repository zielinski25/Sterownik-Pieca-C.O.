# Android 0.31.145 — Trociniak znika poniżej progu

- Przy temperaturze Trociniaka `≤ 30°C` (oraz bez odczytu) ukrywana jest dodatkowa scena Trociniaka i kanału; pulpit wraca do pierwotnej ilustracji pieca C.O. z bojlerem.
- Scena Trociniaka wraca dopiero powyżej `30°C`; jej animacja nadal reaguje na temperaturę.
- Naprawia przypadek, w którym ilustracja i kanał były rysowane bezwarunkowo, niezależnie od temperatury.
- Bez zmian nastaw, logiki sterowania ani firmware.

Dodano test progu widoczności. Uruchomienie testów/builda APK nadal wymaga JDK i Android SDK.
