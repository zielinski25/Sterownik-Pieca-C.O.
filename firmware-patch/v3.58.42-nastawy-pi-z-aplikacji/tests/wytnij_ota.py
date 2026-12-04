#!/usr/bin/env python3
"""[3.58.39] Wycina 1:1 z main_centrala.cpp: otaGithubApiUrl(), otaGithubLatestUrl(), otaGithubDownloadUrl(), otaPobierzTag(),
sprawdzNajnowszaWersjeGithub() (od 'String otaGithubApiUrl() {' do konca sprawdzNajnowszaWersjeGithub).
Uzycie: wytnij_ota.py <main_centrala.cpp> <wyjscie.h>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
if not any(('static const char* FIRMWARE_VERSION = "v3.58.%d";' % v) in t for v in (39, 40, 41, 42)): sys.exit('brak FIRMWARE_VERSION = "v3.58.39"/"v3.58.40"')
i = t.index("String otaGithubApiUrl() {")
j = t.index("bool sprawdzNajnowszaWersjeGithub(String &tagOut, String &bladOut) {")
j = t.index("\n}\n", j) + 3
blok = t[i:j]
for musi in ("String otaGithubLatestUrl() {", "static int otaPobierzTag(const String &url, String &tagOut, String &bladOut) {", "/releases/latest", "/releases?per_page=1"):
    if musi not in blok: sys.exit("brak w wycinku: " + musi)
if blok.count("otaPobierzTag(") != 3: sys.exit("oczekiwano 3 wystapien otaPobierzTag (definicja + 2 wywolania)")
open(dst, "w", encoding="utf-8").write("// WYCINEK z main_centrala.cpp v3.58.39 - wygenerowany przez wytnij_ota.py.\n" + blok)
print("wyciete: otaGithubApiUrl, otaGithubLatestUrl, otaGithubDownloadUrl, otaPobierzTag, sprawdzNajnowszaWersjeGithub (%d linii)" % blok.count("\n"))
