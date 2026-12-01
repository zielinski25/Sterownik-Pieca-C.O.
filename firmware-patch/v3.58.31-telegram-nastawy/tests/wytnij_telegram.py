#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wycina 1:1 z main_centrala.cpp fragmenty Telegram 3.58.31: buildTelegramNastawyReport(),
sendTelegramTrybMenu(), buildTelegramStatusReport() oraz blok case TG_USTAW/TG_REG_ZD_* z tgTaskFn
(opakowany w funkcje tgCaseTest). Uzycie: wytnij_telegram.py <main_centrala.cpp> <wyjscie.h>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def fn(start):
    a = s.index(start); b = s.index('\n}\n', a) + 3
    return s[a:b]
rep = fn('String buildTelegramNastawyReport() {')
menu = fn('bool sendTelegramTrybMenu() {')
status = fn('String buildTelegramStatusReport() {')
c = s.index('          case TG_USTAW:'); d = s.index('          case TG_NASTAWY:', c)
case = s[c:d]
out = rep + '\n' + menu + '\n' + status + '\nvoid tgCaseTest(TgDeferCmd tgCmd) { switch (tgCmd) {\n' + case + '\n default: break; } }\n'
open(sys.argv[2], 'w', encoding='utf-8').write(out)
print('wyciete: buildTelegramNastawyReport, sendTelegramTrybMenu, buildTelegramStatusReport, case TG_USTAW/TG_REG_ZD_WL/TG_REG_ZD_WYL (%d linii)' % out.count('\n'))
