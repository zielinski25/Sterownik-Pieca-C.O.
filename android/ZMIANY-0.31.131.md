# Android 0.31.131 — ostrzeżenie „Możliwe wygasanie”

Na podstawie `SterownikCO-Android-0.31.130-PELNY-PROJEKT.zip`.

- Odczyt osobnej flagi `wygasanie`, licznika powtórki `wygasanie_seq` oraz nastaw `dolozU` / `dolozMin` z `/piec/status`.
- Pojedyncze zwykłe powiadomienie Androida na nowe ostrzeżenie i na powtórkę sygnalizowaną przez centralę co 60 min. Oddzielny kanał/ID: bez alarm loop, fullscreen, drzemek, alarmowego dźwięku i interakcji ze sterowaniem.
- Baner na pulpicie wyraźnie odróżniony od alarmów dymu i przegrzania; tekst zaznacza, że to ostrzeżenie, nie potwierdzenie zgaśnięcia.
- Dwie nastawy widoczne w trybie PI: próg powietrza (70–100%, domyślnie 90) i czas warunku (5–240 min, domyślnie 30). Zmiana idzie standardową komendą `ustaw` do NVS centrali.
- Wpisy dziennika nastaw i potwierdzenia komend mają czytelne polskie nazwy.
- Usunięte stare porady w nastawach PI („Wyprzedzenie: przy PI zalecane 10” i „Ti 50–90 spokojniej”); opisy są teraz neutralne, bez sugerowania strojenia w wersji skupionej wyłącznie na ostrzeżeniu.
- Dodane testy parsowania nowego statusu, starszej centrali i zakresów nastaw.

Ta aplikacja nie wnioskuje samodzielnie o wygasaniu z telemetrii; źródłem ostrzeżenia jest flaga centrali. Bez zmian w obsłudze alarmów bezpieczeństwa.
