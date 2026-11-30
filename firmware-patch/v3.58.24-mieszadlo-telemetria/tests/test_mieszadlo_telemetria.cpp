// Test PC 3.58.24: bit 3 stateBits = mieszadlo (teraz lub od poprzedniej probki), zatrzask kasowany przy probce.
#include <cstdint>
#include <cstdio>
// atrapy globali uzywanych przez wycinek telemetryBuildSnapshot()
struct TelemetrySample { uint16_t stateBits; };
static bool g_pompa = false, g_czujnikDymu = false; static int czyAlarmAktywny = 0;
static bool pompaJestWlaczona() { return g_pompa; }
static bool czyCzujnikDymuAktywny = false;
static bool mieszadloAktywnyStan = false;
static volatile bool g_mieszadloByloOdProbki = false;
#include "mieszadlo_wycinek.h"
static int bledy = 0, spr = 0;
#define SPRAWDZ(w, opis) do { ++spr; if (!(w)) { ++bledy; std::printf("BLAD [%s:%d] %s\n", __FILE__, __LINE__, opis); } } while (0)
int main() {
  (void)g_czujnikDymu;
  // [1] nic nie pracuje -> bit 3 = 0, inne bity 0
  TelemetrySample s{0}; telemetryWypelnijState(s);
  SPRAWDZ(s.stateBits == 0, "[1] spoczynek: state=0");
  // [2] mieszadlo zalaczone w chwili probki -> bit 3
  mieszadloAktywnyStan = true; s.stateBits = 0; telemetryWypelnijState(s);
  SPRAWDZ(s.stateBits == 8, "[2] ON w chwili probki: state=8");
  // [3] pompa + mieszadlo -> bity 0 i 3; bity 1-2 bez zmian
  g_pompa = true; s.stateBits = 0; telemetryWypelnijState(s);
  SPRAWDZ(s.stateBits == 9, "[3] pompa+mieszadlo: state=9");
  g_pompa = false; mieszadloAktywnyStan = false;
  // [4] krotki cykl ON miedzy probkami: zatrzask -> bit w NASTEPNEJ probce, potem skasowany
  mieszadloZanotujZalaczenie();
  s.stateBits = 0; telemetryWypelnijState(s);
  SPRAWDZ(s.stateBits == 8, "[4a] bylo ON od poprzedniej probki: state=8");
  s.stateBits = 0; telemetryWypelnijState(s);
  SPRAWDZ(s.stateBits == 0, "[4b] zatrzask skasowany: kolejna probka state=0");
  SPRAWDZ(g_mieszadloByloOdProbki == false, "[4c] flaga po probce = false");
  // [5] ON trwa przez dwie probki (czasOn 90 s): obie maja bit
  mieszadloZanotujZalaczenie(); mieszadloAktywnyStan = true;
  s.stateBits = 0; telemetryWypelnijState(s); SPRAWDZ(s.stateBits == 8, "[5a] 1. probka w trakcie ON");
  s.stateBits = 0; telemetryWypelnijState(s); SPRAWDZ(s.stateBits == 8, "[5b] 2. probka w trakcie ON (bez zatrzasku, stan biezacy)");
  mieszadloAktywnyStan = false;
  s.stateBits = 0; telemetryWypelnijState(s); SPRAWDZ(s.stateBits == 0, "[5c] po OFF: 0");
  // [6] alarm dymu / czujnik dymu nietkniete
  czyAlarmAktywny = 1; czyCzujnikDymuAktywny = true; s.stateBits = 0; telemetryWypelnijState(s);
  SPRAWDZ(s.stateBits == 6, "[6] bity 1-2 jak dotad: state=6");
  // [7] stala bitu
  SPRAWDZ(TELEMETRY_STATE_MIESZADLO_ON == 8, "[7] TELEMETRY_STATE_MIESZADLO_ON = 1<<3");
  std::printf("MIESZADLO-TELEMETRIA: %d sprawdzen, %d bledow\n", spr, bledy);
  return bledy ? 1 : 0;
}
