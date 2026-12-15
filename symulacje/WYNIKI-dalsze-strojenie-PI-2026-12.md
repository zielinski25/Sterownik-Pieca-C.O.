# Dalsze strojenie regulatora PI — telemetria do 11.12.2026

## Wniosek

**Najlepszy uzasadniony kandydat pozostaje: `piKp=80`, `piTi=30 min`, `wyprzedzenieServo=0 min`.** To kandydat do kontrolowanego porównania, nie nastawa, którą należy wprowadzić bez zgody. Dowody są umiarkowane dla wyprzedzenia `0`, słabe–umiarkowane dla Kp/Ti. Nie znalazłem podstaw, by uczciwie ogłosić inny zestaw jako zwycięski.

Nie zmieniano nastaw ani firmware’u.

## Dane i walidacja

Dłuższy eksport ma 14 536 próbek od 01.12 01:00 do 11.12 05:35 czasu lokalnego UTC+1. Krótszy eksport to dokładny podzbiór: 9 992 wspólne znaczniki czasu, zgodne pola temperatur, pozycji serw i stanu. Użyto dłuższego eksportu bez podwójnego liczenia. Zasilanie kotła odczytano z `a[2]`; `a[10]` nie było interpretowane jako temperatura.

## Audyt dziennika nastaw w programie centrali

**Korekta do wcześniejszej odpowiedzi:** powiedziałem, że historia nastaw nie jest w Firebase. To było zbyt ogólne. Nie ma jej w dostarczonym eksporcie telemetrii, ale kod centrali ma osobny zapis Firebase.

W `main_centrala.cpp`:

- od wersji źródłowej **3.58.36 (02.12)** każda udana zmiana przechodząca przez `ustawParametrPieca()` trafia do kolejki, a następnie do `/piec/ustawienia_log/<RRRR-MM-DD>/<GG-MM-SS>-<pole>`; wpis zawiera `ts`, pole, wartość, źródło i wersję firmware;
- `piKp`, `piTi`, `wyprzedzenieServo` i `trybRegSerw` korzystają z tej wspólnej funkcji, więc są przewidziane do zapisu;
- bieżące wartości są też w okresowym `/piec/status`, ale to migawka stanu, nie historia;
- próbki telemetryczne są osobno wysyłane do `/piec/telemetry/1m/v1`. Dostarczone eksporty mają właśnie strukturę rekordów tej telemetrii, nie gałęzi `ustawienia_log` ani `status`.

Zatem **nie da się z samego dostarczonego eksportu Firebase potwierdzić, czy logger działał na fizycznej centrali**. Eksport nie zawiera pola `fw`; wersję działającą w danym czasie trzeba potwierdzić z `/piec/status` albo z wpisu dziennika. Lokalny `log_ustawien (3).txt` jest osobnym źródłem i to z niego wzięto daty podane wcześniej.

Widzę też konkretne ryzyka implementacji, które mogą dawać niepełną historię:

1. Kolejka Firebase jest tylko w RAM i ma 16 miejsc; po zapełnieniu nadpisuje najstarszy wpis. Restart przed wysłaniem również gubi oczekujące wpisy. Licznik pominięć istnieje, ale nie jest publikowany w statusie.
2. Klucz Firebase ma rozdzielczość jednej sekundy. Dwie zmiany tego samego pola w tej samej sekundzie zapiszą pod ten sam klucz i druga może nadpisać pierwszą.
3. `logUstawienBaseline()` zapisuje stan początkowy do lokalnego pliku, ale nie tworzy wpisu bazowego w `/piec/ustawienia_log`.
4. Niektóre przełączenia `TrybSerwa` (np. osobne komendy auto/ręczny/bezpieczny oraz wygaśnięcie ręcznego override) przypisują stan bezpośrednio, poza wspólnym loggerem nastaw. Mogą być widoczne w migawek `/piec/status` lub zwykłych logach, ale niekoniecznie w dzienniku nastaw Firebase.

**Ocena:** logger jest zaimplementowany dla typowych zmian `piKp`, `piTi`, `wyprzedzenieServo` i `trybRegSerw`; dostarczony eksport po prostu nie obejmuje jego ścieżki. Nie mogę jednak potwierdzić wdrożenia na piecu ani kompletności zapisów bez eksportu `/piec/ustawienia_log` i potwierdzenia wersji działającej centrali. Nie poprawiałem kodu.

## Nowy test predykcji trendu

Na 10 393–10 592 próbkach z `zd_tf` i `zd_v` porównałem przewidywanie `zd_tf + zd_v × H/60` z samym `zd_tf`. Celem była średnia z 21 minut wokół chwili `t+H`:

| Horyzont | Bez trendu RMS | Z trendem RMS |
|---:|---:|---:|
| 10 min | 1,54°C | 2,20°C |
| 20 min | 2,12°C | 3,55°C |
| 30 min | 2,26°C | 4,42°C |

Trend pogarszał wynik **każdego dnia 03–11.12**, nie tylko w średniej całego zbioru. To mocny argument za `wyprzedzenieServo=0`. Próbki są zależne czasowo, więc ich liczba nie oznacza tyle samo niezależnych prób.

## Próby symulacji i dlaczego nie wybrały nowych nastaw

- Siatka 1000 wariantów z poprzedniej tury używała zmierzonego `zd_tf`/`zd_v` jako nieruchomego przebiegu. Wskazała mniej ruchów dla słabszego P i wolniejszej całki, ale nie liczyła wpływu nastaw na temperaturę. **Odrzucam ją jako ranking jakości regulacji.**
- Rozszerzony model dopasowano do 119 okien dwugodzinnych. Wspólne dopasowanie dało `tauF≈22 min`, `leak≈0,18`, `b≈0,0052/min`, `c≈0` i RMSE 1,59°C. Gdy narzuciłem `tauF=10`, `22` lub `40 min`, mediana błędu dopasowania okien wyniosła odpowiednio 1,27 / 1,21 / 1,26°C. Podobny błąd dla różnych opóźnień nie rozstrzyga dynamiki procesu; `c≈0` wskazuje, że model nie wyjaśnił wpływu pompy.
- Replay zamkniętej pętli z tym modelem **nie odtworzył temperatury przy rzeczywistych nastawach**: błąd RMSE wyniósł około 12–13°C. Z tego powodu nie wykorzystuję jego rankingu kontrfaktycznego do rekomendacji.

## Nastawy i inny system sterowania

Wcześniejszy replay oraz rzeczywista noc 05/06.12 na `80/30/0` są zgodne co do kierunku: w tej nocy kocioł był w ±3°C przez 96% czasu, w ±2°C przez 86%, a serwa wykonały około 4,8 ruchu/h. To dobry, ale pojedynczy odcinek — warunki spalania nie były kontrolowane. W kolejnych dniach wyniki tego samego zestawu były bardziej zmienne.

Dlatego na dziś rekomenduję **pozostawić jako punkt odniesienia `80/30/0`**, nie zwiększać Kp i nie dodawać wyprzedzenia. Dalsze rozstrzygnięcie Kp/Ti wymaga porównania naprzemiennego w podobnych warunkach albo testu odpowiedzi skokowej. NI opisuje strojenie IMC na modelu procesu z wzmocnieniem, stałą czasową i opóźnieniem; test skokowy służy właśnie do oszacowania tych wielkości [1][2]. Nie należy wymuszać oscylacji kotła tylko po to, by stroić regulator.

Lepszym uzupełnieniem PI niż kolejna korekta nastaw jest **nadzór stanu spalania**: gdy wyjście PI długo jest blisko 100%, a temperatura spada, dalsze otwieranie powietrza nie odzyska ciepła — trzeba sprawdzić paliwo. Firmware w tym repozytorium ma już informacyjne ostrzeżenie „Możliwe wygasanie”; nie zmieniałem jego progu. Przy wyjściu PI blisko minimum i rosnącej temperaturze problemem jest nadmiar ciepła/hydraulika, a nie zbyt małe Kp.

## Źródła

1. [National Instruments — Internal Model Control Autotuning Method](https://www.ni.com/docs/en-US/bundle/labview/page/internal-model-control-autotuning-method.html)
2. [National Instruments — PID Advanced Autotuning VI (opis testu skokowego otwartej pętli)](https://www.ni.com/docs/en-US/bundle/labview-api-ref/page/vi-lib/addons/control/pid/autopid-llb/pid-advanced-autotuning-vi.html)
