// Test na PC: blokada "za zimno" trybu czasowego pompy (Wybor 1) = ustawialny prog (dom. 40 C) + histereza 2 C (3.58.27).
// Kod pod testem to DOSLOWNY wycinek z main_centrala.cpp (wytnij_prog.py).
#include <math.h>
#include <cmath>
#include <cstdio>
#include "prog_wycinek.h"

static int n = 0, bledy = 0;
#define SPR(w, opis) do { ++n; if (!(w)) { ++bledy; std::printf("  BLAD %d: %s\n", n, opis); } } while (0)

// Odwzorowanie clampu z wczytajUstawienia() (ta sama linia co w firmware).
static byte clampNvs(byte v) { return (v < TEMP_MIN_TROCINIAK_MIN || v > TEMP_MIN_TROCINIAK_MAX) ? TEMP_MIN_TROCINIAK_DOMYSLNY : v; }
// Odwzorowanie walidacji z ustawParametrPieca().
static bool walid(long w) { return !(w < TEMP_MIN_TROCINIAK_MIN || w > TEMP_MIN_TROCINIAK_MAX); }

int main() {
  (void)tempMinTrociniak;
  SPR(tempMinTrociniak == 40, "domyslny prog 40 C (3.58.28)");
  SPR(TEMP_MIN_TROCINIAK_MIN == 20 && TEMP_MIN_TROCINIAK_MAX == 60 && TEMP_MIN_TROCINIAK_DOMYSLNY == 40, "zakres 20-60, domyslnie 40");
  SPR(HISTEREZA_TROCINIAK == 2.0f, "histereza 2,0 C");
  const byte P = 30;
  // z odblokowanego stanu: blokada tylko ponizej progu
  SPR(trociniakBlokadaZimna(false, 20.0f, P) == true,  "odblok., 20 C -> blokada");
  SPR(trociniakBlokadaZimna(false, 29.9f, P) == true,  "odblok., 29,9 C -> blokada");
  SPR(trociniakBlokadaZimna(false, 30.0f, P) == false, "odblok., 30,0 C -> cykl dziala (warunek < prog)");
  SPR(trociniakBlokadaZimna(false, 31.0f, P) == false, "odblok., 31 C -> cykl dziala (histereza nie dotyczy odblokowanego)");
  SPR(trociniakBlokadaZimna(false, 43.5f, P) == false, "odblok., 43,5 C (przypadek z 30.11) -> cykl dziala");
  // z zablokowanego stanu: zwolnienie dopiero > prog + 2
  SPR(trociniakBlokadaZimna(true, 30.0f, P) == true,  "zablok., 30,0 C -> dalej blokada");
  SPR(trociniakBlokadaZimna(true, 31.9f, P) == true,  "zablok., 31,9 C -> dalej blokada");
  SPR(trociniakBlokadaZimna(true, 32.0f, P) == true,  "zablok., 32,0 C -> dalej blokada (warunek > prog+2)");
  SPR(trociniakBlokadaZimna(true, 32.1f, P) == false, "zablok., 32,1 C -> zwolniona");
  SPR(trociniakBlokadaZimna(true, 55.0f, P) == false, "zablok., 55 C -> zwolniona");
  // inne progi
  SPR(trociniakBlokadaZimna(false, 19.9f, 20) == true && trociniakBlokadaZimna(true, 22.1f, 20) == false, "prog 20: blokada <20, zwolnienie >22");
  SPR(trociniakBlokadaZimna(false, 59.9f, 60) == true && trociniakBlokadaZimna(true, 62.0f, 60) == true && trociniakBlokadaZimna(true, 62.1f, 60) == false, "prog 60: blokada <60, zwolnienie >62");
  SPR(trociniakBlokadaZimna(false, 44.9f, 45) == true && trociniakBlokadaZimna(false, 45.0f, 45) == false, "prog 45: granica");
  // sensor error (-127) i 0.0 na starcie -> blokada
  SPR(trociniakBlokadaZimna(false, -127.0f, P) == true && trociniakBlokadaZimna(false, 0.0f, P) == true, "-127 / 0 C -> blokada (nie pompuje przy bledzie czujnika)");
  // przebieg dnia 30.11: 77 -> 43 -> 56 -> 50: przy progu 30 pompa NIGDY nie jest blokowana
  { bool b = false, kiedykolwiek = false; const float t[] = {77, 70, 60, 55, 50, 47, 43, 45, 48, 50, 56, 52, 50};
    for (float x : t) { b = trociniakBlokadaZimna(b, x, P); kiedykolwiek = kiedykolwiek || b; }
    SPR(!kiedykolwiek, "przebieg 30.11 (43-77 C) przy progu 30 -> cykl caly czas dozwolony"); }
  // wygaszanie i rozpalanie: 35 -> 28 (blokada) -> 31 (dalej) -> 32.5 (zwolnienie) -> 29 (blokada)
  { bool b = false; const float t[] = {35, 31, 28, 29.5f, 31, 32, 32.5f, 34, 30, 29};
    const bool o[] =                 {false,false,true,true,  true,true,false,false,false,true};
    bool zg = true;
    for (unsigned i = 0; i < sizeof(t)/sizeof(t[0]); ++i) { b = trociniakBlokadaZimna(b, t[i], P); if (b != o[i]) { zg = false; std::printf("  przebieg[%u] %.1f: jest %d ma byc %d\n", i, t[i], b, o[i]); } }
    SPR(zg, "przebieg wygaszanie/rozpalanie zgodny z histereza 2 C"); }
  // prog 40 (decyzja 30.11): blokada < 40, zwolnienie > 42; przebieg 30.11 (43-77 C) nadal nigdy nie blokuje
  SPR(trociniakBlokadaZimna(false, 39.9f, 40) == true && trociniakBlokadaZimna(false, 40.0f, 40) == false && trociniakBlokadaZimna(true, 42.0f, 40) == true && trociniakBlokadaZimna(true, 42.1f, 40) == false, "prog 40: blokada <40, zwolnienie >42");
  { bool b = false, kiedykolwiek = false; const float t[] = {77, 70, 60, 55, 50, 47, 43, 45, 48, 50, 56, 52, 50};
    for (float x : t) { b = trociniakBlokadaZimna(b, x, 40); kiedykolwiek = kiedykolwiek || b; }
    SPR(!kiedykolwiek, "przebieg 30.11 (43-77 C) przy progu 40 -> cykl caly czas dozwolony"); }
  // walidacja i clamp NVS
  SPR(walid(20) && walid(30) && walid(60) && !walid(19) && !walid(61) && !walid(0) && !walid(-5), "ustawParametrPieca: 20-60 OK, 19/61/0/-5 odrzucone");
  SPR(clampNvs(0) == 40 && clampNvs(255) == 40 && clampNvs(19) == 40 && clampNvs(61) == 40 && clampNvs(20) == 20 && clampNvs(45) == 45 && clampNvs(60) == 60, "clamp NVS: 0/255/19/61 -> 40, 20/45/60 bez zmian");
  // zatrzask pompy dla telemetrii (odwzorowanie 3 linii z budowy probki)
  { volatile bool zatrzask = false; bool pompaTeraz = false; unsigned bit;
    auto probka = [&]() { bit = (pompaTeraz || zatrzask) ? 1u : 0u; zatrzask = false; };
    probka(); SPR(bit == 0, "telemetria: pompa stoi, bez zatrzasku -> bit 0");
    zatrzask = true; pompaTeraz = false; probka(); SPR(bit == 1, "telemetria: pompa juz stoi, ale byla od poprzedniej probki -> bit 1");
    probka(); SPR(bit == 0, "telemetria: zatrzask skasowany -> kolejna probka 0");
    pompaTeraz = true; probka(); SPR(bit == 1, "telemetria: pompa pracuje -> bit 1"); }
  std::printf("TROCINIAK-PROG: %d sprawdzen, %d bledow\n", n, bledy);
  return bledy == 0 ? 0 : 1;
}
