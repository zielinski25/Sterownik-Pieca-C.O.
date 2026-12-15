# Android 0.31.138 — historia nastaw centrali 3.61.1

Baza: pełny projekt 0.31.137 z Google Drive. Wersja aplikacji podniesiona do 0.31.138.

## Zmiany

- Dziennik nastaw nadal czyta starsze wpisy; dodatkowo rozpoznaje zdarzenia z unikalnym `event_id` i pomija snapshoty startowe w liście zmian.
- Nowe wpisy są sortowane według UTC epoch i prezentują godzinę lokalną telefonu.
- Wiersz wpisu pokazuje wartość poprzednią i nową.
- Ujednolicono procent klapy i syberka do **zakresu roboczego** centrali we wszystkich powierzchniach Androida: szczegółowej i skróconej karcie pulpitu, widżecie, raporcie Telegram oraz bieżącym opisie wykresu. Przykład: przy `katMaxKlapy=81` pozycja 81° pokazuje 100%, tak samo jak arkusz Serwo. Starsze centrale bez pól zakresu zachowują domyślne 0–180° dla klapy i 0–90° dla syberka.
- Widżet odświeża się także po zmianie limitów `katMaxKlapy` / `katMinSyberka`; zapis telemetrii nadal przechowuje poprzednie wartości, a wykres przelicza je według aktualnych nastaw roboczych.

## Kompilacja

Projekt nie został skompilowany w tym środowisku, ponieważ nie ma zainstalowanej Javy. Użytkownik powinien zbudować i sprawdzić APK 0.31.138 lokalnie.
