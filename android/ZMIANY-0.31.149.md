# Android 0.31.149 — stabilny hero po zimnym starcie

- Przy zimnym starcie aplikacja odtwarza migawkę statusu zapisaną przez widżet, jeśli ma najwyżej 2 minuty. Dane są od razu oznaczone jako nieaktualne do czasu świeżego pollingu Firebase.
- Jeśli nie ma świeżej migawki ani pierwszego odczytu Trociniaka, hero pokazuje stan oczekiwania zamiast na chwilę rysować mylący pojedynczy piec.
- Po otrzymaniu pierwszego statusu nadal obowiązuje właściwa reguła: scena Trociniaka tylko gdy odczyt temperatury spełnia próg; przy niskiej lub nieobecnej temperaturze po uzyskaniu statusu wraca oryginalny układ pieca z bojlerem.
- Bez zmian sterowania, nastaw ani firmware.

Dodano test logiki oczekiwania na pierwszy status. `git diff --check` i weryfikacja XML ikon przeszły. Testy Gradle/APK nieuruchomione w środowisku bez JDK.
