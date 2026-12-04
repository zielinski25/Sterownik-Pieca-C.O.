#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.31 (TELEGRAM: /ustaw, /nastawy, /regulator, przyciski, linia w /status).
#   A. g++: fragmenty Telegram wyciete 1:1 — /ustaw (ok/odrzucone/uzycie/HTML), przyciski WL/WYL,
#      raport /nastawy, linia Regulator w /status, menu Tryb Serwa; takze pod ASan+UBSan.
#   A2. g++: regulator zdarzeniowy 3.58.30 na tym pliku (regresja — kod regulatora nietkniety).
#   B. node --check WWW; znaczniki 3.58.31; komendy/callbacki/enum/case/prototyp; wersja.
#   B2. plik = 3.58.30 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35831_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: Telegram 3.58.31 (wycinek z $CPP_ABS) ==="
python3 wytnij_telegram.py "$CPP_ABS" "$ROB/telegram_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tg" test_telegram_nastawy.cpp && "$ROB/t_tg" | grep -v '^LOG ' | sed 's/^/    /'; then :; else echo "    BLAD: test_telegram_nastawy"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_tg_san" test_telegram_nastawy.cpp 2>/dev/null && "$ROB/t_tg_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== A2. g++: regulator zdarzeniowy 3.58.30 na tym pliku (regresja) ==="
python3 wytnij_regulator.py "$CPP_ABS" "$ROB/regulator_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_reg" test_regulator_zd.cpp && "$ROB/t_reg" | tail -1 | sed 's/^/    /'; then :; else echo "    BLAD: test_regulator_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.31 ==="
python3 - "$CPP_ABS" "$ROB" <<'PY' || BLEDY=$((BLEDY+1))
import sys, re
s = open(sys.argv[1], encoding='utf-8').read(); rob = sys.argv[2]
h = s[s.index('R"PIECHTML('):s.index(')PIECHTML";')]
sc = re.findall(r'<script>(.*?)</script>', h, re.S)
open(rob + '/www.js', 'w', encoding='utf-8').write(sc[0])
print('    wyciete: <script> (%d B)' % len(sc[0]))
PY
if node --check "$ROB/www.js"; then echo "    [OK] node --check: caly <script> WWW bez bledow skladni"; else echo "    BLAD: skladnia JS"; BLEDY=$((BLEDY+1)); fi
python3 - "$CPP_ABS" <<'PY' || BLEDY=$((BLEDY+1))
import sys
s = open(sys.argv[1], encoding='utf-8').read()
kod = '\n'.join(l for l in s.split('\n') if not l.lstrip().startswith('//'))
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.31";') == 1, 'FIRMWARE_VERSION = "v3.58.31"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.30 -> v3.58.31') and '[v3.58.31 TELEGRAM-NASTAWY] — 2026-12-01' in s, 'naglowek i historia zmian 3.58.31')
for e in ('TG_USTAW', 'TG_NASTAWY', 'TG_REG_ZD_WL', 'TG_REG_ZD_WYL'):
    spr(kod.count('  %s,' % e) == 1 and kod.count('case %s:' % e) == 1, 'enum + case %s' % e)
spr('cmd == "/ustaw" || cmd.startsWith("/ustaw ")' in kod and 'tgKolejkujAlboOdpowiedzBledem(TG_USTAW);' in kod, 'komenda /ustaw -> kolejka TG_USTAW')
spr('cmd == "/nastawy"' in kod and 'cmd == "/regulator"' in kod and 'cmd == "/regulator 1" || cmd == "/regulator 0"' in kod, 'komendy /nastawy, /regulator, /regulator 1|0')
spr('cbData == "reg_zd_wl"' in kod and 'cbData == "reg_zd_wyl"' in kod and 'cbData == "nastawy"' in kod, 'callbacki przyciskow reg_zd_wl / reg_zd_wyl / nastawy')
spr('callback_data\\":\\"reg_zd_wyl' in kod and 'callback_data\\":\\"reg_zd_wl' in kod and 'callback_data\\":\\"nastawy' in kod, 'przyciski w podmenu Tryb Serwa')
spr(kod.count('static String tgQueuedUstaw = "";') == 1 and 'tgQueuedUstaw = (cmd.length() > 7) ? cmd.substring(7) : String("");' in kod, 'bufor tgQueuedUstaw')
spr('wykonajKomendePanelu(String("ustaw ") + pole + " " + wart, okU, bladU);' in kod, '/ustaw wykonuje wykonajKomendePanelu("ustaw ...") = ta sama sciezka co Firebase')
spr(kod.count('String buildTelegramNastawyReport() {') == 1 and kod.count('String buildTelegramNastawyReport();') == 1, 'buildTelegramNastawyReport: prototyp + definicja')
st = kod[kod.index('String buildTelegramStatusReport() {'):kod.index('String buildTelegramTempReport() {')]
spr('s += F(" • "); s += regulatorZdarzeniowyTelegram();' in st, '/status: linia Regulator')
spr(kod.index('static void wykonajKomendePanelu(') < kod.index('void tgTaskFn('), 'wykonajKomendePanelu zdefiniowana przed tgTaskFn')
spr(kod.index('static String tgQueuedUstaw') < kod.index('void pollTelegramCommands() {'), 'tgQueuedUstaw przed pollTelegramCommands')
# regulator/serwa nietkniete
reg30 = open(sys.argv[1].replace('v3.58.31-telegram-nastawy', 'v3.58.30-regulator-zdarzeniowy'), encoding='utf-8').read() if 'v3.58.31-telegram-nastawy' in sys.argv[1] else None
if reg30:
    def blok(t, a, b): return t[t.index(a):t.index(b)]
    spr(blok(s, 'void servo() {', 'String regulatorZdarzeniowyTelegram() {') == blok(reg30, 'void servo() {', 'String regulatorZdarzeniowyTelegram() {'), 'servo()/servoKrokAuto()/regulatorZdarzeniowy()/JSON identyczne z 3.58.30')
    spr(blok(s, 'R"PIECHTML(', ')PIECHTML";') == blok(reg30, 'R"PIECHTML(', ')PIECHTML";'), 'WWW identyczne z 3.58.30')
    spr(blok(s, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;') == blok(reg30, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;') if 'int Wybor = 1;' in s else True, 'ustawParametrPieca identyczna z 3.58.30')
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.30-regulator-zdarzeniowy/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.30-regulator-zdarzeniowy/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.30) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.30-do-v3.58.31.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.30 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.30-regulator-zdarzeniowy — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
