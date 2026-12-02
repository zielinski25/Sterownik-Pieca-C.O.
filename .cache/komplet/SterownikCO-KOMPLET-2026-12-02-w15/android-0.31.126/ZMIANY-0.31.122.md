# Android 0.31.122 — regulator na wykresie: celownik, kierunek ruchu, kreski pompy, prognoza vs rzeczywistość, analiza (01.12.2026)

Bez zmian w centrali (3.58.33 wystarcza). Makieta, którą zatwierdził użytkownik: `narzedzia/symulator-wykresu-regulatora/propozycja.html`.

## Wykres (ChartEngine)
- **Celownik „dokąd zmierza”** (`regAimW`): jedna strzałka od ostatniej próbki (Tf — z tego regulator liczy trend)
  do prognozy za `wyprzedzenieServo` min. Oś czasu wydłużona o te minuty, strefa za ostatnią próbką przyciemniona
  z podpisem „za N min”, etykiety przyszłych godzin bledsze. Kolor = werdykt względem pasma zadana ± histereza:
  zielony w paśmie („celuje w pasmo — bez ruchu”), pomarańczowy nad („celuje za wysoko → domknie”), niebieski pod
  („celuje za nisko → otworzy”); bez pasma — kolor serii Oczekiwana. Przy grocie wartość prognozy.
- **▲ / ▼ kierunek ruchu serw** w znacznikach „Ruchy reg.”: centrala wysyła tylko `zd_ruch:1`, kierunek liczymy
  z różnicy pozycji klapa+syberek między sąsiednimi próbkami (`regMoveDirection`, próbka poprzednia, a gdy bez zmiany —
  następna; przerwa > 3 min = kierunek nieznany → ▲ jak dawniej). Dymek: „▲ OTWARCIE” / „▼ DOMKNIĘCIE”.
- **Kreseczki załączeń pompy** u dołu (`pumpTicks`): minuty z `pumpOn`, gdy seria Pompa nie jest rysowana i okno ≤ 48 h.
  Po nich czujnik kotła jest „świeży” — tu ocenia się poprawkę regulatora.
- **Prognoza vs rzeczywistość** (`predShiftW`): seria `zd_pred` rysowana w chwili, której dotyczy (t + W), z ogonem
  w przyszłość; kursor i dymek podążają za przesunięciem. Przesunięcie o AKTUALNE wyprzedzenie (centrala nie zapisuje W
  w próbce — kandydat na `zd_w` w 3.58.34).
- Gesty (tap/drag kursora) mapują X tylko na część osi z danymi (`dataFrac`), więc wydłużenie osi nie psuje trafiania w próbki.
- Dymek: „Oczekiwana (na GG:MM)” — której godziny dotyczy prognoza.

## Narzędzia wykresu
Trzy nowe przełączniki (zapisywane w preferencjach): celownik (domyślnie WŁ), kreseczki pompy (WŁ),
prognoza vs rzeczywistość (WYŁ).

## Arkusz Analiza
Sekcja „Regulator — czy ma rację” (gdy w zakresie są próbki 3.58.33 i status podał zadaną/histerezę):
- **czas w paśmie** — % minut z Ogrz. w zadana ± histereza (≥ 60 % dobrze, < 30 % źle),
- **błąd prognozy po W min** — średni |Oczekiwana(t) − Ogrz.(t+W)|, dopasowanie ±90 s (≤ 1,5 °C dobrze, > 3 °C przesadza),
- **ruchy · pod prąd** — liczba ruchów, ▲/▼, ile „pod prąd” (domknięcie przy czujniku pod pasmem lub otwarcie nad),
- jedno zdanie werdyktu (trzyma pasmo / skróć wyprzedzenie / wydłuż odstęp / sprawdź poprawkę / obserwuj).
Logika w `core/RegulatorAnalysis.kt` (czyste funkcje), test `RegulatorAnalysisTest`.

## Budowa
`cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug` → `app\build\outputs\apk\debug\app-debug.apk`.
Testy: `.\gradlew testDebugUnitTest`.

## Poprawki po pierwszym uruchomieniu (16:30)
- **Błąd: po restarcie aplikacji historia traciła dane regulatora.** Pamięć telefonu `TelemetryCache`
  (`historia.tsv.gz`) nie zapisywała pól `zd_*`/`zd_ruch` (0.31.120 zaktualizowało tylko `TelemetryDayCache`).
  Teraz kolumny 19–22 = kocioł wg reg., po filtrze, prognoza, ruch. Nagłówek pliku `-3` — stary plik jest
  odrzucany w całości (jak przy 0.31.90), dane wracają z chmury / dziennego cache rekordów przy pierwszym
  wejściu w wykresy (chwila dłużej, jednorazowo).
- **Jednostki: wszędzie °C, nigdy K** (karta „Regulator teraz”, Analiza, werdykt, makiety HTML) — zasada użytkownika.
