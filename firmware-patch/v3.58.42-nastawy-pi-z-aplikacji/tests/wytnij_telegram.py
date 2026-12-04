#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wycina 1:1 z main_centrala.cpp fragmenty Telegram 3.58.32: buildTelegramNastawyReport(), sendTelegramTrybMenu(),
tgWierszPM(), tgMenuNastawDlaPola(), sendTelegramNastawyMenu(), tgParsujUstawPrzycisk(), buildTelegramStatusReport()
oraz blok case TG_USTAW/TG_USTAW_BTN/TG_REG_ZD_*/TG_NASTAWY/TG_NAST_MENU_* z tgTaskFn (opakowany w tgCaseTest).
Uzycie: wytnij_telegram.py <main_centrala.cpp> <wyjscie.h>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def fn(start):
    a = s.index(start); b = s.index('\n}\n', a) + 3
    return s[a:b]
tab = fn('static bool nastawaRegUzywana(const char* pole, byte tryb) {') + '\n' + fn('static String nastawyRegNieuzywane(byte tryb) {') if 'static bool nastawaRegUzywana(' in s else ''   # [3.58.35]
rep = fn('String buildTelegramNastawyReport() {')
# [3.58.36] menu wyboru trybu regulatora + potwierdzenie; na PC __FlashStringHelper* -> String (atrapa F() zwraca String)
reg36 = ''
if 'bool sendTelegramRegMenu() {' in s:
    reg36 = (fn('static const __FlashStringHelper* tgTrybRegNazwa(byte tryb) {').replace('static const __FlashStringHelper* tgTrybRegNazwa', 'static String tgTrybRegNazwa')
             + '\n' + fn('static String tgPrzyciskZmienTrybRegulatora() {') + '\n' + fn('bool sendTelegramRegMenu() {') + '\n' + fn('bool sendTelegramConfirmRegWyl() {') + '\n')
menu = fn('bool sendTelegramTrybMenu() {')
wiersz = fn('static void tgWierszPM(')
strona = fn('static uint8_t tgMenuNastawDlaPola(')
nmenu = fn('bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {')
pars = fn('static bool tgParsujUstawPrzycisk(')
status = fn('String buildTelegramStatusReport() {')
c = s.index('          case TG_USTAW:'); d = s.index('          case TG_TRYB_AUTO:', c)
case = s[c:d]
assert 'case TG_NAST_MENU_KAT:' in case and 'case TG_USTAW_BTN:' in case
out = ('bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek = String());\n' + tab + '\n' + rep + '\n' + reg36 + menu + '\n' + wiersz + '\n' + strona + '\n' + nmenu + '\n' + pars + '\n' + status +
       '\nvoid tgCaseTest(TgDeferCmd tgCmd) { switch (tgCmd) {\n' + case + '\n default: break; } }\n')
open(sys.argv[2], 'w', encoding='utf-8').write(out)
print('wyciete: buildTelegramNastawyReport, sendTelegramTrybMenu, tgWierszPM, tgMenuNastawDlaPola, sendTelegramNastawyMenu, tgParsujUstawPrzycisk, buildTelegramStatusReport, case TG_USTAW..TG_NAST_MENU_KAT (%d linii)' % out.count('\n'))
