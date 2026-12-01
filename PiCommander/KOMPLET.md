# PiCommander — KOMPLET (stan prac)

**Stan:** 0.4.2 (2026-12-01) — Panel ESP „wszystko po trochu": ekran Status
(`/api/status` — czujniki i stan), terminal ryb przez skrót `:8080/terminal`
w Panelu WWW, szybkie żądania HTTP GET/POST + gotowe przyciski (szablony RYBY
i CENTRALA), ikona aplikacji (SSH + Total Commander), **skaner pokazuje
CO TO ZA urządzenie** (nazwa z listy → tytuł strony WWW → typ po portach).
Do tego UI jak RaspController, SSH bez okienka wpisywania, pliki, monitor.
**47 testów.**

**Cel:** aplikacja Android w stylu RaspController, ale pod TWOJE urządzenia w LAN
(dekoder TV „TV" (zgemmah82h), centrala ESP32, „ryby", drukarka, pozostałe).

## Wykonane
- **0.1.0** — szkielet: SSH (jsch), terminal, pliki (SFTP, pobierz/utwórz/mkdir/
  usuwaj/kopiuj), lista urządzeń z szybkimi komendami, skaner LAN z listą
  znalezionych urządzeń (dodaj jednym kliknięciem), Wake-on-LAN, formularz
  dodawania (walidacja portu), import/eksport JSON.
- **0.1.1** — ekran listy: skan LAN, PORTAL ✓, liczniki, animowane kafle.
- **0.2.0** — skaner przebudowany: na żywo (32 równolegle), zapamiętuje
  WSZYSTKIE znalezione urządzenia (także bez SSH), zakładki Kandydaci/Wszystkie,
  liczniki, auto-wykrywanie typu po portach.
- **0.2.1** — szybkie komendy per urządzenie (Edytuj → Szybkie komendy) +
  przycisk w kafelku i terminalu; testy DeviceTest.
- **0.3.0** — UI jak RaspController: jasny motyw, kropki statusu (online/offline),
  menu Funkcje urządzenia (10 pozycji), Informacje o urządzeniu (busybox-safe),
  Monitor (RAM/CPU/dysk/temp), Lista procesów, formularz jak w RaspController
  (Czas oczekiwania, Hasło/Klucze, oko, TEST POŁĄCZENIA), pasek klawiszy
  terminala (↑↓ ~ / | - > & ;), ścieżka okruszkowa w plikach. **25 testów.**
- **0.3.1** — naprawa kompilacji (dwukropek zamiast `else` w AddDeviceScreen);
  cały kod zweryfikowany kompilatorem Kotlin w piaskownicy.
- **0.3.2** — powłoka SSH: ▶ przy komendach = wykonanie jednym dotknięciem
  (bez okienek), 📋 kopiuje samą odpowiedź, 🧹 czyści ekran terminala.
- **0.3.3** — ulubione foldery (★ + pasek ⭐), kopiuj/przenieś/wklej w menedżerze
  plików (także katalogi), ⋯ menu przy każdym wierszu; SSH: WKLEJ (schowek →
  auto-wykonanie), KOPIUJ (odpowiedź + auto-czyszczenie), WYCZYŚĆ.
- **0.3.4** — obsługa ESP przez HTTP: Panel WWW (przeglądarka w aplikacji),
  polecenia ESP jako HTTP GET, pole Port HTTP w formularzu (ESP → 80), skaner
  wykrywa ESP po portach, kropka statusu sprawdza też HTTP.
- **0.3.5** — naprawa jednego testu (oczekiwany adres bez `:80`); asercje
  wykonane na żywo przed wydaniem. Kod aplikacji bez zmian.
- **0.3.6** — terminal BEZ okienka wpisywania (zgoda użytkownika): WKLEJ
  wykonuje komendę ze schowka natychmiast, bez klawiatury i bez enter.
- **0.4.0** — Panel ESP „wszystko po trochu": ekran Status urządzenia
  (`GET /api/status` → tabela ODCZYT/WARTOŚĆ), skróty URL w Panelu WWW
  (Główna, Terminal :8080, Panel /control, Status, Historia), szybkie żądania
  HTTP GET/POST (składnia `POST /api/x {json}`) + szablony gotowych przycisków
  RYBY (`/api/quick/*`) i CENTRALA (`/api/pompa-manual?stan=…`).
  Wzorzec wzięty z Waszych firmware: repo `ryby-led` (Ryby_LED_fi_S3) i
  `main_centrala.cpp`. **43 testy** (43/43 na żywo + smoke HTTP 9/9).
  **UWAGA: 0.4.0 nie zbudował się na PC** (błąd komentarza — patrz 0.4.1).
- **0.4.1** — naprawa kompilacji (`/*` w komentarzu KDoc zjadał resztę pliku —
  „Unclosed comment") + **ikona aplikacji**: dwa panele Total Commandera +
  tarcza SSH + terminal `>_`, pełny zestaw zasobów (mipmapy, wariant okrągły,
  adaptive icon). Źródło: `PiCommander/ikona-PiCommander.png`.
- **0.4.2** — skaner czytelny: kafelek pokazuje **nazwę urządzenia**
  (z listy → tytuł strony WWW z urządzenia → typ po portach), IP pod spodem,
  chipy portów po 2 w rzędzie (koniec z rozjechanymi kartami). **47 testów.**
  Zamiast pola: pasywna linia polecenia + ▶ dla komend złożonych paskiem
  klawiszy. Tytuł ekranu w jednej linii.

## Testy
32 testy jednostkowe (DeviceTest, NetToolsTest, FormatTest, CmdParseTest,
ShellTest, HttpTest) — sprawdzają JSON urządzeń (także stare zapisy), parsery,
maski IP, porty, cytowanie ścieżek, adresy HTTP, składnię poleceń.
Uruchomienie na PC: `.\gradlew.bat test` (albo wchodzisz w Android Studio →
klawisz ▶ przy teście).

## Urządzenia użytkownika (LAN)
TV (dekoder): zgemmah82h, 192.168.100.103, root:root, busybox (bez /etc/os-release).
centrala: esp32s3-1DAF40, 192.168.100.108. Rob: 10.207.180.234. 192.168.100.45.

## Następne kroki
1. Klucze SSH ED25519 (hasło/Klucze w formularzu — na razie tylko hasło).
2. Okno terminala interaktywne (PTY) — teraz tryb polecenie→wynik.
3. Telnet (port 23, dekodery), OctoPrint (OctoEverywhere). HTTP dla ESP — zrobione (0.3.4).
4. Eksport/Import urządzeń (przyciski w Edytuj — plik JSON).
5. Blokada aplikacji (odcisk palca/PIN).

## Lekcje (żeby nie powtarzać błędów)
- **NIGDY równolegle kilka `edit_file` do TEGO SAMEGO pliku** — edycje się
  nadpisują (lost update, 0.3.6). Albo jedna edycja na plik naraz, albo
  `write_file` z pełną treścią. Zawsze sprawdzić plik po edycji.
- **Kotlin: `if (a) x else y` — NIGDY dwukropek** (`: y` to nawyk z Javy = błąd
  składni, jak w 0.3.0). Przed wysyłką przepuścić kod przez kompilator.
- **Przed wydaniem URUCHOMIĆ asercje testów na żywo** (piaskownica ma JVM —
  można wykonać logikę testów, nie tylko je czytać). Oczekiwanie w teście musi
  być zgodne z realnym zachowaniem funkcji (0.3.4: `:80` w adresie).
- **Składnię można sprawdzić w piaskownicy**: `npm install kotlin-compiler`
  + `pip install jdk4py --break-system-packages`, potem
  `.cache/kt/node_modules/kotlin-compiler/bin/kotlinc-jvm <pliki.kt> -d /tmp/out`
  — błędy składni („Syntax error") są miarodajne; „unresolved reference"
  dla androidx/jsch to oczekiwany hałas.
- **Duplikaty deklaracji** = krytyczny błąd kompilacji („Redeclaration").
  Po przenoszeniu kodu: usunąć stare miejsce, a przed wysyłką
  `grep -rn "^fun \|^object " --include=*.kt | sort` sprawdzić unikalność.
- **Skróty .ps1 MUSZĄ być czysto ASCII** (bez polskich znaków) — inaczej
  błąd parsowania PS. Polskie opisy w plikach .txt, nie w kodzie PowerShell.
- **Sumy SHA256 zawsze generować programowo** (Python/sha256sum), nigdy
  przepisywać z czatu — literówka = „Zła suma" na PC. Zawsze plik
  `PiCommander-<wersja>-SHA256.txt` na Dysku i komenda PC czyta z pliku.
- Pobieranie z Dysku: `https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t`.
- Po każdej zmiany: wersja w build.gradle.kts + plik zmian + komplet + commit/push
  + ZIP na Dysk. Jedna wersja = jeden komplet.
- Aplikacja musi działać na KAŻDym Linuksie (busybox) — bez ostrzeżeń
  „nieobsługiwany system" (takie wady miało RaspController).
- **`/*` w treści komentarza Kotlinu** (np. `/api/quick/*` w KDoc) otwiera
  ZAGNIEŻDŻONY komentarz — powstaje „Unclosed comment" i reszta pliku znika
  (0.4.0, budowa na PC). W komentarzach nigdy nie pisz `/*`; bramka brać
  grep `error` BEZ rozróżniania wielkości liter i przeglądać CAŁY wynik.
- **Unresolved reference symbolu z TEGO SAMEGO pliku** (np. `private val`
  widoczna w tej samej pliku) = ZAWSZE realny błąd pliku, nigdy „hałas
  androidx". Hałas dotyczy TYLKO bibliotek z classpath (androidx, jsch,
  org.json) i członków zmiennych stanu.
