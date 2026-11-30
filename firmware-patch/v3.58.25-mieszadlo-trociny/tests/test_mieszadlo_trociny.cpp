// Test na PC: warunek pracy mieszadla = trociny > 35 C z histereza 1 C (3.58.25).
// Kod pod testem to DOSLOWNY wycinek z main_centrala.cpp (wytnij_trociny.py).
#include <math.h>
#include <cmath>
#include <cstdio>
using std::isfinite; // w firmware (Arduino) isfinite jest makrem/funkcja globalna z math.h
#include "trociny_wycinek.h"

static int n = 0, bledy = 0;
#define SPR(w, opis) do { ++n; if (!(w)) { ++bledy; std::printf("  BLAD %d: %s\n", n, opis); } } while (0)

int main() {
  (void)g_mieszadloTrocinyPracaOk;
  const bool S = true, Z = false; // swiezy / stary odczyt
  SPR(MIESZADLO_TROCINY_PRACA_C == 35.0f, "prog 35,0 C");
  SPR(MIESZADLO_TROCINY_PRACA_HISTEREZA_C == 1.0f, "histereza 1,0 C");
  // start z zimna
  SPR(mieszadloTrocinyPracaDozwolona(false, S, 20.0f) == false, "20 C -> stoi");
  SPR(mieszadloTrocinyPracaDozwolona(false, S, 34.9f) == false, "34,9 C -> stoi");
  SPR(mieszadloTrocinyPracaDozwolona(false, S, 35.0f) == false, "35,0 C -> jeszcze stoi (warunek > 35, nie >=)");
  SPR(mieszadloTrocinyPracaDozwolona(false, S, 35.1f) == true, "35,1 C -> praca dozwolona");
  SPR(mieszadloTrocinyPracaDozwolona(false, S, 60.0f) == true, "60 C -> praca dozwolona");
  // histereza po zalaczeniu
  SPR(mieszadloTrocinyPracaDozwolona(true, S, 35.0f) == true, "pracuje, 35,0 C -> dalej pracuje");
  SPR(mieszadloTrocinyPracaDozwolona(true, S, 34.5f) == true, "pracuje, 34,5 C -> dalej pracuje (histereza)");
  SPR(mieszadloTrocinyPracaDozwolona(true, S, 34.1f) == true, "pracuje, 34,1 C -> dalej pracuje");
  SPR(mieszadloTrocinyPracaDozwolona(true, S, 34.0f) == false, "pracuje, 34,0 C -> stop");
  SPR(mieszadloTrocinyPracaDozwolona(true, S, 10.0f) == false, "pracuje, 10 C -> stop");
  // stary / bledny odczyt nie zmienia decyzji
  SPR(mieszadloTrocinyPracaDozwolona(false, Z, 80.0f) == false, "stary odczyt 80 C nie wlacza");
  SPR(mieszadloTrocinyPracaDozwolona(true, Z, 10.0f) == true, "stary odczyt 10 C nie wylacza");
  SPR(mieszadloTrocinyPracaDozwolona(true, S, NAN) == true, "NaN nie wylacza");
  SPR(mieszadloTrocinyPracaDozwolona(false, S, NAN) == false, "NaN nie wlacza");
  SPR(mieszadloTrocinyPracaDozwolona(false, S, INFINITY) == false, "inf nie wlacza");
  // przebieg: nagrzewanie 30 -> 36, wahanie 34,2..35,3, studzenie do 33
  bool ok = false; const float przebieg[] = {30.0f, 33.0f, 34.9f, 35.0f, 35.2f, 34.8f, 35.3f, 34.2f, 34.6f, 34.0f, 34.5f, 33.0f};
  const bool oczek[]                      = {false, false, false, false, true,  true,  true,  true,  true,  false, false, false};
  bool zgodny = true;
  for (unsigned i = 0; i < sizeof(przebieg) / sizeof(przebieg[0]); ++i) {
    ok = mieszadloTrocinyPracaDozwolona(ok, S, przebieg[i]);
    if (ok != oczek[i]) { zgodny = false; std::printf("  przebieg[%u] %.1f C: jest %d, ma byc %d\n", i, przebieg[i], ok, oczek[i]); }
  }
  SPR(zgodny, "przebieg nagrzewanie/wahanie/studzenie zgodny z histereza");
  // przypadek z 30.11: piec 43,5 C nie ma znaczenia, trociny 40 C -> praca
  SPR(mieszadloTrocinyPracaDozwolona(false, S, 40.0f) == true, "trociny 40 C (piec 43,5 C bez znaczenia) -> praca");
  std::printf("MIESZADLO-TROCINY-PRACA: %d sprawdzen, %d bledow\n", n, bledy);
  return bledy == 0 ? 0 : 1;
}
