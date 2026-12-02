// Test PC 3.58.33 (+3.58.37 zd_u): rekord telemetrii 1 min z polami regulatora (zd_tkor/zd_tf/zd_pred/zd_ruch/zd_u) z bocznego ringu.
// Fragmenty firmware wyciete 1:1 (wytnij_telemetria.py); minimalne atrapy FreeRTOS (portMUX).
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <cstdarg>
#include <climits>
#include <cmath>
#include <ctime>
#include <string>
#include <cstddef>
using std::isfinite;
struct portMUX_TYPE { int x = 0; };
#define portMUX_INITIALIZER_UNLOCKED portMUX_TYPE{}
static int g_mux = 0;
static void portENTER_CRITICAL(portMUX_TYPE*) { g_mux++; }
static void portEXIT_CRITICAL(portMUX_TYPE*) { g_mux--; }
static uint64_t g_telemetrySessionNonce = 0x1122334455667788ULL;
static bool g_telemetrySessionNonceReady = true;
#include "telemetria_wycinek.h"
static std::string rekord(const TelemetrySample& s) {
  char buf[2048] = {}; size_t used = 0; bool first = true;
  if (!telemetryAppendPathForSample(s, buf, sizeof(buf), used, first)) return "BLAD";
  return std::string(buf);
}
static TelemetrySample probka(uint32_t seq) {
  TelemetrySample s{}; s.sessionNonce = g_telemetrySessionNonce; s.sampleSeq = seq; s.unixTs = 1796556000UL + seq * 60; s.monoMs = seq * 60000U;
  s.tOgrzX10 = 612; s.tBojlerX10 = 485; s.klapaDeg = 0; s.syberkoDeg = 74; s.stateBits = 0;
  for (uint8_t i = 0; i < TELEMETRY_CH_COUNT; ++i) s.ageS[i] = 5;
  return s;
}
static void wpis(uint32_t seq, int16_t tkor, int16_t tf, int16_t pred, uint8_t flagi, uint8_t uProc = 255) {
  ZdProbkaBoczna p; p.seq = seq; p.tkorX10 = tkor; p.tfX10 = tf; p.predX10 = pred; p.flagi = flagi; p.uProc = uProc; g_zdBoczny[seq % ZD_BOCZNY_N] = p;
}
static bool ma(const std::string& s, const char* x) { return s.find(x) != std::string::npos; }
int main() {
  int bl = 0; auto chk = [&](bool w, const char* c) { printf("%s %s\n", w ? "[OK]" : "BLAD:", c); if (!w) bl++; };
  // 1. probka bez wpisu w ringu -> rekord jak w 3.58.32 (bez pol zd_*)
  std::string r0 = rekord(probka(10));
  chk(!ma(r0, "zd_") && ma(r0, "\"a\":[0,485,612,") && ma(r0, "\"age\":[5,5,5,5,5,5,5,5,5,5,5]}"), "bez wpisu w ringu: rekord bez pol zd_* (format 3.58.32)");
  // 2. wartosci + ruch
  wpis(11, 622, 618, 652, 3);
  std::string r1 = rekord(probka(11));
  chk(ma(r1, "\"zd_tkor\":62.2,\"zd_tf\":61.8,\"zd_pred\":65.2,\"zd_ruch\":1,\"age\":["), "wpis z ruchem: zd_tkor 62.2, zd_tf 61.8, zd_pred 65.2, zd_ruch 1 — przed \"age\"");
  printf("    %s\n", r1.c_str());
  // 3. tylko wartosci, bez ruchu
  wpis(12, 555, 553, 549, 1);
  std::string r2 = rekord(probka(12));
  chk(ma(r2, "\"zd_tkor\":55.5,\"zd_tf\":55.3,\"zd_pred\":54.9,") && !ma(r2, "zd_ruch"), "wpis bez ruchu: brak zd_ruch");
  // 4. tylko ruch (regulator bez estymaty)
  wpis(13, 0, 0, 0, 2);
  std::string r3 = rekord(probka(13));
  chk(!ma(r3, "zd_tkor") && ma(r3, "\"zd_ruch\":1,"), "tylko bit ruchu: zd_ruch bez wartosci");
  // 5. flagi 0 -> nic
  wpis(14, 500, 500, 500, 0);
  chk(!ma(rekord(probka(14)), "zd_"), "flagi 0: brak pol");
  // 6. inna sesja (probka ze spoola po restarcie) -> nic
  wpis(15, 600, 600, 600, 1);
  TelemetrySample inna = probka(15); inna.sessionNonce = 0xAAAAULL;
  chk(!ma(rekord(inna), "zd_") && ma(rekord(probka(15)), "zd_tf"), "inna sesja: brak pol; ta sama sesja: pola sa");
  // 7. nadpisanie slotu po 64 probkach -> seq sie nie zgadza -> nic
  wpis(16, 600, 600, 600, 1); wpis(16 + 64, 700, 700, 700, 1);
  chk(!ma(rekord(probka(16)), "zd_") && ma(rekord(probka(80)), "\"zd_tf\":70.0"), "ring 64: stary seq nadpisany -> brak pol; nowy seq ma pola");
  // 8. INT16_MIN (NaN w regulatorze) -> pole pominiete; ujemne i -0.1 formatowane poprawnie
  wpis(17, -1, 0, INT16_MIN, 1);
  std::string r7 = rekord(probka(17));
  chk(ma(r7, "\"zd_tkor\":-0.1,\"zd_tf\":0.0,\"age\"") && !ma(r7, "zd_pred"), "INT16_MIN pominiety; -0.1 i 0.0 poprawnie");
  // 8b. [3.58.37] zd_u: tylko z bitem 4, 0..100, tuz za zd_ruch / przed age
  wpis(18, 622, 618, 652, 7, 37);
  std::string r8 = rekord(probka(18));
  chk(ma(r8, "\"zd_tkor\":62.2,\"zd_tf\":61.8,\"zd_pred\":65.2,\"zd_ruch\":1,\"zd_u\":37,\"age\":["), "[3.58.37] bity 1|2|4: zd_u 37 za zd_ruch, przed age");
  printf("    %s\n", r8.c_str());
  wpis(19, 622, 618, 652, 5, 100); chk(ma(rekord(probka(19)), "\"zd_pred\":65.2,\"zd_u\":100,\"age\":[") && !ma(rekord(probka(19)), "zd_ruch"), "[3.58.37] bity 1|4 bez ruchu: zd_u 100 bez zd_ruch");
  wpis(20, 0, 0, 0, 4, 0); chk(ma(rekord(probka(20)), "\"zd_u\":0,\"age\":[") && !ma(rekord(probka(20)), "zd_tkor"), "[3.58.37] tylko bit 4: zd_u 0 (zero to wartosc, nie brak)");
  wpis(21, 622, 618, 652, 3, 55); chk(!ma(rekord(probka(21)), "zd_u"), "[3.58.37] bez bitu 4: zd_u pominiete mimo uProc 55 (tryb 1)");
  wpis(22, 622, 618, 652, 7, 255); chk(!ma(rekord(probka(22)), "zd_u"), "[3.58.37] bit 4 ale uProc 255 (brak) -> pominiete");
  wpis(23, 622, 618, 652, 7, 101); chk(!ma(rekord(probka(23)), "zd_u"), "[3.58.37] uProc > 100 (smiec) -> pominiete");
  { FILE* f = fopen("rekord_u.json", "w"); fprintf(f, "{%s}", r8.c_str()); fclose(f); }
  // 9. nonce niegotowy -> nic
  g_telemetrySessionNonceReady = false; chk(!ma(rekord(probka(11)), "zd_"), "nonce niegotowy: brak pol"); g_telemetrySessionNonceReady = true;
  // 10. maly bufor: funkcja zwraca false, nie pisze poza buforem
  { char buf[200] = {}; size_t used = 0; bool first = true; bool okk = telemetryAppendPathForSample(probka(11), buf, sizeof(buf), used, first); chk(!okk && used == sizeof(buf), "za maly bufor: false, used == cap (bez przepelnienia)"); }
  chk(g_mux == 0, "portENTER/EXIT_CRITICAL sparowane");
  // JSON do walidacji w uruchom_testy.sh
  FILE* f = fopen("rekord_zd.json", "w"); fprintf(f, "{%s}", r1.c_str()); fclose(f);
  f = fopen("rekord_bez.json", "w"); fprintf(f, "{%s}", r0.c_str()); fclose(f);
  static_assert(sizeof(TelemetrySample) == 80, "TelemetrySample musi miec 80 B");
  chk(sizeof(TelemetrySample) == 80 && sizeof(ZdProbkaBoczna) == 12, "TelemetrySample 80 B (ABI nietkniete); ZdProbkaBoczna == 12 B z uProc (ring 64 -> 768 B RAM, tyle samo co 3.58.36 po wyrownaniu)");
  printf("%d bledow\n", bl); return bl ? 1 : 0;
}
// definicja zdBocznyZapisz jest w wycinku regulatora (test_regulator_zd.cpp); tu tylko prototyp z firmware
[[maybe_unused]] static void zdBocznyZapisz(uint32_t) {}
