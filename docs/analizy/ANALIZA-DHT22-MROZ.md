# DHT22 (Zew 2) a mróz — analiza eksportów RTDB 28.11 i 30.11.2026

## Co pokazują dane (boot `088DAD792C609F7D`, centrala 3.58.23)

| chwila | DS18B20 (Zew 1) | DHT22 (Zew 2) | RH | ramki DHT |
|---|---|---|---|---|
| 28.11 01:00–03:03 | −0,8…−1,3 °C | −0,8…−1,3 °C | ~81 % | poprawne |
| 28.11 03:19 → 30.11 11:14 (**56 h**) | −3,7…+1,6 °C | **brak** | zamrożone 80,8 → 74,6 % | 92 % ramek same zera (kod 0, suma kontrolna „zgadza się"), reszta kod 4 NACK / 7 UNDERFLOW / 3 TIMEOUT |
| 30.11 11:15 | **+2,1 °C** | −1,3 °C | 75,7 % | poprawne |
| 30.11 12:00 | +2,7 °C | −0,6 °C | 74,6 % | poprawne |
| 30.11 12:45 | +3,5 °C | −0,1 °C | 72,8 % | poprawne |
| 30.11 13:00 | +3,2 °C | −0,2 °C | 72,1 % | poprawne (co ~10 min pojedynczy kod 4/7) |

Kluczowa obserwacja: po powrocie DHT22 pokazuje przez **1,5 h temperaturę ok. 0 °C (−1,3 → −0,1)**, podczas gdy
DS18B20 kilkadziesiąt centymetrów dalej ma już +2…+3,5 °C. To klasyczne „plateau topnienia": element pomiarowy
siedzi w lodzie/szronie i dopóki lód nie stopnieje, jego temperatura nie przekroczy 0 °C. Czujnik padł przy
−1,3 °C / 81 % RH (punkt rosy ≈ −4 °C — wystarczy, że obudowa czujnika wychłodzi się przez wypromieniowanie
w nocy 3 K poniżej powietrza, i osadza się szron), a wrócił dopiero, gdy powietrze miało +2 °C i lód zaczął
puszczać.

## Dlaczego DHT22 zachowuje się tak przy szronie (źródła)

* Element wilgotności DHT22/AM2302 to kondensator z polimerowym dielektrykiem — po nasiąknięciu / skropleniu
  wskazania dryfują i czujnik wraca do normy dopiero po wyschnięciu; producent (ASAIR) zaleca „recovery":
  suszenie 50–65 °C przy <10 % RH kilka godzin, potem nawilżanie 20–30 °C / >70 % RH. Zaleca też **lakier
  konformalny na padach i PCB**, bo skroplona woda daje „poor contact or short circuit".
* Ramki „same zera z poprawną sumą kontrolną" = mikrokontroler w czujniku odpowiada na handshake, ale jego
  ASIC nie ma pomiaru — typowy objaw zawieszonego/zalanego AM2302; w praktyce pomaga tylko twardy reset
  zasilania czujnika albo wyschnięcie.
* Długi kabel + 3,3 V = krótsze impulsy, częstsze NACK/TIMEOUT; przy zimnie i wilgoci gorzej. Zalecane 5 V na
  czujniku i pull-up 4,7 kΩ przy dłuższych przewodach.
* Żywotność: każda ekspozycja na kondensację skraca życie DHT22; po kilku epizodach przestaje wracać.

## Co z tym zrobić (od najtańszego)

1. **Osłona radiacyjna** (daszek / „Stevenson screen" z talerzyków, albo rurka otwarta od dołu) — czujnik nie
   może „widzieć" nieba ani dostawać deszczu/mżawki. To usuwa główny mechanizm (szron radiacyjny).
2. Lakier konformalny / hydrofobowy na PCB czujnika (nie na siatce elementu!) — eliminuje zwarcia padów.
3. Zasilanie DHT22 z **pinu ESP przez tranzystor** → centrala sama robi hard-reset po N ramkach zerowych.
4. Firmware 3.58.24: wygaszanie RH po ~5 min braku ramek, licznik ramek zerowych, jedno powiadomienie Telegram
   „DHT22 nie odpowiada od HH:MM" i jedno „DHT22 wrócił".
5. Docelowo wymiana na **SHT31/SHT35 (I²C) z wbudowaną grzałką** — grzałka odparowuje szron/skropliny, a
   obudowa z membraną PTFE (wersja SHT31 w puszce) jest odporna na pogodę. BME280 ma lepszą obudowę niż DHT22,
   ale grzałki nie ma.
