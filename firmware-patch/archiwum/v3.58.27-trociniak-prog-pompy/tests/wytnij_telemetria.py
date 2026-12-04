#!/usr/bin/env python3
"""Wycina z main_centrala.cpp 3.58.27 blok MIESZADLO-TELEMETRIA (3.58.24) oraz fragment
telemetryBuildSnapshot() ustawiajacy stateBits (teraz z zatrzaskiem pompy g_pompaBylaOdProbki).
Uzycie: wytnij_telemetria.py <main_centrala.cpp> <wyjscie.h>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
if 'const char* FIRMWARE_VERSION = "v3.58.27";' not in t:
    sys.exit('brak FIRMWARE_VERSION = "v3.58.27"')
def wytnij(poczatek, koniec, zawiera_koniec=False):
    if t.count(poczatek) != 1:
        sys.exit("nie ma dokladnie jednego: %r (%d)" % (poczatek[:60], t.count(poczatek)))
    i = t.index(poczatek); j = t.index(koniec, i)
    if zawiera_koniec: j += len(koniec)
    return t[i:j]
blok = wytnij("// --- MIESZADLO-TELEMETRIA-POCZATEK ---", "// --- MIESZADLO-TELEMETRIA-KONIEC ---\n", True)
frag = wytnij("  static constexpr uint16_t TELEMETRY_STATE_PUMP_ON = (1U << 0);",
              "  out.stateBits |= telemetryMieszadloBit(mieszadloAktywnyStan, g_mieszadloByloOdProbki);\n", True)
if "g_pompaBylaOdProbki = false;" not in frag or "pompaJestWlaczona() || g_pompaBylaOdProbki" not in frag:
    sys.exit("fragment stateBits nie ma zatrzasku pompy 3.58.27")
frag_fn = ("// fragment telemetryBuildSnapshot() 1:1 - stateBits (atrapy globali dostarcza test)\n"
           "static void telemetryWypelnijState(TelemetrySample &out) {\n" + frag + "}\n")
out = ("// WYCINEK z main_centrala.cpp v3.58.27: bity pompy i mieszadla w stateBits - wygenerowany przez wytnij_telemetria.py.\n"
       + blok + "\n" + frag_fn)
open(dst, "w", encoding="utf-8").write(out)
print("zapisano %s (%d linii)" % (dst, out.count("\n")))
