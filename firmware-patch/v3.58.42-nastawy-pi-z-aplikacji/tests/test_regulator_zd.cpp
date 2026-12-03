// Test PC regulatora zdarzeniowego 3.58.30 (wycinek 1:1 z main_centrala.cpp) na modelu kotla
// z eksploracji 4 (impuls pompy 1/20 + artefakt czujnika `ogrz`). Sprawdza: zgodnosc servo() z 3.58.29
// przy trybRegSerw=0, brak ruchow przy trybRegSerw=1 ze strony servo(), bramki (AUTO/alarm/Rozpalanie/
// zadana/odczyt), minimalny odstep ruchow, uczenie poprawki, jakosc regulacji (RMS) wobec starego.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <string>
#include <vector>
#include <random>
typedef unsigned char byte;
using std::max; using std::min; using std::isnan;
template<class T> T constrain(T x, T lo, T hi) { return x < lo ? lo : (x > hi ? hi : x); }
long map(long x, long in_min, long in_max, long out_min, long out_max) { return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min; }
#define F(x) x
#define DLOGF(...) do {} while (0)
enum { DC_SERVO = 0, DL_INFO = 0 };
void debugPrint(const char*) {}
int procentNaKat(int procent, int zakresMin, int zakresMax) {
  if (zakresMin > zakresMax) { debugPrint("BLAD"); return -1; }
  procent = constrain(procent, 0, 100);
  return map(procent, 0, 100, zakresMin, zakresMax);
}
// --- minimalny String jak w Arduino (tylko to, czego uzywa wycinek) ---
struct String {
  std::string s;
  String() {}
  String(const char* c) : s(c) {}
  String(const std::string& c) : s(c) {}
  String(char c) : s(1, c) {}
  String(int v) : s(std::to_string(v)) {}
  String(unsigned v) : s(std::to_string(v)) {}
  String(long v) : s(std::to_string(v)) {}
  String(unsigned long v) : s(std::to_string(v)) {}
  String(float v, int d) { char b[32]; snprintf(b, sizeof b, "%.*f", d, (double)v); s = b; }
  String(double v, int d) { char b[32]; snprintf(b, sizeof b, "%.*f", d, v); s = b; }
  void reserve(size_t) {}
  String& operator+=(const String& o) { s += o.s; return *this; }
  String& operator+=(const char* o) { s += o; return *this; }
  String& operator+=(char c) { s += c; return *this; }
  const char* c_str() const { return s.c_str(); }
};
String operator+(const String& a, const String& b) { String r(a); r += b; return r; }
String operator+(const String& a, const char* b) { String r(a); r += b; return r; }
String operator+(const char* a, const String& b) { String r(a); r += b; return r; }
std::vector<std::string> logi;
void zapiszLog(const String& s) { logi.push_back(s.s); }

// --- stan globalny (jak w firmware) ---
byte Skok_Klapy = 33, Skok_Syberka = 10, katMaxKlapy = 36, katMinSyberka = 45;
byte temperatura_zadana_serwo = 55, Histereza_Serwo = 1, Odchyl_Temp = 3, Mnoznik = 2, TrybSerwa = 1;
byte trybRegSerw = 1, wyprzedzenieServo = 30, minOdstepServo = 15;
byte piKp = 80, piTi = 20;   // [3.58.42] nastawy PI (Kp x 1000, Ti min)
float temperaturaOgrzewaniaSrednia = 55, temperaturaOgrzewania = 55;
int pozycjaKlapa = 36, pozycjaSyberek = 90;
bool rozpalanieSerwaBlokadaDymu = false, rozpalanieSerwaDostepne = false;
bool g_alarm = false, g_rozpalanie = false, g_pompa = false;
bool alarmBezpieczenstwaSerwaAktywny() { return g_alarm; }
bool rozpalanieSerwaWymuszenieAktywne() { return g_rozpalanie; }
bool pompaJestWlaczona() { return g_pompa; }
unsigned long g_ms = 0;
unsigned long millis() { return g_ms; }
struct Ruch { bool aktywny = false; } ruchKlapy, ruchSyberka;
struct Servo {} serwoKlapa, serwoSyberek;
struct Zlecenie { std::string os; int z, do_; unsigned long ms; };
std::vector<Zlecenie> zlecenia;
void sprawdzInterlockPrzedRuchem(bool) {}
void zlecServoRuch(Ruch&, Servo&, int& poz, int cel, int lo, int hi, const char* nazwa) {
  if (cel < lo || cel > hi) { printf("BLAD: cel %d poza %d..%d (%s)\n", cel, lo, hi, nazwa); exit(1); }
  zlecenia.push_back({nazwa, poz, cel, g_ms}); poz = cel;   // test: ruch natychmiastowy
}
static bool servoKrokAuto(bool czyZamykac, float odchylenie);   // prototyp jak w firmware (l. ~6742)
// [3.58.33] boczny ring regulatora (w firmware zdefiniowany przed historiaZapiszProbke, poza wycinkiem)
#include <climits>
using std::isfinite;
struct ZdProbkaBoczna { uint32_t seq = 0; int16_t tkorX10 = 0; int16_t tfX10 = 0; int16_t predX10 = 0; uint8_t flagi = 0; uint8_t uProc = 255; int16_t vX10 = INT16_MIN; int16_t dX100 = INT16_MIN; int16_t skokX10 = INT16_MIN; };   // [3.58.37] + uProc [3.58.41] + vX10/dX100/skokX10
static constexpr uint8_t ZD_BOCZNY_N = 64;
static ZdProbkaBoczna g_zdBoczny[ZD_BOCZNY_N];
struct portMUX_TYPE { int x = 0; }; static portMUX_TYPE g_zdBocznyMux;
static int g_muxWejscia = 0;
static void portENTER_CRITICAL(portMUX_TYPE*) { g_muxWejscia++; }
static void portEXIT_CRITICAL(portMUX_TYPE*) { g_muxWejscia--; }
static volatile bool g_zdRuchOdProbki = false;
static volatile bool g_zdNaukaOdProbki = false; static volatile float g_zdNaukaD = 0.0f, g_zdNaukaSkok = 0.0f;   // [3.58.41]
#include "regulator_wycinek.h"

static int bledy = 0, ok = 0;
static void spr(bool w, const char* co) { printf("    [%s] %s\n", w ? "OK" : "BLAD", co); if (w) ok++; else bledy++; }
static void resetZd() { zd = RegulatorZdStan(); zlecenia.clear(); logi.clear(); }

// ---------------- model kotla z eksploracji 4 (symulator.py + uruchom4) ----------------
struct Model {
  double a = 10.9, b = 0.55, Tref = 42.0, tau = 10.0, leak = 0.45, q = 3.0, k_sat = 44.0;
  double dp = 1.5, Dmax = 3.5, tau_d = 8.0, Dzm = 0.3, zakl = 0.15, szum = 0.3;
};
static double u_of(const Model& m, int k, int s) {
  double A = min(1.0, sin(std::min((double)k, 90.0) * M_PI / 180) / sin(m.k_sat * M_PI / 180));
  double D = 1 - 0.5 * cos(s * M_PI / 180);
  return (m.leak + (1 - m.leak) * A) * pow(D, m.q);
}
struct Wynik { double rms, tmax, tmin; int ruchy; double minOdstepMin; };
// krok co 5 s (jak zadanie w firmware); fizyka co 1 min; pompa 1 min ON co 21 min
static Wynik symuluj(const Model& m, int seed, double T0, int k0, bool nowy, int godzin = 12) {
  std::mt19937 rng(seed); std::normal_distribution<double> N(0, 1); std::uniform_real_distribution<double> U(-1, 1);
  resetZd(); pozycjaKlapa = k0; pozycjaSyberek = 90; trybRegSerw = nowy ? 1 : 0; g_ms = 1000;
  double T = T0, Fo = u_of(m, k0, 90), z = 0, d = 0, Dc = m.Dmax;
  double hp = m.dp / (55.0 - m.Tref), b_c = max(0.0, m.b - hp * 60.0 / 21.0);
  std::vector<double> Th; int ruchy = 0; double szumTeraz = 0; unsigned long ostRuch = 0; double minOd = 1e9;
  for (int t = 0; t < godzin * 60; t++) {
    int faza = t % 21; bool pompa = faza < 1;
    if (pompa) { d = 0; Dc = m.Dmax * (1 + m.Dzm * U(rng)); }
    else if (faza == 1) d = 0;
    else d += (Dc - d) / m.tau_d;
    szumTeraz = N(rng) * m.szum;
    // 12 tikow po 5 s w tej minucie
    for (int i = 0; i < 12; i++) {
      g_ms += 5000; g_pompa = pompa;
      temperaturaOgrzewania = (float)(T - d + szumTeraz);
      if (pompa && !nowy && i == 11) {                      // stary: srednia z fazy ON, servo() przy ON->OFF
        temperaturaOgrzewaniaSrednia = temperaturaOgrzewania;
      }
      size_t przed = zlecenia.size();
      regulatorZdarzeniowy();
      if (!nowy && faza == 1 && i == 0) servo();            // przejscie ON->OFF
      if (zlecenia.size() > przed) { ruchy++; if (ostRuch) minOd = min(minOd, (g_ms - ostRuch) / 60000.0); ostRuch = g_ms; }
    }
    // fizyka (1 min)
    z += N(rng) * m.zakl / sqrt(180.0); z = constrain(z, -0.5, 0.5);
    if (t == 6 * 60) z += 0.30;
    double u = u_of(m, pozycjaKlapa, pozycjaSyberek);
    Fo += (u - Fo) / m.tau;
    T += (m.a * Fo * (1 + z) - b_c * (T - m.Tref)) / 60.0;
    if (pompa) T -= hp * (T - m.Tref);
    Th.push_back(T);
  }
  double s2 = 0, mx = -1e9, mn = 1e9; int n = 0;
  for (size_t i = 120; i < Th.size(); i++) { double e = Th[i] - 55.0; s2 += e * e; n++; mx = max(mx, Th[i]); mn = min(mn, Th[i]); }
  return { sqrt(s2 / n), mx, mn, ruchy, minOd };
}

int main() {
  printf("  A. servo() przy trybRegSerw=0 — logika 3.58.29 bez zmian (wspolny servoKrokAuto)\n");
  {
    trybRegSerw = 0; Skok_Klapy = 33; Skok_Syberka = 10; katMaxKlapy = 36; katMinSyberka = 45;
    auto stan = [](int k, int s, float T) { pozycjaKlapa = k; pozycjaSyberek = s; temperaturaOgrzewaniaSrednia = T; zlecenia.clear(); };
    stan(180, 90, 57.0f); servo(); spr(pozycjaKlapa == 25 && zlecenia.size() == 1, "klapa 180, 57 C: -> 25");
    stan(180, 90, 59.0f); servo(); spr(pozycjaKlapa == 14, "klapa 180, 59 C (x2): -> 14");
    stan(0, 90, 56.5f); servo(); spr(pozycjaSyberek == 86 && zlecenia[0].os == "pozSyberek", "klapa 0: syberek 90 -> 86");
    stan(0, 45, 56.5f); servo(); spr(zlecenia.empty(), "klapa 0, syberek 45 (podloga): brak ruchu");
    stan(0, 45, 53.0f); servo(); spr(pozycjaSyberek == 49, "53 C: syberek 45 -> 49");
    stan(0, 90, 53.0f); servo(); spr(pozycjaKlapa == 11, "53 C, syberek 90: klapa 0 -> 11");
    stan(36, 90, 53.0f); servo(); spr(zlecenia.empty(), "klapa 36 (sufit), 53 C: brak ruchu");
    stan(20, 90, 55.5f); servo(); spr(zlecenia.empty(), "55.5 C w pasmie: brak ruchu");
    rozpalanieSerwaBlokadaDymu = true; rozpalanieSerwaDostepne = true;
    stan(0, 90, 53.0f); servo(); spr(zlecenia.empty(), "blokada dymu po Rozpalaniu: otwieranie zablokowane");
    stan(20, 90, 57.0f); servo(); spr(pozycjaKlapa == 9, "blokada dymu: zamykanie dozwolone (20 -> 9)");
    rozpalanieSerwaBlokadaDymu = false; rozpalanieSerwaDostepne = false;
    trybRegSerw = 1; stan(180, 90, 60.0f); servo(); spr(zlecenia.empty(), "trybRegSerw=1: servo() nie rusza serwami");
    trybRegSerw = 0; TrybSerwa = 2; stan(180, 90, 60.0f); servo(); spr(zlecenia.empty(), "TrybSerwa RECZNY: servo() nic"); TrybSerwa = 1;
  }

  printf("  B. regulator zdarzeniowy — bramki i odstep (sygnal syntetyczny, bez modelu)\n");
  {
    auto minuty = [](int ile, float T, bool pompaCoCykl) {
      for (int t = 0; t < ile; t++) for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = pompaCoCykl && (t % 21 == 0); temperaturaOgrzewania = T; regulatorZdarzeniowy(); }
    };
    trybRegSerw = 1; pozycjaKlapa = 36; pozycjaSyberek = 90; resetZd(); g_ms = 1000;
    minuty(40, 59.0f, false);
    spr(zlecenia.size() == 3 && zlecenia[0].do_ == 14 && zlecenia[1].do_ == 0 && zlecenia[2].os == "pozSyberek" && zlecenia[2].do_ == 82,
        "59 C stale (odchyl 4 > 3 -> x2): 40 min -> 3 ruchy (klapa 36 -> 14 -> 0, syberek 90 -> 82)");
    spr(zlecenia.size() == 3 && (zlecenia[1].ms - zlecenia[0].ms) >= 15UL * 60000UL && (zlecenia[2].ms - zlecenia[1].ms) >= 15UL * 60000UL, "odstepy miedzy ruchami >= 15 min");
    resetZd(); pozycjaKlapa = 36; minuty(14, 58.0f, false); spr(zlecenia.size() == 1 && zlecenia[0].do_ == 25, "58 C (odchyl 3, nie > 3): krok x1 -> 25, drugi dopiero po 15 min");
    resetZd(); pozycjaKlapa = 36; minuty(40, 55.0f, false); spr(zlecenia.empty(), "55 C stale: brak ruchow");
    resetZd(); pozycjaKlapa = 36;
    // trend: 54.0 rosnie 2 K/h -> po 30 min T=55, pred = 56 > 56? (hist 1) -> dopiero gdy pred > 56
    for (int t = 0; t < 60; t++) for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = false; temperaturaOgrzewania = 54.0f + 2.0f * t / 60.0f; regulatorZdarzeniowy(); }
    spr(!zlecenia.empty() && zlecenia[0].ms < g_ms - 10UL * 60000UL && zlecenia[0].z == 36 && zlecenia[0].do_ == 25,
        "54 C rosnie 2 K/h: zamyka z WYPRZEDZENIEM (zanim T przekroczy 56), jeden krok 36 -> 25");
    // odczyt bledny -> brak ruchu
    resetZd(); pozycjaKlapa = 36; minuty(40, -1.0f, false); spr(zlecenia.empty() && zd.n == 0, "czujnik -1: brak pomiarow i ruchow");
    resetZd(); pozycjaKlapa = 36; minuty(40, 127.0f, false); spr(zlecenia.empty(), "czujnik 127 C: ignorowany");
    // alarm / Rozpalanie / RECZNY / zadana 0 / trybRegSerw 0
    resetZd(); pozycjaKlapa = 36; g_alarm = true; minuty(40, 60.0f, false); spr(zlecenia.empty(), "alarm: brak ruchow"); g_alarm = false;
    resetZd(); pozycjaKlapa = 36; g_rozpalanie = true; minuty(40, 60.0f, false); spr(zlecenia.empty(), "Rozpalanie: brak ruchow"); g_rozpalanie = false;
    resetZd(); pozycjaKlapa = 36; TrybSerwa = 2; minuty(40, 60.0f, false); spr(zlecenia.empty(), "RECZNY: brak ruchow"); TrybSerwa = 1;
    resetZd(); pozycjaKlapa = 36; temperatura_zadana_serwo = 0; minuty(40, 60.0f, false); spr(zlecenia.empty(), "zadana 0 (nieustawiona): brak ruchow"); temperatura_zadana_serwo = 55;
    resetZd(); pozycjaKlapa = 36; trybRegSerw = 0; minuty(40, 60.0f, false); spr(zlecenia.empty() && zd.n == 0, "trybRegSerw=0: regulator spi, stan czysty"); trybRegSerw = 1;
    // otwieranie: 52 C stale, klapa 0 syberek 45 -> syberek w gore (x2 = 8), potem klapa
    resetZd(); pozycjaKlapa = 0; pozycjaSyberek = 45; minuty(100, 51.0f, false);
    spr(zlecenia.size() >= 3 && zlecenia[0].os == "pozSyberek" && zlecenia[0].do_ == 53, "51 C: otwiera syberek 45 -> 53 (x2), kolejne co 15 min");
    bool kolejnosc = true; for (size_t i = 1; i < zlecenia.size(); i++) if (zlecenia[i].ms - zlecenia[i - 1].ms < 15UL * 60000UL) kolejnosc = false;
    spr(kolejnosc, "wszystkie odstepy >= minOdstepServo");
    // minOdstepServo 5 -> czesciej
    resetZd(); pozycjaKlapa = 0; pozycjaSyberek = 45; minOdstepServo = 5; minuty(40, 52.0f, false); spr(zlecenia.size() >= 6, "minOdstepServo 5: >= 6 ruchow w 40 min"); minOdstepServo = 15;
    // wyprzedzenie 0 = bez przewidywania: trend nie wyzwala
    resetZd(); pozycjaKlapa = 36; pozycjaSyberek = 90; wyprzedzenieServo = 0;
    for (int t = 0; t < 45; t++) for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = false; temperaturaOgrzewania = 54.0f + 2.0f * t / 60.0f; regulatorZdarzeniowy(); }
    spr(zlecenia.empty(), "wyprzedzenie 0, T 54 -> 55.5: brak ruchu (bez przewidywania)"); wyprzedzenieServo = 30;
  }

  printf("  C. korekta artefaktu czujnika — uczenie D i skorygowany odczyt\n");
  {
    resetZd(); pozycjaKlapa = 36; pozycjaSyberek = 90; g_ms = 1000; TrybSerwa = 2;   // RECZNY: tylko pomiar, bez ruchow
    // prawdziwa T = 55 stale; odczyt spada o 3.5 K miedzy impulsami (tau 8), pompa 1 min co 21
    double d = 0;
    for (int t = 0; t < 21 * 8; t++) {
      int faza = t % 21; bool pompa = faza < 1;
      if (pompa || faza == 1) d = 0; else d += (3.5 - d) / 8.0;
      for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = pompa; temperaturaOgrzewania = (float)(55.0 - d); regulatorZdarzeniowy(); }
    }
    char b[200];
    snprintf(b, sizeof b, "po 8 cyklach: D nauczone %.2f °C (prawda 3.5, start 1.0 [3.58.40], nauka 0.25)", (double)zd.D); spr(fabs(zd.D - 3.5) < 0.4, b);
    snprintf(b, sizeof b, "skorygowany odczyt %.2f C przy surowym %.2f (prawda 55.0)", (double)zd.Tkor, (double)temperaturaOgrzewania); spr(fabs(zd.Tkor - 55.0) < 0.5, b);
    snprintf(b, sizeof b, "nachylenie z korekta %.2f K/h (bez korekty bylaby pila -10 K/h)", (double)zd.v); spr(fabs(zd.v) < 1.0, b);
    spr(zlecenia.empty(), "RECZNY: regulator mierzy, ale nie rusza");
    // [3.58.40] stale i realny artefakt z pomiarow (mediana 0,8 °C): po restarcie fantom < 0,3 °C od razu, po 4 impulsach D ~0,8
    spr(fabs(ZD_D_START - 1.0f) < 1e-6 && fabs(ZD_UCZ - 0.25f) < 1e-6, "[3.58.40] ZD_D_START 1,0 °C, ZD_UCZ 0,25");
    resetZd(); pozycjaKlapa = 36; pozycjaSyberek = 90; g_ms = 1000; d = 0; float maxFantom = 0; int cykl = 0; float Dpo4 = -1;
    for (int t = 0; t < 21 * 8; t++) {
      int faza = t % 21; bool pompa = faza < 1;
      if (pompa || faza == 1) d = 0; else d += (0.8 - d) / 8.0;
      for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = pompa; temperaturaOgrzewania = (float)(55.0 - d); regulatorZdarzeniowy(); }
      if (!pompa && faza > 2 && !isnan(zd.Tkor) && t < 21) maxFantom = max(maxFantom, fabsf(zd.Tkor - 55.0f));
      if (faza == 20) { cykl++; if (cykl == 4) Dpo4 = zd.D; }
    }
    snprintf(b, sizeof b, "[3.58.40] prawdziwy artefakt 0,8 °C: fantom w 1. cyklu po restarcie %.2f °C (< 0,3; z D_START 3,0 bylo ~2,2), D po 4 impulsach %.2f, po 8: %.2f", (double)maxFantom, (double)Dpo4, (double)zd.D);
    spr(maxFantom < 0.3f && fabs(Dpo4 - 0.8) < 0.15 && fabs(zd.D - 0.8) < 0.1, b);
    // [3.58.41] po nauce: znacznik + D + surowy skok do telemetrii (skok = 0,8 * (1 - e^(-19/8)) ~ 0,73)
    snprintf(b, sizeof b, "[3.58.41] po nauce g_zdNaukaOdProbki=1, g_zdNaukaD=%.2f (= zd.D %.2f), g_zdNaukaSkok=%.2f (0,6-0,85)", (double)g_zdNaukaD, (double)zd.D, (double)g_zdNaukaSkok);
    spr(g_zdNaukaOdProbki && fabs(g_zdNaukaD - zd.D) < 1e-6 && g_zdNaukaSkok > 0.6f && g_zdNaukaSkok < 0.85f, b);
    { const float Dn = g_zdNaukaD, Sk = g_zdNaukaSkok; zdBocznyZapisz(900); const ZdProbkaBoczna& n1 = g_zdBoczny[900 % ZD_BOCZNY_N];
      spr((n1.flagi & 8) && n1.dX100 == (int16_t)lroundf(Dn * 100.0f) && n1.skokX10 == (int16_t)lroundf(Sk * 10.0f) && !g_zdNaukaOdProbki, "[3.58.41] zdBocznyZapisz po nauce: bit3, dX100 = round(D*100), skokX10 = round(skok*10), flaga wyzerowana");
      spr((n1.flagi & 1) && n1.vX10 == (int16_t)lroundf(zd.v * 10.0f), "[3.58.41] zdBocznyZapisz: vX10 = round(v*10) razem z bitem wartosci");
      zdBocznyZapisz(901); const ZdProbkaBoczna& n2 = g_zdBoczny[901 % ZD_BOCZNY_N];
      spr(!(n2.flagi & 8) && n2.dX100 == INT16_MIN && n2.skokX10 == INT16_MIN, "[3.58.41] nastepna probka: bez bitu nauki, dX100/skokX10 = brak"); }
    TrybSerwa = 1;
    // pompa ciagle ON (Kopciuch): brak poprawki
    resetZd(); for (int t = 0; t < 30; t++) for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = true; temperaturaOgrzewania = 55.0f; regulatorZdarzeniowy(); }
    spr(fabs(zd.Tkor - 55.0f) < 0.01 && zd.tauMin == 0.0f, "pompa ciagle ON: odczyt swiezy, poprawka 0");
    spr(!g_zdNaukaOdProbki, "[3.58.41] pompa ciagle ON: bez nauki -> bez znacznika zd_d");
  }

  printf("  D. model kotla (eksploracja 4, artefakt 3.5 K, impuls 1.5 K): nowy vs stary, 6 losowan x 2 scenariusze\n");
  {
    TrybSerwa = 1; trybRegSerw = 1; minOdstepServo = 15; wyprzedzenieServo = 30;
    double sumN = 0, sumS = 0, mxN = 0, mxS = 0, minOd = 1e9; int ruN = 0, ruS = 0, n = 0;
    for (int sc = 0; sc < 2; sc++) for (int seed = 0; seed < 6; seed++) {
      Model m; if (sc == 1) { m.zakl = 0.30; m.szum = 0.7; }
      Wynik wn = symuluj(m, seed, 50.0, 180, true), ws = symuluj(m, seed, 50.0, 180, false);
      sumN += wn.rms; sumS += ws.rms; mxN = max(mxN, wn.tmax); mxS = max(mxS, ws.tmax); ruN += wn.ruchy; ruS += ws.ruchy; n++;
      minOd = min(minOd, wn.minOdstepMin);
    }
    char b[240];
    snprintf(b, sizeof b, "NOWY: RMS %.2f, max %.1f C, %.0f ruchow/12 h | STARY: RMS %.2f, max %.1f C, %.0f ruchow", sumN / n, mxN, (double)ruN / n, sumS / n, mxS, (double)ruS / n);
    spr(sumN / n < sumS / n * 0.75 && mxN < 60.0, b);
    snprintf(b, sizeof b, "najmniejszy odstep miedzy ruchami w symulacji: %.1f min (>= 15)", minOd); spr(minOd >= 15.0 - 1e-6, b);
    Model m2; m2.a = 19.6; Wynik w2 = symuluj(m2, 1, 50.0, 180, true);
    snprintf(b, sizeof b, "moc +80 %%: RMS %.2f, max %.1f", w2.rms, w2.tmax); spr(w2.rms < 1.3 && w2.tmax < 60.0, b);
    Model m3; Wynik w3 = symuluj(m3, 2, 62.0, 0, true);
    snprintf(b, sizeof b, "start przegrzany 62 C, klapa 0: RMS %.2f, max po 2 h %.1f", w3.rms, w3.tmax); spr(w3.rms < 1.5, b);
    Model m4; m4.Dmax = 0.0; Wynik w4 = symuluj(m4, 3, 50.0, 180, true);
    snprintf(b, sizeof b, "czujnik bez artefaktu (w kotle): RMS %.2f — korekta nie szkodzi", w4.rms); spr(w4.rms < 1.3, b);
    Model m5; m5.Dmax = 5.0; Wynik w5 = symuluj(m5, 4, 50.0, 180, true);
    snprintf(b, sizeof b, "artefakt 5 K: RMS %.2f", w5.rms); spr(w5.rms < 1.5, b);
    Model m6; Wynik w6 = symuluj(m6, 5, 30.0, 180, true);
    snprintf(b, sizeof b, "rozpalanie od 30 C: max %.1f (bez przestrzelenia > 58)", w6.tmax); spr(w6.tmax < 58.0, b);
    spr(!logi.empty() && logi[0].find("tag=SERWO-ZD") == 0 && logi[0].find("pred=") != std::string::npos, "log ruchu: tag=SERWO-ZD ... pred= ... D=");
    printf("      przyklad logu: %s\n", logi[0].c_str());
    printf("      JSON: %s\n", regulatorZdarzeniowyJson().c_str());
    printf("      Telegram: %s", regulatorZdarzeniowyTelegram().c_str());
    String js = regulatorZdarzeniowyJson();
    spr(js.s.find("\"tryb\":1") != std::string::npos && js.s.find("\"pred\":") != std::string::npos && js.s.find("nan") == std::string::npos, "JSON diagnostyki poprawny (bez nan)");
    // [3.58.33] boczny ring: po symulacji regulator ruszal (flaga ustawiona) i ma estymate
    spr(g_zdRuchOdProbki == true, "po ruchu regulatora g_zdRuchOdProbki = true");
    zdBocznyZapisz(1000);
    const ZdProbkaBoczna& b1 = g_zdBoczny[1000 % ZD_BOCZNY_N];
    spr(b1.seq == 1000 && (b1.flagi & 1) && (b1.flagi & 2) && b1.tfX10 == (int16_t)lroundf(zd.Tf * 10.0f) && b1.predX10 == (int16_t)lroundf(zd.Tpred * 10.0f) && b1.tkorX10 == (int16_t)lroundf(zd.Tkor * 10.0f), "zdBocznyZapisz: seq, wartosci x10 (tkor/tf/pred) i bit ruchu");
    spr(g_zdRuchOdProbki == false, "zdBocznyZapisz zeruje flage ruchu");
    zdBocznyZapisz(1001);
    spr(g_zdBoczny[1001 % ZD_BOCZNY_N].flagi == 1, "nastepna probka bez ruchu: tylko bit wartosci");
    spr(g_zdBoczny[1001 % ZD_BOCZNY_N].vX10 == (int16_t)lroundf(zd.v * 10.0f) && g_zdBoczny[1001 % ZD_BOCZNY_N].vX10 != INT16_MIN, "[3.58.41] vX10 w kazdej probce z wartosciami");
    spr(!(g_zdBoczny[1000 % ZD_BOCZNY_N].flagi & 4) && g_zdBoczny[1000 % ZD_BOCZNY_N].uProc == 255, "[3.58.37] tryb 1: bez bitu u, uProc 255 (zd_u nie trafia do rekordu)");
    trybRegSerw = 0; zdBocznyZapisz(1002); trybRegSerw = 1;
    spr(g_zdBoczny[1002 % ZD_BOCZNY_N].flagi == 0 && g_zdBoczny[1002 % ZD_BOCZNY_N].seq == 1002, "trybRegSerw=0: brak wartosci (flagi 0)");
    { float tf = zd.Tf, tp = zd.Tpred; zd.Tpred = NAN; zdBocznyZapisz(1003); spr((g_zdBoczny[1003 % ZD_BOCZNY_N].flagi & 1) && g_zdBoczny[1003 % ZD_BOCZNY_N].predX10 == INT16_MIN, "pred NaN -> INT16_MIN (pole pominiete w JSON)"); zd.Tf = tf; zd.Tpred = tp; }
    spr(g_muxWejscia == 0, "portENTER/EXIT_CRITICAL sparowane");
  }
  printf("  WYNIK: %d OK, %d bledow\n", ok, bledy);
  return bledy ? 1 : 0;
}
