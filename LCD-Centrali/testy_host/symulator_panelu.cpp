// ============================================================================
// symulator_panelu.cpp - PRAWDZIWY firmware panelu (src/main.cpp + dashboard
// LVGL) uruchomiony na PC przeciwko udawanym centralom
// ============================================================================
// Po co: w tym projekcie nie ma jak sprawdzic zmian w panelu bez plytki, a
// blad zgloszony 2026-11-10 ("kafelki nie reaguja na zmiany w centrali")
// dotyczyl wlasnie tego, czego nie widac w kodzie: z KTORA centrala panel
// rozmawia i co robi z odpowiedzia, ktorej nie umie odczytac.
//
// Jak to dziala:
//   - src/main.cpp, dashboard_lvgl_poc.cpp i lvgl_port.cpp sa kompilowane BEZ
//     zmian, z atrapami sprzetu z katalogu mock/ (opis: mock/atrapa.h),
//     prawdziwym LVGL 8.4.0 i prawdziwym ArduinoJson 7;
//   - warstwa sieciowa panelu (siec_nieblokujaca_LCD.h) uzywa prawdziwych
//     gniazd; polaczenia do 192.168.4.1:80 sa przekierowane (linker:
//     --wrap=connect) do serwera HTTP w tym pliku, ktory odpowiada jako ta
//     centrala, z ktorej punktem dostepowym "radio" atrapy jest polaczone;
//   - czas plytki (millis) plynie tylko przez delay() firmware'u, wiec
//     kazdy scenariusz jest powtarzalny, a minuta pracy trwa ulamek sekundy.
//
// Uzycie (zwykle przez ./uruchom_testy.sh):
//   symulator_panelu <scenariusz> [--obserwacje] [--log] [--wyjscie KATALOG]
//     --obserwacje  nie oceniaj (kod wyjscia 0), tylko wypisz co zaobserwowano
//                   - do uruchamiania STARSZEJ wersji firmware'u dla porownania
//     --log         wypisuj na biezaco to, co firmware pisze na Serial
//     --wyjscie     gdzie zapisac log Seriala i zrzuty ekranu (.bmp)
//   symulator_panelu --lista     wypisuje nazwy scenariuszy
//
// CZEGO TO NIE SPRAWDZA: sterownika ekranu i dotyku, prawdziwego radia, stosu
// lwIP ani czasow na plytce. Model WiFi jest opisany w mock/atrapa.cpp.
// ============================================================================
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <signal.h>
#include <poll.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <unistd.h>

#include <algorithm>
#include <atomic>
#include <climits>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <functional>
#include <map>
#include <mutex>
#include <set>
#include <new>
#include <string>
#include <thread>
#include <vector>

#include <lvgl.h>

#include "Arduino.h"
#include "WiFi.h"
#include "ArduinoOTA.h"   // [v1.5.4] atrapa: ArduinoOTA.symulujWgranie() w scenariuszu ota_vscode
#include "esp_core_dump.h"   // atrapa partycji zrzutu po awarii (scenariusz poprawki_v141)
#include "atrapa_sha256.h"   // suma SHA-256 na koncu testowego "pliku firmware" (scenariusze ota_*)
#include "secrets.h"         // SECRET_OTA_HASLO - to samo haslo, ktore dostaje firmware (atrapa hasel albo src/secrets.h)

// Posrednictwo aktualizacji panelu w centrali 3.58.6: PRAWDZIWY blok decyzji
// [v3.58.6 PANEL-OTA], wyciety z main_centrala.cpp (opis: kod_centrali/CZYTAJ.txt).
// Udawana centrala ponizej podejmuje decyzje tym kodem, a nie jego modelem.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-function"
#include "kod_centrali/panel_ota_blok.inc"
#pragma GCC diagnostic pop

// --- z firmware'u (src/main.cpp) ---
void setup();
void loop();
void testDzwiekuPrzycisk();   // [v1.5.20] main.cpp: przycisk "Test dźwięku" (scenariusz test_dzwieku wola go wprost, gdy ekran WYSWIETLACZ jest zamkniety)
// v1.2.1: pamiec, ktora na plytce przetrwa ESP.restart() (RTC_NOINIT). Starsze
// zrodla (porownanie przez SRC=...) nie maja ani naglowka, ani zmiennej.
#if __has_include("diagnostyka_panelu.h")
#include "diagnostyka_panelu.h"
#endif
#ifdef DIAG_MA_RATUNEK
extern diag::PamiecAutorestartu rtcAutorestart __attribute__((weak));
#define MA_RATUNEK (&rtcAutorestart != nullptr)
#else
#define MA_RATUNEK false
#endif
// --- z dashboardu (src/dashboard_lvgl_poc.cpp) ---
// Naglowek jest we wszystkich wersjach od v1.1.0. Od v1.3.0 definiuje makro
// LVGL_WYKRESY_PUNKTOW i ma inna postac funkcji mostu ekranu Wykresy
// (WykresyFetchCb, ..._strumien_koniec()) - patrz scenariuszWykresyStaryCsv().
#include "dashboard_lvgl_poc.h"
#include "czcionki/czcionki_pl.h"   // lv_font_pl_14/20/28 - scenariusz polskie_litery (v1.4.5)
// w v1.1.0 tej funkcji nie ma:
void lvgl_dashboard_poc_aktualizuj_centrale(const char* znacznik) __attribute__((weak));
void pompaManualWyslij(const char* stanTekst);
void pobierzUstawienia();   // [v1.4.2] scenariusz polecenia_nie_gina: GET ustawien w trakcie polecenia
extern long trybWyboru __attribute__((weak));        // [v1.4.3] scenariusz ustawienia_na_zadanie: tryb pompy, ktory panel zna
extern long trybSerwaWartosc __attribute__((weak));

// LVGL jest tu budowany z include/lv_conf.h TEGO projektu, a ten od v1.2.2
// kieruje bledy wewnetrzne LVGL do panel_lvgl_assert() z main.cpp. Starsze
// zrodla (SRC=... przy porownywaniu wersji) tej funkcji nie maja - dla nich
// ponizsza, slaba wersja robi to, co LVGL robil wtedy na plytce: staje.
extern "C" __attribute__((weak)) void panel_lvgl_assert(void) {
  fprintf(stderr, "LVGL: blad wewnetrzny (assert) - te zrodla firmware'u nie maja panel_lvgl_assert(); na plytce: while(1) i restart przez watchdog\n");
  abort();
}

// Prototyp do pomiar_obciazenia.sh --prototyp (prototypy/ustaw_tylko_zmiany.c):
// liczniki wywolan pominietych i wykonanych. W zwyklych testach tego pliku nie
// ma w programie - slabe symbole maja wtedy adres zerowy.
extern "C" {
extern unsigned long obciazenie_prototyp_pominiete[4] __attribute__((weak));
extern unsigned long obciazenie_prototyp_wykonane[4] __attribute__((weak));
}

// Pomiar pamieci (pomiar_pamieci.sh): funkcje z pomiar_sterty.c. W zwyklych
// testach ich nie ma - pomiar_wstrzymaj jest slabym symbolem (mock/atrapa.h).
#ifdef POMIAR_STERTY
extern "C" {
void pomiar_zrzut(const char* plik, int tryb);
void pomiar_zeruj_szczyty(void);
void pomiar_limit(uint32_t esp_bajtow);
void pomiar_bez_limitu(int o_ile);
void pomiar_lap_awarie(void);
uint32_t pomiar_odmow(void);
uint32_t pomiar_zywe_esp(void);
uint32_t pomiar_zywe_bloki(void);
uint32_t pomiar_szczyt_esp(void);
}
#endif

// ---------------------------------------------------------------------------
// Brak pamieci na zadanie
// ---------------------------------------------------------------------------
// Program jest linkowany z --wrap=malloc,calloc,realloc,free: kazde wywolanie
// tych funkcji z firmware'u, LVGL i ArduinoJson (czyli ze wszystkiego, co na
// plytce korzysta z malloc()) przechodzi przez ponizsze owijki. Scenariusz
// moze kazac im odmawiac - tak jak malloc() na plytce, ktorej skonczyl sie
// RAM (log panelu z 2026-11-12: "json=NoMemory", potem zawieszenie w LVGL).
// Odmowa dotyczy tylko watku firmware'u i tylko czasu, gdy dziala firmware
// (LiczFirmware), nie samego testu. Atrapa String (std::string) przydziela
// przez operator new biblioteki standardowej - jej odmowa nie dotyczy.
extern "C" {
void* __real_malloc(size_t n);
void* __real_calloc(size_t ile, size_t rozmiar);
void* __real_realloc(void* p, size_t n);
void __real_free(void* p);
}

namespace pamiec {
size_t odmawiajOd = 0;          // 0 = nie odmawiaj; inaczej odmow przydzialom o rozmiarze odmawiajOd..odmawiajDo
size_t odmawiajDo = (size_t)-1;
int odmow = 0;                  // ile przydzialow dostalo odmowe
// Liczniki dla pomiar_obciazenia.sh: ile razy firmware (z LVGL i ArduinoJson)
// prosil o pamiec i ile bajtow lacznie. Liczone tylko w czasie pracy
// firmware'u (wFirmware > 0). Atrapy String to nie obejmuje (std::string).
unsigned long long prosb = 0, prosbBajtow = 0, zwolnien = 0;
thread_local int wFirmware = 0; // >0: wlasnie dziala kod firmware'u
// Bufory punktow ekranu Wykresy: 8 x malloc(96 punktow x 4 B) (do v1.5.6:
// x 24 B; v1.5.7 zostawila w punkcie sama wartosc, etykiety sa w jednej
// wspolnej tablicy 96 x 12 B). Sledzone, zeby scenariusz mogl sprawdzic, ze
// istnieja tylko przy otwartym ekranie.
const size_t BUFOR_WYKRESU_B = 96 * 4;
void* buforyWykresow[32];
int zyweBuforyWykresow() {
  int n = 0;
  for (void* p : buforyWykresow) if (p != nullptr) n++;
  return n;
}
bool odmowic(size_t n) {
  if (odmawiajOd == 0 || wFirmware <= 0 || n < odmawiajOd || n > odmawiajDo) return false;
  odmow++;
  // Jak sterta ESP-IDF: przy kazdej odmowie wolany jest hak zarejestrowany
  // przez heap_caps_register_failed_alloc_callback() (firmware v1.4.1 liczy
  // nim odmowy - pole alok_nieudane= w linii "tag=PANEL").
  if (g_atrapa.hakNieudanejAlokacji != nullptr) g_atrapa.hakNieudanejAlokacji(n, 0, "malloc");
  return true;
}
void zapamietaj(void* p, size_t n) {
  if (p == nullptr || n != BUFOR_WYKRESU_B || wFirmware <= 0) return;
  for (void*& q : buforyWykresow) if (q == nullptr) { q = p; return; }
}
void zapomnij(void* p) {
  if (p == nullptr) return;
  for (void*& q : buforyWykresow) if (q == p) { q = nullptr; return; }
}
}  // namespace pamiec

extern "C" void* __wrap_malloc(size_t n) {
  if (pamiec::odmowic(n)) return nullptr;
  if (pamiec::wFirmware > 0) { pamiec::prosb++; pamiec::prosbBajtow += n; }
  void* p = __real_malloc(n);
  pamiec::zapamietaj(p, n);
  return p;
}
extern "C" void* __wrap_calloc(size_t ile, size_t rozmiar) {
  if (pamiec::odmowic(ile * rozmiar)) return nullptr;
  if (pamiec::wFirmware > 0) { pamiec::prosb++; pamiec::prosbBajtow += ile * rozmiar; }
  return __real_calloc(ile, rozmiar);
}
extern "C" void* __wrap_realloc(void* p, size_t n) {
  if (n != 0 && pamiec::odmowic(n)) return nullptr;   // stary blok zostaje, jak w prawdziwym realloc()
  if (pamiec::wFirmware > 0 && n != 0) { pamiec::prosb++; pamiec::prosbBajtow += n; }
  return __real_realloc(p, n);
}
extern "C" void __wrap_free(void* p) {
  pamiec::zapomnij(p);
  if (pamiec::wFirmware > 0 && p != nullptr) pamiec::zwolnien++;
  __real_free(p);
}

#ifdef POMIAR_STERTY
// W 32-bitowym modelu (pomiar_pamieci.sh) biblioteka C++ jest wlinkowana
// statycznie, wiec --wrap=malloc objalby takze jej operator new - a wtedy
// odmowa trafialaby w atrape String (std::string) i konczyla program
// wyjatkiem std::bad_alloc. Prawdziwy String z Arduino przy braku pamieci
// zwraca pusty tekst, nie rzuca wyjatku. Dlatego tu operator new idzie
// prosto do prawdziwego malloc(), tak jak w zwyklych testach (gdzie
// biblioteka C++ jest osobna i owijki jej nie dotycza).
void* operator new(size_t n) {
  // Bez limitu pamieci (pomiar_limit()): patrz t_bez_limitu w pomiar_sterty.c.
  pomiar_bez_limitu(1);
  void* p = __real_malloc(n ? n : 1);
  pomiar_bez_limitu(-1);
  if (p == nullptr) throw std::bad_alloc();
  return p;
}
void* operator new[](size_t n) { return operator new(n); }
void operator delete(void* p) noexcept { __real_free(p); }
void operator delete[](void* p) noexcept { __real_free(p); }
void operator delete(void* p, size_t) noexcept { __real_free(p); }
void operator delete[](void* p, size_t) noexcept { __real_free(p); }
#endif

// main.cpp, pamiec RTC (RTC_DATA_ATTR) - przetrwala gleboki sen; scenariusz
// sen_po_wybudzeniu ustawia ja tak, jak zostawil ja panel przed snem.
extern uint8_t rtcBssidCentrali[6];
extern int32_t rtcKanalCentrali;
extern bool    rtcBssidZnany;
namespace {

// Zakres, w ktorym dziala kod firmware'u (setup(), loop() i funkcje
// dashboardu wolane z testu): tylko wtedy owijki malloc() moga odmawiac i
// tylko to jest liczone przez pomiar pamieci (pomiar_pamieci.sh).
struct LiczFirmware {
  LiczFirmware() { pamiec::wFirmware++; if (pomiar_wstrzymaj != nullptr) pomiar_wstrzymaj(-1); }
  ~LiczFirmware() { pamiec::wFirmware--; if (pomiar_wstrzymaj != nullptr) pomiar_wstrzymaj(1); }
};

// ===========================================================================
// Udawane centrale
// ===========================================================================
enum Tryb {
  TRYB_OK = 0,   // HTTP 200 + poprawny JSON
  TRYB_NAN,      // HTTP 200, ale jedno pole ma wartosc `nan` (tak Arduino wypisuje float NaN)
  TRYB_HTTP500,  // HTTP 500
  TRYB_PUSTA,    // serwer przyjmuje polaczenie i zamyka je, nie wysylajac nic
  TRYB_UCIETA,   // naglowki + polowa tresci, potem zamkniecie
  TRYB_MILCZY,   // serwer przyjmuje zapytanie i nie odpowiada (timeout po stronie panelu)
  TRYB_ODMAWIA,  // nikt nie slucha na porcie (connection refused)
  TRYB_ZA_DLUGA  // HTTP 200, poprawny JSON, ale z dodatkowym polem o dlugosci 20 kB (v1.4.1: limit 8 kB)
};

// Bity Centrala::symulacja - w kolejnosci pol "symulacja_*" w /api/status
// prawdziwej centrali (wifiZbudujJsonStatus() w main_centrala.cpp 3.58.3).
enum SymCentrali {
  SYM_DYM = 1 << 0, SYM_OGRZ = 1 << 1, SYM_BOJLER = 1 << 2, SYM_PANEL = 1 << 3, SYM_POKOJ = 1 << 4,
  SYM_ZEWN = 1 << 5, SYM_POWROT = 1 << 6, SYM_TROCINY = 1 << 7, SYM_CISNIENIE = 1 << 8, SYM_WILGOTNOSC = 1 << 9
};

// Jak centrala traktuje adresy /api/history... (Centrala::wersjaHistorii).
enum WersjaHistorii {
  HIST_PANEL = 0,    // firmware 3.58.4+: zna GET /api/history/panel (gotowe punkty wykresu)
  HIST_302,          // firmware <= 3.58.3: nieznany adres -> przekierowanie 302 na "/" (onNotFound)
  HIST_PRZEDROSTEK   // bardzo stary firmware: "/api/history/cokolwiek" oddaje krotki CSV z kodem 200
};

struct Centrala {
  bool symulator = false;   // true = dodaje "symulator":true, jak centrala-testowa-c3
  std::string fw = "v3.58.8";   // [v1.4.6] pole "fw" statusu (FIRMWARE_VERSION centrali); "" = centrala bez tego pola.
                                // UWAGA: w /api/status wysyla je dopiero centrala 3.58.8 (do 3.58.7 "fw" bylo
                                // tylko w JSON-ie do Firebase i /api/lan/status - stad "Centrala -" na plytce
                                // z panelem v1.4.6 i centrala 3.58.6). Czy prawdziwa centrala wysyla kazde
                                // pole czytane przez panel, sprawdza sprawdz_pola_statusu.py (krok [1b]).
  int trybStatus = TRYB_OK;
  int trybUstawienia = TRYB_OK;
  int trybPost = TRYB_OK;
  // [v1.4.2 C4] Polecenia (POST): tresci po kolei, zapisane ustawienia (nadpisuja
  // jsonUstawienia()), opoznienie odpowiedzi w czasie plytki i odmowa z powodem.
  std::vector<std::string> posty;               // ciala kolejnych POST-ow, np. "pole=czasOn&wartosc=7"
  std::map<std::string, long> ustawieniaZapisane;   // pole -> wartosc z /api/ustawienia-set
  unsigned long postOpoznienieMs = 0;           // tyle czasu plytki centrala "mysli" nad kazdym POST-em
  std::string postBlad;                         // niepuste: kazdy POST konczy sie {"ok":false,"error":...} (HTTP 400)
  // wartosci pokazywane na kafelkach
  double tZewn = 8.0, tBojler = 42.0, tOgrz = 55.0, tOgrzSr = 54.0, tPanel = 12.0, tPokoj = 21.5;
  double tTrociny = 48.6, tPowrot = 20.1;
  double wilgotnosc = 45.0, cisnienie = 1013.2;
  int dym = 120, klapa = 40, syberka = 60, godzina = 20, minuta = 5, dzien = 10, miesiac = 11, rok = 2026;
  bool pompa = false, dymWlaczony = true, rtcOk = true;
  bool alarmOgrzewanie = false, alarmPanel = false, dymAlarm = false;
  int deszczStan = 0, deszczMinuty = -1;   // deszcz_stan / deszcz_min (0 = brak, 1 = nadciaga za N min, 2 = pada, koniec za N min / -1)
  // [v1.5.14] pogoda_kod / pogoda_kod_opad / pogoda_dzien / wiatr_porywy (centrala 3.58.16; -1 = brak).
  // pogodaPola=false: centrala do 3.58.15 - pol w JSON-ie w ogole nie ma.
  bool pogodaPola = true;
  int pogodaKod = -1, pogodaKodOpad = -1, pogodaDzien = -1;
  double wiatrPorywy = -1.0;
  double pogodaTemp = -99.0;   // [v1.5.17] pogoda_temp (centrala 3.58.17): <= -90 -> w JSON-ie null (brak)
  unsigned symulacja = 0;   // suma SYM_*: czujniki, ktore centrala podaje jako symulowane
  // liczniki zapytan, ktore do tej centrali dotarly
  int nStatus = 0, nUstawienia = 0, nPost = 0, nInne = 0;
  std::string ostatniStatusSciezka;   // adres ostatniego zapytania /api/status (z parametrami panel_fw i reset_powod)
  // To, co z parametrem reset_powod robi firmware centrali 3.58.3 (handler
  // /api/status): przy kazdej ZMIANIE wartosci, o ile nowa to nie "sw" ani
  // "deepsleep", pisze linie "tag=RESET-DIAG ... powod=" i wysyla wiadomosc.
  std::string ostatniPowodRestartu;       // g_panelOstatniPowodRestartu centrali (pusty po jej restarcie)
  std::vector<std::string> resetDiag;     // powody, o ktorych centrala napisala w logu i wyslala wiadomosc
  // Posrednictwo OTA panelu - to, co z parametrem panel_fw robi ten sam
  // handler centrali (main_centrala.cpp, znaczniki "[OTA-PANEL]"): flaga
  // "panel_ota_dostepna" znika TYLKO wtedy, gdy tekst zgloszony przez panel
  // jest identyczny z tagiem wydania, na ktore centrala czeka
  // ("if (g_panelOtaDostepna && zgloszona == g_panelOtaWersja)").
  bool panelOtaDostepna = false;          // g_panelOtaDostepna
  std::string panelOtaWersja;             // g_panelOtaWersja: tag wydania z GitHuba
  std::string panelWersjaZgloszona;       // g_panelWersjaZgloszona
  int panelOtaPotwierdzen = 0;            // ile razy centrala uznala aktualizacje za wykonana
  int nStatusZFlagaOta = 0;               // odpowiedzi /api/status wyslane z "panel_ota_dostepna":true
  // Od v1.4.0 testow: domyslnie centrala 3.58.6 (otaNowa = true) - decyzje
  // podejmuje kod wyciety z main_centrala.cpp (panelOta...()). Cztery pola
  // wyzej opisuja centrale do 3.58.5 i licza sie tylko przy otaNowa = false.
  bool otaNowa = true;
  PanelOtaStan ota{};                     // g_panelOta
  PanelOtaPanel otaPanel{};               // g_panelOtaPanel
  uint32_t otaNrOferty = 0;               // licznik ofert (w centrali: NVS "panOtaNr")
  std::vector<std::string> otaWyniki;     // decyzje konczace oferte: nazwa z panelOtaWynikNazwa(), przy odmowie ":powod"
  std::vector<std::string> otaCzekalo;    // kolejne (rozne) powody czekania zgloszone przez panel (panel_ota_czeka)
  std::vector<std::string> sciezkiStatusu;   // kolejne (rozne) adresy zapytan /api/status
  // --- plik dla panelu: GET /panel-ota.bin ---
  std::string otaPlik;                    // /panel_firmware.bin na dysku centrali
  std::string otaHaslo = SECRET_OTA_HASLO;   // haslo OTA centrali (OTA_HASLO)
  int nPlik = 0;                          // zapytania o /panel-ota.bin
  std::vector<int> otaKodyPliku;          // kody HTTP kolejnych odpowiedzi
  int nPlikWyslanych = 0, nPlikPorzuconych = 0;
  double otaBajtowNaMs = 150;             // szybkosc lacza przy wysylaniu pliku (150 kB/s)
  long otaUrwijPo = -1;                   // >= 0: po tylu bajtach pliku centrala zamyka polaczenie
  long otaZamilknijPo = -1;               // >= 0: po tylu bajtach pliku centrala przestaje wysylac
  int otaKodWymuszony = 0;                // != 0: taka odpowiedz zamiast pliku (np. 500)
  size_t otaNadmiarB = 0;                 // tyle bajtow centrala dosyla po pliku, PONAD zapowiedziany rozmiar

  // --- historia dla ekranu Wykresy (GET /api/history...) - opis: odpowiedzHistorii() ---
  int wersjaHistorii = HIST_PANEL;
  std::map<std::string, std::string> panelHist;   // tryb (godz/dzien/tydz) -> tresc odpowiedzi /api/history/panel
  int panelHistKod = 200;            // 503 = centrali zabraklo pamieci na odpowiedz
  int wierszyKrotkich = 1440;        // stary CSV /api/history: liczba wierszy (probka co 60 s)
  int wierszyDlugich = 2000;         // stary CSV /api/history/long: liczba wierszy (zdarzenie co 5 min)
  int histDziuraOd = -1, histDziuraIle = 0;   // stary CSV /api/history bez wierszy od..od+ile-1 (centrala wtedy nie pracowala)
  bool histHtml = false;             // true: pod kazdym adresem /api/history... strona HTML (to nie centrala pieca)
  bool histBezDlugosci = false;      // true: odpowiedz bez naglowka Content-Length (koniec = zamkniecie polaczenia)
  bool histCrlf = false;             // true: linie zakonczone \r\n
  long histUrwijPo = -1;             // >= 0: po tylu bajtach TRESCI centrala zamyka polaczenie (naglowek zapowiedzial calosc)
  long histZamilknijPo = -1;         // >= 0: po tylu bajtach TRESCI centrala przestaje wysylac, polaczenie zostaje otwarte
  unsigned long histZwlokaMs = 0;    // tyle czasu plytki mija, zanim centrala wysle pierwszy bajt odpowiedzi
  double histBajtowNaMs = 0;         // szybkosc lacza: bajty na milisekunde czasu plytki; 0 = bez ograniczenia
  // co do centrali dotarlo i jak sie skonczylo
  int nPanelHist = 0;                // zapytania o /api/history/panel (niezaleznie od tego, czy centrala zna ten adres)
  int nHistKrotka = 0, nHistDluga = 0;
  int nHistWyslanych = 0;            // odpowiedzi historii wyslane do konca
  int nHistPorzuconych = 0;          // polaczenia historii zamkniete przez PANEL, zanim centrala skonczyla
  int histOdrzucRazy = 0;            // [v1.5.6] > 0: tyle kolejnych polaczen historii centrala zamyka bez bajtu odpowiedzi (czkawka AP)
  int nHistOdrzuconych = 0;          // ile takich zamkniec bylo
  std::string ostatniaPanelHistSciezka;
};

const int LICZBA_CENTRAL = 3;
std::mutex g_mutex;                 // chroni g_centrale i g_kolejkaCentral
Centrala g_centrale[LICZBA_CENTRAL];
std::deque<int> g_kolejkaCentral;   // do ktorej centrali nalezy kolejne przyjete polaczenie
std::atomic<int> g_wLocie{0};       // zapytania wyslane przez panel, na ktore serwer jeszcze nie zareagowal
std::atomic<bool> g_koniec{false};
int g_gniazdoSerwera = -1;
int g_portSerwera = 0;
int g_portZamkniety = 0;            // port, na ktorym nikt nie slucha (TRYB_ODMAWIA)
std::vector<int> g_zaparkowane;     // gniazda trzymane otwarte w TRYB_MILCZY (tylko watek serwera)

std::string fN(double v, int miejsc) {
  char b[32];
  if (std::isnan(v)) return "nan";   // tak Arduino String(float) wypisuje NaN
  snprintf(b, sizeof(b), "%.*f", miejsc, v);
  return b;
}
const char* tn(bool v) { return v ? "true" : "false"; }

// /api/status prawdziwej centrali: te same pola, w tej samej kolejnosci i z
// tym samym formatowaniem liczb, co wifiZbudujJsonStatus() w
// main_centrala.cpp 3.58.3 (temperatury 1 miejsce po przecinku, wilgotnosc 0,
// cisnienie 2). Razem ok. 2 kB - panel sklada to z kilku porcji recv().
// Symulator C3 (c.symulator) dokleja wlasne pola "symulator*".
std::string jsonStatus(const Centrala& c, bool zNan) {
  std::string j = "{";
  j += "\"wifi_mode\":\"AP\",\"ip\":\"192.168.4.1\",\"wifi_ssid\":\"\",\"rssi\":0,";
  if (!c.fw.empty()) j += "\"fw\":\"" + c.fw + "\",";   // [v1.4.6] jak w wifiZbudujJsonStatus() centrali 3.58.8+ (zaraz po "rssi")
  j += "\"t_zewn\":" + fN(c.tZewn, 1) + ",\"t_bojler\":" + fN(c.tBojler, 1) + ",\"t_ogrz\":" + fN(c.tOgrz, 1) + ",";
  j += "\"t_ogrz_sr\":" + fN(c.tOgrzSr, 1) + ",\"t_panel\":" + fN(c.tPanel, 1) + ",\"t_pokoj\":" + fN(c.tPokoj, 1) + ",";
  j += "\"t_trociny\":" + fN(c.tTrociny, 1) + ",\"t_powrot\":" + fN(c.tPowrot, 1) + ",";
  j += "\"wilgotnosc\":" + fN(c.wilgotnosc, 0) + ",\"hist_fs\":1,";
  j += "\"cisnienie\":" + (zNan ? std::string("nan") : fN(c.cisnienie, 2)) + ",";
  j += "\"dym\":" + std::to_string(c.dym) + ",\"dym_swiezy\":" + tn(c.dymWlaczony) + ",\"dym_wlaczony\":" + tn(c.dymWlaczony) + ",\"dym_alarm\":" + tn(c.dymAlarm) + ",";
  j += "\"alarm_dym_wyciszony\":false,\"alarm_dym_wyciszenie_ms\":0,\"alarm_ogrz_wyciszony\":false,\"alarm_ogrz_wyciszenie_ms\":0,";
  j += "\"alarm_sound_dym\":\"syrena\",\"alarm_sound_ogrz\":\"pulsujacy\",\"alarm_sound_both\":\"syrena\",";
  // [v1.4.3 B4] "tryb_serwa" i "wybor" jak w centrali: biezace wartosci (te
  // same, ktore oddaje /api/ustawienia-get - po /api/ustawienia-set zmienione).
  const long trybSerwaTeraz = c.ustawieniaZapisane.count("trybSerwa") ? c.ustawieniaZapisane.at("trybSerwa") : 1;
  const long wyborTeraz     = c.ustawieniaZapisane.count("wybor")     ? c.ustawieniaZapisane.at("wybor")     : 1;
  j += "\"klapa\":" + std::to_string(c.klapa) + ",\"syberka\":" + std::to_string(c.syberka) + ",\"tryb_serwa\":" + std::to_string(trybSerwaTeraz) + ",";
  j += std::string("\"pompa\":") + tn(c.pompa) + ",\"pompa_ms_od_zmiany\":1049000,\"pompa_override_min\":0,";
  j += "\"wybor\":" + std::to_string(wyborTeraz) + ",\"mieszadlo\":false,\"rozpalanie\":false,\"rozpalanie_potwierdzone\":false,\"rozpalanie_pozostalo_s\":0,";
  j += std::string("\"alarm_ogrzewanie\":") + tn(c.alarmOgrzewanie) + ",\"alarm_panel\":" + tn(c.alarmPanel) + ",";
  j += "\"rozpalanie_serwa_dostepne\":true,\"rozpalanie_serwa_aktywne\":false,\"rozpalanie_serwa_blokada_dymu\":false,";
  j += "\"rozpalanie_serwa_temp_ok\":true,\"rozpalanie_serwa_alarm_bezpieczenstwa\":false,";
  j += "\"miesiac\":" + std::to_string(c.rtcOk ? c.miesiac : 0) + ",\"godzina\":" + std::to_string(c.rtcOk ? c.godzina : 0);
  j += ",\"minuta\":" + std::to_string(c.rtcOk ? c.minuta : 0) + ",\"dzien\":" + std::to_string(c.rtcOk ? c.dzien : 0);
  j += ",\"rok\":" + std::to_string(c.rtcOk ? c.rok : 0) + ",\"rtc_ok\":" + tn(c.rtcOk) + ",\"internet\":false,";
  if (c.otaNowa) {
    // Centrala 3.58.6: te same cztery pola i ta sama regula (alarm ukrywa oferte) co panelOtaKlejJson().
    const bool flaga = panelOtaFlagaDlaPanelu(c.ota, c.alarmOgrzewanie || c.alarmPanel || c.dymAlarm);
    j += std::string("\"panel_ota_dostepna\":") + tn(flaga) + ",\"panel_ota_wersja\":\"" + (flaga ? c.ota.tag : "") + "\",";
    j += std::string("\"panel_ota_obraz\":\"") + (flaga ? c.ota.obraz : "") + "\",\"panel_ota_nr\":" + std::to_string(flaga ? c.ota.nr : 0U);
  } else {
    j += std::string("\"panel_ota_dostepna\":") + tn(c.panelOtaDostepna) + ",\"panel_ota_wersja\":\"" + c.panelOtaWersja + "\"";
  }
  static const char* const NAZWY_SYM[] = {"dym", "ogrz", "bojler", "panel", "pokoj", "zewn", "ogrz_powrot", "ogrz_trociny", "cisnienie", "wilgotnosc"};
  for (int i = 0; i < 10; i++) {
    const bool aktywna = (c.symulacja & (1u << i)) != 0;
    j += std::string(",\"symulacja_") + NAZWY_SYM[i] + "\":" + tn(aktywna);
    j += std::string(",\"symulacja_") + NAZWY_SYM[i] + "_min\":" + (aktywna ? "60" : "0");
  }
  j += ",\"serwo_override_min\":0,\"mieszadlo_override_min\":0,\"deszcz_stan\":" + std::to_string(c.deszczStan) + ",\"deszcz_min\":" + std::to_string(c.deszczMinuty);
  if (c.pogodaPola) {   // [v1.5.14] jak centrala 3.58.16 (zaraz po deszcz_min)
    char wp[16]; snprintf(wp, sizeof(wp), "%.1f", c.wiatrPorywy);
    j += ",\"pogoda_kod\":" + std::to_string(c.pogodaKod) + ",\"pogoda_kod_opad\":" + std::to_string(c.pogodaKodOpad) + ",\"pogoda_dzien\":" + std::to_string(c.pogodaDzien) + ",\"wiatr_porywy\":" + wp;
    // [v1.5.17] jak centrala 3.58.17: liczba z 1 miejscem albo null.
    if (c.pogodaTemp > -90.0) { char pt[16]; snprintf(pt, sizeof(pt), "%.1f", c.pogodaTemp); j += std::string(",\"pogoda_temp\":") + pt; }
    else j += ",\"pogoda_temp\":null";
  }
  if (c.symulator) {
    j += ",\"symulator\":true,\"symulator_panel_fw\":\"?\",\"symulator_stacje\":1,";
    j += "\"symulator_heap\":200000,\"symulator_uptime_s\":1234";
  }
  j += "}";
  return j;
}

// /api/ustawienia-get: te same pola co handler w main_centrala.cpp 3.58.3.
std::string jsonUstawienia(const Centrala* c = nullptr) {
  std::string j = "{\"wybor\":1,\"trybSerwa\":1,\"czasOn\":5,\"czasOff\":10,\"tempOn\":45,\"tempOff\":40,"
                  "\"antystopWlaczony\":true,\"antystopDni\":7,\"mieszadloWlaczony\":false,\"mieszadloCzasOn\":10,"
                  "\"mieszadloCzasOff\":60,\"rozpalanie\":false,\"rozpalanie_potwierdzone\":false,\"rozpalanie_pozostalo_s\":0,"
                  "\"tempZadServo\":60,\"histerServo\":3,\"skokKlapy\":5,"
                  "\"skokSyberka\":5,\"odchylTemp\":2,\"mnoznik\":3,\"progAlarmTemp\":90,\"progAlarmDym\":500,"
                  "\"dymCzasOn\":30,\"dymCzasOff\":300,\"dymCzasStabilizacji\":20,\"dymProgTemp\":35,\"dymTrybPracy\":0}";
  // [v1.4.2 C4] Wartosci zapisane przez /api/ustawienia-set zastepuja domyslne
  // (jak w centrali: GET oddaje to, co ostatnio ustawiono).
  if (c != nullptr) {
    for (const auto& para : c->ustawieniaZapisane) {
      const std::string klucz = "\"" + para.first + "\":";
      const size_t p = j.find(klucz);
      if (p == std::string::npos) continue;
      const size_t od = p + klucz.size();
      size_t doP = od;
      while (doP < j.size() && j[doP] != ',' && j[doP] != '}') doP++;
      const bool logiczne = (j.compare(od, 4, "true") == 0 || j.compare(od, 5, "false") == 0);
      j.replace(od, doP - od, logiczne ? (para.second != 0 ? "true" : "false") : std::to_string(para.second));
    }
  }
  return j;
}

void zapiszWszystko(int fd, const std::string& s) {
  size_t poszlo = 0;
  while (poszlo < s.size()) {
    ssize_t n = write(fd, s.data() + poszlo, s.size() - poszlo);
    if (n <= 0) return;
    poszlo += (size_t)n;
  }
}

// ---------------------------------------------------------------------------
// Historia dla ekranu Wykresy
// ---------------------------------------------------------------------------
// Koniec danych we wszystkich odpowiedziach historii: 2026-11-13 12:00:00 UTC
// = 13:00 czasu polskiego. Ta sama chwila co T0 w testach centrali
// (firmware-patch/archiwum/v3.58.5-panel-wykresy-po-restarcie/tests/test_panel_hist.cpp).
const uint32_t HIST_KONIEC_UNIX = 1794571200U;

// Odpowiedzi centrali na GET /api/history/panel to PLIKI zapisane kodem
// centrali 3.58.5 (katalog wzorce_centrali/, opis w CZYTAJ.txt obok nich);
// 9 z 11 jest bajt w bajt takich samych, jakie wypisuje centrala 3.58.4.
std::string wzorzec(const char* nazwa) {
  const char* katalog = getenv("LCD_WZORCE_CENTRALI");
  const std::string sciezka = std::string(katalog != nullptr ? katalog : "wzorce_centrali") + "/" + nazwa;
  FILE* f = fopen(sciezka.c_str(), "rb");
  if (f == nullptr) {
    fprintf(stderr, "brak pliku wzorca %s (zmienna LCD_WZORCE_CENTRALI ustawia katalog; robi to uruchom_testy.sh)\n", sciezka.c_str());
    exit(2);
  }
  std::string s;
  char b[4096];
  size_t n;
  while ((n = fread(b, 1, sizeof(b), f)) > 0) s.append(b, n);
  fclose(f);
  return s;
}

// Czas polski zimowy z czasu Unix - bez zaleznosci od strefy tego komputera.
struct tm czasPolski(uint32_t czasUnix) {
  const time_t t = (time_t)czasUnix + 3600;
  struct tm tm;
  gmtime_r(&t, &tm);
  return tm;
}

// ZEWN w wierszu `i` z `n`: rowno od -5,0 do 9,4 (to samo co we wzorcu dzien.txt).
double zewnWiersza(int i, int n) { return (n > 1) ? -5.0 + 14.4 * i / (n - 1) : -5.0; }

// Stary CSV centrali <= 3.58.3, GET /api/history - format historiaLiniaCsv()
// z main_centrala.cpp: etykieta, 7 temperatur, pompa, cisnienie, wilgotnosc,
// klapa, syberek, czas Unix. Probka co 60 s.
std::string csvKrotki(int wierszy, int dziuraOd, int dziuraIle) {
  std::string s;
  s.reserve((size_t)wierszy * 72);
  for (int i = 0; i < wierszy; i++) {
    if (dziuraOd >= 0 && i >= dziuraOd && i < dziuraOd + dziuraIle) continue;   // centrala wtedy nie pracowala
    const uint32_t czas = HIST_KONIEC_UNIX - (uint32_t)(wierszy - 1 - i) * 60U;
    const struct tm tm = czasPolski(czas);
    char b[200];
    snprintf(b, sizeof(b), "%02d:%02d,%.1f,45.0,%s,55.0,30.0,12.0,21.5,%d,1013.2,45,40,60,%lu\n", tm.tm_hour, tm.tm_min, zewnWiersza(i, wierszy),
             i < wierszy / 2 ? "60.0" : "40.0", i % 2, (unsigned long)czas);
    s += b;
  }
  return s;
}

// Stary CSV centrali <= 3.58.3, GET /api/history/long - format
// historiaDlugaLiniaCsv(): etykieta, 11 x (srednia, min, max), czas Unix,
// pompa. Zdarzenie co 5 minut.
std::string csvDlugi(int wierszy) {
  std::string s;
  s.reserve((size_t)wierszy * 230);
  for (int i = 0; i < wierszy; i++) {
    const uint32_t czas = HIST_KONIEC_UNIX - (uint32_t)(wierszy - 1 - i) * 300U;
    const struct tm tm = czasPolski(czas);
    const double z = zewnWiersza(i, wierszy);
    char b[400];
    snprintf(b, sizeof(b),
             "%02d.%02d %02d:%02d,%.1f,%.1f,%.1f,45.0,44.5,45.5,60.0,59.0,61.0,55.0,54.0,56.0,30.0,29.0,31.0,12.0,11.5,12.5,21.5,21.0,22.0,"
             "1013.2,1013.0,1013.4,45,44,46,40,40,40,60,60,60,%lu,%d\n",
             tm.tm_mday, tm.tm_mon + 1, tm.tm_hour, tm.tm_min, z, z - 0.5, z + 0.5, (unsigned long)czas, i % 2);
    s += b;
  }
  return s;
}

// Odpowiedz historii wysylana po kawalku, w rytmie zegara plytki (hakCzasu()).
// Prawdziwa centrala wysyla 20 kB..1,4 MB przez WiFi w czasie, w ktorym petla
// panelu obraca sie wiele razy; tutaj tempo (i ewentualne urwanie albo
// zamilkniecie w polowie) ustawia scenariusz. Wysylanie idzie z watku
// firmware'u, w hakCzasu() - dzieki temu kazdy przebieg jest taki sam.
struct Strumien {
  int fd = -1;
  int centrala = 0;
  std::string dane;                // naglowki HTTP + tresc
  size_t poszlo = 0;
  size_t granica = (size_t)-1;     // tyle bajtow `dane` wolno wyslac (urwanie / zamilkniecie)
  bool zamknijNaGranicy = false;   // true: po granicy zamknij polaczenie; false: milcz, polaczenie otwarte
  unsigned long zwlokaMs = 0;
  double bajtowNaMs = 0;
  double kredyt = 0;
  bool plikOta = false;            // to odpowiedz na GET /panel-ota.bin (liczniki nPlik...), nie historia
  bool polecenie = false;          // [v1.4.2] opozniona odpowiedz na POST (bez licznikow historii/pliku)
  bool otaTransfer = false;        // centrala 3.58.6 liczy to polaczenie jako trwajace wysylanie pliku...
  uint32_t otaNr = 0;              // ...oferty o tym numerze
};
std::vector<Strumien> g_strumienie;   // chronione g_mutex

std::string parametrAdresu(const std::string& sciezka, const char* nazwa) {
  const std::string klucz = std::string(nazwa) + "=";
  size_t p = sciezka.find('?');
  while (p != std::string::npos) {
    p++;
    if (sciezka.compare(p, klucz.size(), klucz) == 0) {
      const size_t od = p + klucz.size();
      return sciezka.substr(od, sciezka.find('&', od) - od);
    }
    p = sciezka.find('&', p);
  }
  return "";
}

// Strona, ktora nie jest odpowiedzia centrali pieca (np. portal logowania
// obcej sieci). Ma jedna linie z kilkunastoma przecinkami - tyle, ile trzeba,
// zeby kod czytajacy CSV znalazl w niej "kolumny".
std::string stronaHtml() {
  return "<!DOCTYPE html>\n<html><head><title>Logowanie do sieci</title>\n"
         "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, maximum-scale=1\">\n</head>\n<body>\n<p>" +
         std::string(700, 'x') + "</p>\n<p>Podaj haslo, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15</p>\n</body></html>\n";
}

// Co centrala odpowiada na GET /api/history... (wywolywane pod g_mutex).
//   3.58.4:    /api/history/panel -> gotowe punkty; /api/history i /long -> stare CSV (strona WWW ich uzywa)
//   <= 3.58.3: /api/history/panel -> 302 na "/" (onNotFound -> request->redirect("/"))
//   prastara:  /api/history/cokolwiek -> krotki CSV (dopasowanie po przedrostku)
// Naglowki jak ESPAsyncWebServer dla zapytania HTTP/1.0.
void odpowiedzHistorii(Centrala& c, int idx, const std::string& sciezka, Strumien& st) {
  const std::string adres = sciezka.substr(0, sciezka.find('?'));
  int kod = 200;
  std::string cialo;
  const char* typ = "text/plain";
  if (c.histHtml) {
    if (adres == "/api/history/panel") c.nPanelHist++;
    else if (adres == "/api/history/long") c.nHistDluga++;
    else c.nHistKrotka++;
    typ = "text/html";
    cialo = stronaHtml();
  } else if (adres == "/api/history") {
    c.nHistKrotka++;
    cialo = csvKrotki(c.wierszyKrotkich, c.histDziuraOd, c.histDziuraIle);
  } else if (adres == "/api/history/long") {
    c.nHistDluga++;
    cialo = csvDlugi(c.wierszyDlugich);
  } else if (adres == "/api/history/panel") {
    c.nPanelHist++;
    c.ostatniaPanelHistSciezka = sciezka;
    if (c.wersjaHistorii == HIST_PANEL) {
      const std::string tryb = parametrAdresu(sciezka, "tryb");
      kod = c.panelHistKod;
      if (kod == 503) cialo = "brak pamieci\n";
      else if (c.panelHist.count(tryb) != 0) cialo = c.panelHist[tryb];
      else { kod = 400; cialo = "tryb=godz|dzien|tydz\n"; }
    } else if (c.wersjaHistorii == HIST_PRZEDROSTEK) {
      cialo = csvKrotki(c.wierszyKrotkich, c.histDziuraOd, c.histDziuraIle);
    } else {
      kod = 302;
    }
  } else {
    c.nInne++;
    kod = 302;
  }
  if (c.histCrlf) {
    std::string z;
    z.reserve(cialo.size() + cialo.size() / 50);
    for (char znak : cialo) { if (znak == '\n') z += '\r'; z += znak; }
    cialo.swap(z);
  }

  char naglowki[320];
  if (kod == 302) {
    cialo.clear();
    snprintf(naglowki, sizeof(naglowki), "HTTP/1.0 302 Found\r\nContent-Length: 0\r\nLocation: /\r\nConnection: close\r\n\r\n");
  } else if (c.histBezDlugosci) {
    snprintf(naglowki, sizeof(naglowki), "HTTP/1.0 %d %s\r\nContent-Type: %s\r\nConnection: close\r\n\r\n", kod,
             kod == 200 ? "OK" : (kod == 400 ? "Bad Request" : "Service Unavailable"), typ);
  } else {
    snprintf(naglowki, sizeof(naglowki), "HTTP/1.0 %d %s\r\nContent-Length: %zu\r\nContent-Type: %s\r\nConnection: close\r\n\r\n", kod,
             kod == 200 ? "OK" : (kod == 400 ? "Bad Request" : "Service Unavailable"), cialo.size(), typ);
  }
  const size_t dlNaglowkow = strlen(naglowki);
  st.centrala = idx;
  st.dane = std::string(naglowki) + cialo;
  st.zwlokaMs = c.histZwlokaMs;
  st.bajtowNaMs = c.histBajtowNaMs;
  if (kod == 200 && c.histUrwijPo >= 0 && (size_t)c.histUrwijPo < cialo.size()) {
    st.granica = dlNaglowkow + (size_t)c.histUrwijPo;
    st.zamknijNaGranicy = true;
  } else if (kod == 200 && c.histZamilknijPo >= 0 && (size_t)c.histZamilknijPo < cialo.size()) {
    st.granica = dlNaglowkow + (size_t)c.histZamilknijPo;
    st.zamknijNaGranicy = false;
  }
}

// Wysyla kolejne kawalki odpowiedzi historii; `ms` = ile czasu plytki wlasnie
// uplynelo. Wolane z hakCzasu(), czyli z watku firmware'u w trakcie jego
// delay() - ale to praca "centrali", wiec poza pomiarem pamieci firmware'u.
void pompujStrumienie(unsigned long ms) {
  std::lock_guard<std::mutex> blokada(g_mutex);
  for (size_t i = 0; i < g_strumienie.size();) {
    Strumien& s = g_strumienie[i];
    Centrala& c = g_centrale[s.centrala];
    bool koniec = false;
    // Panel zamknal polaczenie (wyjscie z ekranu, porzucone pobieranie)?
    char bajt;
    const ssize_t r = recv(s.fd, &bajt, 1, MSG_PEEK | MSG_DONTWAIT);
    if (r == 0 || (r < 0 && errno != EAGAIN && errno != EWOULDBLOCK)) {
      (s.plikOta ? c.nPlikPorzuconych : c.nHistPorzuconych)++;
      koniec = true;
    }
    if (!koniec && s.zwlokaMs > 0) s.zwlokaMs = (ms >= s.zwlokaMs) ? 0 : s.zwlokaMs - ms;
    if (!koniec && s.zwlokaMs == 0) {
      const size_t cel = s.granica < s.dane.size() ? s.granica : s.dane.size();
      size_t wolno = cel - s.poszlo;
      if (s.bajtowNaMs > 0) {
        s.kredyt += s.bajtowNaMs * (double)ms;
        if (s.kredyt > 65536.0) s.kredyt = 65536.0;   // lacze nie "nadrabia" przestojow jednym rzutem
        if ((double)wolno > s.kredyt) wolno = (size_t)s.kredyt;
      }
      while (wolno > 0) {
        const ssize_t n = write(s.fd, s.dane.data() + s.poszlo, wolno);
        if (n > 0) {
          s.poszlo += (size_t)n;
          wolno -= (size_t)n;
          if (s.bajtowNaMs > 0) s.kredyt -= (double)n;
        } else if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
          break;   // bufor gniazda pelny: panel czyta wolniej, niz centrala wysyla
        } else {
          (s.plikOta ? c.nPlikPorzuconych : c.nHistPorzuconych)++;
          koniec = true;
          break;
        }
      }
      if (!koniec && s.poszlo >= s.dane.size()) {
        if (!s.polecenie) (s.plikOta ? c.nPlikWyslanych : c.nHistWyslanych)++;
        koniec = true;
      } else if (!koniec && s.poszlo >= s.granica && s.zamknijNaGranicy) {
        koniec = true;   // urwana: zamkniecie przed koncem zapowiedzianej tresci
      }
    }
    if (koniec) {
      // Centrala 3.58.6: koniec polaczenia, ktorym szedl plik (request->onDisconnect()).
      if (s.otaTransfer) panelOtaKoniecPobierania(c.ota, s.otaNr);
      close(s.fd);
      g_strumienie.erase(g_strumienie.begin() + (long)i);
    } else {
      i++;
    }
  }
}

// Tekst z adresu zapytania: %XX -> znak (panel v1.4.0 koduje tak haslo OTA).
std::string urlDekoduj(const std::string& s) {
  std::string w;
  for (size_t i = 0; i < s.size(); i++) {
    if (s[i] == '%' && i + 2 < s.size() + 0 && isxdigit((unsigned char)s[i + 1]) && isxdigit((unsigned char)s[i + 2])) {
      w += (char)strtol(s.substr(i + 1, 2).c_str(), nullptr, 16);
      i += 2;
    } else {
      w += s[i];
    }
  }
  return w;
}

// Centrala 3.58.6: panel zapytal o status. Te same kroki co
// panelOtaKlejZgloszenie() w main_centrala.cpp (wywolywane pod g_mutex).
void centralaOtaZgloszenie(Centrala& c, const std::string& sciezka) {
  const std::string wersja = parametrAdresu(sciezka, "panel_fw");
  const std::string vObraz = parametrAdresu(sciezka, "panel_obraz");
  const std::string vProba = parametrAdresu(sciezka, "panel_obraz_proba");
  const std::string vOdmowa = parametrAdresu(sciezka, "panel_ota_odmowa");
  const std::string vCzeka = parametrAdresu(sciezka, "panel_ota_czeka");
  char obraz[17] = "", proba[17] = "", powod[16] = "", czeka[16] = "";
  uint32_t odmowaNr = 0;
  bool jestOdmowa = false;
  if (panelOtaObrazPoprawny(vObraz.c_str())) memcpy(obraz, vObraz.c_str(), sizeof(obraz));
  if (panelOtaObrazPoprawny(vProba.c_str())) memcpy(proba, vProba.c_str(), sizeof(proba));
  if (!vOdmowa.empty()) jestOdmowa = panelOtaCzytajOdmowe(vOdmowa.c_str(), &odmowaNr, powod, sizeof(powod));
  panelOtaCzytajSlowo(vCzeka.c_str(), czeka, sizeof(czeka));
  const PanelOtaZgloszenie z = {wersja.c_str(), obraz, proba, jestOdmowa, odmowaNr, czeka};
  panelOtaPanelZglosil(c.otaPanel, z, (uint32_t)g_atrapa.terazMs);
  const PanelOtaWynik w = panelOtaPoZgloszeniu(c.ota, z);
  if (w != PANEL_OTA_BEZ_ZMIAN) c.otaWyniki.push_back(std::string(panelOtaWynikNazwa(w)) + (w == PANEL_OTA_ODMOWA_PANELU ? std::string(":") + powod : std::string()));
  if (czeka[0] != '\0' && (c.otaCzekalo.empty() || c.otaCzekalo.back() != czeka)) c.otaCzekalo.push_back(czeka);
}

// Odpowiedz na GET /panel-ota.bin?token=... (wywolywane pod g_mutex).
//   centrala 3.58.6:   decyduje panelOtaStartPobierania() - 200 / 404 / 503 / 409,
//   centrala do 3.58.5: plik dostaje kazdy, kto zna haslo (404, gdy pliku nie ma).
void odpowiedzPlikuOta(Centrala& c, int idx, const std::string& sciezka, Strumien& st) {
  c.nPlik++;
  int kod = 200;
  std::string cialo;
  if (urlDekoduj(parametrAdresu(sciezka, "token")) != c.otaHaslo) {
    kod = 401;
    cialo = "Bledne haslo OTA";
  } else if (c.otaKodWymuszony != 0) {
    kod = c.otaKodWymuszony;
    cialo = "blad";
  } else if (c.otaNowa) {
    PanelOtaWynik w = PANEL_OTA_BEZ_ZMIAN;
    kod = panelOtaStartPobierania(c.ota, (uint32_t)g_atrapa.terazMs, c.alarmOgrzewanie || c.alarmPanel || c.dymAlarm, &w);
    if (w != PANEL_OTA_BEZ_ZMIAN) c.otaWyniki.push_back(panelOtaWynikNazwa(w));
    if (kod == 200) {
      st.otaTransfer = true;
      st.otaNr = c.ota.nr;
    } else {
      cialo = kod == 404 ? "Brak oferty aktualizacji panelu" : (kod == 503 ? "Alarm - aktualizacja panelu wstrzymana" : "Za duzo pobran - oferta wycofana");
    }
  } else if (c.otaPlik.empty()) {
    kod = 404;
    cialo = "Brak pobranego firmware panelu";
  }
  if (kod == 200) cialo = c.otaPlik;
  c.otaKodyPliku.push_back(kod);
  char naglowki[256];
  snprintf(naglowki, sizeof(naglowki), "HTTP/1.0 %d %s\r\nContent-Length: %zu\r\nContent-Type: %s\r\nConnection: close\r\n\r\n", kod,
           kod == 200 ? "OK" : "Blad", cialo.size(), kod == 200 ? "application/octet-stream" : "text/plain");
  const size_t dlNaglowkow = strlen(naglowki);
  st.centrala = idx;
  st.plikOta = true;
  st.dane = std::string(naglowki) + cialo;
  if (kod == 200) st.dane += std::string(c.otaNadmiarB, 'Z');   // Content-Length nadal mowi o samym pliku
  st.bajtowNaMs = c.otaBajtowNaMs;
  if (kod == 200 && c.otaUrwijPo >= 0 && (size_t)c.otaUrwijPo < cialo.size()) {
    st.granica = dlNaglowkow + (size_t)c.otaUrwijPo;
    st.zamknijNaGranicy = true;
  } else if (kod == 200 && c.otaZamilknijPo >= 0 && (size_t)c.otaZamilknijPo < cialo.size()) {
    st.granica = dlNaglowkow + (size_t)c.otaZamilknijPo;
    st.zamknijNaGranicy = false;
  }
}

void obsluzPolaczenie(int k, int idx) {
  // Zapytanie: naglowki do pustej linii (+ ewentualne cialo POST, ktore
  // panel wysyla w tym samym send() co naglowki).
  std::string zad;
  char buf[2048];
  while (zad.find("\r\n\r\n") == std::string::npos) {
    ssize_t n = read(k, buf, sizeof(buf));
    if (n <= 0) break;   // panel zamknal / limit czasu odczytu
    zad.append(buf, (size_t)n);
  }
  if (zad.empty()) { close(k); return; }   // nic nie przyszlo - to polaczenie nie bylo liczone w g_wLocie

  const bool post = zad.rfind("POST ", 0) == 0;
  const size_t a = zad.find(' ');
  const size_t b = (a == std::string::npos) ? a : zad.find(' ', a + 1);
  const std::string sciezka = (b == std::string::npos) ? "" : zad.substr(a + 1, b - a - 1);

  if (!post && sciezka.rfind("/panel-ota.bin", 0) == 0) {
    // Plik dla panelu: ponad megabajt, wysylany po kawalku - jak historia.
    const int flagi = fcntl(k, F_GETFL, 0);
    fcntl(k, F_SETFL, flagi | O_NONBLOCK);
    {
      std::lock_guard<std::mutex> blokada(g_mutex);
      Strumien st;
      st.fd = k;
      odpowiedzPlikuOta(g_centrale[idx], idx, sciezka, st);
      g_strumienie.push_back(std::move(st));
    }
    g_wLocie--;
    return;
  }
  if (!post && sciezka.rfind("/api/history", 0) == 0) {
    {
      std::lock_guard<std::mutex> blokada(g_mutex);
      Centrala& c = g_centrale[idx];
      if (c.histOdrzucRazy > 0) {   // [v1.5.6] centrala "nie przyjela polaczenia"
        c.histOdrzucRazy--;
        c.nHistOdrzuconych++;
        close(k);
        g_wLocie--;
        return;
      }
    }
    // Historia: odpowiedz bywa duza i idzie po kawalku - patrz Strumien.
    const int flagi = fcntl(k, F_GETFL, 0);
    fcntl(k, F_SETFL, flagi | O_NONBLOCK);
    {
      std::lock_guard<std::mutex> blokada(g_mutex);
      Strumien st;
      st.fd = k;
      odpowiedzHistorii(g_centrale[idx], idx, sciezka, st);
      g_strumienie.push_back(std::move(st));
    }
    g_wLocie--;
    return;
  }

  int tryb = TRYB_OK;
  int kod = 200;
  std::string cialo;
  {
    std::lock_guard<std::mutex> blokada(g_mutex);
    Centrala& c = g_centrale[idx];
    if (post) {
      c.nPost++;
      tryb = c.trybPost;
      cialo = "{\"ok\":true}";
      // [v1.4.2 C4] Tresc POST-a (za pusta linia) - zapamietaj i, dla
      // /api/ustawienia-set, zapisz pole jak centrala.
      const size_t pocz = zad.find("\r\n\r\n");
      const std::string tresc = (pocz == std::string::npos) ? "" : zad.substr(pocz + 4);
      c.posty.push_back(tresc);
      if (!c.postBlad.empty()) {
        kod = 400;
        cialo = "{\"ok\":false,\"error\":\"" + c.postBlad + "\"}";
      } else if (sciezka.rfind("/api/ustawienia-set", 0) == 0) {
        const std::string pole = parametrAdresu("?" + tresc, "pole");
        const std::string wartosc = parametrAdresu("?" + tresc, "wartosc");
        if (!pole.empty() && !wartosc.empty()) c.ustawieniaZapisane[pole] = std::strtol(wartosc.c_str(), nullptr, 10);
      }
      if (tryb == TRYB_OK && c.postOpoznienieMs > 0) {
        // Odpowiedz dopiero po postOpoznienieMs czasu plytki - przez Strumien,
        // jak historia (patrz pompujStrumienie()).
        char naglowkiOp[256];
        snprintf(naglowkiOp, sizeof(naglowkiOp),
                 "HTTP/1.0 %d %s\r\nCache-Control: no-store, max-age=0\r\nConnection: close\r\nContent-Length: %zu\r\nContent-Type: application/json\r\n\r\n",
                 kod, kod == 200 ? "OK" : "Bad Request", cialo.size());
        const int flagi = fcntl(k, F_GETFL, 0);
        fcntl(k, F_SETFL, flagi | O_NONBLOCK);
        Strumien st;
        st.fd = k;
        st.centrala = idx;
        st.dane = std::string(naglowkiOp) + cialo;
        st.zwlokaMs = c.postOpoznienieMs;
        st.polecenie = true;
        g_strumienie.push_back(std::move(st));
        g_wLocie--;
        return;
      }
    } else if (sciezka.rfind("/api/status", 0) == 0) {
      c.nStatus++;
      c.ostatniStatusSciezka = sciezka;
      if (c.sciezkiStatusu.empty() || c.sciezkiStatusu.back() != sciezka) c.sciezkiStatusu.push_back(sciezka);
      {
        static const char KLUCZ[] = "reset_powod=";
        const size_t p = sciezka.find(KLUCZ);
        if (p != std::string::npos) {
          const size_t od = p + sizeof(KLUCZ) - 1;
          const std::string powod = sciezka.substr(od, sciezka.find('&', od) - od);
          if (powod != c.ostatniPowodRestartu) {
            if (powod != "deepsleep" && powod != "sw") c.resetDiag.push_back(powod);
            c.ostatniPowodRestartu = powod;
          }
        }
      }
      {
        static const char KLUCZ_FW[] = "panel_fw=";
        const size_t p = sciezka.find(KLUCZ_FW);
        if (p != std::string::npos) {
          const size_t od = p + sizeof(KLUCZ_FW) - 1;
          const std::string zgloszona = sciezka.substr(od, sciezka.find('&', od) - od);
          c.panelWersjaZgloszona = zgloszona;
          if (c.otaNowa) {
            centralaOtaZgloszenie(c, sciezka);   // centrala 3.58.6: prawdziwy kod decyzji
          } else if (c.panelOtaDostepna && zgloszona == c.panelOtaWersja) {   // centrala do 3.58.5: rownosc tekstow
            c.panelOtaDostepna = false;
            c.panelOtaPotwierdzen++;
          }
        }
      }
      tryb = c.trybStatus;
      cialo = jsonStatus(c, tryb == TRYB_NAN);
      if (tryb == TRYB_ZA_DLUGA) {
        // Poprawny JSON, tylko o wiele dluzszy niz prawdziwy /api/status (ok. 2 kB):
        // zanim panel v1.4.1 dostal limit, taka odpowiedz rosla w String az do
        // wyczerpania pamieci (audyt 2026-11-18, A4).
        cialo.insert(1, "\"wypelnienie\":\"" + std::string(20000, 'x') + "\",");
      }
      if (tryb == TRYB_OK && cialo.find("\"panel_ota_dostepna\":true") != std::string::npos) c.nStatusZFlagaOta++;
    } else if (sciezka.rfind("/api/ustawienia-get", 0) == 0) {
      c.nUstawienia++;
      tryb = c.trybUstawienia;
      cialo = jsonUstawienia(&c);
    } else {
      c.nInne++;
      kod = 404;
      cialo = "Not found";
    }
  }

  if (tryb == TRYB_MILCZY) {
    g_zaparkowane.push_back(k);   // trzymaj otwarte, nie odpowiadaj
    if (g_zaparkowane.size() > 64) { close(g_zaparkowane.front()); g_zaparkowane.erase(g_zaparkowane.begin()); }
    g_wLocie--;
    return;
  }
  if (tryb == TRYB_PUSTA) {
    close(k);
    g_wLocie--;
    return;
  }
  if (tryb == TRYB_HTTP500) {
    kod = 500;
    cialo = "Internal Server Error";
  }
  // Naglowki jak ESPAsyncWebServer centrali w odpowiedzi na zapytanie HTTP/1.0
  // panelu (wersja z zapytania wraca w linii statusu).
  char naglowki[256];
  snprintf(naglowki, sizeof(naglowki),
           "HTTP/1.0 %d %s\r\nCache-Control: no-store, max-age=0\r\nConnection: close\r\nContent-Length: %zu\r\nContent-Type: %s\r\n\r\n",
           kod, kod == 200 ? "OK" : (kod == 404 ? "Not Found" : (kod == 400 ? "Bad Request" : "Internal Server Error")),
           cialo.size(), (kod == 200 || kod == 400) ? "application/json" : "text/plain");
  if (tryb == TRYB_UCIETA) cialo.resize(cialo.size() / 2);
  zapiszWszystko(k, std::string(naglowki) + cialo);
  close(k);
  g_wLocie--;
}

// Zapytanie wyslane "martwym" polaczeniem WiFi (patrz AtrapaAp::wcielenie):
// centrala go nie dostaje, panel nie dostaje odpowiedzi. Na plytce taka proba
// konczy sie juz na etapie laczenia ("timeout laczenia"); tutaj polaczenie
// TCP powstaje, a brakuje dopiero odpowiedzi ("timeout calkowity") - dla
// panelu jedno i drugie znaczy to samo: centrala milczy.
void obsluzMartwe(int k) {
  char buf[2048];
  const ssize_t n = read(k, buf, sizeof(buf));
  g_zaparkowane.push_back(k);
  if (g_zaparkowane.size() > 64) { close(g_zaparkowane.front()); g_zaparkowane.erase(g_zaparkowane.begin()); }
  if (n > 0) g_wLocie--;
}

void watekSerwera() {
  if (pomiar_wstrzymaj != nullptr) pomiar_wstrzymaj(1 << 20);   // ten watek to "centrala", nie firmware panelu
  while (!g_koniec.load()) {
    int k = accept(g_gniazdoSerwera, nullptr, nullptr);
    if (k < 0) continue;   // limit czasu accept() - sprawdz g_koniec
    int idx = 0;
    {
      std::lock_guard<std::mutex> blokada(g_mutex);
      if (!g_kolejkaCentral.empty()) { idx = g_kolejkaCentral.front(); g_kolejkaCentral.pop_front(); }
    }
    struct timeval limit = {2, 0};
    setsockopt(k, SOL_SOCKET, SO_RCVTIMEO, &limit, sizeof(limit));
    if (idx < 0) obsluzMartwe(k);
    else obsluzPolaczenie(k, idx);
  }
}

int otworzNasluch(int* port) {
  int s = socket(AF_INET, SOCK_STREAM, 0);
  struct sockaddr_in adres;
  memset(&adres, 0, sizeof(adres));
  adres.sin_family = AF_INET;
  adres.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
  adres.sin_port = 0;   // system wybiera wolny port
  if (bind(s, (struct sockaddr*)&adres, sizeof(adres)) != 0) { perror("bind"); exit(2); }
  socklen_t len = sizeof(adres);
  getsockname(s, (struct sockaddr*)&adres, &len);
  *port = ntohs(adres.sin_port);
  return s;
}

void uruchomSerwer() {
  signal(SIGPIPE, SIG_IGN);
  // Port "zamkniety": przydzielony i od razu zwolniony - nikt na nim nie slucha.
  int tymczasowe = otworzNasluch(&g_portZamkniety);
  close(tymczasowe);
  g_gniazdoSerwera = otworzNasluch(&g_portSerwera);
  listen(g_gniazdoSerwera, 16);
  struct timeval limit = {0, 100000};
  setsockopt(g_gniazdoSerwera, SOL_SOCKET, SO_RCVTIMEO, &limit, sizeof(limit));
  std::thread(watekSerwera).detach();
}

// Wolane z delay() firmware'u: daj serwerowi (prawdziwy watek, prawdziwe
// gniazda) dokonczyc obsluge zapytan, ktore panel juz wyslal. Dzieki temu
// odpowiedz jest gotowa po tej samej liczbie obrotow loop() w kazdym
// uruchomieniu - scenariusze sa powtarzalne.
void hakCzasu(unsigned long ms) {
  for (int i = 0; i < 4000 && g_wLocie.load() > 0; i++) usleep(50);   // najwyzej 0,2 s prawdziwego czasu
  // Reszta to praca "centrali" wykonywana w watku firmware'u: bez odmow
  // malloc() (scenariusze braku pamieci) i poza pomiarem pamieci firmware'u.
  const int bylo = pamiec::wFirmware;
  pamiec::wFirmware = 0;
  {
    AtrapaBezPomiaru bezPomiaru;
    pompujStrumienie(ms);
  }
  pamiec::wFirmware = bylo;
}

// ===========================================================================
// Narzedzia scenariuszy
// ===========================================================================
bool g_obserwacje = false;
// Wersja, ktora firmware ma zglaszac (FIRMWARE_VERSION_PANEL w src/main.cpp).
// Wpisana tu osobno celowo: zmiana wersji w firmware bez zmiany tutaj wywraca
// cztery scenariusze - trudno zapomniec o podbiciu numeru po obu stronach.
#define WERSJA_FW "v1.5.20"
// Identyfikator programu, z ktorego "plytka" atrapy pracuje (mock/atrapa.cpp:
// suma a1 a2 a3 ...). Firmware od v1.4.0 dokleja go do kazdego zapytania o status.
#define OBRAZ_FW "a1a2a3a4a5a6a7a8"
int g_bledy = 0, g_sprawdzen = 0;
std::string g_katalogWyjscia;
std::string g_nazwaScenariusza;

// true od chwili, gdy firmware wywolal ESP.restart(). Na plytce program
// zaczyna sie wtedy od nowa; tutaj petla po prostu przestaje byc wolana
// (zegar plynie dalej, zeby scenariusz mogl dobiec do konca).
bool g_poRestarcie = false;
// Najdluzszy pojedynczy obrot loop() w czasie plytki (scenariusze OTA zeruja i
// czytaja). Obrot zakonczony restartem sie nie liczy: po udanym pobraniu panel
// celowo czeka w nim ok. 0,5 s, zeby napis o restarcie zdazyl sie narysowac.
unsigned long g_najdluzszyObrotMs = 0;
unsigned long long g_obrotowPetli = 0;   // ile razy test wywolal loop() (pomiar_obciazenia.sh)

void biegnij(unsigned long ms) {
  const unsigned long koniec = millis() + ms;
  while (millis() < koniec) {
    if (g_poRestarcie) { atrapa_uplyw_czasu(5); continue; }
    const unsigned long przedObrotem = millis();
    try {
      LiczFirmware licz;
      loop();
      g_obrotowPetli++;
      if (millis() - przedObrotem > g_najdluzszyObrotMs) g_najdluzszyObrotMs = millis() - przedObrotem;
    } catch (const AtrapaRestart&) {
      g_poRestarcie = true;
    } catch (const AtrapaSen&) {
      // [v1.5.0] esp_deep_sleep_start(): na plytce program konczy sie tutaj, a
      // po wybudzeniu rusza od setup(). Dalej jak po restarcie: loop() nie jest
      // wolane, zegar plynie.
      g_poRestarcie = true;
    }
  }
}

void zbierzNapisy(lv_obj_t* o, std::vector<std::string>& wynik) {
  if (o == nullptr || lv_obj_has_flag(o, LV_OBJ_FLAG_HIDDEN)) return;
  if (lv_obj_check_type(o, &lv_label_class)) {
    const char* t = lv_label_get_text(o);
    wynik.push_back(t ? t : "");
  }
  const uint32_t n = lv_obj_get_child_cnt(o);
  for (uint32_t i = 0; i < n; i++) zbierzNapisy(lv_obj_get_child(o, (int32_t)i), wynik);
}

// Teksty wszystkich WIDOCZNYCH etykiet na aktywnym ekranie LVGL.
// Pierwsza WIDOCZNA etykieta, ktorej tekst zaczyna sie od `prefiks` (albo nullptr).
lv_obj_t* znajdzEtykiete(lv_obj_t* o, const std::string& prefiks) {
  if (o == nullptr || lv_obj_has_flag(o, LV_OBJ_FLAG_HIDDEN)) return nullptr;
  if (lv_obj_check_type(o, &lv_label_class)) {
    const char* t = lv_label_get_text(o);
    if (t != nullptr && std::string(t).rfind(prefiks, 0) == 0) return o;
  }
  const uint32_t n = lv_obj_get_child_cnt(o);
  for (uint32_t i = 0; i < n; i++) {
    lv_obj_t* w = znajdzEtykiete(lv_obj_get_child(o, (int32_t)i), prefiks);
    if (w != nullptr) return w;
  }
  return nullptr;
}

std::vector<std::string> napisyEkranu() {
  std::vector<std::string> wynik;
  zbierzNapisy(lv_scr_act(), wynik);
  zbierzNapisy(lv_layer_top(), wynik);
  return wynik;
}

int ileNapisow(const std::string& tekst) {
  int n = 0;
  for (const std::string& s : napisyEkranu())
    if (s == tekst) n++;
  return n;
}
bool ekranMa(const std::string& tekst) { return ileNapisow(tekst) > 0; }

// [v1.5.8] Podpisy osi czasu pod wykresem: widoczne etykiety, ktorych gorna
// krawedz lezy w pasie pod wykresem (y >= 300 na ekranie 320px), od lewej
// do prawej, jako "tekst@x" (x = srodek etykiety). Pusty wektor = brak osi
// czasu (stary podpis "od - do" tez tu wpada - jest w tym samym pasie).
static void zbierzPodpisyOsi(lv_obj_t* o, std::vector<std::pair<int, std::string>>& w) {
  if (o == nullptr || lv_obj_has_flag(o, LV_OBJ_FLAG_HIDDEN)) return;
  if (lv_obj_check_type(o, &lv_label_class)) {
    lv_obj_update_layout(o);
    if (lv_obj_get_y(o) >= 300 && lv_obj_get_y(o) < 320) {
      const char* t = lv_label_get_text(o);
      if (t && t[0]) w.push_back({lv_obj_get_x(o) + lv_obj_get_width(o) / 2, t});
    }
  }
  const uint32_t n = lv_obj_get_child_cnt(o);
  for (uint32_t i = 0; i < n; i++) zbierzPodpisyOsi(lv_obj_get_child(o, (int32_t)i), w);
}
std::vector<std::string> podpisyOsiCzasu() {
  std::vector<std::pair<int, std::string>> w;
  zbierzPodpisyOsi(lv_scr_act(), w);
  std::sort(w.begin(), w.end());
  std::vector<std::string> wynik;
  for (auto& p : w) wynik.push_back(p.second + "@" + std::to_string(p.first));
  return wynik;
}
std::string podpisyOsiTekst() {
  std::string s;
  for (const std::string& p : podpisyOsiCzasu()) s += (s.empty() ? "" : " | ") + p;
  return s;
}
// Czy podpisy osi czasu (bez pozycji) sa dokladnie takie, jak oczekiwane.
bool osCzasuTo(const std::vector<std::string>& oczekiwane) {
  std::vector<std::string> sa;
  for (const std::string& p : podpisyOsiCzasu()) sa.push_back(p.substr(0, p.rfind('@')));
  return sa == oczekiwane;
}

// Liczba linii logu Seriala zawierajacych wszystkie podane fragmenty,
// liczona od pozycji `od` (w znakach) do konca.
int ileLinii(const std::string& f1_, const std::string& f2 = "", const std::string& f3 = "", size_t od = 0) {
  int n = 0;
  size_t p = od;
  const std::string& log = g_atrapa.serial;
  while (p < log.size()) {
    size_t k = log.find('\n', p);
    if (k == std::string::npos) k = log.size();
    const std::string linia = log.substr(p, k - p);
    if (linia.find(f1_) != std::string::npos && (f2.empty() || linia.find(f2) != std::string::npos) &&
        (f3.empty() || linia.find(f3) != std::string::npos))
      n++;
    p = k + 1;
  }
  return n;
}
bool logMa(const std::string& a, const std::string& b = "", const std::string& c = "", size_t od = 0) { return ileLinii(a, b, c, od) > 0; }

// Pierwsza linia logu zawierajaca fragment (do pokazania w raporcie).
std::string liniaLogu(const std::string& fragment, size_t od = 0) {
  const std::string& log = g_atrapa.serial;
  size_t p = log.find(fragment, od);
  if (p == std::string::npos) return "(brak)";
  size_t a = log.rfind('\n', p);
  a = (a == std::string::npos) ? 0 : a + 1;
  size_t b = log.find('\n', p);
  if (b == std::string::npos) b = log.size();
  return log.substr(a, b - a);
}

int ileLiniiRazem(size_t od = 0) {
  int n = 0;
  for (size_t i = od; i < g_atrapa.serial.size(); i++)
    if (g_atrapa.serial[i] == '\n') n++;
  return n;
}

void sprawdz(bool ok, const char* opis) {
  g_sprawdzen++;
  if (g_obserwacje) {
    printf("    [%s] %s\n", ok ? "tak" : "NIE", opis);
  } else {
    printf("    [%s] %s\n", ok ? " OK " : "BLAD", opis);
    if (!ok) g_bledy++;
  }
}

void info(const char* fmt, ...) __attribute__((format(printf, 1, 2)));
void info(const char* fmt, ...) {
  va_list ap;
  va_start(ap, fmt);
  printf("    - ");
  vprintf(fmt, ap);
  printf("\n");
  va_end(ap);
}

std::string bssidTekst(const uint8_t* b) {
  char t[18];
  snprintf(t, sizeof(t), "%02X:%02X:%02X:%02X:%02X:%02X", b[0], b[1], b[2], b[3], b[4], b[5]);
  return t;
}

std::string polaczonyBssid() {
  const AtrapaAp* ap = g_atrapa.polaczonyAp();
  return ap ? bssidTekst(ap->bssid) : "(brak polaczenia)";
}

// Suma kontrolna prostokata ekranu - do sprawdzania, czy obraz w tym miejscu
// sie zmienia (animacja) czy stoi.
uint32_t sumaObszaru(int x, int y, int w, int h) {
  uint32_t c = 2166136261u;
  for (int yy = y; yy < y + h; yy++)
    for (int xx = x; xx < x + w; xx++) { c ^= g_atrapa.ekran[yy * 480 + xx]; c *= 16777619u; }
  return c;
}

// Ile pikseli danego koloru (RGB565) jest w prostokacie ekranu.
int ilePikseliKoloru(int x, int y, int w, int h, uint16_t kolor) {
  int n = 0;
  for (int yy = y; yy < y + h; yy++)
    for (int xx = x; xx < x + w; xx++)
      if (g_atrapa.ekran[yy * 480 + xx] == kolor) n++;
  return n;
}

// Ikona pompy jest niebieska (KOL_KROPLA = 0x4C9F w dashboard_lvgl_poc.cpp),
// gdy pompa pracuje, i szara, gdy stoi albo gdy panel nie ma danych.
bool ikonaPompyNiebieska() { return ilePikseliKoloru(420, 140, 54, 60, 0x4C9F) > 50; }

// Czy ikona wirnika na kafelku POMPA (prawa czesc kafelka) animuje sie:
// porownanie obrazu w kilku chwilach co 150 ms (tyle trwa jedna klatka).
bool wirnikPompySieKreci() {
  const uint32_t a = sumaObszaru(420, 140, 54, 60);
  bool zmiana = false;
  for (int i = 0; i < 4; i++) {
    biegnij(150);
    if (sumaObszaru(420, 140, 54, 60) != a) zmiana = true;
  }
  return zmiana;
}

// Zrzut tego, co firmware wyslal na ekran, jako 24-bitowy BMP.
void zrzutEkranu(const char* nazwa) {
  if (g_katalogWyjscia.empty()) return;
  const std::string sciezka = g_katalogWyjscia + "/" + g_nazwaScenariusza + "_" + nazwa + ".bmp";
  FILE* f = fopen(sciezka.c_str(), "wb");
  if (!f) return;
  const int W = 480, H = 320;
  const uint32_t rozmiarDanych = W * H * 3, rozmiarPliku = 54 + rozmiarDanych;
  uint8_t n[54] = {'B', 'M'};
  auto u32 = [&](int poz, uint32_t v) { n[poz] = v & 255; n[poz + 1] = (v >> 8) & 255; n[poz + 2] = (v >> 16) & 255; n[poz + 3] = (v >> 24) & 255; };
  u32(2, rozmiarPliku); u32(10, 54); u32(14, 40); u32(18, W); u32(22, (uint32_t)(-H));   // ujemna wysokosc = wiersze od gory
  n[26] = 1; n[28] = 24; u32(34, rozmiarDanych);
  fwrite(n, 1, 54, f);
  for (int i = 0; i < W * H; i++) {
    const uint16_t p = g_atrapa.ekran[i];
    const uint8_t bgr[3] = {(uint8_t)((p & 31) * 255 / 31), (uint8_t)(((p >> 5) & 63) * 255 / 63), (uint8_t)(((p >> 11) & 31) * 255 / 31)};
    fwrite(bgr, 1, 3, f);
  }
  fclose(f);
}

void zapiszLog() {
  if (g_katalogWyjscia.empty()) return;
  const std::string sciezka = g_katalogWyjscia + "/" + g_nazwaScenariusza + ".log";
  FILE* f = fopen(sciezka.c_str(), "w");
  if (!f) return;
  fwrite(g_atrapa.serial.data(), 1, g_atrapa.serial.size(), f);
  fclose(f);
}

const char* SSID_CENTRALI = "PiecCO_AP";
const uint8_t BSSID_PIEC[6] = {0x24, 0x6F, 0x28, 0x11, 0x22, 0x33};      // "prawdziwa centrala przy piecu"
const uint8_t BSSID_BIURKO[6] = {0x34, 0x85, 0x18, 0xAA, 0xBB, 0xCC};    // "centrala testowa na biurku"
const uint8_t BSSID_NOWA[6] = {0x7C, 0xDF, 0xA1, 0x01, 0x02, 0x03};      // "wymieniona plytka centrali"

AtrapaAp ap(const uint8_t* bssid, int kanal, int rssi, int centrala) {
  AtrapaAp a;
  a.ssid = SSID_CENTRALI;
  memcpy(a.bssid, bssid, 6);
  a.kanal = kanal;
  a.rssi = rssi;
  a.centrala = centrala;
  return a;
}

void ustaw(int idx, void (*zmiana)(Centrala&)) {
  std::lock_guard<std::mutex> blokada(g_mutex);
  zmiana(g_centrale[idx]);
}
Centrala kopia(int idx) {
  std::lock_guard<std::mutex> blokada(g_mutex);
  return g_centrale[idx];
}

// Stan plytki jak u uzytkownika: zasilanie z USB, bez ogniwa (0,28 V na
// dzielniku), dotyk skalibrowany "na zero" (panel nie widzi zadnego dotyku).
void plytkaDomyslna() {
  g_atrapa.gpio[35] = LOW;     // USB_DETECT_PIN: LOW = "USB podlaczone" (tak bylo w logu: ladowanie=1)
  g_atrapa.adcMv[34] = 142;    // BATERIA_ADC_PIN: 142 mV x 2 = 0,28 V (tak bylo w logu)
  g_atrapa.nvs["dotyk"]["rawXA"] = 100;
  g_atrapa.nvs["dotyk"]["rawYA"] = 100;
  g_atrapa.nvs["dotyk"]["rawXB"] = 100;
  g_atrapa.nvs["dotyk"]["rawYB"] = 100;
}

// ===========================================================================
// SCENARIUSZE
// ===========================================================================

// --- 1 ---------------------------------------------------------------------
// Hipoteza nr 1 dla zgloszenia "kafelki sie nie aktualizuja" (niepotwierdzona
// na sprzecie). Dwie centrale nadaja te sama siec: prawdziwa przy piecu
// (daleko, kanal 1) i testowa na biurku (obok panelu, kanal 6). Uzytkownik
// zmienia wartosci w testowej i patrzy na panel.
void scenariuszDwieCentrale() {
  g_centrale[0].tOgrz = 61.0;   // piec
  g_centrale[1].symulator = true;
  g_centrale[1].tOgrz = 20.0;   // biurko
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -78, 0));
  g_atrapa.eter.push_back(ap(BSSID_BIURKO, 6, -41, 1));

  setup();
  biegnij(4000);
  zrzutEkranu("1_po_starcie");

  info("panel polaczony z: %s (piec = %s, biurko = %s)", polaczonyBssid().c_str(), bssidTekst(BSSID_PIEC).c_str(), bssidTekst(BSSID_BIURKO).c_str());
  info("zapytania /api/status:  piec=%d  biurko=%d", kopia(0).nStatus, kopia(1).nStatus);
  sprawdz(polaczonyBssid() == bssidTekst(BSSID_BIURKO), "panel laczy sie z SILNIEJSZA centrala (ta na biurku)");
  sprawdz(g_atrapa.liczbaSkanow == 1, "przy starcie wykonal jeden skan sieci");
  sprawdz(logMa("tag=WIFI", "zdarzenie=skan_centrala", "24:6F:28:11:22:33") && logMa("tag=WIFI", "zdarzenie=skan_centrala", "34:85:18:AA:BB:CC"),
          "log: obie centrale wypisane z BSSID, kanalem i sila sygnalu");
  sprawdz(logMa("tag=WIFI", "zdarzenie=wiele_central", "liczba=2"), "log: ostrzezenie, ze sa 2 sieci o tej samej nazwie");
  sprawdz(logMa("tag=WIFI", "zdarzenie=polaczono", "bssid=34:85:18:AA:BB:CC"), "log: z ktorym BSSID sie polaczyl");
  sprawdz(logMa("tag=PANEL", "zdarzenie=centrala_rozpoznana", "typ=symulator"), "log: rozpoznal, ze odpowiada centrala testowa");
  sprawdz(ekranMa("SYMULATOR  2 CENTRALE (BB:CC)"), "ekran: znacznik \"SYMULATOR  2 CENTRALE (BB:CC)\" w naglowku");
  sprawdz(ekranMa("20°C"), "kafelek PIEC pokazuje wartosc z centrali testowej (20°C)");
  if (ekranMa("61°C")) info("kafelek PIEC pokazuje 61°C - to wartosc z centrali PRZY PIECU");

  // Uzytkownik zmienia wartosc w centrali testowej.
  ustaw(1, [](Centrala& c) { c.tOgrz = 73.0; c.tOgrzSr = 70.0; c.tBojler = 66.0; });
  biegnij(3000);
  zrzutEkranu("2_po_zmianie_w_testowej");
  sprawdz(ekranMa("73°C") && ekranMa("ŚR 70°C") && ekranMa("66°C"), "po zmianie w centrali testowej kafelki pokazuja nowe wartosci (73 / SR 70 / 66)");
  sprawdz(kopia(0).nStatus == 0, "prawdziwa centrala nie dostala ani jednego zapytania");
}

// --- 1b --------------------------------------------------------------------
// Te same dwie centrale, ale panel wisi przy piecu (centrala testowa daleko).
void scenariuszDwieCentralePiecBlizej() {
  g_centrale[0].tOgrz = 61.0;
  g_centrale[1].symulator = true;
  g_centrale[1].tOgrz = 20.0;
  g_atrapa.eter.push_back(ap(BSSID_BIURKO, 6, -80, 1));
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 11, -47, 0));   // kanal WYZSZY niz testowa: szybki skan trafilby na testowa
  setup();
  biegnij(4000);
  zrzutEkranu("1_po_starcie");
  info("panel polaczony z: %s", polaczonyBssid().c_str());
  sprawdz(polaczonyBssid() == bssidTekst(BSSID_PIEC), "panel laczy sie z centrala przy piecu (silniejsza), mimo ze testowa ma nizszy kanal");
  sprawdz(ekranMa("61°C"), "kafelek PIEC pokazuje wartosc z pieca (61°C)");
  sprawdz(logMa("tag=PANEL", "zdarzenie=centrala_rozpoznana", "typ=sterownik"), "log: odpowiada sterownik, nie symulator");
  sprawdz(ekranMa("2 CENTRALE (22:33)") && !ekranMa("SYMULATOR"), "ekran: znacznik \"2 CENTRALE (22:33)\", bez slowa SYMULATOR");
}

// --- 2 ---------------------------------------------------------------------
// Centrala odpowiada, ale panel nie umie odpowiedzi uzyc. Warstwa sieciowa
// widzi "sukces" (gniazdo zamkniete po odpowiedzi) - tak jak w logu z 10.11.
void scenariuszZlaOdpowiedz() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -55, 0));
  setup();
  biegnij(6000);
  sprawdz(ekranMa("55°C") && ekranMa("8.0°C"), "na starcie kafelki pokazuja dane z centrali (55°C, 8.0°C)");

  struct Przypadek { int tryb; const char* nazwa; const char* przyczyna; const char* szczegol; };
  const Przypadek przypadki[] = {
      {TRYB_NAN, "pole o wartosci nan", "przyczyna=json", "podejrzane=\".cisnienie.:nan"},
      {TRYB_HTTP500, "HTTP 500", "przyczyna=kod_http", "http=500"},
      {TRYB_PUSTA, "polaczenie zamkniete bez odpowiedzi", "przyczyna=nie_http", "bajtow=0"},
      {TRYB_UCIETA, "odpowiedz ucieta w polowie", "przyczyna=json", "json=IncompleteInput"},
  };
  static int trybDoUstawienia;
  for (const Przypadek& p : przypadki) {
    printf("  %s:\n", p.nazwa);
    const size_t od = g_atrapa.serial.size();
    const int statusowPrzed = kopia(0).nStatus;
    trybDoUstawienia = p.tryb;
    ustaw(0, [](Centrala& c) { c.trybStatus = trybDoUstawienia; c.tOgrz += 7.0; });   // centrala dalej "zyje": wartosc sie zmienia
    biegnij(13000);
    info("warstwa sieciowa w tym czasie: %d x \"sukces\" (gniazdo zamkniete po odpowiedzi), 0 bledow transportu",
         kopia(0).nStatus - statusowPrzed);
    info("%s", liniaLogu("zdarzenie=odpowiedz_nieczytelna", od).c_str());
    sprawdz(logMa("tag=STATUS lvl=ERR", p.przyczyna, p.szczegol, od), "log: wpis ERR z przyczyna i szczegolem");
    const int wpisow = ileLinii("tag=STATUS lvl=ERR", "zdarzenie=odpowiedz_nieczytelna", "", od);
    sprawdz(wpisow >= 1 && wpisow <= 2, "log nie jest zalewany (najwyzej 1 wpis na 10 s, mimo bledu co 2 s)");
    sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=dane_nieaktualne", "", od), "log: po 10 s bez danych wpis dane_nieaktualne");
    sprawdz(ileNapisow("--") >= 8 && !ekranMa("55°C"), "ekran: kafelki pokazuja \"--\", a nie ostatnie znane wartosci");
    if (p.tryb == TRYB_NAN) zrzutEkranu("1_dane_nieaktualne");

    const size_t odPowrotu = g_atrapa.serial.size();
    ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_OK; });
    biegnij(4000);
    char oczekiwana[16];
    snprintf(oczekiwana, sizeof(oczekiwana), "%.0f°C", kopia(0).tOgrz);
    sprawdz(ekranMa(oczekiwana), "po naprawie: aktualna wartosc na kafelku");
    sprawdz(logMa("tag=PANEL", "zdarzenie=dane_wrocily", "", odPowrotu), "po naprawie: wpis dane_wrocily");
  }
  zrzutEkranu("2_po_powrocie");
}

// --- [v1.5.6] ikona WiFi przy ciszy centrali ------------------------------
// Zgloszenie z 24.11 (plytka na v1.5.5): "szukanie wifi mruga". W logu WiFi
// jest polaczone przez caly czas (wifi=1, rssi -68..-81), ale /api/status co
// jakis czas nie odpowiada w limicie - po 10 s dane_nieaktualne, po chwili
// dane_wrocily, i tak w kolko. Kazde dane_nieaktualne zamienialo ikone WiFi
// w naglowku na X ("brak WiFi"), a dane_wrocily z powrotem na kreski.
// Teraz: X tylko gdy radio naprawde nie jest polaczone; przy ciszy centrali
// kreski zostaja (pomaranczowe, wg RSSI panelu).
static std::string opisIkonyWifi() {
  bool ostrz = false;
  const int st = lvgl_dashboard_poc_wifi_ikona_stan(&ostrz);
  if (st < 0) return "X (brak WiFi)";
  return std::to_string(st) + " kresek " + (ostrz ? "pomaranczowych (centrala milczy)" : "bialych");
}
void scenariuszIkonaWifiPrzyCiszy() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -60, 0));
  setup();
  biegnij(6000);
  sprawdz(ekranMa("55°C"), "na starcie kafelki pokazuja dane");
  bool ostrz = true;
  int st = lvgl_dashboard_poc_wifi_ikona_stan(&ostrz);
  info("ikona WiFi: %s", opisIkonyWifi().c_str());
  sprawdz(st >= 4 && !ostrz, "ikona WiFi: biale kreski wg RSSI -60, bez X");
  const int kresekNormalnie = st;

  printf("  centrala przestaje odpowiadac (WiFi dalej polaczone):\n");
  size_t od = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; });
  // do wpisu dane_nieaktualne (10 s bez danych), ale przed wymuszonym
  // polaczeniem (12 s) - wtedy WiFi jest wciaz polaczone i ikona ma to pokazac
  int czekalMs = 0;
  while (!logMa("zdarzenie=dane_nieaktualne", "", "", od) && czekalMs < 14000) { biegnij(250); czekalMs += 250; }
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=dane_nieaktualne", "wifi=1", od), "log: dane_nieaktualne z wifi=1");
  sprawdz(ileNapisow("--") >= 8, "ekran: kafelki pokazuja \"--\" (to sie nie zmienia)");
  st = lvgl_dashboard_poc_wifi_ikona_stan(&ostrz);
  info("ikona WiFi po %d ms ciszy: %s", czekalMs, opisIkonyWifi().c_str());
  sprawdz(st >= 1 && ostrz, "ikona WiFi: NIE ma X - kreski pomaranczowe (WiFi jest, centrala milczy)");
  sprawdz(WiFi.status() == WL_CONNECTED, "radio jest w tym momencie polaczone");
  zrzutEkranu("1_cisza_centrali_kreski_pomaranczowe");

  printf("  centrala znow odpowiada:\n");
  od = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_OK; });
  biegnij(12000);   // z zapasem na wymuszone polaczenie (12 s ciszy), gdyby wypadlo w miedzyczasie
  sprawdz(logMa("tag=PANEL", "zdarzenie=dane_wrocily", "", od), "log: dane_wrocily");
  st = lvgl_dashboard_poc_wifi_ikona_stan(&ostrz);
  info("ikona WiFi: %s", opisIkonyWifi().c_str());
  sprawdz(st == kresekNormalnie && !ostrz, "ikona WiFi: znow biale kreski, tyle co na starcie");

  printf("  kilka krotkich przerw z rzedu (jak w logu z 24.11):\n");
  // Cisza 11 s -> dane_nieaktualne -> powrot na 6 s -> znow cisza. Ikona przez
  // caly czas bez X: to wlasnie bylo "mruganie".
  od = g_atrapa.serial.size();
  int razyX = 0, razyPomar = 0, probek = 0;
  for (int cykl = 0; cykl < 2; cykl++) {
    ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; });
    for (int i = 0; i < 44; i++) {   // 11 s po 250 ms
      biegnij(250);
      st = lvgl_dashboard_poc_wifi_ikona_stan(&ostrz);
      probek++;
      if (st < 0) razyX++;
      if (ostrz) razyPomar++;
    }
    ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_OK; });
    for (int i = 0; i < 24; i++) {   // 6 s
      biegnij(250);
      st = lvgl_dashboard_poc_wifi_ikona_stan(&ostrz);
      probek++;
      if (st < 0) razyX++;
    }
  }
  info("probek %d, z X: %d, pomaranczowych: %d; dane_nieaktualne x%d, dane_wrocily x%d", probek, razyX, razyPomar,
       ileLinii("zdarzenie=dane_nieaktualne", "", "", od), ileLinii("zdarzenie=dane_wrocily", "", "", od));
  sprawdz(ileLinii("zdarzenie=dane_nieaktualne", "", "", od) == 2, "dwa razy dane_nieaktualne (kazda przerwa przekroczyla 10 s)");
  sprawdz(razyX == 0, "ikona WiFi ANI RAZU nie pokazala X - WiFi bylo caly czas");
  sprawdz(razyPomar > 0, "w trakcie przerw kreski byly pomaranczowe");
  st = lvgl_dashboard_poc_wifi_ikona_stan(&ostrz);
  sprawdz(st == kresekNormalnie && !ostrz, "po ostatnim powrocie: biale kreski");

  printf("  centrala znika naprawde (AP gasnie):\n");
  od = g_atrapa.serial.size();
  g_atrapa.eter.clear();
  biegnij(14000);
  sprawdz(logMa("tag=WIFI lvl=WARN", "zdarzenie=utrata_polaczenia", "", od), "log: utrata_polaczenia");
  st = lvgl_dashboard_poc_wifi_ikona_stan(&ostrz);
  info("ikona WiFi: %s", opisIkonyWifi().c_str());
  sprawdz(st < 0, "ikona WiFi: X - teraz naprawde nie ma WiFi");
  zrzutEkranu("2_brak_wifi_x");
}

// --- [v1.5.6] serwa: stopnie z centrali, procenty na ekranie ----------------
// Zdjecie z 24.11: ekran SERWA "KLAPA 113%", w logu klapa=113 syberka=86.
// /api/status centrali podaje pozycje w STOPNIACH (klapa 0..180, syberek
// 0..90), a panel pokazywal je jako procenty. 113 stopni klapy = 63 %,
// 86 stopni syberka = 96 %.
bool kliknij(const char* napis);   // definicja nizej

// [v1.5.9] Pierwszy potomek (w glab) danej klasy LVGL - do sprawdzania
// geometrii suwakow/lukow na ekranach SERWA i WYSWIETLACZ.
static lv_obj_t* potomekKlasy(lv_obj_t* obj, const lv_obj_class_t* klasa) {
  if (obj == nullptr) return nullptr;
  if (lv_obj_get_class(obj) == klasa) return obj;
  for (uint32_t i = 0; i < lv_obj_get_child_cnt(obj); ++i) {
    lv_obj_t* z = potomekKlasy(lv_obj_get_child(obj, i), klasa);
    if (z != nullptr) return z;
  }
  return nullptr;
}
// Wiersz (rodzic etykiety) o podanym tekscie: czy suwak w nim nie wystaje
// poza wiersz (prawa krawedz galki przy 100 % = prawa krawedz paska), a luk
// (jesli jest) miesci sie w pionie. Zwraca true, gdy wszystko w granicach.
static bool wierszSuwakaWGranicach(const char* etykieta, bool zLukiem) {
  lv_obj_t* l = znajdzEtykiete(lv_scr_act(), etykieta);
  if (l == nullptr) { info("brak etykiety \"%s\"", etykieta); return false; }
  lv_obj_t* wiersz = lv_obj_get_parent(l);
  lv_obj_update_layout(wiersz);
  lv_area_t w; lv_obj_get_coords(wiersz, &w);
  lv_obj_t* slider = potomekKlasy(wiersz, &lv_slider_class);
  if (slider == nullptr) { info("brak suwaka w wierszu \"%s\"", etykieta); return false; }
  lv_area_t sa; lv_obj_get_coords(slider, &sa);
  lv_area_t ind; lv_obj_get_coords(slider, &ind);
  // Galka: srodek na koncu wskaznika, promien = polowa wysokosci paska + pad 4.
  const int padP = lv_obj_get_style_pad_right(slider, LV_PART_MAIN);
  const int galkaPromien = (sa.y2 - sa.y1 + 1) / 2 + 4;
  const int torX2 = sa.x2 - padP;
  const int galkaX2 = torX2 + galkaPromien;
  info("wiersz \"%s\": x=%d..%d, pasek x=%d..%d, galka przy 100%% do x=%d", etykieta, (int)w.x1, (int)w.x2, (int)sa.x1, (int)sa.x2, galkaX2);
  bool ok = galkaX2 <= w.x2 + 1 && sa.x1 >= w.x1;
  // [v1.5.10] galka wystaje 4 px nad i pod pasek - tez musi zmiescic sie w wierszu (zdjecie: plaski spod kolka)
  info("galka pionowo y=%d..%d (wiersz y=%d..%d)", (int)sa.y1 - 4, (int)sa.y2 + 4, (int)w.y1, (int)w.y2);
  ok = ok && sa.y1 - 4 >= w.y1 && sa.y2 + 4 <= w.y2;
  if (zLukiem) {
    lv_obj_t* arc = potomekKlasy(wiersz, &lv_arc_class);
    if (arc == nullptr) { info("brak luku w wierszu \"%s\"", etykieta); return false; }
    lv_area_t aa; lv_obj_get_coords(arc, &aa);
    info("luk: x=%d..%d y=%d..%d (wiersz y=%d..%d)", (int)aa.x1, (int)aa.x2, (int)aa.y1, (int)aa.y2, (int)w.y1, (int)w.y2);
    ok = ok && aa.y1 >= w.y1 && aa.y2 <= w.y2 && aa.x2 <= w.x2 && aa.x2 <= 479 - 4;
  }
  (void)ind;
  return ok;
}

// [v1.5.11] Ikony BOJLER i PANEL jak w aplikacji: poziom i kolor wody w
// bojlerze wg temperatury (Ilu.kt: pct=(t-15)/55 obciete do 5..95 %, kolory
// <=35 niebieski / <=55 bursztyn / >55 pomarancz), ikona PANEL z czterech
// warstw, alarm przegrzania barwi rury i zbiornik na czerwono.
void scenariuszBojlerPoziomIkony() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -60, 0));
  ustaw(0, [](Centrala& c) { c.tBojler = 20.0; });
  setup();
  biegnij(6000);
  uint16_t kolor = 0; int px = lvgl_dashboard_poc_bojler_woda(&kolor);
  info("20 C: woda %d px, kolor 0x%04X", px, kolor);
  sprawdz(px >= 1 && px <= 4 && kolor == 0x0438, "20 C: niski poziom (<=4 px z 26), woda niebieska");
  zrzutEkranu("1_bojler_20C");

  ustaw(0, [](Centrala& c) { c.tBojler = 45.0; });
  biegnij(4500);
  const int px45 = lvgl_dashboard_poc_bojler_woda(&kolor);
  info("45 C: woda %d px, kolor 0x%04X", px45, kolor);
  sprawdz(px45 >= 13 && px45 <= 15 && kolor == 0xF4E1, "45 C: okolo polowy (13-15 px), woda bursztynowa");
  sprawdz(px45 > px, "45 C: wiecej wody niz przy 20 C");
  zrzutEkranu("2_bojler_45C");

  ustaw(0, [](Centrala& c) { c.tBojler = 70.0; c.alarmPanel = true; });
  biegnij(4500);
  const int px70 = lvgl_dashboard_poc_bojler_woda(&kolor);
  info("70 C: woda %d px, kolor 0x%04X", px70, kolor);
  sprawdz(px70 == 25 && kolor == 0xEAC1, "70 C: pelny (25 px = 95 % z 26), woda pomaranczowa");
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  zrzutEkranu("3_bojler_70C_alarm_panel");

  ustaw(0, [](Centrala& c) { c.tBojler = 200.0; c.alarmPanel = false; });
  biegnij(4500);
  sprawdz(lvgl_dashboard_poc_bojler_woda(nullptr) == 25, "200 C: poziom obciety do 95 % (25 px)");
  ustaw(0, [](Centrala& c) { c.tBojler = -1.0; });
  biegnij(4500);
  sprawdz(lvgl_dashboard_poc_bojler_woda(&kolor) == 1 && kolor == 0x0438, "-1 C (brak czujnika): minimum 5 % (1 px), niebieska");

  // Centrala milczy: po 10 s kafelki pokazuja "--", woda znika razem z wartoscia.
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; });
  int czekalMs = 0;
  while (lvgl_dashboard_poc_bojler_woda(nullptr) != -1 && czekalMs < 20000) { biegnij(250); czekalMs += 250; }
  sprawdz(lvgl_dashboard_poc_bojler_woda(nullptr) == -1 && ileNapisow("--") >= 8, "centrala milczy: kafelki \"--\", woda w ikonie ukryta");
  zrzutEkranu("4_bojler_bez_danych");
}

void scenariuszSerwoStopnie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -60, 0));
  ustaw(0, [](Centrala& c) { c.klapa = 113; c.syberka = 86; });
  setup();
  biegnij(6000);
  sprawdz(ekranMa("55°C"), "na starcie kafelki pokazuja dane");
  sprawdz(ekranMa("Klapa 63%\nSyberka 96%"), "kafelek SERWO: Klapa 63% / Syberka 96% (113 i 86 stopni)");
  sprawdz(!ekranMa("Klapa 113%\nSyberka 86%") && ileNapisow("113%") == 0, "nigdzie nie ma 113%");
  sprawdz(logMa("tag=PANEL fw=", "klapa=113", "syberka=86"), "log tag=PANEL pokazuje surowe stopnie z centrali (bez zmian)");

  ustaw(0, [](Centrala& c) { c.klapa = 180; c.syberka = 90; });
  biegnij(4500);
  sprawdz(ekranMa("Klapa 100%\nSyberka 100%"), "skrajne 180 i 90 stopni = 100% / 100%");
  ustaw(0, [](Centrala& c) { c.klapa = 255; c.syberka = 200; });   // smieci (NVS centrali: 255 = brak zapisu)
  biegnij(4500);
  sprawdz(ekranMa("Klapa 100%\nSyberka 100%"), "wartosci poza zakresem: najwyzej 100%");
  ustaw(0, [](Centrala& c) { c.klapa = 0; c.syberka = 45; });
  biegnij(4500);
  sprawdz(ekranMa("Klapa 0%\nSyberka 50%"), "0 i 45 stopni = 0% / 50%");
  zrzutEkranu("1_serwo_procenty");

  printf("  ekran SERWA przy 100%% / 100%% (suwaki na prawym koncu):\n");
  ustaw(0, [](Centrala& c) { c.klapa = 180; c.syberka = 90; });
  biegnij(4500);
  sprawdz(kliknij("SERWO"), "dotkniecie kafelka SERWO");
  biegnij(500);
  if (kliknij("RĘCZNY")) biegnij(500);
  sprawdz(ekranMa("STEROWANIE SERWAMI") && ileNapisow("100%") == 2, "ekran SERWA: oba suwaki 100%");
  sprawdz(wierszSuwakaWGranicach("KLAPA", true) && wierszSuwakaWGranicach("SYBERKA", true),
          "galka przy 100% nie wystaje za pasek, luki (kolka) w calosci w wierszu - nie przyciete (v1.5.9)");
  zrzutEkranu("2_serwa_100_procent");
}

// --- 3 ---------------------------------------------------------------------
// Panel wlaczony, gdy centrali nie ma (wylaczona / poza zasiegiem).
void scenariuszBrakCentraliNaStarcie() {
  setup();
  info("setup() trwal %lu ms czasu plytki", millis());
  info("watchdog zadania zadzialalby %d raz(y)%s", g_atrapa.wdtZadzialal,
       g_atrapa.wdtZadzialal ? (std::string(", pierwszy raz po ") + std::to_string(g_atrapa.wdtPierwszyRazMs) + " ms").c_str() : "");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog (15 s) NIE restartuje panelu podczas czekania na WiFi");
  sprawdz(logMa("tag=WIFI lvl=WARN", "zdarzenie=skan_brak_centrali"), "log: skan nie znalazl sieci centrali");
  sprawdz(logMa("tag=WIFI lvl=WARN", "zdarzenie=brak_polaczenia_na_starcie"), "log: brak polaczenia na starcie");
  biegnij(5000);
  sprawdz(ileNapisow("--") >= 8, "ekran: kafelki pokazuja \"--\"");
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=dane_nieaktualne", "wiek_s=-1"), "log: dane_nieaktualne (jeszcze nigdy nie bylo danych)");
  zrzutEkranu("1_bez_centrali");

  // Centrala wstaje.
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  biegnij(45000);
  sprawdz(polaczonyBssid() == bssidTekst(BSSID_PIEC), "po wlaczeniu centrali panel laczy sie sam");
  sprawdz(logMa("tag=WIFI", "zdarzenie=reconnect_ok", "bssid=24:6F:28:11:22:33"), "log: reconnect_ok z BSSID");
  sprawdz(ekranMa("55°C"), "kafelki pokazuja dane");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal w calym scenariuszu");
}

// --- 4 ---------------------------------------------------------------------
// Centrala znika w trakcie pracy, potem wraca; na koniec wraca jako INNA
// plytka (inny BSSID - np. po wymianie albo gdy zostala tylko druga centrala).
void scenariuszZanikIPowrot() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  ustaw(0, [](Centrala& c) { c.pompa = true; });
  setup();
  biegnij(6000);
  sprawdz(ekranMa("55°C"), "na starcie kafelki pokazuja dane");
  sprawdz(wirnikPompySieKreci() && ikonaPompyNiebieska(), "pompa pracuje: wirnik na kafelku POMPA sie kreci, ikona niebieska");

  printf("  centrala znika:\n");
  size_t od = g_atrapa.serial.size();
  g_atrapa.eter.clear();
  // Ostatni dobry odczyt byl najwyzej 2 s przed zanikiem, wiec po 6 s dane
  // maja najwyzej 8 s - ponizej progu 10 s.
  biegnij(6000);
  sprawdz(ekranMa("55°C"), "przez pierwsze sekundy zostaje ostatnia wartosc (prog to 10 s)");
  biegnij(7000);
  sprawdz(logMa("tag=WIFI lvl=WARN", "zdarzenie=utrata_polaczenia", "", od), "log: utrata_polaczenia");
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=dane_nieaktualne", "", od), "log: dane_nieaktualne");
  sprawdz(ileNapisow("--") >= 8 && !ekranMa("55°C"), "ekran: po 10 s kafelki pokazuja \"--\"");
  sprawdz(!wirnikPompySieKreci() && !ikonaPompyNiebieska(), "ekran: wirnik pompy stoi, ikona wygaszona (panel nie wie juz, czy pompa pracuje)");
  sprawdz(ileLinii("zdarzenie=dane_nieaktualne", "", "", od) == 1, "wpis dane_nieaktualne pojawia sie raz, nie co obrot petli");
  zrzutEkranu("1_po_zaniku");

  printf("  ta sama centrala wraca:\n");
  od = g_atrapa.serial.size();
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  ustaw(0, [](Centrala& c) { c.tOgrz = 58.0; });
  biegnij(40000);
  sprawdz(polaczonyBssid() == bssidTekst(BSSID_PIEC) && ekranMa("58°C"), "panel laczy sie ponownie i kafelki pokazuja aktualna wartosc (58°C)");
  sprawdz(wirnikPompySieKreci() && ikonaPompyNiebieska(), "wirnik pompy znow sie kreci, ikona niebieska");
  sprawdz(logMa("tag=WIFI", "zdarzenie=reconnect_ok", "bssid=24:6F:28:11:22:33", od), "log: reconnect_ok z BSSID");
  sprawdz(logMa("tag=PANEL", "zdarzenie=dane_wrocily", "", od), "log: dane_wrocily");

  printf("  zamiast niej pojawia sie inna plytka (inny BSSID):\n");
  od = g_atrapa.serial.size();
  g_atrapa.eter.clear();
  biegnij(3000);
  g_centrale[1].tOgrz = 33.0;
  g_atrapa.eter.push_back(ap(BSSID_NOWA, 11, -50, 1));
  biegnij(120000);
  info("po 120 s panel polaczony z: %s", polaczonyBssid().c_str());
  sprawdz(polaczonyBssid() == bssidTekst(BSSID_NOWA) && ekranMa("33°C"), "panel laczy sie z nowa centrala i pokazuje jej dane (33°C)");
  sprawdz(logMa("tag=WIFI lvl=WARN", "zdarzenie=porzucam_bssid", "", od), "log: porzucam_bssid");
  info("WiFi.begin(): %d razy, w tym %d z BSSID (z tego %d z pelnym skanem kanalow)", g_atrapa.liczbaBegin, g_atrapa.liczbaBeginZBssid,
       g_atrapa.liczbaBeginZBssidPelnySkan);
  sprawdz(g_atrapa.liczbaBeginZBssid > 0 && g_atrapa.liczbaBeginZBssidPelnySkan == 0,
          "laczenie ze ZNANA centrala (po BSSID) nie robi pelnego skanu kanalow - szybkie jak w v1.1.0");
}

// --- 5 ---------------------------------------------------------------------
// Jedno nieudane polecenie z dotyku (POST), np. dotkniecie w chwili, gdy
// centrala nie odpowiada.
void scenariuszNieudanyPost() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  biegnij(4000);
  ustaw(0, [](Centrala& c) { c.trybPost = TRYB_MILCZY; });
  const size_t od = g_atrapa.serial.size();
  pompaManualWyslij("wl");
  biegnij(10000);
  const int linii = ileLinii("[KOMENDA] POST nieudany", "", "", od);
  info("linii \"[KOMENDA] POST nieudany\" w ciagu 10 s po jednym dotknieciu przy milczacej centrali: %d; POST-ow: %d", linii, kopia(0).nPost);
  // [v1.5.5] Bez odpowiedzi centrali polecenie idzie 3 razy (2 s + 0,7 s odstepu
  // kazda proba), dopiero potem porazka - do v1.5.4 jedna proba i koniec.
  sprawdz(kopia(0).nPost == 3, "centrala dostala polecenie 3 razy (3 proby)");
  sprawdz(linii == 3, "kazda nieudana proba = jedna linia w logu (bez powtorzen w petli)");
  sprawdz(logMa("tag=KOMENDA zdarzenie=ponowienie pole=stan", "proba=2/3", "powod=timeout calkowity", od) &&
          logMa("tag=KOMENDA zdarzenie=ponowienie pole=stan", "proba=3/3", "", od) &&
          ileLinii("zdarzenie=ponowienie", "", "", od) == 2,
          "log: ponowienie proba=2/3 i 3/3 powod=timeout calkowity");
  sprawdz(logMa("zdarzenie=polecenie_nieudane pole=stan", "powod=brak_odpowiedzi prob=3", "", od) && ileLinii("zdarzenie=polecenie_nieudane", "", "", od) == 1,
          "log: jedna linia polecenie_nieudane prob=3 (po ostatniej probie)");
  sprawdz(ekranMa("55°C"), "odczyt statusu dziala dalej");

  // [v1.5.5] Czkawka: pierwsza proba pada, druga przechodzi - uzytkownik nic
  // nie widzi poza chwila zwloki, centrala ma polecenie, pasek bledu sie nie pokazuje.
  biegnij(4000);
  const size_t od2 = g_atrapa.serial.size();
  const int postowPrzed = kopia(0).nPost;
  pompaManualWyslij("wyl");
  biegnij(2200);   // pierwsza proba (2 s) juz padla, druga jeszcze nie poszla (odstep 0,7 s)
  ustaw(0, [](Centrala& c) { c.trybPost = TRYB_OK; });
  biegnij(3000);
  info("po czkawce: POST-ow %d, pasek bledu: \"%s\"", kopia(0).nPost - postowPrzed, lvgl_dashboard_poc_blad_polecenia_tekst());
  sprawdz(kopia(0).nPost - postowPrzed == 2 && kopia(0).posty.back() == "stan=wyl", "czkawka: druga proba doszla z ta sama trescia (stan=wyl)");
  sprawdz(logMa("zdarzenie=ponowienie pole=stan", "proba=2/3", "", od2) && !logMa("zdarzenie=polecenie_nieudane", "", "", od2) &&
          std::string(lvgl_dashboard_poc_blad_polecenia_tekst()).empty(),
          "czkawka: jedno ponowienie, bez polecenie_nieudane i bez paska bledu");
}

// --- 6 ---------------------------------------------------------------------
// Zwykla praca przez ponad minute: ile panel pisze do logu i co pokazuje
// wskaznik baterii przy zasilaniu z samego USB.
void scenariuszBateriaILog() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  const size_t od = g_atrapa.serial.size();
  const unsigned long start = millis();
  // Linia tag=PANEL wychodzi w 5., 35. i 65. sekundzie od wlaczenia.
  biegnij(66000 - millis());
  const int linii = ileLiniiRazem(od);
  info("linii logu w ciagu %lu s zwyklej pracy: %d (w tym [NET-DIAG]: %d)", (millis() - start) / 1000, linii, ileLinii("[NET-DIAG]", "", "", od));
  info("%s", liniaLogu("tag=PANEL fw=", od).c_str());
  info("%s", liniaLogu("tag=BATERIA", od).c_str());
  sprawdz(ileLinii("[NET-DIAG]", "", "", od) == 0, "brak linii [NET-DIAG] przy poprawnej pracy");
  sprawdz(ileLinii("tag=PANEL fw=", "", "", od) == 3, "linia tag=PANEL: 5 s po wlaczeniu i potem co 30 s (3 w ciagu 66 s)");
  sprawdz(logMa("tag=PANEL fw=" WERSJA_FW, "bssid=24:6F:28:11:22:33", "centrala=sterownik", od), "linia tag=PANEL podaje wersje, BSSID i rodzaj centrali");
  sprawdz(logMa("tag=PANEL fw=", "bez_danych_s=", "przyczyna=- wymuszen=0 rozl_kod=0 rozl_n=0 autorestartow=0", od),
          "linia tag=PANEL: przy poprawnej pracy nic nie brakuje, zero rozlaczen i restartow");
  sprawdz(kopia(0).ostatniStatusSciezka.find("panel_fw=" WERSJA_FW "&reset_powod=poweron") != std::string::npos,
          "centrala dostaje w zapytaniu wersje panelu i zwykly powod startu (poweron)");
  sprawdz(logMa("tag=PANEL fw=", "status_ok=15", "status_blad=0", od), "linia tag=PANEL liczy poprawne odczyty (15 na 30 s)");
  sprawdz(logMa("tag=PANEL fw=", "t_ogrz=55.0", "klapa=40", od), "linia tag=PANEL pokazuje wartosci, ktore panel ma w pamieci");
  sprawdz(linii <= 12, "najwyzej 12 linii logu na minute zwyklej pracy");
  sprawdz(ileLinii("tag=BATERIA", "zdarzenie=brak_ogniwa", "", od) == 1, "log: brak_ogniwa zgloszony raz, nie co 30 s");
  sprawdz(ekranMa("USB") && !ekranMa("0%"), "wskaznik baterii: \"USB\" zamiast \"0%\"");
  sprawdz(!ekranMa("SYMULATOR") && !logMa("zdarzenie=wiele_central"), "jedna zwykla centrala: brak znacznika w naglowku");
  zrzutEkranu("1_usb");

  // Podlaczone ogniwo 3,90 V (1950 mV na dzielniku).
  g_atrapa.adcMv[34] = 1950;
  biegnij(31000);
  info("%s", liniaLogu("tag=BATERIA napiecie=3.90V").c_str());
  sprawdz(logMa("tag=BATERIA napiecie=3.90V", "procent="), "z ogniwem: zwykla linia z napieciem i procentami");
  sprawdz(!ekranMa("USB"), "z ogniwem: wskaznik pokazuje procenty");
}

// --- 6b (v1.4.1) ------------------------------------------------------------
// Male poprawki po audycie z 2026-11-18 (AUDYT_PANELU_LCD_2026-11-18, krok 1):
//  A4 - odpowiedz dluzsza niz 8 kB konczy zapytanie bledem, panel pracuje dalej;
//  A5 - linia tag=PANEL podaje zapas stosu i liczbe odmowionych przydzialow;
//  A6/C5 - brak pamieci przy budowie ekranu / nieznane pole nie wywracaja panelu
//          (sprawdzane w brak_pamieci_lvgl i przez kompilacje);
//  B8 - WiFi.persistent(false) przed WiFi.mode(): biblioteka nie zapisuje sieci do NVS;
//  C9 - jasnosc zapisana jako 0 % przez starszy program jest podnoszona do 5 %;
//  zrzut po awarii: przy starcie panel wypisuje skrot zrzutu (zadanie, adres, slad)
//  i kasuje go, zeby nie wracac do niego przy kazdym kolejnym starcie.
void scenariuszPoprawkiV141() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  // Poprzedni program zostawil jasnosc 0 % (do v1.4.0 suwak na to pozwalal)...
  g_atrapa.nvs["wyswietlacz"]["jasnDzien"] = 0;
  g_atrapa.nvs["wyswietlacz"]["jasnNoc"] = 0;
  // ...i zrzut po awarii w partycji coredump.
  g_atrapa.zrzutJest = true;
  setup();
  info("%s", liniaLogu("tag=ZRZUT lvl=ERR").c_str());
  info("%s", liniaLogu("tag=ZRZUT zdarzenie=skasowany").c_str());
  sprawdz(logMa("tag=ZRZUT lvl=ERR zdarzenie=po_awarii zadanie=loopTask pc=0x400d1234", "powod=\"LoadProhibited\"", "slad_n=3 slad_uszkodzony=0 slad=0x400d1234,0x400d5678,0x400e0001"),
          "start: skrot zrzutu po awarii w logu (zadanie, adres, powod, slad wywolan)");
  sprawdz(logMa("tag=ZRZUT zdarzenie=skasowany wynik=ESP_OK") && !g_atrapa.zrzutJest && g_atrapa.zrzutSkasowan == 1,
          "start: zrzut skasowany po wypisaniu - przy nastepnym starcie juz go nie bedzie");
  sprawdz(!g_atrapa.wifiPersistent, "WiFi.persistent(false): biblioteka WiFi nie zapisuje sieci do NVS przy kazdym polaczeniu");
  sprawdz(g_atrapa.hakNieudanejAlokacji != nullptr, "zarejestrowany hak odmowionych przydzialow pamieci (heap_caps_register_failed_alloc_callback)");
  biegnij(6000);
  sprawdz(ekranMa("55°C"), "kafelki pokazuja dane centrali");
  info("podswietlenie: wypelnienie %ld/255 (jasnosc 0 %% z NVS podniesiona do 5 %%)", g_atrapa.podswietlenieWypelnienie);
  sprawdz(g_atrapa.podswietlenieWypelnienie >= 10 && g_atrapa.podswietlenieWypelnienie <= 15, "jasnosc 0 % z NVS -> 5 % (wypelnienie 12/255), ekran nie jest czarny");
  sprawdz(logMa("tag=PANEL fw=" WERSJA_FW, "stos_min=5000", "alok_nieudane=0 alok_nieudana_b=0"), "linia tag=PANEL: zapas stosu i licznik odmowionych przydzialow (zero)");

  // Drugi start bez zrzutu: zadnej linii tag=ZRZUT (partycja pusta = cisza).
  // (Nie restartujemy tu atrapy - sprawdzamy tylko, ze esp_core_dump_image_check()
  // po skasowaniu zwraca ESP_ERR_NOT_FOUND, czyli to, na co firmware milczy.)
  sprawdz(esp_core_dump_image_check() == ESP_ERR_NOT_FOUND, "po skasowaniu partycja zrzutu jest pusta");

  // Odmowiony przydzial: hak liczy, linia tag=PANEL to pokazuje.
  g_atrapa.hakNieudanejAlokacji(1234, 0, "test");
  g_atrapa.hakNieudanejAlokacji(777, 0, "test");
  size_t od = g_atrapa.serial.size();
  biegnij(30000);
  info("%s", liniaLogu("tag=PANEL fw=", od).c_str());
  sprawdz(logMa("tag=PANEL fw=", "alok_nieudane=2 alok_nieudana_b=777", "", od), "linia tag=PANEL: alok_nieudane=2, ostatnia odmowa 777 B");

  // Centrala odpowiada poprawnym JSON-em, ale 20 kB dluzszym niz zwykle.
  od = g_atrapa.serial.size();
  const int statusowPrzed = kopia(0).nStatus;
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_ZA_DLUGA; });
  biegnij(13000);
  info("%s", liniaLogu("GET nieudany", od).c_str());
  info("zapytan o status w tym czasie: %d", kopia(0).nStatus - statusowPrzed);
  sprawdz(logMa("[STATUS] GET nieudany: odpowiedz za dluga errno=", "EMSGSIZE", "", od), "odpowiedz dluzsza niz 8 kB: zapytanie konczy sie bledem \"odpowiedz za dluga\" (EMSGSIZE)");
  sprawdz(kopia(0).nStatus - statusowPrzed >= 4, "panel pyta dalej co 2 s (nie zawiesza sie na dlugiej odpowiedzi)");
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=dane_nieaktualne", "", od), "po 10 s bez poprawnych danych: dane_nieaktualne");
  sprawdz(ileNapisow("--") >= 8 && !ekranMa("55°C"), "ekran: kafelki pokazuja \"--\"");
  // Dla panelu to blad warstwy sieciowej (jak brak odpowiedzi), wiec po 12 s
  // bez danych idzie zwykla droga: ponowne polaczenie WiFi, a po 45 s restart.
  // Taka odpowiedz z prawdziwej centrali nie przychodzi (/api/status ma ok. 2 kB).
  info("rozlaczen WiFi w tym czasie (zwykla droga przy braku danych): %d", g_atrapa.liczbaDisconnect);
  sprawdz(g_atrapa.restarty == 0, "bez restartu w ciagu 13 s");
  od = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_OK; });
  biegnij(4000);
  sprawdz(ekranMa("55°C") && logMa("zdarzenie=dane_wrocily", "", "", od), "po powrocie zwyklej odpowiedzi: dane wracaja na kafelki");
  zrzutEkranu("1_po_powrocie");
}

// --- 7 ---------------------------------------------------------------------
// Skan WiFi, ktory sie nie konczy (blad sterownika radia).
void scenariuszSkanZawieszony() {
  g_centrale[1].symulator = true;
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -78, 0));
  g_atrapa.eter.push_back(ap(BSSID_BIURKO, 6, -41, 1));
  g_atrapa.skanZawieszony = true;
  setup();
  biegnij(4000);
  info("setup() + 4 s: %lu ms; esp_wifi_scan_stop() wolane %d raz(y)", millis(), g_atrapa.liczbaStopSkanu);
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal mimo zawieszonego skanu");
  sprawdz(g_atrapa.liczbaStopSkanu == 1, "po 6 s skan zostal przerwany");
  sprawdz(logMa("tag=WIFI lvl=WARN", "zdarzenie=skan_brak_centrali", "wynik_skanu=-2"), "log: skan nieudany (wynik_skanu=-2)");
  sprawdz(polaczonyBssid() == bssidTekst(BSSID_BIURKO), "mimo to panel laczy sie z silniejsza centrala (wybor robi sterownik WiFi)");
  sprawdz(ekranMa("SYMULATOR"), "ekran: znacznik SYMULATOR");
}

// --- 8 ---------------------------------------------------------------------
// Sytuacja z logu prawdziwego panelu z 2026-11-06 (README centrali testowej,
// pkt 5d): /api/status dziala, a /api/ustawienia-get konczy sie "timeout
// calkowity". Tamten panel po serii takich bledow sie wywrocil (Guru
// Meditation, StoreProhibited). Tu: trzy minuty takiej pracy.
static lv_obj_t* ekranZTytulem(const char* tytul);   // definicja nizej (przy scenariuszach v1.4.2)
void scenariuszUstawieniaMilcza() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  ustaw(0, [](Centrala& c) { c.trybUstawienia = TRYB_MILCZY; });
  setup();
  const size_t od = g_atrapa.serial.size();
  // [v1.4.3 B4] W tle panel pyta o ustawienia co 60 s; co 5 s - gdy ekran
  // ustawien jest otwarty. Tu chodzi o serie nieudanych odczytow, wiec ekran
  // ustawien pompy zostaje otwarty na cale 3 minuty (pulpit w tle i tak
  // dostaje status).
  lv_obj_t* pulpitMilcza = lv_scr_act();
  { lv_obj_t* ekranUst = ekranZTytulem("USTAWIENIA POMPY"); if (ekranUst != nullptr) { LiczFirmware licz; lv_scr_load(ekranUst); } }
  biegnij(180000);
  const int zapytan = kopia(0).nUstawienia;
  const int linii = ileLinii("[USTAWIENIA] GET nieudany", "", "", od);
  info("przez 3 min: %d zapytan /api/ustawienia-get bez odpowiedzi, %d linii \"[USTAWIENIA] GET nieudany\"", zapytan, linii);
  info("%s", liniaLogu("[USTAWIENIA] GET nieudany", od).c_str());
  sprawdz(zapytan >= 30, "panel ponawia /api/ustawienia-get co 5 s przy otwartym ekranie ustawien (co najmniej 30 prob w 3 min)");
  sprawdz(linii >= 1 && linii <= zapytan + 1, "najwyzej jedna linia bledu na jedno nieudane zapytanie");
  sprawdz(logMa("tag=PANEL fw=", "ust_ok=0", "ust_blad=", od) && !logMa("tag=PANEL fw=", "ust_blad=0", "", od),
          "linia tag=PANEL liczy nieudane odczyty ustawien (ust_ok=0, ust_blad>0)");
  ustaw(0, [](Centrala& c) { c.tOgrz = 64.0; });
  { LiczFirmware licz; lv_scr_load(pulpitMilcza); }   // kafelki sa na pulpicie
  biegnij(3000);
  sprawdz(ekranMa("64°C"), "kafelki statusu dzialaja dalej i pokazuja aktualna wartosc (64°C)");
  sprawdz(g_atrapa.wdtZadzialal == 0 && g_atrapa.restarty == 0, "bez restartu i bez zadzialania watchdoga");
  { lv_obj_t* ekranUst = ekranZTytulem("USTAWIENIA POMPY"); if (ekranUst != nullptr) { LiczFirmware licz; lv_scr_load(ekranUst); } }

  const size_t odPowrotu = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.trybUstawienia = TRYB_OK; });
  // Linia tag=PANEL obejmuje 30 s; pierwsza po zmianie zawiera jeszcze stare
  // bledy, dopiero kolejna cale "zdrowe" okno (6 odczytow co 5 s).
  biegnij(66000);
  info("%s", liniaLogu("ust_ok=6", odPowrotu).substr(0, 200).c_str());
  sprawdz(logMa("tag=PANEL fw=", "ust_ok=6", "ust_blad=0", odPowrotu),
          "gdy centrala znow odpowiada: ustawienia sa odczytywane (ust_ok=6, ust_blad=0 na 30 s)");
  { LiczFirmware licz; lv_scr_load(pulpitMilcza); }
}

// --- 9 ---------------------------------------------------------------------
// Stanowisko z logow uzytkownika z 2026-11-11: centrala to ten sam firmware
// (3.58.3) na golej plytce, bez czujnikow. Linia z jej logu:
//   tag=STATUS piec=-1.0C piecSr=0.0C bojler=-1.0C panel=-1.0C pom=-1.0C
//   zewn=18.5C cisnienie=0.0hPa wilgotnosc=0.0% klapa=0st syberek=16st
//   pompa=OFF dym=2413
// czyli wszedzie "brak czujnika" (-1), a jedna wartosc (zewn) pochodzi z
// symulacji wlaczonej w panelu WWW centrali.
void scenariuszGolaPlytka() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -45, 0));
  ustaw(0, [](Centrala& c) {
    c.tOgrz = -1.0; c.tOgrzSr = 0.0; c.tBojler = -1.0; c.tPanel = -1.0; c.tPokoj = -1.0; c.tTrociny = -1.0; c.tPowrot = -1.0;
    c.tZewn = 18.5; c.symulacja = SYM_ZEWN;
    c.cisnienie = 0.0; c.wilgotnosc = 0.0; c.klapa = 0; c.syberka = 16; c.pompa = false;
    c.dym = 2413; c.dymWlaczony = false;
    c.godzina = 20; c.minuta = 41; c.dzien = 11; c.miesiac = 11; c.rok = 2026;
  });
  setup();
  biegnij(5000);
  zrzutEkranu("1_po_starcie");
  std::string napisy;
  for (const std::string& t : napisyEkranu()) { if (!napisy.empty()) napisy += " | "; napisy += t; }
  info("napisy na ekranie: %s", napisy.c_str());
  info("%s", liniaLogu("tag=PANEL fw=").c_str());
  sprawdz(ekranMa("18.5°C"), "kafelek ZEWN pokazuje wartosc z symulacji centrali (18.5°C)");
  sprawdz(ileNapisow("-1°C") == 3 && ekranMa("-1.0°C") && ekranMa("ŚR 0°C"), "kafelki bez czujnika pokazuja to, co podaje centrala: -1 (BOJLER, PANEL, PIEC), -1.0 (POKOJ), SR 0");
  sprawdz(ekranMa("2413") && ekranMa("20:41") && ekranMa("11.11.2026"), "DYM 2413, godzina 20:41, data 11.11.2026 - jak w centrali");
  sprawdz(logMa("tag=PANEL", "zdarzenie=symulacja_centrali", "czujniki=zewn"), "log: centrala zglasza symulacje czujnika zewn");
  sprawdz(ekranMa("SYMULACJA: zewn"), "naglowek: \"SYMULACJA: zewn\"");
  sprawdz(logMa("tag=PANEL fw=", "t_zewn=18.5", "sym=zewn") && logMa("tag=PANEL fw=", "t_ogrz=-1.0", "dym=2413") &&
              logMa("tag=PANEL fw=", "t_pokoj=-1.0", "syberka=16"),
          "linia tag=PANEL podaje te same wartosci co linia tag=STATUS centrali");

  printf("  zmiana symulowanej temperatury w centrali (18.5 -> 25.0):\n");
  ustaw(0, [](Centrala& c) { c.tZewn = 25.0; });
  biegnij(3000);
  sprawdz(ekranMa("25.0°C") && !ekranMa("18.5°C"), "kafelek ZEWN pokazuje 25.0°C najdalej po 3 s");

  printf("  wlaczenie symulacji drugiego czujnika (pokoj = 22.5):\n");
  size_t od = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.tPokoj = 22.5; c.symulacja |= SYM_POKOJ; });
  biegnij(3000);
  zrzutEkranu("2_dwie_symulacje");
  sprawdz(ekranMa("22.5°C"), "kafelek POKOJ pokazuje 22.5°C");
  sprawdz(ekranMa("SYMULACJA: zewn, pokoj"), "naglowek: \"SYMULACJA: zewn, pokoj\"");
  sprawdz(logMa("tag=PANEL", "zdarzenie=symulacja_centrali", "czujniki=zewn,pokoj", od), "log: symulacja_centrali czujniki=zewn,pokoj");

  printf("  wylaczenie symulacji:\n");
  od = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.tZewn = -1.0; c.tPokoj = -1.0; c.symulacja = 0; });
  biegnij(3000);
  sprawdz(!ekranMa("SYMULACJA: zewn, pokoj") && znajdzEtykiete(lv_scr_act(), "SYMULACJA") == nullptr, "znacznik znika z naglowka");
  sprawdz(logMa("tag=PANEL", "zdarzenie=symulacja_centrali", "czujniki=brak", od), "log: symulacja_centrali czujniki=brak");
  // [v1.5.14/17] ZEWN bez czujnika i bez pogoda_temp (atrapa: null) pokazuje "--", POKOJ nadal -1.0.
  sprawdz(ileNapisow("-1.0°C") == 1 && ileNapisow("--") >= 1, "POKOJ wraca do -1.0, ZEWN do \"--\" (brak czujnika, pogoda_temp null)");

  // Najdluzszy mozliwy znacznik musi zmiescic sie miedzy wskaznikiem baterii
  // (konczy sie ok. x=75) a ikonami po prawej (zaczynaja sie ok. x=400).
  if (lvgl_dashboard_poc_aktualizuj_centrale != nullptr) {
    lvgl_dashboard_poc_aktualizuj_centrale("SYMULACJA: zewn +9  2 CENTRALE (BB:CC)");
    biegnij(200);
    lv_obj_t* e = znajdzEtykiete(lv_scr_act(), "SYMULACJA: zewn +9");
    lv_area_t a = {0, 0, 0, 0};
    if (e != nullptr) lv_obj_get_coords(e, &a);
    info("najdluzszy znacznik zajmuje x=%d..%d", (int)a.x1, (int)a.x2);
    zrzutEkranu("3_najdluzszy_znacznik");
    sprawdz(e != nullptr && a.x1 >= 80 && a.x2 <= 395, "najdluzszy znacznik miesci sie w naglowku (x od 80 do 395)");
    // v1.2.1: najdluzszy znacznik braku danych (same wielkie litery - szersze).
    lvgl_dashboard_poc_aktualizuj_centrale("RESTART ZA 10 s: CENTRALA MILCZY");
    biegnij(200);
    e = znajdzEtykiete(lv_scr_act(), "RESTART ZA 10 s");
    a = {0, 0, 0, 0};
    if (e != nullptr) lv_obj_get_coords(e, &a);
    info("najdluzszy znacznik braku danych zajmuje x=%d..%d", (int)a.x1, (int)a.x2);
    zrzutEkranu("4_najdluzszy_znacznik_braku_danych");
    sprawdz(e != nullptr && a.x1 >= 80 && a.x2 <= 395, "znacznik \"RESTART ZA 10 s: CENTRALA MILCZY\" miesci sie w naglowku");
    lvgl_dashboard_poc_aktualizuj_centrale("");
  } else {
    sprawdz(false, "najdluzszy znacznik miesci sie w naglowku (x od 80 do 395)");
  }
}


// ===========================================================================
// v1.2.1: panel bez danych ratuje sie sam
// ===========================================================================
// Wartosci z logu centrali z 2026-11-12 (gola plytka, symulacja pieca 134 C
// i temperatury zewnetrznej 49 C, alarm przegrzania, pompa wlaczona).
void centralaJakWLogu1112(Centrala& c) {
  c.tOgrz = 134.0; c.tOgrzSr = 0.0; c.tBojler = -1.0; c.tPanel = -1.0; c.tPokoj = -1.0; c.tZewn = 49.0;
  c.cisnienie = 0.0; c.wilgotnosc = 0.0; c.klapa = 0; c.syberka = 0; c.dym = 9;
  c.pompa = true; c.alarmOgrzewanie = true; c.symulacja = SYM_OGRZ | SYM_ZEWN;
  c.godzina = 8; c.minuta = 32; c.dzien = 12; c.miesiac = 11; c.rok = 2026;
}

// Tekst znacznika na srodku naglowka (pierwsza widoczna etykieta zaczynajaca
// sie od jednego z podanych poczatkow) albo "".
std::string znacznikNaglowka() {
  static const char* const POCZATKI[] = {"BRAK WIFI", "CENTRALA MILCZY", "ZŁA ODPOWIEDŹ", "BRAK PAMIĘCI", "RESTART ZA", "SYMULA", "2 CENTRALE"};
  for (const char* p : POCZATKI) {
    lv_obj_t* e = znajdzEtykiete(lv_scr_act(), p);
    if (e != nullptr) return lv_label_get_text(e);
  }
  return "";
}

// Klikniecie przycisku z podanym napisem na aktywnym ekranie (jak dotyk).
bool kliknij(const char* napis) {
  lv_obj_t* e = znajdzEtykiete(lv_scr_act(), napis);
  if (e == nullptr) return false;
  LiczFirmware licz;
  lv_event_send(lv_obj_get_parent(e), LV_EVENT_CLICKED, nullptr);
  return true;
}

#ifdef DIAG_MA_RATUNEK
// Stan pamieci RTC "po samoczynnym restarcie" - tak, jak zostawia go
// panelAutorestart() w main.cpp.
void pamiecPoAutorestarcie(uint8_t kolejnych, diag::Przyczyna przyczyna, uint8_t kodRozlaczenia, uint8_t alarmy = 0) {
  rtcAutorestart.wyczysc();
  rtcAutorestart.alarmy = alarmy;
  rtcAutorestart.oczekuje = 1;
  rtcAutorestart.kolejnych = kolejnych;
  rtcAutorestart.seria = kolejnych;                                         // domyslnie: poczatek serii,
  rtcAutorestart.zgloszonyNr = (kolejnych > 0) ? (uint8_t)(kolejnych - 1) : 0;   // poprzednie restarty zgloszone
  rtcAutorestart.lacznie = kolejnych;
  rtcAutorestart.przyczyna = (uint8_t)przyczyna;
  rtcAutorestart.kodRozlaczenia = kodRozlaczenia;
  rtcAutorestart.bezDanychS = 45;
  rtcAutorestart.heapKb = 61;
  rtcAutorestart.blokKb = 31;
  rtcAutorestart.bladEtap = 'n';
  rtcAutorestart.bladNumer = 118;   // na ESP32: EHOSTUNREACH
  rtcAutorestart.zapieczetuj();
  g_atrapa.powodResetu = 3;   // ESP_RST_SW
}
#endif

// --- 11 --------------------------------------------------------------------
// Centrala restartuje sie tak szybko, ze radio panelu nie zauwaza przerwy:
// panel dalej uwaza sie za polaczony, ale centrala go juz nie zna i nie
// odpowiada. To PRZYPUSZCZALNY mechanizm zgloszenia z 2026-11-12 (log centrali
// zaczyna sie ok. 5 minut po jej starcie) - na plytce niepotwierdzony.
// v1.2.0 w tym stanie: "--" na kafelkach az do recznego resetu panelu.
void scenariuszMartwePolaczenie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustaw(0, centralaJakWLogu1112);
  setup();
  biegnij(5000);
  sprawdz(ekranMa("PRZEGRZANIE") && ekranMa("Piec CO powyżej progu"), "alarm przegrzania z centrali: panel pokazuje ekran alarmu");
  zrzutEkranu("1_alarm");
  sprawdz(kliknij("ZAMKNIJ"), "ekran alarmu ma przycisk ZAMKNIJ");
  biegnij(3000);
  sprawdz(ekranMa("134°C") && ekranMa("49.0°C") && ekranMa("SYMULACJA: zewn, piec"),
          "po ZAMKNIJ: dashboard z wartosciami centrali (PIEC 134, ZEWN 49.0) i znacznikiem symulacji");
  ustaw(0, [](Centrala& c) { c.tZewn = 21.5; c.dym = 415; });
  biegnij(3000);
  sprawdz(ekranMa("21.5°C") && ekranMa("415"), "przy aktywnym alarmie kafelki dalej ida za centrala (ZEWN 21.5, DYM 415)");
  zrzutEkranu("2_dashboard_przy_alarmie");

  printf("  centrala restartuje sie (panel nie zauwaza przerwy w nadawaniu):\n");
  size_t od = g_atrapa.serial.size();
  const unsigned long chwilaRestartu = millis();
  g_atrapa.eter[0].wcielenie++;
  // Po restarcie centrala nie ma juz symulacji; uzytkownik ustawia nowa wartosc.
  ustaw(0, [](Centrala& c) { c.tOgrz = 77.0; c.tZewn = -1.0; c.alarmOgrzewanie = false; c.pompa = false; c.symulacja = SYM_OGRZ; });
  biegnij(10500);
  info("naglowek 10,5 s po restarcie centrali: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(ileNapisow("--") >= 8 && !ekranMa("134°C"), "po 10 s bez odpowiedzi kafelki pokazuja \"--\"");
  sprawdz(znacznikNaglowka().rfind("CENTRALA MILCZY", 0) == 0, "naglowek mowi, czego brakuje: \"CENTRALA MILCZY <sekundy> s\"");
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=dane_nieaktualne", "przyczyna=milczy", od), "log: dane_nieaktualne przyczyna=milczy");
  zrzutEkranu("3_centrala_milczy");

  // Dane wracaja: liczymy, po ilu sekundach od restartu centrali.
  unsigned long wrocilyPo = 0;
  for (int i = 0; i < 300 && wrocilyPo == 0; i++) {
    biegnij(100);
    if (ekranMa("77°C")) wrocilyPo = millis() - chwilaRestartu;
  }
  info("kafelki znow pokazuja dane centrali po %lu ms od jej restartu", wrocilyPo);
  info("%s", liniaLogu("zdarzenie=wymuszam_polaczenie", od).c_str());
  sprawdz(logMa("tag=WIFI lvl=WARN", "zdarzenie=wymuszam_polaczenie", "nr=1 szukam=ten_sam_bssid", od),
          "log: panel sam rozlacza sie i laczy od nowa (wymuszam_polaczenie nr=1)");
  sprawdz(logMa("tag=WIFI", "zdarzenie=rozlaczono", "kod=8 nazwa=ASSOC_LEAVE", od), "log: kod rozlaczenia WiFi (8 = na wlasne zyczenie)");
  sprawdz(logMa("tag=WIFI", "zdarzenie=reconnect_ok", "bssid=24:6F:28:11:22:33", od), "log: reconnect_ok");
  sprawdz(wrocilyPo > 0 && wrocilyPo <= 20000, "kafelki pokazuja nowa wartosc centrali (77°C) najdalej 20 s po jej restarcie");
  biegnij(1000);
  sprawdz(znacznikNaglowka() == "SYMULACJA: piec", "naglowek wraca do zwyklego znacznika (\"SYMULACJA: piec\")");
  sprawdz(logMa("tag=PANEL", "zdarzenie=dane_wrocily", "", od), "log: dane_wrocily");
  sprawdz(g_atrapa.restarty == 0, "restart panelu nie byl potrzebny");
  zrzutEkranu("4_po_ponownym_polaczeniu");
}

// --- 12 --------------------------------------------------------------------
// WiFi dziala, ale centrala trwale nie odpowiada na /api/status i ponowne
// polaczenie nic nie daje. Panel ma zrobic to, co dotad robil uzytkownik:
// zrestartowac sie - po 45 s, nie wczesniej.
void scenariuszAutorestartCentralaMilczy() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(6000);
  sprawdz(ekranMa("55°C"), "na starcie kafelki pokazuja dane");

  size_t od = g_atrapa.serial.size();
  const unsigned long start = millis();
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; });
  biegnij(33000);
  info("naglowek po 33 s milczenia: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(ileLinii("zdarzenie=wymuszam_polaczenie", "", "", od) == 2 &&
              logMa("zdarzenie=wymuszam_polaczenie", "nr=1 szukam=ten_sam_bssid", "", od) &&
              logMa("zdarzenie=wymuszam_polaczenie", "nr=2 szukam=od_nowa", "", od),
          "dwa wymuszone polaczenia: z tym samym nadajnikiem, potem szukanie sieci od nowa - i nie wiecej");
  sprawdz(g_atrapa.restarty == 0, "przez pierwsze 33 s panel sie nie restartuje");
  sprawdz(znacznikNaglowka().rfind("CENTRALA MILCZY", 0) == 0, "naglowek: \"CENTRALA MILCZY <sekundy> s\"");
  biegnij(5000);
  info("naglowek po 38 s milczenia: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(znacznikNaglowka().rfind("RESTART ZA ", 0) == 0 && znacznikNaglowka().find(": CENTRALA MILCZY") != std::string::npos,
          "ostatnie 10 s: naglowek odlicza \"RESTART ZA <sekundy> s: CENTRALA MILCZY\"");
  zrzutEkranu("1_restart_za");
  sprawdz(g_atrapa.restarty == 0, "po 38 s jeszcze bez restartu");
  unsigned long restartPo = 0;
  for (int i = 0; i < 200 && restartPo == 0; i++) {
    biegnij(100);
    if (g_atrapa.restarty > 0) restartPo = millis() - start;
  }
  info("ESP.restart() po %lu ms od chwili, gdy centrala zamilkla", restartPo);
  info("%s", liniaLogu("zdarzenie=autorestart", od).c_str());
  sprawdz(restartPo >= 42000 && restartPo <= 46500, "restart po ok. 45 s bez danych (liczone od ostatniego poprawnego statusu)");
  sprawdz(g_atrapa.restarty == 1, "ESP.restart() wywolany dokladnie raz");
  sprawdz(logMa("tag=PANEL lvl=ERR", "zdarzenie=autorestart", "przyczyna=milczy", od) && logMa("zdarzenie=autorestart", "nr_z_rzedu=1", "wifi=1", od),
          "log: autorestart przyczyna=milczy nr_z_rzedu=1 wifi=1");
#ifdef DIAG_MA_RATUNEK
  sprawdz(MA_RATUNEK && rtcAutorestart.wazna() && rtcAutorestart.oczekuje == 1 && rtcAutorestart.kolejnych == 1 &&
              rtcAutorestart.przyczyna == diag::PRZYCZYNA_MILCZY && rtcAutorestart.bezDanychS >= 44 && rtcAutorestart.bezDanychS <= 46 &&
              rtcAutorestart.bladEtap == 'c' && rtcAutorestart.bladNumer == 0,
          "pamiec RTC: zapisane, ze to samoczynny restart nr 1, przyczyna, czas bez danych i ostatni blad (limit czasu odpowiedzi)");
#else
  sprawdz(false, "pamiec RTC: zapisane, ze to samoczynny restart nr 1, przyczyna i czas bez danych");
#endif
}

// --- 13 --------------------------------------------------------------------
// Panel wlaczony bez centrali w zasiegu (np. centrala wylaczona).
void scenariuszAutorestartBrakWifi() {
  setup();
  const unsigned long start = millis();
  info("setup() trwal %lu ms (czekanie na WiFi)", start);
  biegnij(2000);
  info("naglowek 2 s po starcie petli: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(znacznikNaglowka().rfind("BRAK WIFI", 0) == 0, "naglowek: \"BRAK WIFI <sekundy> s\"");
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=dane_nieaktualne", "przyczyna=wifi"), "log: dane_nieaktualne przyczyna=wifi");
  g_atrapa.zglosRozlaczenie(201);   // radio: sieci centrali nie ma w eterze
  biegnij(39000);
  sprawdz(logMa("tag=WIFI", "zdarzenie=rozlaczono", "kod=201 nazwa=NO_AP_FOUND"), "log: kod rozlaczenia zgloszony przez radio (201 = NO_AP_FOUND)");
  sprawdz(!logMa("zdarzenie=wymuszam_polaczenie"), "bez WiFi nie ma czego \"wymuszac\" - dziala zwykle ponawianie polaczenia");
  sprawdz(g_atrapa.restarty == 0, "przez pierwsze 41 s pracy petli panel sie nie restartuje");
  sprawdz(znacznikNaglowka().rfind("RESTART ZA ", 0) == 0 && znacznikNaglowka().find(": BRAK WIFI") != std::string::npos,
          "ostatnie 10 s: \"RESTART ZA <sekundy> s: BRAK WIFI\"");
  unsigned long restartPo = 0;
  for (int i = 0; i < 100 && restartPo == 0; i++) {
    biegnij(100);
    if (g_atrapa.restarty > 0) restartPo = millis() - start;
  }
  info("ESP.restart() po %lu ms pracy petli", restartPo);
  info("%s", liniaLogu("zdarzenie=autorestart").c_str());
  sprawdz(restartPo >= 44000 && restartPo <= 46500, "restart po 45 s pracy petli bez danych");
  sprawdz(logMa("zdarzenie=autorestart", "przyczyna=wifi", "rozl_kod=201 rozl_nazwa=NO_AP_FOUND"), "log: autorestart przyczyna=wifi z kodem rozlaczenia");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog zadania nie zadzialal");
}

// --- 14 --------------------------------------------------------------------
// Start PO samoczynnym restarcie: panel mowi centrali, dlaczego sie
// zrestartowal, a po pierwszym poprawnym statusie liczy restarty od nowa.
void scenariuszStartPoAutorestarcie() {
#ifdef DIAG_MA_RATUNEK
  if (!MA_RATUNEK) { sprawdz(false, "firmware ma pamiec autorestartu"); return; }
  pamiecPoAutorestarcie(1, diag::PRZYCZYNA_WIFI, 201);
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(3000);
  info("%s", liniaLogu("zdarzenie=start_po_autorestarcie").c_str());
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=start_po_autorestarcie", "zglaszam_centrali=auto_wifi_r201_n1_t45_h61_b31_en118"),
          "log: start_po_autorestarcie z tokenem dla centrali");
  {
    const Centrala c = kopia(0);
    for (const std::string& powod : c.resetDiag) info("centrala pisze: tag=RESET-DIAG ... nietypowy_restart_panelu powod=%s", powod.c_str());
    sprawdz(c.resetDiag.size() == 1 && c.resetDiag[0] == "auto_wifi_r201_n1_t45_h61_b31_en118",
            "centrala dostaje reset_powod=auto_wifi_r201_n1_t45_h61_b31_en118 i pisze o nim jedna linie tag=RESET-DIAG");
    info("pozniejsze zapytania: %s", c.ostatniStatusSciezka.c_str());
    sprawdz(c.ostatniStatusSciezka == "/api/status?panel_fw=" WERSJA_FW "&reset_powod=sw&panel_obraz=" OBRAZ_FW && logMa("tag=PANEL", "zdarzenie=autorestart_zgloszony"),
            "po pierwszej odpowiedzi centrali panel zglasza dalej zwykle reset_powod=sw");
  }
  sprawdz(ekranMa("55°C"), "kafelki pokazuja dane");
  sprawdz(rtcAutorestart.wazna() && rtcAutorestart.oczekuje == 0 && rtcAutorestart.kolejnych == 1 && rtcAutorestart.lacznie == 1 &&
              rtcAutorestart.zgloszonyNr == 1,
          "po pierwszych poprawnych statusach licznik restartow z rzedu jeszcze sie nie zeruje; zgloszenie odnotowane w pamieci RTC");
  biegnij(30000);
  sprawdz(logMa("tag=PANEL fw=", "autorestartow=1"), "linia tag=PANEL: autorestartow=1 (od wlaczenia zasilania)");
  // Centrala restartuje sie (zapomina, co panel zglaszal) - nie moze oglosic
  // tego samego restartu panelu drugi raz.
  ustaw(0, [](Centrala& c) { c.ostatniPowodRestartu.clear(); });
  biegnij(95000);
  sprawdz(kopia(0).resetDiag.size() == 1, "po restarcie centrali ten sam restart panelu nie jest oglaszany drugi raz");
  sprawdz(rtcAutorestart.wazna() && rtcAutorestart.kolejnych == 0 && rtcAutorestart.lacznie == 1 && rtcAutorestart.seria == 1 &&
              logMa("tag=PANEL", "zdarzenie=autorestart_licznik_wyzerowany", "z_rzedu=1->0 w_serii=1->1"),
          "po 2 minutach nieprzerwanie poprawnych danych licznik restartow z rzedu wraca do zera (seria trwa dalej)");
  sprawdz(g_atrapa.restarty == 0, "przy dzialajacej centrali kolejnego restartu nie ma");
#else
  sprawdz(false, "firmware ma pamiec autorestartu");
#endif
}

// --- 14b -------------------------------------------------------------------
// Lacznosc rwie sie raz za razem: to juz 5. samoczynny restart w serii, a o 3.
// centrala wie. Tego restartu panel nie zglasza (zglaszalby dopiero 6.) -
// inaczej centrala wysylalaby wiadomosc po kazdym.
void scenariuszSeriaRestartow() {
#ifdef DIAG_MA_RATUNEK
  if (!MA_RATUNEK) { sprawdz(false, "firmware ma pamiec autorestartu"); return; }
  pamiecPoAutorestarcie(1, diag::PRZYCZYNA_MILCZY, 8);
  rtcAutorestart.seria = 5;
  rtcAutorestart.zgloszonyNr = 3;
  rtcAutorestart.lacznie = 5;
  rtcAutorestart.zapieczetuj();
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(6000);
  info("%s", liniaLogu("zdarzenie=start_po_autorestarcie").c_str());
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=start_po_autorestarcie", "w_serii=5 zgloszony_nr=3") && logMa("zglaszam_centrali=sw"),
          "log panelu: start po 5. restarcie w serii, centrali idzie zwykle sw");
  {
    const Centrala c = kopia(0);
    info("zapytanie, ktore dostala centrala: %s", c.ostatniStatusSciezka.c_str());
    sprawdz(c.nStatus >= 2 && c.resetDiag.empty() && c.ostatniStatusSciezka == "/api/status?panel_fw=" WERSJA_FW "&reset_powod=sw&panel_obraz=" OBRAZ_FW,
            "centrala nie pisze o tym restarcie i nie wysyla wiadomosci");
  }
  sprawdz(ekranMa("55°C"), "kafelki pokazuja dane");
  sprawdz(rtcAutorestart.wazna() && rtcAutorestart.seria == 5 && rtcAutorestart.zgloszonyNr == 3, "pamiec RTC: seria 5, zgloszony nadal 3.");
  sprawdz(diag::zglosicRestart(6, 3) && !diag::zglosicRestart(5, 3) && !diag::zglosicRestart(4, 3), "nastepny zglaszany bedzie 6. restart serii");
#else
  sprawdz(false, "firmware ma pamiec autorestartu");
#endif
}

// --- 15 --------------------------------------------------------------------
// Drugi samoczynny restart z rzedu (centrala nadal nieobecna): prog rosnie
// z 45 s do 90 s, zeby panel nie restartowal sie w kolko.
void scenariuszAutorestartKolejny() {
#ifdef DIAG_MA_RATUNEK
  if (!MA_RATUNEK) { sprawdz(false, "firmware ma pamiec autorestartu"); return; }
  pamiecPoAutorestarcie(1, diag::PRZYCZYNA_WIFI, 201);
  setup();
  const unsigned long start = millis();
  biegnij(60000);
  info("naglowek po 60 s: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(g_atrapa.restarty == 0, "po pierwszym samoczynnym restarcie panel nie restartuje sie ponownie po 45 s (ani po 60 s)");
  sprawdz(znacznikNaglowka().rfind("BRAK WIFI", 0) == 0, "naglowek: \"BRAK WIFI <sekundy> s\"");
  unsigned long restartPo = 0;
  for (int i = 0; i < 400 && restartPo == 0; i++) {
    biegnij(100);
    if (g_atrapa.restarty > 0) restartPo = millis() - start;
  }
  info("drugi restart po %lu ms pracy petli", restartPo);
  sprawdz(restartPo >= 89000 && restartPo <= 91500, "drugi restart dopiero po 90 s");
  sprawdz(rtcAutorestart.wazna() && rtcAutorestart.oczekuje == 1 && rtcAutorestart.kolejnych == 2 && rtcAutorestart.lacznie == 2,
          "pamiec RTC: to juz drugi restart z rzedu (nastepny prog: 3 min)");
  sprawdz(logMa("zdarzenie=autorestart", "nr_z_rzedu=2", "przyczyna=wifi"), "log: autorestart nr_z_rzedu=2");
#else
  sprawdz(false, "firmware ma pamiec autorestartu");
#endif
}

// --- 15b -------------------------------------------------------------------
// [v1.4.2 C4] Polecenia z dotyku nie gina. Centrala odpowiada na POST po
// 300 ms czasu plytki (prawdziwa: 100-400 ms); uzytkownik klika "+" co 100 ms
// albo trzyma przycisk. Do v1.4.1 kazde dotkniecie w trakcie POST-a szlo
// do kosza ("poprzednia komenda jeszcze w toku, pomijam").
static lv_obj_t* ekranZTytulem(const char* tytul) {
  lv_disp_t* d = lv_disp_get_default();
  if (d == nullptr) return nullptr;
  for (uint32_t i = 0; i < d->screen_cnt; i++)
    if (znajdzEtykiete(d->screens[i], tytul) != nullptr) return d->screens[i];
  return nullptr;
}
// Przycisk (-/+) w wierszu ekranu ustawien: wiersz = rodzic etykiety `etykieta`,
// przycisk = dziecko wiersza, ktorego etykieta to `symbol` (LV_SYMBOL_PLUS/MINUS).
static lv_obj_t* przyciskWiersza(lv_obj_t* ekran, const char* etykieta, const char* symbol) {
  lv_obj_t* e = znajdzEtykiete(ekran, etykieta);
  if (e == nullptr) return nullptr;
  lv_obj_t* wiersz = lv_obj_get_parent(e);
  for (uint32_t i = 0; i < lv_obj_get_child_cnt(wiersz); i++) {
    lv_obj_t* d = lv_obj_get_child(wiersz, (int32_t)i);
    for (uint32_t j = 0; j < lv_obj_get_child_cnt(d); j++) {
      lv_obj_t* l = lv_obj_get_child(d, (int32_t)j);
      if (lv_obj_check_type(l, &lv_label_class) && strcmp(lv_label_get_text(l), symbol) == 0) return d;
    }
  }
  return nullptr;
}
// Wartosc w wierszu: etykieta w tym samym wierszu, ktora nie jest nazwa pola ani symbolem przycisku.
static std::string wartoscWiersza(lv_obj_t* ekran, const char* etykieta) {
  lv_obj_t* e = znajdzEtykiete(ekran, etykieta);
  if (e == nullptr) return "(brak)";
  lv_obj_t* wiersz = lv_obj_get_parent(e);
  for (uint32_t i = 0; i < lv_obj_get_child_cnt(wiersz); i++) {
    lv_obj_t* d = lv_obj_get_child(wiersz, (int32_t)i);
    if (d != e && lv_obj_check_type(d, &lv_label_class)) return lv_label_get_text(d);
  }
  return "(brak)";
}
static int postowZPolem(const Centrala& c, const char* pole) {
  int n = 0;
  const std::string klucz = std::string("pole=") + pole + "&";
  for (const std::string& t : c.posty) if (t.rfind(klucz, 0) == 0) n++;
  return n;
}
void scenariuszPoleceniaNieGina() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  ustaw(0, [](Centrala& c) { c.postOpoznienieMs = 300; });
  setup();
  biegnij(6000);
  lv_obj_t* pulpit = lv_scr_act();
  lv_obj_t* ekran = ekranZTytulem("USTAWIENIA POMPY");
  sprawdz(ekran != nullptr, "jest ekran USTAWIENIA POMPY");
  if (ekran == nullptr) return;
  { LiczFirmware licz; lv_scr_load(ekran); }
  biegnij(6000);   // okresowy GET ustawien wypelnia wiersze
  info("Czas ON przed: %s, Czas OFF przed: %s", wartoscWiersza(ekran, "Czas ON").c_str(), wartoscWiersza(ekran, "Czas OFF").c_str());
  sprawdz(wartoscWiersza(ekran, "Czas ON") == "5" && wartoscWiersza(ekran, "Czas OFF") == "10", "ekran pokazuje wartosci centrali (5 / 10)");
  lv_obj_t* plusOn = przyciskWiersza(ekran, "Czas ON", LV_SYMBOL_PLUS);
  lv_obj_t* plusOff = przyciskWiersza(ekran, "Czas OFF", LV_SYMBOL_PLUS);
  sprawdz(plusOn != nullptr && plusOff != nullptr, "wiersze maja przyciski +");
  if (plusOn == nullptr || plusOff == nullptr) return;

  // 1) Piec szybkich klikniec "+" (co 100 ms) przy POST-cie trwajacym 300 ms.
  size_t od = g_atrapa.serial.size();
  int postowPrzed = kopia(0).nPost;
  for (int i = 0; i < 5; i++) {
    { LiczFirmware licz; lv_event_send(plusOn, LV_EVENT_CLICKED, nullptr); }
    biegnij(100);
  }
  sprawdz(wartoscWiersza(ekran, "Czas ON") == "10", "od razu po kliknieciach ekran pokazuje 10");
  biegnij(3000);
  {
    const Centrala c = kopia(0);
    info("POST-ow po 5 kliknieciach: %d; ostatni: \"%s\"; centrala ma czasOn=%ld", c.nPost - postowPrzed,
         c.posty.empty() ? "" : c.posty.back().c_str(), c.ustawieniaZapisane.count("czasOn") ? c.ustawieniaZapisane.at("czasOn") : -1L);
    sprawdz(c.ustawieniaZapisane.count("czasOn") == 1 && c.ustawieniaZapisane.at("czasOn") == 10, "centrala dostala koncowa wartosc 10 (do v1.4.1: 7 - co drugie klikniecie ginelo)");
    sprawdz(c.nPost - postowPrzed == 2 && postowZPolem(c, "czasOn") == 2, "dwa POST-y: pierwsze klikniecie od razu, reszta scalona w jedno");
    sprawdz(wartoscWiersza(ekran, "Czas ON") == "10", "po odswiezeniu z centrali ekran nadal pokazuje 10");
    sprawdz(!logMa("jeszcze w toku, pomijam", "", "", od), "zadne polecenie nie zostalo pominiete");
  }

  // 2) Przytrzymany "+" na Czas OFF: 20 powtorzen co 100 ms (10 -> 30).
  od = g_atrapa.serial.size();
  postowPrzed = kopia(0).nPost;
  for (int i = 0; i < 20; i++) {
    { LiczFirmware licz; lv_event_send(plusOff, LV_EVENT_LONG_PRESSED_REPEAT, nullptr); }
    biegnij(100);
  }
  sprawdz(wartoscWiersza(ekran, "Czas OFF") == "30", "w trakcie przytrzymania ekran idzie za palcem (30)");
  biegnij(3000);
  {
    const Centrala c = kopia(0);
    info("POST-ow po przytrzymaniu (20 krokow): %d; centrala ma czasOff=%ld", c.nPost - postowPrzed,
         c.ustawieniaZapisane.count("czasOff") ? c.ustawieniaZapisane.at("czasOff") : -1L);
    sprawdz(c.ustawieniaZapisane.count("czasOff") == 1 && c.ustawieniaZapisane.at("czasOff") == 30, "centrala ma koncowa wartosc 30");
    sprawdz(c.nPost - postowPrzed >= 1 && c.nPost - postowPrzed <= 3, "przytrzymanie = najwyzej 3 POST-y, nie 20");
    sprawdz(wartoscWiersza(ekran, "Czas OFF") == "30", "ekran po odswiezeniu: 30");
  }

  // 3) GET ustawien wystartowany w trakcie polecenia niesie stara wartosc -
  //    pole w locie zostaje z ekranu, reszta pol jest przyjmowana.
  od = g_atrapa.serial.size();
  { LiczFirmware licz; lv_event_send(plusOn, LV_EVENT_CLICKED, nullptr); }   // czasOn 10 -> 11, POST trwa 300 ms
  pobierzUstawienia();                                                         // GET startuje zaraz po nim
  biegnij(150);
  sprawdz(wartoscWiersza(ekran, "Czas ON") == "11", "odpowiedz GET-a sprzed konca polecenia nie cofa ekranu do 10");
  sprawdz(logMa("tag=KOMENDA zdarzenie=stara_wartosc_pominieta", "pola=czasOn", "", od), "log: stara_wartosc_pominieta pola=czasOn");
  biegnij(3000);
  sprawdz(wartoscWiersza(ekran, "Czas ON") == "11" && kopia(0).ustawieniaZapisane.at("czasOn") == 11, "po poleceniu obie strony maja 11");

  // 4) Centrala odrzuca polecenie: pasek bledu z powodem, ekran wraca do
  //    wartosci centrali.
  od = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.postBlad = "tryb serwa nie jest reczny"; c.postOpoznienieMs = 0; });
  { LiczFirmware licz; lv_event_send(plusOn, LV_EVENT_CLICKED, nullptr); }   // 11 -> 12 na ekranie
  biegnij(1000);
  info("pasek bledu: \"%s\"", lvgl_dashboard_poc_blad_polecenia_tekst());
  sprawdz(std::string(lvgl_dashboard_poc_blad_polecenia_tekst()) == "ODRZUCONE: tryb serwa nie jest reczny", "ekran: pasek \"ODRZUCONE: tryb serwa nie jest reczny\"");
  sprawdz(logMa("tag=KOMENDA lvl=WARN zdarzenie=polecenie_nieudane", "pole=czasOn", "powod=odrzucone", od), "log: polecenie_nieudane powod=odrzucone");
  sprawdz(wartoscWiersza(ekran, "Czas ON") == "11", "ekran wraca do wartosci centrali (11)");
  biegnij(3000);
  sprawdz(std::string(lvgl_dashboard_poc_blad_polecenia_tekst()).empty(), "pasek znika po 3 s");

  // 5) Centrala nie odpowiada na POST: pasek "POLECENIE NIE DOSZLO DO CENTRALI".
  od = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.postBlad.clear(); c.trybPost = TRYB_MILCZY; });
  { LiczFirmware licz; lv_event_send(plusOff, LV_EVENT_CLICKED, nullptr); }
  biegnij(3000);
  sprawdz(std::string(lvgl_dashboard_poc_blad_polecenia_tekst()).empty() && logMa("zdarzenie=ponowienie", "pole=czasOff", "", od),
          "[v1.5.5] po 3 s jeszcze bez paska - polecenie jest ponawiane");
  biegnij(4600);   // 3 proby po 2 s + 2 odstepy 0,7 s = 7,4 s (ekran ustawien sam zamyka sie po 13,5 s bez dotyku - nie przeciagac)
  info("pasek bledu: \"%s\"", lvgl_dashboard_poc_blad_polecenia_tekst());
  sprawdz(std::string(lvgl_dashboard_poc_blad_polecenia_tekst()) == "POLECENIE NIE DOSZŁO DO CENTRALI", "ekran: pasek \"POLECENIE NIE DOSZLO DO CENTRALI\"");
  sprawdz(logMa("zdarzenie=polecenie_nieudane", "pole=czasOff", "powod=brak_odpowiedzi prob=3", od) && ileLinii("[KOMENDA] POST nieudany", "", "", od) == 3,
          "log: polecenie_nieudane powod=brak_odpowiedzi prob=3 (trzy linie POST nieudany)");
  zrzutEkranu("1_pasek_bledu");
  ustaw(0, [](Centrala& c) { c.trybPost = TRYB_OK; });
  biegnij(1000);
  { LiczFirmware licz; lv_scr_load(pulpit); }
  biegnij(3000);
  sprawdz(ekranMa("55°C"), "pulpit dziala dalej");
}

// --- 15c -------------------------------------------------------------------
// [v1.4.2 B6] Centrala wylaczona na dlugo (np. na noc). Do v1.4.1 panel po
// trzech szybkich restartach restartowal sie dalej co 5 min - przez noc ok.
// 100 razy. Teraz: czwarty restart dopiero po 6 h, a w miedzyczasie zwykle
// ponawianie polaczenia (i, przy milczacej centrali, wymuszanie co 30 s).
void scenariuszBezCentraliDlugo() {
#ifdef DIAG_MA_RATUNEK
  if (!MA_RATUNEK) { sprawdz(false, "firmware ma pamiec autorestartu"); return; }
  // Po trzech samoczynnych restartach (45 s, 90 s, 3 min) - sieci centrali nie ma.
  pamiecPoAutorestarcie(3, diag::PRZYCZYNA_WIFI, 201);
  setup();
  size_t od = g_atrapa.serial.size();
  biegnij(20UL * 60UL * 1000UL);   // 20 minut
  info("naglowek po 20 min bez centrali: \"%s\"", znacznikNaglowka().c_str());
  info("prob polaczenia WiFi w 20 min: %d", ileLinii("zdarzenie=reconnect_probe", "", "", od));
  sprawdz(g_atrapa.restarty == 0, "po trzech restartach z rzedu panel NIE restartuje sie czwarty raz po 5 min (ani w 20 min)");
  sprawdz(znacznikNaglowka().rfind("BRAK WIFI ", 0) == 0 && znacznikNaglowka().find(" min") != std::string::npos && znacznikNaglowka().find(" s") == std::string::npos,
          "naglowek liczy minuty: \"BRAK WIFI 20 min\", nie \"1200 s\"");
  sprawdz(ileLinii("zdarzenie=reconnect_probe", "", "", od) >= 30, "panel probuje polaczyc sie z siecia centrali dalej (co <= 30 s)");
  // Centrala wraca.
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  od = g_atrapa.serial.size();
  biegnij(60000);
  sprawdz(ekranMa("55°C") && logMa("zdarzenie=dane_wrocily", "", "", od), "najdalej minute po powrocie centrali kafelki pokazuja dane - bez restartu");
  sprawdz(g_atrapa.restarty == 0, "nadal bez restartu");
#else
  sprawdz(false, "firmware ma pamiec autorestartu");
#endif
}

// --- 15d -------------------------------------------------------------------
// [v1.4.2 B6] To samo, gdy WiFi jest, a centrala milczy (np. zawieszony
// serwer WWW centrali): bez czwartego restartu, za to wymuszone ponowne
// laczenie co 30 s (Ratunek::PROG_PONOWIENIA_MS).
void scenariuszCentralaMilczyDlugo() {
#ifdef DIAG_MA_RATUNEK
  if (!MA_RATUNEK) { sprawdz(false, "firmware ma pamiec autorestartu"); return; }
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; c.trybUstawienia = TRYB_MILCZY; });
  pamiecPoAutorestarcie(3, diag::PRZYCZYNA_MILCZY, 0);
  setup();
  size_t od = g_atrapa.serial.size();
  biegnij(5UL * 60UL * 1000UL);   // 5 minut
  const int wymuszen = ileLinii("zdarzenie=wymuszam_polaczenie", "", "", od);
  info("naglowek po 5 min milczenia: \"%s\"; wymuszen polaczenia: %d", znacznikNaglowka().c_str(), wymuszen);
  sprawdz(g_atrapa.restarty == 0, "milczaca centrala: tez bez czwartego restartu");
  sprawdz(wymuszen >= 9 && wymuszen <= 12, "po dwoch szybkich wymuszeniach (12 s, 24 s) kolejne co 30 s (w 5 min: 11)");
  sprawdz(znacznikNaglowka().rfind("CENTRALA MILCZY ", 0) == 0 && znacznikNaglowka().find(" min") != std::string::npos, "naglowek: \"CENTRALA MILCZY <n> min\"");
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_OK; c.trybUstawienia = TRYB_OK; });
  od = g_atrapa.serial.size();
  biegnij(45000);
  sprawdz(ekranMa("55°C") && logMa("zdarzenie=dane_wrocily", "", "", od), "gdy centrala znow odpowiada: dane wracaja bez restartu");
#else
  sprawdz(false, "firmware ma pamiec autorestartu");
#endif
}

// --- 15e -------------------------------------------------------------------
// [v1.4.3 B4] Ustawienia pobierane wtedy, gdy sa potrzebne. Do v1.4.2 panel
// pytal o /api/ustawienia-get co 5 s bez przerwy (12 z 42 polaczen na
// minute), choc wartosci ogladal tylko ekran ustawien. Teraz: w tle co 60 s,
// na ekranie ustawien co 5 s i od razu przy otwarciu; tryb pompy i serwa
// pulpit bierze ze statusu (co 2 s), wiec zmiana z telefonu jest widoczna
// od razu.
void scenariuszUstawieniaNaZadanie() {
  if (&trybWyboru == nullptr) { sprawdz(false, "firmware ma zmienna trybWyboru"); return; }
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  biegnij(5000);
  // 1) Dwie minuty na pulpicie.
  int u0 = kopia(0).nUstawienia, s0 = kopia(0).nStatus;
  biegnij(120000);
  int ustawien = kopia(0).nUstawienia - u0, statusow = kopia(0).nStatus - s0;
  info("2 min na pulpicie: %d odczytow statusu, %d odczytow ustawien (do v1.4.2: 24)", statusow, ustawien);
  sprawdz(statusow >= 58 && statusow <= 62, "status dalej co 2 s");
  sprawdz(ustawien == 2, "ustawienia w tle co 60 s: 2 odczyty na 2 minuty");
  // 2) Zmiana trybu pompy i serwa "z telefonu": widoczna w panelu w 2-3 s,
  //    bez czekania na odczyt ustawien.
  sprawdz(trybWyboru == 1 && trybSerwaWartosc == 1, "przed zmiana: tryb pompy 1, tryb serwa 1");
  ustaw(0, [](Centrala& c) { c.ustawieniaZapisane["wybor"] = 3; c.ustawieniaZapisane["trybSerwa"] = 2; });
  biegnij(3000);
  info("3 s po zmianie w centrali: panel zna tryb pompy %ld, tryb serwa %ld", trybWyboru, trybSerwaWartosc);
  sprawdz(trybWyboru == 3 && trybSerwaWartosc == 2, "tryb pompy i serwa docieraja ze statusu w 3 s (nie dopiero z ustawien po 60 s)");
  // 3) Otwarcie ekranu ustawien pompy: odczyt od razu, potem co 5 s, zmiana
  //    liczby "z telefonu" widoczna w 5 s.
  lv_obj_t* pulpit = lv_scr_act();
  lv_obj_t* ekran = ekranZTytulem("USTAWIENIA POMPY");
  sprawdz(ekran != nullptr, "jest ekran USTAWIENIA POMPY");
  if (ekran == nullptr) return;
  u0 = kopia(0).nUstawienia;
  { LiczFirmware licz; lv_scr_load(ekran); }
  biegnij(300);
  sprawdz(kopia(0).nUstawienia - u0 == 1, "otwarcie ekranu ustawien = odczyt ustawien od razu (w 300 ms)");
  biegnij(2000);
  sprawdz(wartoscWiersza(ekran, "Czas ON") == "5", "ekran pokazuje wartosc centrali (5)");
  ustaw(0, [](Centrala& c) { c.ustawieniaZapisane["czasOn"] = 8; });
  biegnij(5500);
  sprawdz(wartoscWiersza(ekran, "Czas ON") == "8", "zmiana z telefonu widoczna na otwartym ekranie w 5 s (8)");
  u0 = kopia(0).nUstawienia;
  biegnij(60000);
  ustawien = kopia(0).nUstawienia - u0;
  info("minuta na ekranie ustawien: %d odczytow ustawien", ustawien);
  sprawdz(ustawien == 12, "na ekranie ustawien: co 5 s (12 na minute, jak do v1.4.2)");
  // 4) Wlasne polecenie na ekranie: odczyt po poleceniu bez zmian.
  lv_obj_t* plusOn = przyciskWiersza(ekran, "Czas ON", LV_SYMBOL_PLUS);
  sprawdz(plusOn != nullptr, "wiersz Czas ON ma przycisk +");
  if (plusOn != nullptr) {
    u0 = kopia(0).nUstawienia;
    { LiczFirmware licz; lv_event_send(plusOn, LV_EVENT_CLICKED, nullptr); }
    biegnij(1500);
    sprawdz(kopia(0).ustawieniaZapisane.at("czasOn") == 9 && kopia(0).nUstawienia - u0 >= 1, "po wlasnym poleceniu (9): odczyt ustawien od razu");
  }
  // 5) Powrot na pulpit: znow co 60 s.
  { LiczFirmware licz; lv_scr_load(pulpit); }
  biegnij(1000);
  u0 = kopia(0).nUstawienia;
  biegnij(120000);
  ustawien = kopia(0).nUstawienia - u0;
  info("2 min po powrocie na pulpit: %d odczytow ustawien", ustawien);
  sprawdz(ustawien == 2, "po powrocie na pulpit: znow 2 na 2 minuty");
  sprawdz(g_atrapa.restarty == 0 && g_atrapa.wdtZadzialal == 0, "bez restartu i watchdoga");
}

// --- 16 --------------------------------------------------------------------
// Restart po udanej aktualizacji OTA panelu (tez ESP.restart(), ale nie z
// braku danych) oraz przypadkowe wartosci w pamieci RTC po wlaczeniu
// zasilania - w obu przypadkach centrala ma dostac zwykly powod startu.
void scenariuszRestartPoOta() {
#ifdef DIAG_MA_RATUNEK
  if (!MA_RATUNEK) { sprawdz(false, "firmware ma pamiec autorestartu"); return; }
  memset(&rtcAutorestart, 0xA5, sizeof(rtcAutorestart));   // "smieci" po wlaczeniu zasilania
  g_atrapa.powodResetu = 3;                                // ESP_RST_SW, np. po OTA
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(3000);
  info("zapytanie, ktore dostala centrala: %s", kopia(0).ostatniStatusSciezka.c_str());
  sprawdz(kopia(0).ostatniStatusSciezka == "/api/status?panel_fw=" WERSJA_FW "&reset_powod=sw&panel_obraz=" OBRAZ_FW, "restart programowy bez znacznika autorestartu: reset_powod=sw, jak dotad");
  sprawdz(!logMa("zdarzenie=start_po_autorestarcie"), "log: brak wpisu start_po_autorestarcie");
  sprawdz(rtcAutorestart.wazna() && rtcAutorestart.oczekuje == 0 && rtcAutorestart.kolejnych == 0 && rtcAutorestart.lacznie == 0,
          "przypadkowe wartosci w pamieci RTC zostaly rozpoznane i wyczyszczone");
#else
  sprawdz(false, "firmware ma pamiec autorestartu");
#endif
}

// --- 17 --------------------------------------------------------------------
// Centrala odpowiada, ale stale nieczytelnie. Ponowne polaczenie WiFi nic tu
// nie da, wiec panel go nie wymusza; restart po 45 s - tak (gdyby przyczyna
// lezala w panelu, np. brak pamieci, restart ja usuwa).
void scenariuszZlaOdpowiedzDlugo() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(6000);
  size_t od = g_atrapa.serial.size();
  const unsigned long start = millis();
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_HTTP500; });
  biegnij(20000);
  info("naglowek po 20 s: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(znacznikNaglowka().rfind("ZŁA ODPOWIEDŹ", 0) == 0, "naglowek: \"ZLA ODPOWIEDZ <sekundy> s\"");
  sprawdz(logMa("zdarzenie=dane_nieaktualne", "przyczyna=odp", "", od), "log: dane_nieaktualne przyczyna=odp");
  unsigned long restartPo = 0;
  for (int i = 0; i < 300 && restartPo == 0; i++) {
    biegnij(100);
    if (g_atrapa.restarty > 0) restartPo = millis() - start;
  }
  info("ESP.restart() po %lu ms nieczytelnych odpowiedzi", restartPo);
  sprawdz(!logMa("zdarzenie=wymuszam_polaczenie", "", "", od) && g_atrapa.liczbaDisconnect == 0, "WiFi nie jest rozlaczane - siec dziala");
  sprawdz(restartPo >= 42000 && restartPo <= 46500 && logMa("zdarzenie=autorestart", "przyczyna=odp", "", od), "restart po ok. 45 s, przyczyna=odp");
#ifdef DIAG_MA_RATUNEK
  char token[diag::TOKEN_AUTORESTARTU_MAKS] = "";
  if (MA_RATUNEK) diag::tokenAutorestartu(token, sizeof(token), rtcAutorestart);
  info("token, ktory panel zglosi centrali po starcie: %s", token);
  sprawdz(std::string(token) == "auto_odp_r0_n1_t45_h50_b39_eo500", "token dla centrali: przyczyna odp, ostatni blad o500 (kod HTTP 500)");
#else
  sprawdz(false, "token dla centrali: przyczyna odp, ostatni blad o500 (kod HTTP 500)");
#endif
}

// Czy brzeczyk gra wzorzec alarmu: w ciagu 1,2 s czestotliwosc zmienia sie
// i w kazdej chwili jest niezerowa (alarm przegrzania: 1200/1600 Hz bez przerw).
// [v1.5.20] Brzeczyk na plytce jest pasywny (BRZECZYK_AKTYWNY 0) - wzorce bez zmian.
bool brzeczykGraPrzegrzanie() {
  const int przed = g_atrapa.zmianTonu;
  bool caly_czas = true;
  for (int i = 0; i < 12; i++) {
    biegnij(100);
    if (g_atrapa.tonHz != 1200 && g_atrapa.tonHz != 1600) caly_czas = false;
  }
  return caly_czas && g_atrapa.zmianTonu > przed;
}

// --- 17a -------------------------------------------------------------------
// Centrala odpowiada nieczytelnie mimo dwoch samoczynnych restartow z rzedu:
// trzeciego nie ma (nic by nie dal, a kazdy konczylby sie wiadomoscia z
// centrali). Gdy przyczyna sie zmienia (centrala milknie), restart wraca.
void scenariuszZlaOdpowiedzBezKonca() {
#ifdef DIAG_MA_RATUNEK
  if (!MA_RATUNEK) { sprawdz(false, "firmware ma pamiec autorestartu"); return; }
  pamiecPoAutorestarcie(2, diag::PRZYCZYNA_ODPOWIEDZ, 0);
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_HTTP500; });
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(200000);   // prog dla trzeciego restartu to 3 min
  info("naglowek po 200 s: \"%s\"", znacznikNaglowka().c_str());
  info("%s", liniaLogu("zdarzenie=autorestart_pominiety").c_str());
  sprawdz(g_atrapa.restarty == 0, "trzeciego restartu z rzedu przy nieczytelnych odpowiedziach nie ma");
  sprawdz(ileLinii("zdarzenie=autorestart_pominiety") == 1 && logMa("zdarzenie=autorestart_pominiety", "przyczyna=odp", "nr_z_rzedu=2"),
          "log: autorestart_pominiety - raz");
  sprawdz(znacznikNaglowka().rfind("ZŁA ODPOWIEDŹ ", 0) == 0, "naglowek: \"ZLA ODPOWIEDZ <sekundy> s\", bez odliczania do restartu");
  sprawdz(g_atrapa.liczbaDisconnect == 0, "WiFi nie jest rozlaczane");

  printf("  centrala przestaje odpowiadac w ogole:\n");
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; });
  unsigned long restartPo = 0;
  const unsigned long start = millis();
  for (int i = 0; i < 100 && restartPo == 0; i++) {
    biegnij(100);
    if (g_atrapa.restarty > 0) restartPo = millis() - start;
  }
  info("ESP.restart() po %lu ms od zmiany przyczyny", restartPo);
  sprawdz(restartPo > 0 && restartPo <= 5000 && logMa("zdarzenie=autorestart", "przyczyna=milczy", "nr_z_rzedu=3"),
          "przyczyna zmienila sie na \"centrala milczy\": restart nastepuje od razu");
#else
  sprawdz(false, "firmware ma pamiec autorestartu");
#endif
}

// --- 17b -------------------------------------------------------------------
// Przycisk WYCISZ: cisza od razu; wyciszenie konczy sie razem z alarmem
// (v1.2.0: raz wyciszony typ alarmu zostawal niemy az do restartu panelu).
void scenariuszWyciszAlarm() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustaw(0, centralaJakWLogu1112);
  setup();
  biegnij(4000);
  sprawdz(ekranMa("PRZEGRZANIE") && brzeczykGraPrzegrzanie(), "alarm przegrzania: ekran alarmu i dzwiek");
  sprawdz(kliknij("WYCISZ"), "przycisk WYCISZ");
  biegnij(50);
  sprawdz(g_atrapa.tonHz == 0, "WYCISZ: cisza od razu");
  biegnij(6000);
  sprawdz(g_atrapa.tonHz == 0, "alarm trwa dalej: cisza zostaje");

  printf("  alarm ustepuje i po chwili wraca:\n");
  ustaw(0, [](Centrala& c) { c.alarmOgrzewanie = false; c.tOgrz = 70.0; });
  biegnij(5000);
  sprawdz(!ekranMa("PRZEGRZANIE") && ekranMa("70°C") && g_atrapa.tonHz == 0, "alarm ustapil: ekran alarmu znika, cisza");
  ustaw(0, [](Centrala& c) { c.alarmOgrzewanie = true; c.tOgrz = 135.0; });
  biegnij(4000);
  sprawdz(ekranMa("PRZEGRZANIE"), "alarm wrocil: ekran alarmu");
  sprawdz(brzeczykGraPrzegrzanie(), "nowe wystapienie alarmu znow gra (wyciszenie skonczylo sie razem z poprzednim)");
}

// --- 18 --------------------------------------------------------------------
// Alarm przegrzania trwa, centrala znika. Do v1.2.0 panel "zamrazal" ostatni
// znany stan alarmu. Samoczynny restart nie moze tego po cichu skasowac:
// stan alarmu (razem z WYCISZ i ZAMKNIJ) ma pojechac przez restart.
void scenariuszAutorestartPrzyAlarmie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustaw(0, centralaJakWLogu1112);
  setup();
  biegnij(4000);
  sprawdz(ekranMa("PRZEGRZANIE"), "alarm przegrzania: ekran alarmu");
  info("ekran alarmu, linia nad przyciskami: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(znacznikNaglowka().rfind("SYMULACJA: ", 0) == 0 && znacznikNaglowka().find("piec") != std::string::npos,
          "ekran alarmu pokazuje, ze temperatura pieca jest symulowana (\"SYMULACJA: ... piec\")");
  zrzutEkranu("1_alarm_z_symulacja");
  sprawdz(brzeczykGraPrzegrzanie(), "brzeczyk gra wzorzec przegrzania (1200/1600 Hz)");
  sprawdz(kliknij("WYCISZ"), "przycisk WYCISZ");
  biegnij(50);
  sprawdz(g_atrapa.tonHz == 0, "WYCISZ: cisza od razu (bez czekania na kolejny status)");
  biegnij(3000);
  sprawdz(g_atrapa.tonHz == 0 && ekranMa("WYCISZONO"), "po kolejnych statusach dalej cisza, przycisk pokazuje WYCISZONO");
  kliknij("WYCISZONO");
  biegnij(3000);
  sprawdz(g_atrapa.tonHz == 0, "drugie nacisniecie tego samego przycisku nie wlacza dzwieku z powrotem");
  sprawdz(kliknij("ZAMKNIJ"), "przycisk ZAMKNIJ");
  biegnij(2500);
  sprawdz(ekranMa("134°C"), "po ZAMKNIJ: dashboard");

  printf("  centrala znika (alarm trwal):\n");
  size_t od = g_atrapa.serial.size();
  g_atrapa.eter.clear();
  unsigned long restartPo = 0;
  const unsigned long start = millis();
  for (int i = 0; i < 600 && restartPo == 0; i++) {
    biegnij(100);
    if (g_atrapa.restarty > 0) restartPo = millis() - start;
  }
  info("%s", liniaLogu("zdarzenie=autorestart", od).c_str());
  sprawdz(restartPo > 0 && restartPo <= 46500, "restart po ok. 45 s bez danych");
#ifdef DIAG_MA_RATUNEK
  info("zapisany stan alarmow: 0x%02X", MA_RATUNEK ? (unsigned)rtcAutorestart.alarmy : 0u);
  sprawdz(MA_RATUNEK && rtcAutorestart.alarmy == diag::spakujAlarmy(false, true, false, true, 2, 1),
          "pamiec RTC: alarm przegrzania pieca, wyciszony (typ 2 = przegrzanie), ekran alarmu zamkniety na poziomie 1");
#else
  sprawdz(false, "pamiec RTC: alarm przegrzania pieca, wyciszony, ekran alarmu zamkniety");
#endif
}

// --- 19 --------------------------------------------------------------------
// Start po samoczynnym restarcie, ktory nastapil W TRAKCIE alarmu (nie
// wyciszonego, ekran alarmu nie zamkniety), centrali nadal nie ma.
void scenariuszStartPoAutorestarcieZAlarmem() {
#ifdef DIAG_MA_RATUNEK
  if (!MA_RATUNEK) { sprawdz(false, "firmware ma pamiec autorestartu"); return; }
  pamiecPoAutorestarcie(1, diag::PRZYCZYNA_WIFI, 201, diag::spakujAlarmy(false, true, false, false, 0, 0));
  const int zmianPrzed = g_atrapa.zmianTonu;
  setup();
  info("setup() trwal %lu ms; brzeczyk w tym czasie zmienil ton %d razy, teraz %u Hz", millis(), g_atrapa.zmianTonu - zmianPrzed, (unsigned)g_atrapa.tonHz);
  sprawdz(g_atrapa.zmianTonu - zmianPrzed >= 20, "brzeczyk gra wzorzec alarmu juz podczas startu (czekanie na WiFi)");
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=alarm_sprzed_restartu", "ogrzewanie=1"), "log: alarm_sprzed_restartu");
  biegnij(1000);
  sprawdz(ekranMa("PRZEGRZANIE") && ekranMa("Piec CO powyżej progu") && ekranMa("WYCISZ"), "ekran alarmu wraca po restarcie, mimo braku danych");
  sprawdz(brzeczykGraPrzegrzanie(), "brzeczyk gra dalej w petli glownej");
  info("ekran alarmu, linia nad przyciskami: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(znacznikNaglowka().rfind("BRAK WIFI ", 0) == 0, "ekran alarmu tez mowi, ze panel nie ma danych (\"BRAK WIFI <sekundy> s\")");
  zrzutEkranu("1_alarm_po_restarcie");
  sprawdz(kliknij("WYCISZ"), "przycisk WYCISZ");
  biegnij(50);
  sprawdz(g_atrapa.tonHz == 0, "WYCISZ dziala od razu takze BEZ danych z centrali");
  biegnij(5000);
  sprawdz(g_atrapa.tonHz == 0, "i cisza zostaje");
  sprawdz(kliknij("ZAMKNIJ"), "przycisk ZAMKNIJ");
  biegnij(1500);
  info("naglowek po ZAMKNIJ: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(ileNapisow("--") >= 8 && znacznikNaglowka().rfind("BRAK WIFI", 0) == 0, "po ZAMKNIJ: dashboard z \"--\" i powodem w naglowku");
  zrzutEkranu("2_dashboard_po_zamknij");

  printf("  centrala wraca, alarm juz nieaktywny:\n");
  ustaw(0, [](Centrala& c) { c.tOgrz = 62.0; });
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  biegnij(40000);
  sprawdz(ekranMa("62°C") && !ekranMa("PRZEGRZANIE") && g_atrapa.tonHz == 0, "dane z centrali zastepuja zapamietany stan: kafelki, brak alarmu, cisza");
  sprawdz(g_atrapa.restarty == 0, "kolejnego restartu nie bylo");
#else
  sprawdz(false, "firmware ma pamiec autorestartu");
#endif
}

// --- 23 --------------------------------------------------------------------
// Log panelu z 2026-11-12 (v1.2.0): po starcie kazda odpowiedz centrali
// konczyla sie "json=NoMemory" - panel mial ok. 8 kB wolnego RAM-u i nie mial
// gdzie jej rozpakowac. Na ekranie "--", w logu przyczyna=odp (czyli wina
// centrali), a wina lezala w panelu.
void scenariuszBrakPamieciJson() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -33, 0));
  setup();
  biegnij(6000);
  sprawdz(ekranMa("55°C"), "na poczatku kafelki pokazuja dane centrali");
  const size_t od = g_atrapa.serial.size();
  const unsigned long start = millis();
  // malloc() odmawia blokow od 1000 B: tyle potrzebuje ArduinoJson na pierwsza
  // pule pol odpowiedzi. Male przydzialy (teksty etykiet LVGL) dzialaja dalej.
  pamiec::odmawiajOd = 1000;
  g_atrapa.ramWolny = 2000;
  g_atrapa.ramBlok = 900;
  g_atrapa.ramMin = 700;
  // ...i Serial.printf() tez jej nie dostaje: linie od 64 znakow przepadaja.
  // Wszystko, co sprawdzamy nizej, musi wiec isc przez logBezPamieci().
  g_atrapa.serialBezPamieci = true;
  biegnij(20000);
  info("%s", liniaLogu("zdarzenie=odpowiedz_nieczytelna", od).c_str());
  info("naglowek po 20 s: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(logMa("tag=STATUS lvl=ERR", "zdarzenie=odpowiedz_nieczytelna", "json=NoMemory", od) &&
              logMa("zdarzenie=odpowiedz_nieczytelna", "ram=2000 ram_blok=900", "", od),
          "log: odpowiedz_nieczytelna json=NoMemory z prawdziwa iloscia wolnego RAM-u (ram=2000 ram_blok=900)");
  sprawdz(logMa("tag=PAMIEC lvl=WARN zdarzenie=malo_pamieci ram=2000 ram_blok=900 ram_min=700 prog=16000", "", "", od), "log: ostrzezenie tag=PAMIEC zdarzenie=malo_pamieci");
  sprawdz(ileLinii("zdarzenie=malo_pamieci", "", "", od) == 1, "ostrzezenie o pamieci najwyzej raz na minute");
  sprawdz(ekranMa("--") && !ekranMa("55°C"), "po 10 s kafelki pokazuja \"--\"");
  sprawdz(znacznikNaglowka().rfind("BRAK PAMIĘCI", 0) == 0, "naglowek: \"BRAK PAMIECI <sekundy> s\" (a nie \"ZLA ODPOWIEDZ\")");
  sprawdz(logMa("zdarzenie=dane_nieaktualne", "przyczyna=pam", "", od), "log: dane_nieaktualne przyczyna=pam");
  unsigned long restartPo = 0;
  for (int i = 0; i < 300 && restartPo == 0; i++) {
    biegnij(100);
    if (g_atrapa.restarty > 0) restartPo = millis() - start;
  }
  info("ESP.restart() po %lu ms bez pamieci na odczytanie odpowiedzi", restartPo);
  info("linii logu utraconych w Serial.printf() z braku pamieci: %d (ostatnia: \"%s...\")", g_atrapa.serialLiniiUtraconych, g_atrapa.serialOstatniaUtracona.c_str());
  sprawdz(logMa("tag=PANEL fw=", "ram=2000 ram_min=700 ram_blok=900", "przyczyna=pam", od), "linia tag=PANEL: ram=2000 ram_min=700 ram_blok=900 przyczyna=pam");
  sprawdz(!logMa("zdarzenie=wymuszam_polaczenie", "", "", od) && g_atrapa.liczbaDisconnect == 0, "WiFi nie jest rozlaczane - siec dziala");
  sprawdz(restartPo >= 42000 && restartPo <= 46500 && logMa("zdarzenie=autorestart", "przyczyna=pam", "", od), "restart po ok. 45 s, przyczyna=pam");
#ifdef DIAG_MA_PAMIEC
  char token[diag::TOKEN_AUTORESTARTU_MAKS] = "";
  diag::tokenAutorestartu(token, sizeof(token), rtcAutorestart);
  info("token, ktory panel zglosi centrali po starcie: %s", token);
  sprawdz(std::string(token) == "auto_pam_r0_n1_t45_h1_b0_em200", "token dla centrali: przyczyna pam, wolny RAM 1 kB, ostatni blad m200");
#else
  sprawdz(false, "token dla centrali: przyczyna pam");
#endif
}

// --- 23b -------------------------------------------------------------------
// To samo o krok wczesniej: pamieci nie starcza juz na ODEBRANIE odpowiedzi
// (bufor String w NonBlockingHttp rosnie w miare odbioru). String z Arduino
// nie zglasza tego - przestaje dopisywac. Przed v1.2.2 odpowiedz byla wtedy
// po cichu ucieta i wygladala jak blad centrali ("zly JSON").
void scenariuszBrakPamieciOdbior() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -33, 0));
  setup();
  biegnij(6000);
  sprawdz(ekranMa("55°C"), "na poczatku kafelki pokazuja dane centrali");
  const size_t od = g_atrapa.serial.size();
  String::odmowaOdDlugosci = 1000;   // odpowiedz /api/status ma ok. 1,8 kB
  g_atrapa.ramWolny = 1500;
  g_atrapa.ramBlok = 800;
  g_atrapa.ramMin = 800;
  biegnij(20000);
  String::odmowaOdDlugosci = 0;
  info("%s", liniaLogu("[STATUS] GET nieudany", od).c_str());
  info("%s", liniaLogu("zdarzenie=odpowiedz_nieczytelna", od).c_str());
  info("naglowek po 20 s: \"%s\"", znacznikNaglowka().c_str());
  sprawdz(logMa("[STATUS] GET nieudany: brak pamieci na odpowiedz errno=12 ENOMEM", "", "", od), "log: \"GET nieudany: brak pamieci na odpowiedz errno=12 ENOMEM\"");
  sprawdz(!logMa("zdarzenie=odpowiedz_nieczytelna", "", "", od), "ucieta odpowiedz nie jest brana za blad centrali (brak linii odpowiedz_nieczytelna)");
  sprawdz(ekranMa("--") && znacznikNaglowka().rfind("BRAK PAMIĘCI", 0) == 0, "kafelki \"--\", naglowek \"BRAK PAMIECI <sekundy> s\"");
  sprawdz(logMa("zdarzenie=dane_nieaktualne", "przyczyna=pam", "", od), "log: dane_nieaktualne przyczyna=pam");
  sprawdz(!logMa("zdarzenie=wymuszam_polaczenie", "", "", od) && g_atrapa.liczbaDisconnect == 0, "WiFi nie jest rozlaczane - siec dziala");
  const size_t od2 = g_atrapa.serial.size();
  g_atrapa.ramWolny = 52000;
  g_atrapa.ramBlok = 40000;
  biegnij(5000);
  sprawdz(ekranMa("55°C") && znacznikNaglowka().empty() && logMa("zdarzenie=dane_wrocily", "", "", od2), "pamiec wraca: kafelki znow pokazuja dane, naglowek pusty");
}

// --- 24 --------------------------------------------------------------------
// Ten sam log: "task_wdt ... loopTask (CPU 1)", slad wywolan w rysowaniu
// LVGL. LVGL 8 po nieudanym przydziale pamieci staje w petli "while(1);" -
// ekran zamiera na 15 s, potem restart przez watchdog, bez sladu przyczyny.
void scenariuszBrakPamieciLvgl() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -33, 0));
  setup();
  biegnij(6000);
  const size_t od = g_atrapa.serial.size();
  const unsigned long start = millis();
  pamiec::odmawiajOd = 1;   // malloc() odmawia wszystkiego
  g_atrapa.ramWolny = 600;
  g_atrapa.ramBlok = 300;
  g_atrapa.ramMin = 300;
  g_atrapa.napisyTft.clear();
  unsigned long restartPo = 0;
  for (int i = 0; i < 300 && restartPo == 0; i++) {
    biegnij(100);
    if (g_atrapa.restarty > 0) restartPo = millis() - start;
  }
  pamiec::odmawiajOd = 0;
  info("ESP.restart() po %lu ms od chwili, gdy malloc() zaczal odmawiac", restartPo);
  sprawdz(restartPo > 0 && restartPo < 15000 && logMa("tag=PANEL lvl=ERR zdarzenie=lvgl_assert", "", "", od),
          "LVGL nie dostaje pamieci: wpis zdarzenie=lvgl_assert i restart od razu (bez 15 s zamrozenia)");
  sprawdz(logMa("zdarzenie=lvgl_assert ram=600 ram_blok=300 ram_min=300", "", "", od), "log: ile bylo wolnego RAM-u (ram=600 ram_blok=300) - linia wypisana mimo braku pamieci");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog zadania nie zadzialal");
  bool napis = false;
  for (const std::string& t : g_atrapa.napisyTft) if (t == "BRAK PAMIECI - RESTART") napis = true;
  sprawdz(napis, "na ekranie napis \"BRAK PAMIECI - RESTART\"");
#ifdef DIAG_MA_PAMIEC
  char token[diag::TOKEN_AUTORESTARTU_MAKS] = "";
  diag::tokenAutorestartu(token, sizeof(token), rtcAutorestart);
  info("token, ktory panel zglosi centrali po starcie: %s", token);
  const std::string tk = token;
  sprawdz(rtcAutorestart.wazna() && rtcAutorestart.oczekuje == 1 && rtcAutorestart.przyczyna == diag::PRZYCZYNA_LVGL &&
              tk.rfind("auto_lvgl_r0_n1_t", 0) == 0 && tk.size() > 10 && tk.compare(tk.size() - 10, 10, "_h0_b0_ev0") == 0,
          "pamiec RTC: powod dla centrali auto_lvgl_..._h0_b0_ev0");
#else
  sprawdz(false, "pamiec RTC: powod dla centrali auto_lvgl_...");
#endif
}

// --- 25 --------------------------------------------------------------------
// Bufory punktow ekranu Wykresy (do v1.5.6: 18,4 kB; od v1.5.7: 4,2 kB) istnieja tylko wtedy, gdy ten ekran
// jest otwarty - niezaleznie od tego, jak zostal zamkniety.
void scenariuszWykresyPamiec() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -33, 0));
  setup();
  biegnij(3000);
  sprawdz(pamiec::zyweBuforyWykresow() == 0, "po starcie buforow wykresow nie ma");
  lv_obj_t* pulpit = lv_scr_act();
  lv_obj_t* drugi = nullptr;
  if (lv_disp_t* d = lv_disp_get_default()) {
    for (uint32_t i = 0; i < d->screen_cnt; i++)
      if (znajdzEtykiete(d->screens[i], "WYKRESY") != nullptr && znajdzEtykiete(d->screens[i], "WYŚWIETLACZ") != nullptr) drugi = d->screens[i];
  }
  sprawdz(drugi != nullptr, "drugi pulpit (kafelki WYKRESY i WYSWIETLACZ) istnieje");
  if (drugi == nullptr) return;

  printf("  wejscie na Wykresy i wyjscie przez bezczynnosc:\n");
  { LiczFirmware licz; lv_scr_load(drugi); }
  sprawdz(kliknij("WYKRESY"), "klikniecie kafelka WYKRESY");
  biegnij(500);
  sprawdz(lv_scr_act() != drugi && lv_scr_act() != pulpit && pamiec::zyweBuforyWykresow() == 8, "ekran Wykresy otwarty: 8 buforow punktow");
  biegnij(14500);
  sprawdz(lv_scr_act() == drugi && pamiec::zyweBuforyWykresow() == 0, "po 13,5 s bezczynnosci powrot na drugi pulpit, bufory zwolnione");
  biegnij(14500);
  sprawdz(lv_scr_act() == pulpit, "po kolejnych 13,5 s powrot na pulpit glowny");

  printf("  alarm w trakcie ogladania wykresow:\n");
  { LiczFirmware licz; lv_scr_load(drugi); }
  kliknij("WYKRESY");
  biegnij(500);
  sprawdz(pamiec::zyweBuforyWykresow() == 8, "ekran Wykresy otwarty ponownie: 8 buforow");
  ustaw(0, [](Centrala& c) { c.tOgrz = 134.0; c.alarmOgrzewanie = true; });
  biegnij(3000);
  sprawdz(ekranMa("PRZEGRZANIE") && pamiec::zyweBuforyWykresow() == 0, "ekran alarmu zastapil Wykresy: bufory zwolnione");
  ustaw(0, [](Centrala& c) { c.tOgrz = 55.0; c.alarmOgrzewanie = false; });
  biegnij(3000);

  printf("  wejscie na Wykresy, gdy pamieci na bufory nie ma:\n");
  const size_t od = g_atrapa.serial.size();
  pamiec::odmawiajOd = pamiec::BUFOR_WYKRESU_B;
  pamiec::odmawiajDo = pamiec::BUFOR_WYKRESU_B;
  { LiczFirmware licz; lv_scr_load(drugi); }
  kliknij("WYKRESY");
  biegnij(2000);
  pamiec::odmawiajOd = 0;
  pamiec::odmawiajDo = (size_t)-1;
  sprawdz(lv_scr_act() != drugi && pamiec::zyweBuforyWykresow() == 0 && ileLinii("[WYKRESY] BLAD: brak RAM", "", "", od) == 8,
          "ekran sie otwiera, w logu 8 linii \"[WYKRESY] BLAD: brak RAM\", nic sie nie wywala");
  biegnij(14500);
  sprawdz(lv_scr_act() == drugi && pamiec::zyweBuforyWykresow() == 0, "zamkniecie ekranu bez buforow tez dziala");
  sprawdz(ekranMa("WYKRESY"), "drugi pulpit pokazuje kafelki");
}

// ===========================================================================
// Ekran Wykresy: skad panel bierze dane i co z nich rysuje (v1.3.0)
// ===========================================================================
template <typename F> void ustawC(int idx, F zmiana) {
  std::lock_guard<std::mutex> blokada(g_mutex);
  zmiana(g_centrale[idx]);
}
Centrala stanC(int idx) {
  std::lock_guard<std::mutex> blokada(g_mutex);
  return g_centrale[idx];
}

lv_obj_t* drugiPulpit() {
  if (lv_disp_t* d = lv_disp_get_default()) {
    for (uint32_t i = 0; i < d->screen_cnt; i++)
      if (znajdzEtykiete(d->screens[i], "WYKRESY") != nullptr && znajdzEtykiete(d->screens[i], "WYŚWIETLACZ") != nullptr) return d->screens[i];
  }
  return nullptr;
}

// Drugi pulpit -> kafelek WYKRESY. Ekran otwiera sie na podstronie wyboru serii.
bool otworzWykresy() {
  lv_obj_t* drugi = drugiPulpit();
  if (drugi == nullptr) return false;
  { LiczFirmware licz; lv_scr_load(drugi); }
  if (!kliknij("WYKRESY")) return false;
  biegnij(300);
  return lv_scr_act() != drugi && znajdzEtykiete(lv_scr_act(), "POKAŻ WYKRES") != nullptr;
}

// Dotkniecie podstrony z wykresem (gdziekolwiek) - firmware wraca wtedy do wyboru serii.
bool dotknijWykresu() {
  lv_obj_t* tytul = znajdzEtykiete(lv_scr_act(), "[");
  if (tytul == nullptr || znajdzEtykiete(lv_scr_act(), "POKAŻ WYKRES") != nullptr) return false;
  LiczFirmware licz;
  // [v1.5.15] "[Dzienny]" jest w kontenerze legendy - tlo podstrony Wykres to pierwszy przodek na caly ekran.
  lv_obj_t* tlo = lv_obj_get_parent(tytul);
  while (tlo != nullptr && lv_obj_get_width(tlo) < 480) tlo = lv_obj_get_parent(tlo);
  if (tlo == nullptr) return false;
  lv_event_send(tlo, LV_EVENT_PRESSED, nullptr);
  return true;
}

lv_obj_t* znajdzWykres(lv_obj_t* o) {
  if (o == nullptr || lv_obj_has_flag(o, LV_OBJ_FLAG_HIDDEN)) return nullptr;
  if (lv_obj_check_type(o, &lv_chart_class)) return o;
  const uint32_t n = lv_obj_get_child_cnt(o);
  for (uint32_t i = 0; i < n; i++) {
    lv_obj_t* w = znajdzWykres(lv_obj_get_child(o, (int32_t)i));
    if (w != nullptr) return w;
  }
  return nullptr;
}
bool wykresWidoczny() { return znajdzWykres(lv_scr_act()) != nullptr; }

// To, co lv_chart ma narysowac: wartosc x10 (21,5 C -> 215) albo BRAK (linia
// przerwana w tym miejscu). `slot`: 0..6 = serie lewej osi w kolejnosci
// wyboru, 7 = seria prawej osi. Pusty wynik = wykresu nie ma na ekranie.
const int BRAK = INT_MIN;
std::vector<int> punktyWykresu(int slot) {
  std::vector<int> wynik;
  lv_obj_t* wykres = znajdzWykres(lv_scr_act());
  if (wykres == nullptr) return wynik;
  // LVGL 8.3 trzyma serie od ostatnio dodanej do pierwszej.
  std::vector<lv_chart_series_t*> serie;
  for (lv_chart_series_t* s = lv_chart_get_series_next(wykres, nullptr); s != nullptr; s = lv_chart_get_series_next(wykres, s)) serie.insert(serie.begin(), s);
  if (slot < 0 || slot >= (int)serie.size()) return wynik;
  const lv_coord_t* tab = lv_chart_get_y_array(wykres, serie[(size_t)slot]);
  const uint16_t n = lv_chart_get_point_count(wykres);
  for (uint16_t i = 0; i < n; i++) wynik.push_back(tab[i] == LV_CHART_POINT_NONE ? BRAK : (int)tab[i]);
  return wynik;
}
int ilePunktow(const std::vector<int>& p) {
  int n = 0;
  for (int v : p) if (v != BRAK) n++;
  return n;
}
std::string punktyTekst(const std::vector<int>& p) {
  std::string s;
  for (size_t i = 0; i < p.size(); i++) s += (i ? " " : "") + (p[i] == BRAK ? std::string("-") : std::to_string(p[i]));
  return s;
}

// Porownanie tego, co jest na wykresie, z tym, co ma byc. Przy roznicy wypisuje pierwsza.
bool tesamePunkty(const std::vector<int>& jest, const std::vector<int>& maByc, const char* co) {
  if (jest.size() != maByc.size()) {
    info("%s: na wykresie %zu pozycji, mialo byc %zu", co, jest.size(), maByc.size());
    return false;
  }
  for (size_t i = 0; i < jest.size(); i++) {
    if (jest[i] == maByc[i]) continue;
    const std::string a = jest[i] == BRAK ? "brak punktu" : std::to_string(jest[i]);
    const std::string b = maByc[i] == BRAK ? "brak punktu" : std::to_string(maByc[i]);
    info("%s: pozycja %zu: na wykresie %s, mialo byc %s", co, i, a.c_str(), b.c_str());
    return false;
  }
  return true;
}

std::vector<std::string> podzielTekst(const std::string& s, char znak) {
  std::vector<std::string> w;
  size_t p = 0;
  while (true) {
    const size_t k = s.find(znak, p);
    if (k == std::string::npos) { w.push_back(s.substr(p)); break; }
    w.push_back(s.substr(p, k - p));
    p = k + 1;
  }
  return w;
}

// Co panel MA narysowac z odpowiedzi centrali 3.58.4 (plik wzorca) dla
// kolumny `kolumna` (numeracja jak w /api/history/long: 1 = ZEWN srednia,
// 4 = BOJLER, 19 = pokoj, 22 = cisnienie, 31 = syberek). Liczone tutaj,
// niezaleznie od firmware'u: linia "#przerwa" i pole "nan" = brak punktu,
// reszta = liczba x10. Zawsze 96 pozycji; te bez danych to brak punktu.
std::vector<int> zWzorca(const std::string& tresc, int kolumna) {
  std::vector<int> w;
  for (const std::string& linia : podzielTekst(tresc, '\n')) {
    if (linia.empty() || linia.rfind("#panel-hist", 0) == 0 || linia.rfind("#koniec", 0) == 0) continue;
    if (linia == "#przerwa") { w.push_back(BRAK); continue; }
    const std::vector<std::string> kol = podzielTekst(linia, ',');
    if (kolumna >= (int)kol.size() || kol[(size_t)kolumna] == "nan") { w.push_back(BRAK); continue; }
    w.push_back((int)lround(atof(kol[(size_t)kolumna].c_str()) * 10.0));
  }
  while (w.size() < 96) w.push_back(BRAK);
  return w;
}
int ilePrzerwWeWzorcu(const std::string& tresc) {
  int n = 0;
  for (const std::string& linia : podzielTekst(tresc, '\n')) if (linia == "#przerwa") n++;
  return n;
}

// Wartosc pola "klucz=" z ostatniej linii logu zawierajacej `fragment` (od pozycji `od`); -1 = nie ma.
long poleLogu(const std::string& fragment, const char* klucz, size_t od) {
  const std::string& log = g_atrapa.serial;
  const size_t p = log.rfind(fragment);
  if (p == std::string::npos || p < od) return -1;
  size_t k = log.find('\n', p);
  if (k == std::string::npos) k = log.size();
  const std::string linia = log.substr(p, k - p);
  const size_t q = linia.find(std::string(" ") + klucz + "=");
  if (q == std::string::npos) return -1;
  return atol(linia.c_str() + q + strlen(klucz) + 2);
}

// Punkty, ktore z TEGO SAMEGO starego CSV narysowal firmware v1.2.2 (plik
// wzorce_v122/punkty.txt; jak powstal: CZYTAJ.txt obok niego).
std::vector<int> zWzorcaV122(const char* nazwa) {
  const char* katalog = getenv("LCD_WZORCE_V122");
  const std::string sciezka = std::string(katalog != nullptr ? katalog : "wzorce_v122") + "/punkty.txt";
  FILE* f = fopen(sciezka.c_str(), "rb");
  std::vector<int> w;
  if (f == nullptr) {
    fprintf(stderr, "brak pliku %s (zmienna LCD_WZORCE_V122 ustawia katalog; robi to uruchom_testy.sh)\n", sciezka.c_str());
    exit(2);
  }
  std::string calosc;
  char b[4096];
  size_t n;
  while ((n = fread(b, 1, sizeof(b), f)) > 0) calosc.append(b, n);
  fclose(f);
  const std::string poczatek = std::string(nazwa) + ":";
  for (const std::string& linia : podzielTekst(calosc, '\n')) {
    if (linia.rfind(poczatek, 0) != 0) continue;
    for (const std::string& pole : podzielTekst(linia.substr(poczatek.size()), ' ')) {
      if (pole.empty()) continue;
      w.push_back(pole == "-" ? BRAK : atoi(pole.c_str()));
    }
    return w;
  }
  fprintf(stderr, "w pliku %s nie ma wpisu \"%s\"\n", sciezka.c_str(), nazwa);
  exit(2);
}

// Jedno "pokaz wykres": zakres, klikniecie, czekanie. Zwraca pozycje w logu sprzed klikniecia.
size_t pokazWykres(const char* zakres, unsigned long czekajMs) {
  if (zakres != nullptr) kliknij(zakres);
  const size_t od = g_atrapa.serial.size();
  kliknij("POKAŻ WYKRES");
  biegnij(czekajMs);
  return od;
}

// --- 26 --------------------------------------------------------------------
// Centrala 3.58.4 + panel 1.3.0: po dotknieciu "POKAZ WYKRES" panel pyta
// centrale o gotowe punkty, a centrala bierze je ze swojej historii.
// Odpowiedzi centrali w tym scenariuszu to pliki zapisane JEJ kodem
// (wzorce_centrali/); to, co ma byc na wykresie, test liczy z tych plikow sam.
void scenariuszWykresyCentralaLiczy() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  const std::string dzien = wzorzec("dzien.txt"), godz = wzorzec("godz_ta_sama_doba.txt"), tydz = wzorzec("tydz_pelne_bufory.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = dzien; c.panelHist["godz"] = godz; c.panelHist["tydz"] = tydz; });
  setup();
  biegnij(3000);
  sprawdz(otworzWykresy(), "drugi pulpit -> kafelek WYKRESY: otwiera sie wybor serii");
  sprawdz(kliknij("ZEWN") && kliknij("BOJLER"), "wybrane serie: ZEWN i BOJLER");

  printf("  zakres DZIENNY (domyslny):\n");
  const int statusPrzed = stanC(0).nStatus;
  size_t od = g_atrapa.serial.size();
  const unsigned long t0 = millis();
  sprawdz(kliknij("POKAŻ WYKRES"), "dotkniecie POKAZ WYKRES");
  sprawdz(millis() == t0 && ekranMa("Ładowanie danych z centrali...") && !wykresWidoczny(),
          "dotkniecie wraca od razu (zegar plytki nie drgnal), na ekranie \"Ladowanie danych z centrali...\"");
  biegnij(1000);
  Centrala c = stanC(0);
  sprawdz(c.nPanelHist == 1 && c.ostatniaPanelHistSciezka == "/api/history/panel?tryb=dzien&pkt=96",
          "centrala dostala jedno zapytanie: GET /api/history/panel?tryb=dzien&pkt=96");
  sprawdz(c.nHistKrotka == 0 && c.nHistDluga == 0, "calego CSV historii (/api/history, /api/history/long) panel NIE pobieral");
  sprawdz(wykresWidoczny() && !ekranMa("Ładowanie danych z centrali..."), "wykres jest na ekranie");
  sprawdz(tesamePunkty(punktyWykresu(0), zWzorca(dzien, 1), "ZEWN"), "ZEWN: wszystkie 96 punktow takie, jak policzyla centrala (od -4,9 do 9,3)");
  sprawdz(tesamePunkty(punktyWykresu(1), zWzorca(dzien, 4), "BOJLER"), "BOJLER: wszystkie 96 punktow (45,0)");
  sprawdz(ilePunktow(punktyWykresu(2)) == 0 && ilePunktow(punktyWykresu(7)) == 0, "pozostale serie puste");
  // [v1.5.8] Zamiast jednego podpisu "12.11 13:01 - 13.11 13:00" na srodku:
  // kreska siatki co 4 h w ROWNYCH godzinach, kazda podpisana; o polnocy
  // data zamiast "00:00", pierwszy podpis z data.
  info("os czasu: %s", podpisyOsiTekst().c_str());
  sprawdz(osCzasuTo({"12.11 16:00", "20:00", "13.11", "04:00", "08:00", "12:00"}),
          "os czasu: 6 podpisow co 4 h pod kreskami siatki: 12.11 16:00, 20:00, 13.11, 04:00, 08:00, 12:00");
  sprawdz(!ekranMa("12.11 13:01  -  13.11 13:00"), "dawnego podpisu \"od - do\" na srodku juz nie ma");
  sprawdz(ekranMa("[Dzienny]") && ekranMa("ZEWN") && ekranMa("BOJLER") && !ekranMa("[Dzienny] ZEWN"), "legenda: \"[Dzienny]\" + ZEWN, BOJLER (v1.5.15: bez osobnego tytulu)");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=dzien sposob=centrala punktow=96 przerw=0 wierszy_centrali=1440", "ucietych_linii=0", "", od),
          "log: zdarzenie=pobrano tryb=dzien sposob=centrala punktow=96 przerw=0 wierszy_centrali=1440 ... ucietych_linii=0");
  info("%s", liniaLogu("tag=WYKRESY zdarzenie=pobrano", od).c_str());
  info("czas w symulatorze: %ld ms zegara plytki, %ld B - to NIE jest pomiar na plytce (tu siec jest lokalna)",
       poleLogu("tag=WYKRESY zdarzenie=pobrano", "ms", od), poleLogu("tag=WYKRESY zdarzenie=pobrano", "bajtow", od));
  sprawdz(!logMa("tag=WYKRESY", "zdarzenie=blad", "", od) && !logMa("zdarzenie=stara_centrala", "", "", od), "w logu zadnego bledu ani przejscia na stary sposob");
  zrzutEkranu("dzien");

  printf("  powrot do wyboru i zakres GODZINNY:\n");
  sprawdz(dotknijWykresu() && znajdzEtykiete(lv_scr_act(), "POKAŻ WYKRES") != nullptr, "dotkniecie wykresu wraca do wyboru serii");
  od = pokazWykres("GODZINNY", 1000);
  c = stanC(0);
  sprawdz(c.nPanelHist == 2 && c.ostatniaPanelHistSciezka == "/api/history/panel?tryb=godz&pkt=96", "zapytanie: /api/history/panel?tryb=godz&pkt=96");
  sprawdz(tesamePunkty(punktyWykresu(0), zWzorca(godz, 1), "ZEWN") && tesamePunkty(punktyWykresu(1), zWzorca(godz, 4), "BOJLER"),
          "ZEWN i BOJLER: 96 punktow z ostatniej godziny (stary sposob dawal 60 punktow na 62% szerokosci)");
  info("os czasu: %s", podpisyOsiTekst().c_str());
  sprawdz(osCzasuTo({"12:15", "12:30", "12:45", "13:00"}) && ekranMa("[Godzinny]") && ekranMa("ZEWN") && ekranMa("BOJLER"),
          "os czasu co 15 min: 12:15, 12:30, 12:45, 13:00; legenda \"[Godzinny]\" ZEWN BOJLER");
  zrzutEkranu("godzina");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=godz sposob=centrala punktow=96", "", "", od), "log: zdarzenie=pobrano tryb=godz sposob=centrala punktow=96");

  printf("  zakres TYGODNIOWY, pelne bufory centrali, najdluzsze liczby; do tego CISNIENIE na prawej osi:\n");
  dotknijWykresu();
  sprawdz(kliknij("CIŚNIENIE"), "dobrana seria CISNIENIE (inna jednostka -> prawa os)");
  od = pokazWykres("TYGODNIOWY", 1000);
  c = stanC(0);
  sprawdz(c.nPanelHist == 3 && c.ostatniaPanelHistSciezka == "/api/history/panel?tryb=tydz&pkt=96", "zapytanie: /api/history/panel?tryb=tydz&pkt=96");
  sprawdz(tesamePunkty(punktyWykresu(0), zWzorca(tydz, 1), "ZEWN") && tesamePunkty(punktyWykresu(1), zWzorca(tydz, 4), "BOJLER"),
          "ZEWN (wartosci ujemne) i BOJLER: 96 punktow jak w odpowiedzi centrali");
  sprawdz(tesamePunkty(punktyWykresu(7), zWzorca(tydz, 22), "CIŚNIENIE"), "CISNIENIE (1013,2 hPa) na prawej osi: 96 punktow");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=tydz sposob=centrala punktow=96 przerw=0 wierszy_centrali=9440", "ucietych_linii=0", "", od),
          "log: wierszy_centrali=9440 (8000 zdarzen + 1440 probek), ucietych_linii=0");
  info("odpowiedz centrali: %ld B (caly /api/history/long przy pelnym buforze to ponad 1 MB)", poleLogu("tag=WYKRESY zdarzenie=pobrano", "bajtow", od));

  printf("  ostatnia kolumna wiersza (Syberek) - czy dlugie linie dochodza cale:\n");
  dotknijWykresu();
  kliknij("CIŚNIENIE");   // odznacz
  sprawdz(kliknij("SYBERKA"), "CISNIENIE odznaczone, wybrana SYBERKA");
  od = pokazWykres(nullptr, 1000);
  sprawdz(tesamePunkty(punktyWykresu(7), zWzorca(tydz, 31), "SYBERKA"), "Syberek: 96 punktow (60,0, na koncu 100,0)");

  c = stanC(0);
  sprawdz(c.nPanelHist == 4 && c.nHistKrotka == 0 && c.nHistDluga == 0 && c.nHistWyslanych == 4 && c.nHistPorzuconych == 0,
          "razem 4 zapytania o gotowe punkty, 4 odpowiedzi odebrane do konca, ani jednego pobrania calego CSV");
  info("zapytan /api/status w tym czasie (ok. 4,5 s): %d", c.nStatus - statusPrzed);
  sprawdz(c.nStatus >= statusPrzed + 2, "w tym czasie panel dalej odpytywal /api/status (co 2 s)");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal");
}

// --- 27 --------------------------------------------------------------------
// Panel 1.3.0 ze STARSZA centrala (<= 3.58.3), ktora nie zna
// /api/history/panel: panel ma to rozpoznac i narysowac wykres po staremu -
// dokladnie taki, jaki z tego samego CSV rysowal v1.2.2 (wzorce_v122/).
// [v1.5.12] Wszystkie lv_chart na ekranie w kolejnosci drzewa: [0] = glowny
// wykres, [1] = pas pracy pompy (osobny, 12-pikselowy lv_chart pod liniami).
void znajdzWykresy(lv_obj_t* o, std::vector<lv_obj_t*>& w) {
  if (o == nullptr || lv_obj_has_flag(o, LV_OBJ_FLAG_HIDDEN)) return;
  if (lv_obj_check_type(o, &lv_chart_class)) { w.push_back(o); return; }
  const uint32_t n = lv_obj_get_child_cnt(o);
  for (uint32_t i = 0; i < n; i++) znajdzWykresy(lv_obj_get_child(o, (int32_t)i), w);
}
std::vector<int> punktyPasaPompy() {
  std::vector<int> wynik;
  std::vector<lv_obj_t*> w;
  znajdzWykresy(lv_scr_act(), w);
  if (w.size() < 2) return wynik;
  lv_chart_series_t* s = lv_chart_get_series_next(w[1], nullptr);
  if (s == nullptr) return wynik;
  const lv_coord_t* tab = lv_chart_get_y_array(w[1], s);
  const uint16_t n = lv_chart_get_point_count(w[1]);
  for (uint16_t i = 0; i < n; i++) wynik.push_back(tab[i] == LV_CHART_POINT_NONE ? BRAK : (int)tab[i]);
  return wynik;
}
// Etykiety liczbowe osi Y (tekst zaczyna sie cyfra albo minusem, bez ':') -
// czy wszystkie leza POZA polem glownego wykresu (lewa os konczy sie przed
// jego lewa krawedzia, prawa zaczyna za prawa).
// [v1.5.15] Odwrotnie: czy wszystkie etykiety osi Y leza WEWNATRZ pola
// wykresu (wykres na cala szerokosc, liczby na nim przy krawedziach) i nie
// wchodza pod obudowe (x >= 10 i x <= 469).
bool etykietyOsiNaWykresie(lv_obj_t* o, const lv_area_t& wykres, int* ile) {
  if (o == nullptr || lv_obj_has_flag(o, LV_OBJ_FLAG_HIDDEN)) return true;
  if (lv_obj_check_type(o, &lv_label_class)) {
    const char* t = lv_label_get_text(o);
    if (t != nullptr && t[0] != '\0' && (isdigit((unsigned char)t[0]) || t[0] == '-') && strchr(t, ':') == nullptr && strchr(t, '.') != nullptr) {
      lv_area_t a; lv_obj_get_coords(o, &a);
      if (a.y2 < wykres.y1 || a.y1 > wykres.y2) return true;
      (*ile)++;
      const bool ok = a.x1 >= wykres.x1 + 10 && a.x2 <= wykres.x2 - 10 && a.y1 >= wykres.y1 && a.y2 <= wykres.y2;
      if (!ok) info("etykieta \"%s\" x=%d..%d y=%d..%d poza polem wykresu x=%d..%d y=%d..%d (lub pod obudowa)", t, a.x1, a.x2, a.y1, a.y2, wykres.x1, wykres.x2, wykres.y1, wykres.y2);
      return ok;
    }
    return true;
  }
  bool ok = true;
  const uint32_t n = lv_obj_get_child_cnt(o);
  for (uint32_t i = 0; i < n; i++) ok = etykietyOsiNaWykresie(lv_obj_get_child(o, (int32_t)i), wykres, ile) && ok;
  return ok;
}
bool etykietyOsiPozaWykresem(lv_obj_t* o, const lv_area_t& wykres, int* ile) {
  if (o == nullptr || lv_obj_has_flag(o, LV_OBJ_FLAG_HIDDEN)) return true;
  if (lv_obj_check_type(o, &lv_label_class)) {
    const char* t = lv_label_get_text(o);
    if (t != nullptr && t[0] != '\0' && (isdigit((unsigned char)t[0]) || t[0] == '-') && strchr(t, ':') == nullptr && strchr(t, '.') != nullptr) {
      lv_area_t a; lv_obj_get_coords(o, &a);
      if (a.y2 < wykres.y1 || a.y1 > wykres.y2) return true;   // nie przy wykresie (os czasu pod nim, inna strona)
      (*ile)++;
      const bool poza = (a.x2 < wykres.x1) || (a.x1 > wykres.x2);
      if (!poza) info("etykieta \"%s\" x=%d..%d lezy na wykresie x=%d..%d", t, a.x1, a.x2, wykres.x1, wykres.x2);
      return poza;
    }
    return true;
  }
  bool ok = true;
  const uint32_t n = lv_obj_get_child_cnt(o);
  for (uint32_t i = 0; i < n; i++) ok = etykietyOsiPozaWykresem(lv_obj_get_child(o, (int32_t)i), wykres, ile) && ok;
  return ok;
}

// --- [v1.5.12] -------------------------------------------------------------
// Ekran WYKRESY po poprawkach ze zdjec 23.11: seria POMPA (pas pracy u dolu
// wykresu, kolumna 35 odpowiedzi centrali), etykiety osi Y obok wykresu
// (linia 3,5 C przecinala napis "3.5"), nazwy serii jak na pulpicie, chipy
// bez lamania "WILGOTNOS/C", przycisk WYCZYSC i licznik wyboru.
void scenariuszWykresyPompaIOsie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  const std::string dzien = wzorzec("dzien.txt"), godz = wzorzec("godz_ta_sama_doba.txt"), tydz = wzorzec("tydz_pelne_bufory.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = dzien; c.panelHist["godz"] = godz; c.panelHist["tydz"] = tydz; });
  setup();
  biegnij(3000);
  sprawdz(otworzWykresy(), "drugi pulpit -> kafelek WYKRESY");
  sprawdz(ekranMa("PIEC CO") && ekranMa("PIEC CO ŚR.") && ekranMa("POKÓJ") && ekranMa("SYBERKA") && ekranMa("POMPA"),
          "chipy nazwane jak kafelki pulpitu: PIEC CO, PIEC CO ŚR., POKÓJ, SYBERKA, nowy POMPA");
  sprawdz(!ekranMa("Wewnętrzna") && !ekranMa("Syberek") && !ekranMa("Temp. C.O"), "starych nazw (Wewnętrzna, Syberek, Temp. C.O) nie ma");
  sprawdz(ekranMa("WYCZYŚĆ") && znajdzEtykiete(lv_scr_act(), "Dotknij serie") != nullptr, "przycisk WYCZYŚĆ i podpowiedz pod przyciskami");
  {
    lv_obj_t* w = znajdzEtykiete(lv_scr_act(), "WILGOTNOŚĆ");
    lv_area_t a; if (w) lv_obj_get_coords(w, &a);
    sprawdz(w != nullptr && (a.y2 - a.y1) < 24, "chip WILGOTNOŚĆ: etykieta w jednym wierszu (nie \"WILGOTNOŚ / Ć\")");
  }
  zrzutEkranu("1_wybor_serii");

  sprawdz(kliknij("ZEWN") && kliknij("POMPA"), "wybrane: ZEWN i POMPA");
  sprawdz(ekranMa("POKAŻ WYKRES (2)") && ekranMa("Wybrano 2 z 8  ·  lewa oś °C"),
          "przycisk \"POKAŻ WYKRES (2)\", podpowiedz \"Wybrano 2 z 8 · lewa oś °C\" (POMPA nie zajmuje osi)");
  sprawdz(kliknij("POKAŻ WYKRES"), "dotkniecie POKAZ WYKRES");
  biegnij(1000);
  sprawdz(wykresWidoczny() && ekranMa("[Dzienny]") && ekranMa("ZEWN") && ekranMa("POMPA"), "wykres na ekranie, legenda \"[Dzienny]\" ZEWN POMPA");
  sprawdz(tesamePunkty(punktyWykresu(0), zWzorca(dzien, 1), "ZEWN"), "ZEWN: 96 punktow jak policzyla centrala");
  {
    std::vector<int> maByc;
    for (int v : zWzorca(dzien, 35)) maByc.push_back(v == 10 ? 1 : BRAK);
    const std::vector<int> jest = punktyPasaPompy();
    info("pas pompy: %d odcinkow pracy z %zu", ilePunktow(jest), jest.size());
    sprawdz(tesamePunkty(jest, maByc, "POMPA"), "pas pompy: 48 odcinkow pracy dokladnie tam, gdzie centrala podala pompa=1 (kolumna 35)");
  }
  {
    std::vector<lv_obj_t*> w; znajdzWykresy(lv_scr_act(), w);
    lv_area_t g{}, pas{};
    if (w.size() >= 2) { lv_obj_get_coords(w[0], &g); lv_obj_get_coords(w[1], &pas); }
    info("glowny wykres x=%d..%d y=%d..%d, pas pompy x=%d..%d y=%d..%d", g.x1, g.x2, g.y1, g.y2, pas.x1, pas.x2, pas.y1, pas.y2);
    sprawdz(w.size() == 2 && pas.y1 > g.y1 && pas.y2 <= g.y2 && pas.x1 >= g.x1 && pas.x2 <= g.x2 && (pas.y2 - pas.y1 + 1) == 12,
            "pas pompy: 12 px wysokosci, wewnatrz pola wykresu przy jego dolnej krawedzi");
    int ile = 0;
    const bool na = etykietyOsiNaWykresie(lv_scr_act(), g, &ile);
    info("etykiet osi Y: %d", ile);
    sprawdz(ile == 5 && na && g.x1 == 0, "5 etykiet lewej osi lezy NA polu wykresu przy lewej krawedzi, wykres od x=0 (v1.5.15)");
    sprawdz(g.x2 == 479, "wykres siega do prawej krawedzi ekranu (x=..479, v1.5.15)");
  }
  zrzutEkranu("2_zewn_i_pompa");

  printf("  dwie osie: etykiety po obu stronach na wykresie:\n");
  sprawdz(dotknijWykresu() && kliknij("WILGOTNOŚĆ") && kliknij("POKAŻ WYKRES"), "dobrana WILGOTNOSC (prawa os)");
  biegnij(1000);
  {
    std::vector<lv_obj_t*> w; znajdzWykresy(lv_scr_act(), w);
    lv_area_t g{}; if (!w.empty()) lv_obj_get_coords(w[0], &g);
    int ile = 0;
    const bool na = etykietyOsiNaWykresie(lv_scr_act(), g, &ile);
    info("wykres x=%d..%d, etykiet osi: %d", g.x1, g.x2, ile);
    sprawdz(ile == 10 && na && g.x1 == 0 && g.x2 == 479, "10 etykiet (5+5) na polu wykresu przy obu krawedziach, wykres na cala szerokosc 0..479 (v1.5.15)");
    sprawdz(ekranMa("Wybrano 3 z 8") == false && ekranMa("[Dzienny]") && !ekranMa("3 serii"), "legenda \"[Dzienny]\" (bez licznika \"3 serii\" - v1.5.15)");
  }
  zrzutEkranu("3_dwie_osie_i_pompa");

  printf("  sama POMPA i WYCZYSC:\n");
  sprawdz(dotknijWykresu() && kliknij("WYCZYŚĆ"), "WYCZYSC");
  sprawdz(znajdzEtykiete(lv_scr_act(), "Dotknij serie") != nullptr && ekranMa("POKAŻ WYKRES") && kliknij("POKAŻ WYKRES") && ekranMa("WYCZYŚĆ"),
          "po WYCZYSC nic nie wybrane: licznik znika, POKAZ WYKRES nie otwiera wykresu");
  sprawdz(kliknij("POMPA") && ekranMa("Wybrano 1 z 8") && !ekranMa("lewa oś") && kliknij("POKAŻ WYKRES"), "sama POMPA: \"Wybrano 1 z 8\" bez osi");
  biegnij(1000);
  sprawdz(wykresWidoczny() && ekranMa("[Dzienny]") && ekranMa("POMPA") && !ekranMa("POMPA ("), "legenda \"[Dzienny]\" POMPA (bez pustych nawiasow)");
  {
    std::vector<lv_obj_t*> w; znajdzWykresy(lv_scr_act(), w);
    lv_area_t g{}; if (!w.empty()) lv_obj_get_coords(w[0], &g);
    int ile = 0; etykietyOsiPozaWykresem(lv_scr_act(), g, &ile);
    sprawdz(w.size() == 2 && ile == 0 && ilePunktow(punktyPasaPompy()) == 48 && ilePunktow(punktyWykresu(0)) == 0,
            "sama pompa: pas z 48 odcinkami, zadnej etykiety osi, zadnej linii");
  }
  zrzutEkranu("4_sama_pompa");

  printf("  komplet: 7 linii + pas pompy (limit 8 serii):\n");
  sprawdz(dotknijWykresu() && kliknij("WYCZYŚĆ") && kliknij("ZEWN") && kliknij("BOJLER") && kliknij("PIEC CO") && kliknij("PIEC CO ŚR.")
          && kliknij("POWRÓT") && kliknij("PANEL") && kliknij("POKÓJ") && kliknij("POMPA") && ekranMa("POKAŻ WYKRES (8)"),
          "7 temperatur + POMPA = \"POKAŻ WYKRES (8)\"");
  sprawdz(kliknij("CIŚNIENIE") && ekranMa("POKAŻ WYKRES (8)"), "dziewiatej serii (CIŚNIENIE) nie da sie dobrac - zostaje 8");
  sprawdz(kliknij("POKAŻ WYKRES"), "POKAZ WYKRES");
  biegnij(1000);
  {
    int zPunktami = 0;
    for (int slot = 0; slot < 8; slot++) if (ilePunktow(punktyWykresu(slot)) == 96) zPunktami++;
    sprawdz(wykresWidoczny() && ekranMa("[Dzienny]") && zPunktami == 7 && ilePunktow(punktyPasaPompy()) == 48,
            "legenda \"[Dzienny]\", 7 linii po 96 punktow na lewej osi, pas pompy z 48 odcinkami");
  }
  zrzutEkranu("5_osiem_serii");
}

void scenariuszWykresyStaraCentrala() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustawC(0, [](Centrala& c) { c.wersjaHistorii = HIST_302; });
  setup();
  biegnij(3000);
  sprawdz(otworzWykresy(), "ekran Wykresy otwarty");
  sprawdz(kliknij("ZEWN"), "wybrana seria ZEWN");

  printf("  zakres DZIENNY:\n");
  size_t od = pokazWykres(nullptr, 3000);
  Centrala c = stanC(0);
  sprawdz(c.nPanelHist == 1 && c.nHistKrotka == 1 && c.nHistDluga == 0,
          "panel najpierw zapytal o /api/history/panel (odpowiedz 302), potem pobral /api/history");
  sprawdz(logMa("tag=WYKRESY zdarzenie=stara_centrala kod=302", "", "", od), "log: zdarzenie=stara_centrala kod=302");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=dzien sposob=panel", "linii=1440", "", od), "log: zdarzenie=pobrano tryb=dzien sposob=panel ... linii=1440");
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorcaV122("dzien_zewn"), "ZEWN"),
          "wykres punkt w punkt taki, jaki z tego CSV rysowal v1.2.2");
  info("%s", liniaLogu("tag=WYKRESY zdarzenie=pobrano", od).c_str());

  printf("  zakres GODZINNY:\n");
  dotknijWykresu();
  od = pokazWykres("GODZINNY", 3000);
  c = stanC(0);
  sprawdz(c.nPanelHist == 2 && c.nHistKrotka == 2, "znowu: /api/history/panel (302), potem /api/history");
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorcaV122("godz_zewn"), "ZEWN"), "wykres taki sam jak w v1.2.2 (ostatnie 60 wierszy)");

  printf("  zakres TYGODNIOWY (2000 wierszy /api/history/long, 352 kB):\n");
  dotknijWykresu();
  od = pokazWykres("TYGODNIOWY", 5000);
  c = stanC(0);
  sprawdz(c.nPanelHist == 3 && c.nHistDluga == 1, "/api/history/panel (302), potem /api/history/long");
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorcaV122("tydz_zewn"), "ZEWN"), "wykres taki sam jak w v1.2.2");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=tydz sposob=panel", "linii=2000", "", od), "log: zdarzenie=pobrano tryb=tydz sposob=panel ... linii=2000");
  info("%s", liniaLogu("tag=WYKRESY zdarzenie=pobrano", od).c_str());

  printf("  przerwa w danych (centrala nie pracowala 30 minut):\n");
  ustawC(0, [](Centrala& x) { x.histDziuraOd = 700; x.histDziuraIle = 30; });
  dotknijWykresu();
  od = pokazWykres("DZIENNY", 3000);
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorcaV122("dzien_przerwa_zewn"), "ZEWN"),
          "wykres z przerwa taki sam jak w v1.2.2 (linia przerwana w tym samym miejscu)");
  ustawC(0, [](Centrala& x) { x.histDziuraOd = -1; x.histDziuraIle = 0; });

  printf("  polaczenie zerwane w srodku 51. wiersza starego CSV:\n");
  {
    // Urywamy zaraz po "HH:MM,-" 51. wiersza. Gdyby panel potraktowal ten
    // ogryzek jak wiersz, dorysowalby 51. punkt o wartosci 0.
    const std::string csv = csvKrotki(1440, -1, 0);
    size_t poczatek51 = 0;
    for (int i = 0; i < 50; i++) poczatek51 = csv.find('\n', poczatek51) + 1;
    const long urwij = (long)poczatek51 + 7;
    std::vector<int> maByc;
    for (const std::string& linia : podzielTekst(csv.substr(0, poczatek51), '\n'))
      if (!linia.empty()) maByc.push_back((int)lround(atof(podzielTekst(linia, ',')[1].c_str()) * 10.0));
    while (maByc.size() < 96) maByc.push_back(BRAK);
    sprawdz(csv.compare(poczatek51 + 5, 2, ",-") == 0, "(test) 51. wiersz zaczyna sie od \"HH:MM,-\"");
    ustawC(0, [urwij](Centrala& x) { x.histUrwijPo = urwij; });
    dotknijWykresu();
    od = pokazWykres("DZIENNY", 3000);
    sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), maByc, "ZEWN"), "wykres z 50 calych wierszy; urwany 51. wiersz nie jest danymi");
    bool dopisek = false;
    for (const std::string& t : napisyEkranu()) if (t.find("   NIEPEŁNE") != std::string::npos) dopisek = true;
    sprawdz(dopisek, "podpis pod wykresem z dopiskiem NIEPELNE");
    sprawdz(logMa("tag=WYKRESY lvl=WARN zdarzenie=pobrano_czesc tryb=dzien sposob=panel powod=urwana", "punktow=50 linii=50 ", "", od),
            "log: zdarzenie=pobrano_czesc powod=urwana ... punktow=50 linii=50");
    info("%s", liniaLogu("tag=WYKRESY lvl=WARN zdarzenie=pobrano_czesc", od).c_str());
    ustawC(0, [](Centrala& x) { x.histUrwijPo = -1; });
  }

  printf("  bardzo stara centrala: pod /api/history/panel oddaje caly krotki CSV z kodem 200:\n");
  ustawC(0, [](Centrala& x) { x.wersjaHistorii = HIST_PRZEDROSTEK; });
  dotknijWykresu();
  const Centrala przed = stanC(0);
  od = pokazWykres("TYGODNIOWY", 5000);
  c = stanC(0);
  sprawdz(logMa("tag=WYKRESY zdarzenie=stara_centrala kod=200", "", "", od), "log: zdarzenie=stara_centrala kod=200 (pierwsza linia to nie \"#panel-hist\")");
  sprawdz(c.nPanelHist == przed.nPanelHist + 1 && c.nHistDluga == przed.nHistDluga + 1, "panel nie czytal tej odpowiedzi dalej, tylko pobral /api/history/long");
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorcaV122("tydz_zewn"), "ZEWN"), "wykres tygodniowy taki sam jak w v1.2.2");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal");
}

// --- 28 --------------------------------------------------------------------
// Przerwy w pracy centrali i czujnik bez odczytu: linia ma byc przerwana tam,
// gdzie danych nie bylo, a nie poprowadzona "na skroty".
void scenariuszWykresyPrzerwy() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  const std::string tydz = wzorzec("tydz_przerwa.txt"), godz = wzorzec("godz_bez_czujnika.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["tydz"] = tydz; c.panelHist["godz"] = godz; });
  setup();
  biegnij(3000);
  otworzWykresy();
  kliknij("ZEWN");

  printf("  tydzien, w ktorym centrala byla wylaczona przez 1,5 doby:\n");
  size_t od = pokazWykres("TYGODNIOWY", 1000);
  const int przerw = ilePrzerwWeWzorcu(tydz);
  const std::vector<int> p = punktyWykresu(0);
  sprawdz(przerw == 19 && wykresWidoczny() && tesamePunkty(p, zWzorca(tydz, 1), "ZEWN"),
          "96 pozycji: 77 punktow i 19 przerw, dokladnie w miejscach podanych przez centrale");
  sprawdz(p.size() == 96 && p[41] != BRAK && p[42] == BRAK && p[60] == BRAK && p[61] != BRAK,
          "przerwa to 19 kolejnych pozycji (43. do 61. z 96) - os czasu jest rowna, 1,5 doby ma na niej swoja szerokosc");
  info("os czasu: %s", podpisyOsiTekst().c_str());
  sprawdz(osCzasuTo({"07.11", "08.11", "09.11", "10.11", "11.11", "12.11", "13.11"}), "os czasu: kreska o kazdej polnocy, podpisana data (07.11 ... 13.11)");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=tydz sposob=centrala punktow=77 przerw=19", "", "", od), "log: punktow=77 przerw=19");
  zrzutEkranu("tydzien_z_przerwa");

  printf("  godzina, w ktorej czujnik pokojowy przez pierwsze pol godziny nie dawal odczytu:\n");
  dotknijWykresu();
  sprawdz(kliknij("POKÓJ"), "dobrana seria Wewnetrzna (pokoj)");
  od = pokazWykres("GODZINNY", 1000);
  const std::vector<int> zewn = punktyWykresu(0), pokoj = punktyWykresu(1);
  sprawdz(tesamePunkty(zewn, zWzorca(godz, 1), "ZEWN") && ilePunktow(zewn) == 96, "ZEWN: pelne 96 punktow (3,0)");
  sprawdz(tesamePunkty(pokoj, zWzorca(godz, 19), "POKÓJ"), "Wewnetrzna: brak punktow tam, gdzie centrala podala \"nan\", potem 21,5");
  sprawdz(pokoj.size() == 96 && pokoj[0] == BRAK && pokoj[40] == BRAK && pokoj[95] == 215 && ilePunktow(pokoj) > 40 && ilePunktow(pokoj) < 56,
          "linia czujnika zaczyna sie w polowie wykresu - nie jest dociagnieta do zera ani do poprzedniej wartosci");
  lv_obj_t* wykres = znajdzWykres(lv_scr_act());
  const lv_chart_t* dane = (const lv_chart_t*)wykres;
  info("zakres lewej osi: %d .. %d (x0,1 C)", wykres ? (int)dane->ymin[0] : 0, wykres ? (int)dane->ymax[0] : 0);
  sprawdz(wykres != nullptr && dane->ymin[0] >= 10 && dane->ymin[0] <= 13 && dane->ymax[0] >= 232 && dane->ymax[0] <= 235,
          "zakres osi policzony z prawdziwych wartosci (3,0..21,5 + margines), brak odczytu go nie psuje");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=godz sposob=centrala punktow=96 przerw=0", "", "", od), "log: punktow=96 przerw=0");
  sprawdz(wykres != nullptr && lv_obj_get_style_width(wykres, LV_PART_INDICATOR) == 0, "ciagle dane: bez znacznikow punktow (sama linia)");
  zrzutEkranu("czujnik_bez_odczytu");

  // [v1.5.8] Zdjecie z 22.11 (centrala 3.58.10, dlugi bufor zapelniony
  // dopiero od 3 dni, z przerwami): 9 punktow + 87 przerw. LVGL nie rysuje
  // punktu bez sasiada - na ekranie byly tylko "kropki" (pary punktow) i
  // pionowa kreska przy prawej krawedzi (dwa sasiednie punkty o bardzo
  // roznych wartosciach). Samotne punkty maja byc widoczne jako znaczniki.
  printf("  tydzien jak na zdjeciu z 22.11: 9 punktow z danymi, 87 przerw, pojedyncze punkty miedzy przerwami:\n");
  {
    std::string rzadki;
    size_t poz = 0; int nr = -1;   // nr = numer pozycji (0..95), -1 = naglowek
    const std::set<int> zostaw = {20, 21, 38, 65, 66, 80, 93, 94, 95};   // pozycje 42..60 to i tak przerwa we wzorcu
    while (poz < tydz.size()) {
      size_t k = tydz.find('\n', poz);
      if (k == std::string::npos) k = tydz.size();
      std::string linia = tydz.substr(poz, k - poz);
      poz = k + 1;
      if (nr < 0 || linia.rfind("#koniec", 0) == 0) { rzadki += linia + "\n"; nr++; continue; }
      if (zostaw.count(nr) && linia.rfind("#przerwa", 0) != 0) rzadki += linia + "\n"; else rzadki += "#przerwa\n";
      nr++;
    }
    ustawC(0, [&](Centrala& c) { c.panelHist["tydz"] = rzadki; });
  }
  dotknijWykresu();
  od = pokazWykres("TYGODNIOWY", 1000);
  const std::vector<int> rz = punktyWykresu(0);
  sprawdz(wykresWidoczny() && rz.size() == 96 && ilePunktow(rz) == 9 && rz[38] != BRAK && rz[37] == BRAK && rz[39] == BRAK,
          "96 pozycji, 9 z danymi, m.in. samotny punkt nr 39 (sasiedzi to przerwy)");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=tydz sposob=centrala punktow=9 przerw=87", "", "", od), "log: punktow=9 przerw=87");
  wykres = znajdzWykres(lv_scr_act());
  sprawdz(wykres != nullptr && lv_obj_get_style_width(wykres, LV_PART_INDICATOR) == 4, "sa samotne punkty -> znaczniki punktow 4px wlaczone (kazdy punkt widac)");
  info("os czasu: %s", podpisyOsiTekst().c_str());
  sprawdz(osCzasuTo({"07.11", "08.11", "09.11", "10.11", "11.11", "12.11", "13.11"}), "os czasu bez zmian: daty o polnocy (przerwy maja swoje miejsce na osi)");
  zrzutEkranu("tydzien_rzadkie_dane");
}

// --- 29 --------------------------------------------------------------------
// Centrala odpowiada poprawnie, ale nie ma z czego zrobic wykresu - albo nie
// ma na to pamieci. Kazdy przypadek ma wlasny napis (w v1.2.2 wszystko
// konczylo sie na "Brak danych (WiFi/centrala niedostepna)").
void scenariuszWykresyBrakDanych() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  const std::string pusta = wzorzec("dzien_pusta.txt"), jedna = wzorzec("godz_jedna_probka.txt"), bezZegara = wzorzec("dzien_bez_zegara.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = pusta; c.panelHist["godz"] = jedna; c.panelHist["tydz"] = pusta; });
  setup();
  biegnij(3000);
  otworzWykresy();
  kliknij("ZEWN");

  printf("  centrala swiezo po pierwszym uruchomieniu (historia pusta):\n");
  size_t od = pokazWykres("DZIENNY", 1000);
  sprawdz(!wykresWidoczny() && ekranMa("Centrala nie ma jeszcze danych z tego zakresu\n(pierwszy pomiar zapisuje minutę po starcie)"),
          "zamiast wykresu: \"Centrala nie ma jeszcze danych z tego zakresu (pierwszy pomiar zapisuje minute po starcie)\"");
  sprawdz(logMa("tag=WYKRESY zdarzenie=brak_danych tryb=dzien sposob=centrala przyczyna=pusto", "", "", od) && !logMa("zdarzenie=blad", "", "", od),
          "log: zdarzenie=brak_danych przyczyna=pusto (to nie blad)");
  sprawdz(stanC(0).nHistKrotka == 0, "panel nie probuje wtedy starego sposobu");

  printf("  to samo, gdy centrala ma wylaczony zapis historii na flash (w naglowku odpowiedzi fs=0):\n");
  const std::string pustaBezFs = wzorzec("dzien_pusta_bez_fs.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = pustaBezFs; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 1000);
  sprawdz(!wykresWidoczny() && ekranMa("Centrala nie ma jeszcze danych z tego zakresu\n(pierwszy pomiar zapisuje minutę po starcie)\n\n"
                                       "Zapis historii na flash jest w centrali wyłączony:\npo jej restarcie historia zaczyna się od zera"),
          "napis dopowiada: \"Zapis historii na flash jest w centrali wylaczony: po jej restarcie historia zaczyna sie od zera\"");
  zrzutEkranu("zapis_wylaczony");   // najdluzszy napis tego ekranu - widac, czy sie miesci
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = pusta; });

  printf("  jeden pomiar:\n");
  dotknijWykresu();
  od = pokazWykres("GODZINNY", 1000);
  sprawdz(!wykresWidoczny() && ekranMa("Za mało danych na wykres (jeden pomiar)\nSpróbuj za kilka minut"), "napis: \"Za malo danych na wykres (jeden pomiar) / Sprobuj za kilka minut\"");
  sprawdz(logMa("tag=WYKRESY zdarzenie=brak_danych tryb=godz sposob=centrala przyczyna=za_malo", "", "", od), "log: zdarzenie=brak_danych przyczyna=za_malo");

  printf("  centrala bez ustawionego zegara (30 pomiarow z czasem 0):\n");
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = bezZegara; });
  dotknijWykresu();
  od = pokazWykres("DZIENNY", 1000);
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorca(bezZegara, 1), "ZEWN"), "wykres jest: 96 punktow, wartosci rosna od 0,0");
  sprawdz(ekranMa("czas nieznany (zegar centrali nieustawiony)"), "podpis: \"czas nieznany (zegar centrali nieustawiony)\"");
  zrzutEkranu("bez_zegara");

  printf("  centrali zabraklo pamieci na odpowiedz (HTTP 503):\n");
  ustawC(0, [](Centrala& c) { c.panelHistKod = 503; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 1000);
  sprawdz(!wykresWidoczny() && ekranMa("Centrali zabrakło pamięci na wykres (HTTP 503)\nSpróbuj ponownie"), "napis: \"Centrali zabraklo pamieci na wykres (HTTP 503) / Sprobuj ponownie\"");
  sprawdz(logMa("tag=WYKRESY lvl=WARN zdarzenie=blad tryb=dzien sposob=centrala przyczyna=http kod=503", "", "", od), "log: zdarzenie=blad przyczyna=http kod=503");
  sprawdz(stanC(0).nHistKrotka == 0 && stanC(0).nHistDluga == 0, "panel NIE siega wtedy po caly CSV (centrala zna adres, tylko nie ma pamieci)");
  ustawC(0, [](Centrala& c) { c.panelHistKod = 200; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 1000);
  sprawdz(wykresWidoczny(), "ponowna proba, gdy centrala ma juz pamiec: wykres");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal");
}

// --- 30 --------------------------------------------------------------------
// Odpowiedz centrali nie dochodzi cala albo wcale. Panel ma to nazwac po
// imieniu, nie rysowac wykresu z kawalka i ani na chwile nie przestac
// obslugiwac ekranu i /api/status.
void scenariuszWykresyBledySieci() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  const std::string dzien = wzorzec("dzien.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = dzien; });
  setup();
  biegnij(3000);
  otworzWykresy();
  kliknij("ZEWN");

  printf("  polaczenie zerwane w polowie odpowiedzi (przyszlo 9000 z 18207 B):\n");
  ustawC(0, [](Centrala& c) { c.histUrwijPo = 9000; });
  size_t od = pokazWykres(nullptr, 1000);
  sprawdz(!wykresWidoczny() && ekranMa("Odpowiedź centrali urwała się w połowie\nSpróbuj ponownie"), "napis: \"Odpowiedz centrali urwala sie w polowie / Sprobuj ponownie\" - wykresu z kawalka nie ma");
  sprawdz(logMa("tag=WYKRESY lvl=WARN zdarzenie=blad tryb=dzien sposob=centrala przyczyna=urwana kod=200", "", "", od), "log: zdarzenie=blad przyczyna=urwana kod=200");
  info("%s", liniaLogu("tag=WYKRESY lvl=WARN zdarzenie=blad", od).c_str());

  printf("  to samo, gdy centrala nie podaje dlugosci odpowiedzi (brak Content-Length):\n");
  ustawC(0, [](Centrala& c) { c.histBezDlugosci = true; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 1000);
  sprawdz(!wykresWidoczny() && ekranMa("Odpowiedź centrali urwała się w połowie\nSpróbuj ponownie"), "tez rozpoznane (brakuje linii \"#koniec\")");
  ustawC(0, [](Centrala& c) { c.histUrwijPo = -1; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 1000);
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorca(dzien, 1), "ZEWN"), "cala odpowiedz bez Content-Length: wykres, 96 punktow");
  ustawC(0, [](Centrala& c) { c.histBezDlugosci = false; c.histCrlf = true; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 1000);
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorca(dzien, 1), "ZEWN"), "linie zakonczone CR LF: wykres, 96 punktow");
  ustawC(0, [](Centrala& c) { c.histCrlf = false; });

  printf("  centrala milknie w polowie odpowiedzi (polaczenie otwarte, dane nie plyna):\n");
  ustawC(0, [](Centrala& c) { c.histZamilknijPo = 9000; });
  dotknijWykresu();
  int statusPrzed = stanC(0).nStatus;
  od = pokazWykres(nullptr, 3000);
  const lv_obj_t* postep = znajdzEtykiete(lv_scr_act(), "Ładowanie danych z centrali...\n");
  const std::string postepTekst = postep ? std::string(lv_label_get_text(postep)).substr(31) : "(brak napisu)";
  info("druga linia napisu: \"%s\"", postepTekst.c_str());
  sprawdz(!wykresWidoczny() && postepTekst.find("wierszy (9 kB)") != std::string::npos, "po 3 s pod \"Ladowanie danych z centrali...\" widac, ile doszlo (9 kB)");
  zrzutEkranu("w_trakcie_pobierania");
  biegnij(4000);
  sprawdz(!wykresWidoczny() && ekranMa("Centrala nie odpowiedziała w czasie\nSpróbuj ponownie"), "po 6 s ciszy: \"Centrala nie odpowiedziala w czasie / Sprobuj ponownie\"");
  sprawdz(logMa("tag=WYKRESY lvl=WARN zdarzenie=blad tryb=dzien sposob=centrala przyczyna=limit_czasu kod=200 etap=p", "", "", od), "log: przyczyna=limit_czasu etap=p");
  sprawdz(stanC(0).nStatus >= statusPrzed + 3, "przez te 7 s panel dalej odpytywal /api/status (w v1.2.2 petla stala)");
  ustawC(0, [](Centrala& c) { c.histZamilknijPo = -1; });

  printf("  centrala przyjmuje zapytanie i nie odpowiada wcale:\n");
  ustawC(0, [](Centrala& c) { c.histZwlokaMs = 60000; });
  dotknijWykresu();
  statusPrzed = stanC(0).nStatus;
  od = pokazWykres(nullptr, 7000);
  sprawdz(!wykresWidoczny() && ekranMa("Centrala nie odpowiedziała w czasie\nSpróbuj ponownie"), "po 6 s: \"Centrala nie odpowiedziala w czasie / Sprobuj ponownie\"");
  sprawdz(logMa("tag=WYKRESY lvl=WARN zdarzenie=blad tryb=dzien sposob=centrala przyczyna=limit_czasu kod=0 etap=h", "", "", od), "log: przyczyna=limit_czasu kod=0 etap=h");
  sprawdz(stanC(0).nStatus >= statusPrzed + 3, "/api/status odpytywany przez caly ten czas");
  ustawC(0, [](Centrala& c) { c.histZwlokaMs = 0; });

  printf("  pod adresami historii odpowiada cos, co nie jest centrala pieca (strona HTML):\n");
  ustawC(0, [](Centrala& c) { c.histHtml = true; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 2000);
  sprawdz(!wykresWidoczny() && ekranMa("Centrala odpowiedziała czymś innym niż dane wykresu"), "napis: \"Centrala odpowiedziala czyms innym niz dane wykresu\" (v1.2.2 rysowal z takiej strony wykres - patrz wykresy_stary_csv)");
  zrzutEkranu("zla_odpowiedz");
  sprawdz(logMa("tag=WYKRESY lvl=WARN zdarzenie=blad tryb=dzien sposob=panel przyczyna=zla_odpowiedz", "", "", od), "log: przyczyna=zla_odpowiedz");
  ustawC(0, [](Centrala& c) { c.histHtml = false; });

  printf("  po wszystkich bledach - zwykla odpowiedz:\n");
  dotknijWykresu();
  od = pokazWykres(nullptr, 1000);
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorca(dzien, 1), "ZEWN"), "wykres, 96 punktow - zaden blad nie zostawil sladu");

  printf("  brak WiFi (centrala wylaczona):\n");
  dotknijWykresu();
  g_atrapa.eter.clear();
  biegnij(4000);
  sprawdz(WiFi.status() != WL_CONNECTED, "panel wie, ze nie ma polaczenia WiFi");
  const int zapytanPrzed = stanC(0).nPanelHist;
  od = pokazWykres(nullptr, 300);
  sprawdz(!wykresWidoczny() && ekranMa("Brak połączenia z siecią centrali (WiFi)"), "napis od razu: \"Brak polaczenia z siecia centrali (WiFi)\"");
  sprawdz(logMa("tag=WYKRESY lvl=WARN zdarzenie=blad tryb=dzien sposob=centrala przyczyna=brak_wifi", "", "", od) && stanC(0).nPanelHist == zapytanPrzed,
          "log: przyczyna=brak_wifi; zadne zapytanie nie wyszlo");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal w calym scenariuszu");
}

// --- [v1.5.6] wykres ponawiany po czkawce AP ---------------------------------
// Zgloszenie z plytki (v1.5.5): "klikam wykres, pisze 'Centrala nie przyjela
// polaczenia' i dopiero za ktoryms razem pojawiaja sie wykresy". Te same
// czkawki AP co przy poleceniach (v1.5.5): zapytanie o historie nie dochodzi
// do centrali. Panel ma sprobowac sam, do 3 razy, zanim pokaze napis.
void scenariuszWykresyPonowienie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  const std::string dzien = wzorzec("dzien.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = dzien; });
  setup();
  biegnij(3000);
  otworzWykresy();
  kliknij("ZEWN");

  printf("  dwa pierwsze zapytania centrala zamyka bez odpowiedzi, trzecie przechodzi:\n");
  ustawC(0, [](Centrala& c) { c.histOdrzucRazy = 2; });
  size_t od = pokazWykres(nullptr, 250);   // 1. proba pada od razu, 2. rusza po 500 ms
  const lv_obj_t* nap = znajdzEtykiete(lv_scr_act(), "Ładowanie danych z centrali...\n");
  info("napis po 0,25 s: \"%s\"", nap ? lv_label_get_text(nap) : "(brak)");
  sprawdz(!wykresWidoczny() && nap != nullptr && std::string(lv_label_get_text(nap)).find("próba 2 z 3") != std::string::npos,
          "w trakcie: \"Ladowanie danych z centrali... / Centrala nie odpowiedziala, proba 2 z 3\" - nie napis o bledzie");
  biegnij(3000);
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorca(dzien, 1), "ZEWN"), "wykres jest, 96 punktow - bez dotykania ekranu drugi raz");
  sprawdz(stanC(0).nHistOdrzuconych == 2 && stanC(0).nPanelHist == 1, "centrala: 2 zamkniete polaczenia + 1 obsluzone zapytanie");
  sprawdz(ileLinii("tag=WYKRESY zdarzenie=ponowienie", "proba=2/3", "powod=brak_polaczenia", od) == 1 &&
              ileLinii("tag=WYKRESY zdarzenie=ponowienie", "proba=3/3", "", od) == 1,
          "log: ponowienie proba=2/3 i 3/3 (powod=brak_polaczenia)");
  info("%s", liniaLogu("tag=WYKRESY zdarzenie=ponowienie", od).c_str());
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=dzien sposob=centrala punktow=96", "", "", od), "log: pobrano punktow=96");
  sprawdz(!logMa("tag=WYKRESY lvl=WARN zdarzenie=blad", "", "", od), "bez wpisu zdarzenie=blad");
  zrzutEkranu("1_po_ponowieniu");

  printf("  centrala nie przyjmuje zadnego z trzech zapytan:\n");
  ustawC(0, [](Centrala& c) { c.histOdrzucRazy = 10; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 3000);
  sprawdz(!wykresWidoczny() && ekranMa("Centrala nie przyjęła połączenia\nSpróbuj ponownie"), "po 3 probach napis \"Centrala nie przyjela polaczenia / Sprobuj ponownie\"");
  sprawdz(ileLinii("tag=WYKRESY zdarzenie=ponowienie", "", "", od) == 2 &&
              logMa("tag=WYKRESY lvl=WARN zdarzenie=blad tryb=dzien sposob=centrala przyczyna=brak_polaczenia", "prob=3", "", od),
          "log: dwa ponowienia, potem zdarzenie=blad przyczyna=brak_polaczenia prob=3");
  info("%s", liniaLogu("tag=WYKRESY lvl=WARN zdarzenie=blad", od).c_str());
  sprawdz(stanC(0).histOdrzucRazy == 7, "centrala dostala dokladnie 3 polaczenia - nie wiecej");
  ustawC(0, [](Centrala& c) { c.histOdrzucRazy = 0; });

  printf("  odpowiedz urwana w polowie NIE jest ponawiana (centrala pracuje, to nie czkawka):\n");
  ustawC(0, [](Centrala& c) { c.histUrwijPo = 9000; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 1500);
  sprawdz(!wykresWidoczny() && ekranMa("Odpowiedź centrali urwała się w połowie\nSpróbuj ponownie") &&
              ileLinii("tag=WYKRESY zdarzenie=ponowienie", "", "", od) == 0,
          "napis o urwanej odpowiedzi od razu, bez ponowien");
  ustawC(0, [](Centrala& c) { c.histUrwijPo = -1; });

  printf("  zapytanie przyjete, ale bez odpowiedzi przez 6 s - tez bez ponowien (centrala pracuje, tylko wolno):\n");
  ustawC(0, [](Centrala& c) { c.histZwlokaMs = 60000; });
  dotknijWykresu();
  od = pokazWykres(nullptr, 7000);
  sprawdz(!wykresWidoczny() && ekranMa("Centrala nie odpowiedziała w czasie\nSpróbuj ponownie") &&
              ileLinii("tag=WYKRESY zdarzenie=ponowienie", "", "", od) == 0,
          "po 6 s napis \"Centrala nie odpowiedziala w czasie\", zero ponowien");
  ustawC(0, [](Centrala& c) { c.histZwlokaMs = 0; });

  printf("  wyjscie z ekranu w czasie odstepu przed ponowieniem:\n");
  ustawC(0, [](Centrala& c) { c.histOdrzucRazy = 10; });
  dotknijWykresu();
  const int przed = stanC(0).nHistOdrzuconych;
  od = pokazWykres(nullptr, 200);
  sprawdz(logMa("tag=WYKRESY zdarzenie=ponowienie", "proba=2/3", "", od), "pierwsza proba padla, panel czeka z druga");
  dotknijWykresu();   // uzytkownik wraca do wyboru serii
  biegnij(2000);
  sprawdz(logMa("tag=WYKRESY zdarzenie=przerwano powod=wyjscie_z_ekranu", "", "", od), "log: przerwano powod=wyjscie_z_ekranu");
  sprawdz(stanC(0).nHistOdrzuconych == przed + 1, "po wyjsciu z ekranu zadne kolejne zapytanie nie poszlo");
  ustawC(0, [](Centrala& c) { c.histOdrzucRazy = 0; });
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal w calym scenariuszu");
}

// --- 30b -------------------------------------------------------------------
// [v1.5.7] Centrala zajeta wysylaniem historii nie odpowiada na /api/status.
// Log z plytki 22.11 (v1.5.6): w srodku pobierania wykresu (8 z 16 linii)
// panel wymusil ponowne polaczenie WiFi, bo status milczal 12 s - pobieranie
// padlo ("urwana ... errno=113"), WiFi na kilka sekund zerwane, kolejne proby
// wykresu "brak_wifi". Teraz kazdy bajt historii (i kazda odpowiedz na
// polecenie) zeruje licznik milczenia: dopoki centrala cokolwiek przysyla,
// panel nie zrywa z nia polaczenia. Starsza centrala i wolne lacze, zeby
// pobieranie trwalo dluzej niz prog 12 s.
void scenariuszWykresyCentralaZajeta() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustawC(0, [](Centrala& c) { c.wersjaHistorii = HIST_302; c.histBajtowNaMs = 15.0; });   // 352 kB przy 15 kB/s: ok. 23 s (limit calosci 20 s)
  setup();
  biegnij(3000);
  otworzWykresy();
  kliknij("ZEWN");

  printf("  status milczy, a historia plynie (centrala zajeta wysylaniem wykresu):\n");
  ustawC(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; });
  const int rozlaczenPrzed = g_atrapa.liczbaDisconnect;
  size_t od = pokazWykres("TYGODNIOWY", 15000);
  sprawdz(logMa("tag=PANEL lvl=WARN", "zdarzenie=dane_nieaktualne", "przyczyna=milczy", od),
          "po 10 s bez statusu kafelki \"--\" i log dane_nieaktualne (status NAPRAWDE jest stary)");
  sprawdz(!logMa("zdarzenie=wymuszam_polaczenie", "", "", od) && g_atrapa.liczbaDisconnect == rozlaczenPrzed,
          "po 15 s BEZ wymuszam_polaczenie: bajty historii dowodza, ze centrala zyje (v1.5.6 zrywalo WiFi w 12. sekundzie)");
  sprawdz(!wykresWidoczny() && znajdzEtykiete(lv_scr_act(), "Ładowanie danych z centrali...\n") != nullptr,
          "pobieranie nadal trwa - nie zostalo zerwane");
  biegnij(6000);
  sprawdz(wykresWidoczny(), "po 21 s jest wykres z tego, co doszlo (limit calosci 20 s)");
  sprawdz(!logMa("tag=WYKRESY lvl=WARN zdarzenie=blad", "przyczyna=urwana", "", od) &&
              !logMa("tag=WYKRESY lvl=WARN zdarzenie=blad", "przyczyna=brak_wifi", "", od) &&
              !logMa("zdarzenie=wymuszam_polaczenie", "", "", od),
          "bez bledow urwana/brak_wifi i nadal bez wymuszania polaczenia");
  zrzutEkranu("1_wykres_mimo_ciszy_statusu");

  printf("  historia skonczona, status dalej milczy - drabina ratunkowa liczy od OSTATNIEGO znaku zycia:\n");
  od = g_atrapa.serial.size();
  biegnij(14000);
  info("%s", liniaLogu("zdarzenie=wymuszam_polaczenie", od).c_str());
  sprawdz(logMa("tag=WIFI lvl=WARN", "zdarzenie=wymuszam_polaczenie", "nr=1 szukam=ten_sam_bssid", od),
          "12 s po ostatnim bajcie historii: wymuszam_polaczenie nr=1 (teraz centrala naprawde milczy)");

  printf("  status wraca:\n");
  ustawC(0, [](Centrala& c) { c.trybStatus = TRYB_OK; });
  biegnij(8000);
  sprawdz(logMa("tag=PANEL zdarzenie=dane_wrocily", "", "", od), "log: dane_wrocily");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal w calym scenariuszu");
}

// --- 31 --------------------------------------------------------------------
// Wyjscie z wykresu w trakcie pobierania i pobieranie, ktore nie miesci sie w
// limicie czasu. Starsza centrala i wolne lacze, zeby pobieranie trwalo.
void scenariuszWykresyWyjscieWTrakcie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustawC(0, [](Centrala& c) { c.wersjaHistorii = HIST_302; c.histBajtowNaMs = 15.0; });   // 15 kB/s: 352 kB szloby ok. 23 s
  setup();
  biegnij(3000);
  otworzWykresy();
  kliknij("ZEWN");

  printf("  dotkniecie ekranu w trakcie pobierania:\n");
  size_t od = pokazWykres("TYGODNIOWY", 2000);
  const lv_obj_t* napis = znajdzEtykiete(lv_scr_act(), "Ładowanie danych z centrali...\n");
  const std::string postep1 = napis ? lv_label_get_text(napis) : "";
  biegnij(2000);
  napis = znajdzEtykiete(lv_scr_act(), "Ładowanie danych z centrali...\n");
  const std::string postep2 = napis ? lv_label_get_text(napis) : "";
  info("po 2 s: \"%s\", po 4 s: \"%s\"", postep1.substr(postep1.find('\n') + 1).c_str(), postep2.substr(postep2.find('\n') + 1).c_str());
  sprawdz(!postep1.empty() && !postep2.empty() && postep1 != postep2, "napis \"Ladowanie...\" pokazuje rosnaca liczbe wierszy i kB");
  sprawdz(dotknijWykresu() && znajdzEtykiete(lv_scr_act(), "POKAŻ WYKRES") != nullptr, "dotkniecie dziala od razu: powrot do wyboru serii");
  biegnij(200);
  Centrala c = stanC(0);
  sprawdz(logMa("tag=WYKRESY zdarzenie=przerwano powod=wyjscie_z_ekranu tryb=tydz", "", "", od), "log: zdarzenie=przerwano powod=wyjscie_z_ekranu");
  // nHistWyslanych == 1 to odpowiedz 302 na /api/history/panel; CSV nie zostal wyslany do konca.
  sprawdz(c.nHistDluga == 1 && c.nHistPorzuconych == 1 && c.nHistWyslanych == 1, "panel zamknal polaczenie z /api/history/long - nie pobiera dalej w tle");

  printf("  zaraz potem inny zakres:\n");
  ustawC(0, [](Centrala& x) { x.histBajtowNaMs = 0; });
  od = pokazWykres("GODZINNY", 3000);
  sprawdz(wykresWidoczny() && tesamePunkty(punktyWykresu(0), zWzorcaV122("godz_zewn"), "ZEWN"), "wykres godzinny poprawny - nic z przerwanego pobierania do niego nie trafilo");

  printf("  pobieranie dluzsze niz limit 20 s (wolne lacze 15 kB/s, 352 kB):\n");
  ustawC(0, [](Centrala& x) { x.histBajtowNaMs = 15.0; });
  dotknijWykresu();
  const int statusPrzed = stanC(0).nStatus;
  od = pokazWykres("TYGODNIOWY", 19000);
  sprawdz(!wykresWidoczny() && znajdzEtykiete(lv_scr_act(), "Ładowanie danych z centrali...\n") != nullptr, "po 19 s jeszcze trwa");
  biegnij(2000);
  sprawdz(wykresWidoczny(), "po 21 s jest wykres z tego, co doszlo");
  bool dopisek = false;
  for (const std::string& s : napisyEkranu()) if (s.find("   NIEPEŁNE") != std::string::npos) { dopisek = true; info("podpis: \"%s\"", s.c_str()); }
  sprawdz(dopisek, "podpis pod wykresem konczy sie slowem NIEPELNE (v1.2.2 rysowal kawalek bez slowa)");
  sprawdz(logMa("tag=WYKRESY lvl=WARN zdarzenie=pobrano_czesc tryb=tydz sposob=panel powod=limit_czasu etap=c", "", "", od), "log: zdarzenie=pobrano_czesc powod=limit_czasu etap=c");
  info("%s", liniaLogu("tag=WYKRESY lvl=WARN zdarzenie=pobrano_czesc", od).c_str());
  sprawdz(stanC(0).nStatus >= statusPrzed + 8, "przez 21 s pobierania panel dalej odpytywal /api/status");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog (15 s) nie zadzialal, choc pobieranie trwalo 20 s");
  sprawdz(lv_scr_act() != drugiPulpit(), "ekran Wykresy nie zamknal sie sam w trakcie");
  biegnij(31000);
  sprawdz(!wykresWidoczny(), "po 30 s bez dotyku wykres sie zamyka (jak dotad)");
}

// --- 32 --------------------------------------------------------------------
// Alarm w trakcie pobierania danych do wykresu. W v1.2.2 petla stala do konca
// pobierania, wiec panel dowiadywal sie o alarmie dopiero potem.
void scenariuszWykresyAlarmWTrakcie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustawC(0, [](Centrala& c) { c.wersjaHistorii = HIST_302; c.histBajtowNaMs = 15.0; });
  setup();
  biegnij(3000);
  otworzWykresy();
  kliknij("ZEWN");
  const size_t od = pokazWykres("TYGODNIOWY", 2000);
  sprawdz(znajdzEtykiete(lv_scr_act(), "Ładowanie danych z centrali...\n") != nullptr && pamiec::zyweBuforyWykresow() == 8, "pobieranie trwa (8 buforow punktow)");
  ustaw(0, [](Centrala& c) { c.tOgrz = 134.0; c.alarmOgrzewanie = true; });
  biegnij(3000);
  sprawdz(ekranMa("PRZEGRZANIE"), "ekran alarmu pojawia sie w ciagu 3 s, mimo trwajacego pobierania");
  sprawdz(pamiec::zyweBuforyWykresow() == 0, "bufory wykresow zwolnione");
  sprawdz(logMa("tag=WYKRESY zdarzenie=przerwano powod=wyjscie_z_ekranu", "", "", od), "log: zdarzenie=przerwano powod=wyjscie_z_ekranu");
  biegnij(500);
  sprawdz(stanC(0).nHistPorzuconych == 1, "polaczenie z historia zamkniete");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal");
}

// --- 33 --------------------------------------------------------------------
// Stary CSV podany ekranowi Wykresy WPROST, bez sieci - ta sama droga, ktora
// main.cpp podaje linie odebrane od centrali. Dziala na zrodlach od v1.1.0.
//   - na biezacych zrodlach: sprawdza, ze wynik jest taki jak w v1.2.2;
//   - na zrodlach v1.2.2 w trybie obserwacji: ZAPISUJE punkty do pliku
//     punkty.txt w katalogu wynikow - tak powstal wzorce_v122/punkty.txt
//     (polecenie: wzorce_v122/CZYTAJ.txt).
std::string g_csvDoPodania;
template <typename T> struct ArgumentCb;
template <typename A> struct ArgumentCb<void (*)(A)> { typedef A typ; };
void podajCsvWprost(ArgumentCb<WykresyFetchCb>::typ arg) {
#ifdef LVGL_WYKRESY_PUNKTOW
  const bool dlugi = (arg == LVGL_WYKRESY_TRYB_TYDZIEN);
#else
  const bool dlugi = arg;
#endif
  lvgl_dashboard_poc_wykresy_strumien_start(dlugi);
  uint32_t linii = 0;
  for (const std::string& linia : podzielTekst(g_csvDoPodania, '\n')) {
    if (linia.empty()) continue;
    lvgl_dashboard_poc_wykresy_strumien_linia(linia.c_str());
    linii++;
  }
#ifdef LVGL_WYKRESY_PUNKTOW
  lvgl_dashboard_poc_wykresy_strumien_koniec(dlugi, linii, LVGL_WYKRESY_OK, 0);
#else
  lvgl_dashboard_poc_wykresy_strumien_koniec(dlugi, linii);
#endif
}

void scenariuszWykresyStaryCsv() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(3000);
  { LiczFirmware licz; lvgl_dashboard_poc_ustaw_callback_wykresy_fetch(podajCsvWprost); }
  sprawdz(otworzWykresy(), "ekran Wykresy otwarty");
  kliknij("ZEWN");
  // nieCsv: to nie jest historia. v1.2.2 rysowal z tego wykres (co narysowal,
  // zapisuje wzorzec); biezace zrodla maja pokazac napis.
  struct Przypadek { const char* nazwa; const char* zakres; std::string csv; bool nieCsv; };
  const Przypadek przypadki[] = {
      {"dzien_zewn", "DZIENNY", csvKrotki(1440, -1, 0), false},
      {"godz_zewn", "GODZINNY", csvKrotki(1440, -1, 0), false},
      {"tydz_zewn", "TYGODNIOWY", csvDlugi(2000), false},
      {"dzien_przerwa_zewn", "DZIENNY", csvKrotki(1440, 700, 30), false},
      {"dzien_html_zewn", "DZIENNY", stronaHtml(), true},
  };
  std::string zapis;
  bool pierwszy = true;
  for (const Przypadek& p : przypadki) {
    if (!pierwszy) dotknijWykresu();
    pierwszy = false;
    g_csvDoPodania = p.csv;
    kliknij(p.zakres);
    kliknij("POKAŻ WYKRES");
    biegnij(200);
    const std::vector<int> punkty = punktyWykresu(0);
    zapis += std::string(p.nazwa) + ": " + punktyTekst(punkty) + "\n";
    info("%s: %d punktow na %zu pozycjach", p.nazwa, ilePunktow(punkty), punkty.size());
    if (g_obserwacje) continue;
    if (!p.nieCsv) {
      sprawdz(tesamePunkty(punkty, zWzorcaV122(p.nazwa), p.nazwa), (std::string(p.nazwa) + ": punkty takie same jak z v1.2.2").c_str());
      continue;
    }
    // Strona HTML zamiast CSV. Co z niej narysowal v1.2.2, mowi wzorzec
    // (wartosci x10: kazda linia tekstu strony stala sie punktem).
    const std::vector<int> stare = zWzorcaV122(p.nazwa);
    info("%s: v1.2.2 narysowal z tej strony %d punktow: %s", p.nazwa, ilePunktow(stare), punktyTekst(std::vector<int>(stare.begin(), stare.begin() + std::min<size_t>(stare.size(), 10))).c_str());
    sprawdz(ilePunktow(stare) > 0, (std::string(p.nazwa) + ": (wzorzec) v1.2.2 rysowal ze strony HTML wykres").c_str());
    sprawdz(!wykresWidoczny() && ekranMa("Centrala odpowiedziała czymś innym niż dane wykresu"),
            (std::string(p.nazwa) + ": teraz napis \"Centrala odpowiedziala czyms innym niz dane wykresu\", wykresu nie ma").c_str());
  }
  if (!g_katalogWyjscia.empty()) {
    const std::string sciezka = g_katalogWyjscia + "/punkty.txt";
    if (FILE* f = fopen(sciezka.c_str(), "wb")) { fwrite(zapis.data(), 1, zapis.size(), f); fclose(f); info("punkty zapisane: %s", sciezka.c_str()); }
  }
}

// --- 34 --------------------------------------------------------------------
// Centrala 3.58.5 tuz po restarcie, z wylaczonym zapisem historii na flash i
// starymi plikami sprzed 3 dni. Od 3.58.5 centrala konczy okno wykresu na
// BIEZACYM czasie, wiec panel dostaje odpowiedzi, jakich 3.58.4 nie wysylala:
// same linie "#przerwa" (ostatnia godzina) i przerwe siegajaca konca osi
// (tydzien). Firmware panelu jest ten sam (v1.3.0) - scenariusz sprawdza, ze
// radzi sobie z nimi bez zmian.
void scenariuszWykresyPoRestarcieCentrali() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  const std::string godz = wzorzec("godz_po_restarcie_pusto.txt"), tydz = wzorzec("tydz_po_restarcie.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["godz"] = godz; c.panelHist["tydz"] = tydz; });
  setup();
  biegnij(3000);
  otworzWykresy();
  kliknij("ZEWN");

  printf("  ostatnia godzina: centrala ma tylko historie sprzed 3 dni - odpowiedz to 96 linii \"#przerwa\":\n");
  const Centrala przed = stanC(0);
  size_t od = pokazWykres("GODZINNY", 1000);
  sprawdz(ilePrzerwWeWzorcu(godz) == 96 && ilePunktow(zWzorca(godz, 1)) == 0, "odpowiedz centrali: 96 przerw, zadnego wiersza z danymi");
  sprawdz(!wykresWidoczny() && ekranMa("Centrala nie ma jeszcze danych z tego zakresu\n(pierwszy pomiar zapisuje minutę po starcie)\n\n"
                                       "Zapis historii na flash jest w centrali wyłączony:\npo jej restarcie historia zaczyna się od zera"),
          "zamiast wykresu napis: \"Centrala nie ma jeszcze danych z tego zakresu...\" z dopowiedzeniem o wylaczonym zapisie (fs=0)");
  sprawdz(logMa("tag=WYKRESY zdarzenie=brak_danych tryb=godz sposob=centrala przyczyna=pusto", "", "", od) && !logMa("zdarzenie=blad", "", "", od),
          "log: zdarzenie=brak_danych przyczyna=pusto (to nie blad)");
  sprawdz(stanC(0).nHistKrotka == przed.nHistKrotka && stanC(0).nHistDluga == przed.nHistDluga, "panel nie pobiera wtedy calego CSV po staremu");
  zrzutEkranu("po_restarcie_godzina");

  printf("  tydzien: 4 dni starej historii, potem 3 dni bez danych az do teraz:\n");
  dotknijWykresu();
  od = pokazWykres("TYGODNIOWY", 1000);
  const std::vector<int> p = punktyWykresu(0);
  sprawdz(ilePrzerwWeWzorcu(tydz) == 41 && wykresWidoczny() && tesamePunkty(p, zWzorca(tydz, 1), "ZEWN"),
          "96 pozycji: 55 punktow i 41 przerw, dokladnie w miejscach podanych przez centrale");
  sprawdz(p.size() == 96 && p[0] == 20 && p[54] == 40 && p[55] == BRAK && p[95] == BRAK,
          "linia konczy sie po 4 dniach (55. pozycja z 96); ostatnie 3 dni sa puste - nie dociagniete do prawej krawedzi");
  info("os czasu: %s", podpisyOsiTekst().c_str());
  sprawdz(osCzasuTo({"07.11", "08.11", "09.11", "10.11", "11.11", "12.11", "13.11"}), "os czasu do 13.11 - konczy sie TERAZ, nie na ostatnim starym pomiarze");
  sprawdz(logMa("tag=WYKRESY zdarzenie=pobrano tryb=tydz sposob=centrala punktow=55 przerw=41", "", "", od), "log: punktow=55 przerw=41");
  sprawdz(g_atrapa.wdtZadzialal == 0, "watchdog nie zadzialal");
  zrzutEkranu("po_restarcie_tydzien");
}

#ifdef POMIAR_STERTY
// --- pomiar pamieci (tylko pomiar_pamieci.sh) -------------------------------
// 32-bitowy model firmware'u z licznikiem sterty. "Na ESP32" = tyle zajmuja te
// same bloki na sterycie ESP-IDF 5 (rozmiar do 4 bajtow w gore + 4 bajty
// naglowka). Nie ma tu WiFi ani lwIP plytki - one biora swoje osobno.
uint32_t g_pomiarBazaEsp = 0, g_pomiarBazaBloki = 0;
// Linia "POMIAR nazwa zywe=... blokow=... szczyt=..." - czyta ja pomiar_pamieci.sh.
// zywe   = ile pamieci firmware trzyma w tej chwili,
// szczyt = najwiecej naraz od poprzedniej migawki.
void migawka(const char* nazwa) {
  const uint32_t esp = pomiar_zywe_esp() - g_pomiarBazaEsp;
  const uint32_t szczyt = pomiar_szczyt_esp() - g_pomiarBazaEsp;
  printf("POMIAR %s zywe=%u blokow=%u szczyt=%u\n", nazwa, esp, pomiar_zywe_bloki() - g_pomiarBazaBloki, szczyt);
  if (!g_katalogWyjscia.empty()) {
    pomiar_zrzut((g_katalogWyjscia + "/pamiec_" + nazwa + ".txt").c_str(), 0);
    pomiar_zrzut((g_katalogWyjscia + "/pamiec_" + nazwa + "_szczyt.txt").c_str(), 1);
  }
  pomiar_zeruj_szczyty();
}

void scenariuszPomiarPamieci() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -33, 0));
  g_pomiarBazaEsp = pomiar_zywe_esp();
  g_pomiarBazaBloki = pomiar_zywe_bloki();
  pomiar_zeruj_szczyty();
  {
    LiczFirmware licz;
    setup();
  }
  migawka("po_setup");
  biegnij(20000);
  migawka("po_20s");
  biegnij(10000);
  migawka("cykl_10s");
  biegnij(600000);
  migawka("po_10min");
  ustaw(0, [](Centrala& c) { c.tOgrz = 134.0; c.alarmOgrzewanie = true; c.symulacja = SYM_OGRZ; });
  biegnij(10000);
  migawka("alarm_przegrzania");
  ustaw(0, [](Centrala& c) { c.tOgrz = 55.0; c.alarmOgrzewanie = false; c.symulacja = 0; });
  biegnij(10000);
  migawka("po_alarmie");
  // Ekran Wykresy: bufory punktow istnieja tylko, gdy jest otwarty.
  lv_obj_t* drugi = nullptr;
  if (lv_disp_t* d = lv_disp_get_default()) {
    for (uint32_t i = 0; i < d->screen_cnt; i++)
      if (znajdzEtykiete(d->screens[i], "WYKRESY") != nullptr && znajdzEtykiete(d->screens[i], "WYŚWIETLACZ") != nullptr) drugi = d->screens[i];
  }
  if (drugi != nullptr) {
    { LiczFirmware licz; lv_scr_load(drugi); }
    kliknij("WYKRESY");
    biegnij(2000);
    migawka("wykresy_otwarte");
    biegnij(30000);   // bezczynnosc zamyka Wykresy, potem drugi pulpit
    migawka("wykresy_zamkniete");
    // Jeszcze dwa razy: wielokrotne otwieranie nie moze zostawiac pamieci.
    for (int i = 0; i < 2; i++) {
      { LiczFirmware licz; lv_scr_load(drugi); }
      kliknij("WYKRESY");
      biegnij(32000);
    }
    migawka("wykresy_3_razy");

    // Pobranie danych do wykresu: ile pamieci bierze samo pobieranie i
    // rysowanie. Najpierw gotowe punkty z centrali 3.58.4, potem to samo po
    // staremu (caly CSV, 352 kB) ze starszej centrali.
    const std::string dzien = wzorzec("dzien.txt");
    ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = dzien; });
    { LiczFirmware licz; lv_scr_load(drugi); }
    kliknij("WYKRESY");
    biegnij(300);
    kliknij("ZEWN");
    kliknij("BOJLER");
    migawka("wykres_przed");
    kliknij("POKAŻ WYKRES");
    biegnij(1000);
    printf("POMIAR-INFO wykres_nowy widoczny=%d punktow=%d\n", wykresWidoczny() ? 1 : 0, ilePunktow(punktyWykresu(0)));
    migawka("wykres_nowy");
    dotknijWykresu();
    ustawC(0, [](Centrala& c) { c.wersjaHistorii = HIST_302; });
    kliknij("TYGODNIOWY");
    migawka("wykres_stary_przed");
    kliknij("POKAŻ WYKRES");
    biegnij(3000);
    printf("POMIAR-INFO wykres_stary widoczny=%d punktow=%d\n", wykresWidoczny() ? 1 : 0, ilePunktow(punktyWykresu(0)));
    migawka("wykres_stary");
    biegnij(60000);   // bezczynnosc zamyka wykres, ekran Wykresy i drugi pulpit
    migawka("wykres_po_zamknieciu");
    // Jeszcze piec wykresow (na zmiane oba sposoby): kolejne nie moga zostawiac pamieci.
    for (int i = 0; i < 5; i++) {
      ustawC(0, [i](Centrala& c) { c.wersjaHistorii = (i % 2 == 0) ? HIST_PANEL : HIST_302; });
      { LiczFirmware licz; lv_scr_load(drugi); }
      kliknij("WYKRESY");
      biegnij(300);
      kliknij(i % 2 == 0 ? "DZIENNY" : "TYGODNIOWY");
      kliknij("POKAŻ WYKRES");
      biegnij(3000);
      printf("POMIAR-INFO wykres_powtorka_%d widoczny=%d punktow=%d\n", i, wykresWidoczny() ? 1 : 0, ilePunktow(punktyWykresu(0)));
      biegnij(60000);
    }
    migawka("wykres_powtorki");
  }
}

// --- czy RAM-u starczy: przypadki (pomiar_pamieci.sh --przypadki) -----------
// Kazdy przypadek zostawia linie
//   PRZYPADEK nazwa szczyt=B po=B ...
// szczyt = najwiecej pamieci naraz w trakcie przypadku PONAD stan spoczynku
//          (pulpit glowny po starcie, miedzy odpytaniami centrali),
// po     = ile zostaje po przypadku ponad stan spoczynku.
// Liczone sa bloki, o ktore prosi firmware, LVGL i ArduinoJson ("bajty ESP",
// patrz pomiar_sterty.c). Pamieci WiFi i lwIP plytki tu nie ma - doliczana
// jest osobno w pomiar_pamieci.sh (SIEC_*).
// Calosc biegnie dwa razy: druga runda (linie PRZYPADEK2) pokazuje, czy po
// powtorzeniu tych samych czynnosci cos przybywa.
uint32_t g_przypBaza = 0;
const char* g_przypZnacznik = "PRZYPADEK";
void przypadekStart() { pomiar_zeruj_szczyty(); }
void przypadek(const char* nazwa, const char* fmt = nullptr, ...) __attribute__((format(printf, 2, 3)));
void przypadek(const char* nazwa, const char* fmt, ...) {
  char uwagi[500] = "";
  if (fmt != nullptr) {
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(uwagi, sizeof(uwagi), fmt, ap);
    va_end(ap);
  }
  printf("%s %s szczyt=%d po=%d %s\n", g_przypZnacznik, nazwa, (int)(pomiar_szczyt_esp() - g_przypBaza), (int)(pomiar_zywe_esp() - g_przypBaza), uwagi);
  fflush(stdout);
  pomiar_zeruj_szczyty();
}
// Wraca na pulpit glowny tak, jak robi to sam panel: przez bezczynnosc.
void wrocNaPulpit(lv_obj_t* pulpit) {
  for (int i = 0; i < 4 && lv_scr_act() != pulpit; i++) biegnij(16000);
  if (lv_scr_act() != pulpit) { LiczFirmware licz; lv_scr_load(pulpit); }
  biegnij(500);
}
// Ekran Wykresy otwarty na wyborze serii, z wybranymi 8 seriami (najwiecej,
// ile pozwala panel: 7 temperatur i cisnienie). Wybor serii zostaje w panelu
// po zamknieciu ekranu, wiec klikany jest tylko raz.
const char* const OSIEM_SERII[8] = {"ZEWN", "BOJLER", "PIEC CO", "PIEC CO ŚR.", "POWRÓT", "PANEL", "POKÓJ", "CIŚNIENIE"};
bool g_serieWybrane = false;
bool wykresyGotowe() {
  if (znajdzEtykiete(lv_scr_act(), "POKAŻ WYKRES") == nullptr) {
    dotknijWykresu();
    if (znajdzEtykiete(lv_scr_act(), "POKAŻ WYKRES") == nullptr && !otworzWykresy()) return false;
  }
  if (!g_serieWybrane) {
    for (const char* n : OSIEM_SERII) kliknij(n);
    g_serieWybrane = true;
    biegnij(300);
  }
  return true;
}
int ileSeriiZPunktami() {
  int n = 0;
  for (int k = 0; k < 8; k++) if (ilePunktow(punktyWykresu(k)) > 0) n++;
  return n;
}
// Linia logu z wynikiem pobierania (nie "zdarzenie=start").
std::string wynikWykresuZLogu(size_t od) {
  for (const char* z : {"zdarzenie=pobrano ", "zdarzenie=pobrano_czesc", "zdarzenie=brak_danych", "zdarzenie=blad", "zdarzenie=przerwano"}) {
    for (const std::string& linia : podzielTekst(g_atrapa.serial.substr(od), '\n'))
      if (linia.find("tag=WYKRESY") != std::string::npos && linia.find(z) != std::string::npos) {
        std::string w = linia.substr(linia.find("zdarzenie="));
        const size_t ram = w.find(" ram=");          // "ram=" w tym modelu to stala atrapy, nie pomiar
        if (ram != std::string::npos) w.resize(ram);
        const size_t msg = w.find(" msg=");
        if (msg != std::string::npos) w.resize(msg);
        return w;
      }
  }
  return "(brak)";
}
// Jeden wykres: klikniecie zakresu i "POKAZ WYKRES", czekanie, pomiar.
void przypadekWykres(const char* nazwa, const char* zakres, unsigned long czekajMs) {
  if (!wykresyGotowe()) { printf("PRZYPADEK-BLAD %s: ekran Wykresy sie nie otworzyl\n", nazwa); return; }
  const int statusPrzed = stanC(0).nStatus;
  przypadekStart();
  const size_t od = pokazWykres(zakres, czekajMs);
  std::string napis;
  if (!wykresWidoczny()) for (const std::string& x : napisyEkranu()) if (x.size() > 12 && x.find("POKAZ") == std::string::npos && x[0] != '[') { napis = x; break; }
  if (napis.find('\n') != std::string::npos) napis.resize(napis.find('\n'));
  przypadek(nazwa, "wykres=%d serii=%d punktow=%d statusow_w_trakcie=%d log=\"%s\" napis=\"%s\"", wykresWidoczny() ? 1 : 0, ileSeriiZPunktami(),
            ilePunktow(punktyWykresu(0)), stanC(0).nStatus - statusPrzed, wynikWykresuZLogu(od).c_str(), napis.c_str());
}

void rundaPrzypadkow(lv_obj_t* pulpit) {
  const std::string dzien = wzorzec("dzien.txt"), godz = wzorzec("godz_ta_sama_doba.txt"), tydz = wzorzec("tydz_pelne_bufory.txt");
  ustawC(0, [&](Centrala& c) { c.wersjaHistorii = HIST_PANEL; c.panelHist["dzien"] = dzien; c.panelHist["godz"] = godz; c.panelHist["tydz"] = tydz; });

  // --- praca bez dotyku ------------------------------------------------------
  { const int s0 = stanC(0).nStatus, u0 = stanC(0).nUstawienia;
    przypadekStart();
    biegnij(600000);
    przypadek("praca_10_min", "statusow=%d ustawien=%d", stanC(0).nStatus - s0, stanC(0).nUstawienia - u0); }

  przypadekStart();
  ustaw(0, [](Centrala& c) { c.tOgrz = 134.0; c.alarmOgrzewanie = true; c.symulacja = SYM_OGRZ; });
  biegnij(10000);
  przypadek("alarm_przegrzania", "ekran_alarmu=%d", ekranMa("PRZEGRZANIE") ? 1 : 0);
  ustaw(0, [](Centrala& c) { c.tOgrz = 55.0; c.alarmOgrzewanie = false; c.symulacja = 0; });
  biegnij(10000);
  wrocNaPulpit(pulpit);

  // --- kazdy ekran po kolei --------------------------------------------------
  // Wszystkie ekrany sa zbudowane przy starcie; tu widac, ile pamieci LVGL
  // bierze chwilowo na samo ich narysowanie.
  if (lv_disp_t* d = lv_disp_get_default()) {
    for (uint32_t i = 0; i < d->screen_cnt; i++) {
      lv_obj_t* e = d->screens[i];
      if (e == pulpit || lv_obj_get_child_cnt(e) == 0 || znajdzEtykiete(e, "POKAŻ WYKRES") != nullptr) continue;   // Wykresy osobno, nizej
      std::string tytul;
      { std::vector<std::string> w; zbierzNapisy(e, w); for (const std::string& x : w) if (!x.empty()) { tytul = x; break; } }
      { std::string czysty; for (char c : tytul) { if (isalnum((unsigned char)c)) czysty += c; else if (c == ' ' || c == '\n') czysty += '_'; } tytul = czysty; }
      if (tytul.empty() || znajdzEtykiete(e, "WYŚWIETLACZ") != nullptr && znajdzEtykiete(e, "WYKRESY") != nullptr) tytul = "drugi_pulpit";
      przypadekStart();
      { LiczFirmware licz; lv_scr_load(e); }
      biegnij(3000);
      przypadek(("ekran_" + tytul).c_str());
      { LiczFirmware licz; lv_scr_load(pulpit); }
      biegnij(1000);
    }
  }
  // Polecenie z dotyku (POST do centrali): kafelek POMPA -> WLACZ.
  przypadekStart();
  { const int postPrzed = stanC(0).nPost;
    const bool k1 = kliknij("POMPA"); biegnij(500);
    const bool k2 = kliknij("WŁĄCZ"); biegnij(3000);
    przypadek("polecenie_z_dotyku", "klik=%d%d postow=%d", k1 ? 1 : 0, k2 ? 1 : 0, stanC(0).nPost - postPrzed); }
  wrocNaPulpit(pulpit);

  // --- ekran Wykresy ---------------------------------------------------------
  przypadekStart();
  const bool otwarty = otworzWykresy();
  biegnij(2000);
  przypadek("wykresy_otwarte", "otwarty=%d bufory=%d", otwarty ? 1 : 0, pamiec::zyweBuforyWykresow());

  // Gotowe punkty z centrali 3.58.5, szybkie lacze, 8 serii.
  przypadekWykres("wykres_dzien", "DZIENNY", 3000);
  przypadekStart(); biegnij(10000); przypadek("wykres_na_ekranie_10_s", "wykres=%d", wykresWidoczny() ? 1 : 0);
  przypadekWykres("wykres_godzina", "GODZINNY", 3000);
  przypadekWykres("wykres_tydzien_pelne_bufory", "TYGODNIOWY", 3000);
  const std::string przerwa = wzorzec("tydz_przerwa.txt"), pusto = wzorzec("godz_po_restarcie_pusto.txt"), brak = wzorzec("dzien_pusta.txt"), jedna = wzorzec("godz_jedna_probka.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["tydz"] = przerwa; c.panelHist["godz"] = pusto; c.panelHist["dzien"] = brak; });
  przypadekWykres("wykres_tydzien_z_przerwa", "TYGODNIOWY", 3000);
  przypadekWykres("napis_same_przerwy", "GODZINNY", 3000);
  przypadekWykres("napis_centrala_bez_historii", "DZIENNY", 3000);
  ustawC(0, [&](Centrala& c) { c.panelHist["godz"] = jedna; });
  przypadekWykres("napis_jeden_pomiar", "GODZINNY", 3000);
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = dzien; c.panelHist["godz"] = godz; c.panelHist["tydz"] = tydz; });

  // Bledy po stronie centrali i sieci.
  ustawC(0, [](Centrala& c) { c.panelHistKod = 503; });
  przypadekWykres("blad_centrala_503", "DZIENNY", 3000);
  ustawC(0, [](Centrala& c) { c.panelHistKod = 200; c.histHtml = true; });
  przypadekWykres("blad_strona_html", "DZIENNY", 3000);
  ustawC(0, [](Centrala& c) { c.histHtml = false; c.histUrwijPo = 6000; });
  przypadekWykres("blad_odpowiedz_urwana", "DZIENNY", 3000);
  ustawC(0, [](Centrala& c) { c.histUrwijPo = -1; c.histZamilknijPo = 6000; });
  przypadekWykres("blad_centrala_zamilkla", "DZIENNY", 9000);
  ustawC(0, [](Centrala& c) { c.histZamilknijPo = -1; });

  // Wolne lacze: wykres idzie kilka-kilkanascie sekund, w tym czasie panel
  // dalej odpytuje /api/status i /api/ustawienia-get.
  ustawC(0, [](Centrala& c) { c.histBajtowNaMs = 2.0; });
  przypadekWykres("wykres_wolne_lacze_2_kB_s", "DZIENNY", 12000);
  ustawC(0, [](Centrala& c) { c.histBajtowNaMs = 0.8; });
  przypadekWykres("wykres_wolne_lacze_limit_20_s", "TYGODNIOWY", 22000);

  // Najgorszy zbieg: koniec pobierania i rysowanie wykresu w roznych chwilach
  // wzgledem odpytan centrali. Szukany jest najwiekszy szczyt.
  uint32_t najwZbieg = 0; int najwOdstep = 0; double najwTempo = 0; int prob = 0, bezWykresu = 0;
  const double TEMPA[] = {1.5, 3.0, 6.0, 12.0, 0.0};
  for (double tempo : TEMPA) {
    ustawC(0, [tempo](Centrala& c) { c.histBajtowNaMs = tempo; });
    for (int odstep = 0; odstep < 2000; odstep += 125) {
      if (!wykresyGotowe()) continue;
      biegnij(200 + (unsigned long)odstep);
      przypadekStart();
      pokazWykres("DZIENNY", tempo > 0 ? (unsigned long)(19000.0 / tempo) + 1500 : 1500);
      const uint32_t szczyt = pomiar_szczyt_esp() - g_przypBaza;
      prob++;
      if (!wykresWidoczny()) bezWykresu++;
      if (szczyt > najwZbieg) { najwZbieg = szczyt; najwOdstep = odstep; najwTempo = tempo; }
    }
  }
  ustawC(0, [](Centrala& c) { c.histBajtowNaMs = 0; });
  pomiar_zeruj_szczyty();
  printf("%s wykres_najgorszy_zbieg szczyt=%u po=%d prob=%d bez_wykresu=%d tempo_kB_s=%.1f odstep_ms=%d\n", g_przypZnacznik, najwZbieg,
         (int)(pomiar_zywe_esp() - g_przypBaza), prob, bezWykresu, najwTempo, najwOdstep);

  // Alarm w trakcie pobierania: ekran alarmu zastepuje Wykresy.
  ustawC(0, [](Centrala& c) { c.histBajtowNaMs = 1.0; });
  if (wykresyGotowe()) {
    przypadekStart();
    pokazWykres("DZIENNY", 3000);
    ustaw(0, [](Centrala& c) { c.tOgrz = 134.0; c.alarmOgrzewanie = true; c.symulacja = SYM_OGRZ; });
    biegnij(6000);
    przypadek("alarm_w_trakcie_pobierania", "ekran_alarmu=%d bufory=%d", ekranMa("PRZEGRZANIE") ? 1 : 0, pamiec::zyweBuforyWykresow());
    ustaw(0, [](Centrala& c) { c.tOgrz = 55.0; c.alarmOgrzewanie = false; c.symulacja = 0; });
    biegnij(10000);
  }
  ustawC(0, [](Centrala& c) { c.histBajtowNaMs = 0; });
  wrocNaPulpit(pulpit);

  // Centrala starsza niz 3.58.4: caly CSV po staremu. 8000 wierszy to pelny
  // bufor dlugi centrali, 1440 - pelny bufor krotki.
  ustawC(0, [](Centrala& c) { c.wersjaHistorii = HIST_302; c.wierszyDlugich = 8000; c.wierszyKrotkich = 1440; });
  przypadekWykres("stara_centrala_tydzien_caly_csv", "TYGODNIOWY", 8000);
  przypadekWykres("stara_centrala_doba_caly_csv", "DZIENNY", 4000);
  ustawC(0, [](Centrala& c) { c.histBajtowNaMs = 40.0; });   // 40 kB/s: caly CSV nie zdazy w 20 s
  przypadekWykres("stara_centrala_tydzien_limit_20_s", "TYGODNIOWY", 22000);
  ustawC(0, [](Centrala& c) { c.histBajtowNaMs = 0; c.wersjaHistorii = HIST_PANEL; });

  // 30 wykresow z rzedu, na zmiane trzy zakresy: nic nie moze przybywac.
  const char* const ZAKRESY[3] = {"GODZINNY", "DZIENNY", "TYGODNIOWY"};
  if (wykresyGotowe()) {
    pokazWykres("DZIENNY", 1500);
    const uint32_t przed = pomiar_zywe_esp();
    przypadekStart();
    int narysowanych = 0;
    for (int i = 0; i < 30; i++) {
      if (!wykresyGotowe()) break;
      pokazWykres(ZAKRESY[i % 3], 1500);
      if (wykresWidoczny()) narysowanych++;
    }
    przypadek("wykresy_30_z_rzedu", "narysowanych=%d przyrost=%d", narysowanych, (int)(pomiar_zywe_esp() - przed));
  }
  wrocNaPulpit(pulpit);
  biegnij(5000);
  przypadek("po_wszystkim_na_pulpicie", "bufory=%d restart=%d wdt=%d", pamiec::zyweBuforyWykresow(), g_poRestarcie ? 1 : 0, g_atrapa.wdtZadzialal);
}

// Stan spoczynku = najmniej zywej pamieci w ciagu 6 s (miedzy odpytaniami centrali).
uint32_t zyweWSpoczynku() {
  uint32_t najmniej = pomiar_zywe_esp();
  for (int i = 0; i < 600; i++) { biegnij(10); if (pomiar_zywe_esp() < najmniej) najmniej = pomiar_zywe_esp(); }
  return najmniej;
}

void scenariuszPomiarPrzypadki() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -33, 0));
  const uint32_t przedSetup = pomiar_zywe_esp();
  { LiczFirmware licz; setup(); }
  biegnij(20000);
  lv_obj_t* pulpit = lv_scr_act();
  g_przypBaza = zyweWSpoczynku();
  printf("PRZYPADEK-BAZA po_starcie=%u blokow=%u\n", g_przypBaza - przedSetup, pomiar_zywe_bloki());
  printf("PRZYPADEK-INFO stary_csv_dlugi_bajtow=%zu stary_csv_krotki_bajtow=%zu\n", csvDlugi(8000).size(), csvKrotki(1440, -1, 0).size());
  rundaPrzypadkow(pulpit);
  const uint32_t poPierwszej = zyweWSpoczynku();
  g_przypZnacznik = "PRZYPADEK2";
  rundaPrzypadkow(pulpit);
  const uint32_t poDrugiej = zyweWSpoczynku();
  printf("PRZYPADEK-PRZYROST po_pierwszej_rundzie=%d druga_runda=%d\n", (int)(poPierwszej - g_przypBaza), (int)(poDrugiej - poPierwszej));

  // Dluga praca: doba bez dotyku, potem 300 wykresow z rzedu.
  g_przypZnacznik = "PRZYPADEK";
  { const int s0 = stanC(0).nStatus;
    przypadekStart();
    biegnij(24UL * 3600UL * 1000UL);
    przypadek("praca_24_h", "statusow=%d przyrost=%d", stanC(0).nStatus - s0, (int)(zyweWSpoczynku() - poDrugiej)); }
  const char* const ZAKRESY[3] = {"GODZINNY", "DZIENNY", "TYGODNIOWY"};
  if (wykresyGotowe()) {
    pokazWykres("DZIENNY", 1500);
    const uint32_t przed = pomiar_zywe_esp();
    przypadekStart();
    int narysowanych = 0;
    for (int i = 0; i < 300; i++) {
      if (!wykresyGotowe()) break;
      pokazWykres(ZAKRESY[i % 3], 1200);
      if (wykresWidoczny()) narysowanych++;
    }
    przypadek("wykresy_300_z_rzedu", "narysowanych=%d przyrost=%d", narysowanych, (int)(pomiar_zywe_esp() - przed));
  }
  wrocNaPulpit(pulpit);
  przypadek("koniec_na_pulpicie", "przyrost_od_drugiej_rundy=%d restart=%d wdt=%d", (int)(zyweWSpoczynku() - poDrugiej), g_poRestarcie ? 1 : 0, g_atrapa.wdtZadzialal);
}

// --- co sie dzieje, gdy wolnego RAM-u jest mniej (pomiar_pamieci.sh --przypadki)
// Sterta modelu dostaje limit: tyle, ile firmware trzyma w spoczynku, plus
// LCD_WOLNY_RAM_B bajtow. Przydzial ponad limit dostaje odmowe - jak malloc()
// na plytce bez wolnej pamieci. Potem zwykle czynnosci: praca, ekran Wykresy,
// wykres dzienny z 8 seriami, ogladanie go, powrot na pulpit.
// Odmowa nie dotyczy atrapy String (patrz pomiar_sterty.c) - brak pamieci na
// odebranie odpowiedzi sprawdza osobno scenariusz brak_pamieci_odbior.
void scenariuszPomiarMaloRamu() {
  const char* zm = getenv("LCD_WOLNY_RAM_B");
  const uint32_t wolne = (zm != nullptr) ? (uint32_t)strtoul(zm, nullptr, 10) : 20000;
  pomiar_lap_awarie();
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -33, 0));
  const std::string dzien = wzorzec("dzien.txt");
  ustawC(0, [&](Centrala& c) { c.panelHist["dzien"] = dzien; });
  { LiczFirmware licz; setup(); }
  biegnij(20000);
  lv_obj_t* pulpit = lv_scr_act();
  const uint32_t baza = zyweWSpoczynku();
  pomiar_limit(baza + wolne);
  const size_t od = g_atrapa.serial.size();
  auto etap = [&](const char* nazwa, const char* dodatkowo) {
    printf("MALO-RAMU wolne=%u etap=%s odmow=%u restart=%d %s\n", wolne, nazwa, pomiar_odmow(), g_poRestarcie ? 1 : 0, dodatkowo);
    fflush(stdout);
  };
  char b[200];
  // ESP.restart() wywolany z obslugi dotyku (poza loop()) - np. LVGL bez
  // pamieci przy otwieraniu ekranu: scenariusz ma to zapisac i isc dalej.
  auto dotyk = [&](const std::function<void()>& co) {
    if (g_poRestarcie) return;
    try { co(); } catch (const AtrapaRestart&) { g_poRestarcie = true; }
  };
  // 1. zwykla praca
  int s0 = stanC(0).nStatus;
  biegnij(30000);
  snprintf(b, sizeof(b), "statusow=%d brak_pamieci_w_logu=%d", stanC(0).nStatus - s0, ileLinii("przyczyna=pam", "", "", od) + ileLinii("NoMemory", "", "", od));
  etap("praca_30_s", b);
  // 2. ekran Wykresy
  bool otwarty = false;
  dotyk([&] { otwarty = otworzWykresy(); biegnij(2000); });
  snprintf(b, sizeof(b), "otwarty=%d bufory=%d brak_ram_w_logu=%d", otwarty ? 1 : 0, pamiec::zyweBuforyWykresow(), ileLinii("[WYKRESY] BLAD: brak RAM", "", "", od));
  etap("wykresy_otwarte", b);
  // 3. wykres dzienny, 8 serii
  size_t odW = g_atrapa.serial.size();
  if (otwarty) dotyk([&] { for (const char* n : OSIEM_SERII) kliknij(n); biegnij(300); odW = pokazWykres("DZIENNY", 3000); });
  std::string napis;
  if (!g_poRestarcie && !wykresWidoczny()) for (const std::string& x : napisyEkranu()) if (x.size() > 12 && x.find("POKAZ") == std::string::npos && x[0] != '[') { napis = x; break; }
  if (napis.find('\n') != std::string::npos) napis.resize(napis.find('\n'));
  snprintf(b, sizeof(b), "wykres=%d serii=%d log=\"%.60s\" napis=\"%.60s\"", (!g_poRestarcie && wykresWidoczny()) ? 1 : 0, g_poRestarcie ? 0 : ileSeriiZPunktami(),
           wynikWykresuZLogu(odW).c_str(), napis.c_str());
  etap("wykres_dzien", b);
  // 4. ogladanie wykresu 20 s: panel dalej odpytuje centrale
  s0 = stanC(0).nStatus;
  const int pamPrzed = ileLinii("przyczyna=pam", "", "", od) + ileLinii("NoMemory", "", "", od);
  biegnij(20000);
  snprintf(b, sizeof(b), "statusow=%d brak_pamieci_w_logu=%d", stanC(0).nStatus - s0, ileLinii("przyczyna=pam", "", "", od) + ileLinii("NoMemory", "", "", od) - pamPrzed);
  etap("wykres_na_ekranie_20_s", b);
  // 5. powrot na pulpit i dalsza praca
  dotyk([&] { wrocNaPulpit(pulpit); biegnij(20000); });
  snprintf(b, sizeof(b), "na_pulpicie=%d bufory=%d wdt=%d", (!g_poRestarcie && lv_scr_act() == pulpit) ? 1 : 0, pamiec::zyweBuforyWykresow(), g_atrapa.wdtZadzialal);
  etap("po_powrocie", b);
  pomiar_limit(0);
  std::string restart = liniaLogu("zdarzenie=restart", od);
  if (restart == "(brak)" || restart.empty()) restart = liniaLogu("LVGL", od);
  printf("MALO-RAMU wolne=%u koniec odmow=%u restart=%d log_restartu=\"%.160s\"\n", wolne, pomiar_odmow(), g_poRestarcie ? 1 : 0, restart.c_str());
}
#endif

// ===========================================================================
// Aktualizacja OTA panelu przez centrale (firmware panelu v1.4.0)
// ===========================================================================
// Panel sam pobiera plik od centrali (GET /panel-ota.bin), w trakcie zwyklej
// pracy, i oddaje go do Update.write(). Te scenariusze sprawdzaja caly
// przebieg po stronie panelu: KIEDY zaczyna, co pokazuje, co robi przy
// bledzie, alarmie i po restarcie, i co zglasza centrali.
//
// "Centrala 3.58.6" w tych scenariuszach podejmuje decyzje PRAWDZIWYM kodem
// centrali: blok [v3.58.6 PANEL-OTA] wyciety z main_centrala.cpp
// (kod_centrali/panel_ota_blok.inc). "Centrala do 3.58.5" (Centrala::otaNowa
// = false) to model jej reguly: oferta znika tylko wtedy, gdy panel zglosi
// wersje rowna tagowi wydania; plik dostaje kazdy, kto zna haslo.
//
// CZEGO TU NIE MA: pamieci flash, bootloadera i prawdziwego sprawdzenia obrazu
// przez ESP-IDF (atrapa Update.h sprawdza naglowek i sume SHA-256 - opis w
// mock/Update.h). Restart panelu konczy scenariusz; "po restarcie" to osobny
// scenariusz, ktory zaczyna od stanu, jaki pierwszy zostawil w NVS (postac
// zapisu pilnuja oba: otaZapisZNvs() / otaZapisDoNvs()).
const char OTA_TAG_WYDANIA[] = "3.58.6";   // przykladowy tag wydania na GitHubie (dotychczasowe: "3.57.9", bez "v")
const size_t OTA_ROZMIAR_PLIKU = 1200000;  // zblizony do prawdziwego firmware'u panelu (1,1-1,5 MB)

// Plik "firmware_panel.bin": naglowek programu ESP32 (24 B: pierwszy bajt
// 0xE9, uklad w bajtach 12-13, znacznik dopisanej sumy w bajcie 23), tresc,
// na koncu prawdziwa suma SHA-256 wszystkiego, co przed nia - tak, jak
// buduje go esptool.
std::string programPanelu(size_t rozmiar, uint8_t ziarno, unsigned uklad = 0x0000) {
  std::string p(rozmiar, '\0');
  uint32_t x = 0x9E3779B9u * (uint32_t)(ziarno + 1);
  for (size_t i = 0; i < rozmiar; i++) {
    x = x * 1664525u + 1013904223u;
    p[i] = (char)(x >> 24);
  }
  p[0] = (char)0xE9;
  p[12] = (char)(uklad & 0xFF);
  p[13] = (char)(uklad >> 8);
  p[23] = 1;
  uint8_t suma[32];
  atrapa_sha256((const uint8_t*)p.data(), rozmiar - 32, suma);
  memcpy(&p[rozmiar - 32], suma, 32);
  return p;
}

// Identyfikator pliku tak, jak liczy go centrala (kod z main_centrala.cpp).
std::string obrazPliku(const std::string& plik) {
  char o[17];
  panelOtaObrazZSumy((const uint8_t*)plik.data() + plik.size() - 32, o);
  return o;
}

// Centrala 3.58.6 pobrala plik z GitHuba (/update_panel) i wystawia oferte:
// te same kroki co w panelOtaKlejKomendaAktualizuj(). Zwraca identyfikator
// pliku; pusty tekst = centrala odrzucila plik (opis na stdout).
std::string otaCentralaWystawia(const char* tag, const std::string& plik) {
  std::lock_guard<std::mutex> blokada(g_mutex);
  Centrala& c = g_centrale[0];
  c.otaNowa = true;
  PanelOtaSkan skan;
  panelOtaSkanStart(skan);
  for (size_t i = 0; i < plik.size(); i += 512) panelOtaSkanDodaj(skan, (const uint8_t*)plik.data() + i, std::min<size_t>(512, plik.size() - i));
  if (const char* powod = panelOtaSkanOcen(skan)) {
    printf("    - centrala odrzucila plik z wydania: %s\n", powod);
    return "";
  }
  char obraz[17];
  panelOtaSkanObraz(skan, obraz);
  c.otaPlik = plik;
  c.otaNrOferty++;
  panelOtaWystaw(c.ota, c.otaNrOferty, tag, obraz, (uint32_t)plik.size(), c.otaPanel.wersja, (uint32_t)g_atrapa.terazMs);
  return obraz;
}

// Centrala do 3.58.5 po /update_panel: flaga i tag, plik na dysku.
void otaStaraCentralaWystawia(const char* tag, const std::string& plik) {
  std::lock_guard<std::mutex> blokada(g_mutex);
  Centrala& c = g_centrale[0];
  c.otaNowa = false;
  c.panelOtaDostepna = true;
  c.panelOtaWersja = tag;
  c.otaPlik = plik;
}

// Haslo OTA nie moze trafic do logu (uzytkownik wysyla logi dalej).
bool otaLogBezHasla() { return g_atrapa.serial.find(SECRET_OTA_HASLO) == std::string::npos; }

// Czeka (najwyzej `maksMs` czasu plytki), az w logu po pozycji `od` pojawi
// sie linia z podanymi fragmentami. Zwraca czas czekania albo -1.
long otaCzekajNaLog(const char* a, const char* b, size_t od, unsigned long maksMs) {
  unsigned long minelo = 0;
  while (!logMa(a, b, "", od)) {
    if (minelo >= maksMs || g_poRestarcie) return -1;
    biegnij(100);
    minelo += 100;
  }
  return (long)minelo;
}

#ifdef DIAG_MA_OTA
// Zapis panelu o ostatniej ofercie: NVS, przestrzen "otapanel", klucz "zapis":
// bajt wersji (1) + struktura diag::OtaZapis. Te dwie funkcje to jedyne
// miejsce w tescie, ktore zna te postac.
bool otaZapisZNvs(diag::OtaZapis& z) {
  memset(&z, 0, sizeof(z));
  auto it = g_atrapa.nvsTeksty["otapanel"].find("zapis");
  if (it == g_atrapa.nvsTeksty["otapanel"].end() || it->second.size() != 1 + sizeof(z) || it->second[0] != 1) return false;
  memcpy(&z, it->second.data() + 1, sizeof(z));
  return true;
}
void otaZapisDoNvs(const diag::OtaZapis& z) {
  std::string s(1 + sizeof(z), '\0');
  s[0] = 1;
  memcpy(&s[1], &z, sizeof(z));
  g_atrapa.nvsTeksty["otapanel"]["zapis"] = s;
}
std::string otaZapisOpis() {
  diag::OtaZapis z;
  if (!otaZapisZNvs(z)) return "(brak zapisu)";
  char b[160];
  static const char* const STANY[] = {"BRAK", "PROBY", "WGRANE", "DZIALA", "ODMOWA"};
  snprintf(b, sizeof(b), "klucz=%s stan=%s prob=%u powod=%s oczekiwany=%s", z.klucz, z.stan <= 4 ? STANY[z.stan] : "?", (unsigned)z.prob,
           z.powod == diag::OTA_POWOD_BRAK ? "-" : diag::otaPowodTekst(z.powod), z.oczekiwany[0] != '\0' ? z.oczekiwany : "-");
  return b;
}
// Zapis, jaki zostaje po udanym wgraniu pliku (stan WGRANE) - poczatek scenariuszy "po restarcie".
void otaZapisPoWgraniu(bool nowaCentrala, uint32_t nr, const char* tag, const std::string& obraz) {
  diag::OtaZapis z;
  memset(&z, 0, sizeof(z));
  char klucz[diag::OTA_KLUCZ_MAKS];
  diag::otaKlucz(klucz, sizeof(klucz), nowaCentrala, nr, obraz.c_str(), tag);
  diag::otaZapisRozpocznijProbe(z, klucz);
  diag::otaZapisWgrane(z, obraz.c_str());
  otaZapisDoNvs(z);
}

void otaWlaczPanel(unsigned long pracaMs) {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  if (pracaMs > 0) biegnij(pracaMs);
}

// Pobieranie do konca: zwraca czas plytki od tej chwili do restartu panelu
// (albo -1, gdy restartu nie bylo w `maksMs`). Po drodze: czy na ekranie byla
// nakladka z paskiem postepu i ile razy panel zapytal o status.
struct OtaPrzebieg {
  long trwaloMs = -1;
  bool nakladka = false;
  std::string procent;         // ostatni widziany napis "NN%" inny niz 0% i 100%
  int statusow = 0;
  unsigned long najdluzszyObrotMs = 0;
};
OtaPrzebieg otaDoRestartu(unsigned long maksMs, const char* zrzut = nullptr) {
  OtaPrzebieg w;
  int statusPrzed = 0;
  ustawC(0, [&](Centrala& c) { statusPrzed = c.nStatus; });
  g_najdluzszyObrotMs = 0;
  bool zrzutZrobiony = false;
  unsigned long minelo = 0;
  while (!g_poRestarcie && minelo < maksMs) {
    biegnij(200);
    minelo += 200;
    if (g_poRestarcie || !ekranMa("AKTUALIZACJA PANELU")) continue;
    w.nakladka = true;
    for (const std::string& n : napisyEkranu()) {
      if (n.size() >= 2 && n.size() <= 3 && n.back() == '%' && n != "0%") {
        w.procent = n;
        if (zrzut != nullptr && !zrzutZrobiony && atoi(n.c_str()) >= 30) { zrzutEkranu(zrzut); zrzutZrobiony = true; }
      }
    }
  }
  if (g_poRestarcie) w.trwaloMs = (long)minelo;
  w.najdluzszyObrotMs = g_najdluzszyObrotMs;
  biegnij(600);   // centrala zauwaza, ze panel zamknal polaczenie
  ustawC(0, [&](Centrala& c) { w.statusow = c.nStatus - statusPrzed; });
  return w;
}

// --- OTA 1 -----------------------------------------------------------------
// Panel pracuje, a centrala 3.58.6 konczy pobierac plik z GitHuba
// (/update_panel w Telegramie). Do v1.3.0 panel zaczynal dopiero po
// wylaczeniu i wlaczeniu, a przez cale pobieranie ekran byl pusty.
void scenariuszOtaWTrakciePracy() {
  // Poprawnosc sumy SHA-256 uzywanej w tych testach (wektor z normy FIPS 180-4).
  uint8_t skrot[32];
  atrapa_sha256((const uint8_t*)"abc", 3, skrot);
  char poczatek[17];
  panelOtaObrazZSumy(skrot, poczatek);
  sprawdz(std::string(poczatek) == "ba7816bf8f01cfea", "suma SHA-256 w testach liczy poprawnie (wektor \"abc\" z normy)");

  otaWlaczPanel(25000);
  std::string sciezkaPrzed;
  int plikowPrzed = 0;
  ustawC(0, [&](Centrala& c) { sciezkaPrzed = c.ostatniStatusSciezka; plikowPrzed = c.nPlik; });
  info("zapytanie o status bez oferty: %s", sciezkaPrzed.c_str());
  sprawdz(sciezkaPrzed == "/api/status?panel_fw=" WERSJA_FW "&reset_powod=poweron&panel_obraz=" OBRAZ_FW,
          "bez oferty: panel podaje centrali wersje i identyfikator programu, z ktorego pracuje (panel_obraz)");
  sprawdz(plikowPrzed == 0 && g_atrapa.otaBeginWywolan == 0 && !logMa("tag=OTA-PANEL zdarzenie=start "), "bez oferty panel niczego nie pobiera");

  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x31);
  const std::string obraz = otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  const size_t od = g_atrapa.serial.size();
  const long doStartu = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "", od, 10000);
  info("od pojawienia sie oferty do poczatku pobierania: %ld ms", doStartu);
  info("%s", liniaLogu("tag=OTA-PANEL zdarzenie=start ", od).c_str());
  sprawdz(doStartu >= 0 && doStartu <= 5000, "pracujacy panel zaczyna pobierac sam, w ciagu 5 s od pojawienia sie oferty (v1.3.0: dopiero po wylaczeniu i wlaczeniu)");

  const OtaPrzebieg p = otaDoRestartu(120000, "w_trakcie_pobierania");
  info("pobieranie i zapis %zu B: %ld ms czasu plytki; zapytan o status w tym czasie: %d; najdluzszy obrot petli: %lu ms; ostatni widziany postep: %s",
       plik.size(), p.trwaloMs, p.statusow, p.najdluzszyObrotMs, p.procent.c_str());
  info("%s", liniaLogu("tag=OTA-PANEL zdarzenie=pobrano_ok", od).c_str());
  info("zapis w NVS panelu: %s", otaZapisOpis().c_str());
  Centrala c = stanC(0);
  sprawdz(p.trwaloMs > 0 && g_atrapa.restarty == 1 && logMa("tag=OTA-PANEL zdarzenie=pobrano_ok", "", "", od), "plik pobrany i zapisany, panel restartuje sie sam");
  sprawdz(p.nakladka && !p.procent.empty(), "w trakcie pobierania na ekranie jest \"AKTUALIZACJA PANELU\" z postepem w procentach (v1.3.0: pusty ekran)");
  sprawdz(p.statusow >= 3, "w trakcie pobierania panel dalej pyta centrale o status (v1.3.0: nie pytal - o alarmie by sie nie dowiedzial)");
  sprawdz(g_atrapa.wdtZadzialal == 0 && g_atrapa.wdtNadzoruje && p.najdluzszyObrotMs <= 100,
          "petla pracuje przez cale pobieranie: watchdog pilnuje jej jak zawsze i nie zadzialal, zaden obrot nie trwal dluzej niz 100 ms");
  sprawdz(g_atrapa.otaBeginWywolan == 1 && g_atrapa.otaUruchomiono == 1 && g_atrapa.otaPorzucono == 0 &&
          std::string(g_atrapa.otaZapisane.begin(), g_atrapa.otaZapisane.end()) == plik,
          "do pamieci programu trafil dokladnie plik z centrali, bajt w bajt, i zostal ustawiony jako program startowy");
  sprawdz(c.nPlik == 1 && c.otaKodyPliku == std::vector<int>{200} && c.ota.pobranZaczetych == 1 && c.ota.transferow == 0,
          "centrala: jedno pobranie pliku, polaczenie zamkniete");
  sprawdz(c.ota.aktywna && c.otaWyniki.empty(), "centrala jeszcze nie uznaje aktualizacji za wykonana - czeka, az panel zglosi sie z nowym programem");
  diag::OtaZapis z;
  sprawdz(otaZapisZNvs(z) && z.stan == diag::OTA_ZAPIS_WGRANE && z.prob == 1 && std::string(z.klucz) == "n1:" + obraz && obraz == z.oczekiwany,
          "panel zapamietal w NVS: oferta nr 1, plik wgrany, po restarcie ma dzialac program o tym identyfikatorze");
  sprawdz(otaLogBezHasla(), "haslo OTA nie pojawia sie w logu panelu");
}

// --- OTA 2 -----------------------------------------------------------------
// Pierwszy start po wgraniu: dziala nowy program, bootloader czeka na jego
// zatwierdzenie. Stan poczatkowy = to, co zostawil scenariusz ota_w_trakcie_pracy.
void scenariuszOtaPoRestarcie() {
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x31);
  const std::string obraz = otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  ustawC(0, [](Centrala& c) {   // centrala: panel pobral plik raz
    PanelOtaWynik w;
    panelOtaStartPobierania(c.ota, 1000, false, &w);
    panelOtaKoniecPobierania(c.ota, c.ota.nr);
  });
  memcpy(g_atrapa.otaSumaWlasna, plik.data() + plik.size() - 32, 32);   // dziala program z pobranego pliku
  g_atrapa.otaStanPartycji = 1;    // ESP_OTA_IMG_PENDING_VERIFY
  g_atrapa.powodResetu = 3;        // ESP_RST_SW
  otaZapisPoWgraniu(true, 1, OTA_TAG_WYDANIA, obraz);
  otaWlaczPanel(6000);
  ustaw(0, [](Centrala& c) { c.tOgrz = 63.0; });
  biegnij(5000);
  Centrala c = stanC(0);
  for (const std::string& s : c.sciezkiStatusu) info("zapytanie o status: %s", s.c_str());
  info("%s", liniaLogu("tag=OTA-PANEL zdarzenie=nowy_firmware_dziala").c_str());
  info("centrala: %s; zapis w NVS panelu: %s", c.otaWyniki.empty() ? "(bez decyzji)" : c.otaWyniki[0].c_str(), otaZapisOpis().c_str());
  sprawdz(!c.sciezkiStatusu.empty() && c.sciezkiStatusu[0] == "/api/status?panel_fw=" WERSJA_FW "&reset_powod=sw&panel_obraz_proba=" + obraz,
          "pierwsze zapytanie po restarcie: panel_obraz_proba (nowy program jeszcze nie zatwierdzony)");
  sprawdz(g_atrapa.otaPotwierdzenPartycji == 1 && logMa("tag=OTA-ROLLBACK", "zdarzenie=potwierdzono_valid"),
          "nowy program zatwierdzil swoja partycje (bez tego bootloader wrocilby przy nastepnym starcie do poprzedniego)");
  sprawdz(c.ostatniStatusSciezka == "/api/status?panel_fw=" WERSJA_FW "&reset_powod=sw&panel_obraz=" + obraz, "po zatwierdzeniu: panel_obraz z identyfikatorem nowego programu");
  sprawdz(c.otaWyniki == std::vector<std::string>{"potwierdzono_obraz"} && !c.ota.aktywna,
          "centrala 3.58.6 potwierdza po identyfikatorze pliku - choc panel zglasza \"" WERSJA_FW "\", a tag wydania to \"3.58.6\" (3.58.5: oferta zostawala)");
  diag::OtaZapis z;
  sprawdz(otaZapisZNvs(z) && z.stan == diag::OTA_ZAPIS_DZIALA && logMa("tag=OTA-PANEL zdarzenie=nowy_firmware_dziala"), "panel zapamietal: nowy program dziala");
  sprawdz(c.nPlik == 0 && g_atrapa.otaBeginWywolan == 0, "panel nie pobiera pliku drugi raz");
  sprawdz(ekranMa("63°C") && !ekranMa("AKTUALIZACJA PANELU"), "panel pracuje: kafelek PIEC pokazuje nowa wartosc z centrali (63°C)");
}

// --- OTA 3 -----------------------------------------------------------------
// Nowy program nie doszedl do zatwierdzenia (np. zawiesil sie przy starcie) i
// bootloader wrocil do poprzedniego. Panel ma to rozpoznac i nie probowac znowu.
void scenariuszOtaWycofanyFirmware() {
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x31);
  const std::string obraz = otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  ustawC(0, [](Centrala& c) {
    PanelOtaWynik w;
    panelOtaStartPobierania(c.ota, 1000, false, &w);
    panelOtaKoniecPobierania(c.ota, c.ota.nr);
  });
  // Dziala POPRZEDNI program (suma domyslna atrapy), jego partycja jest zatwierdzona.
  g_atrapa.powodResetu = 6;        // ESP_RST_TASK_WDT - np. nowy program zawiesil sie i zadzialal watchdog
  otaZapisPoWgraniu(true, 1, OTA_TAG_WYDANIA, obraz);
  otaWlaczPanel(30000);
  ustaw(0, [](Centrala& c) { c.tOgrz = 63.0; });
  biegnij(90000);
  Centrala c = stanC(0);
  info("%s", liniaLogu("zdarzenie=nowy_firmware_wycofany").c_str());
  for (const std::string& s : c.sciezkiStatusu) info("zapytanie o status: %s", s.c_str());
  info("centrala: %s; zapis w NVS panelu: %s", c.otaWyniki.empty() ? "(bez decyzji)" : c.otaWyniki[0].c_str(), otaZapisOpis().c_str());
  sprawdz(logMa("tag=OTA-PANEL lvl=ERR zdarzenie=nowy_firmware_wycofany", "wgrany=" + obraz, "dziala=" OBRAZ_FW),
          "panel rozpoznaje, ze dziala inny program niz wgrany (log: nowy_firmware_wycofany)");
  bool zgloszono = false;
  for (const std::string& s : c.sciezkiStatusu) if (s.find("&panel_obraz=" OBRAZ_FW "&panel_ota_odmowa=1-cofnieta") != std::string::npos) zgloszono = true;
  sprawdz(zgloszono, "panel zglasza centrali odmowe z numerem oferty i powodem: panel_ota_odmowa=1-cofnieta");
  sprawdz(c.otaWyniki == std::vector<std::string>{"odmowa_panelu:cofnieta"} && !c.ota.aktywna, "centrala wycofuje oferte (uzytkownik dostaje wiadomosc z przyczyna)");
  sprawdz(c.nPlik == 0 && g_atrapa.otaBeginWywolan == 0, "panel nie pobiera tego pliku ponownie (2 minuty pracy)");
  diag::OtaZapis z;
  sprawdz(otaZapisZNvs(z) && z.stan == diag::OTA_ZAPIS_ODMOWA && z.powod == diag::OTA_POWOD_COFNIETA, "panel zapamietal: tej oferty nie wgrywac (powod: cofnieta)");
  sprawdz(ekranMa("63°C"), "panel pracuje na poprzednim programie: kafelek PIEC pokazuje wartosc z centrali");
}

// --- OTA 4 -----------------------------------------------------------------
// Panel v1.4.0 z centrala do 3.58.5. Centrala podaje tylko flage i tag, w
// czasie alarmu flagi nie chowa i nie zdejmie jej nigdy (panel zglasza
// "v1.4.0", tag to "3.58.6").
void scenariuszOtaStaraCentrala() {
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x31);
  ustaw(0, [](Centrala& c) { c.tOgrz = 96.0; c.alarmOgrzewanie = true; });
  otaStaraCentralaWystawia(OTA_TAG_WYDANIA, plik);
  otaWlaczPanel(60000);
  int plikowWAlarmie = 0, zFlaga = 0;
  ustawC(0, [&](Centrala& c) { plikowWAlarmie = c.nPlik; zFlaga = c.nStatusZFlagaOta; });
  info("alarm przez pierwsza minute: odpowiedzi centrali z flaga aktualizacji: %d, pobran: %d", zFlaga, plikowWAlarmie);
  info("%s", liniaLogu("tag=OTA-PANEL zdarzenie=decyzja").c_str());
  sprawdz(zFlaga >= 25 && plikowWAlarmie == 0 && logMa("tag=OTA-PANEL zdarzenie=decyzja akcja=czekaj powod=alarm") && brzeczykGraPrzegrzanie(),
          "alarm: centrala do 3.58.5 nadal podaje flage, ale panel nie zaczyna - gra alarm (v1.3.0: zaczynal takze w trakcie alarmu)");
  ustaw(0, [](Centrala& c) { c.tOgrz = 55.0; c.alarmOgrzewanie = false; });
  size_t od = g_atrapa.serial.size();
  const long doStartu = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "", od, 10000);
  info("po ustaniu alarmu do poczatku pobierania: %ld ms", doStartu);
  info("%s", liniaLogu("tag=OTA-PANEL zdarzenie=start ", od).c_str());
  sprawdz(doStartu >= 0 && doStartu <= 6000, "po ustaniu alarmu panel zaczyna pobierac");
  // Alarm wraca w trakcie pobierania. Ta centrala flagi nie chowa - przerwac musi sam panel.
  biegnij(3000);
  ustaw(0, [](Centrala& c) { c.tOgrz = 96.0; c.alarmOgrzewanie = true; });
  od = g_atrapa.serial.size();
  const long doPrzerwania = otaCzekajNaLog("tag=OTA-PANEL lvl=WARN zdarzenie=przerwana", "", od, 10000);
  info("alarm w trakcie pobierania: przerwane po %ld ms; %s", doPrzerwania, liniaLogu("tag=OTA-PANEL lvl=WARN zdarzenie=przerwana", od).c_str());
  diag::OtaZapis poAlarmie;
  sprawdz(doPrzerwania >= 0 && doPrzerwania <= 2500 && logMa("zdarzenie=przerwana powod=alarm ", "", "", od) && !ekranMa("AKTUALIZACJA PANELU") &&
          g_atrapa.otaPorzucono == 1 && otaZapisZNvs(poAlarmie) && poAlarmie.prob == 0 && brzeczykGraPrzegrzanie(),
          "alarm w trakcie pobierania, centrala flagi nie chowa: panel sam przerywa najdalej po 2,5 s, gra alarm, proba sie nie liczy");
  biegnij(5000);
  // Koniec alarmu. Centrala dosyla po pliku 300 nadmiarowych bajtow (ponad zapowiedziany rozmiar).
  ustaw(0, [](Centrala& c) { c.tOgrz = 55.0; c.alarmOgrzewanie = false; c.otaNadmiarB = 300; });
  const size_t poDrugimAlarmie = g_atrapa.serial.size();
  const long doStartu2 = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "", poDrugimAlarmie, 60000);
  const OtaPrzebieg p = otaDoRestartu(120000);
  info("zapis w NVS panelu: %s", otaZapisOpis().c_str());
  Centrala c = stanC(0);
  sprawdz(doStartu2 >= 0 && p.trwaloMs > 0 && g_atrapa.otaUruchomiono == 1 && g_atrapa.restarty == 1,
          "po ustaniu alarmu panel pobiera plik od poczatku, wgrywa go i restartuje sie");
  sprawdz(std::string(g_atrapa.otaZapisane.begin(), g_atrapa.otaZapisane.end()) == plik,
          "wgrany jest dokladnie plik o zapowiedzianym rozmiarze - bajty doslane przez centrale ponad ten rozmiar sa pomijane");
  sprawdz(c.nPlik == 2 && logMa("zdarzenie=start", "oferta=t:3.58.6"), "oferta bez identyfikatora pliku: panel rozpoznaje ja po tagu wydania");
  bool zParametrami = false;
  for (const std::string& s : c.sciezkiStatusu) if (s.find("panel_ota_") != std::string::npos) zParametrami = true;
  sprawdz(!zParametrami, "centrali, ktora nie podaje identyfikatora pliku, panel nie wysyla parametrow panel_ota_odmowa / panel_ota_czeka");
  diag::OtaZapis z;
  sprawdz(otaZapisZNvs(z) && z.stan == diag::OTA_ZAPIS_WGRANE && std::string(z.klucz) == "t:3.58.6" && obrazPliku(plik) == z.oczekiwany,
          "panel zapamietal: plik z wydania 3.58.6 wgrany, identyfikator wziety z konca pobranego pliku");
  sprawdz(otaLogBezHasla(), "haslo OTA nie pojawia sie w logu panelu");
}

// --- OTA 5 -----------------------------------------------------------------
// Ciag dalszy poprzedniego: pierwszy start nowego programu, centrala do 3.58.5
// nadal podaje flage. To jest sytuacja, w ktorej v1.1.0-v1.3.0 wgrywaly ten
// sam plik przy kazdym starcie.
void scenariuszOtaStaraCentralaPoRestarcie() {
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x31);
  otaStaraCentralaWystawia(OTA_TAG_WYDANIA, plik);
  memcpy(g_atrapa.otaSumaWlasna, plik.data() + plik.size() - 32, 32);
  g_atrapa.otaStanPartycji = 1;
  g_atrapa.powodResetu = 3;
  otaZapisPoWgraniu(false, 0, OTA_TAG_WYDANIA, obrazPliku(plik));
  otaWlaczPanel(30000);
  ustaw(0, [](Centrala& c) { c.tOgrz = 63.0; });
  biegnij(90000);
  Centrala c = stanC(0);
  info("%s", liniaLogu("tag=OTA-PANEL zdarzenie=decyzja").c_str());
  info("odpowiedzi centrali z flaga aktualizacji w ciagu 2 minut: %d; pobran: %d; restartow: %d; zapis w NVS: %s", c.nStatusZFlagaOta, c.nPlik, g_atrapa.restarty,
       otaZapisOpis().c_str());
  sprawdz(g_atrapa.otaPotwierdzenPartycji == 1, "nowy program zatwierdzil swoja partycje");
  sprawdz(c.nStatusZFlagaOta >= 50 && c.panelOtaDostepna && c.panelOtaPotwierdzen == 0,
          "centrala do 3.58.5 nie zdejmuje flagi (zgloszona wersja \"" WERSJA_FW "\" to nie tag \"3.58.6\") - podaje ja dalej co 2 s");
  sprawdz(c.nPlik == 0 && g_atrapa.otaBeginWywolan == 0 && g_atrapa.restarty == 0,
          "panel NIE pobiera pliku drugi raz i sie nie restartuje (v1.3.0: pobieral i restartowal sie przy kazdym starcie)");
  sprawdz(logMa("tag=OTA-PANEL zdarzenie=decyzja akcja=pomin powod=juz_wgrane"), "log: decyzja pomin, powod juz_wgrane");
  diag::OtaZapis z;
  sprawdz(otaZapisZNvs(z) && z.stan == diag::OTA_ZAPIS_DZIALA, "panel zapamietal: plik z tego wydania juz dziala");
  sprawdz(ekranMa("63°C"), "panel pracuje: kafelek PIEC pokazuje nowa wartosc z centrali (63°C)");
}

// --- OTA 6 -----------------------------------------------------------------
// Pobieranie sie nie udaje: centrala milknie w polowie, zrywa polaczenie,
// odpowiada bledem. Trzy proby, potem panel zglasza odmowe.
void scenariuszOtaNieudanePobieranie() {
  otaWlaczPanel(25000);
  const std::string plik = programPanelu(400000, 0x32);
  ustaw(0, [](Centrala& c) { c.otaZamilknijPo = 150000; });
  otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  // --- proba 1: centrala przestaje wysylac po 150 kB, polaczenie zostaje otwarte
  size_t od = g_atrapa.serial.size();
  const long start1 = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "proba=1/3", od, 10000);
  int statusPrzed = 0;
  ustawC(0, [&](Centrala& c) { statusPrzed = c.nStatus; });
  const long doBledu1 = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", "", od, 60000);
  int statusWTrakcie = 0;
  ustawC(0, [&](Centrala& c) { statusWTrakcie = c.nStatus - statusPrzed; });
  info("proba 1 (centrala milknie po 150 kB): od startu do przerwania %ld ms; zapytan o status w tym czasie: %d", doBledu1, statusWTrakcie);
  info("%s", liniaLogu("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", od).c_str());
  sprawdz(start1 >= 0 && doBledu1 >= 15000 && doBledu1 <= 19000, "centrala milknie w trakcie: panel czeka 15 s i przerywa probe");
  sprawdz(logMa("zdarzenie=nieudana powod=pobieranie proba=1/3 koniec_prob=0", "etap=p", "", od), "log: nieudana, powod pobieranie, proba 1 z 3, etap p (cisza w trakcie)");
  sprawdz(statusWTrakcie >= 6 && g_atrapa.wdtZadzialal == 0, "przez te 15 s panel dalej pyta centrale o status, watchdog nie zadzialal");
  sprawdz(!ekranMa("AKTUALIZACJA PANELU") && g_atrapa.otaPorzucono == 1 && g_atrapa.otaUruchomiono == 0 && g_atrapa.restarty == 0,
          "po przerwaniu: nakladka znika, rozpoczety zapis porzucony, nic nie zostalo uruchomione, bez restartu");
  ustaw(0, [](Centrala& c) { c.tOgrz = 63.0; });
  biegnij(5000);
  sprawdz(ekranMa("63°C"), "panel wraca do zwyklej pracy: kafelek PIEC pokazuje nowa wartosc (63°C)");
  // --- proba 2: centrala zrywa polaczenie po 50 kB
  ustaw(0, [](Centrala& c) { c.otaZamilknijPo = -1; c.otaUrwijPo = 50000; });
  const size_t poBledzie1 = g_atrapa.serial.size();
  const long start2 = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "proba=2/3", poBledzie1, 60000);
  info("przerwa miedzy koncem proby 1 a poczatkiem proby 2: %ld ms (+5 s pracy wyzej)", start2);
  sprawdz(start2 >= 23000 && start2 <= 28000, "kolejna proba nie wczesniej niz 30 s po poprzedniej");
  od = g_atrapa.serial.size();
  const long doBledu2 = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", "proba=2/3", poBledzie1, 20000);
  info("%s", liniaLogu("zdarzenie=nieudana powod=pobieranie proba=2/3", poBledzie1).c_str());
  sprawdz(doBledu2 >= 0 && doBledu2 <= 3000 && logMa("zdarzenie=nieudana powod=pobieranie proba=2/3", "blad=\"plik niepelny\"", "", poBledzie1),
          "centrala zrywa polaczenie w polowie pliku: proba konczy sie od razu (plik niepelny)");
  // --- proba 3: centrala odpowiada bledem 500
  ustaw(0, [](Centrala& c) { c.otaUrwijPo = -1; c.otaKodWymuszony = 500; });
  const size_t poBledzie2 = g_atrapa.serial.size();
  const long doBledu3 = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", "proba=3/3", poBledzie2, 60000);
  info("%s", liniaLogu("zdarzenie=nieudana powod=pobieranie proba=3/3", poBledzie2).c_str());
  sprawdz(doBledu3 >= 0 && logMa("zdarzenie=nieudana powod=pobieranie proba=3/3 koniec_prob=1 http=500", "", "", poBledzie2), "trzecia proba (HTTP 500): ostatnia - koniec prob");
  ustaw(0, [](Centrala& c) { c.otaKodWymuszony = 0; });
  biegnij(120000);
  Centrala c = stanC(0);
  info("centrala: %s; pobran: %d; zapis w NVS panelu: %s", c.otaWyniki.empty() ? "(bez decyzji)" : c.otaWyniki[0].c_str(), c.nPlik, otaZapisOpis().c_str());
  bool zgloszono = false;
  for (const std::string& s : c.sciezkiStatusu) if (s.find("&panel_ota_odmowa=1-pobieranie") != std::string::npos) zgloszono = true;
  sprawdz(zgloszono && c.otaWyniki == std::vector<std::string>{"odmowa_panelu:pobieranie"} && !c.ota.aktywna,
          "po trzech probach panel zglasza odmowe (panel_ota_odmowa=1-pobieranie), centrala wycofuje oferte");
  sprawdz(c.nPlik == 3 && g_atrapa.otaUruchomiono == 0 && g_atrapa.restarty == 0, "razem trzy proby, zadnej wiecej przez kolejne 2 minuty; nic nie wgrano");
  diag::OtaZapis z;
  sprawdz(otaZapisZNvs(z) && z.stan == diag::OTA_ZAPIS_ODMOWA && z.prob == 3 && z.powod == diag::OTA_POWOD_POBIERANIE, "panel zapamietal: 3 proby, odmowa, powod pobieranie");
  sprawdz(otaLogBezHasla() && logMa("[NET-DIAG] etap=blad sciezka=/panel-ota.bin?token=***"), "log bledu sieci pokazuje adres z \"token=***\" zamiast hasla OTA");
}

// --- OTA 7 -----------------------------------------------------------------
// Alarm. Centrala 3.58.6 w czasie alarmu chowa oferte; gdy alarm zaczyna sie
// w trakcie pobierania, panel przerywa je od razu.
void scenariuszOtaAlarm() {
  otaWlaczPanel(25000);
  ustaw(0, [](Centrala& c) { c.tOgrz = 96.0; c.alarmOgrzewanie = true; });
  biegnij(3000);
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x33);
  otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  biegnij(60000);
  int plikowWAlarmie = 0, zFlaga = 0;
  ustawC(0, [&](Centrala& c) { plikowWAlarmie = c.nPlik; zFlaga = c.nStatusZFlagaOta; });
  info("alarm przez minute: odpowiedzi centrali z flaga aktualizacji: %d, pobran: %d", zFlaga, plikowWAlarmie);
  sprawdz(zFlaga == 0 && plikowWAlarmie == 0 && !logMa("tag=OTA-PANEL zdarzenie=start ") && brzeczykGraPrzegrzanie(),
          "alarm trwa: centrala 3.58.6 nie pokazuje panelowi oferty, panel nie pobiera, gra alarm");
  ustaw(0, [](Centrala& c) { c.tOgrz = 55.0; c.alarmOgrzewanie = false; });
  size_t od = g_atrapa.serial.size();
  const long doStartu = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "proba=1/3", od, 10000);
  info("po ustaniu alarmu do poczatku pobierania: %ld ms", doStartu);
  sprawdz(doStartu >= 0 && doStartu <= 6000, "po ustaniu alarmu panel zaczyna pobierac sam");
  // alarm w trakcie pobierania
  biegnij(3000);
  const bool nakladkaPrzed = ekranMa("AKTUALIZACJA PANELU");
  const size_t odebranePrzed = g_atrapa.otaZapisane.size();
  ustaw(0, [](Centrala& c) { c.tOgrz = 96.0; c.alarmOgrzewanie = true; });
  od = g_atrapa.serial.size();
  const long doPrzerwania = otaCzekajNaLog("tag=OTA-PANEL lvl=WARN zdarzenie=przerwana", "", od, 10000);
  info("alarm w trakcie pobierania (zapisane %zu z %zu B): przerwane po %ld ms", odebranePrzed, plik.size(), doPrzerwania);
  info("%s", liniaLogu("tag=OTA-PANEL lvl=WARN zdarzenie=przerwana", od).c_str());
  sprawdz(nakladkaPrzed && odebranePrzed > 100000 && odebranePrzed < plik.size(), "(pobieranie bylo w toku: nakladka na ekranie, czesc pliku zapisana)");
  sprawdz(doPrzerwania >= 0 && doPrzerwania <= 2500 && logMa("zdarzenie=przerwana powod=alarm ", "", "", od),
          "alarm w trakcie pobierania: przerwane najdalej po 2,5 s (przy pierwszej odpowiedzi centrali z alarmem), powod w logu: alarm");
  zrzutEkranu("alarm_po_przerwaniu");
  sprawdz(!ekranMa("AKTUALIZACJA PANELU") && brzeczykGraPrzegrzanie(), "nakladka znika, na ekranie jest alarm, brzeczyk gra wzorzec alarmu");
  sprawdz(g_atrapa.otaPorzucono == 1 && g_atrapa.otaUruchomiono == 0 && g_atrapa.restarty == 0, "rozpoczety zapis porzucony, nic nie uruchomione, bez restartu");
  diag::OtaZapis z;
  sprawdz(otaZapisZNvs(z) && z.stan == diag::OTA_ZAPIS_PROBY && z.prob == 0, "proba przerwana alarmem nie liczy sie do limitu trzech prob");
  // po alarmie: od nowa i do konca
  biegnij(20000);
  ustaw(0, [](Centrala& c) { c.tOgrz = 55.0; c.alarmOgrzewanie = false; });
  const size_t poAlarmie = g_atrapa.serial.size();
  const long doStartu2 = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "proba=1/3", poAlarmie, 60000);
  const OtaPrzebieg p = otaDoRestartu(120000);
  Centrala c = stanC(0);
  info("po drugim ustaniu alarmu: start po %ld ms, pobieranie %ld ms; centrala: pobran zaczetych %u", doStartu2, p.trwaloMs, (unsigned)c.ota.pobranZaczetych);
  sprawdz(doStartu2 >= 0 && p.trwaloMs > 0 && g_atrapa.otaUruchomiono == 1 && std::string(g_atrapa.otaZapisane.begin(), g_atrapa.otaZapisane.end()) == plik,
          "po ustaniu alarmu panel pobiera plik od poczatku, wgrywa caly i restartuje sie");
  sprawdz(c.ota.pobranZaczetych == 2 && c.ota.aktywna, "centrala: dwa rozpoczete pobrania (limit to 4), oferta czeka na potwierdzenie");
}

// --- OTA 8 -----------------------------------------------------------------
// Plik, ktorego panel nie moze wgrac, i zle haslo. Kazdy z tych bledow konczy
// oferte od razu (powtarzanie nic by nie dalo); panel mowi centrali dlaczego.
void scenariuszOtaZlyPlik() {
  otaWlaczPanel(25000);
  // (a) plik uszkodzony w srodku: poczatek i koniec (a wiec identyfikator) sa dobre
  std::string uszkodzony = programPanelu(300000, 0x34);
  uszkodzony[150000] = (char)(uszkodzony[150000] ^ 0x40);
  otaCentralaWystawia(OTA_TAG_WYDANIA, uszkodzony);
  size_t od = g_atrapa.serial.size();
  long doBledu = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", "", od, 60000);
  info("(a) %s", liniaLogu("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", od).c_str());
  biegnij(6000);
  Centrala c = stanC(0);
  sprawdz(doBledu >= 0 && logMa("zdarzenie=nieudana powod=obraz proba=1/3 koniec_prob=1", "", "", od) && g_atrapa.otaUruchomiono == 0 && g_atrapa.restarty == 0,
          "(a) plik uszkodzony w srodku: pobrany w calosci, ale sprawdzenie obrazu przed uruchomieniem go odrzuca - nic nie uruchomione");
  sprawdz(c.otaWyniki == std::vector<std::string>{"odmowa_panelu:obraz"} && !c.ota.aktywna && c.nPlik == 1, "(a) panel zglasza odmowe \"obraz\", centrala wycofuje oferte; jedna proba");

  // (b) centrala ma inne haslo OTA niz panel
  biegnij(30000);
  ustaw(0, [](Centrala& x) { x.otaHaslo = "inne-haslo-centrali"; });
  const std::string dobry = programPanelu(300000, 0x35);
  otaCentralaWystawia(OTA_TAG_WYDANIA, dobry);
  od = g_atrapa.serial.size();
  doBledu = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", "", od, 60000);
  info("(b) %s", liniaLogu("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", od).c_str());
  biegnij(6000);
  c = stanC(0);
  sprawdz(doBledu >= 0 && logMa("zdarzenie=nieudana powod=haslo proba=1/3 koniec_prob=1 http=401", "", "", od) && c.otaKodyPliku.back() == 401,
          "(b) centrala odrzuca haslo OTA (401): koniec po jednej probie");
  sprawdz(c.otaWyniki.size() == 2 && c.otaWyniki[1] == "odmowa_panelu:haslo" && !c.ota.aktywna && c.nPlik == 2 && otaLogBezHasla(),
          "(b) panel zglasza odmowe \"haslo\" z numerem oferty 2; samego hasla nie ma w logu");
  ustaw(0, [](Centrala& x) { x.otaHaslo = SECRET_OTA_HASLO; });

  // (c) plik wiekszy niz partycja panelu (0x1F0000 = 2 031 616 B)
  biegnij(30000);
  const std::string zaDuzy = programPanelu(0x1F0000 + 4096, 0x36);
  otaCentralaWystawia(OTA_TAG_WYDANIA, zaDuzy);
  od = g_atrapa.serial.size();
  doBledu = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", "", od, 60000);
  info("(c) %s", liniaLogu("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", od).c_str());
  biegnij(6000);
  c = stanC(0);
  sprawdz(doBledu >= 0 && logMa("zdarzenie=nieudana powod=za_duzy proba=1/3 koniec_prob=1", "bajtow=0 ", "", od),
          "(c) plik wiekszy niz partycja: odrzucony po naglowku, zanim cokolwiek zostalo zapisane");
  sprawdz(c.otaWyniki.size() == 3 && c.otaWyniki[2] == "odmowa_panelu:za_duzy" && !c.ota.aktywna, "(c) panel zglasza odmowe \"za_duzy\"");

  // (d) centrala do 3.58.5 podaje jako firmware panelu program dla ESP32-S3 (firmware centrali)
  biegnij(30000);
  const std::string dlaS3 = programPanelu(300000, 0x37, 0x0009);
  sprawdz(otaCentralaWystawia("3.58.8", dlaS3).empty() && !stanC(0).ota.aktywna, "(d) centrala 3.58.6 sama odrzuca taki plik przy pobieraniu z GitHuba - oferty nie ma");
  otaStaraCentralaWystawia("3.58.8", dlaS3);
  od = g_atrapa.serial.size();
  doBledu = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", "", od, 60000);
  info("(d) %s", liniaLogu("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", od).c_str());
  const int plikowPo = stanC(0).nPlik;
  biegnij(120000);
  c = stanC(0);
  sprawdz(doBledu >= 0 && logMa("zdarzenie=nieudana powod=obraz proba=1/3 koniec_prob=1", "bajtow=0 ", "", od) && g_atrapa.otaBeginWywolan == 2,
          "(d) ze starszej centrali: panel sam rozpoznaje po naglowku, ze to nie program dla ESP32, i nie zapisuje nic");
  sprawdz(c.nPlik == plikowPo && c.panelOtaDostepna, "(d) centrala do 3.58.5 nadal podaje flage, ale panel tego pliku wiecej nie pobiera (2 minuty)");

  // (e) centrala 3.58.6 oferuje jeden plik, a wydaje inny (plik na jej dysku podmieniony po wystawieniu oferty)
  biegnij(30000);
  const std::string oferowany = programPanelu(300000, 0x3C);
  const std::string wydawany = programPanelu(300000, 0x3D);   // tez poprawny program dla ESP32 - tylko inny
  otaCentralaWystawia("3.58.9", oferowany);
  ustawC(0, [&](Centrala& x) { x.otaPlik = wydawany; });
  od = g_atrapa.serial.size();
  doBledu = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", "", od, 60000);
  info("(e) %s", liniaLogu("tag=OTA-PANEL lvl=ERR zdarzenie=nieudana", od).c_str());
  biegnij(6000);
  c = stanC(0);
  sprawdz(doBledu >= 0 && logMa("zdarzenie=nieudana powod=obraz proba=1/3 koniec_prob=1", "blad=\"pobrany plik ma inny identyfikator niz oferta\"", "", od) &&
          c.otaWyniki.back() == "odmowa_panelu:obraz" && !c.ota.aktywna,
          "(e) centrala wydaje inny plik, niz oferowala (choc tez poprawny): panel porownuje identyfikator z konca pliku z oferta i go nie uruchamia");

  // (f) po ofertach centrali 3.58.6 panel trafia na centrale do 3.58.5 (bez pol panel_ota_obraz i panel_ota_nr)
  biegnij(30000);
  otaStaraCentralaWystawia("3.59.0", programPanelu(OTA_ROZMIAR_PLIKU, 0x3E));
  od = g_atrapa.serial.size();
  const long doStartuF = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "", od, 60000);
  info("(f) %s", liniaLogu("tag=OTA-PANEL zdarzenie=start ", od).c_str());
  sprawdz(doStartuF >= 0 && logMa("zdarzenie=start wersja_docelowa=3.59.0 oferta=t:3.59.0 ", "", "", od),
          "(f) oferta bez identyfikatora po ofertach z identyfikatorem: panel nie przenosi identyfikatora ani numeru z poprzedniej oferty (klucz t:3.59.0)");
  ustaw(0, [](Centrala& x) { x.panelOtaDostepna = false; });   // centrala zdejmuje flage: koniec pobierania, bez restartu
  biegnij(6000);
  sprawdz(g_atrapa.otaUruchomiono == 0 && g_atrapa.restarty == 0 && g_atrapa.wdtZadzialal == 0 && ekranMa("55°C"), "przez caly scenariusz nic nie uruchomione, bez restartu, panel pracuje");
}

// --- OTA 9 -----------------------------------------------------------------
// Kiedy panel zaczyna. Oferta czeka juz przy wlaczeniu panelu; kolejne
// przeszkody: za wczesnie po starcie, ktos dotyka ekranu, malo pamieci,
// slaba bateria, zapis w NVS sie nie udaje. Na koniec centrala wycofuje oferte
// w trakcie pobierania (/update_panel_anuluj).
void scenariuszOtaWarunki() {
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x38);
  otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  auto czekaTeraz = [] { std::string w; ustawC(0, [&](Centrala& c) { w = c.otaPanel.czeka; }); return w; };
  auto pobran = [] { int n = 0; ustawC(0, [&](Centrala& c) { n = c.nPlik; }); return n; };
  // 0-30 s: ktos dotyka ekranu co pol sekundy
  std::string czeka10, czeka28;
  while (millis() < 30000) {
    lv_disp_trig_activity(NULL);
    biegnij(500);
    if (millis() >= 10000 && czeka10.empty()) czeka10 = czekaTeraz();
    if (millis() >= 28000 && czeka28.empty()) czeka28 = czekaTeraz();
  }
  info("powod czekania zgloszony centrali: w 10. sekundzie \"%s\", w 28. sekundzie \"%s\"", czeka10.c_str(), czeka28.c_str());
  sprawdz(czeka10 == "po_starcie" && pobran() == 0, "pierwsze 20 s po wlaczeniu: panel czeka (panel_ota_czeka=po_starcie)");
  sprawdz(czeka28 == "dotyk" && pobran() == 0, "ktos dotyka ekranu: panel czeka (panel_ota_czeka=dotyk)");
  // od 30 s nikt nie dotyka, ale wolnego RAM-u jest 20 kB
  const size_t ramByl = g_atrapa.ramWolny;
  g_atrapa.ramWolny = 20000;
  biegnij(10000);
  const std::string czeka40 = czekaTeraz();
  biegnij(10000);
  const std::string czeka50 = czekaTeraz();
  info("bez dotyku: w 40. sekundzie \"%s\", w 50. sekundzie (15 s od ostatniego dotyku minelo) \"%s\"", czeka40.c_str(), czeka50.c_str());
  sprawdz(czeka40 == "dotyk" && czeka50 == "pamiec" && pobran() == 0, "15 s po ostatnim dotyku panel bylby gotowy, ale ma 20 kB wolnego RAM-u: czeka (panel_ota_czeka=pamiec)");
  // pamiec wraca, ale panel pracuje na ogniwie z 12 % (3,70 V), bez USB
  g_atrapa.ramWolny = ramByl;
  g_atrapa.gpio[35] = HIGH;      // USB odlaczone
  g_atrapa.adcMv[34] = 1850;     // 1,85 V na dzielniku = 3,70 V na ogniwie
  biegnij(6000);
  const std::string czeka56 = czekaTeraz();
  sprawdz(czeka56 == "bateria" && pobran() == 0, "ogniwo 3,70 V bez zasilania z USB: panel czeka (panel_ota_czeka=bateria)");
  // USB wraca, ale zapis do NVS zawodzi
  g_atrapa.gpio[35] = LOW;
  g_atrapa.nvsZapisOdmawia = true;
  size_t od = g_atrapa.serial.size();
  const long doOdmowyNvs = otaCzekajNaLog("tag=OTA-PANEL lvl=ERR zdarzenie=brak_zapisu_nvs", "", od, 10000);
  biegnij(3000);
  sprawdz(doOdmowyNvs >= 0 && pobran() == 0 && !ekranMa("AKTUALIZACJA PANELU"),
          "zapis stanu do NVS sie nie udaje: panel nie zaczyna (bez zapisu nie mialby ochrony przed wgrywaniem w kolko)");
  g_atrapa.nvsZapisOdmawia = false;
  od = g_atrapa.serial.size();
  const long doStartu = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "proba=1/3", od, 60000);
  info("po usunieciu przeszkod: start po %ld ms; %s", doStartu, liniaLogu("tag=OTA-PANEL zdarzenie=start ", od).c_str());
  sprawdz(doStartu >= 0 && pobran() == 1, "przeszkody znikly: panel zaczyna pobierac");
  std::vector<std::string> kolejno;
  ustawC(0, [&](Centrala& c) { kolejno = c.otaCzekalo; });
  std::string lista;
  for (const std::string& s : kolejno) lista += s + " ";
  info("powody czekania zgloszone centrali, w kolejnosci: %s", lista.c_str());
  // centrala wycofuje oferte w trakcie pobierania
  biegnij(3000);
  const size_t zapisane = g_atrapa.otaZapisane.size();
  ustawC(0, [](Centrala& c) { if (panelOtaAnuluj(c.ota) != PANEL_OTA_BEZ_ZMIAN) c.otaWyniki.push_back("anulowano"); });
  od = g_atrapa.serial.size();
  const long doPrzerwania = otaCzekajNaLog("tag=OTA-PANEL lvl=WARN zdarzenie=przerwana powod=oferta_wycofana", "", od, 10000);
  info("oferta wycofana w trakcie pobierania (zapisane %zu B): przerwane po %ld ms", zapisane, doPrzerwania);
  biegnij(60000);
  diag::OtaZapis z;
  sprawdz(zapisane > 100000 && doPrzerwania >= 0 && doPrzerwania <= 2500 && !ekranMa("AKTUALIZACJA PANELU") && g_atrapa.otaPorzucono == 1,
          "centrala wycofuje oferte w trakcie pobierania: panel przerywa najdalej po 2,5 s, nakladka znika");
  sprawdz(otaZapisZNvs(z) && z.prob == 0 && pobran() == 1 && g_atrapa.otaUruchomiono == 0 && g_atrapa.restarty == 0,
          "przerwana proba sie nie liczy; przez kolejna minute panel niczego nie pobiera i sie nie restartuje");
}

// --- OTA 10 ----------------------------------------------------------------
// Centrala oferuje plik, z ktorego panel juz pracuje (np. /update_panel
// wyslane drugi raz, gdy panel byl wylaczony).
void scenariuszOtaTenSamPlik() {
  const std::string plik = programPanelu(300000, 0x39);
  memcpy(g_atrapa.otaSumaWlasna, plik.data() + plik.size() - 32, 32);   // panel pracuje z tego pliku
  const std::string obraz = otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  otaWlaczPanel(60000);
  Centrala c = stanC(0);
  info("centrala 3.58.6: %s; pobran: %d", c.otaWyniki.empty() ? "(bez decyzji)" : c.otaWyniki[0].c_str(), c.nPlik);
  sprawdz(c.nPlik == 0 && g_atrapa.otaBeginWywolan == 0 && c.otaWyniki == std::vector<std::string>{"potwierdzono_obraz"} && !c.ota.aktywna,
          "centrala 3.58.6 oferuje plik, z ktorego panel juz pracuje: panel nic nie pobiera, centrala potwierdza przy pierwszym zapytaniu");
  // To samo z centrala do 3.58.5: panel nie zna identyfikatora pliku przed pobraniem.
  otaStaraCentralaWystawia("3.58.9", plik);
  const size_t od = g_atrapa.serial.size();
  const long doKonca = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=ten_sam_plik", "", od, 60000);
  info("%s", liniaLogu("tag=OTA-PANEL zdarzenie=ten_sam_plik", od).c_str());
  biegnij(120000);
  c = stanC(0);
  info("centrala do 3.58.5: pobran: %d; zapis w NVS panelu: %s", c.nPlik, otaZapisOpis().c_str());
  diag::OtaZapis z;
  sprawdz(doKonca >= 0 && c.nPlik == 1 && g_atrapa.otaUruchomiono == 0 && g_atrapa.otaPorzucono == 1 && g_atrapa.restarty == 0,
          "centrala do 3.58.5 podaje ten sam plik: panel pobiera go raz, rozpoznaje po identyfikatorze z konca pliku i NIE wgrywa ani sie nie restartuje");
  sprawdz(otaZapisZNvs(z) && z.stan == diag::OTA_ZAPIS_DZIALA && std::string(z.klucz) == "t:3.58.9" && !ekranMa("AKTUALIZACJA PANELU"),
          "panel zapamietal, ze plik z tego wydania juz ma - przez kolejne 2 minuty nie pobiera go ponownie");
}

// --- OTA 11 ----------------------------------------------------------------
// W trakcie pobierania centrala przestaje odpowiadac na pytania o status
// (zajeta), ale plik wysyla dalej, powoli. Bez danych przez 12 s panel
// normalnie wymusza ponowne polaczenie WiFi, a po 45 s restartuje sie - w
// srodku pobierania jedno i drugie zerwaloby je bez potrzeby.
void scenariuszOtaStatusMilczy() {
  otaWlaczPanel(25000);
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x3B);
  ustaw(0, [](Centrala& c) { c.otaBajtowNaMs = 20; });   // 20 kB/s: 1,2 MB to ok. minuta
  otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  const size_t od = g_atrapa.serial.size();
  const long doStartu = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "", od, 10000);
  biegnij(2000);
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; });
  const int rozlaczenPrzed = g_atrapa.liczbaDisconnect;
  const OtaPrzebieg p = otaDoRestartu(180000);
  info("status bez odpowiedzi od 2. sekundy pobierania; pobieranie trwalo %ld ms; wymuszonych rozlaczen WiFi: %d", p.trwaloMs, g_atrapa.liczbaDisconnect - rozlaczenPrzed);
  info("%s", liniaLogu("tag=OTA-PANEL zdarzenie=pobrano_ok", od).c_str());
  sprawdz(doStartu >= 0 && p.trwaloMs >= 50000, "(pobieranie trwalo ponad 50 s bez ani jednej odpowiedzi na pytanie o status)");
  sprawdz(g_atrapa.liczbaDisconnect == rozlaczenPrzed && !logMa("zdarzenie=wymuszam_polaczenie", "", "", od) && !logMa("zdarzenie=autorestart", "", "", od),
          "w trakcie pobierania panel nie wymusza ponownego polaczenia WiFi i nie restartuje sie z braku danych");
  sprawdz(g_atrapa.otaUruchomiono == 1 && g_atrapa.restarty == 1 && std::string(g_atrapa.otaZapisane.begin(), g_atrapa.otaZapisane.end()) == plik &&
          g_atrapa.wdtZadzialal == 0, "plik dochodzi do konca i zostaje wgrany; watchdog nie zadzialal");
}

// --- OTA 12 ----------------------------------------------------------------
// Panel nie potrafi odczytac sumy wlasnego programu (uszkodzona partycja albo
// program bez dopisanej sumy). Bez identyfikatora nie moglby rozpoznac, co juz
// wgral - aktualizacja przez centrale jest wtedy wylaczona.
void scenariuszOtaBezIdentyfikatora() {
  g_atrapa.otaSumaBlad = true;
  const std::string plik = programPanelu(300000, 0x3A);
  otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  otaWlaczPanel(120000);
  Centrala c = stanC(0);
  info("%s", liniaLogu("zdarzenie=brak_identyfikatora_obrazu").c_str());
  info("zapytanie o status: %s", c.ostatniStatusSciezka.c_str());
  sprawdz(logMa("tag=OTA-PANEL lvl=WARN zdarzenie=brak_identyfikatora_obrazu"), "log: brak_identyfikatora_obrazu");
  sprawdz(c.ostatniStatusSciezka == "/api/status?panel_fw=" WERSJA_FW "&reset_powod=poweron", "zapytanie o status bez identyfikatora - w postaci sprzed v1.4.0");
  sprawdz(c.nStatusZFlagaOta >= 50 && c.nPlik == 0 && g_atrapa.otaBeginWywolan == 0 && g_atrapa.restarty == 0 && ekranMa("55°C"),
          "centrala podaje oferte przez 2 minuty, panel niczego nie pobiera i pracuje dalej");
}

#ifdef POMIAR_STERTY
// --- pomiar pamieci: aktualizacja (pomiar_pamieci.sh --przypadki) -------------
// Dwa przypadki, oba na pulpicie glownym (z otwartym ekranem Wykresy panel nie
// zaczyna - ma za malo wolnego RAM-u i zglasza centrali "pamiec"):
//   aktualizacja_przerwana - centrala wycofuje oferte w trakcie pobierania:
//                            ile pamieci aktualizacja brala i czy po niej cos zostaje;
//   aktualizacja_do_konca  - pobranie i zapis calego pliku, do restartu panelu.
// Liczone jest to, co bierze firmware: bufor sektora w Update (4096 B, atrapa
// bierze go ze sterty tak jak biblioteka), nakladka z paskiem postepu i
// odpytania centrali, ktore ida w tym samym czasie. Pamiec WiFi i lwIP plytki
// dolicza pomiar_pamieci.sh (SIEC_*).
void scenariuszPomiarOta() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -33, 0));
  { LiczFirmware licz; setup(); }
  biegnij(25000);
  g_przypBaza = zyweWSpoczynku();
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x35);

  pomiar_zeruj_szczyty();
  otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  size_t od = g_atrapa.serial.size();
  const long doStartu = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "", od, 20000);
  biegnij(4000);
  const size_t zapisane = g_atrapa.otaZapisane.size();
  const bool nakladka = ekranMa("AKTUALIZACJA PANELU");
  ustawC(0, [](Centrala& c) { panelOtaAnuluj(c.ota); });
  od = g_atrapa.serial.size();
  const long doPrzerwania = otaCzekajNaLog("tag=OTA-PANEL lvl=WARN zdarzenie=przerwana", "", od, 10000);
  biegnij(5000);
  const int szczyt1 = (int)(pomiar_szczyt_esp() - g_przypBaza);
  const int po1 = (int)(zyweWSpoczynku() - g_przypBaza);
  printf("PRZYPADEK aktualizacja_przerwana szczyt=%d po=%d start_ms=%ld zapisane=%zu nakladka=%d przerwana_ms=%ld nakladka_po=%d porzucono=%d\n", szczyt1, po1, doStartu,
         zapisane, nakladka ? 1 : 0, doPrzerwania, ekranMa("AKTUALIZACJA PANELU") ? 1 : 0, g_atrapa.otaPorzucono);
  fflush(stdout);

  pomiar_zeruj_szczyty();
  otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  od = g_atrapa.serial.size();
  const long doStartu2 = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "", od, 60000);
  const OtaPrzebieg p = otaDoRestartu(120000);
  printf("PRZYPADEK aktualizacja_do_konca szczyt=%d po=%d start_ms=%ld trwalo_ms=%ld statusow=%d uruchomiono=%d caly_plik=%d restart=%d wdt=%d\n",
         (int)(pomiar_szczyt_esp() - g_przypBaza), (int)(pomiar_zywe_esp() - g_przypBaza), doStartu2, p.trwaloMs, p.statusow, g_atrapa.otaUruchomiono,
         std::string(g_atrapa.otaZapisane.begin(), g_atrapa.otaZapisane.end()) == plik ? 1 : 0, g_poRestarcie ? 1 : 0, g_atrapa.wdtZadzialal);
  fflush(stdout);
}
#endif
#else   // zrodla firmware'u starsze niz v1.4.0 (porownanie przez SRC=...): te scenariusze ich nie dotycza
void otaTylkoOdV140() { sprawdz(false, "firmware ma aktualizacje OTA w postaci z v1.4.0 (diagnostyka_panelu.h: DIAG_MA_OTA)"); }
void scenariuszOtaWTrakciePracy() { otaTylkoOdV140(); }
void scenariuszOtaPoRestarcie() { otaTylkoOdV140(); }
void scenariuszOtaWycofanyFirmware() { otaTylkoOdV140(); }
void scenariuszOtaStaraCentrala() { otaTylkoOdV140(); }
void scenariuszOtaStaraCentralaPoRestarcie() { otaTylkoOdV140(); }
void scenariuszOtaNieudanePobieranie() { otaTylkoOdV140(); }
void scenariuszOtaAlarm() { otaTylkoOdV140(); }
void scenariuszOtaZlyPlik() { otaTylkoOdV140(); }
void scenariuszOtaWarunki() { otaTylkoOdV140(); }
void scenariuszOtaTenSamPlik() { otaTylkoOdV140(); }
void scenariuszOtaStatusMilczy() { otaTylkoOdV140(); }
void scenariuszOtaBezIdentyfikatora() { otaTylkoOdV140(); }
#ifdef POMIAR_STERTY
void scenariuszPomiarOta() { printf("PRZYPADEK-INFO ota=brak (zrodla firmware'u starsze niz v1.4.0)\n"); }
#endif
#endif


// ===========================================================================
// POMIAR OBCIAZENIA W SPOCZYNKU (pomiar_obciazenia.sh) - same liczby, bez oceny
// ===========================================================================
// Ile panel rysuje, ile razy pyta centrale i ile razy prosi o pamiec, gdy na
// ekranie NIC sie nie zmienia - oraz czy po dluzszym czasie bez dotyku, na
// samej baterii, cokolwiek wylacza albo przygasza.
//
// Co te liczby znacza na plytce:
//  - piksele i liczba okien rysowania: LVGL i lv_conf.h sa prawdziwe, zegar
//    jest sztuczny, a rysowanie zalezy tylko od danych i od zegara - liczba
//    pikseli oddanych do ekranu jest wiec taka sama jak na plytce. Kazdy
//    piksel to 3 bajty po SPI (ILI9488 w TFT_eSPI: kolor 18-bitowy).
//  - zapytania HTTP: takie same (wynikaja z odstepow w main.cpp).
//  - prosby o pamiec: LVGL i ArduinoJson licza sie w calosci; napisy String
//    nie (atrapa String to std::string) - na plytce jest ich wiec troche wiecej.
//  - obroty petli: GORNA granica. Tutaj rysowanie i SPI nie zajmuja czasu;
//    na plytce zajmuja, wiec obrotow jest mniej.
// Czego tu nie ma: pradu, czasu rysowania, pracy radia. To trzeba zmierzyc
// na plytce.
struct ObciazenieStan {
  unsigned long long piksele, prosb, prosbBajtow, obroty;
  unsigned long okna, podswietlenie;
  int nStatus, nUstawienia, nPost;
  unsigned long ms;
};
ObciazenieStan obciazenieTeraz() {
  ObciazenieStan o;
  o.piksele = g_atrapa.spiPikseli;
  o.okna = g_atrapa.spiOkien;
  o.podswietlenie = g_atrapa.podswietlenieZapisow;
  o.prosb = pamiec::prosb;
  o.prosbBajtow = pamiec::prosbBajtow;
  o.obroty = g_obrotowPetli;
  const Centrala c = kopia(0);
  o.nStatus = c.nStatus;
  o.nUstawienia = c.nUstawienia;
  o.nPost = c.nPost;
  o.ms = millis();
  return o;
}
void obciazenieWiersz(const char* stan, const ObciazenieStan& a, const ObciazenieStan& b) {
  const double minut = (double)(b.ms - a.ms) / 60000.0;
  const double pikseli = (double)(b.piksele - a.piksele);
  const int statusow = b.nStatus - a.nStatus;
  const double naStatus = statusow > 0 ? pikseli / statusow : 0.0;
  printf("OBCIAZENIE | %-52s | %4.0f s | %6.2f ekranu/min | %9.0f px/min | %5.2f MB SPI/min | %6.0f px na odczyt statusu = %3.0f %% ekranu | "
         "%4.1f zapytan HTTP/min | %5.0f prosb o pamiec/min (%4.0f kB) | do %3.0f obrotow petli/s\n",
         stan, (double)(b.ms - a.ms) / 1000.0, pikseli / minut / (480.0 * 320.0), pikseli / minut, pikseli * 3.0 / minut / 1e6,
         naStatus, naStatus * 100.0 / (480.0 * 320.0),
         (double)(statusow + (b.nUstawienia - a.nUstawienia) + (b.nPost - a.nPost)) / minut,
         (double)(b.prosb - a.prosb) / minut, (double)(b.prosbBajtow - a.prosbBajtow) / minut / 1000.0,
         (double)(b.obroty - a.obroty) / ((double)(b.ms - a.ms) / 1000.0));
  fflush(stdout);
}
void obciazenieOkres(const char* stan, unsigned long ms) {
  const ObciazenieStan a = obciazenieTeraz();
  biegnij(ms);
  obciazenieWiersz(stan, a, obciazenieTeraz());
}
void scenariuszPomiarObciazenia() {
  // [v1.5.0] Stany A-F na ladowarce (GPIO35 nisko), ogniwo 3,90 V: od v1.5.0
  // panel na samej baterii po minucie bez dotyku przygasza ekran, a po pieciu
  // usypia - pomiar obciazenia "w spoczynku z jasnym ekranem" musi wiec isc na
  // USB. Co panel robi na baterii bez dotyku, pokazuje osobny blok na koncu.
  g_atrapa.gpio[35] = LOW;
  g_atrapa.adcMv[34] = 1950;
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  const unsigned long startMs = millis();
  const unsigned long podswietleniePoStarcie = g_atrapa.podswietlenieZapisow;
  biegnij(15000);

  obciazenieOkres("A pulpit, dane bez zmian, pompa stoi", 120000);
  ustaw(0, [](Centrala& c) { c.pompa = true; });
  biegnij(6000);
  obciazenieOkres("B pulpit, dane bez zmian, pompa pracuje (wirnik)", 120000);
  ustaw(0, [](Centrala& c) { c.pompa = false; });
  biegnij(6000);
  {
    const ObciazenieStan a = obciazenieTeraz();
    for (int i = 0; i < 12; i++) {
      ustaw(0, [](Centrala& c) { c.tOgrz += 1.0; });
      biegnij(10000);
    }
    obciazenieWiersz("C pulpit, jedna wartosc zmienia sie co 10 s", a, obciazenieTeraz());
  }
  // Centrala milczy 37 s - krocej niz prog samoczynnego restartu (45 s).
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_MILCZY; c.trybUstawienia = TRYB_MILCZY; });
  biegnij(12000);
  obciazenieOkres("D centrala milczy, kafelki pokazuja \"--\"", 25000);
  ustaw(0, [](Centrala& c) { c.trybStatus = TRYB_OK; c.trybUstawienia = TRYB_OK; });
  biegnij(8000);
  if (kliknij("POMPA")) {
    biegnij(1000);
    obciazenieOkres("E otwarty ekran POMPA (animacje ikon)", 50000);
  } else {
    printf("OBCIAZENIE-INFO stan E pominiety: na ekranie nie ma kafelka POMPA\n");
  }
  biegnij(70000);   // ekran POMPA sam wraca na pulpit po minucie bez dotyku
  obciazenieOkres("F pulpit po powrocie, dane bez zmian", 120000);

  // Do tej chwili plytka pracowala na ladowarce bez jednego dotkniecia ekranu.
  printf("OBCIAZENIE-INFO na USB, bez dotyku przez %lu s: podswietlenie %ld/255, zmian jasnosci od konca startu: %lu; "
         "ostatni dotyk wg LVGL: %lu s temu; usniec: %d\n",
         (millis() - startMs) / 1000UL, g_atrapa.podswietlenieWypelnienie, g_atrapa.podswietlenieZapisow - podswietleniePoStarcie,
         (unsigned long)(lv_disp_get_inactive_time(nullptr) / 1000UL), g_atrapa.usnal);
  // [v1.5.0] Ladowarka wyjeta, ktos dotyka raz i odchodzi: kiedy ekran
  // przygasa, ile wtedy rysuje, kiedy panel usypia.
  g_atrapa.gpio[35] = HIGH;
  lv_disp_trig_activity(nullptr);
  const unsigned long odDotyku = millis();
  long przygaslPoS = -1, usnalPoS = -1;
  {
    const ObciazenieStan a = obciazenieTeraz();
    while (millis() - odDotyku < 70000) { biegnij(1000); if (przygaslPoS < 0 && g_atrapa.podswietlenieWypelnienie <= 15) przygaslPoS = (long)((millis() - odDotyku) / 1000UL); }
    obciazenieWiersz("G bateria, pierwsza minuta po dotyku (jasno, potem 5 %)", a, obciazenieTeraz());
  }
  obciazenieOkres("H bateria, ekran przyciemniony do 5 %, dane bez zmian", 120000);
  while (millis() - odDotyku < 400000 && g_atrapa.usnal == 0) biegnij(1000);
  if (g_atrapa.usnal > 0) usnalPoS = (long)((g_atrapa.usnalMs - odDotyku) / 1000UL);
  printf("OBCIAZENIE-INFO na baterii po dotyku: ekran przygasl po %ld s, gleboki sen po %ld s (-1 = nie); podswietlenie na koncu %ld/255\n",
         przygaslPoS, usnalPoS, g_atrapa.podswietlenieWypelnienie);
  printf("OBCIAZENIE-INFO ekran = 153600 px; 1 px = 3 bajty po SPI (ILI9488, kolor 18-bitowy); status co 2 s, ustawienia co 60 s w tle (co 5 s przy otwartym ekranie ustawien, od v1.4.3)\n");
  // Prototyp \"ustaw tylko wtedy, gdy wartosc sie zmienila\" (pomiar_obciazenia.sh --prototyp): ile wywolan pominal.
  if (obciazenie_prototyp_pominiete != nullptr && obciazenie_prototyp_wykonane != nullptr) {
    static const char* const NAZWY[4] = {"lv_label_set_text", "lv_obj_set_local_style_prop", "lv_img_set_src", "lv_obj_clear_flag"};
    for (int i = 0; i < 4; i++)
      printf("OBCIAZENIE-INFO prototyp: %-28s wywolan z ta sama wartoscia (pominiete) %6lu, ze zmiana (wykonane) %6lu\n", NAZWY[i],
             obciazenie_prototyp_pominiete[i], obciazenie_prototyp_wykonane[i]);
  }
}

// --- sen (v1.5.0) ------------------------------------------------------------
// Krok 3 planu: na baterii po minucie bez dotyku ekran przygasa do 5 %, po
// pieciu minutach panel usypia; dotyk albo przycisk budzenia przywraca
// jasnosc; na USB nic z tego sie nie dzieje; alarm i aktualizacja wstrzymuja
// sen; rozladowane ogniwo usypia od razu z napisem.
bool senOgniwoNaBaterii(int mvNaDzielniku = 1950) {   // 1950 mV x 2 = 3,90 V
  g_atrapa.gpio[35] = HIGH;      // USB odlaczone (pull-up 10k wygrywa)
  g_atrapa.adcMv[34] = mvNaDzielniku;
  return true;
}
bool tftMa(const char* napis) { for (const std::string& t : g_atrapa.napisyTft) if (t == napis) return true; return false; }
long senWypelnienie() { return g_atrapa.podswietlenieWypelnienie; }
bool senJasno() { return senWypelnienie() >= 250; }               // 100 % = 255
bool senPrzyciemnione() { return senWypelnienie() >= 10 && senWypelnienie() <= 15; }   // 5 % = 12

void scenariuszSenNaBaterii() {
  senOgniwoNaBaterii();
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  const unsigned long start = millis();
  biegnij(3000);
  info("%s", liniaLogu("tag=BATERIA").c_str());
  sprawdz(logMa("tag=BATERIA napiecie=3.90V", "procent=", "ladowanie=0"), "pierwszy pomiar ogniwa od razu po starcie (nie po 30 s): 3,90 V, bez ladowania");
  sprawdz(senJasno() && !logMa("tag=SEN"), "tuz po starcie: pelna jasnosc, zadnej linii tag=SEN");

  // 59 s od startu nikt nie dotknal - jeszcze jasno; po minucie przyciemnienie.
  biegnij(59000 - (millis() - start));
  info("59 s po setup(): wypelnienie %ld/255, bez dotyku wg LVGL %lu ms", senWypelnienie(), (unsigned long)lv_disp_get_inactive_time(NULL));
  sprawdz(senJasno(), "59 s bez dotyku: nadal pelna jasnosc");
  biegnij(3000);
  info("po 62 s: wypelnienie %ld/255; %s", senWypelnienie(), liniaLogu("tag=SEN zdarzenie=przyciemnienie").c_str());
  sprawdz(senPrzyciemnione(), "62 s bez dotyku na baterii: podswietlenie 5 % (wypelnienie 12/255)");
  sprawdz(logMa("tag=SEN zdarzenie=przyciemnienie powod=bez_dotyku", "napiecie=3.90V", "jasnosc=5%"), "log: tag=SEN zdarzenie=przyciemnienie powod=bez_dotyku napiecie=3.90V jasnosc=5%");
  sprawdz(ekranMa("ZEWN") && kopia(0).nStatus > 20, "przyciemniony panel dalej pracuje: pulpit na ekranie, centrala odpytywana");

  // Suwak harmonogramu / zmiana okna dzien-noc nie moze rozjasnic przyciemnionego ekranu.
  const unsigned long zapisowPrzed = g_atrapa.podswietlenieZapisow;
  biegnij(20000);
  sprawdz(senPrzyciemnione(), "20 s pozniej wciaz 5 % (nic nie rozjasnilo po cichu)");
  info("zapisow jasnosci w czasie przyciemnienia: %lu", g_atrapa.podswietlenieZapisow - zapisowPrzed);

  // Dotkniecie szyby: jasnosc wraca natychmiast, licznik od nowa.
  size_t od = g_atrapa.serial.size();
  lv_disp_trig_activity(NULL);
  biegnij(100);
  sprawdz(senJasno(), "dotyk: pelna jasnosc wraca w ciagu 100 ms");
  sprawdz(logMa("tag=SEN zdarzenie=jasnosc powod=dotyk", "", "", od), "log: tag=SEN zdarzenie=jasnosc powod=dotyk");
  biegnij(55000);
  sprawdz(senJasno(), "55 s po dotyku: nadal jasno (licznik liczony od dotyku)");
  biegnij(7000);
  sprawdz(senPrzyciemnione(), "62 s po dotyku: znow 5 %");

  // Przycisk budzenia trzymany w czasie pracy = aktywnosc.
  od = g_atrapa.serial.size();
  g_atrapa.gpio[14] = LOW;
  biegnij(200);
  g_atrapa.gpio[14] = HIGH;
  sprawdz(senJasno() && logMa("tag=SEN zdarzenie=jasnosc powod=dotyk", "", "", od), "przycisk GPIO14 wcisniety: jasnosc wraca jak po dotyku");

  // 5 minut bez niczego: przyciemnienie po 1 min, sen po 5 min.
  const unsigned long odPrzycisku = millis();
  od = g_atrapa.serial.size();
  biegnij(299000);
  sprawdz(g_atrapa.usnal == 0 && senPrzyciemnione(), "4 min 59 s po przycisku: przyciemniony, ale jeszcze nie spi");
  biegnij(3000);
  info("usniecie %lu s po ostatniej aktywnosci; %s", (g_atrapa.usnalMs - odPrzycisku) / 1000UL, liniaLogu("tag=SEN zdarzenie=usypianie", od).c_str());
  sprawdz(g_atrapa.usnal == 1, "5 min bez dotyku na baterii: esp_deep_sleep_start()");
  sprawdz(g_atrapa.usnalMs - odPrzycisku >= 300000 && g_atrapa.usnalMs - odPrzycisku <= 302000, "sen dokladnie po 5 min (+-2 s) od ostatniej aktywnosci");
  sprawdz(logMa("tag=SEN zdarzenie=usypianie powod=bez_dotyku", "napiecie=3.90V", "bez_dotyku_s=30", od), "log: tag=SEN zdarzenie=usypianie powod=bez_dotyku napiecie=3.90V bez_dotyku_s=300");
  sprawdz(senWypelnienie() == 0, "przed snem podswietlenie 0");
  sprawdz(g_atrapa.pinTrzymany[21] && g_atrapa.pinTrzymany[13], "przed snem gpio_hold_en na podswietleniu (GPIO21) i brzeczyku (GPIO13)");
  sprawdz(g_atrapa.gpio[13] == LOW && g_atrapa.tonHz == 0, "brzeczyk przed snem: cisza, pin w stanie niskim");
  sprawdz(g_atrapa.snuExt0Pin == 14 && g_atrapa.snuExt0Poziom == 0, "budzenie ext0: GPIO14, stan niski (przycisk)");
  sprawdz(g_atrapa.snuExt1Maska == (1ULL << 35) && g_atrapa.snuExt1Tryb == 0, "budzenie ext1: GPIO35 ALL_LOW (wlozona ladowarka)");
  sprawdz(!logMa("BATERIA ROZLADOWANA") && !tftMa("BATERIA ROZLADOWANA"), "zwykly sen z bezczynnosci: bez napisu o rozladowanej baterii");
  sprawdz(g_atrapa.restarty == 0, "bez restartu");
}

void scenariuszSenUsbNieUsypia() {
  // Ogniwo podlaczone I ladowarka w TP4056 (GPIO35 nisko) - zachowanie jak do v1.4.7.
  g_atrapa.gpio[35] = LOW;
  g_atrapa.adcMv[34] = 1950;
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  biegnij(400000);
  sprawdz(g_atrapa.usnal == 0 && senJasno(), "na USB przez 6,5 min bez dotyku: pelna jasnosc, bez snu");
  sprawdz(!logMa("tag=SEN"), "na USB: zadnej linii tag=SEN");
  sprawdz(logMa("tag=BATERIA napiecie=3.90V", "ladowanie=1"), "wskaznik: ogniwo 3,90 V, laduje sie");
  sprawdz(ekranMa("64% USB"), "[v1.5.3] wskaznik z ogniwem i ladowarka: \"64% USB\" (nie sam kolor)");
  zrzutEkranu("1_usb_z_ogniwem");

  // Ladowarka wyjeta w trakcie: od tej chwili liczy sie bezczynnosc wg LVGL
  // (ostatni dotyk byl dawno) - przyciemnienie przy najblizszym sprawdzeniu, sen
  // nie od razu? Nie: bez dotyku od startu minelo > 5 min, wiec decyzja to sen.
  // Zeby nie zaskoczyc uzytkownika, ktory wlasnie wyjal wtyczke, dotyk zeruje licznik.
  lv_disp_trig_activity(NULL);
  size_t odWyjecia = g_atrapa.serial.size();
  g_atrapa.gpio[35] = HIGH;
  biegnij(2000);
  sprawdz(g_atrapa.usnal == 0 && senJasno(), "ladowarka wyjeta tuz po dotyku: pracuje jasno");
  sprawdz(ekranMa("64%") && !ekranMa("64% USB") && logMa("tag=ZASILANIE zdarzenie=usb_odlaczone napiecie=3.90V", "", "", odWyjecia),
          "[v1.5.3] 2 s po wyjeciu ladowarki wskaznik juz bez \"USB\" (nie czeka na pomiar co 30 s), log usb_odlaczone");
  biegnij(61000);
  sprawdz(senPrzyciemnione(), "minute pozniej: przyciemnienie (panel juz na baterii)");

  // Ladowarka z powrotem: jasnosc wraca sama (powod=usb).
  size_t od = g_atrapa.serial.size();
  g_atrapa.gpio[35] = LOW;
  biegnij(1500);
  sprawdz(senJasno() && logMa("tag=SEN zdarzenie=jasnosc powod=usb", "", "", od), "ladowarka wlozona: pelna jasnosc bez dotyku, log powod=usb");
  sprawdz(ekranMa("64% USB") && logMa("tag=ZASILANIE zdarzenie=usb_podlaczone", "", "", od), "[v1.5.3] 1,5 s po wlozeniu: \"64% USB\", log usb_podlaczone");
  biegnij(400000);
  sprawdz(g_atrapa.usnal == 0, "dalej na USB: bez snu");

  // Sam USB, bez ogniwa (jak na biurku): tez nigdy.
  g_atrapa.adcMv[34] = 142;
  biegnij(400000);
  sprawdz(g_atrapa.usnal == 0 && senJasno() && ekranMa("USB"), "bez ogniwa (wskaznik USB): bez snu i przyciemniania");
}

void scenariuszSenAlarmIOta() {
  senOgniwoNaBaterii();
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  // Alarm przegrzania od 10. sekundy, trwa 7 minut bez dotyku.
  biegnij(10000);
  ustaw(0, [](Centrala& c) { c.tOgrz = 135.0; c.alarmOgrzewanie = true; });
  biegnij(5000);
  sprawdz(ekranMa("PRZEGRZANIE"), "ekran alarmu");
  sprawdz(logMa("tag=SEN zdarzenie=sen_wstrzymany powod=alarm"), "log: tag=SEN zdarzenie=sen_wstrzymany powod=alarm (raz)");
  biegnij(420000);
  sprawdz(g_atrapa.usnal == 0 && senJasno(), "7 min alarmu bez dotyku na baterii: jasno, bez snu");
  sprawdz(ileLinii("tag=SEN zdarzenie=sen_wstrzymany") == 1, "linia sen_wstrzymany tylko raz, nie co sekunde");
  // Alarm ustaje: licznik bezczynnosci jest stary (> 5 min) - panel przyciemnia i
  // usypia dopiero po normalnych progach liczonych od... ostatniego dotyku. Nikt
  // nie dotykal od startu, wiec sen przychodzi w ciagu sekundy. To zamierzone:
  // alarm sie skonczyl, nikogo nie bylo przy panelu.
  ustaw(0, [](Centrala& c) { c.tOgrz = 70.0; c.alarmOgrzewanie = false; });
  biegnij(8000);
  sprawdz(g_atrapa.usnal == 1 && logMa("tag=SEN zdarzenie=usypianie powod=bez_dotyku"), "alarm ustal, nikt nie dotykal od 7 min: sen");
}

#ifdef DIAG_MA_OTA
void scenariuszSenOta() {
  senOgniwoNaBaterii(2050);   // 4,10 V - duzo powyzej progu OTA_BATERIA_MIN_PROC (30 %)
  ustaw(0, [](Centrala& c) { c.otaBajtowNaMs = 6; });   // wolne lacze: 1,2 MB idzie ok. 200 s
  otaWlaczPanel(25000);       // po OTA_PO_STARCIE_MS, bez dotyku od startu
  const std::string plik = programPanelu(OTA_ROZMIAR_PLIKU, 0x31);
  otaCentralaWystawia(OTA_TAG_WYDANIA, plik);
  const size_t od = g_atrapa.serial.size();
  const long doStartu = otaCzekajNaLog("tag=OTA-PANEL zdarzenie=start ", "", od, 10000);
  sprawdz(doStartu >= 0, "aktualizacja panelu ruszyla (na baterii 4,10 V)");
  biegnij(5000);
  sprawdz(ekranMa("AKTUALIZACJA PANELU"), "nakladka aktualizacji na ekranie");
  // Od startu minelo > 1 min bez dotyku, trwa pobieranie: zadnego przyciemnienia ani snu.
  biegnij(60000);
  info("%s", liniaLogu("tag=SEN", od).c_str());
  sprawdz(senJasno() && g_atrapa.usnal == 0, "w trakcie pobierania na baterii: jasno, bez snu (ponad 1,5 min bez dotyku)");
  sprawdz(logMa("tag=SEN zdarzenie=sen_wstrzymany powod=ota", "", "", od), "log: tag=SEN zdarzenie=sen_wstrzymany powod=ota");
  sprawdz(!logMa("tag=SEN zdarzenie=przyciemnienie", "", "", od), "bez przyciemnienia w trakcie pobierania");
}
#else
void scenariuszSenOta() { sprawdz(false, "firmware ma aktualizacje OTA w postaci z v1.4.0 (diagnostyka_panelu.h: DIAG_MA_OTA)"); }
#endif

void scenariuszSenRozladowana() {
  // Ogniwo 3,25 V (1625 mV na dzielniku): ponizej SEN_NAPIECIE_MIN_V.
  senOgniwoNaBaterii(1625);
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  const unsigned long poSetup = millis();
  lv_disp_trig_activity(NULL);   // ktos wlasnie dotknal - nie ma znaczenia
  biegnij(6000);
  info("%s", liniaLogu("tag=SEN zdarzenie=usypianie").c_str());
  sprawdz(g_atrapa.usnal == 1, "ogniwo 3,25 V bez ladowarki: sen od razu po starcie, mimo dotyku");
  sprawdz(logMa("tag=SEN zdarzenie=usypianie powod=bateria_rozladowana", "napiecie=3.25V"), "log: powod=bateria_rozladowana napiecie=3.25V");
  sprawdz(tftMa("BATERIA ROZLADOWANA") && tftMa("Podlacz ladowarke. Panel usypia."), "napis \"BATERIA ROZLADOWANA / Podlacz ladowarke. Panel usypia.\" przed snem");
  info("od konca setup() do snu: %lu ms (w tym napis %u ms)", g_atrapa.usnalMs - poSetup, (unsigned)diag::SEN_NAPIS_MS);
  sprawdz(g_atrapa.usnalMs - poSetup >= diag::SEN_NAPIS_MS && g_atrapa.usnalMs - poSetup <= diag::SEN_NAPIS_MS + 1500, "napis stoi 2,5 s, potem sen");
  sprawdz(g_atrapa.pinTrzymany[21] && g_atrapa.pinTrzymany[13] && senWypelnienie() == 0, "podswietlenie 0 i hold na GPIO21/GPIO13 jak przy zwyklym snie");
}

void scenariuszSenRozladowanaAlarm() {
  // 3,25 V + alarm: alarm wazniejszy (ekran i brzeczyk zostaja). 3,05 V: sen mimo alarmu.
  senOgniwoNaBaterii(1625);
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  ustaw(0, [](Centrala& c) { c.tOgrz = 135.0; c.alarmOgrzewanie = true; });
  setup();
  biegnij(30000);
  sprawdz(g_atrapa.usnal == 0 && ekranMa("PRZEGRZANIE"), "3,25 V w alarmie: panel nie spi, ekran alarmu stoi");
  g_atrapa.adcMv[34] = 1525;   // 3,05 V
  biegnij(35000);              // nastepny pomiar baterii (co 30 s) + decyzja
  sprawdz(g_atrapa.usnal == 1 && logMa("tag=SEN zdarzenie=usypianie powod=bateria_krytyczna", "napiecie=3.05V"), "3,05 V w alarmie: sen (powod=bateria_krytyczna), brzeczyk wyciszony");
  sprawdz(g_atrapa.tonHz == 0 && g_atrapa.gpio[13] == LOW, "brzeczyk przed snem: cisza");
}

// --- sen (v1.5.1): trzy uwagi uzytkownika po wgraniu v1.5.0 ----------------
// 1. Po wybudzeniu przyciskiem od razu pulpit (ekran startowy z wersja tylko
//    przy starcie zasilania). 2. Pierwsze dotkniecie przyciemnionego ekranu
//    tylko rozjasnia (filtr diag::dotykPrzepusc(), sprawdzany jednostkowo w
//    test_diagnostyka.cpp - atrapa dotyku jest "skalibrowana na zero", wiec
//    tutaj nie da sie dotknac prawdziwym palcem). 3. Czasy przyciemnienia i snu
//    do wyboru na ekranie WYSWIETLACZ.
void scenariuszSenPoWybudzeniu() {
  senOgniwoNaBaterii();
  g_atrapa.wybudzenie = 2;   // ESP_SLEEP_WAKEUP_EXT0 = przycisk GPIO14
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  // Pamiec RTC jak po prawdziwym snie: BSSID i kanal centrali znane, bez skanu.
  memcpy(rtcBssidCentrali, BSSID_PIEC, 6);
  rtcKanalCentrali = 6;
  rtcBssidZnany = true;
  ustaw(0, [](Centrala& c) { c.fw = "v3.58.10"; });
  const unsigned long przed = millis();
  const unsigned long long pikseliPrzed = g_atrapa.spiPikseli;
  setup();
  const unsigned long czasSetupMs = millis() - przed;
  sprawdz(logMa("tag=ZASILANIE zdarzenie=wybudzenie zrodlo=przycisk"), "log: wybudzenie zrodlo=przycisk");
  sprawdz(!tftMa("WYSWIETLACZ CO") && !tftMa("Panel " WERSJA_FW) && !tftMa("Szukam centrali") && !tftMa("Laczenie z WiFi") && !tftMa("Centrala v3.58.10"),
          "po wybudzeniu: ZADNEGO napisu ekranu startowego (ani tytulu, ani wersji, ani \"Laczenie z WiFi\")");
  const size_t pulpit = g_atrapa.serial.find("tag=SEN zdarzenie=pulpit_po_wybudzeniu");
  const size_t polaczono = g_atrapa.serial.find("zdarzenie=polaczono");
  info("%s", liniaLogu("tag=SEN zdarzenie=pulpit_po_wybudzeniu").c_str());
  sprawdz(pulpit != std::string::npos && polaczono != std::string::npos && pulpit < polaczono,
          "pulpit LVGL wyslany do wyswietlacza PRZED polaczeniem z WiFi (log pulpit_po_wybudzeniu przed polaczono)");
  sprawdz(g_atrapa.spiPikseli - pikseliPrzed >= 153600ULL, "w setup() poszedl do wyswietlacza co najmniej caly ekran pikseli (pulpit)");
  info("setup() po wybudzeniu trwal %lu ms czasu plytki, pulpit na wyswietlaczu po %s (zimny start: >= 1500 ms samej pauzy na wersje)",
       czasSetupMs, liniaLogu("tag=SEN zdarzenie=pulpit_po_wybudzeniu").c_str() + strlen("tag=SEN zdarzenie=pulpit_po_wybudzeniu "));
  // Zimny start: 300 ms rozruchu + 400 ms laczenia + pierwsze dane + 1500 ms pauzy na wersje = ok. 3 s; po wybudzeniu bez tej pauzy.
  sprawdz(czasSetupMs < 2000 && !tftMa("Szukam centrali") && !logMa("zdarzenie=skan_centrala"), "bez 1,5 s pauzy ekranu startowego (setup < 2 s) i bez skanu (BSSID z pamieci RTC)");
  sprawdz(logMa("tag=PANEL zdarzenie=ekran_startowy", "panel=" WERSJA_FW, "centrala=v3.58.10"), "linia tag=PANEL zdarzenie=ekran_startowy zostaje w logu (wersje do diagnostyki)");
  biegnij(3000);
  sprawdz(ekranMa("BOJLER") && ekranMa("ZEWN") && drugiPulpit() != lv_scr_act(), "po 3 s: pulpit z kafelkami, dane z centrali");
  sprawdz(senJasno(), "po wybudzeniu pelna jasnosc");
  zrzutEkranu("1_po_wybudzeniu");

  // Licznik bezczynnosci liczy sie od wybudzenia: 1 min -> 5 %, jak zwykle.
  biegnij(60000);
  sprawdz(senPrzyciemnione(), "minuta po wybudzeniu bez dotyku: znow 5 %");
}

// [v1.5.4] Wgrywanie z PlatformIO przez WiFi (ArduinoOTA): gotowe po polaczeniu,
// ekran z paskiem w trakcie, blad -> pulpit i dalsza praca, sukces -> restart.
void scenariuszOtaVscode() {
  g_atrapa.gpio[35] = HIGH;      // na baterii - zeby sprawdzic tez przyciemnienie
  g_atrapa.adcMv[34] = 1950;
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 1, -60, 0));
  setup();
  sprawdz(g_atrapa.otaVscodeBegin == 0, "przed polaczeniem z WiFi ArduinoOTA.begin() jeszcze nie bylo");
  biegnij(15000);
  sprawdz(g_atrapa.otaVscodeBegin == 1 && g_atrapa.otaVscodeHandle > 100,
          "po polaczeniu: ArduinoOTA.begin() raz, handle() w kazdym obrocie petli");
  info("%s", liniaLogu("tag=OTA-VSCODE zdarzenie=gotowe").c_str());
  sprawdz(logMa("tag=OTA-VSCODE zdarzenie=gotowe", "port=3232"), "log: tag=OTA-VSCODE zdarzenie=gotowe ... port=3232");
  sprawdz(ArduinoOTA.hostname == "panelco" && ArduinoOTA.haslo == SECRET_OTA_HASLO && !ArduinoOTA.mdns,
          "nazwa panelco, haslo OTA takie jak centrali, mDNS wylaczony");

  // Panel przyciemniony na baterii (1 min bez dotyku) - wgrywanie ma przywrocic jasnosc.
  biegnij(62000);
  sprawdz(senPrzyciemnione(), "na baterii po minucie: przyciemniony");

  // Blad w polowie (zle haslo z komputera): pasek znika, panel pracuje dalej.
  size_t od = g_atrapa.serial.size();
  const int statusowPrzed = stanC(0).nStatus;
  ArduinoOTA.naStart();
  sprawdz(senJasno() && logMa("tag=SEN zdarzenie=jasnosc powod=ota_vscode", "", "", od), "start wgrywania: pelna jasnosc, log powod=ota_vscode");
  atrapa_uplyw_czasu(50);   // jak na plytce: miedzy kawalkami plynie czas, LVGL ma co odswiezyc
  ArduinoOTA.naPostep(600000, 1200000);
  sprawdz(ekranMa("AKTUALIZACJA PANELU") && ekranMa("Wgrywanie z komputera") && ekranMa("50%"), "w trakcie: ekran AKTUALIZACJA PANELU, \"Wgrywanie z komputera\", 50%");
  zrzutEkranu("1_wgrywanie_50");
  ArduinoOTA.naBlad(OTA_AUTH_ERROR);
  sprawdz(!lvgl_dashboard_poc_ota_widoczna() && logMa("tag=OTA-VSCODE lvl=ERR zdarzenie=blad kod=0 opis=zle_haslo", "", "", od),
          "blad (zle haslo): pulpit z powrotem, log opis=zle_haslo");
  biegnij(5000);
  sprawdz(g_atrapa.usnal == 0 && g_atrapa.restarty == 0 && stanC(0).nStatus > statusowPrzed, "po bledzie panel pracuje dalej: pyta centrale, bez restartu");

  // Udane wgranie 1,2 MB: start, postep co 10 %, koniec, restart z biblioteki.
  od = g_atrapa.serial.size();
  ArduinoOTA.symulujWgranie(1200000);
  sprawdz(logMa("tag=OTA-VSCODE zdarzenie=start typ=firmware", "", "", od) &&
          logMa("tag=OTA-VSCODE zdarzenie=postep procent=50", "", "", od) &&
          logMa("tag=OTA-VSCODE zdarzenie=koniec", "", "", od),
          "udane wgranie: log start, postep procent=50, koniec");
  sprawdz(g_atrapa.restarty == 1 && g_atrapa.wdtZadzialal == 0, "po wgraniu restart z biblioteki, watchdog nie zadzialal (karmiony w onProgress)");
}

void scenariuszSenPoWybudzeniuLadowarka() {
  // Wlozona ladowarka (ext1): to samo, tylko zrodlo=usb i bez przyciemniania.
  g_atrapa.gpio[35] = LOW;
  g_atrapa.adcMv[34] = 1950;
  g_atrapa.wybudzenie = 3;   // ESP_SLEEP_WAKEUP_EXT1
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  sprawdz(logMa("tag=ZASILANIE zdarzenie=wybudzenie zrodlo=usb"), "log: wybudzenie zrodlo=usb");
  sprawdz(!tftMa("WYSWIETLACZ CO") && !tftMa("Laczenie z WiFi") && logMa("tag=SEN zdarzenie=pulpit_po_wybudzeniu"), "po wlozeniu ladowarki: pulpit od razu, bez ekranu startowego");
  biegnij(90000);
  sprawdz(senJasno() && !logMa("tag=SEN zdarzenie=przyciemnienie"), "na ladowarce po 90 s nadal jasno");
}

// Ekran WYSWIETLACZ, wiersz "Na baterii": dwa przyciski, kazde dotkniecie to
// nastepna wartosc, zapis indeksu w NVS, czasy od razu w uzyciu.
static lv_obj_t* senPrzyciskZPrefiksem(const char* prefiks) {
  // Etykieta na przycisku zaczyna sie od "Przyciemnij po:" / "Uśpij po:".
  std::function<lv_obj_t*(lv_obj_t*)> szukaj = [&](lv_obj_t* o) -> lv_obj_t* {
    if (lv_obj_check_type(o, &lv_label_class)) {
      const char* t = lv_label_get_text(o);
      if (t != nullptr && strncmp(t, prefiks, strlen(prefiks)) == 0) return o;
    }
    for (uint32_t i = 0; i < lv_obj_get_child_cnt(o); i++) if (lv_obj_t* z = szukaj(lv_obj_get_child(o, i))) return z;
    return nullptr;
  };
  return szukaj(lv_scr_act());
}
static std::string senNapisPrzycisku(const char* prefiks) {
  lv_obj_t* l = senPrzyciskZPrefiksem(prefiks);
  return l != nullptr ? lv_label_get_text(l) : "";
}
static bool senKliknijPrzycisk(const char* prefiks) {
  lv_obj_t* l = senPrzyciskZPrefiksem(prefiks);
  if (l == nullptr) return false;
  LiczFirmware licz;
  lv_event_send(lv_obj_get_parent(l), LV_EVENT_CLICKED, nullptr);
  return true;
}

void scenariuszSenUstawienia() {
  senOgniwoNaBaterii();
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  lv_obj_t* drugi = drugiPulpit();
  sprawdz(drugi != nullptr, "drugi pulpit istnieje");
  if (drugi == nullptr) return;
  { LiczFirmware licz; lv_scr_load(drugi); }
  biegnij(300);
  sprawdz(kliknij("WYŚWIETLACZ"), "dotkniecie kafelka WYŚWIETLACZ");
  biegnij(300);
  lv_obj_t* ekran = lv_scr_act();
  sprawdz(ekranMa("Na baterii") && ekranMa("Jasność w dzień") && ekranMa("Automatyczny harmonogram"), "ekran WYSWIETLACZ: dotychczasowe wiersze + nowy wiersz \"Na baterii\"");
  info("przyciski: \"%s\" / \"%s\"", senNapisPrzycisku("Przyciemnij po").c_str(), senNapisPrzycisku("Uśpij po").c_str());
  sprawdz(senNapisPrzycisku("Przyciemnij po") == "Przyciemnij po: 1 min" && senNapisPrzycisku("Uśpij po") == "Uśpij po: 5 min",
          "bez ustawien w NVS: \"Przyciemnij po: 1 min\" i \"Uśpij po: 5 min\" (= v1.5.0)");
  {
    // Caly uklad miesci sie na ekranie 320 px: ostatni wiersz konczy sie nad dolna krawedzia, a krzyzyk X nie nachodzi.
    lv_obj_update_layout(ekran);
    lv_obj_t* l = senPrzyciskZPrefiksem("Uśpij po");
    lv_obj_t* btn = lv_obj_get_parent(l);
    lv_area_t a; lv_obj_get_coords(btn, &a);
    info("przycisk \"Uśpij po\": x=%d..%d y=%d..%d", (int)a.x1, (int)a.x2, (int)a.y1, (int)a.y2);
    sprawdz(a.y2 <= 319 - 10 && a.x2 <= 479 - 10, "wiersz \"Na baterii\" miesci sie na ekranie (dol i prawa krawedz z marginesem)");
    lv_obj_t* h = znajdzEtykiete(ekran, "Automatyczny harmonogram");
    lv_area_t ha; lv_obj_get_coords(lv_obj_get_parent(h), &ha);
    sprawdz(ha.y2 < a.y1, "wiersz harmonogramu konczy sie nad wierszem \"Na baterii\" (nie nachodza)");
  }
  sprawdz(ekranMa("100%"), "domyslna jasnosc w dzien = 100%");
  sprawdz(wierszSuwakaWGranicach("Jasność w dzień", false) && wierszSuwakaWGranicach("Jasność w nocy", false),
          "suwaki jasnosci: galka przy 100% nie wystaje za pasek ani za wiersz, takze w pionie (v1.5.9/v1.5.10)");
  zrzutEkranu("1_wyswietlacz_domyslnie");

  // --- przyciemnienie: 1 min -> 2 min ---
  size_t od = g_atrapa.serial.size();
  sprawdz(senKliknijPrzycisk("Przyciemnij po"), "dotkniecie przycisku \"Przyciemnij po\"");
  biegnij(200);
  sprawdz(senNapisPrzycisku("Przyciemnij po") == "Przyciemnij po: 2 min", "-> \"Przyciemnij po: 2 min\"");
  sprawdz(g_atrapa.nvs["wyswietlacz"]["senPrzyIdx"] == 2, "NVS wyswietlacz/senPrzyIdx=2");
  sprawdz(logMa("tag=SEN zdarzenie=ustawienie przyciemnij_ms=120000 uspij_ms=300000", "", "", od), "log: tag=SEN zdarzenie=ustawienie przyciemnij_ms=120000 uspij_ms=300000");
  // --- sen: 5 -> 10 -> 30 min -> 1 godz. -> nigdy -> 2 min (zawija) ---
  const char* kolejne[] = { "Uśpij po: 10 min", "Uśpij po: 30 min", "Uśpij po: 1 godz.", "Uśpij po: nigdy", "Uśpij po: 2 min", "Uśpij po: 5 min" };
  bool ok = true;
  for (const char* oczekiwany : kolejne) {
    senKliknijPrzycisk("Uśpij po");
    biegnij(100);
    if (senNapisPrzycisku("Uśpij po") != oczekiwany) { info("po dotknieciu: \"%s\", oczekiwano \"%s\"", senNapisPrzycisku("Uśpij po").c_str(), oczekiwany); ok = false; }
  }
  sprawdz(ok, "\"Uśpij po\": 10 min -> 30 min -> 1 godz. -> nigdy -> 2 min -> 5 min (lista zawija sie)");
  sprawdz(g_atrapa.nvs["wyswietlacz"]["senSpijIdx"] == 1, "NVS wyswietlacz/senSpijIdx=1 po pelnym okrazeniu");
  zrzutEkranu("2_wyswietlacz_po_zmianie");
  kliknij(LV_SYMBOL_CLOSE);
  biegnij(300);

  // --- czasy dzialaja od razu: 2 min do przyciemnienia ---
  lv_disp_trig_activity(NULL);
  const unsigned long dotyk = millis();
  biegnij(65000);
  sprawdz(senJasno(), "65 s po ostatnim dotyku: nadal jasno (ustawione 2 min, nie 1 min)");
  biegnij(60000);
  sprawdz(senPrzyciemnione(), "125 s po ostatnim dotyku: 5 %");
  sprawdz(logMa("tag=SEN zdarzenie=przyciemnienie powod=bez_dotyku", "", "", od), "log: przyciemnienie");
  while (millis() - dotyk < 330000 && g_atrapa.usnal == 0) biegnij(1000);
  sprawdz(g_atrapa.usnal == 1, "5 min po ostatnim dotyku: sen (ustawienie snu wrocilo do 5 min)");
}

void scenariuszSenUstawieniaNigdy() {
  // NVS z poprzedniego uzycia: przyciemnianie "nigdy" (5), sen po 2 min (0).
  g_atrapa.nvs["wyswietlacz"]["senPrzyIdx"] = 5;
  g_atrapa.nvs["wyswietlacz"]["senSpijIdx"] = 0;
  senOgniwoNaBaterii();
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  lv_obj_t* drugi = drugiPulpit();
  if (drugi != nullptr) {
    { LiczFirmware licz; lv_scr_load(drugi); }
    biegnij(300);
    kliknij("WYŚWIETLACZ");
    biegnij(300);
    sprawdz(senNapisPrzycisku("Przyciemnij po") == "Przyciemnij po: nigdy" && senNapisPrzycisku("Uśpij po") == "Uśpij po: 2 min",
            "po restarcie przyciski pokazuja zapisane: \"Przyciemnij po: nigdy\", \"Uśpij po: 2 min\"");
    zrzutEkranu("1_wyswietlacz_z_nvs");
    kliknij(LV_SYMBOL_CLOSE);
    biegnij(300);
  }
  lv_disp_trig_activity(NULL);
  const unsigned long dotyk = millis();
  biegnij(100000);
  sprawdz(senJasno() && !logMa("tag=SEN zdarzenie=przyciemnienie"), "100 s bez dotyku: jasno (przyciemnianie \"nigdy\")");
  while (millis() - dotyk < 150000 && g_atrapa.usnal == 0) biegnij(1000);
  info("sen %ld s po ostatnim dotyku", g_atrapa.usnal ? (long)((g_atrapa.usnalMs - dotyk) / 1000UL) : -1L);
  sprawdz(g_atrapa.usnal == 1 && g_atrapa.usnalMs - dotyk >= 119000 && g_atrapa.usnalMs - dotyk <= 123000, "sen 2 min po ostatnim dotyku, bez wczesniejszego przyciemnienia");
}

// [v1.5.20 TEST-DZWIEKU] Przycisk "Test dźwięku" na ekranie WYSWIETLACZ:
// przemiatanie 9 czestotliwosci po 1,5 s z napisem na przycisku, stop
// dotknieciem, ekran nie zamyka sie w trakcie, w alarmie odmowa, alarm przerywa.
void scenariuszTestDzwieku() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  lv_obj_t* drugi = drugiPulpit();
  sprawdz(drugi != nullptr, "drugi pulpit istnieje");
  if (drugi == nullptr) return;
  { LiczFirmware licz; lv_scr_load(drugi); }
  biegnij(300);
  sprawdz(kliknij("WYŚWIETLACZ"), "dotkniecie kafelka WYŚWIETLACZ");
  biegnij(300);
  lv_obj_t* ekran = lv_scr_act();
  sprawdz(ekranMa("Test dźwięku") && ekranMa("Automatyczny harmonogram"), "ekran WYSWIETLACZ: przycisk \"Test dźwięku\" w wierszu harmonogramu");
  {
    lv_obj_update_layout(ekran);
    lv_obj_t* t = znajdzEtykiete(ekran, "Test dźwięku");
    lv_obj_t* h = znajdzEtykiete(ekran, "Automatyczny harmonogram");
    lv_obj_t* w = znajdzEtykiete(ekran, "WŁ.");
    lv_area_t ta, ha, wa; lv_obj_get_coords(lv_obj_get_parent(t), &ta); lv_obj_get_coords(h, &ha); lv_obj_get_coords(lv_obj_get_parent(w), &wa);
    info("etykieta harmonogramu x=%d..%d, przycisk testu x=%d..%d, WL./WYL. x=%d..%d", (int)ha.x1, (int)ha.x2, (int)ta.x1, (int)ta.x2, (int)wa.x1, (int)wa.x2);
    sprawdz(ha.x2 + 6 <= ta.x1 && ta.x2 + 6 <= wa.x1, "przycisk testu nie nachodzi na etykiete ani na WL./WYL. (>= 6 px odstepu)");
  }
  zrzutEkranu("1_wyswietlacz_test_dzwieku");
  sprawdz(g_atrapa.tonHz == 0, "przed testem cisza");

  // --- pelne przemiatanie ---
  size_t od = g_atrapa.serial.size();
  sprawdz(senKliknijPrzycisk("Test dźwięku"), "dotkniecie \"Test dźwięku\"");
  biegnij(50);
  sprawdz(g_atrapa.tonHz == 1000 && senNapisPrzycisku("1000 Hz") == "1000 Hz", "od razu 1000 Hz, napis na przycisku \"1000 Hz\"");
  const unsigned oczekiwane[] = { 1000, 1500, 2000, 2300, 2500, 2700, 3000, 3500, 4000 };
  bool kolejnosc = true;
  for (int i = 0; i < 9; i++) {
    if (i > 0) biegnij(1500);
    char napis[16]; snprintf(napis, sizeof(napis), "%u Hz", oczekiwane[i]);
    if (g_atrapa.tonHz != oczekiwane[i] || senNapisPrzycisku(napis) != napis) { kolejnosc = false; info("krok %d: ton %u, oczekiwane %u", i + 1, (unsigned)g_atrapa.tonHz, oczekiwane[i]); }
  }
  sprawdz(kolejnosc, "9 krokow co 1,5 s: 1000/1500/2000/2300/2500/2700/3000/3500/4000 Hz, napis zgodny z tonem");
  zrzutEkranu("2_test_dzwieku_4000hz");
  sprawdz(lv_scr_act() == ekran, "ekran WYSWIETLACZ nie zamknal sie z bezczynnosci w trakcie testu (13,5 s)");
  biegnij(1600);
  sprawdz(g_atrapa.tonHz == 0 && senNapisPrzycisku("Test dźwięku") == "Test dźwięku", "po ostatnim kroku cisza i napis \"Test dźwięku\"");
  sprawdz(ileLinii("tag=BRZECZYK zdarzenie=test_dzwieku krok=", "", "", od) == 9 && logMa("tag=BRZECZYK zdarzenie=test_dzwieku_koniec powod=koniec", "", "", od),
          "log: 9 linii test_dzwieku krok=i/9 hz=... i test_dzwieku_koniec powod=koniec");

  // --- stop dotknieciem ---
  sprawdz(senKliknijPrzycisk("Test dźwięku"), "drugi start");
  biegnij(1600);
  sprawdz(g_atrapa.tonHz == 1500, "drugi krok 1500 Hz");
  sprawdz(senKliknijPrzycisk("1500 Hz"), "dotkniecie w trakcie");
  biegnij(50);
  sprawdz(g_atrapa.tonHz == 0 && senNapisPrzycisku("Test dźwięku") == "Test dźwięku", "dotkniecie w trakcie = stop: cisza, napis wraca");

  // --- alarm w trakcie przerywa; w alarmie odmowa ---
  sprawdz(senKliknijPrzycisk("Test dźwięku"), "trzeci start");
  biegnij(500);
  od = g_atrapa.serial.size();
  ustaw(0, [](Centrala& c) { c.alarmOgrzewanie = true; c.tOgrz = 135.0; });
  biegnij(3000);
  sprawdz(brzeczykGraPrzegrzanie() && logMa("tag=BRZECZYK zdarzenie=test_dzwieku_koniec powod=alarm", "", "", od), "alarm w trakcie testu: test przerwany (powod=alarm), gra wzorzec alarmu");
  sprawdz(ekranMa("PRZEGRZANIE"), "ekran alarmu");
  kliknij("ZAMKNIJ"); biegnij(300);
  // po ZAMKNIJ panel wraca na pulpit; przycisk testu jest na ekranie WYSWIETLACZ - wolamy callback wprost
  od = g_atrapa.serial.size();
  testDzwiekuPrzycisk();
  biegnij(50);
  sprawdz(logMa("tag=BRZECZYK zdarzenie=test_dzwieku_odmowa powod=alarm", "", "", od) && brzeczykGraPrzegrzanie(), "w czasie alarmu: odmowa, alarm gra dalej");
}

void scenariuszSenUstawieniaNigdySen() {
  // Nieznany indeks z NVS (np. z przyszlej wersji) -> domyslne; sen "nigdy" -> panel nie usypia, ale przyciemnia.
  g_atrapa.nvs["wyswietlacz"]["senPrzyIdx"] = 77;
  g_atrapa.nvs["wyswietlacz"]["senSpijIdx"] = 5;
  senOgniwoNaBaterii();
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  biegnij(2000);
  lv_disp_trig_activity(NULL);
  biegnij(65000);
  sprawdz(senPrzyciemnione(), "nieznany indeks przyciemnienia (77) -> domyslna minuta: po 65 s 5 %");
  biegnij(15UL * 60UL * 1000UL);
  sprawdz(g_atrapa.usnal == 0 && senPrzyciemnione(), "sen \"nigdy\": 16 min bez dotyku na baterii - przyciemniony, ale nie spi");
  // Rozladowana bateria usypia mimo "nigdy".
  g_atrapa.adcMv[34] = 1625;   // 3,25 V
  biegnij(40000);
  sprawdz(g_atrapa.usnal == 1 && logMa("tag=SEN zdarzenie=usypianie powod=bateria_rozladowana"), "3,25 V: sen mimo ustawienia \"nigdy\" (ochrona ogniwa)");
}

// --- polskie litery (v1.4.5) ------------------------------------------------
// Czcionki lv_font_pl_14/20/28 (src/czcionki/) zastapily wbudowane Montserrat
// o tych samych rozmiarach i maja 18 polskich liter wiecej. Test pilnuje:
//  1) kazdy znak kazdej etykiety na KAZDYM ekranie (takze ukrytej) ma glif w
//     czcionce, ktora ja rysuje - inaczej LVGL rysowalby pusty prostokat;
//  2) to samo dla napisow skladanych w trakcie pracy (naglowek pulpitu, pasek
//     bledu polecenia, nakladka OTA, napisy ekranu Wykresy);
//  3) na ekranie sa prawdziwe polskie slowa, a nie ich "odogonkowione" wersje.
namespace {
// Jeden punkt kodowy UTF-8 z `t` od pozycji `i` (0 = koniec/smieci); przesuwa i.
uint32_t nastepnyZnakUtf8(const std::string& t, size_t& i) {
  if (i >= t.size()) return 0;
  const unsigned char b = (unsigned char)t[i];
  int dl = b < 0x80 ? 1 : (b >> 5) == 6 ? 2 : (b >> 4) == 14 ? 3 : (b >> 3) == 30 ? 4 : 1;
  if (i + dl > t.size()) dl = 1;
  uint32_t cp = dl == 1 ? b : dl == 2 ? (b & 0x1F) : dl == 3 ? (b & 0x0F) : (b & 0x07);
  for (int k = 1; k < dl; k++) cp = (cp << 6) | ((unsigned char)t[i + k] & 0x3F);
  i += dl;
  return cp;
}
// Pierwszy znak `t` bez glifu w czcionce `f` (0 = wszystkie sa). Pyta czcionke
// wprost (bez czcionki zastepczej LVGL), bo o to chodzi: czy TA czcionka ma glif.
uint32_t znakBezGlifu(const std::string& t, const lv_font_t* f) {
  size_t i = 0;
  while (i < t.size()) {
    const uint32_t cp = nastepnyZnakUtf8(t, i);
    if (cp == '\n' || cp == '\r' || cp == 0) continue;
    lv_font_glyph_dsc_t g;
    if (!f->get_glyph_dsc(f, &g, cp, 0)) return cp;
  }
  return 0;
}
struct BrakGlifu { std::string tekst; uint32_t znak; const lv_font_t* czcionka; };
void zbierzBrakiGlifow(lv_obj_t* o, std::vector<BrakGlifu>& braki, int& etykiet) {
  if (o == nullptr) return;
  if (lv_obj_check_type(o, &lv_label_class)) {
    const char* t = lv_label_get_text(o);
    if (t != nullptr && t[0] != '\0') {
      etykiet++;
      const lv_font_t* f = lv_obj_get_style_text_font(o, LV_PART_MAIN);
      const uint32_t cp = znakBezGlifu(t, f);
      if (cp != 0) braki.push_back({t, cp, f});
    }
  }
  const uint32_t n = lv_obj_get_child_cnt(o);
  for (uint32_t i = 0; i < n; i++) zbierzBrakiGlifow(lv_obj_get_child(o, (int32_t)i), braki, etykiet);
}
const char* nazwaCzcionki(const lv_font_t* f) {
  return f == &lv_font_pl_14 ? "lv_font_pl_14" : f == &lv_font_pl_20 ? "lv_font_pl_20" : f == &lv_font_pl_28 ? "lv_font_pl_28" : "inna";
}
}  // namespace

// --- kafelki: kazdy napis miesci sie w kafelku (v1.5.2) ----------------------
// Zdjecie z 22.11: ZEWN pokazywal "za 105n" - "za 105m" (deszcz za 105 min)
// czcionka 28 nie miescil sie w kafelku 114 px. Od v1.5.2 ustawNapisDopasuj()
// dobiera czcionke 28/20/14 do szerokosci, a napisy o deszczu to pelne
// slowa. Tu: najgorsze wartosci kazdego kafelka i sprawdzenie, ze kazda
// etykieta wartosci konczy sie wewnatrz swojego kafelka.
namespace {
struct KafelekPomiar { std::string tekst; const lv_font_t* czcionka; int x1, x2, y1, y2, kartaX2, kartaY2; bool miesci; };
bool kafelekPomiar(const char* prefiks, KafelekPomiar& w) {
  lv_obj_t* l = znajdzEtykiete(lv_scr_act(), prefiks);
  if (l == nullptr) return false;
  lv_obj_update_layout(lv_scr_act());
  lv_area_t a, k;
  lv_obj_get_coords(l, &a);
  // [v1.5.14] napis na pasku pogody kafelka ZEWN: rodzic to pasek (18 px),
  // a kafelek to rodzic paska - mierzymy wzgledem kafelka, jak inne napisy.
  lv_obj_t* karta = lv_obj_get_parent(l);
  if (lv_obj_get_height(karta) < 40 && lv_obj_get_parent(karta) != lv_scr_act()) karta = lv_obj_get_parent(karta);
  lv_obj_get_coords(karta, &k);
  w.tekst = lv_label_get_text(l);
  w.czcionka = lv_obj_get_style_text_font(l, LV_PART_MAIN);
  w.x1 = a.x1; w.x2 = a.x2; w.y1 = a.y1; w.y2 = a.y2; w.kartaX2 = k.x2; w.kartaY2 = k.y2;
  // Prawy margines >= 4 px (jak lewy 8 px minus ramka), dol nad krawedzia karty.
  w.miesci = (a.x2 <= k.x2 - 4) && (a.y2 <= k.y2 - 2) && (a.x1 >= k.x1 + 4);
  return true;
}
bool kafelekSprawdz(const char* prefiks, const char* dokladnie, const lv_font_t* oczekiwana, const char* opis) {
  KafelekPomiar w;
  if (!kafelekPomiar(prefiks, w)) { info("brak etykiety \"%s\"", prefiks); sprawdz(false, opis); return false; }
  info("\"%s\" %s x=%d..%d (karta do %d) y=%d..%d (karta do %d)", w.tekst.c_str(), nazwaCzcionki(w.czcionka), w.x1, w.x2, w.kartaX2, w.y1, w.y2, w.kartaY2);
  const bool ok = w.miesci && (dokladnie == nullptr || w.tekst == dokladnie) && (oczekiwana == nullptr || w.czcionka == oczekiwana);
  sprawdz(ok, opis);
  return ok;
}
// [v1.5.17] Napis o pogodzie kafelka ZEWN (uklad E): dokladnie taki tekst
// (linie rozdzielone '\n'), czcionka 14, kazda linia (z odstepem liter
// etykiety) nie szersza niz miejsce obok ikony 40 px: ikona (TOP_RIGHT -4)
// zaczyna sie 69 px od lewej krawedzi karty, napis 7 px (ramka 1 + 6) ->
// 62 px. Dodatkowo lewa krawedz i gora jak tytul.
bool zewnNapisSprawdz(const char* dokladnie, const char* opis) {
  lv_obj_t* l = znajdzEtykiete(lv_scr_act(), dokladnie);
  if (l == nullptr) { info("brak napisu \"%s\"", dokladnie); sprawdz(false, opis); return false; }
  lv_obj_update_layout(lv_scr_act());
  lv_area_t a, k;
  lv_obj_get_coords(l, &a);
  lv_obj_get_coords(lv_obj_get_parent(l), &k);
  const std::string tekst = lv_label_get_text(l);
  const lv_font_t* f = lv_obj_get_style_text_font(l, LV_PART_MAIN);
  const lv_coord_t odstep = lv_obj_get_style_text_letter_space(l, LV_PART_MAIN);
  int najszersza = 0;
  size_t od = 0;
  while (od <= tekst.size()) {
    size_t koniec = tekst.find('\n', od);
    if (koniec == std::string::npos) koniec = tekst.size();
    const std::string linia = tekst.substr(od, koniec - od);
    najszersza = std::max(najszersza, (int)lv_txt_get_width(linia.c_str(), (uint32_t)linia.size(), f, odstep, LV_TEXT_FLAG_NONE));
    od = koniec + 1;
  }
  const int ikonaX = k.x1 + 69;
  info("\"%s\" %s odstep=%d najszersza linia %d px, x=%d..%d (ikona od %d) y=%d..%d", tekst.c_str(), nazwaCzcionki(f), (int)odstep, najszersza, a.x1, a.x1 + najszersza - 1, ikonaX, a.y1, a.y2);
  const bool ok = tekst == dokladnie && f == &lv_font_pl_14 && a.x1 + najszersza <= ikonaX && a.x1 == k.x1 + 7 && a.y1 <= k.y1 + 6 && odstep >= -1;
  sprawdz(ok, opis);
  return ok;
}
}  // namespace

// [v1.5.18] Przeglad 13 ikon pogody kafelka ZEWN (ikony_pogoda.h) - po jednym
// zrzucie na ikone, zeby bylo widac na PC, co dokladnie rysuje LCD. Sprawdzenia
// minimalne (ekran zyje, napis zgodny), sens scenariusza to zrzuty.
void scenariuszIkonyPogody() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustaw(0, [](Centrala& c) { c.pogodaPola = true; c.tZewn = 3.4; c.pogodaDzien = 1; c.wiatrPorywy = 20.0; c.deszczStan = 0; c.deszczMinuty = -1; c.pogodaKod = 0; c.pogodaKodOpad = -1; });
  setup();
  biegnij(4000);
  struct Krok { const char* nazwa; int kod; int kodOpad; int dzien; int stan; int minuty; double wiatr; const char* napis; };
  const Krok kroki[] = {
    {"01_slonce",    0,  -1, 1, 0, -1, 20.0, nullptr},
    {"02_noc",       0,  -1, 0, 0, -1, 20.0, nullptr},
    {"03_czesciowo", 2,  -1, 1, 0, -1, 20.0, nullptr},
    {"04_pochmurno", 3,  -1, 1, 0, -1, 20.0, nullptr},
    {"05_mgla",      45, -1, 1, 0, -1, 20.0, "mgła"},
    {"06_mzawka",    3,  53, 1, 1, 45, 20.0, "mżawka\nza 45 min"},
    {"07_deszcz",    3,  63, 1, 1, 45, 20.0, "deszcz\nza 45 min"},
    {"08_ulewa",     63, 63, 1, 2, 30, 20.0, "pada\n30 min"},
    {"09_snieg",     3,  71, 1, 1, 45, 20.0, "śnieg\nza 45 min"},
    {"10_sypie",     71, 71, 1, 2, 30, 20.0, "sypie\n30 min"},
    {"11_burza",     3,  95, 1, 1, 45, 20.0, "burza\nza 45 min"},
    {"12_grad",      3,  96, 1, 1, 45, 20.0, "grad\nza 45 min"},
    {"13_wiatr",     3,  -1, 1, 0, -1, 62.0, "silny\nwiatr"},
  };
  static const Krok* g_k = nullptr;   // ustaw() bierze wskaznik na funkcje, nie domkniecie
  for (const Krok& k : kroki) {
    g_k = &k;
    ustaw(0, [](Centrala& c) { c.pogodaKod = g_k->kod; c.pogodaKodOpad = g_k->kodOpad; c.pogodaDzien = g_k->dzien; c.deszczStan = g_k->stan; c.deszczMinuty = g_k->minuty; c.wiatrPorywy = g_k->wiatr; });
    biegnij(3000);
    zrzutEkranu(k.nazwa);
    if (k.napis) zewnNapisSprawdz(k.napis, (std::string("ikona ") + k.nazwa + ": napis").c_str());
    else sprawdz(ekranMa("ZEWN"), (std::string("ikona ") + k.nazwa + ": bez napisu, tytul ZEWN").c_str());
  }
  sprawdz(ekranMa("3.4°C"), "temperatura 3.4°C przez caly przeglad");
}

void scenariuszKafelkiSzerokosc() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  // Najszersze realne wartosci: ujemne z czescia dziesietna, trzycyfrowe, 100 %, 1013 hPa.
  ustaw(0, [](Centrala& c) {
    c.tZewn = -25.5; c.tPokoj = -10.5; c.wilgotnosc = 100; c.cisnienie = 1013.2;
    c.tBojler = 100; c.tPanel = 100; c.tOgrz = 100; c.tOgrzSr = 100; c.klapa = 180; c.syberka = 90; c.dym = 9999;   // [v1.5.6] stopnie: 180 i 90 = 100 %
  });
  setup();
  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  zrzutEkranu("1_najszersze_wartosci");
  kafelekSprawdz("-25.5°C", "-25.5°C", nullptr, "ZEWN -25.5°C miesci sie w kafelku");
  kafelekSprawdz("-10.5°C", "-10.5°C", nullptr, "POKÓJ -10.5°C miesci sie");
  kafelekSprawdz("100 %", "100 %", &lv_font_pl_28, "WILGOTNOŚĆ 100 % - czcionka 28");
  kafelekSprawdz("1013 hPa", "1013 hPa", &lv_font_pl_20, "CIŚNIENIE 1013 hPa - czcionka 20 (jak dotad), miesci sie");
  kafelekSprawdz("100°C", "100°C", &lv_font_pl_28, "BOJLER 100°C - czcionka 28");
  // Dolna krawedz tekstu w jednej linii: CISNIENIE (20) dosuniete do dolu wiersza wartosci, jak sasiedzi (28).
  {
    KafelekPomiar w28, w20;
    if (kafelekPomiar("100 %", w28) && kafelekPomiar("1013 hPa", w20)) {
      info("dol napisu: WILGOTNOŚĆ y2=%d, CIŚNIENIE y2=%d", w28.y2, w20.y2);
      sprawdz(w20.y2 == w28.y2, "mniejsza czcionka dosunieta do dolu wiersza - ten sam dol co w sasiednim kafelku");
    }
  }

  // [v1.5.17] Uklad "E" z projektanta: napis o pogodzie (bialy, czcionka 14,
  // 1-2 linie) W MIEJSCU tytulu "ZEWN", temperatura czcionka 28 w zwyklym
  // wierszu jak sasiedzi, bez niebieskiego paska. Obok ikony 40 px (x>=70
  // w kafelku) na napis zostaje 63 px - kazda linia musi sie tam zmiescic.
  // Tu centrala bez pol pogody (3.58.15) - sam deszcz_stan: "opad / za 2 h", "pada".
  ustaw(0, [](Centrala& c) { c.pogodaPola = false; c.deszczStan = 1; c.deszczMinuty = 105; });
  biegnij(3000);
  zrzutEkranu("2_deszcz_za_105_min");
  sprawdz(!ekranMa("za 105m") && !ekranMa("za 105n"), "nie ma juz skrotu \"za 105m\"");
  kafelekSprawdz("-25.5°C", "-25.5°C", &lv_font_pl_28, "ZEWN przy deszczu: temperatura -25.5°C nadal na kafelku, czcionka 28");
  zewnNapisSprawdz("opad\nza 2 h", "ZEWN 105 min (centrala bez pol pogody) -> \"opad\" / \"za 2 h\" w miejscu tytulu");
  sprawdz(!ekranMa("ZEWN"), "tytul \"ZEWN\" schowany, gdy jest napis o pogodzie");
  {
    KafelekPomiar wT, wD, wP;
    if (kafelekPomiar("-25.5°C", wT) && kafelekPomiar("opad\n", wD) && kafelekPomiar("-10.5°C", wP)) {
      info("ZEWN: napis y=%d..%d, temperatura y=%d..%d (POKÓJ y=%d..%d, karta do %d)", wD.y1, wD.y2, wT.y1, wT.y2, wP.y1, wP.y2, wT.kartaY2);
      sprawdz(wD.y2 < wT.y1, "napis o pogodzie (2 linie) konczy sie NAD temperatura");
      sprawdz(wT.y1 == wP.y1 && wT.y2 == wP.y2, "temperatura ZEWN na tej samej wysokosci co POKÓJ (zwykly wiersz wartosci)");
    }
  }
  ustaw(0, [](Centrala& c) { c.deszczStan = 1; c.deszczMinuty = 100; });
  biegnij(3000);
  zewnNapisSprawdz("opad\nza 1,5 h", "100 min -> \"za 1,5 h\"");
  ustaw(0, [](Centrala& c) { c.deszczStan = 1; c.deszczMinuty = 99; });
  biegnij(3000);
  zewnNapisSprawdz("opad\nza 99 min", "99 min -> \"za 99 min\" (69 px -> odstep liter -1) miesci sie obok ikony");
  ustaw(0, [](Centrala& c) { c.deszczStan = 1; c.deszczMinuty = 5; });
  biegnij(3000);
  zewnNapisSprawdz("opad\nza 5 min", "\"za 5 min\" miesci sie");
  // Pada, koniec za 30 min / za 2 h / nie wiadomo.
  ustaw(0, [](Centrala& c) { c.deszczStan = 2; c.deszczMinuty = 30; });
  biegnij(3000);
  zrzutEkranu("3_pada_jeszcze_30_min");
  zewnNapisSprawdz("pada\n30 min", "ZEWN pada, koniec za 30 min -> \"pada\" / \"30 min\"");
  sprawdz(!ekranMa("jeszcze 30 min") && !ekranMa("pada 30 min"), "nie ma jednoliniowego \"pada 30 min\" (90 px - nie miesci sie obok ikony)");
  kafelekSprawdz("-25.5°C", "-25.5°C", &lv_font_pl_28, "ZEWN gdy pada: temperatura nadal widoczna, czcionka 28");
  ustaw(0, [](Centrala& c) { c.deszczStan = 2; c.deszczMinuty = 120; });
  biegnij(3000);
  zewnNapisSprawdz("pada\n2 h", "ZEWN \"pada\" / \"2 h\"");
  ustaw(0, [](Centrala& c) { c.deszczStan = 2; c.deszczMinuty = -1; });
  biegnij(3000);
  zewnNapisSprawdz("pada", "ZEWN \"pada\" - jedna linia");
  // Po deszczu (centrala bez pol pogody) napis znika, tytul "ZEWN" wraca.
  ustaw(0, [](Centrala& c) { c.deszczStan = 0; c.deszczMinuty = -1; c.tZewn = 3.5; });
  biegnij(3000);
  {
    KafelekPomiar wZewn, wPokoj;
    kafelekSprawdz("3.5°C", "3.5°C", &lv_font_pl_28, "po deszczu ZEWN 3.5°C - czcionka 28");
    if (kafelekPomiar("3.5°C", wZewn) && kafelekPomiar("-10.5°C", wPokoj))
      sprawdz(wZewn.y1 == wPokoj.y1 && wZewn.y2 == wPokoj.y2, "wartosc ZEWN na tej samej wysokosci co POKÓJ");
    sprawdz(!ekranMa("pada") && ekranMa("ZEWN"), "po deszczu napis o deszczu zniknal, tytul \"ZEWN\" wrocil");
  }
  zrzutEkranu("4_po_deszczu");

  // [v1.5.14] Centrala 3.58.16/17 z polami pogody: napisy ze zjawiskiem.
  ustaw(0, [](Centrala& c) { c.pogodaPola = true; c.pogodaKod = 3; c.pogodaKodOpad = 71; c.pogodaDzien = 1; c.deszczStan = 1; c.deszczMinuty = 120; c.tZewn = -2.5; });
  biegnij(3000);
  zrzutEkranu("5_snieg_za_2_h");
  zewnNapisSprawdz("śnieg\nza 2 h", "ZEWN: kod opadu 71 (snieg) za 120 min -> \"śnieg\" / \"za 2 h\"");
  kafelekSprawdz("-2.5°C", "-2.5°C", &lv_font_pl_28, "ZEWN: temperatura -2.5°C czcionka 28");
  ustaw(0, [](Centrala& c) { c.pogodaKodOpad = 61; c.deszczMinuty = 100; });
  biegnij(3000);
  zewnNapisSprawdz("deszcz\nza 1,5 h", "ZEWN: \"deszcz\" / \"za 1,5 h\"");
  ustaw(0, [](Centrala& c) { c.pogodaKodOpad = 61; c.deszczMinuty = 45; });
  biegnij(3000);
  zrzutEkranu("5b_deszcz_za_45_min");
  zewnNapisSprawdz("deszcz\nza 45 min", "ZEWN: \"deszcz\" / \"za 45 min\" (to ze zrzutu z 23.11, ktore sie nie miescilo) - teraz w 2 liniach obok ikony");
  ustaw(0, [](Centrala& c) { c.pogodaKodOpad = 95; c.deszczMinuty = 100; });
  biegnij(3000);
  zewnNapisSprawdz("burza\nza 1,5 h", "ZEWN: \"burza\" / \"za 1,5 h\"");
  ustaw(0, [](Centrala& c) { c.pogodaKodOpad = 53; c.deszczMinuty = 99; });
  biegnij(3000);
  zewnNapisSprawdz("mżawka\nza 99 min", "ZEWN: \"mżawka\" / \"za 99 min\" - najszersze obie linie, mieszcza sie");
  ustaw(0, [](Centrala& c) { c.pogodaKod = 73; c.pogodaKodOpad = 73; c.deszczStan = 2; c.deszczMinuty = 60; });
  biegnij(3000);
  zrzutEkranu("6_sypie");
  zewnNapisSprawdz("sypie\n60 min", "ZEWN: pada snieg (73), koniec za 60 min -> \"sypie\" / \"60 min\"");
  ustaw(0, [](Centrala& c) { c.pogodaKod = 51; c.pogodaKodOpad = 51; c.deszczMinuty = -1; });
  biegnij(3000);
  zewnNapisSprawdz("mży", "ZEWN: mzawka teraz (51), koniec nieznany -> \"mży\"");
  // Bez opadu: stan nieba pokazuje sama ikona ("napis=rodzaj") - tytul "ZEWN" zostaje; mgla / wiatr to zjawiska - napis.
  ustaw(0, [](Centrala& c) { c.deszczStan = 0; c.deszczMinuty = -1; c.pogodaKodOpad = -1; c.pogodaKod = 0; c.pogodaDzien = 1; c.tZewn = 18.5; });
  biegnij(3000);
  zrzutEkranu("7_slonecznie");
  sprawdz(ekranMa("ZEWN") && !ekranMa("słonecznie"), "ZEWN bez opadu, kod 0 w dzien -> bez napisu (ikona slonca), tytul \"ZEWN\"");
  kafelekSprawdz("18.5°C", "18.5°C", &lv_font_pl_28, "ZEWN: temperatura 18.5°C czcionka 28");
  ustaw(0, [](Centrala& c) { c.pogodaDzien = 0; });
  biegnij(3000);
  sprawdz(ekranMa("ZEWN") && !ekranMa("pogodnie"), "ZEWN kod 0 w nocy -> bez napisu (ikona ksiezyca)");
  ustaw(0, [](Centrala& c) { c.pogodaKod = 3; c.pogodaDzien = 1; });
  biegnij(3000);
  sprawdz(ekranMa("ZEWN") && !ekranMa("pochmurno"), "ZEWN kod 3 -> bez napisu (ikona chmury)");
  ustaw(0, [](Centrala& c) { c.pogodaKod = 45; });
  biegnij(3000);
  zrzutEkranu("8_mgla");
  zewnNapisSprawdz("mgła", "ZEWN kod 45 -> \"mgła\"");
  ustaw(0, [](Centrala& c) { c.pogodaKod = 3; c.wiatrPorywy = 62.4; });
  biegnij(3000);
  zewnNapisSprawdz("silny\nwiatr", "ZEWN porywy 62 km/h -> \"silny\" / \"wiatr\" (wazniejsze niz chmury)");
  // Brak czujnika (-1.0): temperatura z prognozy jako "3.4°C" [v1.5.18: bylo "~3°C"], a bez niej "--".
  ustaw(0, [](Centrala& c) { c.wiatrPorywy = 40.0; c.tZewn = -1.0; c.pogodaTemp = 3.4; });
  biegnij(3000);
  zrzutEkranu("9_brak_czujnika_prognoza");
  sprawdz(ekranMa("ZEWN") && !ekranMa("pochmurno"), "ZEWN porywy 40 km/h -> znow bez napisu");
  kafelekSprawdz("3.4°C", "3.4°C", &lv_font_pl_28, "ZEWN: czujnik -1.0 (brak DS18B20) + pogoda_temp 3.4 -> \"3.4°C\" z prognozy (v1.5.18: bez tyldy, 1 miejsce), czcionka 28");
  sprawdz(!ekranMa("-1.0°C") && !ekranMa("--") && !ekranMa("~"), "nie ma \"-1.0°C\", \"--\" ani tyldy na ekranie");
  ustaw(0, [](Centrala& c) { c.pogodaTemp = -12.6; });
  biegnij(3000);
  kafelekSprawdz("-12.6°C", "-12.6°C", &lv_font_pl_28, "ZEWN: pogoda_temp -12.6 -> \"-12.6°C\" (najszersza realna wartosc) czcionka 28 miesci sie");
  ustaw(0, [](Centrala& c) { c.pogodaTemp = -0.3; });
  biegnij(3000);
  kafelekSprawdz("-0.3°C", "-0.3°C", &lv_font_pl_28, "ZEWN: pogoda_temp -0.3 -> \"-0.3°C\" (bez zaokraglania)");
  ustaw(0, [](Centrala& c) { c.pogodaTemp = -0.04; });
  biegnij(3000);
  kafelekSprawdz("0.0°C", "0.0°C", &lv_font_pl_28, "ZEWN: pogoda_temp -0.04 -> \"0.0°C\" (bez \"-0.0\")");
  ustaw(0, [](Centrala& c) { c.pogodaTemp = -99.0; });
  biegnij(3000);
  zrzutEkranu("9b_brak_czujnika_kreski");
  kafelekSprawdz("--", "--", &lv_font_pl_28, "ZEWN: pogoda_temp null (centrala bez internetu) -> \"--\" jak dotad");
  // Starsza centrala (bez pol pogody) i bez deszczu -> kafelek jak do v1.5.12.
  ustaw(0, [](Centrala& c) { c.pogodaPola = false; c.tZewn = 3.5; });
  biegnij(3000);
  sprawdz(ekranMa("ZEWN") && !ekranMa("silny\nwiatr"), "centrala bez pol pogody i bez deszczu: tytul \"ZEWN\", bez napisu o pogodzie");
  kafelekSprawdz("3.5°C", "3.5°C", &lv_font_pl_28, "ZEWN 3.5°C czcionka 28 w zwyklym wierszu");

  // DYM 9999 i SERWO "Klapa 100%" na tym samym pulpicie.
  {
    KafelekPomiar w;
    if (kafelekPomiar("9999", w)) { info("DYM \"%s\" %s x=%d..%d (karta do %d)", w.tekst.c_str(), nazwaCzcionki(w.czcionka), w.x1, w.x2, w.kartaX2); sprawdz(w.miesci, "DYM 9999 miesci sie"); }
    else sprawdz(false, "DYM 9999 na pulpicie");
    sprawdz(ekranMa("Klapa 100%\nSyberka 100%"), "SERWO: Klapa 100% / Syberka 100%");
  }
  // Log kalibracji dotyku z pamieci: panel sprzed v1.5.2 (bez klucza obrot) na ekranie obroconym o 180 stopni.
  sprawdz(logMa("tag=DOTYK zdarzenie=kalibracja_z_pamieci obrot_kalibracji=1 obrot_ekranu=3 odwrocony=1"),
          "log: kalibracja z pamieci z obrotu 1, ekran w obrocie 3 -> dotyk odwrocony");
}

void scenariuszPolskieLitery() {
  const lv_font_t* const CZCIONKI[3] = {&lv_font_pl_14, &lv_font_pl_20, &lv_font_pl_28};
  static const char* const POLSKIE = "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ";
  // 1) same czcionki: 18 polskich liter + znaki, ktorych panel uzywa poza ASCII.
  for (const lv_font_t* f : CZCIONKI) {
    const uint32_t brak = znakBezGlifu(std::string(POLSKIE) + "°•", f);
    char opis[96];
    snprintf(opis, sizeof(opis), "%s: 18 polskich liter oraz ° i • maja glify%s", nazwaCzcionki(f), brak ? " (BRAK U+%04X)" : "");
    if (brak) { char o2[96]; snprintf(o2, sizeof(o2), opis, (unsigned)brak); sprawdz(false, o2); } else sprawdz(true, opis);
  }
  sprawdz(LV_FONT_DEFAULT == &lv_font_pl_14, "czcionka domyslna LVGL (LV_FONT_DEFAULT) to lv_font_pl_14");

  // 2) firmware z centrala jak na stanowisku: wszystkie ekrany sa zbudowane przy starcie.
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustaw(0, centralaJakWLogu1112);
  setup();
  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  sprawdz(ekranMa("POKÓJ") && ekranMa("CIŚNIENIE") && ekranMa("WILGOTNOŚĆ"), "pulpit: kafelki POKÓJ, CIŚNIENIE, WILGOTNOŚĆ (z ogonkami)");
  sprawdz(znajdzEtykiete(lv_scr_act(), "ŚR ") != nullptr, "kafelek PIEC CO: srednia podpisana \"ŚR\"");
  zrzutEkranu("1_pulpit");

  std::vector<BrakGlifu> braki; int etykiet = 0;
  if (lv_disp_t* d = lv_disp_get_default())
    for (uint32_t i = 0; i < d->screen_cnt; i++) zbierzBrakiGlifow(d->screens[i], braki, etykiet);
  zbierzBrakiGlifow(lv_layer_top(), braki, etykiet);
  zbierzBrakiGlifow(lv_layer_sys(), braki, etykiet);
  for (const BrakGlifu& b : braki) info("BRAK GLIFU U+%04X w %s: \"%s\"", (unsigned)b.znak, nazwaCzcionki(b.czcionka), b.tekst.c_str());
  info("etykiet na wszystkich ekranach (takze ukrytych): %d", etykiet);
  sprawdz(etykiet > 150 && braki.empty(), "kazdy znak kazdej etykiety na kazdym ekranie ma glif w swojej czcionce");

  // Polskie slowa na ekranach zbudowanych przy starcie (ukryte tez sie licza):
  // napis szukany jako poczatek tekstu etykiety na dowolnym ekranie.
  auto gdziekolwiek = [](const char* poczatek) {
    if (lv_disp_t* d = lv_disp_get_default())
      for (uint32_t i = 0; i < d->screen_cnt; i++) {
        std::vector<std::string> w; zbierzNapisy(d->screens[i], w);
        for (const std::string& x : w) if (x.rfind(poczatek, 0) == 0) return true;
      }
    return false;
  };
  static const char* const SLOWA[] = {"WŁĄCZ", "WYŁĄCZ", "RĘCZNY", "PRÓG PRZEGRZANIA", "PRÓG: ", "WYŚWIETLACZ", "Jasność w dzień", "Jasność w nocy",
                                      "Próg odchylenia", "Mnożnik korekty", "Aż do godz.", "Czas WŁ. [s]", "Czas WYŁ. [s]", "Zał. pow. [C]", "Wył. pon. [C]",
                                      "Wspólny dla PIEC CO i PANEL"};
  for (const char* slowo : SLOWA) {
    char opis[96]; snprintf(opis, sizeof(opis), "na ktoryms ekranie jest \"%s\"", slowo);
    sprawdz(gdziekolwiek(slowo), opis);
  }
  static const char* const ZAKAZANE[] = {"CISNIENIE", "WILGOTNOSC", "POKOJ", "RECZNY", "WLACZ", "WYLACZ", "PROG", "Jasnosc", "POWROT", "WYSWIETLACZ",
                                         "Wewnetrzna", "POZAR", "powyzej", "Sprawdz ", "POKAZ WYKRES"};
  std::string znalezione;
  if (lv_disp_t* d = lv_disp_get_default())
    for (uint32_t i = 0; i < d->screen_cnt; i++) {
      std::vector<std::string> w; zbierzNapisy(d->screens[i], w);
      for (const std::string& x : w) for (const char* z : ZAKAZANE) if (x.find(z) != std::string::npos) znalezione += " \"" + x + "\"";
    }
  if (!znalezione.empty()) info("napisy bez polskich liter:%s", znalezione.c_str());
  sprawdz(znalezione.empty(), "na zadnym ekranie nie zostal napis \"odogonkowiony\" (CISNIENIE, RECZNY, WLACZ, PROG, ...)");

  // 3) napisy skladane w trakcie pracy - nie ma ich na ekranie przy starcie.
  {
    std::vector<std::string> dynamiczne;
    for (int p = 0; p <= (int)diag::PRZYCZYNA_LVGL; p++) {
      char z[48];
      diag::znacznikBrakuDanych(z, sizeof(z), (diag::Przyczyna)p, 14, 31); if (z[0]) dynamiczne.push_back(z);
      diag::znacznikBrakuDanych(z, sizeof(z), (diag::Przyczyna)p, 38, 7);  if (z[0]) dynamiczne.push_back(z);
    }
    dynamiczne.push_back("POLECENIE NIE DOSZŁO DO CENTRALI");
    dynamiczne.push_back("CENTRALA ODRZUCIŁA POLECENIE");
    dynamiczne.push_back("Łączenie z centralą...");
    dynamiczne.push_back("Pobieranie z centrali");
    dynamiczne.push_back("ŚR -12°C");
    dynamiczne.push_back("PRÓG: 4095");
    dynamiczne.push_back("PRÓG: 100 C");
    dynamiczne.push_back("   NIEPEŁNE");
    int zle = 0;
    for (const std::string& t : dynamiczne)
      for (const lv_font_t* f : CZCIONKI) {
        const uint32_t cp = znakBezGlifu(t, f);
        if (cp) { zle++; info("BRAK GLIFU U+%04X w %s: \"%s\"", (unsigned)cp, nazwaCzcionki(f), t.c_str()); }
      }
    char opis[128]; snprintf(opis, sizeof(opis), "%zu napisow skladanych w trakcie pracy (naglowek, pasek bledu, OTA, progi) - kazdy znak ma glif w 3 czcionkach", dynamiczne.size());
    sprawdz(zle == 0, opis);
  }

  // Pasek bledu polecenia i ekran POMPA - zeby zobaczyc je na zrzutach.
  lvgl_dashboard_poc_pokaz_blad_polecenia("POLECENIE NIE DOSZŁO DO CENTRALI");
  biegnij(300);
  sprawdz(ekranMa("POLECENIE NIE DOSZŁO DO CENTRALI"), "pasek bledu polecenia z \"Ł\"");
  zrzutEkranu("2_pasek_bledu");
  biegnij(4000);
  sprawdz(kliknij("POMPA"), "dotkniecie kafelka POMPA");
  biegnij(500);
  sprawdz(ekranMa("WŁĄCZ") && ekranMa("WYŁĄCZ"), "ekran POMPA: przyciski WŁĄCZ i WYŁĄCZ");
  zrzutEkranu("3_pompa");
  { LiczFirmware licz; lv_scr_load(lv_disp_get_default()->screens[0]); }
  biegnij(500);
  lv_obj_t* pulpit = lv_scr_act();
  sprawdz(kliknij("SERWO"), "dotkniecie kafelka SERWO");
  biegnij(500);
  sprawdz(ekranMa("RĘCZNY") && ekranMa("BEZPIECZNA"), "ekran SERWO: przyciski RĘCZNY i BEZPIECZNA");
  if (kliknij("RĘCZNY")) biegnij(500);
  sprawdz(ekranMa("Ustaw pozycję klapy i syberka niżej - każda niezależnie."), "po RĘCZNY opis trybu z ogonkami (ę, ż, ż, ż)");
  zrzutEkranu("4_serwo");
  { LiczFirmware licz; lv_scr_load(pulpit); }
  biegnij(500);
  if (lv_obj_t* drugi = drugiPulpit()) { { LiczFirmware licz; lv_scr_load(drugi); } biegnij(500); zrzutEkranu("5_drugi_pulpit"); kliknij("WYŚWIETLACZ"); biegnij(500); zrzutEkranu("6_wyswietlacz"); }
}

// [v1.4.6] Wersje panelu i centrali na ekranie. Zgloszenie: "przy starcie
// LCD nie pokazuje wersji - jest tylko Szukam centrali / Laczenie z WiFi".
// Sprawdza ekran startowy (napisy TFT_eSPI), etykiete na ekranie WYSWIETLACZ
// (takze gdy centrala nie podaje pola "fw" i gdy wersja sie zmienia - po
// aktualizacji centrali), linie logu tag=PANEL oraz czy napis "WYŚWIETLACZ"
// na kafelku drugiego pulpitu miesci sie w karcie (do v1.4.5 obciety).
void scenariuszWersjeNaEkranie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  ustaw(0, [](Centrala& c) { c.fw = "v3.58.8"; });
  const unsigned long przed = millis();
  setup();
  const unsigned long czasSetupMs = millis() - przed;
  auto tft = [](const char* napis) { for (const std::string& t : g_atrapa.napisyTft) if (t == napis) return true; return false; };
  sprawdz(tft("WYSWIETLACZ CO"), "ekran startowy: tytul \"WYSWIETLACZ CO\"");
  sprawdz(tft("Panel " WERSJA_FW), "ekran startowy: \"Panel " WERSJA_FW "\" (FIRMWARE_VERSION_PANEL)");
  sprawdz(tft("Szukam centrali") && tft("Laczenie z WiFi"), "ekran startowy: dotychczasowe \"Szukam centrali\" i \"Laczenie z WiFi\" zostaly");
  sprawdz(tft("Centrala v3.58.8"), "ekran startowy: \"Centrala v3.58.8\" po pierwszej odpowiedzi centrali");
  info("setup() trwal %lu ms czasu plytki (w tym 1500 ms na przeczytanie wersji)", czasSetupMs);
  sprawdz(czasSetupMs >= 1500 && czasSetupMs < 6000, "ekran startowy stoi co najmniej 1,5 s po dopisaniu wersji centrali (zimny start)");
  sprawdz(logMa("tag=PANEL zdarzenie=ekran_startowy", "panel=" WERSJA_FW, "centrala=v3.58.8"), "log: tag=PANEL zdarzenie=ekran_startowy panel=" WERSJA_FW " centrala=v3.58.8");

  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  lv_obj_t* drugi = drugiPulpit();
  sprawdz(drugi != nullptr, "drugi pulpit istnieje");
  if (drugi == nullptr) return;
  {
    lv_obj_t* lbl = znajdzEtykiete(drugi, "WYŚWIETLACZ");
    lv_obj_update_layout(drugi);
    const int prawy = lv_obj_get_x(lbl) + lv_obj_get_width(lbl);
    const int karta = lv_obj_get_width(lv_obj_get_parent(lbl));
    info("kafelek WYŚWIETLACZ: napis x=%d..%d, karta %d px", (int)lv_obj_get_x(lbl), prawy, karta);
    sprawdz(lbl != nullptr && prawy <= karta - 2, "kafelek WYŚWIETLACZ: napis konczy sie przed prawa krawedzia karty (nie jest obciety)");
    lv_obj_t* lbl2 = znajdzEtykiete(drugi, "WYKRESY");
    sprawdz(lbl2 != nullptr && lv_obj_get_x(lbl2) == 8, "kafelek WYKRESY: krotszy napis bez zmian (x=8)");
  }
  { LiczFirmware licz; lv_scr_load(drugi); }
  biegnij(300);
  zrzutEkranu("1_drugi_pulpit");
  sprawdz(kliknij("WYŚWIETLACZ"), "dotkniecie kafelka WYŚWIETLACZ");
  biegnij(300);
  lv_obj_t* wersje = znajdzEtykiete(lv_scr_act(), "Panel " WERSJA_FW);
  sprawdz(wersje != nullptr && std::string(lv_label_get_text(wersje)) == "Panel " WERSJA_FW "\nCentrala v3.58.8",
          "ekran WYSWIETLACZ: etykieta \"Panel " WERSJA_FW " / Centrala v3.58.8\"");
  if (wersje != nullptr) {
    lv_obj_update_layout(lv_scr_act());
    lv_obj_t* tytul = znajdzEtykiete(lv_scr_act(), "WYŚWIETLACZ");
    const int prawyWersji = lv_obj_get_x(wersje) + lv_obj_get_width(wersje);
    info("etykieta wersji x=%d..%d, tytul od x=%d", (int)lv_obj_get_x(wersje), prawyWersji, tytul ? (int)lv_obj_get_x(tytul) : -1);
    sprawdz(tytul != nullptr && prawyWersji + 4 <= lv_obj_get_x(tytul), "etykieta wersji konczy sie co najmniej 4 px przed tytulem WYŚWIETLACZ");
  }
  zrzutEkranu("2_wyswietlacz_wersje");
  sprawdz(logMa("tag=PANEL fw=" WERSJA_FW, "centrala=sterownik centrala_fw=v3.58.8"), "log: linia tag=PANEL ma centrala_fw=v3.58.8");

  // Centrala po aktualizacji zglasza nowa wersje - etykieta nadaza bez restartu panelu.
  ustaw(0, [](Centrala& c) { c.fw = "v3.58.9"; });
  biegnij(5000);
  sprawdz(wersje != nullptr && std::string(lv_label_get_text(wersje)) == "Panel " WERSJA_FW "\nCentrala v3.58.9",
          "po zmianie wersji centrali (v3.58.9) etykieta odswiezona bez restartu panelu");
  // Centrala starsza, bez pola "fw" - kreska zamiast wersji, panel pracuje dalej.
  ustaw(0, [](Centrala& c) { c.fw = ""; });
  biegnij(5000);
  sprawdz(wersje != nullptr && std::string(lv_label_get_text(wersje)) == "Panel " WERSJA_FW "\nCentrala -",
          "centrala bez pola \"fw\": etykieta \"Centrala -\"");
  biegnij(30000);   // linia tag=PANEL idzie co 30 s w ustalonej pracy
  sprawdz(logMa("tag=PANEL fw=" WERSJA_FW, "centrala_fw=-"), "log: centrala_fw=- gdy centrala nie podaje wersji");
  kliknij(LV_SYMBOL_CLOSE);
  biegnij(300);
}

// [v1.4.7] Ekran ZASILANIE: taktowanie procesora i moc nadajnika WiFi (audyt
// 2026-11-18, tematy 11 i 18 / plan krok 6). Sprawdza: domyslnie nic sie nie
// zmienia (240 MHz, 19,5 dBm - jak do v1.4.6); setTxPower() dopiero po
// WiFi.mode(); przyciski przelaczaja kolejne wartosci, zapis do NVS, zmiana
// od razu w ukladzie; zywy odczyt i ostrzezenie przy slabym sygnale; linia
// tag=PANEL z cpu_mhz=/tx_dbm=; moc ustawiana ponownie po kazdym WiFi.begin()
// bez dodatkowych linii logu; napis ZASILANIE na kafelku nie jest obciety.
void scenariuszZasilanie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  setup();
  // --- domyslnie: dokladnie jak do v1.4.6 ---
  sprawdz(g_atrapa.cpuMhz == 240 && g_atrapa.txMoc == 78, "po starcie bez ustawien w NVS: 240 MHz i 19,5 dBm (jak do v1.4.6)");
  sprawdz(g_atrapa.txPrzedStartem == 0 && g_atrapa.txUstawien >= 1, "WiFi.setTxPower() ani razu przed WiFi.mode() (przed startem radia zwraca blad)");
  sprawdz(g_atrapa.cpuZleWartosci == 0, "setCpuFrequencyMhz() tylko z 240/160/80 (nizej radio nie dziala)");
  info("%s", liniaLogu("tag=ZASILANIE zdarzenie=nadajnik").c_str());
  info("%s", liniaLogu("tag=ZASILANIE zdarzenie=cpu").c_str());
  sprawdz(logMa("tag=ZASILANIE zdarzenie=nadajnik kiedy=start cel_dbm=19.5 tx_dbm=19.5 wynik=1"), "log: nadajnik przy starcie 19,5 dBm, wynik=1");
  sprawdz(logMa("tag=ZASILANIE zdarzenie=cpu kiedy=start cel_mhz=240 cpu_mhz=240 wynik=1"), "log: procesor przy starcie 240 MHz, wynik=1");
  {
    // Taktowanie dopiero na koncu setup() - po linii tag=PAMIEC po_starcie
    // (kalibracja, laczenie i pierwsze rysowanie zawsze na 240 MHz).
    const size_t pamiec = g_atrapa.serial.find("tag=PAMIEC zdarzenie=po_starcie");
    const size_t cpu = g_atrapa.serial.find("tag=ZASILANIE zdarzenie=cpu kiedy=start");
    sprawdz(pamiec != std::string::npos && cpu != std::string::npos && cpu > pamiec, "taktowanie ustawiane na koncu setup(), po tag=PAMIEC po_starcie");
  }
  const int nadajnikLinii = ileLinii("tag=ZASILANIE zdarzenie=nadajnik");

  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  lv_obj_t* drugi = drugiPulpit();
  sprawdz(drugi != nullptr, "drugi pulpit istnieje");
  if (drugi == nullptr) return;
  {
    lv_obj_t* lbl = znajdzEtykiete(drugi, "ZASILANIE");
    sprawdz(lbl != nullptr, "drugi pulpit: kafelek ZASILANIE");
    if (lbl != nullptr) {
      lv_obj_update_layout(drugi);
      const int prawy = lv_obj_get_x(lbl) + lv_obj_get_width(lbl);
      const int karta = lv_obj_get_width(lv_obj_get_parent(lbl));
      info("kafelek ZASILANIE: napis x=%d..%d, karta %d px", (int)lv_obj_get_x(lbl), prawy, karta);
      sprawdz(prawy <= karta - 2, "kafelek ZASILANIE: napis miesci sie w karcie");
    }
  }
  { LiczFirmware licz; lv_scr_load(drugi); }
  biegnij(300);
  zrzutEkranu("1_drugi_pulpit");
  sprawdz(kliknij("ZASILANIE"), "dotkniecie kafelka ZASILANIE");
  biegnij(300);
  lv_obj_t* ekran = lv_scr_act();
  sprawdz(ekranMa("Taktowanie procesora") && ekranMa("Moc nadajnika WiFi"), "ekran ZASILANIE: wiersze \"Taktowanie procesora\" i \"Moc nadajnika WiFi\"");
  sprawdz(ekranMa("240 MHz") && ekranMa("19,5 dBm"), "przyciski pokazuja 240 MHz i 19,5 dBm");
  lv_obj_t* pomiar = znajdzEtykiete(ekran, "Sygnał WiFi");
  sprawdz(pomiar != nullptr && std::string(lv_label_get_text(pomiar)) == "Sygnał WiFi: -45 dBm (dobry)\nProcesor: 240 MHz\nNadajnik: 19,5 dBm",
          "odczyt: \"Sygnał WiFi: -45 dBm (dobry) / Procesor: 240 MHz / Nadajnik: 19,5 dBm\"");
  if (pomiar != nullptr) info("odczyt na ekranie: %s", lv_label_get_text(pomiar));
  sprawdz(znajdzEtykiete(ekran, "Słaby sygnał") == nullptr, "przy -45 dBm bez ostrzezenia o slabym sygnale");
  zrzutEkranu("2_zasilanie_domyslne");

  // --- procesor: 240 -> 160 -> 80 -> 240 (zawija) ---
  size_t od = g_atrapa.serial.size();
  sprawdz(kliknij("240 MHz"), "dotkniecie przycisku 240 MHz");
  biegnij(200);
  sprawdz(ekranMa("160 MHz") && g_atrapa.cpuMhz == 160, "-> 160 MHz: przycisk i uklad (setCpuFrequencyMhz) od razu");
  sprawdz(g_atrapa.nvs["wyswietlacz"]["cpuIdx"] == 1, "NVS wyswietlacz/cpuIdx=1");
  sprawdz(logMa("tag=ZASILANIE zdarzenie=cpu kiedy=ekran cel_mhz=160 cpu_mhz=160 wynik=1", "", "", od), "log: cpu kiedy=ekran 160 MHz");
  sprawdz(kliknij("160 MHz"), "dotkniecie przycisku 160 MHz");
  biegnij(200);
  sprawdz(ekranMa("80 MHz") && g_atrapa.cpuMhz == 80 && g_atrapa.nvs["wyswietlacz"]["cpuIdx"] == 2, "-> 80 MHz: przycisk, uklad, NVS cpuIdx=2");
  sprawdz(pomiar != nullptr && std::string(lv_label_get_text(pomiar)).find("Procesor: 80 MHz") != std::string::npos, "odczyt pod przyciskami: Procesor: 80 MHz");
  zrzutEkranu("3_zasilanie_80mhz");
  sprawdz(kliknij("80 MHz"), "dotkniecie przycisku 80 MHz");
  biegnij(200);
  sprawdz(ekranMa("240 MHz") && g_atrapa.cpuMhz == 240 && g_atrapa.nvs["wyswietlacz"]["cpuIdx"] == 0, "-> 240 MHz (lista zawija sie do poczatku)");
  kliknij("240 MHz"); biegnij(200); kliknij("160 MHz"); biegnij(200);
  sprawdz(g_atrapa.cpuMhz == 80, "ustawione z powrotem 80 MHz na dalsza czesc testu");

  // --- nadajnik: 19,5 -> 15 dBm ---
  od = g_atrapa.serial.size();
  sprawdz(kliknij("19,5 dBm"), "dotkniecie przycisku 19,5 dBm");
  biegnij(200);
  sprawdz(ekranMa("15 dBm") && g_atrapa.txMoc == 60, "-> 15 dBm: przycisk i uklad (WiFi.setTxPower) od razu");
  sprawdz(g_atrapa.nvs["wyswietlacz"]["txIdx"] == 1, "NVS wyswietlacz/txIdx=1");
  sprawdz(logMa("tag=ZASILANIE zdarzenie=nadajnik kiedy=ekran cel_dbm=15.0 tx_dbm=15.0 wynik=1", "", "", od), "log: nadajnik kiedy=ekran 15 dBm");
  sprawdz(pomiar != nullptr && std::string(lv_label_get_text(pomiar)).find("Nadajnik: 15 dBm") != std::string::npos, "odczyt pod przyciskami: Nadajnik: 15 dBm (bez \",0\")");
  sprawdz(g_atrapa.cpuZleWartosci == 0 && g_atrapa.txPrzedStartem == 0, "dalej zadnych zlych wartosci taktowania ani setTxPower() przed startem radia");

  // --- slaby sygnal: ostrzezenie ---
  g_atrapa.eter[0].rssi = -80;
  biegnij(2500);
  sprawdz(pomiar != nullptr && std::string(lv_label_get_text(pomiar)).find("Sygnał WiFi: -80 dBm (słaby)") != std::string::npos, "sygnal -80 dBm: odczyt \"(słaby)\" w 2,5 s");
  sprawdz(znajdzEtykiete(ekran, "Słaby sygnał") != nullptr, "sygnal -80 dBm: ostrzezenie \"Słaby sygnał - nie obniżaj mocy nadajnika\"");
  zrzutEkranu("4_zasilanie_slaby_sygnal");
  g_atrapa.eter[0].rssi = -70;
  biegnij(2500);
  sprawdz(pomiar != nullptr && std::string(lv_label_get_text(pomiar)).find("(średni)") != std::string::npos && znajdzEtykiete(ekran, "Słaby sygnał") == nullptr,
          "sygnal -70 dBm: \"(średni)\", ostrzezenie znika");

  // --- X wraca na drugi pulpit; bez dotyku ekran sam sie zamyka po 13,5 s ---
  kliknij(LV_SYMBOL_CLOSE);
  biegnij(300);
  sprawdz(lv_scr_act() == drugi, "X zamyka ekran ZASILANIE i wraca na drugi pulpit");
  sprawdz(kliknij("ZASILANIE"), "ponowne otwarcie ekranu ZASILANIE");
  biegnij(14000);
  sprawdz(lv_scr_act() != ekran, "bez dotyku ekran ZASILANIE zamyka sie sam (idle 13,5 s, jak WYSWIETLACZ)");
  // --- linia tag=PANEL co 30 s podaje odczyt ---
  od = g_atrapa.serial.size();
  biegnij(30000);
  info("%s", liniaLogu("tag=PANEL fw=", od).substr(0, 160).c_str());
  sprawdz(logMa("tag=PANEL fw=" WERSJA_FW, "cpu_mhz=80 tx_dbm=15.0 tx_ok=1", "", od), "log tag=PANEL: cpu_mhz=80 tx_dbm=15.0 tx_ok=1");

  // --- ponowne laczenie: moc ustawiana od nowa po WiFi.begin(), bez logu ---
  const int ustawienPrzed = g_atrapa.txUstawien;
  const int beginPrzed = g_atrapa.liczbaBegin;
  g_atrapa.txMoc = 78;   // udajemy, ze sterownik radia wrocil do domyslnej mocy
  g_atrapa.zglosRozlaczenie(8);
  g_atrapa.eter.clear();
  biegnij(3000);
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  g_atrapa.eter[0].rssi = -45;
  biegnij(20000);
  info("WiFi.begin() od rozlaczenia: %d, setTxPower(): %d", g_atrapa.liczbaBegin - beginPrzed, g_atrapa.txUstawien - ustawienPrzed);
  sprawdz(g_atrapa.liczbaBegin > beginPrzed && g_atrapa.txUstawien > ustawienPrzed && g_atrapa.txMoc == 60,
          "po ponownym WiFi.begin() moc 15 dBm ustawiona od nowa");
  sprawdz(ileLinii("tag=ZASILANIE zdarzenie=nadajnik") == nadajnikLinii + 1, "ponowne laczenie nie dopisuje linii tag=ZASILANIE (tylko start i zmiana z ekranu)");
  sprawdz(g_atrapa.restarty == 0, "bez restartu panelu w calym scenariuszu");
}

// [v1.4.7] Start z zapisanymi ustawieniami (po restarcie / wylaczeniu
// zasilania): 80 MHz i 8,5 dBm wracaja same, przyciski pokazuja zapisane
// wartosci; nieznany indeks z NVS (np. po zmianie listy) spada na domyslne.
void scenariuszZasilaniePoRestarcie() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  g_atrapa.nvs["wyswietlacz"]["cpuIdx"] = 2;   // 80 MHz
  g_atrapa.nvs["wyswietlacz"]["txIdx"] = 3;    // 8,5 dBm
  setup();
  sprawdz(g_atrapa.cpuMhz == 80 && g_atrapa.txMoc == 34, "po starcie z NVS: 80 MHz i 8,5 dBm");
  sprawdz(g_atrapa.txPrzedStartem == 0, "setTxPower() dopiero po WiFi.mode()");
  sprawdz(logMa("tag=ZASILANIE zdarzenie=nadajnik kiedy=start cel_dbm=8.5 tx_dbm=8.5 wynik=1") &&
          logMa("tag=ZASILANIE zdarzenie=cpu kiedy=start cel_mhz=80 cpu_mhz=80 wynik=1"), "log: obie linie tag=ZASILANIE kiedy=start z zapisanymi wartosciami");
  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  sprawdz(ekranMa("55°C"), "panel pracuje normalnie na 80 MHz (kafelki z danymi)");
  lv_obj_t* drugi = drugiPulpit();
  if (drugi == nullptr) { sprawdz(false, "drugi pulpit istnieje"); return; }
  { LiczFirmware licz; lv_scr_load(drugi); }
  biegnij(300);
  sprawdz(kliknij("ZASILANIE"), "dotkniecie kafelka ZASILANIE");
  biegnij(300);
  sprawdz(ekranMa("80 MHz") && ekranMa("8,5 dBm"), "przyciski pokazuja zapisane 80 MHz i 8,5 dBm");
  lv_obj_t* pomiar = znajdzEtykiete(lv_scr_act(), "Sygnał WiFi");
  sprawdz(pomiar != nullptr && std::string(lv_label_get_text(pomiar)) == "Sygnał WiFi: -45 dBm (dobry)\nProcesor: 80 MHz\nNadajnik: 8,5 dBm",
          "odczyt: 80 MHz i 8,5 dBm z ukladu");
  zrzutEkranu("1_zasilanie_po_restarcie");
  // 8,5 -> 19,5 dBm (lista zawija sie), zapis idzie do NVS.
  sprawdz(kliknij("8,5 dBm"), "dotkniecie przycisku 8,5 dBm");
  biegnij(200);
  sprawdz(ekranMa("19,5 dBm") && g_atrapa.txMoc == 78 && g_atrapa.nvs["wyswietlacz"]["txIdx"] == 0, "-> 19,5 dBm (zawiniecie), uklad i NVS txIdx=0");
  kliknij(LV_SYMBOL_CLOSE);
  biegnij(300);
  {
    const size_t od = g_atrapa.serial.size();
    biegnij(30000);
    sprawdz(logMa("tag=PANEL fw=" WERSJA_FW, "cpu_mhz=80 tx_dbm=19.5 tx_ok=1", "", od), "log tag=PANEL: cpu_mhz=80 tx_dbm=19.5 tx_ok=1");
  }
  sprawdz(g_atrapa.restarty == 0, "bez restartu panelu");
}

void scenariuszZasilanieZlyIndeks() {
  g_atrapa.eter.push_back(ap(BSSID_PIEC, 6, -45, 0));
  g_atrapa.nvs["wyswietlacz"]["cpuIdx"] = 200;   // spoza listy (np. starsza/nowsza lista)
  g_atrapa.nvs["wyswietlacz"]["txIdx"] = 7;
  setup();
  sprawdz(g_atrapa.cpuMhz == 240 && g_atrapa.txMoc == 78 && g_atrapa.cpuZleWartosci == 0, "nieznane indeksy w NVS: domyslne 240 MHz i 19,5 dBm, bez zlych wartosci do ukladu");
  biegnij(4000);
  if (ekranMa("PRZEGRZANIE")) { kliknij("ZAMKNIJ"); biegnij(500); }
  lv_obj_t* drugi = drugiPulpit();
  if (drugi == nullptr) { sprawdz(false, "drugi pulpit istnieje"); return; }
  { LiczFirmware licz; lv_scr_load(drugi); }
  biegnij(300);
  kliknij("ZASILANIE");
  biegnij(300);
  sprawdz(ekranMa("240 MHz") && ekranMa("19,5 dBm"), "przyciski pokazuja domyslne wartosci");
  kliknij(LV_SYMBOL_CLOSE);
  biegnij(300);
}

struct Scenariusz {
  const char* nazwa;
  const char* opis;
  void (*funkcja)();
};
const Scenariusz SCENARIUSZE[] = {
    {"dwie_centrale", "dwie centrale o tej samej nazwie sieci (hipoteza 1 dla zgloszenia)", scenariuszDwieCentrale},
    {"dwie_centrale_piec_blizej", "dwie centrale, panel blizej tej przy piecu", scenariuszDwieCentralePiecBlizej},
    {"zla_odpowiedz", "centrala odpowiada, ale tresci nie da sie odczytac", scenariuszZlaOdpowiedz},
    {"brak_centrali_na_starcie", "panel wlaczony bez centrali w zasiegu", scenariuszBrakCentraliNaStarcie},
    {"zanik_i_powrot", "centrala znika w trakcie pracy i wraca", scenariuszZanikIPowrot},
    {"nieudany_post", "jedno nieudane polecenie z dotyku", scenariuszNieudanyPost},
    {"bateria_i_log", "minuta zwyklej pracy: objetosc logu, wskaznik baterii", scenariuszBateriaILog},
    {"poprawki_v141", "male poprawki po audycie: limit odpowiedzi 8 kB, zapas stosu i odmowy pamieci w logu, zrzut po awarii, jasnosc min. 5 % (v1.4.1)", scenariuszPoprawkiV141},
    {"polecenia_nie_gina", "kolejka polecen: szybkie klikanie i przytrzymany przycisk, stara wartosc z GET-a, pasek bledu (v1.4.2)", scenariuszPoleceniaNieGina},
    {"ikona_wifi_cisza", "ikona WiFi bez X, gdy WiFi jest, a centrala milczy - koniec mrugania (v1.5.6)", scenariuszIkonaWifiPrzyCiszy},
    {"bojler_poziom_ikony", "ikony jak w aplikacji: poziom i kolor wody w BOJLER wg temperatury (5..95 %, progi 35/55 C), PANEL z 4 warstw, alarm barwi rury (v1.5.11)", scenariuszBojlerPoziomIkony},
    {"serwo_stopnie", "pozycje serw: stopnie z centrali -> procenty 0-100 na ekranie, nie 113% (v1.5.6)", scenariuszSerwoStopnie},
    {"bez_centrali_dlugo", "centrala wylaczona na dlugo: bez restartu co 5 min, ponawianie polaczenia, naglowek w minutach (v1.4.2)", scenariuszBezCentraliDlugo},
    {"centrala_milczy_dlugo", "WiFi jest, centrala milczy dlugo: bez restartu co 5 min, wymuszone laczenie co 30 s (v1.4.2)", scenariuszCentralaMilczyDlugo},
    {"ustawienia_na_zadanie", "ustawienia w tle co 60 s, na ekranie ustawien co 5 s i od razu; tryb pompy/serwa ze statusu (v1.4.3)", scenariuszUstawieniaNaZadanie},
    {"skan_zawieszony", "skan WiFi, ktory sie nie konczy", scenariuszSkanZawieszony},
    {"ustawienia_milcza", "status dziala, /api/ustawienia-get bez odpowiedzi", scenariuszUstawieniaMilcza},
    {"gola_plytka", "centrala bez czujnikow + symulacja czujnika (stanowisko z 2026-11-11)", scenariuszGolaPlytka},
    {"martwe_polaczenie", "szybki restart centrali: WiFi \"polaczone\", centrala milczy (v1.2.1)", scenariuszMartwePolaczenie},
    {"autorestart_centrala_milczy", "centrala trwale nie odpowiada: restart panelu po 45 s (v1.2.1)", scenariuszAutorestartCentralaMilczy},
    {"autorestart_brak_wifi", "panel bez centrali w zasiegu: restart po 45 s (v1.2.1)", scenariuszAutorestartBrakWifi},
    {"start_po_autorestarcie", "start po samoczynnym restarcie: powod dla centrali (v1.2.1)", scenariuszStartPoAutorestarcie},
    {"seria_restartow", "piaty samoczynny restart w serii: centrala nie dostaje kolejnej wiadomosci (v1.2.1)", scenariuszSeriaRestartow},
    {"autorestart_kolejny", "drugi samoczynny restart z rzedu: dopiero po 90 s (v1.2.1)", scenariuszAutorestartKolejny},
    {"restart_po_ota", "restart programowy bez autorestartu i smieci w pamieci RTC (v1.2.1)", scenariuszRestartPoOta},
    {"zla_odpowiedz_dlugo", "centrala stale odpowiada nieczytelnie: bez rozlaczania WiFi, restart po 45 s (v1.2.1)", scenariuszZlaOdpowiedzDlugo},
    {"zla_odpowiedz_bez_konca", "nieczytelne odpowiedzi mimo dwoch restartow: trzeciego nie ma (v1.2.1)", scenariuszZlaOdpowiedzBezKonca},
    {"wycisz_alarm", "przycisk WYCISZ: cisza od razu, wyciszenie tylko do konca tego alarmu (v1.2.1)", scenariuszWyciszAlarm},
    {"autorestart_przy_alarmie", "centrala znika w trakcie alarmu: stan alarmu zapisany przed restartem (v1.2.1)", scenariuszAutorestartPrzyAlarmie},
    {"start_po_autorestarcie_z_alarmem", "start po restarcie w trakcie alarmu: dzwiek i ekran alarmu wracaja (v1.2.1)", scenariuszStartPoAutorestarcieZAlarmem},
    {"brak_pamieci_json", "panel nie ma pamieci na odczytanie odpowiedzi centrali - log z 2026-11-12 (v1.2.2)", scenariuszBrakPamieciJson},
    {"brak_pamieci_odbior", "panel nie ma pamieci nawet na odebranie odpowiedzi: to nie jest \"zla odpowiedz\" (v1.2.2)", scenariuszBrakPamieciOdbior},
    {"brak_pamieci_lvgl", "LVGL nie dostaje pamieci w trakcie rysowania: restart od razu, z powodem (v1.2.2)", scenariuszBrakPamieciLvgl},
    {"wykresy_pamiec", "bufory ekranu Wykresy istnieja tylko wtedy, gdy ekran jest otwarty (v1.2.2)", scenariuszWykresyPamiec},
    {"wykresy_pompa_i_osie", "seria POMPA jako pas pracy u dolu wykresu, etykiety osi Y obok wykresu, nazwy jak na pulpicie, WYCZYSC (v1.5.12)", scenariuszWykresyPompaIOsie},
    {"wykresy_centrala_liczy", "wykres z gotowych punktow centrali 3.58.4: GET /api/history/panel (v1.3.0)", scenariuszWykresyCentralaLiczy},
    {"wykresy_stara_centrala", "centrala <= 3.58.3 bez /api/history/panel: wykres po staremu, taki sam jak w v1.2.2 (v1.3.0)", scenariuszWykresyStaraCentrala},
    {"wykresy_przerwy", "przerwa w pracy centrali i czujnik bez odczytu: linia przerwana, nie dociagnieta (v1.3.0)", scenariuszWykresyPrzerwy},
    {"wykresy_brak_danych", "centrala bez historii, jeden pomiar, bez zegara, brak pamieci centrali (v1.3.0)", scenariuszWykresyBrakDanych},
    {"wykresy_bledy_sieci", "odpowiedz urwana, cisza, brak odpowiedzi, nie-centrala, brak WiFi: napis z przyczyna (v1.3.0)", scenariuszWykresyBledySieci},
    {"wykresy_ponowienie", "centrala nie przyjmuje zapytania o historie: do 3 prob, zanim pokaze sie napis (v1.5.6)", scenariuszWykresyPonowienie},
    {"wykresy_centrala_zajeta", "status milczy, a historia plynie: panel nie zrywa WiFi w trakcie pobierania wykresu (v1.5.7)", scenariuszWykresyCentralaZajeta},
    {"wykresy_wyjscie_w_trakcie", "wyjscie z wykresu w trakcie pobierania; pobieranie dluzsze niz limit (v1.3.0)", scenariuszWykresyWyjscieWTrakcie},
    {"wykresy_alarm_w_trakcie", "alarm w trakcie pobierania danych do wykresu (v1.3.0)", scenariuszWykresyAlarmWTrakcie},
    {"wykresy_stary_csv", "stary CSV podany ekranowi wprost: te same punkty co w v1.2.2 (v1.3.0)", scenariuszWykresyStaryCsv},
    {"wykresy_po_restarcie_centrali", "centrala 3.58.5 tuz po restarcie: same przerwy -> napis; przerwa do konca osi (v1.3.0 bez zmian)", scenariuszWykresyPoRestarcieCentrali},
    {"ota_w_trakcie_pracy", "OTA: pracujacy panel sam pobiera plik, pokazuje postep, wgrywa i restartuje sie (v1.4.0)", scenariuszOtaWTrakciePracy},
    {"ota_po_restarcie", "OTA: pierwszy start nowego programu - zatwierdzenie, centrala 3.58.6 potwierdza po identyfikatorze pliku (v1.4.0)", scenariuszOtaPoRestarcie},
    {"ota_wycofany_firmware", "OTA: nowy program nie wystartowal i wrocil poprzedni - panel zglasza odmowe i nie probuje znowu (v1.4.0)", scenariuszOtaWycofanyFirmware},
    {"ota_stara_centrala", "OTA z centrala do 3.58.5: nie w trakcie alarmu; potem pobranie, wgranie, restart (v1.4.0)", scenariuszOtaStaraCentrala},
    {"ota_stara_centrala_po_restarcie", "OTA z centrala do 3.58.5: flaga zostaje, a panel NIE wgrywa pliku drugi raz (v1.4.0)", scenariuszOtaStaraCentralaPoRestarcie},
    {"ota_nieudane_pobieranie", "OTA: cisza, zerwane polaczenie, blad HTTP - trzy proby, potem odmowa; panel pracuje dalej (v1.4.0)", scenariuszOtaNieudanePobieranie},
    {"ota_alarm", "OTA: w czasie alarmu nie zaczyna; alarm w trakcie pobierania przerywa je od razu (v1.4.0)", scenariuszOtaAlarm},
    {"ota_zly_plik", "OTA: plik uszkodzony, zle haslo, plik za duzy, program dla innego ukladu - odmowa po jednej probie (v1.4.0)", scenariuszOtaZlyPlik},
    {"ota_warunki", "OTA: kiedy panel zaczyna (czas po starcie, dotyk, pamiec, bateria, NVS); oferta wycofana w trakcie (v1.4.0)", scenariuszOtaWarunki},
    {"ota_ten_sam_plik", "OTA: centrala oferuje plik, z ktorego panel juz pracuje - nic nie jest wgrywane (v1.4.0)", scenariuszOtaTenSamPlik},
    {"ota_status_milczy", "OTA: centrala nie odpowiada na status, ale plik idzie - pobieranie nie jest przerywane (v1.4.0)", scenariuszOtaStatusMilczy},
    {"ota_bez_identyfikatora", "OTA: panel nie zna sumy wlasnego programu - aktualizacja przez centrale wylaczona (v1.4.0)", scenariuszOtaBezIdentyfikatora},
    {"ikony_pogody", "ikony pogody (v1.5.14/v1.5.18): 13 ikon kafelka ZEWN, po jednym zrzucie ekranu na ikone", scenariuszIkonyPogody},
    {"kafelki_szerokosc", "kafelki (v1.5.2/v1.5.17): najszersze wartosci mieszcza sie w kafelkach, czcionka 28/20/14 dobierana sama; ZEWN uklad E: napis o pogodzie (2 linie) zamiast tytulu, temperatura 28, \"3.4°C\" z prognozy bez czujnika (v1.5.18: bez tyldy)", scenariuszKafelkiSzerokosc},
    {"polskie_litery", "polskie litery na ekranie: czcionki lv_font_pl_14/20/28, glif dla kazdego znaku, napisy z ogonkami (v1.4.5)", scenariuszPolskieLitery},
    {"wersje_na_ekranie", "wersje panelu i centrali: ekran startowy, ekran WYSWIETLACZ, log tag=PANEL, kafelek WYSWIETLACZ bez obciecia (v1.4.6)", scenariuszWersjeNaEkranie},
    {"zasilanie", "ekran ZASILANIE: taktowanie 240/160/80 MHz i moc nadajnika 19,5/15/11/8,5 dBm - domyslnie bez zmian, zapis w NVS, odczyt, ostrzezenie przy slabym sygnale (v1.4.7)", scenariuszZasilanie},
    {"zasilanie_po_restarcie", "ekran ZASILANIE: zapisane 80 MHz i 8,5 dBm wracaja po restarcie (v1.4.7)", scenariuszZasilaniePoRestarcie},
    {"zasilanie_zly_indeks", "ekran ZASILANIE: nieznany indeks w NVS spada na domyslne (v1.4.7)", scenariuszZasilanieZlyIndeks},
    {"sen_na_baterii", "sen (v1.5.0): na baterii 1 min bez dotyku -> 5 % jasnosci, dotyk/przycisk przywraca, 5 min -> gleboki sen z hold na GPIO21/13 i budzeniem ext0/ext1", scenariuszSenNaBaterii},
    {"ota_vscode", "OTA z VSCode (v1.5.4): ArduinoOTA gotowe po polaczeniu, pasek w trakcie, blad -> pulpit, sukces -> restart", scenariuszOtaVscode},
    {"sen_usb_nie_usypia", "sen (v1.5.0): na USB (z ogniwem i bez) nigdy nie przyciemnia ani nie usypia; wyjecie/wlozenie ladowarki", scenariuszSenUsbNieUsypia},
    {"sen_alarm", "sen (v1.5.0): alarm wstrzymuje przyciemnienie i sen; po ustaniu alarmu sen wg licznika", scenariuszSenAlarmIOta},
    {"sen_ota", "sen (v1.5.0): aktualizacja panelu na baterii wstrzymuje przyciemnienie i sen", scenariuszSenOta},
    {"sen_rozladowana", "sen (v1.5.0): ogniwo 3,25 V bez ladowarki - napis i sen od razu", scenariuszSenRozladowana},
    {"sen_rozladowana_alarm", "sen (v1.5.0): 3,25 V w alarmie panel nie spi; 3,05 V - sen mimo alarmu", scenariuszSenRozladowanaAlarm},
    {"sen_po_wybudzeniu", "sen (v1.5.1): po wybudzeniu przyciskiem od razu pulpit - bez ekranu startowego, pulpit na wyswietlaczu przed WiFi", scenariuszSenPoWybudzeniu},
    {"sen_po_wybudzeniu_ladowarka", "sen (v1.5.1): wlozona ladowarka budzi tak samo - pulpit od razu, na ladowarce bez przyciemniania", scenariuszSenPoWybudzeniuLadowarka},
    {"sen_ustawienia", "sen (v1.5.1): ekran WYSWIETLACZ, wiersz Na baterii - przyciski Przyciemnij po / Uspij po, NVS, czasy od razu w uzyciu", scenariuszSenUstawienia},
    {"sen_ustawienia_nigdy", "sen (v1.5.1): z NVS przyciemnianie nigdy + sen po 2 min: bez przyciemnienia, sen po 2 min", scenariuszSenUstawieniaNigdy},
    {"test_dzwieku", "brzeczyk (v1.5.20): przycisk Test dzwieku - przemiatanie 1000..4000 Hz po 1,5 s, stop dotknieciem, odmowa w alarmie, alarm przerywa", scenariuszTestDzwieku},
    {"sen_ustawienia_nigdy_sen", "sen (v1.5.1): nieznany indeks -> domyslne; sen nigdy -> tylko przyciemnienie; rozladowana bateria usypia mimo to", scenariuszSenUstawieniaNigdySen},
    {"pomiar_obciazenia", "ile panel rysuje, pyta centrale i prosi o pamiec, gdy nic sie nie zmienia (tylko pomiar_obciazenia.sh)", scenariuszPomiarObciazenia},
#ifdef POMIAR_STERTY
    {"pomiar_pamieci", "ile pamieci trzyma firmware i kto ja wzial (tylko pomiar_pamieci.sh)", scenariuszPomiarPamieci},
    {"pomiar_przypadki", "ile RAM-u potrzeba w kazdym przypadku pracy (tylko pomiar_pamieci.sh --przypadki)", scenariuszPomiarPrzypadki},
    {"pomiar_malo_ramu", "co robi panel, gdy wolnego RAM-u jest LCD_WOLNY_RAM_B bajtow (tylko pomiar_pamieci.sh --przypadki)", scenariuszPomiarMaloRamu},
    {"pomiar_ota", "ile RAM-u bierze aktualizacja panelu przez centrale (tylko pomiar_pamieci.sh --przypadki)", scenariuszPomiarOta},
#endif
};

// Scenariusze, w ktorych ESP.restart() JEST oczekiwany; w pozostalych kazdy
// restart to blad (sprawdzane w main()).
bool restartOczekiwany(const char* nazwa) {
  const std::string n = nazwa;
  return n == "autorestart_centrala_milczy" || n == "autorestart_brak_wifi" || n == "autorestart_kolejny" || n == "zla_odpowiedz_dlugo" ||
         n == "autorestart_przy_alarmie" || n == "zla_odpowiedz_bez_konca" || n == "brak_pamieci_json" || n == "brak_pamieci_lvgl" ||
         n == "pomiar_malo_ramu" || n == "pomiar_ota" || n == "ota_w_trakcie_pracy" || n == "ota_stara_centrala" || n == "ota_alarm" ||
         n == "ota_status_milczy" || n == "ota_vscode";
}

}  // namespace

// ===========================================================================
// Przekierowanie gniazd panelu (linker: -Wl,--wrap=connect,--wrap=send)
// ===========================================================================
extern "C" int __real_connect(int fd, const struct sockaddr* adres, socklen_t dlugosc);
extern "C" ssize_t __real_send(int fd, const void* bufor, size_t n, int flagi);

// Panel laczy sie zawsze z 192.168.4.1:80. Tutaj: jesli "radio" nie jest
// polaczone z zadnym AP - odmowa od razu (na plytce lwIP tez nie ma wtedy
// trasy); w przeciwnym razie polaczenie idzie do serwera testowego, ktory
// odpowie jako centrala stojaca za tym AP.
extern "C" int __wrap_connect(int fd, const struct sockaddr*, socklen_t) {
  // Kolejka ponizej to pamiec testu, nie firmware'u - nie wolno jej liczyc w
  // pomiarze pamieci (pomiar_pamieci.sh) ani odmawiac jej w scenariuszach.
  AtrapaBezPomiaru bezPomiaru;
  struct BezOdmowy {
    int bylo = pamiec::wFirmware;
    BezOdmowy() { pamiec::wFirmware = 0; }
    ~BezOdmowy() { pamiec::wFirmware = bylo; }
  } bezOdmowy;
  const AtrapaAp* apTeraz = g_atrapa.polaczonyAp();
  if (apTeraz == nullptr) {
    errno = EHOSTUNREACH;
    return -1;
  }
  struct sockaddr_in lokalny;
  memset(&lokalny, 0, sizeof(lokalny));
  lokalny.sin_family = AF_INET;
  lokalny.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
  bool odmawia;
  {
    std::lock_guard<std::mutex> blokada(g_mutex);
    odmawia = (g_centrale[apTeraz->centrala].trybStatus == TRYB_ODMAWIA);
    // -1: radio "polaczone", ale centrala zrestartowala sie i nie zna panelu
    if (!odmawia) g_kolejkaCentral.push_back(g_atrapa.polaczenieZywe() ? apTeraz->centrala : -1);
  }
  lokalny.sin_port = htons((uint16_t)(odmawia ? g_portZamkniety : g_portSerwera));
  const int r = __real_connect(fd, (struct sockaddr*)&lokalny, sizeof(lokalny));
  if (r < 0 && errno == EINPROGRESS) {
    // Zegar "plytki" jest sztuczny i biegnie duzo szybciej niz prawdziwy:
    // 2 s limitu laczenia w firmware to kilka milisekund pracy tego programu.
    // Jadro konczy nawiazywanie polaczenia lokalnego zwykle od razu, ale na
    // obciazonej maszynie potrafi to odlozyc o kilkadziesiat milisekund - a
    // wtedy panel widzialby "timeout laczenia", ktorego scenariusz nie
    // przewiduje (zaobserwowane: ok. 1 na 60 przebiegow). Dlatego tutaj
    // prawdziwe czekanie, az polaczenie powstanie albo zostanie odrzucone.
    // Panel i tak dostaje EINPROGRESS i sprawdza wynik po swojemu.
    struct pollfd p;
    p.fd = fd;
    p.events = POLLOUT;
    p.revents = 0;
    poll(&p, 1, 2000);
    errno = EINPROGRESS;
  }
  return r;
}

extern "C" ssize_t __wrap_send(int fd, const void* bufor, size_t n, int flagi) {
  const ssize_t r = __real_send(fd, bufor, n, flagi | MSG_NOSIGNAL);
  if (r > 0) g_wLocie++;   // panel wyslal zapytanie - serwer ma na nie zareagowac (patrz hakCzasu())
  return r;
}

int main(int argc, char** argv) {
  if (pomiar_wstrzymaj != nullptr) pomiar_wstrzymaj(1);   // od tej chwili liczy sie tylko firmware (LiczFirmware)
  const Scenariusz* wybrany = nullptr;
  for (int i = 1; i < argc; i++) {
    const std::string a = argv[i];
    if (a == "--lista") {
      for (const Scenariusz& s : SCENARIUSZE) printf("%s\n", s.nazwa);
      return 0;
    } else if (a == "--obserwacje") {
      g_obserwacje = true;
    } else if (a == "--log") {
      g_atrapa.echoSerial = true;
    } else if (a == "--wyjscie" && i + 1 < argc) {
      g_katalogWyjscia = argv[++i];
      mkdir(g_katalogWyjscia.c_str(), 0755);
    } else {
      for (const Scenariusz& s : SCENARIUSZE)
        if (a == s.nazwa) wybrany = &s;
      if (wybrany == nullptr) { fprintf(stderr, "nieznany scenariusz: %s (zobacz --lista)\n", a.c_str()); return 2; }
    }
  }
  if (wybrany == nullptr) { fprintf(stderr, "podaj nazwe scenariusza albo --lista\n"); return 2; }

  g_nazwaScenariusza = wybrany->nazwa;
  printf("== %s: %s\n", wybrany->nazwa, wybrany->opis);
  uruchomSerwer();
  atrapa_hak_czasu = hakCzasu;
  plytkaDomyslna();
  try {
    wybrany->funkcja();
  } catch (const AtrapaRestart&) {
    // ESP.restart() wywolany poza loop() (np. z setup()) - scenariusz konczy sie tutaj.
    g_poRestarcie = true;
  } catch (const AtrapaSen&) {
    g_poRestarcie = true;   // [v1.5.0] usniecie poza biegnij() - jak wyzej
  }
  if (!restartOczekiwany(wybrany->nazwa)) sprawdz(g_atrapa.restarty == 0, "panel nie zrestartowal sie sam w tym scenariuszu");
  zapiszLog();
  g_koniec = true;

  if (g_obserwacje) {
    printf("   (tryb obserwacji: bez oceny)\n");
    return 0;
  }
  printf("   %s: %d/%d sprawdzen OK\n", g_bledy == 0 ? "ZALICZONY" : "NIEZALICZONY", g_sprawdzen - g_bledy, g_sprawdzen);
  return g_bledy == 0 ? 0 : 1;
}
