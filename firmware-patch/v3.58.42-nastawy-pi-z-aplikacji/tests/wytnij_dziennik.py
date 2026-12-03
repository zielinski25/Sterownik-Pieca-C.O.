#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""[3.58.36] Wycina 1:1 z main_centrala.cpp: kolejke dziennika nastaw (UST_LOG_FB_MAX .. ustLogFbOczekuje())
oraz fbWyslijLogUstawien(). Uzycie: wytnij_dziennik.py <main_centrala.cpp> <wyjscie.h>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
a = s.index('#define UST_LOG_FB_MAX 16'); b = s.index('uint8_t ustLogFbOczekuje() { return g_ustLogFbCount; }\n', a) + len('uint8_t ustLogFbOczekuje() { return g_ustLogFbCount; }\n')
kolejka = s[a:b]
c = s.index('bool fbWyslijLogUstawien() {'); d = s.index('\n}\n', c) + 3
wys = s[c:d]
assert 'ustLogFbDodaj' in kolejka and 'portENTER_CRITICAL' in kolejka and '/piec/ustawienia_log/' in wys
open(sys.argv[2], 'w', encoding='utf-8').write(kolejka + '\n' + wys)
print('wyciete: kolejka dziennika nastaw (%d linii) + fbWyslijLogUstawien (%d linii)' % (kolejka.count('\n'), wys.count('\n')))
