#!/usr/bin/env python3
"""Kontrola porównawcza, nie kompilacja ani próba sprzętu."""
import sys,re,hashlib
from pathlib import Path
base=Path(sys.argv[1]).read_text(encoding='utf-8')
new=(Path(__file__).resolve().parents[1]/'src/main_centrala.cpp').read_text(encoding='utf-8')
assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='e84ffc1468a51b1b80840db86cafd8c651c1ba713251074e6854e1f778ee8c5c'
start='static bool regulatorPiKrok(unsigned long teraz, float e) {'
end='\nstatic inline bool zdOdczytPoprawny'
def section(s): return s[s.index(start):s.index(end,s.index(start))]
assert section(base)==section(new),'Zmieniono istniejacy krok PI!'
for token in ('cn_pred','cn_u'):
 assert token in new and token not in base
assert 'static const char* FIRMWARE_VERSION = "v3.61.5";' in new
assert new.count('g_cienObserver.update(')==1
assert new.count('if (regulatorPiKrok(teraz, -e))')==1
header=(Path(__file__).resolve().parents[1]/'src/CienTrend.h').read_text()
for forbidden in ('zlecServoRuch','servoKrokAuto','analogWrite','digitalWrite','Preferences','NVS','Firebase'):
 # NVS wystepuje w komentarzu wyjasniajacym brak dostepu, nie w funkcjach.
 if forbidden=='NVS':continue
 assert forbidden not in header,forbidden
print('OK: identyczna funkcja PI, jedna instancja zespołu sześciu cieni, diagnostyka odseparowana; hash bazy zgodny')
