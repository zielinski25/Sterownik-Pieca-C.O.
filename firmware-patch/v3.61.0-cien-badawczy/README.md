# Sześć cieni — v3.61.5 na bazie 3.61.0, prototyp NIE DO WGRYWANIA

## Co zawiera paczka

Projekt badawczy oparto na `main_centrala.cpp` z dostarczonego archiwum 3.61.0 (SHA-256 oryginału `e84ffc1468a51b1b80840db86cafd8c651c1ba713251074e6854e1f778ee8c5c`). To tylko część projektu: archiwum źródłowe 3.61.0 nie zawiera `platformio.ini` i wszystkich bibliotek.

`src/main_centrala.cpp` to szkic integracji, `src/CienTrend.h` obliczenia, `cien-3610.patch` zmiany względem oryginału, `tests/` testy hosta. **To nie jest skompilowany ani sprawdzony firmware: nie wgrywać do pieca.** Nie ma pliku BIN, skryptu instalacji ani komendy wgrywania.

## Zasada działania

Sześć obserwatorów wylicza prognozę, nie wydaje poleceń do serw. Kolejność tablic:

1. trend 5 min, wyprzedzenie 3 min;
2. trend 5 min, wyprzedzenie 5 min;
3. trend 5 min, wyprzedzenie 8 min;
4. trend 10 min, wyprzedzenie 3 min;
5. trend 10 min, wyprzedzenie 5 min;
6. trend 10 min, wyprzedzenie 8 min.

Limit korekty ±2°C. Oprócz predykcji obliczany jest **pojedynczy hipotetyczny krok PI** ze wspólnego rzeczywistego `u`, a nie samodzielny regulator o własnej całce i pozycji serwa. Nie dowodzi, jak zachowałby się piec po zmianie sterowania. Nie zmieniono funkcji `regulatorPiKrok` ani zamierzonych zabezpieczeń. Wersję `FIRMWARE_VERSION` podniesiono do `v3.61.5`; jest to wersja prototypu na bazie 3.61.0, a nie aktualizacja 3.61.4. Numer nie oznacza pomyślnej kompilacji ani sprawdzenia na urządzeniu.

Próbki mają trafić do bocznego ringu w RAM i do Firebase w rekordzie `/piec/telemetry/1m/v1/...`: `cn_pred` to sześć prognoz, `cn_u` sześć hipotetycznych wartości powietrza procent, `null` oznacza brak wyniku. Przy braku internetu lub restarcie dane cieni mogą zginąć, bo **nie są zapisywane do trwałego spoola**. Przy opóźnieniu wynik może nie opisywać aktualnego alarmu. Dane nie są informacją bezpieczeństwa. Funkcjonowanie JSON i Firebase na ESP32 nie zostało zweryfikowane.

Obserwatory tracą ważność po przerwie większej niż 75 sekund lub niepoprawnym wejściu. Pierwsze wyniki trendu wymagają odpowiednio 6 lub 11 prawidłowych próbek; krok u wymaga jeszcze jednej.

## Testy i znane braki

Na komputerze: test C++ pod ASan/UBSan, test prawdziwego fragmentu serializacji tablic JSON (w tym `null`, ujemne, wartości skrajne) i kontrola niezmienionego kroku PI. Nie jest to kompilacja całego firmware, test wydajności, sieci, bufora rzeczywistego systemu, utraty Wi-Fi, restartów, alarmów ani działania na centrali.

Znaleziono oddzielne archiwum pełnego projektu z 13.12 (`SterownikCO-do-sprawdzenia-20261213-094915-943.zip`), ale jego `main_centrala.cpp` pochodzi z 3.61.4, a nie 3.61.0. Nie wiadomo, czy pozostałe pliki są identyczne z używanymi w działającej centrali. Nie wolno tego traktować jako potwierdzenia wersji projektu. Do pełnej budowy potrzebna jest weryfikacja właściwego projektu i bibliotek, a potem przegląd bezpieczeństwa i testy ESP32.

Do zastosowania zmian potrzebny jest kompletny projekt odpowiadający oryginałowi 3.61.0. Przed skopiowaniem plików sprawdź, czy suma SHA-256 jego `src/main_centrala.cpp` jest identyczna z powyższą; zachowaj kopię. Następnie zastąp ten plik wersją z `src/` paczki i dodaj obok `src/CienTrend.h`. Kompilację i wgranie wykonuje użytkownik we własnym projekcie PlatformIO. Nie mieszaj plików projektu 3.61.4 z 3.61.0 bez weryfikacji.
