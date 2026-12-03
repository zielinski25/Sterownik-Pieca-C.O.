// Test PC servo() AUTO z 3.58.29 (wycinek 1:1) — zakres roboczy serw.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <algorithm>
#include <string>
#include <vector>
typedef unsigned char byte;
using std::max; using std::min;
template<class T> T constrain(T x, T lo, T hi) { return x < lo ? lo : (x > hi ? hi : x); }
long map(long x, long in_min, long in_max, long out_min, long out_max) { return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min; }
#define F(x) x
void debugPrint(const char*) {}
int procentNaKat(int procent, int zakresMin, int zakresMax) {
  if (zakresMin > zakresMax) { debugPrint("BLAD"); return -1; }
  procent = constrain(procent, 0, 100);
  int wynik = map(procent, 0, 100, zakresMin, zakresMax);
  return wynik;
}
// --- stan globalny (jak w firmware) ---
byte Skok_Klapy = 5, Skok_Syberka = 5, katMaxKlapy = 180, katMinSyberka = 0;
byte temperatura_zadana_serwo = 55, Histereza_Serwo = 1, Odchyl_Temp = 3, Mnoznik = 2, TrybSerwa = 1;
float temperaturaOgrzewaniaSrednia = 55;
int pozycjaKlapa = 0, pozycjaSyberek = 90;
bool rozpalanieSerwaBlokadaDymu = false, rozpalanieSerwaDostepne = false;
bool alarmBezpieczenstwaSerwaAktywny() { return false; }
bool rozpalanieSerwaWymuszenieAktywne() { return false; }
struct Ruch { bool aktywny = false; } ruchKlapy, ruchSyberka;
struct Servo {} serwoKlapa, serwoSyberek;
struct Zlecenie { std::string os; int z, do_; };
std::vector<Zlecenie> zlecenia;
void sprawdzInterlockPrzedRuchem(bool) {}
void zlecServoRuch(Ruch&, Servo&, int& poz, int cel, int lo, int hi, const char* nazwa) {
  if (cel < lo || cel > hi) { printf("BLAD: cel %d poza %d..%d (%s)\n", cel, lo, hi, nazwa); exit(1); }
  zlecenia.push_back({nazwa, poz, cel}); poz = cel;   // test: ruch natychmiastowy
}
#include "servo_wycinek.h"

static int bledy = 0, ok = 0;
static void spr(bool w, const char* co) { printf("    [%s] %s\n", w ? "OK" : "BLAD", co); if (w) ok++; else bledy++; }
static void stan(int k, int s, float T) { pozycjaKlapa = k; pozycjaSyberek = s; temperaturaOgrzewaniaSrednia = T; zlecenia.clear(); }
static void nastawy(int kmax, int smin, int sk, int ss, int hist, int odch, int mn) {
  katMaxKlapy = kmax; katMinSyberka = smin; Skok_Klapy = sk; Skok_Syberka = ss; Histereza_Serwo = hist; Odchyl_Temp = odch; Mnoznik = mn;
}
// stary algorytm 3.58.28 (referencja) — jeden krok
static void stary(int& k, int& s, float T) {
  float pg = temperatura_zadana_serwo + Histereza_Serwo, pd = temperatura_zadana_serwo - Histereza_Serwo;
  bool zam = T > pg, otw = T < pd; if (!zam && !otw) return;
  int kS = procentNaKat(Skok_Syberka, 0, 90), kK = procentNaKat(Skok_Klapy, 0, 180);
  if (fabs(T - temperatura_zadana_serwo) > Odchyl_Temp) { kS = constrain(kS * (int)Mnoznik, 0, 90); kK = constrain(kK * (int)Mnoznik, 0, 180); }
  if (zam) { if (k > 0) k = max(k - kK, 0); else if (k <= 0 && s > 0) s = max(s - kS, 0); }
  else { if (s < 90) s = min(s + kS, 90); else if (s >= 90 && k < 180) k = min(k + kK, 180); }
}
int main() {
  printf("  A. domyslne 180/0 = zachowanie 3.58.28 (wszystkie stany x temperatury x nastawy)\n");
  {
    int rozn = 0, n = 0, celowe = 0;
    int skoki[] = {1, 5, 10, 30, 50, 100}; int hists[] = {0, 1, 3}; int mns[] = {1, 2, 3};
    for (int sk : skoki) for (int ss : skoki) for (int h : hists) for (int mn : mns) {
      nastawy(180, 0, sk, ss, h, 4, mn);
      for (int k = 0; k <= 180; k += 9) for (int s = 0; s <= 90; s += 9) for (float T : {45.f, 52.f, 54.5f, 55.f, 56.5f, 58.f, 66.f}) {
        stan(k, s, T); servo(); int k2 = k, s2 = s; stary(k2, s2, T); n++;
        // celowa roznica 3.58.29: stary krok 0 st. (skok 1 % z 90 = 0) = regulator martwy; nowy: co najmniej 1 st.
        if (procentNaKat(ss, 0, 90) == 0 && (k2 != pozycjaKlapa || s2 != pozycjaSyberek)) { celowe++; continue; }
        if (k2 != pozycjaKlapa || s2 != pozycjaSyberek) { if (rozn < 5) printf("      roznica: nast sk%d ss%d h%d mn%d stan k%d s%d T%.1f -> nowy %d/%d stary %d/%d\n", sk, ss, h, mn, k, s, T, pozycjaKlapa, pozycjaSyberek, k2, s2); rozn++; }
      }
    }
    char b[160]; snprintf(b, sizeof b, "180/0: %d przypadkow, %d roznic wzgledem 3.58.28 (+%d celowych: skok syberka 1 %% dawal 0 st., teraz 1 st.)", n, rozn, celowe); spr(rozn == 0 && celowe > 0, b);
  }
  printf("  B. nastawy K3: katMaxKlapy 36, katMinSyberka 45, skok 33 %% / 10 %%, hist 1, odchyl 3, x2\n");
  nastawy(36, 45, 33, 10, 1, 3, 2);
  spr(krokKlapyStopnie(33, 1) == 11 && krokSyberkaStopnie(10, 1) == 4, "krok klapy 33 % z 36 = 11 st., krok syberka 10 % z 45 = 4 st.");
  spr(krokKlapyStopnie(33, 2) == 22 && krokSyberkaStopnie(10, 2) == 8, "x2: 22 st. / 8 st.");
  spr(krokKlapyStopnie(1, 1) == 1 && krokSyberkaStopnie(1, 1) == 1, "skok 1 % -> co najmniej 1 st. (nie 0)");
  spr(krokKlapyStopnie(100, 3) == 36 && krokSyberkaStopnie(100, 3) == 45, "x3 nie wychodzi poza zakres roboczy");
  stan(180, 90, 57.0f); servo(); spr(pozycjaKlapa == 25 && zlecenia.size() == 1, "klapa 180 (po Rozpalaniu), 57 C: pierwszy krok od razu na 36-11 = 25");
  stan(180, 90, 59.0f); servo(); spr(pozycjaKlapa == 14, "klapa 180, 59 C (odchyl > 3, x2): 36-22 = 14");
  stan(36, 90, 56.5f); servo(); spr(pozycjaKlapa == 25, "klapa 36, 56.5 C: -> 25");
  stan(8, 90, 56.5f); servo(); spr(pozycjaKlapa == 0, "klapa 8: -> 0 (nie ujemnie)");
  stan(0, 90, 56.5f); servo(); spr(pozycjaKlapa == 0 && pozycjaSyberek == 86 && zlecenia[0].os == "pozSyberek", "klapa 0, 56.5 C: syberek 90 -> 86");
  stan(0, 47, 56.5f); servo(); spr(pozycjaSyberek == 45, "syberek 47 -> 45 (podloga), nie nizej");
  stan(0, 45, 57.0f); servo(); spr(zlecenia.empty(), "klapa 0 i syberek 45: nic wiecej do zamkniecia (brak ruchu)");
  stan(0, 36, 57.0f); servo(); spr(zlecenia.empty(), "syberek 36 (stara nastawa) przy zamykaniu: nie rusza (juz ponizej podlogi)");
  stan(0, 36, 53.0f); servo(); spr(pozycjaSyberek == 49 && zlecenia.size() == 1, "syberek 36, 53 C: otwieranie od podlogi 45+4 = 49");
  stan(0, 88, 53.0f); servo(); spr(pozycjaSyberek == 90, "syberek 88 -> 90 (sufit)");
  stan(0, 90, 53.0f); servo(); spr(pozycjaKlapa == 11 && zlecenia[0].os == "pozKlapa", "syberek 90, 53 C: klapa 0 -> 11");
  stan(30, 90, 53.0f); servo(); spr(pozycjaKlapa == 36, "klapa 30 -> 36 (sufit katMaxKlapy), nie 41");
  stan(36, 90, 53.0f); servo(); spr(zlecenia.empty(), "klapa 36 i syberek 90 przy otwieraniu: brak ruchu (pelny zakres roboczy)");
  stan(180, 90, 53.0f); servo(); spr(zlecenia.empty() && pozycjaKlapa == 180, "klapa 180 przy otwieraniu: brak ruchu (i tak >= 100 %)");
  stan(20, 90, 55.5f); servo(); spr(zlecenia.empty(), "55.5 C w pasmie 54-56 (hist 1): brak ruchu");
  stan(20, 90, 56.0f); servo(); spr(zlecenia.empty(), "dokladnie 56.0 (= zad+hist): brak ruchu (jak dotad: > a nie >=)");
  stan(20, 90, 56.5f); servo(); spr(pozycjaKlapa == 9, "56.5: klapa 20 -> 9");
  stan(20, 44, 54.0f); servo(); spr(zlecenia.empty(), "54.0 (= zad-hist): brak ruchu");
  printf("  C. sekwencja: przegrzanie ze 180 do pelnego zamkniecia w strefie roboczej\n");
  { nastawy(36, 45, 33, 10, 1, 3, 2); stan(180, 90, 57.0f); int n = 0; while (n < 20) { zlecenia.clear(); servo(); if (zlecenia.empty()) break; n++; }
    char b[120]; snprintf(b, sizeof b, "180/90 -> 0/45 w %d wywolaniach (bylo: 20 dla klapy + 10 dla syberka przy 5 %%/10 %%)", n); spr(n == 4 + 12 && pozycjaKlapa == 0 && pozycjaSyberek == 45, b); }
  { nastawy(36, 45, 33, 10, 1, 3, 2); stan(0, 45, 53.0f); int n = 0; while (n < 20) { zlecenia.clear(); servo(); if (zlecenia.empty()) break; n++; }
    char b[120]; snprintf(b, sizeof b, "0/45 -> 36/90 w %d wywolaniach", n); spr(n == 12 + 4 && pozycjaKlapa == 36 && pozycjaSyberek == 90, b); }
  printf("  D. tryb inny niz AUTO: brak ruchu\n");
  nastawy(36, 45, 33, 10, 1, 3, 2); TrybSerwa = 2; stan(180, 90, 60.0f); servo(); spr(zlecenia.empty(), "TrybSerwa 2: servo() nic nie robi"); TrybSerwa = 1;
  printf("  E. tryb reczny: procent -> kat w zakresie roboczym\n");
  spr(procentNaKat(50, 0, 36) == 18 && procentNaKat(100, 0, 36) == 36 && procentNaKat(0, 45, 90) == 45 && procentNaKat(50, 45, 90) == 67 && procentNaKat(100, 45, 90) == 90, "klapa 50 % = 18 st., 100 % = 36; syberek 0 % = 45, 50 % = 67, 100 % = 90");
  printf("\n  %s: %d OK, %d bledow\n", bledy ? "NIEZALICZONE" : "WSZYSTKO OK", ok, bledy);
  return bledy ? 1 : 0;
}
