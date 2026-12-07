#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
OUT="${TMPDIR:-/tmp}/wygasanie_35843_test"
g++ -std=c++11 -Wall -Wextra -Werror -fsanitize=address,undefined -o "$OUT" test_wygasanie_rule.cpp
"$OUT"
python3 -m py_compile ../../../narzedzia/symuluj_alarm_wygasania.py
python3 - <<'PY'
from pathlib import Path
p=Path('../src/main_centrala.cpp')
s=p.read_text(encoding='utf-8')
checks={
 'wersja': 'FIRMWARE_VERSION = "v3.58.43"' in s,
 'status JSON': '"wygasanie\\":"' in s and '"wygasanie_wyciszone\\":"' in s and '"wygasanie_seq\\":"' in s,
 'globalne potwierdzenie': 'cmd == "wygasanie_mute"' in s and 'g_wygasanieWyciszone = true' in s,
 'nastawy NVS': 'config.putUChar("dolozU", dolozU)' in s and 'config.putUChar("dolozMin", dolozMin)' in s,
 'komenda /ustaw': 'pole == "dolozU"' in s and 'pole == "dolozMin"' in s,
 'Telegram': 'tag=WYGASANIE' in s and 'sendTelegramMessage(msgWygasanie)' in s,
 'maszyna stanów': '#include "WygasanieRule.h"' in s,
 'brak zmian PI w evaluatorze': 'regulatorPiKrok' not in s[s.index('static void wygasanieOceniaj(uint32_t terazMs, bool odczytOk) {'):s.index('// Diagnostyka do /api/status', s.index('static void wygasanieOceniaj(uint32_t terazMs, bool odczytOk) {'))],
}
for label, ok in checks.items():
 print(('OK' if ok else 'FAIL') + ': ' + label)
if not all(checks.values()):
 raise SystemExit(1)
PY
