# Panel LCD (wyświetlacz CO) — firmware v1.5.20

Źródła panelu dotykowego (ESP32 + ILI9488 + LVGL), cienkiego klienta HTTP
centrali. Punkt wyjścia: v1.1.0 z `LCD Centrali.zip` (archiwum od 2026-11-18 poza repozytorium).

## Budowanie

1. Do `src/` włóż plik `secrets.h`. Najprościej **skopiować `secrets.h`
   z projektu centrali** — panel używa z niego dwóch wpisów o tych samych
   nazwach: `SECRET_WIFI_AP_PASSWORD` i `SECRET_OTA_HASLO`. Można też skopiować
   `src/secrets.h.example` jako `src/secrets.h` i wpisać te dwie wartości
   ręcznie (w v1.1.0 były w `main.cpp` jako `WIFI_PASS` i `OTA_HASLO_PANEL`).
   Bez tego pliku kompilacja zatrzymuje się z komunikatem, co zrobić.
   `secrets.h` jest w `.gitignore`.
2. Reszta bez zmian: PlatformIO → Upload (`pio run -e esp32dev -t upload`).
   `partitions.csv` jest taki sam jak w v1.1.0; `include/lv_conf.h` zmienił
   się w v1.2.2 (obsługa błędu biblioteki ekranu); **`platformio.ini` zmienił
   się w v1.4.1** (przypięte wersje — niżej). Przy pierwszym budowaniu
   PlatformIO pobierze platformę pioarduino (ok. 1 GB, kilka minut) — tę samą,
   którą ma projekt centrali, więc jeśli centrala była budowana na tym
   komputerze, nic nowego nie ściąga.

**Z v1.3.0 na v1.4.0** zmienia się pięć plików w `src/`: `main.cpp`,
`diagnostyka_panelu.h`, `siec_nieblokujaca_LCD.h`, `dashboard_lvgl_poc.cpp`,
`dashboard_lvgl_poc.h`. Z v1.2.2 (ta wersja jest na płytce) — te same pięć.
Najprościej podmienić cały katalog `src/` (zostawiając swoje `secrets.h`).

**v1.4.0 trzeba wgrać kablem.** Firmware na płytce (v1.2.2) ma stary kod
aktualizacji przez centralę; nowy zaczyna działać dopiero od tej wersji.

Katalog `testy_host/` nie jest częścią firmware'u — PlatformIO go pomija.

## Co zmienia v1.5.20

> Numer: pierwsza próba tej poprawki (commit `89c2906`) też zgłaszała się jako
> „v1.5.19”, ale traktowała brzęczyk jako aktywny i **nie miała przycisku** —
> odrzucona po zdjęciu modułu. Żeby obie kompilacje dało się odróżnić na
> ekranie, właściwa wersja to **v1.5.20** (v1.5.19 pomijamy).

**Brzęczyk: przycisk „Test dźwięku” — szukanie rezonansu** (uwaga z 27.11:
„buzzer jest dość cichy”, oba alarmy). Zdjęcie modułu: brzęczyk **pasywny**
(czarny walec bez naklejki, bez własnego generatora; na module wtórnik J3Y +
101 + 510), IO+VCC na 5 V, masa przez C945 z D13 — dostaje falę prostokątną
z `ledcWriteTone()`, kod jest dla niego właściwy. PWM 50 % to maksimum dla
fali prostokątnej, więc jedyna dźwignia w sofcie to **częstotliwość**: pasywny
brzęczyk gra głośno tylko w rezonansie (małe magnetyczne zwykle 2000–2700 Hz,
często dokładnie 2048 albo 2731 Hz), a wzorce mają 3000 Hz (pożar) i
1200/1600 Hz (ogrzewanie — prawie na pewno za nisko).

- Ekran **WYŚWIETLACZ**, wiersz „Automatyczny harmonogram”, przycisk
  **„Test dźwięku”**: przemiata 1000 / 1500 / 2000 / 2300 / 2500 / 2700 / 3000 /
  3500 / 4000 Hz po 1,5 s, napis na przycisku = aktualna częstotliwość, ekran nie
  zamyka się w trakcie, dotknięcie = stop, w czasie alarmu nic (alarm w trakcie
  przerywa test). Log: `tag=BRZECZYK zdarzenie=test_dzwieku krok=i/9 hz=…`.
  **Po teście podaj, która częstotliwość była najgłośniejsza** — wzorce dostaną
  ją w v1.5.21 (pożar = rezonans, hi-lo = rezonans i ~15 % niżej).
- Wzorce alarmów **bez zmian** (3000 / 1200–1600 Hz).
- Porządek: jedna funkcja `brzeczykTon()` na pinie + opcja `BRZECZYK_AKTYWNY`
  (**0** na tej płytce; 1 = moduł z własnym generatorem: stałe napięcie zamiast
  PWM i podwójne piknięcie zamiast dwutonu — na pasywnym dałoby prawie ciszę).
- Symulator: scenariusz `test_dzwieku` (20 sprawdzeń: układ przycisku, 9 kroków
  co 1,5 s z napisem, stop dotknięciem, odmowa w alarmie, alarm przerywa),
  atrapa `ledcWrite()` na pinie 13. Wszystkie scenariusze zaliczone.
  Zrzut: `ekran_test_dzwieku.png`.

Wgranie: `pio run -e esp32dev_wifi -t upload` (panel obudzony, komputer w sieci
`PiecCO_AP`) albo przez centralę (`/update_panel`). Centrala bez zmian.

## Co zmienia v1.5.18

Kafelek ZEWN bez czujnika DS18B20 (`-1.0`): temperatura z prognozy (`pogoda_temp`
z centrali 3.58.17) pokazywana jest jako **„3.4°C”** — ten sam format co pomiar
z czujnika (jedno miejsce po przecinku), **bez tyldy i bez zaokrąglania** do całych
stopni (v1.5.17: „~3°C”). Wybór użytkownika z 24.11 („Czemu jest znaczek tyldy
i pogoda zaokrąglona” → „3.4°C”); na ekranie nie widać więc, czy liczba pochodzi
z czujnika, czy z prognozy. Bez prognozy nadal „--”. Zmiana tylko w
`dashboard_lvgl_poc.cpp` (jedna gałąź) + test hosta `kafelki_szerokosc`
(„-12.6°C” czcionką 28 mieści się) + projektant HTML.

## Co zmienia v1.5.17

Kafelek ZEWN wg kolejnego wyboru w projektancie `docs/symulator_kafelka_zewn.html`
(23.11 wieczór: *ikony=kolor rozmiar=40 napis=rodzaj czas=pełny układ=E
kolor=biały brak_czujnika=prognoza*) i uwagi „popraw napisy, bo się niektóre
nie mieszczą” (na pasku z v1.5.14 „deszcz za 45 m…” wchodziło pod ikonę):

- **układ E** — napis o pogodzie (biały, czcionka 14) **w miejscu tytułu „ZEWN”**,
  temperatura czcionką 28 w zwykłym wierszu wartości jak sąsiednie kafelki;
  niebieski pasek z v1.5.14 znika,
- obok ikony 40 px jest tylko 62 px, więc napis ma **dwie linie: zjawisko / czas**
  — „deszcz” / „za 45 min”, „śnieg” / „za 2 h”, „pada” / „30 min”, „sypie” /
  „60 min”, „silny” / „wiatr”, a jednolinijkowe „mgła”, „mży”, „pada”. Linia
  szersza niż 62 px dostaje odstęp liter −1 („za 45 min” 69 → 61 px); najszersza
  („za 99 min”, 62 px) kończy się 1 px przed ikoną,
- *napis=rodzaj*: bez opadu i zjawiska (słońce, chmury, noc) napisu nie ma —
  wraca tytuł „ZEWN”, stan nieba pokazuje sama ikona,
- *brak_czujnika=prognoza*: bez DS18B20 (`-1.0`) kafelek pokazuje temperaturę
  z prognozy jako **„~3°C”** (tylda = w przybliżeniu, bez miejsca po przecinku).
  Potrzebuje **centrali 3.58.17** (`firmware-patch/archiwum/v3.58.17-pogoda-temp/`) z nowym
  polem `pogoda_temp` w `/api/status` (Open-Meteo `temperature_2m`, `null` = brak).
  Starsza centrala lub `null` → „--” jak dotąd.

Test hosta `kafelki_szerokosc` (49 sprawdzeń) mierzy każdą linię napisu
względem ikony; `sprawdz_pola_statusu.py` zna `pogoda_temp`. Projektant HTML ma
domyślnie wybrany układ i prawdziwe dwuliniowe łamanie napisów.

## Co zmienia v1.5.16

Tło wykresu = tło ekranu. Po 1.5.15 jaśniejsza „karta” wykresu sięgała do
krawędzi ekranu i w dolnych rogach (tam, gdzie wyświetlacz ma diody
podświetlenia) było widać inny odcień niż w reszcie – na czerni podświetlenie
nie przebija. Pole wykresu wyznaczają linie siatki; tło etykiet osi Y też
w kolorze tła.

## Co zmienia v1.5.15

Ekran **Wykres na cały ekran** (zdjęcia z 23.11: „marnowanie miejsca wkoło,
wykres ma być po całości”). Osobny wiersz tytułu „[Dzienny] 6 serii” i stały
dwuwierszowy pas legendy zabierały ¼ wysokości, a wnętrze wykresu miało
jeszcze ~10 px paddingu z każdej strony. Teraz u góry jest jeden pasek:
strzałka wstecz, legenda („[Dzienny]” + kropki z nazwami serii) i mniejszy
krzyżyk; legenda ma wysokość po zawartości (1 wiersz do 4–5 serii). Wykres
zaczyna się 4 px pod legendą i kończy na y=299, padding góra/dół 4 px.
Wykres jest **zawsze na całą szerokość ekranu** – etykiety osi Y leżą na polu
wykresu przy jego krawędziach (lewa oś od x=10, prawa do x=470), na
półprzezroczystym tle w kolorze wykresu, więc linia przechodząca pod liczbą
jest przygaszona, a liczba czytelna. Pole danych urosło z ok. 346×192 px do
ok. 460×263 px (×1,8).

## Co zmienia v1.5.14

Kafelek ZEWN według wyboru z projektanta `docs/symulator_kafelka_zewn.html`
(23.11: *ikony=kolor, rozmiar=40, napis=zawsze, czas=pełny, układ=F, kolor=nieb,
brak_czujnika=kreski*):

- **temperatura zawsze czcionką 28**; gdy jest napis o pogodzie — 12 px wyżej,
- **niebieski pasek na dole** (18 px, tło `#153a5e`, napis `#8fc7ff`, czcionka 14):
  „śnieg za 2 h”, „burza za 1,5 h”, „deszcz za 1,5 h”, „pada 30 min”, „sypie”,
  „mży”, a bez opadu „mgła”, „silny wiatr” (porywy ≥ 55 km/h) albo stan nieba
  „słonecznie” / „pogodnie” (noc) / „przejaśnienia” / „pochmurno”. Gdy pełny napis
  nie mieści się w 101 px („deszcz za 45 min” ma 121 px), zostaje sam czas
  „za 45 min” — rodzaj opadu pokazuje wtedy ikona. Pasek znika tylko, gdy
  centrala nie ma prognozy,
- **13 kolorowych ikon pogody** 40×40 (`src/ikony_pogoda.h`, generator
  `testy_host/prototypy/ikony_pogody.py`): słońce, księżyc, słońce za chmurą,
  chmura, deszcz, ulewa, mżawka, śnieg, płatek („sypie”), burza, mgła, wiatr,
  grad. Ikony dwukolorowe to dwie warstwy 1-bit (druga `lv_img` nad pierwszą),
- czujnik zewnętrzny `-1.0` (brak DS18B20) → „--” zamiast „-1.0°C”.

Potrzebuje **centrali 3.58.16** (`firmware-patch/archiwum/v3.58.16-pogoda-zewn/`), która
w `/api/status` podaje `pogoda_kod` (WMO teraz), `pogoda_kod_opad` (WMO w slocie
początku opadu), `pogoda_dzien`, `wiatr_porywy`. Ze starszą centralą kafelek
wygląda jak w v1.5.13 bez drugiego wiersza — sam `deszcz_stan` nadal daje
„za 2 h” / „pada” na pasku. Test hosta `kafelki_szerokosc` (46 sprawdzeń)
przechodzi przez wszystkie napisy; `sprawdz_pola_statusu.py` pilnuje, że
centrala 3.58.16 wysyła 4 nowe pola.

## Co zmienia v1.5.13

Kafelek ZEWN przy nadciągającym lub padającym deszczu pokazywał „za 6 h” /
„jeszcze 30 min” / „pada” **zamiast** temperatury (zdjęcie z płytki, 23.11).
Teraz temperatura zostaje (czcionka 20, tuż pod ikoną), a napis o deszczu to
drugi, niebieski wiersz czcionką 14 pod nią: „za 2 h”, „pada 30 min” (pada,
koniec za ok. 30 min — „jeszcze 30 min” nie mieści się w 114 px), „pada”.
Bez deszczu kafelek wygląda jak dotąd. Centrala bez zmian. Test hosta `kafelki_szerokosc` sprawdza oba wiersze.

## Co zmienia v1.5.12

Ekran WYKRESY po zdjęciach z płytki (23.11): praca pompy na wykresie i
czytelniejszy układ obu ekranów. Centrala bez zmian (pompa jest w historii od
3.58.4).

- **Seria POMPA.** Dwunasty chip. Zamiast linii – 12‑pikselowy **pas u dołu
  pola wykresu**: niebieski odcinek tam, gdzie w danym przedziale pompa
  pracowała (kolumna 35 odpowiedzi `/api/history/panel`, kolumna 8 starego
  CSV). Nie zajmuje osi Y, więc nie zabiera miejsca dwóm jednostkom; liczy się
  do limitu 8 serii. Tytuł np. „[Dzienny] ZEWN + POMPA”.
- **Etykiety osi Y obok wykresu, nie na nim.** Płaska linia (ZEWN 3,5 °C,
  wilgotność 0 %) przecinała napis „3.5” / „0.0”. Teraz pole wykresu zwęża się
  o szerokość etykiet: lewe liczby są dosunięte do wykresu, prawe zaczynają
  się za nim. Bez prawej osi wykres sięga do prawej krawędzi jak dotąd.
  Minimalny margines osi 0,5 → 1,0 jednostki – stała seria dostaje równe
  podziałki (44.0 … 46.0 zamiast 44.5 / 44.8 / 45.3).
- **Wybór serii.** Nazwy jak kafelki pulpitu (PIEC CO, PIEC CO ŚR., POKÓJ,
  SYBERKA), 12 chipów 109×46 w siatce 460×154 („WILGOTNOŚĆ” w jednym
  wierszu), przyciski trybu 140×34, nowy **WYCZYŚĆ** obok **POKAŻ WYKRES (N)**,
  pod nimi podpowiedź „Wybrano N z 8 · lewa oś °C · prawa oś %”. Dotąd dolne
  50 px ekranu stało puste.
- **Naprawa.** `lv_obj_set_x()` na wykresie wyrównanym `TOP_MID` było
  przesunięciem od środka, nie położeniem – wykres z lewą osią wystawał 36 px
  za ekran.
- Nowy test hosta `wykresy_pompa_i_osie` (zrzuty `1_wybor_serii` …
  `5_osiem_serii`). Legenda zwężona do 400 px (nie wchodzi pod krzyżyk). RAM: +1 `lv_chart` na pas (ok. 0,4 kB).

## Co zmienia v1.5.11

Ikony kafelków BOJLER i PANEL na pulpicie wyglądają jak w aplikacji Android
(`Ilu.kt`). Centrala bez zmian.

- **BOJLER – poziom i kolor wody wg temperatury.** Szary kontur zbiornika,
  w środku woda: wysokość = `(t − 15) / 55` obcięte do 5…95 % (20 °C → prawie
  pusty, 45 °C → połowa, ≥ 67 °C → pełny), kolor niebieski do 35 °C,
  bursztynowy do 55 °C, pomarańczowy powyżej. Linia wody ma falę (wycinek
  dotychczasowej bitmapy przycięty do okienka 18×27 px). Gdy kafelek pokazuje
  `--`, woda znika – zostaje sam kontur.
- **PANEL – kolektor słoneczny.** Nowa ikona z czterech warstw 40×40 px
  (stojak, rury, zbiornik, słońce), każda w swoim kolorze. Alarm przegrzania
  panelu barwi rury i zbiornik na czerwono (dotąd cała ikona), słońce i stojak
  zostają. Generator warstw: `testy_host/prototypy/ikony_jak_w_aplikacji.py`.
- **Pamięć.** Flash: +2 tablice 1‑bitowe 40×40 = +400 B (ok. 0,02 %
  partycji OTA); RAM: 5 dodatkowych obiektów LVGL (ok. 0,5 kB) – przy ~49 kB
  wolnego nie ma znaczenia. Wariant nocny (księżyc zamiast słońca) na razie
  nie – panel nie czyta pola `night` z centrali.
- Nowy test hosta `bojler_poziom_ikony` (zrzuty `1_bojler_20C` …
  `4_bojler_bez_danych`).

## Co zmienia v1.5.10

Poprawki po zdjęciu ekranu WYŚWIETLACZ z płytki na v1.5.9. Centrala bez zmian.

- **Suwaki jasności – gałki w całości.** Gałka (promień 12) wystaje 4 px nad
  i pod 16‑px pasek, a pasek stał na samym dole wiersza, więc wiersz przycinał
  dolne 4 px gałki („kółko” miało płaski spód). Pasek przesunięty 4 px wyżej;
  test `sen_ustawienia` mierzy gałkę także w pionie.
- **Zielone przyciski „włączone” czytelne.** `WŁ.` harmonogramu, „Przyciemnij
  po: …”, „Uśpij po: …”, Antystop `WŁ.` i przyciski na ZASILANIE miały jasną
  miętę z szarym napisem (kontrast ok. 1,5:1). Teraz ciemna zieleń
  (`KOL_WLACZONE`) i biały napis (ok. 6,5:1). Mięta `KOL_BEZPIECZNA` zostaje
  dla ikony BEZPIECZNA na SERWA, paska Antystop i wskaźnika ładowania.
- Napis `Panel v…/Centrala v…` w lewym górnym rogu odsunięty od obudowy
  (14 px zamiast 8 – na zdjęciu było `anel v1.5.9`).

## Co zmienia v1.5.9

Poprawki po zdjęciach z płytki na v1.5.8 (22.11, 18:03). Centrala bez zmian.

- **Wykresy – margines od obudowy.** Wydrukowana obudowa zasłania skrajne
  piksele ekranu, więc ostatni podpis osi czasu (`18:00`) przy prawej krawędzi
  był ucięty do `18:0`, a lewa etykieta osi Y `198 °C` wyglądała jak `'98 °C`.
  Podpisy osi czasu trzymają teraz 10 px od obu krawędzi ekranu, etykiety osi
  Y są odsunięte o 6 px (było 2). Środek podpisu dalej stoi pod kreską — na
  zrzutach z hosta środek podpisu = x kreski ± 1 px (na zdjęciu z ukosu
  wygląda na przesunięty).
- **Ekran SERWA – kółka.** Łuk pozycji obok `100%` był ustawiony 2 px nad
  górnym brzegiem wiersza, a wiersz przycina dzieci – kółko miało ścięty
  wierzchołek. Teraz łuk mieści się w wierszu.
- **Ekran WYŚWIETLACZ – suwaki jasności.** Tak jak suwaki serw w v1.5.8: przy
  `100%` gałka kończyła się 12 px za końcem paska. Teraz kończy się równo z
  paskiem; etykieta `100%` nie wystaje nad wiersz.

## Co zmienia v1.5.8

**Oś czasu wykresów ma wartość przy każdej kresce.** Zdjęcia z płytki na v1.5.7
(22.11): pod wykresem był jeden podpis na środku (`16:25 - 17:25`,
`22.11 14:01 - 22.11 17:25`, `19.11 08:55 - 22.11 16:51`), a trzy pionowe
kreski siatki stały co ¼ szerokości bez żadnej wartości. Teraz kreski stoją
w **równych godzinach** i każda ma podpis w pasie pod wykresem:

| zakres | krok siatki | przykład podpisów |
|---|---|---|
| godzinny | 15 min | `16:30  16:45  17:00  17:15` |
| dzienny | 4 h (o północy data) | `22.11 20:00  23.11  04:00  08:00  12:00  16:00` |
| tygodniowy | 1 dzień (każda północ) | `19.11  20.11 … 25.11` |

Krok dobiera się do długości okna (najmniejszy, który daje ≤ 7 podpisów), więc
krótsza historia — np. 3,5 h po restarcie centrali, jak na zdjęciu — dostaje
podpisy co 30 min. Pierwszy podpis ma datę, gdy centrala ją podaje (dzień,
tydzień). Panel liczy to wyłącznie z nagłówka `#panel-hist` (`od=`, `do=`,
`od_etyk=`), który centrala 3.58.4+ i tak wysyła — **żadnej zmiany w centrali
3.58.10**. Starsza centrala albo centrala bez zegara: zostaje dawny podpis
„od – do” / „czas nieznany”. Dół wykresu 310 → 296 px, żeby pas podpisów nie
wchodził w dolne etykiety osi Y.

**Wykres tygodniowy przy rzadkich danych.** Na zdjęciu: 9 punktów + 87 przerw,
na ekranie same „kropki” i pionowa zielona kreska przy prawej krawędzi. To
prawdziwe dane: długi bufor centrali ma wpisy tylko z chwil, gdy pracowała
(19–22.11 pracowała krótko), a „kreska” to dwa sąsiednie punkty (50 min obok
siebie) o bardzo różnych wartościach — syberek 0 % → 90 % ok. 16:30. Problem
był inny: LVGL nie rysuje punktu bez sąsiada, więc pojedyncze pomiary między
przerwami były **niewidoczne**. Gdy któraś seria ma samotny punkt, panel
włącza znaczniki punktów (4 px); przy ciągłych danych nadal sama linia.

**Suwaki serw.** Przy 100 % gałka wystawała 12 px za koniec paska, pod łuk —
wyglądała na obciętą. Pasek 16..344 z torem gałki zawężonym z prawej: przy
100 % gałka kończy się równo z paskiem, 6 px przed łukiem. „113%” ze starszego
zdjęcia to stopnie sprzed v1.5.6 — od v1.5.6 etykieta nie przekracza 100 %.

Testy: podpisy osi czasu sprawdzane w `wykresy_centrala_liczy`,
`wykresy_przerwy` (plus tydzień 9/87 → znaczniki) i
`wykresy_po_restarcie_centrali`; `serwo_stopnie` otwiera ekran SERWA przy
100 %. Razem 74 scenariusze, 842 sprawdzenia, 816 jednostkowych. Zmienione pliki: `src/main.cpp`, `src/dashboard_lvgl_poc.cpp`,
`testy_host/`.

## Co zmienia v1.5.7

**Wykresy biorą 4× mniej RAM-u.** Log z płytki na v1.5.6 (22.11, 16:44–16:47):
po starcie `ram=34752`, przy otwartych Wykresach `ram=7120 ram_min=1932
alok_nieudane=42`, `malo_pamieci`. Model pamięci (`pomiar_pamieci.sh
--przypadki`) pokazywał to samo: ekran Wykresy +18,6 kB, szczyt przy wykresie
+22,7 kB, na płytce zostawało ok. 3,8 kB. Punkt wykresu miał 24 B
(etykieta 12 B + wartość + minimum + maksimum) — minimum i maksimum nikt nie
rysował, a etykieta była ta sama dla wszystkich 8 serii. Teraz punkt to 4 B
(sama wartość, NaN = przerwa) plus jedna wspólna tablica etykiet (96 × 12 B).

| | Było (≤ v1.5.6) | Jest (v1.5.7) |
|---|---|---|
| bufory ekranu Wykresy | 8 × 96 × 24 B = 18 432 B | 8 × 96 × 4 B + 96 × 12 B = **4 224 B** |
| model: ekran Wykresy otwarty | +18 632 B | **+4 440 B** |
| model: szczyt przy wykresie | +22 744 B | **+8 552 B** |
| model: próg bez odmów pamięci | 22 250 B wolnego | **8 000 B** |
| model: na płytce w najgorszej chwili | ok. 3,8 kB | **ok. 18 kB** |

Wygląd wykresów bez zmian — testy wzorcowe porównują te same punkty.

**Panel nie zrywa WiFi, gdy centrala właśnie przysyła wykres.** W tym samym
logu w środku pobierania wykresu (8 z 16 linii odebranych) panel wymusił
ponowne połączenie WiFi (`wymuszam_polaczenie`), bo `/api/status` nie
odpowiadał od 12 s — centrala była zajęta wysyłaniem historii. Pobieranie
padło (`urwana … errno=113`), WiFi było zerwane na kilka sekund, a kolejne
próby wykresu kończyły się `brak_wifi`. Teraz każdy nowy bajt historii i każda
odpowiedź na polecenie zeruje licznik milczenia
(`diag::Ratunek::centralaOdezwalaSie()`): dopóki centrala cokolwiek przysyła,
panel nie zrywa z nią połączenia. Status nadal stary → kafelki `--` i
`dane_nieaktualne` jak dotąd; drabina ratunkowa rusza 12 s po **ostatnim**
znaku życia centrali, samoczynny restart po 45 s bez statusu bez zmian.

Testy: nowy scenariusz `wykresy_centrala_zajeta` (status milczy, historia
płynie 20 s → bez `wymuszam_polaczenie`, wykres jest; po końcu historii
wymuszenie po 12 s; status wraca), przypadek 2d w `testRatunek()`. Razem
74 scenariusze, 834 sprawdzenia, 816 jednostkowych. Zmienione pliki:
`src/main.cpp`, `src/dashboard_lvgl_poc.cpp`, `src/diagnostyka_panelu.h`,
`testy_host/`.

## Co zmienia v1.5.6

**Ikona WiFi nie „mruga” przy ciszy centrali.** Zgłoszenie z płytki na v1.5.5:
„szukanie wifi mruga”. W logu WiFi było połączone cały czas (`wifi=1`, RSSI
−68…−81 dBm), ale `/api/status` co jakiś czas nie mieścił się w limicie — po
10 s `dane_nieaktualne`, po chwili `dane_wrocily`, i tak w kółko. Każde
`dane_nieaktualne` zamieniało ikonę WiFi w nagłówku na X („brak WiFi”), a
`dane_wrocily` z powrotem na kreski.

| | Było (≤ v1.5.5) | Jest (v1.5.6) |
|---|---|---|
| WiFi jest, centrala milczy > 10 s | X „brak WiFi” | **kreski pomarańczowe** wg RSSI panelu, bez X (kafelki `--` i nagłówek CENTRALA MILCZY bez zmian) |
| naprawdę brak WiFi | X | X (bez zmian) |
| wykres: centrala nie przyjęła zapytania | napis od razu | **3 próby** co 500 ms, napis dopiero po ostatniej |
| limity `/api/status` i ustawień (`SiecCfg`) | 400 / 1500 ms | **1000 / 3000 ms** — w tym samym logu POST z limitem 1000 ms przechodził w 716 ms między „timeout laczenia” statusów; centrala odpowiadała, tylko wolniej |

**Pozycje serw 0–100 %, nie „113 %”.** `/api/status` centrali podaje `klapa`
i `syberka` w **stopniach** (klapa 0…180, syberek 0…90 — „Wspólny kontrakt
jednostek” w `main_centrala.cpp`), a panel pokazywał te liczby jako procenty.
Teraz `diag::serwoStopnieNaProcent()`: 113° klapy = 63 %, 86° syberka = 96 %,
nic powyżej 100 %. Suwaki na ekranie SERWA startują od tej samej przeliczonej
wartości; POST `/api/servo-manual` dalej idzie w procentach (centrala sama
przelicza na stopnie). Log `tag=PANEL` dalej podaje surowe stopnie.

**Wykresy same ponawiają zapytanie po czkawce AP.** Zgłoszenie: „klikam
wykres, pisze »Centrala nie przyjęła połączenia« i dopiero za którymś razem
pojawiają się wykresy”. Zapytanie o historię, którego centrala **nie przyjęła**
(limit łączenia 1,5 s, `connect()` odrzucony, gniazdo zamknięte bez bajtu
odpowiedzi), idzie samo jeszcze raz po 500 ms, do 3 prób; na ekranie w tym
czasie „Ładowanie danych z centrali… / Centrala nie odpowiedziała, próba 2 z 3”.
Nie ponawiamy, gdy centrala zapytanie przyjęła (brak odpowiedzi przez 6 s,
odpowiedź urwana, kod HTTP) ani przy braku pamięci. Wyjście z ekranu w
odstępie przerywa. Log: `tag=WYKRESY zdarzenie=ponowienie proba=2/3
powod=brak_polaczenia etap=…`, `zdarzenie=blad … prob=N`.

Testy: nowe scenariusze `ikona_wifi_cisza` (cisza centrali → kreski
pomarańczowe; dwie krótkie przerwy z rzędu → ani razu X; zanik AP → X),
`serwo_stopnie` (113/86 → 63 %/96 %, 180/90 → 100 %, śmieci 255 → 100 %) i
`wykresy_ponowienie` (2 odrzucone + 1 udane → wykres bez dotykania; 3 odrzucone
→ napis; urwana / cisza po przyjęciu → bez ponowień; wyjście w odstępie),
`testSerwoStopnie()` w `test_diagnostyka.cpp`. Razem 73 scenariusze,
825 sprawdzeń, 813 jednostkowych. Zmienione pliki: `src/main.cpp`,
`src/dashboard_lvgl_poc.cpp/.h`, `src/diagnostyka_panelu.h`,
`src/siec_nieblokujaca_LCD.h`, `testy_host/`.

## Co zmienia v1.5.5

**Polecenia z dotyku ponawiane — do 3 prób zamiast jednej 400-ms.** Log z
24.11 15:40: trzy dotknięcia WŁ pompy i WYŁ skończyły się paskiem „POLECENIE
NIE DOSZŁO DO CENTRALI”, choć statusy co 2 s przechodziły bez błędu — padały
na pojedynczych czkawkach AP (panel na baterii oszczędza radio; centrala bez
routera co jakiś czas próbuje STA i zakłóca własny AP — opis w
`main_centrala.cpp` 2.12.1.x). POST miał 400 ms na połączenie i **jedną** próbę.

| | Było (≤ v1.5.4) | Jest (v1.5.5) |
|---|---|---|
| limit łączenia POST-a | 400 ms | **1000 ms** (statusy zostają przy 400 ms — mają padać szybko) |
| limit całego POST-a | 1500 ms | **2000 ms** |
| prób bez odpowiedzi centrali | 1 | **3**, odstęp 700 ms; pasek „NIE DOSZŁO” dopiero po ostatniej (najpóźniej po ~7,4 s) |
| odrzucenie przez centralę (`{"ok":false}`) | pasek od razu | bez zmian — to jest odpowiedź, nie ponawiamy |
| nowsza wartość tego samego pola w kolejce | — | unieważnia ponowienie starej |
| log | `polecenie_nieudane` | `tag=KOMENDA zdarzenie=ponowienie pole=… proba=2/3 powod=timeout laczenia`, `polecenie_nieudane … prob=3` |

Wszystkie polecenia panelu są idempotentne (ustaw wartość / stan), więc
powtórzenie POST-a, który centrala już przyjęła, a odpowiedź zginęła, niczego
nie zmienia.

Testy: `test_diagnostyka.cpp` +15 (`KolejkaPolecen::ponow()`), scenariusze
`nieudany_post` (3 próby przy milczącej centrali; czkawka — pierwsza pada,
druga dochodzi, bez paska) i `polecenia_nie_gina` dostosowane. Razem 70
scenariuszy, 786 sprawdzeń, 603 jednostkowe. Zmienione pliki: `src/main.cpp`,
`src/diagnostyka_panelu.h`, `src/siec_nieblokujaca_LCD.h` (`ustawLimity()`),
`testy_host/`.

## Co zmienia v1.5.4

**1. Wskaźnik „47% USB”** — najpierw procenty, potem źródło (uwaga po v1.5.3,
gdzie było „USB 47%”). Reszta bez zmian: zielony z ładowarką, „47%” bez niej,
„USB” bez ogniwa.

**2. Wgrywanie z VSCode przez WiFi** (ArduinoOTA, jak w centrali). Do v1.5.3
panel aktualizowało się tylko kablem albo przez centralę (`/update_panel`).

| | |
|---|---|
| VSCode | pasek PlatformIO → środowisko **`esp32dev_wifi`** → **Upload** |
| terminal | `pio run -e esp32dev_wifi -t upload` |
| adres / port | `192.168.4.50` : `3232` (stałe IP panelu w sieci centrali) |
| hasło | `SECRET_OTA_HASLO` z `src/secrets.h` — dopisuje je skrypt `narzedzia_pio/ota_haslo.py`, w `platformio.ini` hasła nie ma |
| nazwa | `panelco` (mDNS wyłączony — wgrywanie po IP) |

Warunki — wszystkie naraz:
1. **komputer połączony z siecią centrali `PiecCO_AP`** (panel nie jest w sieci
   domowej, tylko w sieci, którą nadaje centrala; z Internetu w tym czasie nie
   skorzystasz);
2. **panel obudzony i połączony** — na baterii po 5 min bez dotyku śpi i nie
   odpowie: dotknij ekran albo włóż ładowarkę; w logu USB
   `tag=OTA-VSCODE zdarzenie=gotowe ip=192.168.4.50 port=3232`;
3. **pierwsze wgranie v1.5.4 kablem** (starszy program nie ma ArduinoOTA);
4. zapora na komputerze: `espota.py` każe panelowi połączyć się **zwrotnie** z
   komputerem na losowym porcie — Windows pyta o zgodę dla Pythona; gdy
   wgrywanie kończy się „No response from the ESP”, zezwól Pythonowi w sieciach
   prywatnych/publicznych albo dodaj w `upload_flags` stały
   `--host_port=3233` i otwórz ten port.

W trakcie: ekran `AKTUALIZACJA PANELU` / „Wgrywanie z komputera” z paskiem
(na baterii przyciemniony panel rozjaśnia się sam), log
`tag=OTA-VSCODE zdarzenie=start|postep|koniec|blad`. Po udanym wgraniu panel
restartuje się sam; nowy program czeka na zatwierdzenie jak przy każdym OTA
(jeśli nie wstanie, bootloader wraca do poprzedniego). Błąd (np. złe hasło:
`opis=zle_haslo`) → pulpit wraca, panel pracuje dalej. Gdy panel akurat
pobiera plik z centrali, wgranie z komputera kończy się `begin_failed` — nic
się nie psuje, spróbuj po chwili.

Testy: nowy scenariusz `ota_vscode` (9 sprawdzeń), `sen_usb_nie_usypia`
dostosowany do „64% USB”. Razem 70 scenariuszy, 781 sprawdzeń, 588
jednostkowych. Zmienione pliki: `src/main.cpp`, `src/dashboard_lvgl_poc.cpp`,
`platformio.ini` (nowe `[env:esp32dev_wifi]`), nowy
`narzedzia_pio/ota_haslo.py`, `testy_host/` (atrapa `mock/ArduinoOTA.h`).

## Co zmienia v1.5.3

**Wskaźnik zasilania mówi wprost „USB”** (zgłoszenie z 24.11: „LCD jest na
baterii mimo podłączenia USB, nie pokazuje napisu USB”). Z ogniwem wskaźnik
nigdy nie pisał „USB” — ładowarkę było widać tylko po zielonym kolorze
procentów, a stan GPIO35 trafiał na ekran dopiero z pomiarem baterii co 30 s.

| | Było | Jest (v1.5.3) |
|---|---|---|
| ogniwo + ładowarka w TP4056 | „47%” na zielono | **„USB 47%”** na zielono (od v1.5.4: „47% USB”) |
| ogniwo, bez ładowarki | „47%” | „47%” (bez zmian) |
| bez ogniwa | „USB” | „USB” (bez zmian) |
| włożenie / wyjęcie ładowarki | widać po ≤ 30 s | **po ≤ 1 s** (`tag=ZASILANIE zdarzenie=usb_podlaczone\|usb_odlaczone napiecie=…`) |

**Jeśli po wgraniu nadal nie ma „USB” z ładowarką w TP4056**, to GPIO35 nie
jest ściągany do masy — sprawdź po kolei: (1) ładowarka jest w gnieździe
**TP4056**, nie w gnieździe USB DevKita (z DevKita panel działa, ale TP4056
nic nie widzi → „na baterii”); (2) multimetr na GPIO35: z ładowarką ok.
0,3 V, bez — 3,3 V; (3) przewód z **obu** padów CHRG i STDBY (ładowanie →
CHRG nisko; ogniwo pełne → tylko STDBY nisko — jeśli podłączony jest sam
CHRG, pełne ogniwo da „na baterii”); (4) w logu co 30 s `tag=BATERIA …
ladowanie=1`.

Testy: scenariusz `sen_usb_nie_usypia` +3 sprawdzenia. Razem 69 scenariuszy,
772 sprawdzenia, 588 jednostkowych. Zmienione pliki: `src/main.cpp`,
`src/dashboard_lvgl_poc.cpp`, `testy_host/`.

## Co zmienia v1.5.2

**Ekran obrócony o 180° i napisy, które mieszczą się w kafelkach** (dwie
uwagi z 22.11, zdjęcie panelu w obudowie z ogniwem). Centrala bez zmian.

| Uwaga | Jest (v1.5.2) |
|---|---|
| obraz do góry nogami (panel w obudowie zamontowany złączem w lewo) | `EKRAN_OBROT 3` w `main.cpp` (było `setRotation(1)`). **Kalibracja dotyku z pamięci zostaje** — panel pamięta, w jakiej orientacji ją zrobiono (klucz NVS `dotyk/obrot`, brak = 1), i przy innym obrocie ekranu obraca dotknięcie o 180° (`tag=DOTYK zdarzenie=kalibracja_z_pamieci obrot_kalibracji=1 obrot_ekranu=3 odwrocony=1`). Nowa kalibracja zapisuje bieżący obrót. Gdyby inny egzemplarz stał „normalnie”, wystarczy `EKRAN_OBROT 1` |
| „za 105m” w kafelku ZEWN ucięte („za 105n”) | **każda wartość kafelka dobiera sobie czcionkę** 28 → 20 → 14 do szerokości (a w ostateczności łamie na dwie linie); mniejsza czcionka siedzi na dole wiersza wartości, w jednej linii z sąsiadami. Napisy o deszczu pełnymi słowami: **„za 45 min”, „za 2 h”** (od 100 min w godzinach, do pół godziny), **„jeszcze 30 min”** (dwie linie), **„jeszcze 1,5 h”, „pada”**. Dotychczasowy ręczny wyjątek dla „1013 hPa” (czcionka 20) wychodzi z tej samej reguły |

Sprawdzone najszersze wartości każdego kafelka: `-25.5°C`, `-10.5°C`,
`100 %`, `1013 hPa`, `100°C`, `ŚR 100°C`, `9999`, `Klapa 100% / Syberka 100%`.

**Testy na PC**: 9 sprawdzeń jednostkowych obrotu dotyku (`dotykTrzebaOdwrocic`,
`dotykObroc180`) i scenariusz `kafelki_szerokosc` (18 sprawdzeń, zrzuty
ekranu z każdym napisem o deszczu). Razem 69 scenariuszy, 769 sprawdzeń,
588 jednostkowych.

**Z v1.5.1 na v1.5.2** zmieniają się: `src/main.cpp`,
`src/diagnostyka_panelu.h`, `src/dashboard_lvgl_poc.cpp`, `testy_host/`.
**Po wgraniu sprawdź**: obraz prosto; dotknięcie kafelka POMPA otwiera POMPA
(nie kafelek po przekątnej) — jeśli trafia w zły róg, w logu przy starcie
jest linia `tag=DOTYK …`; gdyby jej nie było albo dotyk dalej był odbity,
skasuj kalibrację (NVS `dotyk`) i zrób ją od nowa — zapisze się już z obrotem.

## Co zmienia v1.5.1

**Trzy poprawki snu na baterii po wgraniu v1.5.0 na płytkę** (uwagi z
24.11). Centrala bez zmian.

| Uwaga | Było (v1.5.0) | Jest (v1.5.1) |
|---|---|---|
| po wybudzeniu przyciskiem panel pokazywał ekran startowy z wersjami, „Laczenie z WiFi” i dopiero potem pulpit | ekran startowy jak przy zimnym starcie (bez pauzy 1,5 s) | **od razu pulpit LVGL** — kafelki z „--” pojawiają się na wyświetlaczu ok. 0,3 s po wybudzeniu (`tag=SEN zdarzenie=pulpit_po_wybudzeniu ms=…`), WiFi łączy się w tle tego widoku (BSSID i kanał centrali z pamięci RTC, bez skanu), dane wypełniają kafelki po 1–2 s. Ekran startowy z wersjami tylko przy starcie z zasilania/restarcie; linia `tag=PANEL zdarzenie=ekran_startowy` zostaje w logu zawsze |
| dotknięcie przyciemnionego ekranu od razu „klikało” kafelek pod palcem (otwierał się wykres, ustawienie…) | dotyk rozjaśniał i działał jak zwykły dotyk | **pierwsze dotknięcie przyciemnionego ekranu tylko rozjaśnia** — filtr w `lvgl_touch_read()` (`diag::DotykFiltr`): jeśli ekran jest przyciemniony, pierwsze naciśnięcie (do puszczenia palca) nie trafia do LVGL; następne dotknięcia normalnie |
| czasy 1 min / 5 min na sztywno | `SEN_PRZYCIEMNIJ_PO_MS`, `SEN_USPIJ_PO_MS` w `diagnostyka_panelu.h` | **ekran WYŚWIETLACZ, nowy wiersz „Na baterii”**: przycisk **„Przyciemnij po: 30 s / 1 min / 2 min / 5 min / 10 min / nigdy”** i **„Uśpij po: 2 min / 5 min / 10 min / 30 min / 1 godz. / nigdy”** — każde dotknięcie to następna wartość (lista zawija się), zielony przycisk = inaczej niż domyślnie. Zapis w NVS (`wyswietlacz/senPrzyIdx`, `senSpijIdx`), działa od razu (`tag=SEN zdarzenie=ustawienie przyciemnij_ms=… uspij_ms=…`). „Nigdy” dla snu nie wyłącza snu z powodu rozładowanego ogniwa (< 3,30 V) |

Układ ekranu WYŚWIETLACZ jest ściśnięty, żeby zmieścić szósty wiersz na
320 px (suwaki jasności i wiersze godzin ciaśniej; nic nie ubyło). Nieznany
indeks w NVS (np. z przyszłej wersji) → wartość domyślna.

**Testy na PC**: 28 nowych sprawdzeń jednostkowych (tabele opcji, „nigdy”,
filtr dotyku `dotykPrzepusc()`) i 5 scenariuszy (`sen_po_wybudzeniu`,
`sen_po_wybudzeniu_ladowarka`, `sen_ustawienia`, `sen_ustawienia_nigdy`,
`sen_ustawienia_nigdy_sen`). Filtr pierwszego dotknięcia sprawdzany jest
tylko jednostkowo — symulator „klika” kafelki zdarzeniem LVGL, z pominięciem
sterownika dotyku. Razem 68 scenariuszy, 749 sprawdzeń, 579 jednostkowych.

**Z v1.5.0 na v1.5.1** zmieniają się: `src/main.cpp`,
`src/diagnostyka_panelu.h`, `src/lvgl_port.cpp`, `src/dashboard_lvgl_poc.cpp`,
`src/dashboard_lvgl_poc.h`, `testy_host/`. Kablem albo przez centralę
(`/update_panel`). **Po wgraniu sprawdź**: przycisk budzi panel prosto na
pulpit (bez „WYSWIETLACZ CO”); dotknięcie przyciemnionego ekranu tylko
rozjaśnia; na ekranie WYŚWIETLACZ wiersz „Na baterii” mieści się nad dolną
krawędzią, a wybrany czas zostaje po restarcie.

## Co zmienia v1.5.0

**Praca na baterii: przyciemnienie po minucie, głęboki sen po pięciu,
budzenie przyciskiem albo ładowarką** (krok 3 planu z
`WYNIKI_SZUKANIA_PANEL_LCD_2026-11-18.md`; tematy B1/B5 i 14). Sprzęt
zasilania panelu jest zlutowany i sprawdzony (20.11: TP4056 + MT3608,
dzielnik 100k/100k na GPIO34 — odczyt 3,32 V/1 % i 3,97 V/76 % zgodny z
multimetrem, GPIO35 z 10k do 3V3, brzęczyk przez C945 na GPIO13, przycisk
GPIO14 → 1 kΩ → GND; rysunki: `docs/schemat-zasilania/`). Kod snu
(`idzSpac()`), który od v1.4.4 nikt nie wołał, jest wreszcie podpięty — pod
LVGL.

| Sytuacja | Było (v1.4.7) | Jest (v1.5.0) |
|---|---|---|
| **na baterii** (ogniwo na dzielniku, TP4056 bez USB), 1 min bez dotyku | nic | podświetlenie **5 %** (`tag=SEN zdarzenie=przyciemnienie`); panel pracuje dalej, dane i alarmy jak dotąd |
| dotknięcie szyby albo **przycisk GPIO14** w czasie pracy | — | jasność wraca od razu (dzienna albo nocna wg harmonogramu), licznik od nowa (`tag=SEN zdarzenie=jasnosc powod=dotyk`) |
| na baterii, 5 min bez dotyku | nic | **głęboki sen** (`tag=SEN zdarzenie=usypianie powod=bez_dotyku napiecie=3.90V bez_dotyku_s=300`): podświetlenie 0, ILI9488 Sleep IN, `gpio_hold_en` na GPIO21 (podświetlenie) **i GPIO13 (brzęczyk)** |
| budzenie | przycisk GPIO14 (ext0) — kod był, nie działał | **przycisk GPIO14** (ext0, stan niski) **albo włożenie ładowarki** (ext1 na GPIO35: TP4056 ściąga CHRG/STDBY do masy). Log: `tag=ZASILANIE zdarzenie=wybudzenie zrodlo=przycisk\|usb`. Po wybudzeniu pełny start panelu (kilka sekund), bez pauzy ekranu startowego |
| **na USB** (ładowarka w TP4056, z ogniwem albo bez) | nic | **nic** — dokładnie jak dotąd, żadnego przyciemniania ani snu |
| alarm (centrala zgłasza albo brzęczyk gra) | — | sen i przyciemnienie wstrzymane, ekran alarmu jasny (`tag=SEN zdarzenie=sen_wstrzymany powod=alarm`, raz) |
| aktualizacja panelu przez centralę | — | wstrzymane tak samo (`powod=ota`) |
| ogniwo **poniżej 3,30 V** bez ładowarki | nic (ogniwo rozładowałoby się do odcięcia) | napis **„BATERIA ROZLADOWANA / Podlacz ladowarke. Panel usypia.”** przez 2,5 s i sen od razu, także zaraz po dotknięciu (`powod=bateria_rozladowana`). W alarmie panel czeka do **3,10 V** (`powod=bateria_krytyczna`) |
| pierwszy pomiar baterii | 30 s po starcie (wskaźnik przez pół minuty „USB”) | **od razu po starcie**, potem co 30 s |

Progi są w `src/diagnostyka_panelu.h`, sekcja `[v1.5.0 SEN]`
(`SEN_PRZYCIEMNIJ_PO_MS`, `SEN_USPIJ_PO_MS`, `SEN_JASNOSC_PROC`,
`SEN_NAPIECIE_MIN_V`, `SEN_NAPIECIE_KRYT_V`); decyzja to czysta funkcja
`diag::senDecyzja()`, liczona co sekundę w `senKrok()` (`main.cpp`).
Licznik bezczynności prowadzi LVGL (`lv_disp_get_inactive_time()`, ten sam,
którego od v1.4.0 używa aktualizacja); liczy się od końca `setup()`.

**Pomiary z ogniwa (24.11, multimetr szeregowo w OUT+ TP4056 → VIN+ MT3608,
WiFi, pulpit):** ekran 100 % — **110 mA** przy 80 MHz (skoki do 150),
**117–126 mA** przy 160 MHz (do 140), **130 mA** przy 240 MHz (do 160);
ekran 5 % — **45–55 mA**; **głęboki sen — 2 mA** (cel był < 10 mA). Skoki to
nadajnik WiFi. Docelowe ogniwo (24.11): jedno **5000–5500 mAh** (zamiast
dwóch z Cubota), licząc ~4300 mAh do progu 3,30 V: jasny ekran **ok. 39 h**
przy 80 MHz (ok. 33 h przy 240 MHz), przyciemniony **ok. 4 dni**, we śnie
**ok. 3 miesiące**; ładowanie 1 A (R_PROG 1,2 kΩ = 0,2 C) ok. 6 h. Taktowanie z ogniwa
robi większą różnicę niż na USB (−20 mA z ogniwa między 240 a 80 MHz);
ustawia się je na ekranie ZASILANIE i zostaje w NVS; domyślne nadal 240 MHz.
Dla porównania pomiar z 20.11 testerem USB przed TP4056 (5 V, bez ogniwa):
ekran 100 % 254/243/234 mA przy 240/160/80 MHz, ekran 5 % 157 mA, brzęczyk
+7 mA — te liczby są 2–3× wyższe, niż wynika z pomiaru z ogniwa po
przeliczeniu mocy, więc jeden z przyrządów zawyża albo zaniża; do
rozstrzygnięcia jednym miernikiem po obu stronach.

**Testy na PC** (`testy_host/uruchom_testy.sh`): 24 nowe sprawdzenia
jednostkowe `senDecyzja()` i 6 scenariuszy `sen_*` (55 sprawdzeń): minuta →
5 %, dotyk i przycisk przywracają, 5 min → `esp_deep_sleep_start()` z hold na
GPIO21/13 i budzeniem ext0 (GPIO14) + ext1 (GPIO35); na USB (z ogniwem i
bez) nigdy; wyjęcie i włożenie ładowarki; alarm i aktualizacja wstrzymują;
3,25 V → napis i sen od razu; 3,25 V w alarmie — nie, 3,05 V — tak. Atrapy:
`esp_deep_sleep_start()` (jak `ESP.restart()`: kończy pętlę), `ext1`,
`gpio_hold_en/dis`. `pomiar_obciazenia.sh` mierzy stany A–F na USB (na
baterii panel by usnął), a na końcu podaje, po ilu sekundach na baterii
ekran przygasł i panel usnął. Razem 63 scenariusze, 710 sprawdzeń.

**Z v1.4.7 na v1.5.0** zmieniają się: `src/main.cpp`,
`src/diagnostyka_panelu.h`, `src/dashboard_lvgl_poc.cpp`,
`src/dashboard_lvgl_poc.h`, `testy_host/`, `docs/schemat-zasilania/`. Można
wgrać kablem albo przez centralę (`/update_panel`). Centrala bez zmian
(3.58.10 zostaje). **Po wgraniu sprawdź** (szczegóły: `docs/schemat-zasilania/README.md`,
„Sprawdzenie v1.5.0 / v1.5.1”): na baterii bez ładowarki po minucie ekran przygasa,
po pięciu gaśnie; przycisk budzi; ładowarka budzi; na ładowarce nic z tego
się nie dzieje.

## Co zmienia v1.4.7

**Ekran ZASILANIE: taktowanie procesora i moc nadajnika WiFi do wyboru**
(audyt z 18.11, tematy 11 i 18 — krok 6 planu). Ruch do centrali i reszta
panelu bez zmian.

Nikt nie zmierzył jeszcze tego panelu miernikiem (audyt szacował 120–160 mA
przy pracy i 0,11 mA w deep sleep), a RSSI przy centrali też nie był znany,
więc zamiast wpisać wartości na sztywno, v1.4.7 daje **przełączniki i żywy
odczyt** — porównanie poboru prądu robi się testerem USB w przelotce
(albo multimetrem szeregowo), bez komputera:

| Co | Było (v1.4.6) | Jest (v1.4.7) |
|---|---|---|
| drugi pulpit (gest w bok) | kafelki WYKRESY, WYŚWIETLACZ | trzeci kafelek **ZASILANIE** (ikona błyskawicy) |
| taktowanie procesora | 240 MHz na stałe | przycisk **240 → 160 → 80 MHz** (kolejne dotknięcia); zmiana od razu (`setCpuFrequencyMhz()`), zapis w NVS (`wyswietlacz/cpuIdx`), po restarcie wraca. Poniżej 80 MHz radio nie działa, więc niższych wartości nie ma |
| moc nadajnika WiFi | domyślna 19,5 dBm | przycisk **19,5 → 15 → 11 → 8,5 dBm**; `WiFi.setTxPower()` **dopiero po `WiFi.mode(WIFI_STA)`** (wcześniej zwraca błąd — temat 18) i cicho ponownie po każdym `WiFi.begin()`; zapis w NVS (`wyswietlacz/txIdx`) |
| odczyt pod przyciskami | — | „Sygnał WiFi: −58 dBm (dobry)” — **RSSI panelu** (nie centrali), „Procesor: 80 MHz” (`getCpuFrequencyMhz()`), „Nadajnik: 15 dBm” (`WiFi.getTxPower()`) — to, co układ **naprawdę** robi; odświeżane co 2 s |
| słaby sygnał | — | poniżej −77 dBm (≤ 3 kreski ikony WiFi) pomarańczowe ostrzeżenie „Słaby sygnał — nie obniżaj mocy nadajnika” |
| log `tag=PANEL` (co 30 s) | `… rssi=-45 ap_przy_starcie=…` | `… rssi=-45 cpu_mhz=80 tx_dbm=15.0 tx_ok=1 ap_przy_starcie=…` |
| log przy starcie i zmianie | — | `tag=ZASILANIE zdarzenie=cpu kiedy=start\|ekran cel_mhz=80 cpu_mhz=80 wynik=1` i `tag=ZASILANIE zdarzenie=nadajnik kiedy=… cel_dbm=15.0 tx_dbm=15.0 wynik=1` |

**Domyślnie nic się nie zmienia:** po wgraniu panel pracuje jak v1.4.6
(240 MHz, 19,5 dBm), dopóki ktoś nie dotknie przycisków. Taktowanie
przełącza się na końcu `setup()` — kalibracja dotyku, łączenie i pierwsze
rysowanie idą zawsze na 240 MHz. Przy 80 MHz APB (80 MHz) się nie zmienia,
więc SPI ekranu (27 MHz), PWM podświetlenia i brzęczyka, UART i `millis()`
działają jak dotąd; wolniej jest **tylko** liczenie: rysowanie LVGL (~3×
dłużej, wciąż daleko od 15 s watchdoga), parsowanie JSON, pobieranie OTA.
Podświetlony na zielono przycisk = ustawienie inne niż domyślne.

**Jak zmierzyć.** Tester USB w przelotce zasilania (albo multimetr szeregowo),
pulpit bez zmian, pompa stoi (stan A z `pomiar_obciazenia.sh` — najczęstszy).
Odczyt mA przy 240 MHz / 19,5 dBm, potem przełącz na ekranie ZASILANIE i
odczekaj kilkanaście sekund na każde z ustawień: 160 MHz, 80 MHz, potem
nadajnik 15 / 11 / 8,5 dBm. Linie `tag=PANEL` z `cpu_mhz=`/`tx_dbm=` co 30 s
pozwalają potem dopasować odczyty do ustawień. Co obserwować przy obniżonej
mocy nadajnika: `rozl_n=` w `tag=PANEL` (liczba rozłączeń WiFi) i
`status_blad=` — jeśli rosną, wróć do wyższej mocy. Spodziewany rząd
wielkości (z kart katalogowych ESP32, nie z pomiaru tego panelu): 240 → 80 MHz
oszczędza ok. 20–30 mA; nadajnik 19,5 → 11 dBm zauważalnie mniej, bo panel
nadaje krótko (zapytanie co 2 s). Wynik wpisz do
`WYNIKI_SZUKANIA_PANEL_LCD_2026-11-18.md`, krok 6.

**Testy na PC** (`testy_host/uruchom_testy.sh`): 3 nowe scenariusze
`zasilanie`, `zasilanie_po_restarcie`, `zasilanie_zly_indeks` (56 sprawdzeń):
domyślne wartości, `setTxPower()` nigdy przed `WiFi.mode()`, przyciski i NVS,
odczyt i ostrzeżenie, ponowne ustawienie mocy po `WiFi.begin()` bez
dodatkowych linii logu, nieznany indeks z NVS → domyślne. Atrapy:
`setCpuFrequencyMhz()`/`getCpuFrequencyMhz()` (przyjmuje tylko 240/160/80),
`WiFi.mode()`/`setTxPower()`/`getTxPower()` (błąd przed startem radia).
Razem 57 scenariuszy, 655 sprawdzeń.

**Z v1.4.6 na v1.4.7** zmieniają się: `src/main.cpp`,
`src/dashboard_lvgl_poc.cpp`, `src/dashboard_lvgl_poc.h`, `src/ikony.h`,
`src/ikony_lvgl.h`, `testy_host/`. Można wgrać kablem albo przez centralę
(`/update_panel`). Centrala bez zmian (3.58.8 zostaje).

## Co zmienia v1.4.6

**Wersje panelu i centrali na ekranie + porządki po logach z płytki.**
Zgłoszenie: „przy starcie LCD nie pokazuje wersji — jest tylko *Szukam
centrali* / *Łączenie z WiFi*; chcę wersję panelu i wersję centrali”. Ruch do
centrali i logika panelu bez zmian.

> **Erratum (19.11, po próbie na płytce): wersję centrali panel pokaże dopiero
> z centralą 3.58.8.** Pierwotny opis („pole `fw` w `/api/status` istnieje od
> dawna”) był błędny: centrala do 3.58.7 wysyłała `"fw"` tylko w JSON-ie do
> Firebase i w `/api/lan/status`, a panel czyta `/api/status`
> (`wifiZbudujJsonStatus()`), gdzie tego pola nie było — stąd „Centrala -” mimo
> połączenia. Testy na PC tego nie wykryły, bo atrapa centrali podawała `fw`.
> Naprawa po stronie centrali: **3.58.8**
> (`firmware-patch/archiwum/v3.58.8-fw-w-statusie/`, jedna linia) — panel v1.4.6 bez
> zmian, po wgraniu centrali wersja pojawia się przy najbliższym statusie.
> Żeby to się nie powtórzyło: `testy_host/sprawdz_pola_statusu.py` (krok
> `[1b]` w `uruchom_testy.sh`) porównuje listę pól czytanych przez panel z
> polami, które naprawdę wystawia `wifiZbudujJsonStatus()` w najnowszym pliku
> centrali w repozytorium — na 3.58.6/3.58.7 zgłasza brak `fw`, na 3.58.8
> przechodzi.

| Co | Było (v1.4.5) | Jest (v1.4.6) |
|---|---|---|
| ekran startowy (TFT_eSPI, zanim LVGL przejmie wyświetlacz) | tylko „Szukam centrali” → „Laczenie z WiFi” | u góry **„WYSWIETLACZ CO”** (font 4) i **„Panel v1.4.6”** przez cały czas łączenia; po pierwszej odpowiedzi centrali **„Centrala v3.58.8”** (albo „Centrala: brak odpowiedzi” / „Centrala: wersja nieznana” przy centrali bez pola `fw` — czyli do 3.58.7, patrz erratum) i ekran stoi jeszcze **1,5 s**, żeby dało się to przeczytać (`EKRAN_START_POKAZ_MS`). Tylko przy zimnym starcie — po wybudzeniu z deep sleep bez pauzy. Napisy ASCII (czcionki TFT_eSPI nie mają polskich liter, jak dotąd) |
| ekran WYŚWIETLACZ (drugi pulpit → zębatka) | — | w lewym górnym rogu na stałe `Panel v1.4.6` / `Centrala v3.58.8` (`lvgl_dashboard_poc_ustaw_wersje()`); „Centrala -” dopóki centrala nie odpowie albo gdy jest starsza niż 3.58.8 i nie podaje `fw`; po aktualizacji centrali napis zmienia się sam przy następnym statusie. Po `/update_panel` widać na ekranie, co faktycznie działa — bez kabla |
| log `tag=PANEL` | `centrala=sterownik sym=…` | `centrala=sterownik centrala_fw=v3.58.6 sym=…`; przy starcie dodatkowa linia `tag=PANEL zdarzenie=ekran_startowy panel=v1.4.6 centrala=v3.58.6` |
| filtr pól statusu | 46 pól | 47 (`diag::POLA_STATUSU_CZYTANE[]` + `"fw"`; bez tego wpisu ArduinoJson pominąłby pole — test jednostkowy to pilnuje) |
| kafelek „WYŚWIETLACZ” na drugim pulpicie | ostatnia litera obcięta (napis 109 px na karcie 114 px od x=8) | cały: gdy napis nie mieści się z marginesem, `kafelek_launcher()` ściska litery o 1 px (→ 97 px); „WYKRESY” bez zmian |
| GPIO35 (`USB_DETECT_PIN`) | `pinMode(35, INPUT_PULLUP)` → w logu przy każdym starcie `E gpio: gpio_pullup_en(85): GPIO number error (input-only pad has no internal PU)` | `INPUT` — GPIO35 nie ma wewnętrznego pull-upu, komunikat znika. **Zewnętrzne 10 kΩ do 3V3 jest obowiązkowe** (komentarz przy `USB_DETECT_PIN`); bez niego pin pływa |
| NVS `ota_panel` | `Preferences::begin(…, true)` → `[E][Preferences.cpp:47] nvs_open failed: NOT_FOUND` przy każdym starcie panelu, który nigdy nie zaczynał aktualizacji | otwierana do zapisu (zakłada pustą przestrzeń po cichu, jednorazowo kilkanaście bajtów NVS); odczyt bez zmian |

Testy na PC: nowy scenariusz **`wersje_na_ekranie`** (17 sprawdzeń: napisy
ekranu startowego, 1,5 s pauzy przy zimnym starcie, linia logu, etykieta na
WYŚWIETLACZ i jej odstęp od tytułu, zmiana wersji centrali bez restartu
panelu, centrala bez pola `fw`, kafelek bez obcięcia); atrapa centrali podaje
`"fw"`. Zrzuty: `wersje_na_ekranie_{1_drugi_pulpit,2_wyswietlacz_wersje}.bmp`.
Koszt: +16 B RAM (`StanPieca::centralaFw`), jedna etykieta LVGL więcej.
Cała paczka testów (55 scenariuszy, 527 sprawdzeń jednostkowych) zielona,
także z AddressSanitizer/UBSan. `pomiar_pamieci.sh`: sterta po starcie
**132 056 B** (v1.4.5: 131 736 B — +320 B: etykieta wersji na ekranie
WYŚWIETLACZ i 16 B w `StanPieca`), przyrost po 10 min pracy 0 B, limity w
normie. `pomiar_obciazenia.sh`: połączenia HTTP i prośby o pamięć jak w
v1.4.5 (31,0 / 31,0 / 31,0 / 28,8 / 31,2 / 31,0 na minutę; 2 820 / 5 216 /
2 871 / 319 / 5 298 / 2 816 — o ok. 60 więcej na minutę: `centrala_fw=` w
logu `tag=PANEL` i odczyt pola `fw`), rysowane piksele bez zmian. **Nie
budowane w PlatformIO** — na płytce warto obejrzeć ekran startowy (napisy
„Panel v1.4.6” / „Centrala v3.58.x”) i sprawdzić w logu, że zniknęły
`gpio_pullup_en(85)` i `nvs_open failed: NOT_FOUND`.

Równolegle wyszła centrala **3.58.7** (`firmware-patch/archiwum/v3.58.7-start-telegram/`):
wiadomość startowa na Telegram z wersją i powodem restartu, czytelniejsze
ostrzeżenie TAGCHECK, bez ostrzeżenia kompilacji; zaraz po niej **3.58.8**
(`firmware-patch/archiwum/v3.58.8-fw-w-statusie/`) z polem `fw` w `/api/status` (erratum
wyżej). Panel v1.4.6 działa z każdą centralą; wersję centrali na ekranie
pokazuje od 3.58.8.

> **Uwaga (19.11, po wgraniu 3.58.8 na płytkę): 3.58.7 i 3.58.8 były robione na
> 3.58.6 z repozytorium, a na płytce chodziła 3.57.13 z Dysku Google** (linia
> 3.57.10–3.57.13 z „Zew 2” = temperaturą DHT22 nigdy nie trafiła do repo).
> Wgranie 3.58.8 zdjęło z płytki `t_zewn_2` — seria „Zew 2” zniknęła z wykresu
> w aplikacji. Naprawa: **3.58.9** (`firmware-patch/archiwum/v3.58.9-zew2-scalenie/`) =
> 3.57.13 + wszystkie zmiany 3.58.0–3.58.8 + filtr przekłamanych ramek DHT22.
> Panel LCD bez zmian (`/api/status` 3.58.9 ma wszystkie pola, które panel czyta —
> `sprawdz_pola_statusu.py` przechodzi).
> Zaraz po niej **3.58.10** (`firmware-patch/archiwum/v3.58.10-zew2-ponowienie/`): ponowienie
> odczytu DHT22 po błędzie po 5 s i wygaszanie Zew 2 255 s zamiast 135 s — bez tego
> każdy nieudany odczyt robił 2–4 min przerwy w Zew 2. Panel LCD bez zmian.
> **3.58.11** (`firmware-patch/archiwum/v3.58.11-alarm-dymu-po-symulacji/`): alarm dymu wywołany
> wyłącznie symulacją gaśnie w ≤ 5 s po jej wyłączeniu (dotąd czekał 2,5–3 min na świeży
> odczyt MQ); alarm z prawdziwego pomiaru bez zmian. Nowe pole `/api/status`
> `dym_alarm_sym` — panel LCD go nie czyta, bez zmian w panelu.

**Z v1.4.5 na v1.4.6** zmieniają się: `src/main.cpp`,
`src/dashboard_lvgl_poc.cpp`, `src/dashboard_lvgl_poc.h`,
`src/diagnostyka_panelu.h`, `testy_host/`. Można wgrać kablem albo przez
centralę (`/update_panel`).

## Co zmienia v1.4.5

**Polskie litery na ekranie** (punkt **D** / temat 23 z
`WYNIKI_SZUKANIA_PANEL_LCD_2026-11-18.md`). Centrala bez zmian; ruch do
centrali, zużycie RAM i logika panelu bez zmian — zmienia się tylko to, co
widać na wyświetlaczu.

| Co | Było (v1.4.4) | Jest (v1.4.5) |
|---|---|---|
| czcionki | wbudowane w LVGL `lv_font_montserrat_14/20/28` — 158 glifów (ASCII, °, •, ikony `LV_SYMBOL_*`), **bez** polskich liter; stąd „CISNIENIE”, „WILGOTNOSC”, „POKOJ”, „RECZNY”, „WLACZ” na ekranie | własne `src/czcionki/lv_font_pl_14/20/28.c` — ten sam Montserrat Medium, wygenerowany skryptem LVGL `built_in_font_gen.py` (4 bpp, bez kompresji, jak wbudowane) z **18 polskimi literami** ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ więcej (176 glifów). Wbudowane wyłączone w `include/lv_conf.h` (`LV_FONT_MONTSERRAT_* 0`, `LV_FONT_DEFAULT = &lv_font_pl_14`) — nic się nie dubluje. Instrukcja odtworzenia w `src/czcionki/CZYTAJ.txt` |
| flash | 13 633 + 21 789 + 37 285 B = 72 707 B na czcionki | 14 904 + 23 928 + 40 956 B = 79 788 B → **+7 081 B** (+1 271 / +2 139 / +3 671 B; pliki `.o` z `-Os`, wskaźniki 32-bitowe). RAM: **0 B** (tablice `const` we flashu) |
| wysokość linii | 16 / 22 / 30 px | 17 / 24 / 31 px — kreski nad Ź/Ż/Ś/Ć/Ń/Ó sięgają o 1 px wyżej niż `\\`, a ogonki Ą/Ę o 1 px niżej niż `(`, więc generator podnosi wysokość linii; etykiety są o 1–2 px wyższe, układ ekranów ten sam (zrzuty w `testy_host/` wyglądają jak dotąd). Jedyna poprawka układu: znacznik centrali w nagłówku pulpitu („SYMULACJA: zewn”, „CENTRALA MILCZY 14 s”) stoi na y=4 zamiast 5 — litery leżą dokładnie tam, gdzie dotąd, a etykieta nie styka się z obszarem cienia kafelków (inaczej każda zmiana napisu rysowałaby też brzeg kafelków: w stanie D `pomiar_obciazenia.sh` 511 zamiast 319 próśb o pamięć na minutę) |
| napisy LVGL | bez ogonków | po polsku: POKÓJ, CIŚNIENIE, WILGOTNOŚĆ, ŚR, WŁĄCZ/WYŁĄCZ, WŁ./WYŁ., RĘCZNY, PRÓG (przegrzania, dymu, odchylenia), POŻAR / DYM, „Piec CO powyżej progu”, WYŚWIETLACZ, „Jasność w dzień/nocy”, „Aż do godz.”, POWRÓT, Wewnętrzna, POKAŻ WYKRES, NIEPEŁNE, wszystkie napisy błędów ekranu Wykresy („Spróbuj ponownie”, „zabrakło pamięci”…), nakładka OTA („Łączenie z centralą…”, „Nie wyłączaj zasilania…”), pasek błędu polecenia („POLECENIE NIE DOSZŁO DO CENTRALI”, „CENTRALA ODRZUCIŁA POLECENIE”), nagłówek pulpitu („BRAK PAMIĘCI”, „ZŁA ODPOWIEDŹ”, „BŁĄD EKRANU”) |
| **celowo bez zmian** | — | log Seriala i tokeny wysyłane centrali (ASCII, jak dotąd); napisy rysowane **TFT_eSPI** przed startem LVGL („Szukam centrali”, „Laczenie z WiFi”, kalibracja dotyku, „BRAK PAMIECI - RESTART”) — czcionki TFT_eSPI nie mają polskich liter, a to ekrany na kilka sekund |

Testy na PC: nowy scenariusz **`polskie_litery`** — trzy czcionki mają
wszystkie 18 liter oraz ° i •; **każdy znak każdej etykiety na każdym ekranie**
(także ukrytym) ma glif w czcionce, która ją rysuje (brak glifu to pusty
prostokąt na wyświetlaczu, którego inaczej nikt by nie zauważył); to samo dla
napisów składanych w trakcie pracy (nagłówek, pasek błędu, OTA, progi); na
żadnym ekranie nie został napis „odogonkowiony”. Zrzuty:
`polskie_litery_{1_pulpit,2_pasek_bledu,3_pompa,4_serwo,5_drugi_pulpit,6_wyswietlacz}.bmp`.
53 scenariusze / 582 sprawdzenia, 527 jednostkowych, ASan/UBSan, nagłówki
rdzenia 3.3.8 — zielone. `pomiar_obciazenia.sh`: połączenia i prośby o pamięć
jak w v1.4.4 (31,0 / 31,0 / 31,0 / 28,8 / 31,2 / 31,0 na minutę; 2 760 / 5 156 /
2 811 / 319 / 5 238 / 2 756 — w E o 1 więcej: dłuższy napis „WŁĄCZ”),
rysowanych pikseli o 2–3 % więcej w stanach A i C (etykiety o 1–2 px
wyższe). `pomiar_pamieci.sh`: sterta po starcie **131 736 B** (v1.4.4:
131 680 B — +56 B na dłuższe napisy UTF-8 w etykietach: „ą” to 2 bajty),
reszta bez zmian. **Nie budowane w PlatformIO i nie sprawdzane na
płytce** — na płytce warto obejrzeć pulpit (POKÓJ, CIŚNIENIE, WILGOTNOŚĆ, ŚR),
ekran POMPA (WŁĄCZ/WYŁĄCZ) i SERWO (RĘCZNY) i porównać rozmiar programu w
logu PlatformIO (`Flash: [...] used ...`) z v1.4.4: oczekiwane ok. +7 kB.

Uwaga z zrzutów (było tak samo w v1.4.4): na drugim pulpicie napis kafelka
„WYŚWIETLACZ” jest przycięty na ostatniej literze (kafelek 114 px);
„WYSWIETLACZ” miał tę samą szerokość. Poprawione w v1.4.6.

**Z v1.4.4 na v1.4.5** zmieniają się: `src/czcionki/` (nowy katalog),
`include/lv_conf.h`, `src/dashboard_lvgl_poc.cpp`, `src/main.cpp`,
`src/diagnostyka_panelu.h`, `src/ikony.h` (komentarz), `testy_host/`.
Można wgrać kablem albo przez centralę (`/update_panel`).

## Co zmienia v1.4.4

**Porządki w kodzie — zachowanie bez zmian** (krok 7 z
`WYNIKI_SZUKANIA_PANEL_LCD_2026-11-18.md`, rozdział 4 = znaleziska **C1**,
**C7**, **C8** z audytu). Ekran, dotyk, ruch do centrali i zużycie pamięci
sterty są **takie same jak w v1.4.3**; centrala bez zmian. To wydanie można
pominąć bez straty — służy temu, żeby kolejne kroki (3 i 6) robić w
czytelnym pliku.

| Co | Było (v1.4.3) | Jest (v1.4.4) |
|---|---|---|
| **C1** `src/main.cpp` | 5 922 linii, w tym **dwa niebudowane programy** przełączane makrami: stary pulpit rysowany wprost na TFT (`LVGL_POC_TEST=0`, ok. 1 400 linii: `rysuj*()`, `obsluzDotyk()`, ekrany, kafelki, ikony) i lokalna symulacja danych bez centrali (`LVGL_POC_SYMULACJA=1`, ok. 350 linii); martwe ogony `setup()`/`loop()` za `return;` | **4 500 linii**, jeden program (LVGL + WiFi/API), bez makr. Celowo **zostają** `zarejestrujAktywnosc()`/`idzSpac()` i pomiar baterii — to gotowy kod pod krok 3 (sekcja ZASILANIE ma o tym notatkę) |
| **C1** `src/dashboard_lvgl_poc.cpp` | martwy pośredni ekran „SERWO – WYBIERZ OŚ” (`serwo_wybor_*`, `kafelek_serwo()`), usunięty z nawigacji dawno temu | usunięty także z kodu |
| **C7** drobiazgi | nieużywane `CENTRALA_HOST`/`CENTRALA_PORT`/`HTTP_TIMEOUT_MS` (prawdziwe wartości są w `SiecCfg` w `siec_nieblokujaca_LCD.h`); dwie identyczne gałęzie w `aktualizujSezon()`; literówki | usunięte / scalone / poprawione |
| **C8** ostrzeżenia kompilatora | testy na PC kompilowały pliki firmware'u z `-w` (wszystkie ostrzeżenia wyłączone); PlatformIO z domyślnymi | `-Wall -Wextra` dla `src/` w `platformio.ini` (`build_src_flags`, nie dotyka bibliotek) i w `testy_host/uruchom_testy.sh`; poprawione 1 `%lu` na `uint32_t` i 4 nieużywane parametry; **zero ostrzeżeń** na PC (gcc). Wyjątek: `-Wno-format-truncation` (ucinanie `snprintf()` do bufora o znanej długości jest zamierzone) |

Liczby z PC (`testy_host/`): `pomiar_obciazenia.sh` **identyczne** z v1.4.3
(31,0 / 31,0 / 31,0 / 28,8 / 31,2 / 31,0 połączeń na minutę w stanach A–F;
2 760 / 5 156 / 2 811 / 319 / 5 237 / 2 756 próśb o pamięć); `pomiar_pamieci.sh`:
sterta po starcie **131 680 B** i szczyt odczytu **2 664 B** bez zmian,
zmienne statyczne **6 646 → 6 198 B** (znikły tablice przycisków i sprite
starego pulpitu). 52 scenariusze / 550 sprawdzeń, 527 jednostkowych,
ASan/UBSan, nagłówki rdzenia 3.3.8 — wszystko zielone. Nie budowane w
PlatformIO i nie sprawdzane na płytce: na płytce warto obejrzeć, czy pierwsza
linia Seriala po starcie to `=== LVGL + WiFi/API centrali ===` i czy
kompilator Espressif (xtensa) nie zgłasza ostrzeżeń, których gcc na PC nie
widzi — każde takie jest do poprawienia, nie do ukrycia.

**Z v1.4.3 na v1.4.4** zmieniają się: `src/main.cpp`, `src/dashboard_lvgl_poc.cpp`,
`src/lvgl_port.cpp`, `src/lvgl_port.h`, `src/siec_nieblokujaca_LCD.h`,
`platformio.ini`, `testy_host/`. Można wgrać kablem albo przez centralę
(`/update_panel`) — albo nie wgrywać wcale.

## Co zmienia v1.4.3

**Mniej gadania z centralą** (krok 5 z
`WYNIKI_SZUKANIA_PANEL_LCD_2026-11-18.md`, rozdział 4 = znaleziska **B4**
i **A2** z audytu). Ekran pokazuje to samo co v1.4.2; centrala bez zmian
(te same adresy, te same ciała POST).

| Co | Było (v1.4.2) | Jest (v1.4.3) |
|---|---|---|
| **B4** odczyt `/api/ustawienia-get` | co 5 s, zawsze — 12 z 42 połączeń na minutę (17 280 na dobę) po liczby, które ogląda tylko ekran ustawień | **co 5 s tylko przy otwartym ekranie ustawień** (serwo, pompa, dym, próg przegrzania) i **od razu przy jego otwarciu**; w tle **co 60 s**; po własnym poleceniu od razu, jak dotąd (`diag::RytmUstawien`) |
| **B4** tryb pompy i tryb serwa na pulpicie | tylko z `/api/ustawienia-get` — zmiana z telefonu / strony WWW doszłaby do pulpitu dopiero przy następnym odczycie ustawień | także z `/api/status` (pola `wybor`, `tryb_serwa`, co 2 s) — pulpit widzi zmianę w 2–3 s; ta sama ochrona przed starą wartością po własnym poleceniu co w v1.4.2 |
| **A2** rozpakowywanie odpowiedzi `/api/status` (ArduinoJson) | wszystkie ~80 pól kopiowane do pamięci panelu, osobna prośba o pamięć na każde, 30 razy na minutę | **filtr**: tylko 46 pól, które panel czyta (`diag::POLA_STATUSU_CZYTANE[]`); filtr budowany raz; test na PC pilnuje, że każde `doc["…"]` z kodu jest na liście. Odpowiedź ustawień celowo bez filtra — przychodzi raz na minutę |

Pomiar `testy_host/pomiar_obciazenia.sh`, pulpit w spoczynku (stan A):
**połączeń na minutę 42 → 31**, **próśb o pamięć na minutę 5 506 → 2 760**
(463 kB → 312 kB); z pracującą pompą 7 902 → 5 156; gdy centrala milczy,
36 → 28,8 połączeń. Pamięć (`pomiar_pamieci.sh`, model 32-bit): filtr
trzyma na stałe ok. **2,4 kB** sterty (po starcie 129 324 → 131 680 B), za to
szczyt przy jednym odczycie statusu spada z **5 324 do 2 664 B** — najgorsza
chwila (wykres na ekranie + odczyt) wychodzi na to samo, a sterta jest
dwa razy rzadziej dzielona. Zmienne statyczne 6 566 → 6 646 B. Pełne tabele:
`testy_host/README.md`.

Testy na PC: 52 scenariusze (nowy: `ustawienia_na_zadanie`;
`ustawienia_milcza` trzyma teraz otwarty ekran ustawień, bo tylko wtedy panel
pyta co 5 s) + 527 sprawdzeń jednostkowych (rytm odczytu, kompletność
filtra) + ASan/UBSan + nagłówki rdzenia 3.3.8.

**Z v1.4.2 na v1.4.3** zmieniają się cztery pliki w `src/`: `main.cpp`,
`diagnostyka_panelu.h`, `dashboard_lvgl_poc.cpp`, `dashboard_lvgl_poc.h`.
Można wgrać kablem albo przez centralę (`/update_panel`).

## Co zmienia v1.4.2

**Polecenia z dotyku nie giną i koniec restartów bez centrali** (krok 4 z
`WYNIKI_SZUKANIA_PANEL_LCD_2026-11-18.md`, rozdział 4 = znalezisko **C4**
z audytu, oraz **B6**). Krok 3 (sen na baterii) celowo później — czeka na
podłączenie baterii i przycisku do płytki.

| Co | Było (v1.4.1) | Jest (v1.4.2) |
|---|---|---|
| **C4** drugie dotknięcie w czasie, gdy poprzednie polecenie jeszcze idzie do centrali (100–400 ms) | szło do kosza (`poprzednia komenda jeszcze w toku, pomijam`): przy szybkim klikaniu `+` ginęło co drugie, przy przytrzymanym przycisku większość; ekran pokazywał liczbę, której centrala nie dostała, a następny odczyt ustawień „cofał” ją bez słowa | **kolejka poleceń** (`diag::KolejkaPolecen`): polecenie czeka, aż kanał się zwolni; dla tego samego pola liczy się ostatnia wartość; pole zmieniane w kolejce czeka 200 ms ciszy — przytrzymany przycisk to **jeden–dwa POST-y** z końcową wartością zamiast dwudziestu; pojedyncze dotknięcie przy wolnym kanale idzie od razu, jak dotąd |
| **C4** odczyt ustawień, który wystartował przed końcem polecenia | nadpisywał pole starą wartością | pole zmieniane (w kolejce, w locie, zakończone po starcie odczytu) **zostaje z ekranu**; log `tag=KOMENDA zdarzenie=stara_wartosc_pominieta pola=`; po ostatnim poleceniu serii nowy odczyt — wtedy wartość centrali jest wiążąca (np. gdy przytnie zakres) |
| **C4** `pobierzUstawienia()` w czasie trwającego odczytu | prośba przepadała (ekran ze starą wartością nawet 5 s) | odczyt rusza ponownie zaraz po bieżącym |
| **C4** polecenie bez potwierdzenia centrali | tylko log | **czerwony pasek na dole ekranu przez 3 s** (znika też po dotknięciu): `POLECENIE NIE DOSZLO DO CENTRALI` albo `ODRZUCONE: tryb serwa nie jest reczny` (powód z centrali, gdy jest bez polskich liter); log `tag=KOMENDA lvl=WARN zdarzenie=polecenie_nieudane pole= powod=odrzucone|brak_odpowiedzi` |
| **B6** samoczynny restart bez danych | 45 s, 90 s, 3 min, potem **co 5 min bez końca** — centrala wyłączona na noc = ok. 100 restartów panelu (czarny ekran, skan WiFi, wpis w logu) bez żadnego skutku | 45 s, 90 s, 3 min, potem **raz na 6 h** (`diag::PROG_RESTARTU_DLUGI_MS`, zabezpieczenie na wypadek zawieszonego radia); do powrotu centrali wystarcza zwykłe ponawianie połączenia (co ≤ 30 s), a gdy WiFi jest, a centrala milczy — wymuszone łączenie od nowa **co 30 s** (`Ratunek::PROG_PONOWIENIA_MS`; do v1.4.1 tylko dwa razy, potem czekanie na restart) |
| **B6** nagłówek bez danych | `BRAK WIFI 7384 s` | `BRAK WIFI 2 h 03 min` (do minuty sekundy, do godziny minuty); odliczanie `RESTART ZA 10 s: …` bez zmian |

Nie zmienia się nic w rozmowie z centralą (te same adresy, te same ciała
POST) ani w wyglądzie ekranów poza paskiem błędu. Testy na PC: 51
scenariuszy (`testy_host/uruchom_testy.sh`, nowe: `polecenia_nie_gina`,
`bez_centrali_dlugo`, `centrala_milczy_dlugo`) + 499 sprawdzeń
jednostkowych (`test_diagnostyka.cpp`: kolejka, drabina ratunkowa, nagłówek)
+ ASan/UBSan + nagłówki rdzenia 3.3.8.

**Z v1.4.1 na v1.4.2** zmieniają się cztery pliki w `src/`: `main.cpp`,
`diagnostyka_panelu.h`, `dashboard_lvgl_poc.cpp`, `dashboard_lvgl_poc.h`.
Można wgrać kablem albo przez centralę (`/update_panel`).

## Co zmienia v1.4.1

**Małe i pewne poprawki po audycie z 2026-11-18** (krok 1 z
`WYNIKI_SZUKANIA_PANEL_LCD_2026-11-18.md`, rozdział 4; numery znalezisk z
`AUDYT_PANELU_LCD_2026-11-18_WYCIEKI_DRENAZ_KOD.md`). Panel pracuje tak samo
jak v1.4.0 — zmienia się to, co się buduje, co trafia do logu, kilka
zabezpieczeń i (krok 2, niżej) ile pulpit rysuje, gdy nic się nie zmienia.

| Co | Było (v1.4.0) | Jest (v1.4.1) |
|---|---|---|
| **C2** platforma i biblioteki w `platformio.ini` | `platform = espressif32` bez wersji, biblioteki z `^` (co komputer, to inna wersja; na rdzeniu 3.0.7–3.2.0 po pierwszym alarmie podświetlenie spadało do ok. 1/4) | **pioarduino 55.03.38-1** (ta sama linia co centrala), `TFT_eSPI 2.5.43`, `ArduinoJson 7.4.3`, `LVGL 8.4.0` — dokładnie te wersje, na których idą testy na PC |
| **A5** zapas stosu i odmowy pamięci | nic w logu | linia `tag=PANEL` ma `stos_min=` (ile bajtów stosu pętli nigdy nie zostało użytych) oraz `alok_nieudane=` i `alok_nieudana_b=` (ile razy `malloc()` odmówił i o ile bajtów ostatnio) |
| **zrzut po awarii** | zrzut leżał w partycji `coredump`, nikt go nie czytał | przy starcie panel wypisuje `tag=ZRZUT lvl=ERR zdarzenie=po_awarii zadanie= pc= powod= slad=` (zadanie, adres, powód, do 12 adresów śladu) i kasuje zrzut; bez zrzutu — cisza |
| **C3** kalibracja dotyku | pętle czekania na palec nie karmiły watchdoga (limit 15 s) | karmią co 10 ms — kalibracja może trwać dowolnie długo |
| **A4** długość odpowiedzi centrali | bez limitu (`String` rósł do wyczerpania RAM-u) | limit **8 kB** (`SiecCfg::ODPOWIEDZ_MAX_B`); dłuższa kończy zapytanie błędem `odpowiedz za dluga` (etap `d`, `EMSGSIZE`), panel pyta dalej |
| **A6** `malloc()` przy budowie ekranu | wynik nieużywany bez sprawdzenia | przy braku pamięci podświetlenie dotknięcia jest pomijane, log `tag=LVGL lvl=WARN zdarzenie=brak_pamieci_press_flash` |
| **C5** `POLA[znajdzIndeksPola("...")]` | 17 miejsc bez sprawdzenia, czy pole istnieje (`-1` = zapis poza tablicą) | jedna funkcja `polaWartosc()` zwracająca pusty tekst, gdy pola nie ma |
| **B8** `WiFi.persistent(false)` | biblioteka zapisywała sieć do NVS przy każdym połączeniu | wyłączone przed `WiFi.mode()` — panel i tak sam wybiera BSSID |
| **C9** jasność | suwaki pozwalały na 0 % (czarny ekran, trudno odkręcić) | dolna granica **5 %** na suwakach i przy odczycie z NVS (0 % zapisane przez starszy program daje 5 %) |

**Krok 2 (też w v1.4.1): pulpit rysuje tylko to, co się zmieniło (B2).**
LVGL 8 przy każdym ustawieniu napisu, koloru, ikony czy widoczności oznacza
obiekt do przerysowania — także wtedy, gdy wartość jest ta sama co przed
chwilą. Pulpit odświeżany co 2 s z niezmienionymi danymi był przez to
przerysowywany w 61 % (ok. 94 tys. pikseli po SPI przy każdym odczycie
statusu). Teraz funkcje odświeżające pulpit (`dashboard_lvgl_poc.cpp`,
sekcja `[v1.4.1 RYSOWANIE]`) najpierw porównują nową wartość z tą, którą
obiekt już ma. Wygląd ekranu bez zmian. Pomiar na PC
(`testy_host/pomiar_obciazenia.sh`), ekranów na minutę przed → po:
pulpit bez zmian 18,30 → **0,01**; z pracującą pompą 24,30 → 6,00 (sam wirnik);
jedna wartość co 10 s 18,30 → 0,19; ekran POMPA 24,39 → 8,86 (animacje ikon).
Przy centrali, która milczy, zostaje 2,45 (licznik sekund w nagłówku).

Czego v1.4.1 **nie** zmienia (kolejne kroki, osobno): sen na baterii i próg
niskiej baterii (krok 3), komendy gubione w czasie pobierania (krok 4 —
zrobiony w v1.4.2, wyżej), rzadsze odpytywanie i mniej próśb o pamięć
(krok 5 — zrobiony w v1.4.3, wyżej), 80 MHz (krok 6 — przełączniki w v1.4.7,
wyżej; pomiar na płytce czeka), martwy kod (krok 7 — zrobiony w v1.4.4, wyżej).

**Jak czytać `tag=ZRZUT`.** Adresy z `pc=` i `slad=` zamienia się na nazwy
funkcji poleceniem `xtensa-esp32-elf-addr2line -pfiaC -e .pio/build/esp32dev/firmware.elf 0x400d1234 ...`
— **z tym samym `firmware.elf`, z którego powstał wgrany program**. Plik
`.elf` z każdego wgrania warto zachować (np. obok kopii `firmware.bin`), bo
po kolejnym budowaniu adresy się zmieniają.

**Z v1.4.0 na v1.4.1** zmienia się `platformio.ini` i cztery pliki w `src/`:
`main.cpp`, `dashboard_lvgl_poc.cpp`, `dashboard_lvgl_poc.h`,
`siec_nieblokujaca_LCD.h`. Można wgrać kablem albo przez centralę
(`/update_panel`, panel v1.4.0 już to umie).

## Co zmienia v1.4.0

**Aktualizacja panelu przez centralę (Telegram `/update_panel`): w trakcie
pracy, z postępem na ekranie, bez wgrywania tego samego pliku w kółko.**

Powód: raport `RAPORT_OTA_PANELU_PRZEZ_CENTRALE.md` (katalog główny
repozytorium) i odpowiedź „Działaj”. Do kompletu jest firmware centrali
**3.58.6** (`firmware-patch/archiwum/v3.58.6-panel-ota/`).

| | do v1.3.0 | v1.4.0 |
|---|---|---|
| Kiedy panel zaczyna | tylko przy starcie — pracujący panel trzeba było wyłączyć i włączyć | sam, w trakcie pracy, zwykle w ciągu minuty od `/update_panel` |
| Ekran w trakcie | pusty | napis `AKTUALIZACJA PANELU`, pasek postępu, procenty |
| Alarm | panel zaczynał także w czasie alarmu, a w trakcie pobierania nie pytał centrali o nic | w czasie alarmu nie zaczyna; alarm w trakcie przerywa pobieranie przy pierwszej odpowiedzi centrali |
| Ten sam plik drugi raz | przy każdym starcie, gdy tag wydania różnił się od wersji panelu | nigdy — panel pamięta, co wgrał |
| Nieudane pobieranie | panel stał do końca limitu czasu biblioteki | trzy próby, potem panel zgłasza centrali odmowę z przyczyną i pracuje dalej |
| Wynik | centrala poznawała go tylko po numerze wersji | panel zgłasza: który program działa, czego nie wgra i dlaczego, na co czeka |

Zrzut z testu na PC (nie zdjęcie płytki): `ekran_aktualizacja.png`.

### Jak to działa

1. Panel zna **identyfikator programu, z którego pracuje**: początek sumy
   SHA-256, którą narzędzie budujące dopisuje na końcu każdego programu ESP32.
   Podaje go centrali w każdym zapytaniu o status.
2. Centrala 3.58.6 podaje identyfikator pliku, który ma dla panelu. Równe —
   nie ma czego wgrywać. Różne — panel zaczyna, gdy może.
3. Panel zaczyna, gdy **wszystko** z tej listy jest spełnione:
   - nie ma alarmu i dane z centrali są świeże,
   - minęło 20 s od startu panelu,
   - nikt nie dotykał ekranu od 15 s,
   - nie trwa pobieranie wykresu ani wysyłanie polecenia,
   - wolnego RAM-u jest co najmniej 30 kB (z otwartym ekranem Wykresy jest
     mniej — trzeba z niego wyjść),
   - bateria ma co najmniej 30 %, gdy panel nie jest zasilany z USB,
   - od poprzedniej próby minęło 30 s.
   Czego brakuje, panel mówi centrali, a ona po 5 minutach pisze to
   w Telegramie.
4. Pobieranie nie zatrzymuje panelu: do 4 kB na obrót pętli, prosto do pamięci
   programu. Panel dalej pyta centralę o status, watchdog pilnuje pętli.
5. Przed uruchomieniem nowego programu panel sprawdza: nagłówek pliku
   (program dla ESP32, nie dla ESP32-S3 centrali), rozmiar, identyfikator
   równy temu z oferty, a na końcu cały obraz (suma kontrolna i SHA-256 —
   robi to ESP-IDF).
6. Restart. Nowy program jest zatwierdzany dopiero po narysowaniu ekranu
   i pierwszym odpytaniu centrali. Gdyby nie wstał, bootloader wraca do
   poprzedniego; panel to rozpoznaje (działa inny program niż wgrany), zgłasza
   centrali odmowę `cofnieta` i tej oferty więcej nie próbuje.

Co panel pamięta (pamięć trwała NVS, przestrzeń `otapanel`): którą ofertę
widział ostatnio, ile razy zaczynał ją pobierać, czy plik wgrał, czy nowy
program wystartował. Jedna oferta to najwyżej **3 próby**. Próba przerwana
alarmem albo wycofaniem oferty się nie liczy.

### Co wgrać

1. **Panel:** te źródła, **kablem** (`secrets.h` bez zmian).
2. **Centrala:** `firmware-patch/archiwum/v3.58.6-panel-ota/` — zmienia się jeden
   plik, `src/main_centrala.cpp`; instrukcja w `CZYTAJ-NAJPIERW.txt` tej
   paczki. Plik pasuje do projektu z wersją 3.58.3, 3.58.4 albo 3.58.5.

Kolejność jest dowolna. Zwykła praca panelu (kafelki, wykresy, alarmy) nie
zależy od wersji centrali.

### Ze starszą centralą (do 3.58.5)

Panel v1.4.0 aktualizuje się tak samo — sam, w trakcie pracy, nie w czasie
alarmu, **raz na tag wydania**. Taka centrala nie umie jednak tego
potwierdzić (porównuje numer wersji z tagiem wydania), więc jej oferta
zostaje: `/update` i `/update_panel` odmawiają, a nadzór zadań centrali jest
wyłączony — do ręcznego zdjęcia oferty adresem
`http://<adres centrali>/api/status?panel_fw=<tag wydania>`. Dlatego
`/update_panel` warto używać dopiero z centralą 3.58.6.

### Pamięć (v1.4.0)

Pomiar w modelu 32-bitowym (`testy_host/pomiar_pamieci.sh --przypadki`),
przeliczony na płytkę z logu v1.2.2 — tak samo jak tabela dla v1.3.0 niżej.

| | Firmware bierze naraz | Wolny RAM na płytce (szacunek) |
|---|---|---|
| Po starcie | — | 48,2 kB (v1.3.0: 49,2 kB) |
| Zwykła praca, alarm, pozostałe ekrany, polecenie z dotyku | ok. 6,7 kB | najmniej ok. 38 kB |
| **Aktualizacja panelu** (pobieranie i zapis pliku 1,2 MB) | 11,5 kB | najmniej ok. 25,7 kB |
| Ekran Wykresy otwarty, bez wykresu | 24,5 kB | najmniej ok. 20 kB |
| Wykres na ekranie | do 25,5 kB | najmniej ok. 11,7 kB |

- Po starcie panel ma o ok. 1 kB mniej wolnego RAM-u niż v1.3.0: 0,9 kB
  zmiennych statycznych (drugi obiekt pobierania — osobny od wykresów, żeby
  jedno nie mogło przerwać drugiego — i stan aktualizacji) oraz 80 B na
  stercie.
- W trakcie aktualizacji najwięcej bierze bufor zapisu biblioteki `Update`
  (4 kB), odpytanie centrali, które idzie w tym samym czasie (5,5 kB),
  i nakładka z paskiem postępu.
- Po przerwanej aktualizacji zostaje 16 B; bufor i nakładka są zwalniane.
- Próg „bez jednej odmowy pamięci” się nie zmienił (24,9 kB dla firmware'u
  po starcie); płytka ma nad nim ok. 12,3 kB (v1.3.0: ok. 13 kB).

### Po wgraniu

W logu panelu (serial 115200) przy każdym starcie:

```
tag=OTA-PANEL zdarzenie=stan_przy_starcie obraz=<16 znaków> zatwierdzony=1 zapis_stan=0 zapis_prob=0 zapis_klucz=-
```

`obraz=nieznany` znaczy, że panel nie odczytał sumy własnego programu —
aktualizacja przez centralę jest wtedy wyłączona (pojawi się też linia
`zdarzenie=brak_identyfikatora_obrazu`).

**Jedno sprawdzenie zaraz po wgraniu kablem**, zanim zmienisz cokolwiek
w źródłach: wartość `obraz=` z tej linii ma być równa temu, co dla pliku
z tej samej kompilacji wypisze narzędzie (z katalogu głównego repozytorium):

```
python3 narzedzia/ota_panelu_sprawdz.py --tag 3.58.6 --bin LCD-Centrali/.pio/build/esp32dev/firmware.bin
...
          Identyfikator pliku: <16 znaków>
```

Centrala bierze identyfikator z końca pliku, panel — z własnej pamięci
programu. Że to ta sama wartość, wynika ze źródeł ESP-IDF; na płytce nie było
sprawdzane, a od tego zależy potwierdzenie aktualizacji. Jeśli wartości są
różne, nie wysyłaj `/update_panel` i przyślij obie.

Przebieg aktualizacji w logu panelu:

```
tag=OTA-PANEL zdarzenie=start wersja_docelowa=3.58.6 oferta=n1:a25319045fc6a202 proba=1/3 ram=… ram_blok=…
tag=OTA-PANEL zdarzenie=pobrano_ok obraz=a25319045fc6a202 bajtow=1200000 trwalo_ms=… nvs=1 restart_za_chwile
(restart)
tag=OTA-PANEL zdarzenie=nowy_firmware_dziala obraz=a25319045fc6a202 wersja=…
```

Pozostałe linie `tag=OTA-PANEL`: rozdział „Jak czytać log”.

## Co zmienia v1.3.0

**Ekran Wykresy: punkty wykresu liczy centrala, a pobieranie danych nie
zatrzymuje panelu.**

Powód: prośba „jak wybiorę wykresy, to centrala ma pobrać dane z Firebase albo
lokalnie z pliku centrali i wysłać do panelu LCD”.

Po dotknięciu `POKAZ WYKRES` panel pyta centralę o gotowe punkty:

```
GET /api/history/panel?tryb=godz|dzien|tydz&pkt=96
```

Centrala z firmware **3.58.4 lub nowszym** (aktualna paczka:
`firmware-patch/archiwum/v3.58.5-panel-wykresy-po-restarcie/` w tym repozytorium) sama
wybiera zakres — ostatnia godzina, 24 godziny albo 7 dni — dzieli go na 96
równych odcinków czasu i odsyła najwyżej 96 wierszy (18–20 kB). Bierze je ze swojej lokalnej historii: tej, z której rysuje
strona WWW centrali i którą centrala dopisuje do plików `/hist_short.csv`
i `/hist_long.csv` na swoim flashu. **Firebase nie jest używany** — centrala
ma te dane u siebie, a Firebase wymagałby internetu i pobierania ok. 270 kB
na każdą dobę.

Centrala starsza niż 3.58.4 odpowiada na ten adres przekierowaniem (HTTP 302).
Panel pobiera wtedy cały CSV historii po staremu i rysuje z niego to samo co
v1.2.2. **Kolejność wgrywania panelu i centrali jest więc dowolna**, a sam
panel v1.3.0 działa też ze starą centralą.

| | v1.2.2 | v1.3.0 + centrala 3.58.4 | v1.3.0 + starsza centrala |
|---|---|---|---|
| Co panel pobiera | cały CSV historii: do ok. 100 kB (godzina, dzień), do ok. 1,8 MB (tydzień) | gotowe punkty, 18–20 kB | cały CSV, jak v1.2.2 |
| Kto liczy punkty wykresu | panel | centrala | panel; punkty te same co w v1.2.2 |
| Ekran i dotyk w czasie pobierania | stoją | działają | działają |
| Odpytywanie `/api/status`, ekran alarmu | czekają na koniec pobierania | działają | działają |
| Limity czasu | 8 s na odczyt; czego panel nie zdążył pobrać, tego na wykresie nie ma, bez informacji | 1,5 s na połączenie, 6 s ciszy, 20 s na całość; niepełna odpowiedź daje komunikat, nie wykres | te same limity; niepełne dane dają wykres z dopiskiem `NIEPELNE` |
| Oś czasu | punkty wg numeru wiersza historii | równa: każdy punkt to taki sam odcinek czasu | jak v1.2.2 |
| Zakres „Godzinny” | 60 punktów na 62% szerokości wykresu | 96 punktów na całej szerokości | jak v1.2.2 |
| Przerwa w pracy centrali | przerwa w linii na jednym punkcie | przerwa w linii o szerokości tej przerwy | jak v1.2.2 |
| Podpis pod wykresem | etykiety pierwszego i ostatniego punktu | zakres podany przez centralę, z datą: `12.11 13:01  -  13.11 13:00` | jak v1.2.2 |
| Gdy wykresu nie ma | zawsze `Brak danych (WiFi/centrala niedostepna)` | napis z przyczyną | napis z przyczyną |
| Wpis w logu | brak | linia `tag=WYKRESY` z wynikiem | to samo i `zdarzenie=stara_centrala` |
| Wyjście z wykresu w trakcie pobierania | niemożliwe, ekran stoi | zamyka połączenie | zamyka połączenie |

Kolumna „v1.2.2” opisuje jej kod. Na PC porównane jest rysowanie: z tego
samego CSV v1.3.0 rysuje punkt w punkt to samo co v1.2.2
(`testy_host/wzorce_v122/`). Zachowania sieci v1.2.2 testy na PC nie
odtwarzają.

Poza tym:

- pod napisem `Ladowanie danych z centrali...` widać, ile już doszło
  (`47 wierszy (9 kB)`);
- czujnik, który przez część zakresu nie dawał odczytu, ma w tym miejscu
  przerwę w swojej linii; pozostałe linie rysują się dalej;
- odpowiedź, która nie jest historią (np. strona logowania obcej sieci), daje
  napis. Kod v1.2.2 rysował z takiej strony wykres;
- usunięte zostało ostatnie blokujące pobieranie w panelu
  (`wykresyFetchWykonaj()`); `HTTPClient` służy już tylko aktualizacji OTA.

Zrzuty z testów na PC (nie zdjęcia płytki): `ekran_wykres_dzien.png` — wykres
dzienny z punktów centrali, `ekran_wykres_tydzien_przerwa.png` — tydzień,
w którym centrala nie pracowała przez 1,5 doby, `ekran_wykres_brak_danych.png`
— najdłuższy z napisów pokazywanych zamiast wykresu.

### Co wgrać

1. **Panel:** te źródła, jak zwykle (`secrets.h` bez zmian).
2. **Centrala:** `firmware-patch/archiwum/v3.58.5-panel-wykresy-po-restarcie/` —
   zmienia się jeden plik, `src/main_centrala.cpp`; instrukcja
   w `CZYTAJ-NAJPIERW.txt` tej paczki. Plik pasuje do projektu z wersją
   3.58.3 albo 3.58.4. Paczka 3.58.5 zastępuje 3.58.4 (poprawia wykresy po
   restarcie centrali — niżej); firmware panelu jest ten sam.

Dopóki centrala ma starszy firmware, wykresy działają po staremu (trzecia
kolumna tabeli).

### Gdy centrala ma wyłączony zapis historii na flash

Przełącznik „Zapisuj historię na flash centrali” (strona WWW centrali →
Ustawienia) wyłącza tylko zapis do plików. Historia w pamięci centrali zbiera
się dalej i to z niej centrala liczy punkty dla panelu.

| Sytuacja | Ekran Wykresy |
|---|---|
| Centrala pracuje, zapis wyłączony | wykresy takie same jak z włączonym zapisem |
| Restart centrali, zapis wyłączony, plików historii nie ma | historia od zera: napis `Centrala nie ma jeszcze danych z tego zakresu`, po pierwszym pomiarze `Za malo danych na wykres (jeden pomiar)`, od drugiego pomiaru (ok. 2 minuty po starcie) wykres, który wydłuża się z każdą minutą |
| Restart centrali, zapis wyłączony, na flashu zostały stare pliki | centrala wczytuje je przy starcie; na wykresie jest to, co z nich mieści się w zakresie, potem przerwa i nowe pomiary |

Pod oboma napisami panel dopisuje wtedy: `Zapis historii na flash jest
w centrali wylaczony: po jej restarcie historia zaczyna sie od zera`.
Firebase nie jest używany, więc starszych danych po takim restarcie na LCD
nie ma.

Trzeci wiersz tabeli działa tak od centrali **3.58.5**. Centrala 3.58.4,
mając w pamięci tylko starą historię, w pierwszej minucie po restarcie
odsyłała ją jako bieżący zakres. Potem panel pisał „jeden pomiar”: na
wykresie dziennym przez 15 minut (gdy stara historia była starsza niż doba),
na tygodniowym przez 105 minut (gdy była starsza niż tydzień). Opis i tabela
„przed i po”: `README.md` paczki 3.58.5.

### Czy RAM-u starczy

Sprawdzone 2026-11-12 na PC, przeliczone na płytkę z logu v1.2.2. Pełny
opis, także dla centrali: `RAPORT_PAMIEC_RAM_LCD_I_CENTRALA.md` w katalogu
głównym repozytorium. **Liczby w tej tabeli są dla v1.3.0**; dla v1.4.0 —
tabela „Pamięć (v1.4.0)” wyżej (różnica: ok. 1 kB mniej wolnego RAM-u).

| | Firmware bierze naraz | Wolny RAM na płytce |
|---|---|---|
| Po starcie | — | 49,2 kB (v1.2.2 zmierzone: 49,7 kB) |
| Zwykła praca, alarm, pozostałe ekrany, polecenie z dotyku | ok. 6,6 kB | najmniej ok. 39 kB (v1.2.2 zmierzone: 41,6 kB) |
| Ekran Wykresy otwarty, bez wykresu | 24,5 kB | najmniej ok. 21 kB |
| Wykres na ekranie — każdy zakres, 8 serii, także napis zamiast wykresu, błąd, starsza centrala | do 25,4 kB | najmniej ok. 13 kB |

„Firmware bierze naraz” to pomiar w modelu 32-bitowym: pamięć ponad stan po
starcie, razem z odpytaniem centrali, które wypadło w tej samej chwili.
„Wolny RAM na płytce” to **szacunek**: 49,2 kB minus to, minus pamięć sieci
płytki (odpytania do 3,5 kB — z logu v1.2.2; pobieranie wykresu do 7,5 kB —
z ustawień lwIP, nie zmierzone). Prawdziwą liczbę poda `ram_min=` w linii
`tag=WYKRESY zdarzenie=pobrano`.

Wszystko działa bez jednej odmowy pamięci, dopóki firmware ma po starcie co
najmniej 24,9 kB wolnego RAM-u. Płytka ma 49,2 kB minus do 11 kB sieci, czyli
ok. 13 kB ponad ten próg. Poniżej progu panel w modelu się nie zawiesza:
zależnie od tego, ile pamięci zostało, część odpytań centrali kończy się
napisem `BRAK PAMIECI`, wykres zastępuje napis `Brak pamieci na wykres` albo
panel restartuje się z wpisem `zdarzenie=lvgl_assert` w logu.

### Po wgraniu

Otwórz WYKRESY, wybierz serie, dotknij `POKAZ WYKRES`. W logu panelu pojawi
się jedna z dwóch par linii:

```
tag=WYKRESY zdarzenie=start tryb=dzien ram=…
tag=WYKRESY zdarzenie=pobrano tryb=dzien sposob=centrala punktow=96 przerw=0 wierszy_centrali=1440 linii=98 ucietych_linii=0 bajtow=18207 ms=… ram=… ram_min=…
```

albo, gdy centrala ma jeszcze starszy firmware:

```
tag=WYKRESY zdarzenie=stara_centrala kod=302 msg="centrala nie zna /api/history/panel (firmware starszy niz 3.58.4) - pobieram cala historie po staremu"
tag=WYKRESY zdarzenie=pobrano tryb=dzien sposob=panel punktow=… linii=1440 … bajtow=… ms=… ram=… ram_min=…
```

`sposob=centrala` znaczy, że punkty policzyła centrala. **Przyślij te linie**
z pierwszych kilku wykresów (dzień, godzina, tydzień): `ms=` to czas
pobierania na płytce, a `ram_min=` najmniejszy wolny RAM od startu. Tych dwóch
liczb testy na PC nie dają.

Centrala (3.58.4 i nowsze) pisze przy każdej takiej prośbie w swoim logu:
`tag=HISTORIA lvl=INFO msg="PANEL_WYKRES tryb=dzien pkt=96 wierszy=1440 punktow=96 przerw=0 bajtow=18207"`.

## Co zmienia v1.2.2

**Przyczyna znaleziona: panelowi brakowało pamięci RAM.** Pokazał to log
panelu z 2026-11-12 (v1.2.0):

- po starcie prawie każda odpowiedź centrali kończyła się linią
  `tag=STATUS lvl=ERR zdarzenie=odpowiedz_nieczytelna … json=NoMemory bajtow=1811`.
  Odpowiedź przyszła cała, ale panel nie miał gdzie jej rozpakować. Kafelki
  pokazywały `--` przez ok. 18 minut;
- linie `tag=PANEL` podawały `heap=47032 heap_min=39624 blok_max=38900`,
  z `blok_max` identycznym przez godzinę. Te liczby doliczały ok. 39 kB
  obszaru, z którego program nie może brać pamięci (opis w `src/main.cpp`
  przy `ramWolny()`). Naprawdę wolne było ok. 8 kB, a w najgorszej chwili
  poniżej 1 kB;
- wcześniejszy restart w tym logu (`task_wdt … loopTask`) to najprawdopodobniej
  ta sama przyczyna: biblioteka ekranu (LVGL) po nieudanym przydziale pamięci
  staje w miejscu, a po 15 s panel restartuje watchdog. Pewności nie ma —
  adresów ze śladu wywołań nie da się tu zamienić na nazwy funkcji.

v1.1.0 zajmowała tyle samo pamięci, tylko o jej braku nie pisała: nieudane
rozpakowanie odpowiedzi kończyło się po cichu, a kafelki zostawały ze starymi
wartościami. To najpewniej tłumaczy pierwsze zgłoszenie („kafelki się nie
aktualizują”) — logu panelu z tamtej chwili nie ma, więc to wniosek z kodu
i z pomiaru, nie obserwacja.

| | v1.2.0 | v1.2.2 |
|---|---|---|
| Pamięć zajęta przez firmware po starcie (pomiar na PC) | 171 kB | 129 kB |
| Wolny RAM na płytce po starcie | ok. 8 kB (z logu) | 49,7 kB (z logu; szacunek z PC: 48,6 kB) |
| Bufor rysowania ekranu | 38,4 kB | 15,4 kB |
| Bufory ekranu Wykresy (18,5 kB) | trzymane zawsze | tylko gdy ekran jest otwarty |
| Pamięć potrzebna chwilowo na jedno odpytanie centrali | 7,2 kB | 5,4 kB (odpowiedź nie jest już kopiowana) |
| Wolna pamięć w logu | `heap=` — zawyżone o ok. 39 kB | `ram=` — prawdziwa |
| Brak pamięci na odczytanie odpowiedzi | kafelki `--`, w logu `przyczyna=json` (wygląda na winę centrali), bez restartu | nagłówek `BRAK PAMIECI`, `przyczyna=pam`, restart po 45 s |
| Brak pamięci na odebranie odpowiedzi | odpowiedź po cichu ucięta, w logu wygląda jak błąd centrali | `GET nieudany: brak pamieci na odpowiedz`, `przyczyna=pam` |
| Linie logu przy braku pamięci | linie od 64 znaków mogą przepaść | najważniejsze linie wypisują się zawsze |
| LVGL nie dostaje pamięci | ekran zamiera na 15 s, restart przez watchdog | napis `BRAK PAMIECI - RESTART`, restart po 2,5 s, powód w logu centrali |

Obraz na ekranie jest taki sam (20 zrzutów z testów na PC, piksel w piksel).
Mniejszy bufor rysowania oznacza więcej, niższych pasków przy przerysowaniu
całego ekranu; czy to widać na płytce, nie zostało sprawdzone.

Od ok. 19. minuty tego logu każda próba kończyła się limitem czasu, przy
połączonym WiFi. Z logu nie da się rozstrzygnąć, czy panel gubił odpowiedzi
z braku pamięci, czy centrala przestała mu odpowiadać. W obu przypadkach
panel wychodzi z tego sam, mechanizmami z v1.2.1 (niżej).

**Po wgraniu** w logu panelu pojawi się raz linia
`tag=PAMIEC zdarzenie=po_starcie ram=… ram_blok=… ram_min=…`. `ram` powinno
wynosić kilkadziesiąt tysięcy (bajtów). To jest sprawdzian tej wersji: jeśli
będzie poniżej 20 000, przyślij tę linię.

### Wynik na płytce (2026-11-12)

Log panelu z pierwszych ok. 40 s po wgraniu v1.2.2 (zbudowanej w PlatformIO
przez użytkownika):

```
[LVGL] start lvgl_port_init(), wolny RAM=234196 B
[LVGL] bufor rysowania zaalokowany (15360 B), wolny RAM=218148 B
tag=PAMIEC zdarzenie=po_ekranach ram=105568 ram_blok=102388
tag=PAMIEC zdarzenie=po_starcie ram=49676 ram_blok=42996 ram_min=43836
tag=PANEL fw=v1.2.2 … status_ok=1 status_blad=0 ust_ok=1 ust_blad=0 … ram=50516 ram_min=43836 ram_blok=42996 … autorestartow=0
tag=PANEL fw=v1.2.2 … status_ok=15 status_blad=0 ust_ok=6 ust_blad=0 … ram=50076 ram_min=41644 ram_blok=42996 … autorestartow=0
```

- Po starcie wolne jest 49,7 kB (v1.2.0: ok. 8 kB). Najmniej w tym czasie:
  41,6 kB.
- Wszystkie odpowiedzi zostały odczytane: 16 ze statusem i 7 z ustawieniami,
  zero błędów, żadnego `json=NoMemory`, żadnego ponownego łączenia ani
  restartu.
- Panel zauważył zmianę symulacji w centrali (`czujniki=zewn` →
  `czujniki=zewn,piec`), czyli dostaje świeże dane.
- Według zgłoszenia ekran działa prawidłowo.

To krótki log. Pracy przez wiele godzin jeszcze nie pokazuje.

## Co zmienia v1.2.1

Powód: zgłoszenie z 2026-11-12 — panel z v1.2.0 nie pokazywał świeżych
danych, aż został zresetowany. Gdy powstawała v1.2.1, był tylko log centrali
i przyczyna nie była znana; pokazał ją dopiero log panelu (v1.2.2 wyżej).
Wszystko, co poniżej, jest także w v1.2.2, v1.3.0 i v1.4.0.

Gdy panel nie ma danych z centrali, sam robi to, co dotąd pomagało:

| Czas bez poprawnego statusu | Co robi panel |
|---|---|
| 10 s | kafelki `--` (jak w v1.2.0) i **powód w nagłówku**: `BRAK WIFI`, `CENTRALA MILCZY` albo `ZLA ODPOWIEDZ`, z licznikiem sekund |
| 12 s, gdy WiFi jest „połączone”, a centrala milczy | rozłącza się i łączy od nowa; po kolejnych 12 s jeszcze raz, szukając sieci centrali od zera. v1.1.0 i v1.2.0 w tym stanie nie robiły nic |
| 45 s | **restartuje się sam**; ostatnie 10 s nagłówek odlicza `RESTART ZA 7 s: …` |
| nadal bez danych | kolejne restarty po 90 s, 3 min, potem co 5 min (**od v1.4.2: potem raz na 6 h**, a przy milczącej centrali wymuszone łączenie co 30 s — patrz „Co zmienia v1.4.2”); licznik wraca do 45 s po 2 minutach poprawnych danych |

Gdy centrala odpowiada, ale nieczytelnie (`ZLA ODPOWIEDZ`), restarty są
najwyżej dwa z rzędu — trzeci nic by nie dał.

Ten sam napis co w nagłówku stoi teraz także **na ekranie alarmu**, nad
przyciskami WYCISZ / ZAMKNIJ (`ekran_alarm_bez_danych.png`). W logu centrali
z 2026-11-12 alarm przegrzania był aktywny (`piec=134.0C` na płytce bez
czujników). Przy takim statusie panel pokazuje pełnoekranowy alarm, który
zasłania kafelki i nagłówek — nie było na nim widać, czy dane jeszcze
przychodzą, ani że temperatura pochodzi z symulacji. Teraz stoi tam
`BRAK WIFI 14 s` albo `SYMULACJA: piec`.

Po takim restarcie panel **mówi centrali, dlaczego go zrobił**, a centrala
wpisuje to do swojego logu (i wysyła wiadomość na Telegram, tak jak o każdym
nietypowym restarcie panelu):

```
tag=RESET-DIAG lvl=WARN zdarzenie=nietypowy_restart_panelu powod=auto_wifi_r201_n1_t45_h61_b31_en118 poprzedni=poweron
```

Jeśli problem wróci, **ta linia z logu centrali powie, czego panelowi
brakowało** — rozpisanie pól jest niżej, w rozdziale „Jak czytać log”.

Każdy taki restart centrala ogłasza raz (po jej pierwszej odpowiedzi panel
wraca do zwykłego `reset_powod=sw`). Gdy restarty idą seriami, zgłaszane są
pierwsze trzy, a potem 6., 12., 24.… z serii — żeby łączność, która rwie się
raz za razem, nie dawała wiadomości co kilka minut. Serię kończy godzina
poprawnych danych; numer w serii jest w zgłoszeniu (`n6`).

Alarm nie ginie przy takim restarcie: stan alarmu (dym, przegrzanie pieca
lub panelu, WYCISZ, ZAMKNIJ) jest zapamiętywany przed restartem, a brzęczyk
i ekran alarmu wracają po nim, zanim przyjdą dane.

Przy okazji naprawione trzy błędy brzęczyka (były też w v1.1.0 i v1.2.0):

- WYCISZ działał dopiero po następnym poprawnym statusie — czyli bez danych
  z centrali wcale; teraz cisza zapada od razu;
- drugie naciśnięcie WYCISZ włączało dźwięk z powrotem;
- raz wyciszony rodzaj alarmu zostawał niemy przy każdym następnym
  wystąpieniu, aż do restartu panelu; teraz wyciszenie kończy się razem
  z alarmem.

## Co zmienia v1.2.0

Powód: zgłoszenie „kafelki się nie aktualizują”. **Przyczyna zgłoszenia nie
jest potwierdzona** — log v1.1.0 nie mówi, co panel odczytał ani co pokazał.
v1.2.0 usuwa błędy, które dają taki objaw, i dodaje to, czego w logu brakowało.

| Obszar | v1.1.0 | v1.2.0 |
|---|---|---|
| Odpowiedź nie do odczytania (zły kod HTTP, zły JSON) | cicho pomijana, kafelki ze starymi wartościami | linia `lvl=ERR` z przyczyną; po 10 s kafelki pokazują `--` |
| Utrata danych w trakcie pracy | kafelki i wirnik pompy bez zmian | po 10 s `--`, wirnik staje |
| Symulacja czujników w centrali | nie do zauważenia na LCD | napis `SYMULACJA: zewn` w nagłówku + wpis w logu |
| Wybór centrali | pierwsza znaleziona sieć `PiecCO_AP` | skan przy starcie, połączenie z najsilniejszą; BSSID w logu |
| Zapamiętana centrala zniknęła | panel nie łączy się z żadną inną | po 3 próbach szuka od nowa |
| Brak centrali przy włączeniu | watchdog restartuje panel co ok. 15 s | panel czeka i łączy się, gdy centrala wstanie |
| Nieudany POST | linia błędu w każdym obrocie pętli | jedna linia |
| Log przy zwykłej pracy | 3 linie `[NET-DIAG]` co 2 s | jedna linia `tag=PANEL` co 30 s |
| Wskaźnik baterii bez ogniwa | `0%` w kolorze ładowania | `USB` |
| Hasła | wpisane w `main.cpp` | w `src/secrets.h`, poza gitem |

Kolumna „v1.1.0” pochodzi z czytania kodu i z testu na PC, nie z obserwacji
na płytce — z wyjątkiem wierszy o logu i o baterii, które widać w logach
z 10 i 11.11. Pełny opis: `HISTORIA ZMIAN` na górze `src/main.cpp`.

## Logi z 2026-11-11 (panel + centrala na gołej płytce)

- **Panel na biurku ma starszy build niż te źródła.** Jeden nieudany odczyt
  ustawień daje w jego logu setki linii `[USTAWIENIA] GET nieudany: timeout
  calkowity`; źródła z `LCD Centrali.zip` (i v1.2.0) piszą jedną. W adresie
  zapytań widać też `reset_powod=task_wdt`, czyli wcześniejszy restart przez
  watchdog.
- Łączność działa: po włączeniu 54 z 56 odczytów `/api/status` udanych.
- Centrala podawała: `piec=-1.0C bojler=-1.0C panel=-1.0C pom=-1.0C
  zewn=18.5C cisnienie=0.0hPa wilgotnosc=0.0% klapa=0st syberek=16st dym=2413`
  — brak czujników (−1) i jedna wartość z symulacji (zewn).
- Tak wygląda ekran v1.2.0 dla tych danych (zrzut z testu na PC, nie zdjęcie
  płytki): `ekran_gola_plytka.png`.

## Jak czytać ekran

Środek nagłówka dashboardu (między baterią a ikonami po prawej):

- **nic** — jedna centrala, żadnej symulacji. Stan normalny.
- **`SYMULACJA: zewn, pokoj`** — centrala podaje te czujniki jako symulowane
  (włączone z jej panelu WWW). Ich wartości na kafelkach nie są pomiarem.
  Napis pojawia się i znika razem z symulacją w centrali, najdalej po kilku
  sekundach — to najprostszy znak, że panel czyta świeże dane.
- **`2 CENTRALE (XX:YY)`** — przy włączeniu panelu w zasięgu były co najmniej
  dwie sieci `PiecCO_AP`. `XX:YY` to końcówka adresu (BSSID) tej, z którą
  panel jest połączony.
- **`SYMULATOR`** — odpowiada `centrala-testowa-c3`.

Kafelki z `--` znaczą: od 10 s panel nie odczytał poprawnego statusu.
W tym samym miejscu nagłówka stoi wtedy powód (v1.2.1):

- **`BRAK WIFI 14 s`** — panel nie jest połączony z siecią centrali
  (ikona WiFi po prawej jest przekreślona).
- **`CENTRALA MILCZY 14 s`** — WiFi jest połączone, ale centrala nie
  odpowiada na zapytania.
- **`ZLA ODPOWIEDZ 14 s`** — centrala odpowiada, ale treści nie da się
  odczytać (szczegóły w logu: `tag=STATUS lvl=ERR`).
- **`BRAK PAMIECI 14 s`** (v1.2.2) — odpowiedź centrali przyszła, ale
  panelowi zabrakło pamięci RAM, żeby ją odczytać. Wina leży w panelu.
- **`RESTART ZA 7 s: BRAK WIFI`** — za tyle sekund panel zrestartuje się sam.

Napis **`AKTUALIZACJA PANELU`** z paskiem postępu, na całym ekranie (v1.4.0):
panel pobiera z centrali nowy firmware. Po pobraniu restartuje się sam.
Alarm przerywa pobieranie i ekran alarmu wraca. Opis: „Aktualizacja przez
centralę i Telegram (OTA)” niżej; zrzut z testu na PC:
`ekran_aktualizacja.png`.

Czerwony pasek **`BRAK PAMIECI - RESTART`** na górze ekranu (v1.2.2):
bibliotece ekranu zabrakło pamięci w trakcie rysowania; panel restartuje się
po 2,5 s. `BLAD EKRANU - RESTART` to ten sam restart przy innym błędzie
wewnętrznym tej biblioteki.

Tak to wygląda (zrzuty z testu na PC, nie zdjęcia płytki):
`ekran_centrala_milczy.png` — dashboard, `ekran_alarm_bez_danych.png` — ekran
alarmu (ten sam napis nad przyciskami; od v1.2.1).

Kafelek z `-1°C` znaczy: centrala nie ma odczytu z tego czujnika.

### Ekran Wykresy (v1.3.0)

Zamiast wykresu może stać jeden z napisów:

| Napis | Co się stało |
|---|---|
| `Ladowanie danych z centrali...` i pod spodem `47 wierszy (9 kB)` | pobieranie trwa. Z centralą 3.58.4 zwykle nie zdąży się pokazać; ze starszą widać, że dane płyną |
| `Centrala nie ma jeszcze danych z tego zakresu (pierwszy pomiar zapisuje minute po starcie)` | centrala odpowiedziała, ale jej historia jest pusta albo (centrala 3.58.5) w wybranym zakresie nie ma jeszcze żadnego pomiaru |
| …z dopiskiem `Zapis historii na flash jest w centrali wylaczony: po jej restarcie historia zaczyna sie od zera` | jak wyżej, a centrala trzyma historię tylko w pamięci (przełącznik na jej stronie WWW) |
| `Za malo danych na wykres (jeden pomiar)` | centrala ma dopiero jeden pomiar; linia potrzebuje dwóch |
| `Brak polaczenia z siecia centrali (WiFi)` | panel nie jest połączony z siecią centrali; zapytanie nie wyszło |
| `Centrala nie przyjela polaczenia` | WiFi jest, ale nie udało się połączyć z centralą |
| `Centrala nie odpowiedziala w czasie` | 6 s bez odpowiedzi albo bez dalszych danych |
| `Odpowiedz centrali urwala sie w polowie` | połączenie zerwane przed końcem odpowiedzi; wykres z części punktów nie jest rysowany |
| `Centrali zabraklo pamieci na wykres (HTTP 503)` | centrala 3.58.4 nie dostała pamięci na policzenie punktów |
| `Centrala odpowiedziala bledem HTTP 500` | inny błąd po stronie centrali, z kodem |
| `Centrala odpowiedziala czyms innym niz dane wykresu` | pod adresem centrali odpowiada coś, co nie zwraca historii |
| `Panelowi zabraklo pamieci na wykres`, `Brak pamieci na wykres (zamknij ekran Wykresy i otworz ponownie)` | brak RAM-u w panelu |

Przy każdym z nich w logu jest linia `tag=WYKRESY` z tą samą przyczyną
i szczegółami (niżej).

Podpis pod wykresem:

- `12.11 13:01  -  13.11 13:00` — zakres osi czasu podany przez centralę
  (lewa i prawa krawędź wykresu), w czasie lokalnym centrali;
- `czas nieznany (zegar centrali nieustawiony)` — centrala nie zna godziny;
  punkty są w dobrej kolejności, bez dat;
- czerwony dopisek `NIEPELNE` (tylko ze starszą centralą) — cały CSV nie
  doszedł w 20 s albo połączenie się urwało; wykres pokazuje najstarszą część
  danych.

## Jak czytać log

```
tag=WIFI zdarzenie=skan_centrala nr=1/1 bssid=24:6F:28:11:22:33 kanal=1 rssi=-45
tag=WIFI zdarzenie=polaczono bssid=24:6F:28:11:22:33 kanal=1 rssi=-45
tag=PANEL zdarzenie=centrala_rozpoznana typ=sterownik
tag=PANEL zdarzenie=symulacja_centrali czujniki=zewn
tag=PAMIEC zdarzenie=po_ekranach ram=... ram_blok=...
tag=PAMIEC zdarzenie=po_starcie ram=... ram_blok=... ram_min=...
tag=PANEL fw=v1.2.2 wifi=1 bssid=24:6F:28:11:22:33 kanal=1 rssi=-45 ap_przy_starcie=1 centrala=sterownik sym=zewn
          status_ok=15 status_blad=0 ust_ok=6 ust_blad=0 ekran=15 wiek_danych_s=1
          t_zewn=18.5 t_pokoj=-1.0 t_ogrz=-1.0 t_ogrz_sr=0.0 t_bojler=-1.0 t_panel=-1.0
          wilg=0 cisn=0 dym=2413 klapa=0 syberka=16 pompa=0 czas=20:41 ram=... ram_min=... ram_blok=...
          bez_danych_s=1 przyczyna=- wymuszen=0 rozl_kod=0 rozl_n=0 autorestartow=0
```

(Przykład z testu na PC; linia `tag=PANEL fw=…` jest w logu jedną linią.)

- `tag=PANEL fw=…` — 5 s po starcie i potem co 30 s:
  - `t_zewn`, `t_pokoj`, `t_ogrz`… `dym`, `klapa`, `syberka` — wartości, które
    panel ma w pamięci i podaje kafelkom. **Porównaj je z linią `tag=STATUS`
    w logu centrali** (`zewn=`, `pom=`, `piec=`…): mają być takie same;
  - `status_ok` / `status_blad` — ile odpowiedzi `/api/status` udało się
    odczytać, a ile odrzucono od poprzedniej takiej linii (zdrowo: 15 i 0);
  - `ekran` — ile razy w tym czasie dane poszły na kafelki;
  - `sym` — czujniki, które centrala podaje jako symulowane;
  - `ram`, `ram_min`, `ram_blok` (v1.2.2) — wolny RAM w bajtach, jego
    minimum od startu i największy ciągły wolny blok. Zdrowy panel ma tu
    kilkadziesiąt tysięcy; poniżej 16 000 zaczynają się kłopoty. W v1.2.0
    i v1.2.1 te pola nazywały się `heap`, `heap_min`, `blok_max` i były
    zawyżone o ok. 39 000.
- `tag=PAMIEC zdarzenie=po_ekranach` / `po_starcie` (v1.2.2) — raz, przy
  starcie: ile RAM-u zostało po zbudowaniu ekranów (przed WiFi) i po
  odebraniu pierwszych danych.
- `tag=PAMIEC lvl=WARN zdarzenie=malo_pamieci ram=… ram_blok=… ram_min=…`
  (v1.2.2) — wolnego RAM-u jest mniej niż 16 000; najwyżej raz na minutę.
- `tag=PANEL lvl=ERR zdarzenie=lvgl_assert ram=… ram_blok=… ram_min=…`
  (v1.2.2) — bibliotece ekranu zabrakło pamięci (albo wykryła inny błąd
  wewnętrzny); panel restartuje się od razu.
- `[STATUS] GET nieudany: brak pamieci na odpowiedz errno=12 ENOMEM` (v1.2.2)
  — panelowi zabrakło pamięci już przy odbieraniu odpowiedzi.
- `tag=PANEL zdarzenie=symulacja_centrali czujniki=…` — centrala włączyła
  albo wyłączyła symulację czujnika (`brak` = żadna).
- `tag=STATUS lvl=ERR zdarzenie=odpowiedz_nieczytelna przyczyna=json|kod_http|nie_http|brak_ciala …`
  — odpowiedź przyszła, ale nie dało się jej użyć; dalej w linii kod HTTP,
  błąd JSON, pamięć, początek i koniec treści. Najwyżej jedna na 10 s.
  **`json=NoMemory` znaczy: odpowiedź jest dobra, a panelowi zabrakło
  pamięci** (patrz `ram=` w tej samej linii).
- `tag=PANEL lvl=WARN zdarzenie=dane_nieaktualne` / `dane_wrocily` — chwila,
  w której kafelki przeszły na `--` i w której wróciły.
- `tag=WIFI zdarzenie=skan_centrala` — każda sieć `PiecCO_AP` widziana przy
  starcie. Tylko przy zimnym starcie, więc log warto łapać od włączenia.

Linie dodane w v1.2.1 (panel bez danych):

```
tag=PANEL lvl=WARN zdarzenie=dane_nieaktualne wiek_s=10 prog_s=10 wifi=1 przyczyna=milczy restart_za_s=34
tag=WIFI lvl=WARN zdarzenie=wymuszam_polaczenie nr=1 szukam=ten_sam_bssid bssid=24:6F:28:11:22:33 kanal=6 rssi=-45 bez_danych_s=12 msg="..."
tag=WIFI zdarzenie=rozlaczono kod=201 nazwa=NO_AP_FOUND nowych=1 lacznie=3
[STATUS] GET nieudany: connect() natychmiastowy blad errno=118 EHOSTUNREACH
tag=PANEL lvl=ERR zdarzenie=autorestart przyczyna=wifi bez_danych_s=45 nr_z_rzedu=1 w_serii=1 lacznie=1 wifi=0 rssi=0 rozl_kod=201 rozl_nazwa=NO_AP_FOUND rozl_n=14 ostatni_blad="..." ram=... ram_blok=... ram_min=... alarmy=0x00 msg="..."
tag=PANEL lvl=WARN zdarzenie=start_po_autorestarcie nr_z_rzedu=1 w_serii=1 zgloszony_nr=0 ... zglaszam_centrali=auto_wifi_r201_n1_t45_h61_b31_en118
tag=PANEL zdarzenie=autorestart_zgloszony powod=auto_wifi_r201_n1_t45_h61_b31_en118 msg="..."
```

- `przyczyna=wifi | milczy | odp | pam` — to samo, co napis w nagłówku
  (`pam` = brak pamięci w panelu, od v1.2.2).
  `restart_za_s=-1` — przy tej przyczynie restartu już nie będzie.
- `tag=PANEL lvl=WARN zdarzenie=autorestart_pominiety` — odpowiedzi centrali
  są nieczytelne mimo dwóch restartów z rzędu; panel czeka bez restartu.
- `tag=KOMENDA lvl=WARN zdarzenie=polecenie_nieudane pole=czasOn cialo="pole=czasOn&wartosc=7" powod=odrzucone|brak_odpowiedzi`
  (od v1.4.2) — centrala nie potwierdziła polecenia z dotyku; to samo
  pokazuje czerwony pasek na dole ekranu. `zdarzenie=stara_wartosc_pominieta
  pola=…` — odczyt ustawień wystartował przed końcem polecenia, wymienione
  pola zostały z ekranu. `zdarzenie=kolejka_pelna` — więcej niż 6 różnych pól
  czekających naraz (w praktyce nieosiągalne), polecenie odrzucone z paskiem
  `ZA DUZO POLECEN NARAZ - POWTORZ`.
- `tag=PANEL zdarzenie=autorestart_licznik_wyzerowany z_rzedu=1->0 w_serii=1->1`
  — dane poprawne od 2 minut: następny samoczynny restart znów po 45 s.
  Po godzinie taka sama linia z `w_serii=…->0`: koniec serii.
- `nr_z_rzedu` — restarty bez 2 minut poprawnych danych pomiędzy (od tego
  zależy, po ilu sekundach będzie następny); `w_serii` — restarty bez godziny
  poprawnych danych pomiędzy (ten numer idzie do centrali jako `n…`).
- `zglaszam_centrali=sw` w linii `start_po_autorestarcie` — ten restart
  z serii nie jest zgłaszany centrali (zgłoszony był nr `zgloszony_nr`).
- `autorestart_zgloszony` — centrala odpowiedziała na zapytanie z powodem
  restartu, czyli go dostała.
- `tag=WIFI zdarzenie=rozlaczono kod=…` — każde rozłączenie WiFi z kodem
  przyczyny podanym przez radio. Najczęstsze: `201 NO_AP_FOUND` (sieci
  centrali nie ma w eterze), `200 BEACON_TIMEOUT` (centrala przestała
  nadawać), `8 ASSOC_LEAVE` (panel rozłączył się sam przed kolejną próbą),
  `15 4WAY_HANDSHAKE_TIMEOUT` (typowo złe hasło).
- `errno=…` w liniach `GET nieudany` — dlaczego nie udało się nawet zacząć
  połączenia: `EHOSTUNREACH`/`ENETUNREACH` = panel nie ma połączenia WiFi
  albo adresu, `ENOMEM`/`ENOBUFS` = w panelu zabrakło pamięci.
- Linia `tag=PANEL fw=…` ma na końcu nowe pola: `bez_danych_s`, `przyczyna`
  (`-` = nic nie brakuje), `wymuszen`, `rozl_kod`, `rozl_n` (rozłączenia WiFi
  od startu), `autorestartow` (od włączenia zasilania).

Linie dodane w v1.3.0 (ekran Wykresy). Przykłady z testów na PC — `ms=`
i `ram=` na płytce będą inne:

```
tag=WYKRESY zdarzenie=start tryb=dzien ram=52000
tag=WYKRESY zdarzenie=pobrano tryb=dzien sposob=centrala punktow=96 przerw=0 wierszy_centrali=1440 linii=98 ucietych_linii=0 bajtow=18207 ms=25 ram=52000 ram_min=45000
tag=WYKRESY zdarzenie=stara_centrala kod=302 msg="centrala nie zna /api/history/panel (firmware starszy niz 3.58.4) - pobieram cala historie po staremu"
tag=WYKRESY zdarzenie=pobrano tryb=dzien sposob=panel punktow=91 przerw=0 wierszy_centrali=-1 linii=1440 ucietych_linii=0 bajtow=99860 ms=135 ram=52000 ram_min=45000
tag=WYKRESY lvl=WARN zdarzenie=pobrano_czesc tryb=tydz sposob=panel powod=limit_czasu etap=c punktow=55 linii=1701 bajtow=299837 z_zapowiedzianych=352084 ms=20010 msg="limit czasu calosci"
tag=WYKRESY zdarzenie=brak_danych tryb=dzien sposob=centrala przyczyna=pusto punktow=0 wierszy_centrali=0 linii=2 bajtow=119 ms=5
tag=WYKRESY lvl=WARN zdarzenie=blad tryb=dzien sposob=centrala przyczyna=limit_czasu kod=200 etap=p errno=0 punktow=0 linii=47 bajtow=9000 ms=6020 ram=52000 ram_blok=40000 msg="centrala przestala wysylac w trakcie"
tag=WYKRESY zdarzenie=przerwano powod=wyjscie_z_ekranu tryb=tydz po_ms=2730 linii=228
```

- `zdarzenie=start` — dotknięto `POKAZ WYKRES`; `tryb=godz|dzien|tydz`.
- `zdarzenie=pobrano` — wykres jest na ekranie.
  - `sposob=centrala` — punkty policzyła centrala (3.58.4);
    `sposob=panel` — panel pobrał cały CSV i policzył je sam (starsza centrala).
  - `punktow`, `przerw` — ile punktów z danymi i ile przerw ma wykres;
  - `wierszy_centrali` — z ilu wierszy swojej historii centrala policzyła
    punkty (`-1` przy starym sposobie);
  - `linii`, `bajtow` — ile linii i bajtów treści przyszło;
    `ucietych_linii` — linie dłuższe niż bufor panelu (ma być 0);
  - `ms` — czas od dotknięcia do wykresu; `ram`, `ram_min` — wolny RAM po
    wszystkim i jego minimum od startu panelu.
- `zdarzenie=stara_centrala kod=…` — centrala nie zna nowego adresu
  (`302` to zwykła odpowiedź firmware'u do 3.58.3); panel pobiera po staremu.
- `zdarzenie=pobrano_czesc` — tylko stary sposób: wykres z części danych,
  z dopiskiem `NIEPELNE`; `powod=limit_czasu|urwana`,
  `z_zapowiedzianych` — ile bajtów centrala zapowiedziała.
- `zdarzenie=brak_danych przyczyna=pusto|za_malo` — centrala odpowiedziała
  poprawnie, ale nie ma jeszcze z czego zrobić wykresu. To nie błąd.
- `zdarzenie=blad przyczyna=…` — wykresu nie ma. Przyczyny:
  `brak_wifi`, `brak_polaczenia`, `limit_czasu`, `http` (kod w `kod=`),
  `urwana`, `zla_odpowiedz`, `brak_pamieci`. `etap=` mówi, w którym miejscu:
  `g`, `n`, `a`, `l` nie udało się połączyć (`l` = minął limit 1,5 s),
  `s` nie udało się wysłać zapytania, `h` połączono i brak odpowiedzi,
  `p` odpowiedź zaczęła przychodzić i ustała, `c` limit 20 s na całość,
  `r` błąd odczytu, `z` i `k` to nie była odpowiedź, którą panel umie czytać,
  `-` sieć zadziałała (przyczyna jest w treści odpowiedzi albo w kodzie HTTP).
  `errno=` to numer błędu gniazda (0 = brak).
- `zdarzenie=przerwano powod=wyjscie_z_ekranu` — wyjście z wykresu przed
  końcem pobierania; panel zamknął połączenie.

**Powód samoczynnego restartu w logu centrali** (`tag=RESET-DIAG … powod=…`),
na przykładzie `auto_wifi_r201_n1_t45_h61_b31_en118`:

| Pole | Znaczenie |
|---|---|
| `auto` | panel zrestartował się sam, bo nie miał danych |
| `wifi` | czego brakowało: `wifi` (brak połączenia z siecią centrali), `milczy` (WiFi jest, centrala nie odpowiada), `odp` (odpowiedź nieczytelna), `pam` (panelowi zabrakło pamięci; v1.2.2), `lvgl` (błąd wewnętrzny biblioteki ekranu, zwykle też brak pamięci — restart od razu; v1.2.2) |
| `r201` | ostatni kod rozłączenia WiFi (`r0` = nie było żadnego) |
| `n1` | który to taki restart w serii (serię kończy godzina poprawnych danych); przeskok numeru, np. z `n3` na `n6`, to restarty, których panel nie zgłaszał |
| `t45` | ile sekund panel był bez danych |
| `h61`, `b31` | wolny RAM i największy wolny blok, w kB. Od v1.2.2 to prawdziwe liczby; zdrowy panel ma tu kilkadziesiąt, `h1_b0` znaczy brak pamięci |
| `en118` | ostatnia nieudana próba statusu — etap i numer błędu: `el0` centrala nie odpowiada na próbę połączenia, `ec0` połączono, brak odpowiedzi, `en118` połączenie odrzucone od razu (118 = brak drogi do centrali, 12 = brak pamięci), `eo500` odpowiedź nieczytelna (kod HTTP), `em200` odpowiedź przyszła, zabrakło pamięci na jej odczytanie, `em12` zabrakło pamięci już na jej odebranie, `ev0` błąd biblioteki ekranu |

Którą wersję panel ma wgraną, też widać w logu centrali: gdy panel zgłosi
się z inną wersją niż poprzednio (albo pierwszy raz po restarcie centrali),
centrala pisze `tag=OTA-PANEL lvl=INFO zdarzenie=wersja_zgloszona wersja=v1.4.0`.

**Aktualizacja przez centralę (v1.4.0)** — linie `tag=OTA-PANEL` w logu
panelu:

- `zdarzenie=stan_przy_starcie obraz=… zatwierdzony=… zapis_stan=… zapis_prob=… zapis_klucz=…`
  — raz, przy starcie. `obraz` to identyfikator programu, z którego panel
  pracuje (`nieznany` = nie udało się go odczytać). `zatwierdzony=0` to
  pierwszy start po wgraniu przez centralę. `zapis_*` to to, co panel pamięta
  o ostatniej ofercie: `zapis_stan` 0 nic, 1 próby w toku, 2 plik wgrany
  i czeka na ocenę po restarcie, 3 nowy program działa, 4 odmowa.
- `zdarzenie=decyzja akcja=… powod=… oferta=… nr=…` — przy każdej zmianie
  decyzji, nie co sekundę:
  - `akcja=nic powod=brak_oferty` — centrala nic nie oferuje;
  - `akcja=czekaj` — oferta jest, panel jeszcze nie zaczyna. `powod`:
    `alarm`, `brak_wifi`, `brak_danych`, `po_starcie` (pierwsze 20 s),
    `odstep` (30 s po nieudanej próbie), `siec_zajeta` (wykres albo
    polecenie w drodze), `dotyk` (15 s od ostatniego dotyku), `bateria`,
    `pamiec`;
  - `akcja=pomin` — nic do zrobienia: `juz_mam` (panel pracuje na tym
    pliku), `juz_wgrane` (ta oferta została już wykonana), `czeka_na_ocene`;
  - `akcja=odmow` — panel tej oferty nie wgra: `odmowa`, `proby_wyczerpane`.
- `zdarzenie=start wersja_docelowa=… oferta=… proba=1/3 ram=… ram_blok=…` —
  początek pobierania. `oferta=n<nr>:<identyfikator>` przy centrali 3.58.6,
  `oferta=t:<tag>` przy starszej.
- `zdarzenie=pobrano_ok obraz=… bajtow=… trwalo_ms=… nvs=1 restart_za_chwile`
  — plik wgrany i sprawdzony; restart. **`trwalo_ms` to liczba, której testy
  na PC nie dają.**
- `zdarzenie=ten_sam_plik` — plik od centrali okazał się programem, z którego
  panel już pracuje; nic nie zostało wgrane.
- `lvl=WARN zdarzenie=przerwana powod=alarm|oferta_wycofana bajtow=… z=…` —
  pobieranie przerwane; ta próba się nie liczy.
- `lvl=ERR zdarzenie=nieudana powod=… proba=2/3 koniec_prob=0 http=… bajtow=… z=… etap=… nvs=… blad="…"`
  — próba nieudana. `powod`: `pobieranie` (sieć albo centrala), `obraz`
  (plik nie jest poprawnym programem dla tego panelu), `za_duzy`, `haslo`
  (centrala odrzuciła hasło OTA — inne `SECRET_OTA_HASLO` w `secrets.h` panelu
  i centrali), `zapis` (zapis do pamięci programu). `koniec_prob=1` — panel
  tej oferty więcej nie próbuje i zgłasza centrali odmowę. `etap` jak
  w liniach `tag=WYKRESY`.
- `zdarzenie=nowy_firmware_dziala obraz=… wersja=…` — pierwszy start nowego
  programu, zatwierdzony.
- `lvl=ERR zdarzenie=nowy_firmware_wycofany wgrany=… dziala=…` — po wgraniu
  i restarcie działa inny program niż wgrany: nowy nie wstał i bootloader
  wrócił do poprzedniego.
- `lvl=ERR zdarzenie=brak_zapisu_nvs` — panel nie mógł zapisać stanu
  aktualizacji, więc jej nie zaczął.

Hasło OTA nie pojawia się w logu: adres pliku jest wypisywany jako
`/panel-ota.bin?token=***`.

Linie `tag=OTA-PANEL` w logu centrali 3.58.6 opisuje `README.md` jej paczki.

Stary, gęsty log `[NET-DIAG] start/wyslano/sukces` można przywrócić, ustawiając
`SiecCfg::POZIOM_LOGU = 2` w `src/siec_nieblokujaca_LCD.h`.

## Aktualizacja przez centralę i Telegram (OTA)

Od panelu **v1.4.0** i centrali **3.58.6**. Jak to działa i co się zmieniło:
rozdział „Co zmienia v1.4.0” na górze. Stan sprzed zmian:
`RAPORT_OTA_PANELU_PRZEZ_CENTRALE.md` w katalogu głównym repozytorium.

**Żadna aktualizacja tą drogą nie była jeszcze wykonana na tych
urządzeniach.** Pierwszą warto zrobić przy panelu podłączonym do komputera
(log) i z kablem pod ręką.

### Krok po kroku

1. Zbuduj firmware panelu w PlatformIO. Plik:
   `LCD-Centrali/.pio/build/esp32dev/firmware.bin`.
2. Sprawdź go (z katalogu głównego repozytorium):

   ```
   python3 narzedzia/ota_panelu_sprawdz.py --tag <tag wydania> --bin LCD-Centrali/.pio/build/esp32dev/firmware.bin
   ```

   Kod wyjścia 1 = nie wysyłaj komendy; skrypt pisze dlaczego.
3. Dołącz plik do **najnowszego** wydania na GitHubie pod nazwą
   `firmware_panel.bin`. Centrala zawsze bierze najnowsze wydanie — to samo,
   z którego `/update` bierze `firmware.bin` dla siebie. Tag wydania może być
   dowolny: od v1.4.0 nie musi być równy wersji panelu.
4. Telegram: `/update_panel`. Centrala pobiera plik na swój dysk i pisze, że
   czeka na panel.
5. Panel zaczyna sam, zwykle w ciągu minuty (warunki: „Jak to działa”,
   punkt 3). Na ekranie `AKTUALIZACJA PANELU` i pasek; potem restart.
6. Centrala pisze `Panel zaktualizowany: …` — albo czym innym się skończyło.

### Gdy coś nie idzie

| Co widać | Co to znaczy |
|---|---|
| Po 5 minutach wiadomość, że panel jeszcze nie zaczął, z przyczyną | Centrala podaje, na co panel czeka: alarm, dotyk, bateria, pamięć, brak kontaktu. Oferta czeka dalej, do 24 h. |
| Pasek postępu znika, panel pracuje dalej | Próba nieudana albo przerwana alarmem. Kolejna po 30 s; najwyżej trzy. Przyczyna: linia `zdarzenie=nieudana` albo `przerwana` w logu panelu. |
| `Panel odmówił aktualizacji … (powód: …)` | Panel tej oferty nie wgra: trzy nieudane pobrania, zły plik, plik za duży, złe hasło, nowy program nie wstał. Po usunięciu przyczyny: `/update_panel` jeszcze raz. |
| Chcę to zatrzymać | `/update_panel_anuluj`. Jeśli plik właśnie idzie, panel przerwie pobieranie przy najbliższym odpytaniu centrali (2 s). |
| Panel po aktualizacji nie wstaje | Program jest zatwierdzany dopiero po narysowaniu ekranu i odpytaniu centrali. Jeśli zawiesi się albo zrestartuje wcześniej, bootloader wraca do poprzedniego programu. **Ta droga powrotu nie była sprawdzona na płytce** — stąd kabel pod ręką. |

### Co wolno, czego nie

- Ekran prosi, żeby w trakcie nie wyłączać zasilania — bo próba przepada
  (liczy się do trzech). Samo wyłączenie nie powinno niczego zepsuć: stary
  program zostaje nietknięty, nowy trafia do drugiej połowy pamięci programu
  i jest ustawiany jako startowy dopiero po sprawdzeniu całości. Tak działa
  mechanizm ESP32; na płytce nie było to próbowane.
- Usypianie po bezczynności (gdy zostanie włączone — krok 3; dziś panel nie
  usypia) jest na czas pobierania zablokowane w `idzSpac()`; dotyk nie
  przerywa pobierania, a ekrany są zasłonięte nakładką.
- W czasie alarmu centrala nie podaje ani oferty, ani pliku, a panel nie
  zaczyna. Alarm ma pierwszeństwo także w trakcie: pobieranie jest
  przerywane, ekran alarmu i brzęczyk działają jak zawsze.
- Hasło (`SECRET_OTA_HASLO` w `secrets.h` panelu i centrali) musi być to samo
  po obu stronach. Idzie po sieci WiFi centrali w adresie zapytania — tak
  samo jak dotąd.

### Panel starszy niż v1.4.0

Z centralą 3.58.6 starszy panel pobiera plik po staremu — przy starcie,
z pustym ekranem — ale tylko raz: gdy zgłosi się ponownie, centrala kończy
ofertę i pisze, czy wersja się zmieniła. Z centralą do 3.58.5 starszy panel
wgrywa ten sam plik przy każdym starcie, dopóki tag wydania nie jest równy
jego wersji (opis w raporcie).

## Co zostało sprawdzone, a co nie

**v1.4.1, v1.4.0 i v1.3.0 nie były budowane w PlatformIO ani uruchamiane na
płytce.** Na płytce sprawdzona jest v1.2.2 (niżej). v1.3.0 różni się od niej
ekranem Wykresy i sposobem pobierania jego danych; v1.4.0 dokłada
aktualizację przez centralę. Reszta kodu jest ta sama.

- **Na PC, z atrapami sprzętu:** prawdziwy `main.cpp` i dashboard uruchomione
  zwykłym `g++` przeciwko udawanym centralom — 48 scenariuszy (v1.4.1 dokłada
  `poprawki_v141`: limit odpowiedzi, licznik odmów pamięci, zrzut po awarii,
  jasność 0 % → 5 %), plus 442 sprawdzenia jednostkowe; także pod AddressSanitizer
  i UBSan. Udawana centrala wysyła ten sam JSON co firmware 3.58.3. W czterech
  scenariuszach z v1.2.2 panel nie dostaje pamięci na żądanie testu — tak, jak
  na płytce z logu z 2026-11-12.
- **Aktualizacja przez centralę (v1.4.0), na PC:** dwanaście scenariuszy
  `ota_*`. Po drugiej stronie nie stoi udawana logika, tylko **kod decyzji
  wycięty z firmware'u centrali 3.58.6** (`testy_host/kod_centrali/`; testy
  centrali pilnują, że to ten sam tekst co w jej pliku). Scenariusze:
  - cały przebieg w trakcie pracy: oferta, pobranie 1,2 MB z paskiem
    postępu, sprawdzenie pliku, restart; pierwszy start nowego programu
    i potwierdzenie przez centralę;
  - nowy program nie wstał i wrócił poprzedni — odmowa, bez ponownych prób;
  - trzy nieudane pobrania (cisza, zerwane połączenie, błąd HTTP) — odmowa,
    panel pracuje dalej;
  - plik uszkodzony, złe hasło, plik za duży, program dla innego układu,
    plik inny niż w ofercie — odmowa po jednej próbie;
  - alarm przed i w trakcie; oferta wycofana w trakcie;
  - każdy z warunków startu z osobna (czas po starcie, dotyk, pamięć,
    bateria, zapis w NVS);
  - plik, z którego panel już pracuje; centrala, która nie odpowiada na
    status, ale plik wysyła; panel, który nie zna sumy własnego programu;
  - centrala do 3.58.5: jedno wgranie, potem — mimo że jej flaga zostaje —
    żadnego kolejnego.

  Osobny skrypt (`testy_host/sprawdz_czulosc_ota.py`) 23 razy psuje jedną
  rzecz w kodzie aktualizacji i sprawdza, że testy to wykrywają (23 z 23).
  **Udawane są:** pamięć programu (zapis, sprawdzenie obrazu, wybór programu
  startowego), bootloader i jego powrót do poprzedniego programu, pamięć
  NVS, sieć. Czasy z tych testów (plik 1,2 MB w ok. 8 s, najdłuższy obrót
  pętli 35 ms) wynikają z założeń atrapy: 150 kB/s i 15 ms na 4 kB zapisu.
  Nie są pomiarem płytki.
- **Ekran Wykresy (v1.3.0), na PC:** dziewięć scenariuszy `wykresy_*` — wykres
  z punktów centrali w trzech zakresach, starsza centrala, przerwy w danych,
  brak danych, odpowiedź urwana, cisza w połowie, brak odpowiedzi, odpowiedź,
  która nie jest historią, brak WiFi, wyjście z ekranu i alarm w trakcie
  pobierania, pobieranie dłuższe niż limit, centrala 3.58.5 tuż po restarcie
  (dodany razem z paczką 3.58.5; firmware panelu bez zmian). Lista:
  `testy_host/README.md`.
  - Odpowiedzi centrali w tych testach nie są pisane ręcznie: to pliki
    wypisane przez kod centrali 3.58.5 (`testy_host/wzorce_centrali/`;
    9 z 11 centrala 3.58.4 wypisuje co do bajta tak samo), a testy centrali
    przy każdym uruchomieniu sprawdzają, że jej kod nadal daje dokładnie
    te pliki.
  - Rysowanie ze starego CSV jest porównane z v1.2.2 punkt w punkt
    (`testy_host/wzorce_v122/`: dzień, godzina, tydzień, dzień z przerwą).
  - Czasy z tych testów (np. `ms=25`) nie są pomiarem płytki — tam sieć
    jest lokalna.
- **Pamięć, na PC** (`testy_host/pomiar_pamieci.sh`): ten sam firmware
  zbudowany jako program 32-bitowy, z licznikiem każdego przydziału pamięci
  i z narzutem sterty ESP32. Po starcie trzyma 129 244 B — tyle samo co
  v1.2.2 (v1.1.0: 170 324 B, v1.2.0: 170 572 B); jedno odpytanie centrali
  bierze chwilowo 5 384 B (v1.2.0: 7 208 B); przez 10 minut pracy nie
  przybywa nic. Pobranie i narysowanie wykresu bierze chwilowo 2 452 B
  (punkty z centrali) albo 5 412 B (cały CSV), razem z odpytaniem statusu,
  które wypada w tym samym czasie; sam kod pobierania nie prosi o pamięć ze
  sterty, a pięć wykresów z rzędu nie zostawia nic. Zmiennych statycznych
  jest o 512 B więcej niż w v1.2.2 (bufor jednej linii odpowiedzi i stan
  pobierania). Skrypt pilnuje tych liczb limitami. Wszystkie scenariusze
  przechodzą także w tym modelu. Pamięci, którą na czas pobierania bierze
  stos sieciowy płytki, ten pomiar nie widzi. (Przy wydaniu v1.3.0 te
  liczby były o ok. 0,2 kB wyższe — 5 588, 2 884 i 5 616 B, tak też są
  w komentarzu w `src/main.cpp`. Model liczył wtedy każde zmniejszenie
  bloku pamięci jak nowy przydział; sterta ESP32 zmniejsza blok w miejscu.)
  **v1.4.0:** po starcie 129 324 B (80 B więcej), odpytanie centrali
  5 464 B (80 B więcej — dłuższy adres zapytania), wykres 2 452 B albo
  5 492 B, zmiennych statycznych o 898 B więcej niż w v1.3.0 (drugi obiekt
  pobierania i stan aktualizacji). Limit zmiennych statycznych w skrypcie
  podniesiony z 5 000 do 6 000 B, z uzasadnieniem w skrypcie.
- **Czy RAM-u starczy, na PC** (`testy_host/pomiar_pamieci.sh --przypadki`,
  2026-11-12): 29 przypadków pracy — każdy ekran, wykresy na wszystkie
  sposoby z 8 seriami, błędy centrali i sieci, alarm w trakcie pobierania,
  starsza centrala z całym CSV, doba pracy, 300 wykresów z rzędu, a od
  v1.4.0 także aktualizacja panelu (cały plik 1,2 MB i przerwana w połowie).
  Najwięcej pamięci naraz ponad stan po starcie: 25 496 B (v1.3.0:
  25 416 B) — przy otwartych Wykresach; aktualizacja bierze 11 484 B. Druga
  runda tych samych czynności nie zostawia nic. Osobno: sterta modelu
  z limitem — od 24 900 B wolnego RAM-u w górę nie ma ani jednej odmowy
  pamięci. Przeliczenie na płytkę i opis: „Pamięć (v1.4.0)” i „Czy RAM-u
  starczy” wyżej oraz `RAPORT_PAMIEC_RAM_LCD_I_CENTRALA.md` w katalogu
  głównym repozytorium.
- **Składnia i typy, prawdziwymi nagłówkami ESP32:** wszystkie trzy pliki
  `.cpp` bez błędów z arduino-esp32 3.0.7 i 3.3.8, ESP-IDF 5.1, TFT_eSPI,
  LVGL i ArduinoJson (`testy_host/sprawdz_naglowki_esp32.sh`; kompilator clang,
  bez linkowania).
- **Wersje bibliotek:** od v1.4.1 `platformio.ini` przypina LVGL 8.4.0 i
  ArduinoJson 7.4.3 (do v1.4.0 dopuszczał każde LVGL 8.x od 8.3.11 i każdy
  ArduinoJson 7.x od 7.2.0 — którą wersję miał dany komputer, zależało od
  tego, kiedy PlatformIO je pobrał). Testy na PC i pomiar pamięci idą na tych
  samych wersjach; v1.4.0 przechodziła też z LVGL 8.3.11 i ArduinoJson 7.2.1:
  442 sprawdzenia jednostkowe, 47 scenariuszy, `pomiar_pamieci.sh --przypadki`. Z nowszymi bibliotekami pamięć po starcie
  wychodzi identyczna, a odpytanie centrali o 140 B mniejsze (5 324 B);
  aktualizacja panelu bierze 11 344 B zamiast 11 484 B.
- **Na płytce** (2026-11-12, **v1.2.2**): firmware zbudowany w PlatformIO
  i wgrany przez użytkownika. Panel startuje, zgłasza centrali `v1.2.2`, ma
  49,7 kB wolnego RAM-u po starcie i w ok. 40 s logu odczytał wszystkie
  odpowiedzi. Liczby: „Wynik na płytce” wyżej.
- **Układ pliku z programem (v1.4.0):** kod, który ocenia pobierany plik
  (nagłówek, numer układu, identyfikator z sumy na końcu), jest sprawdzony
  także na trzech prawdziwych obrazach zbudowanych narzędziami Espressif —
  razem z odpowiednim kodem centrali
  (`firmware-patch/archiwum/v3.58.6-panel-ota/tests/sprawdz_prawdziwe_obrazy.sh`).
- **Nie sprawdzone na płytce, v1.4.0:** kompilacja w PlatformIO; odczyt
  sumy własnego programu (linia `stan_przy_starcie obraz=…` — sprawdzenie
  opisane w „Po wgraniu”); cała aktualizacja przez centralę — pobieranie
  pliku przez WiFi centrali, zapis do pamięci programu (biblioteka kasuje ją
  blokami po 64 kB i każde kasowanie zatrzymuje na ułamek sekundy oba
  rdzenie, więc pętla i ekran będą wtedy wolniejsze niż w modelu),
  sprawdzenie obrazu, start nowego programu, powrót bootloadera do
  poprzedniego; ile trwa (`trwalo_ms=`) i ile wolnego RAM-u wtedy zostaje;
  zapas stosu pętli; centrala 3.58.6 (jej plik też nie był kompilowany dla
  ESP32).
- **Nie sprawdzone na płytce, v1.3.0:** kompilacja w PlatformIO; ekran
  Wykresy z prawdziwą centralą — ile trwa pobieranie (`ms=`), ile wolnego
  RAM-u zostaje w jego trakcie (`ram_min=`; ekran Wykresy bierze 18,6 kB na
  bufory punktów, a otwarte połączenie swoje), jak wypada przy słabym
  sygnale; centrala 3.58.5 i 3.58.4 (ich pliki też nie były kompilowane
  dla ESP32 — opis w paczkach centrali).
- **Nadal nie sprawdzone na płytce, od v1.2.2:** praca przez wiele godzin;
  zachowanie przy prawdziwym braku pamięci i samoczynne restarty (w logu
  z 2026-11-12 nie było do nich powodu); szybkość rysowania (nie była
  mierzona). Ograniczenia testów na PC opisuje `testy_host/README.md`.
- **Szacunek a pomiar.** Pomiar na PC nie obejmuje pamięci, którą na płytce
  biorą WiFi i system; skrypt przyjmuje dla nich 55,9 kB, wyliczone z logu
  v1.2.0. Szacował 48,6 kB wolnego RAM-u po starcie, płytka pokazała 49,7 kB.
  v1.2.2 zajmuje o ok. 40 kB mniej niż v1.2.0: 41,3 kB mniej pamięci
  przydzielanej w trakcie pracy, 0,9 kB więcej zmiennych statycznych (bufor
  logu). v1.3.0 dokłada 0,5 kB zmiennych statycznych, więc szacunek dla niej
  to ok. 48,1 kB po starcie; v1.4.0 dokłada kolejny 1 kB — ok. 47,1 kB.
  (Tabele wyżej liczą od zmierzonej v1.2.2, 49,7 kB, i dają o 1,1 kB więcej:
  49,2 kB dla v1.3.0 i 48,2 kB dla v1.4.0.)
- **Zachowanie radia jest w testach założeniem.** Scenariusz
  `martwe_polaczenie` (centrala restartuje się tak szybko, że panel dalej
  uważa się za połączony) pokazuje, że od v1.2.1 panel wychodzi z takiego
  stanu sam po ok. 13 s, a v1.2.0 nie wychodzi wcale — ale czy właśnie to
  dzieje się na płytkach, nie wiadomo. Dlatego jest też restart po 45 s,
  który nie zależy od tego założenia.
- Zimny start trwa o czas skanu dłużej (szacunkowo 1,5–2 s; niezmierzone).
