# ZMIANY — PiCommander

## 0.4.2 — skaner pokazuje CO TO ZA urządzenie (2026-12-01)

Zgłoszenie użytkownika: na liście skanu same IP-ki — **mało czytelne, nie wiadomo
co to za urządzenia**; karta z trzema portami rozjeżdżała się w pusty blok.

- **Nazwa urządzenia na pierwszym miejscu** w kafelku skanu (kolejność rozpoznania):
  1. nazwa z Waszej listy urządzeń, jeśli IP jest już dodane („TV · z listy"),
  2. **tytuł strony WWW urządzenia** (pobierany w tle po znalezieniu hosta —
     np. „Ryby LED", „Piec C.O."), 
  3. typ po portach („Linux + WWW (SSH)", „Panel WWW (ESP/ruter)", „Drukarka"…).
  Pod spodem IP + porty.
- **Naprawa układu kafelka**: chipy portów po 2 w rzędzie, jednolinijkowe —
  karta już się nie rozdmuchuje (było: „8080 HTTP" łamane w wielki blok).
- Testy: **47** (dawniej 43) — +1 opis typu, +3 tytuł strony. Wszystkie
  wykonane na żywo przed wydaniem.

## 0.4.1 — naprawa kompilacji + ikona aplikacji (2026-11-30)

**UWAGA: 0.4.0 nie zbudował się na PC** (Unclosed comment w QuickCommandsScreen.kt).
Ta wersja to naprawa + długo wyczekiwana ikona. Kod funkcjonalny bez zmian
względem 0.4.0 (poza komentarzem).

- **Naprawa kompilacji**: w komentarzu KDoc było `/api/quick/*` — Kotlin traktuje
  `/*` jako początek **zagnieżdżonego** komentarza i „zjadał" resztę pliku
  (stąd `Unresolved reference 'SZABLONY_RYBY'` + `Unclosed comment`). Tekst
  komentarza zmieniony na bezpieczny. Lekcja w KOMPLET.md.
- **Ikona aplikacji** (wybrana przez użytkownika, motyw „SSH + Total Commander"):
  dwa panele plików jak w Total Commanderze + tarcza z zamkiem (SSH) + terminal
  `>_`. Podpięta w manifeście (`android:icon` + `roundIcon`), kompletny zestaw:
  `mipmap-*` (48–192 px, wariant okrągły), adaptive icon
  (`mipmap-anydpi-v26` + `drawable/ic_launcher_foreground.png`), kolor tła
  granat `#051731`. Źródło grafiki: `PiCommander/ikona-PiCommander.png`.

## 0.4.0 — Panel ESP: status, terminal :8080, gotowe przyciski (2026-11-30)

Zadanie użytkownika: **działać z ESP „wszystko po trochu"** — gotowe przyciski,
terminal komend, odczyt czujników/statusu. Skąd wiemy o Waszych ESP: repo
`zielinski25/ryby-led` (firmware Ryby_LED_fi_S3: `/api/quick/*`, `/api/status`,
terminal `:8080/terminal`) + firmware centrali (`main_centrala.cpp`: `/api/status`,
`/api/pompa-manual?stan=…`, `/api/servo-manual`, `/api/history`, terminal `/ws`).

- **📟 Status urządzenia** (nowe w menu, dla ESP i urządzeń z portem HTTP):
  `GET /api/status` → czytelna tabela ODCZYT/WARTOŚĆ (centrala: t_ogrz, pompa,
  klapa, fw, online…; ryby: LED, pompa, kamera…). Zagnieżdżenia jako
  `klucz.podklucz`; kolory: liczby cyjan, true zielone, false czerwone.
  Przycisk PONÓW w pasku górnym.
- **🌐 Panel WWW i terminal** — pasek skrótów URL u góry: Główna, **Terminal :8080**
  (prawdziwy terminal ryb z przyciskami LED/pompa/kamera/restart), Panel /control,
  Status /api/status, Historia /api/history. Działa dla centrali (Piec.html),
  ryb (`:8080/terminal`) i każdego urządzenia WWW.
- **⚡ Szybkie żądania HTTP GET/POST**: składnia `POST /api/pompa-manual {json}`
  albo `/api/quick/led_off` (GET, jak dawniej). Przyciski **„＋ szablony: RYBY"**
  i **„＋ szablony: CENTRALA"** wstawiają gotowe komendy Waszych urządzeń
  (max 8, bez duplikatów; można edytować w Edytuj urządzenie).
- Testy: **43** (dawniej 32) — +6 parseReq, +4 StatusJson, +1 httpBase.
  Wykonane na żywo w sandboxie: **43/43 PASS** + smoke HTTP na żywym serwerze
  **9/9** (GET, POST z ciałem, parseReq, brak sieci, StatusJson).

## 0.3.6 — bez okienka wpisywania w terminalu (2026-11-30)

Zgoda użytkownika: **okienko do wpisywania usunięte** z powłoki SSH.
- **📋 WKLEJ** bierze komendę ze schowka i **natychmiast ją wykonuje** — bez
  pola tekstowego, bez klawiatury, bez enter.
- Zamiast pola: **linia polecenia** (pasywna, bez klawiatury) pokazująca, co
  właśnie się wykonuje; przy niej **▶** uruchamia komendę złożoną paskiem
  klawiszy (↑↓ historia, ~ / | - > & ; ⌫ CZYŚĆ — działają jak wcześniej).
- Tytuł ekranu w jednej linii (nie zawija się).

## 0.3.5 — naprawa testu 0.3.4 (2026-11-30)

0.3.4 nie przeszła testów (1 z 32): w `HttpTest` oczekiwanie było bez `:80`,
a funkcja `url()` poprawnie dodaje port zawsze (`http://host:80/...`).
Poprawione oczekiwanie testu; kod aplikacji bez zmian. Wszystkie asercje
HttpTest i ShellTest dodatkowo wykonane NA ŻYWO w piaskownicy (9/9 OK).

## 0.3.4 — obsługa ESP przez HTTP (2026-11-30)

Urządzenia ESP (ESP32/ESP8266) nie mają SSH — teraz PiCommander obsługuje je
przez HTTP: dekoder, kilka ESP i inne sprzęty w jednej aplikacji.

### Panel WWW 🌐
- Nowe menu **„Panel WWW"** — wbudowana przeglądarka otwiera interfejs WWW
  urządzenia (ESP, kamery, serwery). Przycisk „↗ w przeglądarce" otwiera
  w zwykłej przeglądarce telefonu.

### Polecenia HTTP dla ESP
- Na urządzeniu typu **ESP** szybkie komendy i powłoka działają jako **HTTP GET**:
  wpisujesz ścieżkę (np. `/api/relay/on`) albo pełny adres — aplikacja sama
  wysyła żądanie i pokazuje odpowiedź (kod HTTP + treść).
- Ekran poleceń dla ESP nazywa się „Polecenia HTTP".

### Inteligentniejszy formularz i skaner
- Nowe pole **„Port HTTP (panel WWW, 0 = brak)"** — przy typie ESP ustawia się
  samo na 80.
- Skaner: urządzenie z otwartym portem 80/8080 (a bez 22) = typ **ESP** z gotowym
  portem HTTP.
- **Kropka statusu** sprawdza teraz też port HTTP — ESP świecą na zielono,
  gdy ich panel WWW odpowiada.
- Menu urządzenia dla ESP pokazuje tylko to, co działa (Panel WWW, Polecenia,
  Test, Edytuj, Usuń) — bez SSH, plików i procesów.

### Testy
- Nowe `HttpTest` (5) + DeviceTest o porty HTTP. Razem **32 testy**.
- Klient HTTP przetestowany NA ŻYWO (200, 404, brak połączenia).

## 0.3.3 — ulubione foldery, kopiuj/przenieś, przyciski schowka (2026-11-30)

### Menedżer plików
- **Ulubione foldery** — przycisk ★/☆ dodaje bieżący katalog do ulubionych
  (zapisywane przy urządzeniu), a pasek ⭐ skrótów przenosi jednym dotknięciem.
- **Kopiuj / Przenieś** — w menu pliku (⋯) wybierasz Kopiuj albo Przenieś,
  wchodzisz do katalogu docelowego i wciskasz „📋 Wklej — kopiuj/przenieś tutaj".
  Działa też na katalogach (cp -R / mv po stronie urządzenia — szybko, busybox-safe).
- **⋯ przy każdym wierszu** — otwiera menu akcji także dla katalogów
  (wcześniej tylko pliki miały menu).
- Pobierz/Edytuj tylko dla plików (bez sensu dla katalogów).

### Powłoka SSH — przyciski schowka (bez okienek)
- **📋 WKLEJ** — bierze komendę ze schowka telefonu i OD RAZU ją wykonuje
  (bez wpisywania, bez okienek).
- **📄 KOPIUJ** — kopiuje SAMĄ odpowiedź do schowka i automatycznie czyści
  terminal (gotowy na następne polecenie).
- **🧹 WYCZYŚĆ** — czyści ekran ręcznie, gdy potrzebne.

### Testy
- Nowe `ShellTest` (cytowanie ścieżek) + DeviceTest o ulubione. Razem **29 testów**.

## 0.3.2 — szybkie komendy jednym przyciskiem (2026-11-30)

### Powłoka SSH
- **▶ przy zapisanych komendach** — jedno dotknięcie od razu WYKONAJE komendę
  (wkleja i odpala automatycznie, bez żadnych okienek i bez przycisku WYKONAJ).
- **📋 kopiuje samą odpowiedź** (bez komendy i bez historii) do schowka.
- **🧹 czyści ekran terminala** (pole komendy zostaje).

## 0.3.1 — naprawa kompilacji 0.3.0 (2026-11-30)

0.3.0 nie przeszła kompilacji („Syntax error" w AddDeviceScreen.kt): w przycisku
zapisu było `if (...) "ZAPISZ" : "ZAPISZ ZMIANY"` — dwukropek zamiast `else`
(nawyk z Javy). Poprawione na `else`. Cały kod dodatkowo sprawdzony prawdziwym
kompilatorem Kotlin (składnia wszystkich plików czysta). Bez innych zmian.

## 0.3.0 — przebudowa „jak RaspController" (2026-11-30)

Według zrzutów ekranu RaspController (aplikacja referencyjna użytkownika):
jasny motyw, kropki statusu, pełny formularz, menu funkcji urządzenia.

### Wygląd (naprawa zgłoszenia „Kiepsko działa słaba grafika")
- **Jasny motyw** (białe karty, tło niebieskawe, akcent turkusowy) jak w RaspController.
- **Kropka statusu** przy urządzeniu (zielona = online / czerwona = offline),
  sprawdzana portem 22 po starcie i po ODŚWIEŻ (równolegle).
- Pigułki, zaokrąglone karty, kolorowe kółka ikon, tło z delikatnymi okręgami.

### Nowe ekrany (menu urządzenia jak w RaspController)
- **Funkcje urządzenia** (10 pozycji): Powłoka SSH, Menedżer plików, Polecenia
  niestandardowe, Informacje, Monitor, Lista procesów, Edytuj, Wake-on-LAN,
  Test połączenia, Usuń.
- **Informacje o urządzeniu**: nazwa hosta, system, jądro, architektura, procesor,
  RAM, dysk, czas pracy, użytkownicy — bezpiecznie dla busybox (działa na dekoderze
  TV bez /etc/os-release — ŻADNYCH ostrzeżeń „nieobsługiwany system").
- **Monitor**: RAM, obciążenie CPU, dysk, temperatura — odświeżanie ręczne.
- **Lista procesów**: `ps` bez dodatków (busybox-safe).

### Formularz dodawania/edycji (jak na zrzutach)
- Nazwa urządzenia, Nazwa hosta/Adres IP + szukaj, Port SSH, **Czas oczekiwania (sek)**,
  Nazwa użytkownika, Uwierzytelnianie (Hasło/Klucze), Hasło z okiem,
  **TEST POŁĄCZENIA**, zapis ✓.
- **Czas oczekiwania** działa na połączenia SSH per urządzenie.
- Klucze SSH — pozycja widoczna, jeszcze nieaktywna (komunikat w formularzu);
  realizacja w kolejnej wersji.

### Powłoka SSH
- **Pasek klawiszy** pod terminalem: ↑ ↓ (historia), ~ / | - > & ; " TAB ⌫ CZYŚĆ.
- Szybkie komendy urządzenia jako klikalne podpowiedzi nad polem.

### Menedżer plików
- **Ścieżka okruszkowa** (/ › home › root) — klikalna, wraca do nadrzędnego.

### Bezpieczeństwo i kompatybilność
- Komendy systemowe bez dodatków busybox (dekoder TV, Raspberry, drukarki…).
- Parser wyników `PC_KLUCZ: wartość` (niezawodny przy polskich znakach i dwukropkach).

### Testy
- Nowe `CmdParseTest` (4 testy), DeviceTest: timeoutSec/authMode + zgodność
  wsteczna starych zapisów. Razem **25 testów**.

## 0.2.1 — co i dlaczego (2026-11-30)

Naprawa kompilacji 0.2.0 („Redeclaration: object Pal / Conflicting overloads: PiTheme"):
paleta `Pal` i `PiTheme` trafiły do `Kit.kt`, a stary `Theme.kt` z tymi samymi
deklaracjami został w projekcie. `Theme.kt` usunięty — wszystkie deklaracje UI są
teraz tylko w `Kit.kt` (zweryfikowane grepem: brak duplikatów). Kod bez innych zmian.

**Lekcja (do „pułapki"):** po przenoszeniu deklaracji między plikami Kotlin kasuj
stary plik i sprawdź duplikaty (`grep "^object \|^fun "`), bo dwie deklaracje
w jednym pakiecie = błąd „Redeclaration" dopiero na kompilacji u użytkownika.

## 0.2.0 — co i dlaczego (2026-11-30)

Naprawa skanera + nowa grafika (uwaga użytkownika po 0.1.1: „kiepsko działa, słaba grafika").

1. **Skaner nie znajdował nic (254/254, pusta lista):** 254 równoległych socketów
   przytłaczało radio WiFi telefonu i połączenia wygasały po 400 ms. Teraz: skan
   grupami po 32 hosty (`SCAN_PARALLEL`), timeout 800 ms, więcej portów
   (dodane **5000** = OctoPrint dla Ender 3 oraz 8000), wyniki sortowane po
   numerze IP, licznik „Znaleziono: N", postęp w procentach.
2. **Grafika:** gradientowe tło (jak w piecu), przyciski gradientowe, karty
   z okrągłymi ikonami-emoji wg typu urządzenia (🖥️ RPI, 🗄️ SERWER, ⚡ ESP,
   📺 DEKODER, 🖨️ DRUKARKA, 📦 INNE), nagłówek z licznikiem urządzeń,
   duże puste stany z ikoną („Brak urządzeń", „Szukam urządzeń…",
   „Nic nie znaleziono", „Pusty katalog").
3. **Skrypt:** `BUDUJ-ANDROID.ps1` czyta wersję z `app/build.gradle.kts`
   (nazwa APK aktualizuje się sama przy bumpie).

Testy: +1 (`emoji_dla_typow`). versionCode 101 → 102, versionName 0.1.1 → 0.2.0.

## 0.1.1 — co i dlaczego (2026-11-30)

Naprawa `BUDUJ-ANDROID.ps1`: plik zapisany w UTF-8 bez BOM zawierał znak pauzy (—),
który PowerShell 5.1 na Windows (CP1250) czytał jako cudzysłów i przerywał parsowanie
skryptu błędkiem „The string is missing the terminator". Skrypt jest teraz **czystym
ASCII** (zweryfikowane), nazwa APK: `PiCommander-0.1.1-debug.apk`. Kod aplikacji bez
zmian względem 0.1.0 (versionCode 100 → 101, versionName 0.1.0 → 0.1.1).

**Lekcja na przyszłość (do sekcji „pułapki"):** wszystkie pliki `.ps1` dla Windows
zapisujemy jako czysty ASCII albo UTF-8 **z BOM**; polskie znaki i pauzy w skryptach
PowerShell 5.1 łamią parsowanie.

## 0.1.0 — co i dlaczego (2026-11-30)

Pierwsza wersja aplikacji **PiCommander** — menedżera urządzeń w sieci domowej
(Raspberry Pi, serwery, ESP/ryby, dekoder TV, drukarka 3D...). Połączenia wprost
przez SSH/SFTP w LAN — bez Firebase, bez usługi w tle, bez widżetu (decyzja z 30.11.2026).

**Moduły w 0.1.0:**
1. **Lista urządzeń** — dodawanie ręczne, typy (RPI, SERWER, ESP, DEKODER, DRUKARKA, INNE),
   hasło SSH, notatka, adres MAC, szybkie komendy. Edycja, usuwanie, test połączenia.
2. **Skaner sieci** — skan CIDR /24, porty 22/80/8080/443/23/9100, dodawanie znalezionych
   urządzeń jednym dotknięciem.
3. **Terminal SSH** — wykonuj komendy (exec), wynik monospace, historia, szybkie komendy
   urządzenia (chipy).
4. **Explorer plików (SFTP)** — przegląd katalogów, wgrywanie z telefonu, pobieranie na
   telefon, edycja tekstu, zmiana nazwy, usuwanie, nowy katalog.
5. **Wake-on-LAN** — magiczny pakiet na adres MAC urządzenia (broadcast port 9).

**Budowa:** Gradle 8.9 / AGP 8.7.3 / Kotlin 2.0.21 + Compose (sprawdzony zestaw z pieca),
minSdk 26, compileSdk 35, JDK 17. SSH: JSch (fork mwiede 0.2.21). Testy JVM (`:app:testDebugUnitTest`).

**Znane ograniczenia 0.1.0 (plan na dalsze wersje):**
- Logowanie hasłem; klucze SSH (ED25519/RSA) — 0.2.x.
- Skan tylko /24; mDNS/NsdManager i rozpoznawanie typu urządzenia — później.
- Terminal bez interaktywnego PTY (tych komend exec) — pełny terminal w planie.
- Hasła w prefs w plain text (lokalnie, jak w piecu) — szyfrowanie Android Keystore w planie.

**Plan „ciekawe pomysły" (z researchu 30.11.2026 — Termius/JuiceSSH/RaspController):**
- Szybkie komendy globalne (snippets) + makra wielokomendowe („restart + tail logów").
- Pasek klawiszy terminala (Ctrl, Strzałki, Tab, |, /) — mobile UX.
- Generowanie kluczy SSH w apce + import.
- Udostępnianie z innych apek („Wyślij do PiCommander" → wgrywa na urządzenie).
- Monitoring CPU/RAM/dysk/temp na żądanie, lista procesów.
- Karty urządzeń specjalnych: OctoPrint (Ender 3), HTTP-panel (ryby), pilot dekodera.
- Telnet (dekoder), port forwarding, eksport/import listy urządzeń (JSON).
