# SterownikCO Android 0.31.118 — zakres roboczy serw (centrala 3.58.29)

Baza: 0.31.102. `versionCode = 31118`, `versionName = "0.31.118"`

0.31.108 = 0.31.107 + poprawiony test (`internetValueShowsFeelsLikeInDescription` sprawdzał `contains("odcz")`,
a opis „odczyt stabilny" też to zawiera). Kod aplikacji bez zmian.. Zmiana tylko w aplikacji.

0.31.103 nie kompilowała się (kolizja sygnatur JVM `setNetFallback` = setter właściwości `netFallback`);
w 0.31.104 metoda nazywa się `chooseNetFallback()` (jak `chooseOutdoorTileSource()`). Funkcjonalnie bez zmian.

## Co robi
Gdy wybrany czujnik **nie daje odczytu** (BRAK DANYCH) albo **dane centrali są nieaktualne**
(centrala offline / brak świeżego statusu), aplikacja sama podstawia wartość z Open-Meteo:

| kafelek | czujnik | zastępczo z internetu | oznaczenie |
|---|---|---|---|
| Zewnętrzna (Zew 1 · DS18B20 lub Zew 2 · DHT22) | `t_zewn` / `t_zewn_2` | temperatura bieżąca (2 m) | mały **globus** obok wartości, plakietka **PROGNOZA**, opis `Zew 2 brak danych · internet z 12:45` |
| Wilgotność (DHT22) | `wilgotnosc` | wilgotność względna | mały **globus**, plakietka **PROGNOZA**, opis `DHT22 brak danych · internet z 12:45` |
| widżet — pole ZEWN. | jw. | temperatura bieżąca | etykieta **PROGNOZA** + mała linijka `odcz. -8,2°` (0.31.109) |

Zasady (identyczne dla kafelka i widżetu, pokryte testami):
- zastępowanie tylko gdy prognoza jest świeża (pobranie ≤ 2 h) i ma liczbę — inaczej dalej BRAK DANYCH / NIEAKTUALNE;
- **symulacja na centrali ma pierwszeństwo** — symulowanego czujnika nie zastępujemy;
- prawidłowy odczyt (także `0.0`) nigdy nie jest zastępowany;
- źródło „Pogoda · Open-Meteo" (3) zawsze ma globus — globus = „to jest z internetu, nie pomiar";
- nic z tego nie wpływa na sterowanie piecem ani na dane zapisywane do wykresów.

## 0.31.105 — wilgotność „81 % LIVE" mimo martwego DHT22
Centrala po padzie DHT22 **trzyma ostatnią wilgotność** (`poprzedniaWilgotnosc`) i wysyła ją dalej jako zwykłą
liczbę, więc 0.31.104 pokazywała `81 % LIVE` bez globusa. Temperatura z tej samej ramki (`t_zewn_2`) jest
przez centralę wygaszana po 135 s → `null`. Aplikacja używa tego jako sygnału: **Zew 2 bez odczytu = DHT22
nie odpowiada = wilgotność z centrali martwa** → kafelek Wilgotność bierze wartość z internetu (globus,
PROGNOZA, opis `DHT22 nie odpowiada · internet z HH:mm`). Przy wyłączonym Auto: ostatnia wartość, ale
plakietka NIEAKTUALNE i opis `DHT22 nie odpowiada · ostatnia wartość`. Symulacja wilgotności nie zależy od DHT22.
Test: `HumidityTileTest.heldHumidityAfterDhtDeathUsesInternet`.

## 0.31.106 — ilustracja kafelka Zewnętrzna
Duża ilustracja kafelka przy źródle „Pogoda · Open-Meteo" (i przy auto-zastąpieniu) to **ikona pogody
jak w zakładce Pogoda** (słońce / księżyc / chmury / deszcz / śnieg / burza / mgła wg kodu WMO i pory dnia),
a nie globus. Globus zostaje wyłącznie jako mały znacznik obok wartości (= „z internetu"). Usunięto
ilustrację-globus `Ilu.pogoda()`; `artKey` kafelka zawsze `zewn`.

## 0.31.107 — słońce w kafelku i temperatura odczuwalna
- **Animacja słońca w kafelku Zewnętrzna** była odwrotnie niż w zakładce Pogoda: tarcza i promienie obracały
  się wokół osi kolektora słonecznego (19.5, 4.5 — wspólne klasy `sun-spin`/`sun-pulse`), więc słońce
  „tańczyło" wokół promieni. Teraz własne klasy `zw-sun`/`zw-rays` z osią w środku (12, 12): tarcza pulsuje
  w miejscu, promienie krążą wokół niej — identycznie jak hero w zakładce Pogoda.
- **Odczuwalna** w kafelku: gdy wartość jest z internetu, opis (mała czcionka) pokazuje temperaturę
  odczuwalną z Open-Meteo: `odczuwalna -8.2 °C · z 11:49` (źródło Pogoda) lub `Zew 2 brak danych · odcz. -8.2 °C`
  (auto-zastąpienie). Przy działającym czujniku odczuwalnej nie ma (to nie jest pomiar).
  Test: `OutdoorTileSourceTest.internetValueShowsFeelsLikeInDescription`.

## 0.31.109 — widżet: PROGNOZA i odczuwalna
- Etykieta pola zewnętrznego na widżecie: z czujnika → jak dawniej **ZEWNĘTRZNA** (pełny) / **ZEWN.** (kompaktowy,
  szeroki) — bez dopisków „1/2"; gdy wartość jest z internetu (źródło Pogoda albo auto-zastąpienie) → **PROGNOZA**.
  Globus 🌐 w etykiecie usunięty.
- Pod wartością z internetu mała linijka (6,5–7,5 sp) **`odcz. -8,2°`** — temperatura odczuwalna z tej samej
  prognozy; przy wartości z czujnika linijka ukryta (`w_f_N`, `android:visibility="gone"`).
- Aplikacja zapisuje odczuwalną do `piec_pogoda_feels_v1` przy każdym pobraniu prognozy.
- Test: `WidgetOutdoorSourceTest.labelAndFeelsLikeFollowTheSource`.

## 0.31.118 — zakres roboczy serw (centrala 3.58.29)
* Centrala 3.58.29 skaluje procenty serw na **zakres roboczy**: 100 % klapy = `katMaxKlapy` (10–180°, domyślnie 180),
  0 % syberka = `katMinSyberka` (0–80°, domyślnie 0). Z geometrii: klapa jest w pełni otwarta już przy ~36–45°,
  syberek poniżej ~45° prawie nic nie dusi — bez tego regulator AUTO schodził ze 180° godzinami.
* Arkusz **Serwa → Automatyka**: dwa nowe wiersze **Kąt klapy = 100 %** (`ustaw katMaxKlapy N`) i **Kąt syberka = 0 %**
  (`ustaw katMinSyberka N`) nad skokami; opisy skoków mówią „% zakresu roboczego". Starsza centrala nie zgłasza pól →
  wiersze bez wartości („brak odczytu"), reszta działa jak dotąd.
* `PiecState.katMaxKlapy/katMinSyberka` (`intField`), pomocnicze `klapaMaxDeg()` / `syberekMinDeg()` /
  `klapaPercent()` / `syberekPercent()` (bez pól z centrali → 180 / 0 = dawne skalowanie).
* Procent pozycji liczony względem zakresu roboczego: kafelek „Serwo" (`buildServoPositionMeters(klapaMaxDeg,
  syberekMinDeg)`), karta „Bieżąca pozycja" w arkuszu, suwaki ręczne (pokazują też docelowe stopnie, np. „50% (18°)").
* Podgląd po ACK komendy `klapa N` / `syberek N` (`ServoPositionCommand.preview(now, minDeg, maxDeg)`) liczy kąt jak
  firmware: `lo + N·(hi−lo)/100` (dzielenie całkowite) — dzięki temu „OCZEKUJE NA STATUS" gaśnie, gdy centrala
  zgłosi dokładnie ten kąt. Wykresy historii (`klapa %`) celowo zostają w skali 0–180° (zgodność ze starymi danymi
  i z CSV centrali).
* Testy: `ServoPositionPreviewTest` (domyślny zakres = dawne mapowanie; zakres 36 / 45 jak 3.58.29),
  `TileSpecsServoPreviewTest.workingRangeScalesPercentage`.
* Nastawy z symulatora po wgraniu 3.58.29: kąt klapy 36, kąt syberka 45, skok klapy 33, skok syberka 10,
  histereza 1, odchylenie 3, mnożnik 2 (patrz `firmware-patch/archiwum/v3.58.29-zakres-serw/CZYTAJ-NAJPIERW.txt`).

## 0.31.117 — domyślny próg Trociniaka 40 °C (centrala 3.58.28)
* Tylko tekst: notka w arkuszu Pompa C.O. mówi „centrala 3.58.28, domyślnie 40 °C" (decyzja 30.11: Trociniak min
  40 °C, Kopciuch Temp START 50 / STOP 48 — to nastawy, ustawiane w arkuszu jak dotąd). Kod bez zmian.

## 0.31.116 — „Temp MIN cyklu" Trociniaka (centrala 3.58.27) + prawdziwy opis trybów pompy
* Centrala 3.58.27 ma nowy parametr `tempMinTrociniak` (20–60 °C, domyślnie 30): próg temperatury pieca, od
  którego tryb czasowy pompy (Trociniak, Czas ON / Czas OFF) w ogóle cyka; poniżej pompa stoi, powrót przy
  progu + 2 °C. Dotąd próg był sztywny: 55 °C (powrót 60 °C) — przy piecu 43–56 °C pompa stała cały dzień.
* Arkusz **Pompa C.O.** → „Parametry trybu Czasowego (Trociniak)": nowy wiersz **Temp MIN cyklu** (`ustaw
  tempMinTrociniak N`), pod diagramem cyklu linijka „cykl działa od N °C pieca…"; gdy centrala jest starsza
  niż 3.58.27 (pole nie przychodzi) — pole bez wartości i podpis „cykl działa dopiero od 55 °C".
* Poprawiona notka u góry arkusza: AUTO **nie** wybiera między Trociniakiem a Kopciuchem — to osobny tryb
  (pompa przy piecu > 55 °C do ustabilizowania powrotu, potem przerwa Czas OFF; poniżej 55 °C stoi).
* `PiecState.tempMinTrociniak` (`intField`, 20–60). Wykres pompy: centrala 3.58.27 zapamiętuje każde załączenie
  pompy między próbkami (zatrzask jak dla mieszadła), więc 1-minutowe cykle są widoczne — bez zmian w aplikacji.

## 0.31.115 — ikona kafelka „Temperatura trocin" = kocioł z lejem na trociny
* Kafelek trocin używał dotąd rysunku bojlera (`artKey = "bojler"`). Nowa ilustracja `Ilu.trociny()`: korpus i
  drzwiczki jak „Piec C.O.", nad nim trapezowy lej (zasobnik) wypełniony trocinami. Płomień i poświata wg
  temperatury trocin (brak odczytu = zgaszony, ≤ 30 °C słaby, 30–35 °C średni, > 35 °C pełny z iskrami = próg
  pracy mieszadła, > 50 °C ciemniejszy). `ArtState.tTrociny`, klucz `troc_cold/warm/work/hot`. Ten sam rysunek
  jest w centrali 3.58.26 (`ILU.trociny`, Ustawienia WWW).

## 0.31.114 — mieszadło na wykresie jako pionowe kreski
* Mieszadło pracuje krótko (30 s co 10 min), więc schodkowa linia z poziomą kreską STOI była zbędna. Teraz
  w każdej minucie, w której mieszadło pracowało, rysowana jest **pionowa żółta kreska** od dołu do poziomu 85
  (pod linią PRACA pompy); sąsiednie minuty łączą się w jeden słupek; gdy nie pracowało — nic. `ChartEngine`
  (gałąź `s.ch == "mieszadlo"`), opisy w Wykresach.

## 0.31.113 — „Warunki pracy" mieszadła wg nowej reguły centrali 3.58.25 (trociny > 35 °C)
* Centrala 3.58.25 zmienia warunek pracy mieszadła z „piec ≥ 55 °C" na **„trociny > 35 °C"** (histereza: trzyma
  do ≤ 34 °C). Karta „Warunki pracy (automatyka)" w arkuszu Mieszadło rozpoznaje wersję centrali po polu `fw`
  w statusie: dla 3.58.25+ pokazuje „Trociny > 35 °C (trzyma do 34 °C) — teraz xx,x °C", dla starszych nadal
  „Piec ≥ 55 °C". W pasie 34–35 °C pokazuje „?" (zależy, czy centrala już pracowała). `MixerRules`: `tempRule(fw)`,
  `sawdustAllowed()`, `workAllowedSawdust()` + test `mixerSawdustRuleMirrorsFirmware35825`.
* Poprawka 0.31.112 (wyd. 2): cudzysłowy w tekstach karty, które przerywały kompilację Control.kt.

## 0.31.112 — mieszadło na wykresie (jak pompa) + „Warunki pracy" w arkuszu Mieszadło
* **Wykresy → POMPA**: nowa seria **Mieszadło** (żółta, schodkowa, poziom PRACA = 85, żeby nie zasłaniała pompy
  = 100). Źródło: bit 3 pola `state` próbki minutowej — wymaga **centrali 3.58.24** (`firmware-patch/
  v3.58.24-mieszadlo-telemetria/`); starsze firmware ma tam zawsze 0 → historia pokaże STOI. „Na żywo" (gdy
  aplikacja działa) mieszadło bierze się ze statusu `/piec/status` już teraz. Pamięć telefonu (plik historii)
  dostała kolumnę 18; stare wiersze czytane bez zmian (mieszadło = nieznane). Analiza: karta „MIESZADŁO"
  z liczbą minut pracy i załączeń; tooltip PRACUJE/STOI; pasek „teraz" pokazuje pompę i mieszadło.
* **Arkusz Mieszadło → „Warunki pracy (automatyka)"**: trzy warunki z firmware z ✓/✗ i bieżącymi wartościami:
  automatyka WŁ (sama włącza się przy trocinach > 30 °C), brak ręcznego wymuszenia, piec ≥ 55 °C lub Rozpalanie
  (pokazuje aktualną temperaturę pieca). Pod spodem, co dalej: odliczanie „Czas OFF" liczone od spełnienia
  warunków → ON na „Czas ON". `core/MixerRules.kt` + testy (`TelemetryChartTest.mixerSeries…`, `mixerRulesMirrorFirmware`).

## 0.31.111 — zadana temperatura pieca także w arkuszu „Piec C.O. (kocioł)"
Arkusz po stuknięciu w kafelek / obrazek pieca pokazywał tylko odczyt i symulację — ustawienie zadanej było
jedynie w arkuszu Serwo (sekcja „Automatyka") i w okienku po stuknięciu w obrazek pieca na Pulpicie. Teraz
w arkuszu Piec C.O. jest sekcja **„Temperatura zadana pieca"**: zadana (0–100 °C), histereza (0–50 °C),
informacja o bieżącym trybie serw (AUTO/RĘCZNY/BEZPIECZNY — w Ręcznym serwa nie regulują do zadanej)
i przycisk otwierający arkusz Serwo. Wysyła te same polecenia `tempZadServo` / `histerServo`.

## 0.31.110 — widżet pokazywał „—" zamiast temperatury z internetu
Przyczyna: prognozę dla widżetu (`piec_pogoda_temp_v1` + czas) zapisywała **tylko aplikacja na pierwszym
planie**, a widżet uznawał ją za świeżą przez 2 h. Telefon leżał dłużej bez otwierania aplikacji → prognoza
wygasała → czujnik nie daje odczytu, prognoza nieaktualna → „—".
Naprawa: nowy `widget/WidgetForecastRefresher` wywoływany z pętli minutowej `AlarmMonitorService` (ta sama
usługa, która wpycha do widżetu dane z centrali): gdy auto-zastępowanie jest włączone (lub źródłem kafelka
jest Pogoda) i zapisana prognoza ma ≥ 30 min, pobiera bieżące Open-Meteo (1 dzień), zapisuje temp/RH/
odczuwalną + czas i przerysowuje widżety. Po nieudanej próbie następna najwcześniej za 5 min. Nie dotyka
cache zakładki Pogoda. Okno świeżości widżetu 2 h → 3 h (kilka nieudanych prób z rzędu = brak sieci).
Testy: `WidgetOutdoorSourceTest.backgroundForecastRefreshIsDueEvery30MinutesOnly` + zaktualizowany
`forecastIsUsedOnlyWhenFreshAndSane`.

## Przełącznik
Arkusz **Temperatura zewnętrzna** oraz **Wilgotność** → sekcja **GDY CZUJNIK NIE DAJE ODCZYTU**:
`🌐 Auto · z internetu` (domyślnie) / `Pokaż brak danych`. Jedno ustawienie dla obu kafelków i widżetu
(`piec_net_fallback_v1`). W arkuszu Wilgotność widać aktualną wilgotność z internetu i godzinę pobrania.

## Pliki
- `core/TileSpecs.kt` — `TileSpec.net`, `OutdoorSource.shouldFallback()`, `outdoorTemperatureTile(... netFallback)`, nowe `humidityTile(...)`.
- `core/AppModel.kt` — `netFallback` + `chooseNetFallback()`, zapis `K_POGODA_RH`, odświeżanie widżetu po każdym pobraniu prognozy.
- `core/Prefs.kt` — `K_NET_FALLBACK`, `K_POGODA_RH`.
- `ui/components/Hmi.kt` — globus 11 dp przy wartości gdy `spec.net`.
- `ui/screens/sheets/Sensors.kt` — `NetFallbackPicker`, notatka w arkuszu Wilgotność.
- `ui/screens/Dashboard.kt` — klucz `m.netFallback` w `remember`.
- `widget/PiecWidget.kt` — `WidgetNetFallback.pick()`, etykieta z 🌐, `stale` liczone przed renderem komórek.
- Testy: `OutdoorTileSourceTest` (+4), nowy `HumidityTileTest` (3), `WidgetOutdoorSourceTest` (+1).

## Budowanie
W folderze projektu: `powershell -NoProfile -ExecutionPolicy Bypass -File .\BUDUJ-ANDROID.ps1`
