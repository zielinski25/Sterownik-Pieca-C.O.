#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wycina 1:1 z main_centrala.cpp 3.58.33: enum TelemetryChannel + struct TelemetrySample (+ stale TEMP_DIAG/SIM),
boczny ring ZdProbkaBoczna + zdBocznyOdczyt, telemetryJsonAppend, telemetryFormatRecordId, telemetryAppendPathForSample.
Uzycie: wytnij_telemetria.py <main_centrala.cpp> <wyjscie.h>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def blok(a, b):
    i = s.index(a); j = s.index(b, i)
    return s[i:j]
def fn(start):
    a = s.index(start); b = s.index('\n}\n', a) + 3
    return s[a:b]
kanaly = blok('enum TelemetryChannel : uint8_t {', 'enum TelemetrySourceStatus : uint8_t {')
probka = blok('// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.\nstruct TelemetrySample {', 'static int16_t encodeTempDiag(')
ring = blok('struct ZdProbkaBoczna {', '// Wpiete do schedulera (dodajZadanie), co HISTORIA_PROBKA_MS.')
ja = fn('static void telemetryJsonAppend(char *buf, size_t cap, size_t &used, const char *fmt, ...) {')
rid = fn('static void telemetryFormatRecordId(const TelemetrySample &s, char *out, size_t outCap) {')
rec = fn('static bool telemetryAppendPathForSample(const TelemetrySample &s, char *buf, size_t cap, size_t &used, bool &first) {')
assert 'zd_tkor' in rec and 'zdBocznyOdczyt' in rec and 'static void zdBocznyZapisz(uint32_t seq);' in ring
out = kanaly + '\n' + probka + '\n' + ring + '\n' + ja + '\n' + rid + '\n' + rec
open(sys.argv[2], 'w', encoding='utf-8').write(out)
print('wyciete: TelemetryChannel, TelemetrySample, ZdProbkaBoczna/zdBocznyOdczyt, telemetryJsonAppend, telemetryFormatRecordId, telemetryAppendPathForSample (%d linii)' % out.count('\n'))
