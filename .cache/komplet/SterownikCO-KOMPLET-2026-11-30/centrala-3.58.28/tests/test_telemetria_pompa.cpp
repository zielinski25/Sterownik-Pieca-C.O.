// Test PC 3.58.27: bit 0 stateBits = pompa (teraz LUB od poprzedniej probki, zatrzask g_pompaBylaOdProbki),
// bit 3 = mieszadlo jak w 3.58.24 (bez zmian). Kod pod testem = doslowny wycinek (wytnij_telemetria.py).
#include <cstdint>
#include <cstdio>
struct TelemetrySample { uint16_t stateBits; };
static bool g_pompa = false; static int czyAlarmAktywny = 0;
static bool pompaJestWlaczona() { return g_pompa; }
static bool czyCzujnikDymuAktywny = false;
static bool mieszadloAktywnyStan = false;
static volatile bool g_mieszadloByloOdProbki = false;
static volatile bool g_pompaBylaOdProbki = false;
#include "telemetria_wycinek.h"
static int bledy = 0, spr = 0;
#define SPRAWDZ(w, opis) do { ++spr; if (!(w)) { ++bledy; std::printf("BLAD [%s:%d] %s\n", __FILE__, __LINE__, opis); } } while (0)
static uint16_t probka() { TelemetrySample s{0}; telemetryWypelnijState(s); return s.stateBits; }
int main() {
  SPRAWDZ(probka() == 0, "[1] spoczynek: state=0");
  // pompa pracuje w chwili probki
  g_pompa = true; SPRAWDZ(probka() == 1, "[2] pompa ON w chwili probki: bit 0");
  g_pompa = false; SPRAWDZ(probka() == 0, "[3] pompa OFF, bez zatrzasku: 0");
  // 1-minutowy cykl Trociniaka miedzy probkami: pompaUstaw(true) ustawia zatrzask, pompa juz stoi przy probce
  g_pompaBylaOdProbki = true; SPRAWDZ(probka() == 1, "[4a] pompa byla ON od poprzedniej probki: bit 0 = 1");
  SPRAWDZ(g_pompaBylaOdProbki == false, "[4b] zatrzask skasowany po probce");
  SPRAWDZ(probka() == 0, "[4c] kolejna probka bez pracy: 0");
  // ON trwa przez dwie probki
  g_pompaBylaOdProbki = true; g_pompa = true;
  SPRAWDZ(probka() == 1, "[5a] 1. probka w trakcie ON"); SPRAWDZ(probka() == 1, "[5b] 2. probka w trakcie ON (stan biezacy)");
  g_pompa = false; SPRAWDZ(probka() == 0, "[5c] po OFF: 0");
  // mieszadlo (3.58.24) nietkniete
  mieszadloAktywnyStan = true; SPRAWDZ(probka() == 8, "[6a] mieszadlo ON: bit 3");
  g_pompa = true; SPRAWDZ(probka() == 9, "[6b] pompa+mieszadlo: 9");
  g_pompa = false; mieszadloAktywnyStan = false;
  mieszadloZanotujZalaczenie(); SPRAWDZ(probka() == 8, "[6c] zatrzask mieszadla: 8"); SPRAWDZ(probka() == 0, "[6d] skasowany: 0");
  // oba zatrzaski naraz, inne bity nietkniete
  g_pompaBylaOdProbki = true; mieszadloZanotujZalaczenie(); czyAlarmAktywny = 1; czyCzujnikDymuAktywny = true;
  SPRAWDZ(probka() == 15, "[7a] pompa(zatrzask)+alarm+czujnik+mieszadlo(zatrzask): 15");
  SPRAWDZ(probka() == 6, "[7b] po skasowaniu obu zatrzaskow: alarm+czujnik = 6");
  std::printf("TELEMETRIA-POMPA: %d sprawdzen, %d bledow\n", spr, bledy);
  return bledy ? 1 : 0;
}
