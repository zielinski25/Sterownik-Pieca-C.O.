#!/usr/bin/env python3
"""Wycina z main_centrala.cpp 3.58.24 blok MIESZADLO-TELEMETRIA (stala bitu + telemetryMieszadloBit())
oraz fragment telemetryBuildSnapshot() ustawiajacy stateBits (jako funkcja testowa).
Uzycie: wytnij_mieszadlo.py <main_centrala.cpp> <wyjscie.h>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
if 'const char* FIRMWARE_VERSION = "v3.58.24";' not in t:
    sys.exit('brak FIRMWARE_VERSION = "v3.58.24"')
def wytnij(poczatek, koniec, zawiera_koniec=False):
    if t.count(poczatek) != 1:
        sys.exit("nie ma dokladnie jednego: %r (%d)" % (poczatek[:60], t.count(poczatek)))
    i = t.index(poczatek); j = t.index(koniec, i)
    if zawiera_koniec: j += len(koniec)
    return t[i:j]
blok = wytnij("// --- MIESZADLO-TELEMETRIA-POCZATEK ---", "// --- MIESZADLO-TELEMETRIA-KONIEC ---\n", True)
frag = wytnij("  static constexpr uint16_t TELEMETRY_STATE_PUMP_ON = (1U << 0);",
              "  out.stateBits |= telemetryMieszadloBit(mieszadloAktywnyStan, g_mieszadloByloOdProbki);\n", True)
frag_fn = ("// fragment telemetryBuildSnapshot() 1:1 - stateBits (atrapy globali dostarcza test)\n"
           "static void telemetryWypelnijState(TelemetrySample &out) {\n" + frag + "}\n")
out = ("// WYCINEK z main_centrala.cpp v3.58.24: bit mieszadla w stateBits - wygenerowany przez wytnij_mieszadlo.py.\n"
       + blok + "\n" + frag_fn)
open(dst, "w", encoding="utf-8").write(out)
print("zapisano %s (%d linii)" % (dst, out.count("\n")))
