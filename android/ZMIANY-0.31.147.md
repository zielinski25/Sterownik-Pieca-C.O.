# Android 0.31.147 — zwarty układ hero

- W scenie Trociniaka temperatura kotła i krótki opis są ustawione obok ilustracji zamiast nad nią; ogranicza to wysokość głównej karty i usuwa dużą pustą przerwę.
- Ilustracja zajmuje 60% szerokości wewnętrznej karty, zachowuje proporcje i animację zależną od telemetrii. Klikalny obszar nastawy pozostaje na piecu C.O.
- Zmniejszono wewnętrzne marginesy karty; stan bez aktywnego Trociniaka zachowuje poprzedni układ pieca z bojlerem.
- Bez zmian sterowania, nastaw ani firmware.

Zmianę layoutu sprawdzono statycznie i `git diff --check`. Build Androida nie był uruchamiany w tym środowisku, bo brakuje JDK.
