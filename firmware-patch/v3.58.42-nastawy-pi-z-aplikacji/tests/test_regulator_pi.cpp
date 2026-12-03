// Test PC regulatora PI na powietrzu 3.58.34 (trybRegSerw = 2; wycinek 1:1 z main_centrala.cpp) na modelu kotla
// z eksploracji 5 (dopasowanym do nocy 01/02.12: a 15, b 0,6, zar rozpala sie 35 min / gasnie 4 min, przeciek 0,3).
// [3.58.39] czujnik w modelu jak zmierzony z 7000 rekordow 26.11–03.12: rozdzielczosc 0,25 °C, szum bialy 0,08 K (bylo 0,3 K),
// odbior ciepla przez pompe hp 0,05 (bylo 0,10; z 73 impulsow pompy: Tkor 3 min po minus 1 min przed = -0,1 ±0,95 K).
// Sekcja D: zmiany 3.58.39 (trend od 10 probek skalowany n/31, EMA 0,4, horyzont ~ powietrze w PI, pole "wyprz").
// Sprawdza: geometrie odwrotna, start u z pozycji serw, progi/odstep/jedno serwo na minute, zakres roboczy i interlock,
// bramki, anty-windup, servo() nieaktywne przy 2, JSON "u", Telegram, boczny ring; jakosc PI vs tryb 1 (8 h x 6 losowan x 2 scen.).
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <cstring>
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

// ---------------- model kotla z eksploracji 5 (narzedzia/symulator-serw/eksploracja5.py, czesc C) ----------------
struct Piec { double a = 15.0, b = 0.6, Tref = 40.0, tau_up = 35.0, tau_dn = 4.0, leak = 0.3, q = 3.0, hp = 0.05; double skala = 100.0 / 180.0; };   // [3.58.39] hp 0,10 -> 0,05 (pomiar)
static double u_of(const Piec& p, int k, int s) {
  double A = min(1.0, 161.0 * sin(min((double)k * p.skala, 90.0) * M_PI / 180) / 112.0);   // skala 100/180: kat klapy = kat serwa·100/180 (jak w firmware)
  double D = 1 - 0.5 * cos(min((double)s, 90.0) * M_PI / 180);
  return (p.leak + (1 - p.leak) * A) * pow(D, p.q);
}
struct Wynik { double rms, p2, tmax, tmin; int ruchy; double minOdstepMin; bool zakresOk, interlockOk, jednoNaMinute; };
// krok co 5 s (jak zadanie w firmware); fizyka co 1 min; pompa 2 min ON co 21 min; artefakt czujnika 2 K (tau 8)
static Wynik symuluj(const Piec& p, int seed, int tryb, bool dolozenie, int godzin = 8) {
  std::mt19937 rng(seed); std::normal_distribution<double> N(0, 1); std::uniform_real_distribution<double> U(-1, 1);
  resetZd(); trybRegSerw = (byte)tryb; g_ms = 1000;
  pozycjaKlapa = dolozenie ? katMaxKlapy : 30; pozycjaSyberek = 90;
  double T = dolozenie ? 47.0 : 54.0, E = u_of(p, pozycjaKlapa, 90), d = 0, Dc = 2.0, zakl = 0;
  std::vector<double> Th; int ruchy = 0; unsigned long ostRuch = 0; double minOd = 1e9;
  bool zakresOk = true, interlockOk = true, jedno = true;
  for (int t = 0; t < godzin * 60; t++) {
    double z;
    if (dolozenie) z = t < 360 ? 1.35 * exp(-t / 300.0) + 0.35 : 0.35 + 1.35 * exp(-(t - 360) / 300.0);
    else { zakl += N(rng) * 0.02 - zakl / 60.0; z = 1.0 + max(-0.4, min(0.4, zakl)); }
    int faza = t % 21; bool pompa = faza < 2;
    if (pompa) { d = 0; Dc = 2.0 * (1 + 0.3 * U(rng)); }
    else if (faza == 2) d = 0;
    else d += (Dc - d) / 8.0;
    double Tm = round((T - d + N(rng) * 0.08) * 4) / 4;   // [3.58.39] czujnik: szum 0,08 K + rozdzielczosc 0,25 (pomiar z eksportow)
    size_t przed = zlecenia.size();
    for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = pompa; temperaturaOgrzewania = (float)Tm; regulatorZdarzeniowy(); }
    if (zlecenia.size() > przed) {
      if (zlecenia.size() - przed > 1) jedno = false;
      const Zlecenie& zl = zlecenia.back();
      if (zl.os == "pozKlapa") { if (zl.do_ < 0 || zl.do_ > (int)katMaxKlapy) zakresOk = false; if (pozycjaSyberek != 90) interlockOk = false; }
      else { if (zl.do_ < (int)katMinSyberka || zl.do_ > 90) zakresOk = false; if (pozycjaKlapa != 0) interlockOk = false; }
      ruchy++; if (ostRuch) minOd = min(minOd, (g_ms - ostRuch) / 60000.0); ostRuch = g_ms;
    }
    Th.push_back(T);
    double u = u_of(p, pozycjaKlapa, pozycjaSyberek);
    E += (u - E) / (u > E ? p.tau_up : p.tau_dn);
    T += (p.a * E * z - p.b * (T - p.Tref)) / 60.0;
    if (pompa) T -= p.hp * (T - p.Tref) / 2.0;
  }
  double s2 = 0, mx = -1e9, mn = 1e9; int n = 0, w2 = 0;
  for (size_t i = 60; i < Th.size(); i++) { double e = Th[i] - 55.0; s2 += e * e; n++; mx = max(mx, Th[i]); mn = min(mn, Th[i]); if (fabs(e) <= 2.0) w2++; }
  return { sqrt(s2 / n), 100.0 * w2 / n, mx, mn, ruchy, minOd, zakresOk, interlockOk, jedno };
}

int main() {
  char b[300];
  printf("  A. geometria: zdPiMapuj odwrotna do zdPiUzPozycji, zakres roboczy\n");
  {
    katMaxKlapy = 72; katMinSyberka = 45;
    bool ok1 = true, ok2 = true; double maxBlad = 0;
    for (int k = 0; k <= 72; k += 3) { int kk, ss; float u = zdPiUzPozycji(k, 90); zdPiMapuj(u, 72, 45, kk, ss); if (abs(kk - k) > 1 || ss != 90) ok1 = false; maxBlad = max(maxBlad, (double)abs(kk - k)); }
    for (int s = 45; s <= 90; s += 3) { int kk, ss; float u = zdPiUzPozycji(0, s); zdPiMapuj(u, 72, 45, kk, ss); if (abs(ss - s) > 1 || kk != 0) ok2 = false; maxBlad = max(maxBlad, (double)abs(ss - s)); }
    snprintf(b, sizeof b, "klapa 0..72 przy syberku 90: u -> klapa z bledem <= 1 stopien (maks %.0f)", maxBlad); spr(ok1, b);
    spr(ok2, "syberek 45..90 przy klapie 0: u -> syberek z bledem <= 1 stopien");
    int kk, ss; zdPiMapuj(0.0f, 72, 45, kk, ss); spr(kk == 0 && ss == 45, "u = 0 -> klapa 0, syberek 45 (podloga katMinSyberka)");
    zdPiMapuj(1.0f, 72, 45, kk, ss); spr(kk == 72 && ss == 90, "u = 1 -> klapa 72 (sufit katMaxKlapy), syberek 90");
    zdPiMapuj(0.30f, 72, 45, kk, ss); spr(kk == 0 && ss == 90, "u = przeciek 0,30 -> klapa 0, syberek 90 (granica klapa/syberek)");
    zdPiMapuj(0.60f, 72, 45, kk, ss); spr(kk > 0 && kk < 72 && ss == 90, "u = 0,60 -> klapa posrednia, syberek 90");
    zdPiMapuj(0.20f, 72, 45, kk, ss); spr(kk == 0 && ss > 45 && ss < 90, "u = 0,20 -> klapa 0, syberek posredni");
    snprintf(b, sizeof b, "u przy klapie 180 (po Rozpalaniu) = %.2f -> obciete do u(katMax) = %.2f", (double)zdPiUzPozycji(180, 90), (double)zdPiUmax(72)); spr(zdPiUzPozycji(180, 90) >= zdPiUmax(72), b);
    spr(fabs(zdPiUmin(45) - zdPiUzPozycji(0, 45)) < 1e-6 && fabs(zdPiUmax(72) - zdPiUzPozycji(72, 90)) < 1e-6, "zdPiUmin/zdPiUmax = u skrajnych pozycji");
  }

  printf("  B. tryb 2 — start, progi, odstep, jedno serwo na minute, bramki (sygnal syntetyczny)\n");
  {
    auto minuty = [](int ile, float T) { for (int t = 0; t < ile; t++) for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = false; temperaturaOgrzewania = T; regulatorZdarzeniowy(); } };
    trybRegSerw = 2; TrybSerwa = 1; temperatura_zadana_serwo = 55; wyprzedzenieServo = 10; katMaxKlapy = 72; katMinSyberka = 45;
    resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_ms = 1000;
    minuty(1, 55.0f);
    snprintf(b, sizeof b, "po 1. minucie u startuje z pozycji serw: u = %.3f (= u(40, 90) %.3f)", (double)zd.u, (double)zdPiUzPozycji(40, 90)); spr(fabs(zd.u - zdPiUzPozycji(40, 90)) < 1e-6 && zlecenia.empty(), b);
    minuty(60, 55.0f); spr(zlecenia.empty() && fabs(zd.u - zdPiUzPozycji(40, 90)) < 1e-6, "55 C stale (e = 0): u stoi, brak ruchow");
    // za goraco: 58 C stale -> u maleje o KI*3 = 0,012/min; klapa 40 -> domyka, potem syberek
    minuty(90, 58.0f);
    bool malejaco = true; for (size_t i = 1; i < zlecenia.size(); i++) if (zlecenia[i].do_ + (zlecenia[i].os == "pozSyberek" ? 0 : 0) > zlecenia[i - 1].do_ && zlecenia[i].os == zlecenia[i - 1].os) malejaco = false;
    snprintf(b, sizeof b, "58 C stale 90 min: %zu ruchow w dol (pierwszy %s %d -> %d), klapa na koncu %d, syberek %d", zlecenia.size(), zlecenia.empty() ? "-" : zlecenia[0].os.c_str(), zlecenia.empty() ? 0 : zlecenia[0].z, zlecenia.empty() ? 0 : zlecenia[0].do_, pozycjaKlapa, pozycjaSyberek);
    spr(zlecenia.size() >= 4 && malejaco && zlecenia[0].os == "pozKlapa" && zlecenia[0].do_ < 40 && pozycjaKlapa == 0 && pozycjaSyberek < 90, b);
    bool odst = true; for (size_t i = 1; i < zlecenia.size(); i++) if (zlecenia[i].ms - zlecenia[i - 1].ms < 5UL * 60000UL) odst = false;
    spr(odst, "odstepy miedzy ruchami >= 5 min (ZD_PI_ODSTEP_MIN)");
    bool progi = true; for (auto& z : zlecenia) { int roznica = abs(z.do_ - z.z); if (z.os == "pozKlapa" ? (roznica < 5 && z.do_ != 0 && z.do_ != 72) : (roznica < 8 && z.do_ != 45 && z.do_ != 90)) progi = false; }
    spr(progi, "kazdy ruch >= 5 stopni klapy / 8 stopni syberka (albo do granicy)");
    bool kolej = true; for (auto& z : zlecenia) if (z.os == "pozSyberek" && z.ms < zlecenia[0].ms) kolej = false;
    bool syberekPoKlapie0 = true; for (auto& z : zlecenia) if (z.os == "pozSyberek" && z.ms <= zlecenia[0].ms) syberekPoKlapie0 = false;
    spr(kolej && syberekPoKlapie0, "domykanie: najpierw klapa do 0, dopiero potem syberek");
    minuty(300, 58.0f);
    snprintf(b, sizeof b, "58 C przez kolejne 5 h: u zatrzymane na dole %.3f = u(0,45) %.3f (anty-windup, nie ucieka ponizej)", (double)zd.u, (double)zdPiUmin(45));
    spr(fabs(zd.u - zdPiUmin(45)) < 2e-4 && pozycjaKlapa == 0 && pozycjaSyberek == 45, b);
    // anty-windup: po 5 h przegrzania powrot do 52 C -> otwieranie zaczyna sie szybko (bez odkrecania calki)
    zlecenia.clear(); minuty(30, 52.0f);
    snprintf(b, sizeof b, "po przejsciu na 52 C: pierwszy ruch w gore po %.0f min (bez windupu), %s %d -> %d", zlecenia.empty() ? -1.0 : (zlecenia[0].ms - (g_ms - 30UL * 60000UL)) / 60000.0, zlecenia.empty() ? "-" : zlecenia[0].os.c_str(), zlecenia.empty() ? 0 : zlecenia[0].z, zlecenia.empty() ? 0 : zlecenia[0].do_);
    spr(!zlecenia.empty() && zlecenia[0].os == "pozSyberek" && zlecenia[0].do_ > 45 && (zlecenia[0].ms - (g_ms - 30UL * 60000UL)) <= 15UL * 60000UL, b);
    minuty(240, 52.0f); spr(pozycjaKlapa == 72 && pozycjaSyberek == 90 && fabs(zd.u - zdPiUmax(72)) < 2e-4, "52 C 4 h: otwarte do konca (syberek 90, klapa 72 = katMaxKlapy), u = u(72,90)");
    // bramki
    resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_alarm = true; minuty(60, 60.0f); spr(zlecenia.empty(), "alarm: brak ruchow"); g_alarm = false;
    resetZd(); pozycjaKlapa = 40; g_rozpalanie = true; minuty(60, 60.0f); spr(zlecenia.empty(), "Rozpalanie: brak ruchow"); g_rozpalanie = false;
    resetZd(); pozycjaKlapa = 40; TrybSerwa = 2; minuty(60, 60.0f); spr(zlecenia.empty(), "RECZNY: brak ruchow"); TrybSerwa = 1;
    resetZd(); pozycjaKlapa = 40; temperatura_zadana_serwo = 0; minuty(60, 60.0f); spr(zlecenia.empty(), "zadana 0: brak ruchow"); temperatura_zadana_serwo = 55;
    resetZd(); pozycjaKlapa = 40; minuty(60, -1.0f); spr(zlecenia.empty() && zd.n == 0, "czujnik -1: brak pomiarow i ruchow");
    resetZd(); pozycjaKlapa = 0; pozycjaSyberek = 45; rozpalanieSerwaBlokadaDymu = true; rozpalanieSerwaDostepne = true; minuty(60, 50.0f); spr(zlecenia.empty(), "blokada dymu po Rozpalaniu: otwieranie zablokowane");
    resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; minuty(60, 60.0f); spr(!zlecenia.empty() && zlecenia[0].os == "pozKlapa" && zlecenia[0].do_ < 40, "blokada dymu: domykanie dozwolone"); rozpalanieSerwaBlokadaDymu = false; rozpalanieSerwaDostepne = false;
    resetZd(); pozycjaKlapa = 40; ruchKlapy.aktywny = true; minuty(60, 60.0f); spr(zlecenia.empty(), "serwo w ruchu (ruchKlapy.aktywny): nie zleca nowego"); ruchKlapy.aktywny = false;
    // servo() (tryb 0) nie rusza przy 2
    pozycjaKlapa = 180; pozycjaSyberek = 90; temperaturaOgrzewaniaSrednia = 60.0f; zlecenia.clear(); servo(); spr(zlecenia.empty(), "trybRegSerw=2: servo() nie rusza serwami");
    // przelaczenie 2 -> 1 -> 2: u startuje od nowa z pozycji
    resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; minuty(30, 58.0f); float uPo = zd.u; trybRegSerw = 1; minuty(2, 58.0f); spr(zd.u < 0.0f && zd.n > 0, "przelaczenie 2 -> 1: u skasowane, tor pomiarowy (n) zachowany");
    trybRegSerw = 2; int kTeraz = pozycjaKlapa; minuty(1, 58.0f); spr(zd.u >= 0.0f && fabs(zd.u - zdPiUzPozycji(kTeraz, pozycjaSyberek)) < 0.02 && uPo < 1.0f, "przelaczenie 1 -> 2: u znow z biezacych pozycji serw");
    trybRegSerw = 0; minuty(2, 58.0f); spr(zd.n == 0 && zd.u < 0.0f, "trybRegSerw=0: stan czysty (n 0, u -1)"); trybRegSerw = 2;
    // JSON / Telegram / boczny ring
    resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; minuty(5, 55.0f);
    String js = regulatorZdarzeniowyJson(); printf("      JSON: %s\n", js.c_str());
    spr(js.s.find("\"tryb\":2") != std::string::npos && js.s.find("\"u\":") != std::string::npos && js.s.find("nan") == std::string::npos, "JSON: tryb 2 i pole \"u\" (powietrze %), bez nan");
    String tg = regulatorZdarzeniowyTelegram(); printf("      Telegram: %s", tg.c_str());
    spr(tg.s.find("PI na powietrzu") != std::string::npos && tg.s.find("%") != std::string::npos, "Telegram /status: 'PI na powietrzu NN %'");
    trybRegSerw = 1; String js1 = regulatorZdarzeniowyJson(); spr(js1.s.find("\"u\":") == std::string::npos, "tryb 1: JSON bez pola \"u\" (jak 3.58.33)"); trybRegSerw = 2;
    g_zdRuchOdProbki = false; zdBocznyZapisz(500); spr((g_zdBoczny[500 % ZD_BOCZNY_N].flagi & 1) && g_zdBoczny[500 % ZD_BOCZNY_N].tfX10 == (int16_t)lroundf(zd.Tf * 10.0f), "zdBocznyZapisz w trybie 2: wartosci zd_* do wykresu");
    // [3.58.37] powietrze PI do wykresu
    spr((g_zdBoczny[500 % ZD_BOCZNY_N].flagi & 4) && g_zdBoczny[500 % ZD_BOCZNY_N].uProc == (uint8_t)lroundf(zd.u * 100.0f) && g_zdBoczny[500 % ZD_BOCZNY_N].uProc <= 100, "[3.58.37] zdBocznyZapisz w trybie 2: bit2 + uProc = round(u*100)");
    { float u0 = zd.u; zd.u = 1.0f; zdBocznyZapisz(501); spr((g_zdBoczny[501 % ZD_BOCZNY_N].flagi & 4) && g_zdBoczny[501 % ZD_BOCZNY_N].uProc == 100, "[3.58.37] u=1.0 -> uProc 100");
      zd.u = 0.0f; zdBocznyZapisz(502); spr((g_zdBoczny[502 % ZD_BOCZNY_N].flagi & 4) && g_zdBoczny[502 % ZD_BOCZNY_N].uProc == 0, "[3.58.37] u=0.0 -> uProc 0 (bit ustawiony, zero to tez wartosc)");
      zd.u = -1.0f; zdBocznyZapisz(503); spr(!(g_zdBoczny[503 % ZD_BOCZNY_N].flagi & 4) && g_zdBoczny[503 % ZD_BOCZNY_N].uProc == 255, "[3.58.37] u=-1 (niezainicjowane) -> bez bitu, uProc 255");
      zd.u = 0.5f; trybRegSerw = 1; zdBocznyZapisz(504); trybRegSerw = 2; spr(!(g_zdBoczny[504 % ZD_BOCZNY_N].flagi & 4), "[3.58.37] tryb 1: bez bitu u (pole zd_u tylko w PI)");
      zd.u = u0; }
    spr(g_muxWejscia == 0, "portENTER/EXIT_CRITICAL sparowane");
  }

  printf("  C. model kotla z eksploracji 5: PI (tryb 2) vs zdarzeniowy (tryb 1), 8 h, 6 losowan x 2 scenariusze\n");
  {
    TrybSerwa = 1; minOdstepServo = 15; wyprzedzenieServo = 10; Histereza_Serwo = 1; Skok_Klapy = 33; Skok_Syberka = 10; Odchyl_Temp = 3; Mnoznik = 2; katMaxKlapy = 72; katMinSyberka = 45;
    double rmsPI = 0, rms1 = 0, p2PI = 0, p21 = 0, mxPI = 0, mx1 = 0, minOd = 1e9; int ruPI = 0, ru1 = 0, n = 0; bool zakres = true, inter = true, jedno = true;
    for (int sc = 0; sc < 2; sc++) for (int seed = 0; seed < 6; seed++) {
      Piec p;
      Wynik wp = symuluj(p, seed, 2, sc == 0);
      wyprzedzenieServo = 20; Wynik w1 = symuluj(p, seed, 1, sc == 0); wyprzedzenieServo = 10;   // tryb 1 z nastawami uzytkownika (W 20)
      rmsPI += wp.rms; rms1 += w1.rms; p2PI += wp.p2; p21 += w1.p2; mxPI = max(mxPI, wp.tmax); mx1 = max(mx1, w1.tmax); ruPI += wp.ruchy; ru1 += w1.ruchy; n++;
      minOd = min(minOd, wp.minOdstepMin); zakres = zakres && wp.zakresOk; inter = inter && wp.interlockOk; jedno = jedno && wp.jednoNaMinute;
    }
    snprintf(b, sizeof b, "PI: w ±2 °C %.0f %%, RMS %.2f, max %.1f, %.0f ruchow/8 h | ZDARZENIOWY: %.0f %%, RMS %.2f, max %.1f, %.0f ruchow", p2PI / n, rmsPI / n, mxPI, (double)ruPI / n, p21 / n, rms1 / n, mx1, (double)ru1 / n);
    spr(rmsPI / n < rms1 / n * 0.8 && p2PI / n >= p21 / n && mxPI <= mx1 + 0.5, b);   // [3.58.39] +10 -> +5 pkt; [3.58.40] oba tryby blisko 100 % w ±2 (D_START 1,0) -> RMS decyduje
    snprintf(b, sizeof b, "PI: srednio %.0f ruchow / 8 h (<= 45; 3.58.38 na tym modelu 24, EMA 0,4 reaguje szybciej = wiecej malych ruchow)", (double)ruPI / n); spr(ruPI / n <= 45, b);
    snprintf(b, sizeof b, "najmniejszy odstep miedzy ruchami: %.1f min (>= 5)", minOd); spr(minOd >= 5.0 - 1e-6, b);
    spr(zakres, "wszystkie cele w zakresie roboczym: klapa 0..katMaxKlapy, syberek katMinSyberka..90");
    spr(inter, "interlock: klapa rusza tylko przy syberku 90, syberek tylko przy klapie 0");
    spr(jedno, "najwyzej jedno zlecenie ruchu na minute");
    Piec slaby; slaby.a = 15.0 * 0.7; Wynik ws = symuluj(slaby, 7, 2, false);
    snprintf(b, sizeof b, "moc -30 %% (paliwo na wyczerpaniu): PI otwiera do konca, min %.1f, klapa %d syberek %d", ws.tmin, pozycjaKlapa, pozycjaSyberek); spr(pozycjaKlapa == 72 && pozycjaSyberek == 90, b);
    Piec mocny; mocny.a = 15.0 * 1.5; Wynik wm = symuluj(mocny, 8, 2, false);
    snprintf(b, sizeof b, "moc +50 %%: PI trzyma, RMS %.2f, max %.1f", wm.rms, wm.tmax); spr(wm.rms < 1.5 && wm.tmax < 60.0, b);
    Piec inny; inny.skala = 1.0; inny.leak = 0.4; Wynik wi = symuluj(inny, 9, 2, true);
    snprintf(b, sizeof b, "piec o INNEJ geometrii niz zalozona (klapa nasyca sie przy 44 stopniach serwa, przeciek 0,4): RMS %.2f, max %.1f, w ±2 °C %.0f %% — PI dalej lepszy niz 1,6", wi.rms, wi.tmax, wi.p2); spr(wi.rms < 1.6 && wi.tmax < 60.0, b);
    spr(!logi.empty() && logi.back().find("tag=SERWO-PI") == 0 && logi.back().find("u=") != std::string::npos && logi.back().find("cel_k=") != std::string::npos, "log ruchu: tag=SERWO-PI ... u= cel_k= cel_s=");
    printf("      przyklad logu: %s\n", logi.back().c_str());
  }
  printf("  D. [3.58.39] trend od 10 probek (skalowany n/31), EMA 0,4, horyzont ~ powietrze w PI, pole \"wyprz\"\n");
  {
    auto minuta = [](float T) { for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = false; temperaturaOgrzewania = T; regulatorZdarzeniowy(); } };
    spr(fabs(ZD_ALPHA - 0.4f) < 1e-6 && ZD_MIN_PROBEK == 10 && fabs(ZD_PI_WYPRZ_U - 0.5f) < 1e-6 && ZD_OKNO_MIN == 30, "stale: ZD_ALPHA 0,4, ZD_MIN_PROBEK 10, ZD_PI_WYPRZ_U 0,5, ZD_OKNO_MIN 30 (bez zmian)");
    // 1) scenariusz z 02.12 20:22 (restart w dolku po pompie): 3 pierwsze odczyty 55,0 / 53,5 / 52,0 -> dawniej trend -45 K/h i pred 7,5 K ponizej
    trybRegSerw = 1; wyprzedzenieServo = 10; temperatura_zadana_serwo = 55; TrybSerwa = 1; katMaxKlapy = 72; katMinSyberka = 45;
    resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_ms = 1000;
    minuta(55.0f); minuta(53.5f); minuta(52.0f);
    snprintf(b, sizeof b, "3 odczyty 55,0/53,5/52,0 po restarcie: n = %u, trend %.1f K/h (= 0; 3.58.38: -45), pred = Tf (%.2f = %.2f), a nie Tf - 7,5", zd.n, (double)zd.v, (double)zd.Tpred, (double)zd.Tf);
    spr(zd.n == 3 && zd.v == 0.0f && fabs(zd.Tpred - zd.Tf) < 1e-6, b);
    for (int i = 0; i < 6; i++) minuta(52.0f);
    spr(zd.n == 9 && zd.v == 0.0f, "9 probek: trend wciaz 0 (ponizej ZD_MIN_PROBEK)");
    // 2) rampa +6 K/h: po 10 probkach trend skalowany 10/31, po 31 pelny
    resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_ms = 1000; float T = 50.0f;
    for (int i = 0; i < 10; i++) { minuta(T); T += 0.1f; }
    float v10 = zd.v;
    snprintf(b, sizeof b, "rampa +6 K/h, 10 probek: trend %.2f K/h (0 < v <= 6 * 10/31 = 1,94)", (double)v10); spr(zd.n == 10 && v10 > 0.3f && v10 <= 6.0f * 10.0f / 31.0f + 0.05f, b);
    for (int i = 0; i < 10; i++) { minuta(T); T += 0.1f; }
    float v20 = zd.v;
    snprintf(b, sizeof b, "20 probek: trend %.2f K/h (rosnie z n, <= 6 * 20/31 = 3,87)", (double)v20); spr(zd.n == 20 && v20 > v10 && v20 <= 6.0f * 20.0f / 31.0f + 0.05f, b);
    for (int i = 0; i < 20; i++) { minuta(T); T += 0.1f; }
    snprintf(b, sizeof b, "pelne okno (31 probek): trend %.2f K/h (5,5..6,0 — EMA 0,4 nadaza za rampa), pred za 10 min = Tf + %.2f", (double)zd.v, (double)(zd.Tpred - zd.Tf));
    spr(zd.n == 31 && zd.v > 5.5f && zd.v <= 6.0f && fabs((zd.Tpred - zd.Tf) - zd.v * 10.0f / 60.0f) < 1e-4, b);
    // 3) EMA 0,4: skok 50 -> 60 po 1 minucie Tf = 54 (0,4*60 + 0,6*50)
    resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_ms = 1000; minuta(50.0f); minuta(60.0f);
    snprintf(b, sizeof b, "EMA: po skoku 50 -> 60 Tf = %.2f (0,4 * 60 + 0,6 * 50 = 54,0)", (double)zd.Tf); spr(fabs(zd.Tf - 54.0f) < 1e-4, b);
    // 4) horyzont ~ powietrze: tryb 2, wyprzedzenie 10, rampa (pelne okno), u 0,10 / 0,25 / 0,50 / 0,90; tryb 1 = pelne 10
    trybRegSerw = 2; wyprzedzenieServo = 10; resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_ms = 1000; T = 50.0f;
    for (int i = 0; i < 32; i++) { minuta(T); T += 0.1f; }
    float vRef = zd.v; bool okH = vRef > 5.0f; char opis[200] = "";
    const float uu[4] = {0.10f, 0.25f, 0.50f, 0.90f}; const float oczek[4] = {2.0f, 5.0f, 10.0f, 10.0f};
    for (int i = 0; i < 4; i++) {
      zd.u = uu[i]; zlecenia.clear(); minuta(T); T += 0.1f;
      bool okI = fabs(zd.wyprzEff - oczek[i]) < 1e-4 && fabs((zd.Tpred - zd.Tf) - zd.v * zd.wyprzEff / 60.0f) < 1e-4;
      okH = okH && okI; char c[40]; snprintf(c, sizeof c, " u %.2f -> %.0f min%s", (double)uu[i], (double)zd.wyprzEff, okI ? "" : " (BLAD)"); strncat(opis, c, sizeof opis - strlen(opis) - 1);
    }
    snprintf(b, sizeof b, "PI, wyprzedzenie 10:%s (horyzont = 10 * min(1, u/0,5); pred = Tf + v * horyzont)", opis); spr(okH, b);
    String js = regulatorZdarzeniowyJson(); printf("      JSON: %s\n", js.c_str());
    spr(js.s.find("\"wyprz\":10") != std::string::npos && js.s.find(",\"u\":") != std::string::npos && zd.u > 0.8f, "JSON: pole \"wyprz\":10 przy u ~0,9 (obok \"u\")");
    zd.u = 0.10f; minuta(T); T += 0.1f; js = regulatorZdarzeniowyJson(); String tg = regulatorZdarzeniowyTelegram(); printf("      JSON: %s\n      Telegram: %s", js.c_str(), tg.c_str());
    spr(js.s.find("\"wyprz\":2") != std::string::npos && tg.s.find("za 2 min") != std::string::npos, "u 0,10: JSON \"wyprz\":2, Telegram 'za 2 min' (bylo: zawsze nastawa)");
    spr(tg.s.find(" °C/h, za ") != std::string::npos && tg.s.find(" °C, ruchów ") != std::string::npos && tg.s.find("K/h") == std::string::npos && tg.s.find(" K,") == std::string::npos, "[3.58.40] Telegram: trend w °C/h, poprawka w °C (bez K)");
    trybRegSerw = 1; minuta(T); T += 0.1f; minuta(T); T += 0.1f;
    snprintf(b, sizeof b, "tryb 1 (Trend): horyzont = nastawa %u min niezaleznie od u (u skasowane = %.0f)", (unsigned)wyprzedzenieServo, (double)zd.u);
    spr(fabs(zd.wyprzEff - 10.0f) < 1e-4 && zd.u < 0.0f && fabs((zd.Tpred - zd.Tf) - zd.v * 10.0f / 60.0f) < 1e-4, b);
    js = regulatorZdarzeniowyJson(); spr(js.s.find("\"wyprz\":10") != std::string::npos, "tryb 1: JSON \"wyprz\":10");
    trybRegSerw = 2; resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_ms = 1000; minuta(55.0f);
    spr(zd.u >= 0.0f && fabs(zd.wyprzEff - 10.0f) < 1e-4, "PI, 1. minuta (u jeszcze -1 przy liczeniu pred): horyzont = nastawa, potem u z pozycji serw");
    // 5) log ruchu PI zawiera wyprz= (60 C stale -> domykanie)
    logi.clear(); for (int i = 0; i < 8; i++) minuta(60.0f);
    spr(!logi.empty() && logi.back().find("tag=SERWO-PI") == 0 && logi.back().find(" wyprz=") != std::string::npos, "log ruchu PI: ... pred= wyprz= zad=");
    printf("      przyklad logu: %s\n", logi.back().c_str());
  }
  printf("  E. [3.58.42] nastawy piKp / piTi zamiast stalych: Kp = piKp/1000, Ki = Kp/Ti, zmiana dziala od nastepnego kroku\n");
  {
    auto minuta = [](float T) { for (int i = 0; i < 12; i++) { g_ms += 5000; g_pompa = false; temperaturaOgrzewania = T; regulatorZdarzeniowy(); } };
    trybRegSerw = 2; TrybSerwa = 1; temperatura_zadana_serwo = 55; wyprzedzenieServo = 0; katMaxKlapy = 72; katMinSyberka = 45;
    spr(fabs(zdPiKp() - 0.08f) < 1e-6 && fabs(zdPiKi() - 0.004f) < 1e-6, "domyslne piKp 80 / piTi 20 -> Kp 0,080, Ki 0,004 (= dawne stale ZD_PI_KP / ZD_PI_KI)");
    // staly blad e = +3 K (58 C, zadana 55, bez przewidywania): po ustaleniu ePoprz = e, du = -Ki*3 na minute
    auto spadekNaMinute = [&](byte kp, byte ti) { piKp = kp; piTi = ti; resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_ms = 1000; zlecenia.clear();
      for (int i = 0; i < 40; i++) { minuta(58.0f); } float u1 = zd.u; minuta(58.0f); return u1 - zd.u; };
    float d80_20 = spadekNaMinute(80, 20), d80_60 = spadekNaMinute(80, 60), d40_20 = spadekNaMinute(40, 20);
    snprintf(b, sizeof b, "e = +3 K stale: du/min = %.4f (80/20) vs %.4f (80/60) vs %.4f (40/20)", (double)d80_20, (double)d80_60, (double)d40_20);
    spr(fabs(d80_20 - 0.012f) < 2e-4 && fabs(d80_60 - 0.004f) < 2e-4 && fabs(d40_20 - 0.006f) < 2e-4, b);
    piKp = 80; piTi = 20; resetZd(); pozycjaKlapa = 40; pozycjaSyberek = 90; g_ms = 1000; zlecenia.clear();
    for (int i = 0; i < 30; i++) { minuta(58.0f); } float uA = zd.u; piTi = 120; minuta(58.0f); float dA = uA - zd.u;   // zmiana Ti w locie, bez resetu u
    snprintf(b, sizeof b, "zmiana piTi 20 -> 120 w locie: nastepny krok du = %.4f (= 3 * 0,080/120 = 0,0020), u nie resetuje sie (%.3f)", (double)dA, (double)zd.u);
    spr(fabs(dA - 0.002f) < 2e-4 && zd.u > 0.0f && zd.u < uA, b);
    piTi = 0; spr(fabs(zdPiKi() - 0.08f) < 1e-6, "piTi 0 (niemozliwe po walidacji, ale) -> dzielnik 1, bez dzielenia przez zero");
    piKp = 80; piTi = 20; wyprzedzenieServo = 10;
  }
  printf("  WYNIK: %d OK, %d bledow\n", ok, bledy);
  return bledy ? 1 : 0;
}
