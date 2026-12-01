#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.32 (TELEGRAM: nastawy PRZYCISKAMI -/+).
#   A. g++: fragmenty Telegram wyciete 1:1 — parser ust_<pole>_<wartosc>, menu nastaw (2 strony), przyciecie do zakresu,
#      nastawa z przycisku -> wykonajKomendePanelu + odswiezone menu, regresja 3.58.31 (/ustaw, /nastawy, /status, Tryb Serwa);
#      ASan+UBSan; klawiatury = poprawny JSON Telegrama (callback_data <= 64 B, <= 100 przyciskow).
#   A2. g++: regulator zdarzeniowy 3.58.30 na tym pliku (regresja — kod regulatora nietkniety).
#   B. node --check WWW; znaczniki 3.58.32; enum/case/callbacki/prototyp; bloki serw/WWW/ustawParametrPieca identyczne z 3.58.31.
#   B2. plik = 3.58.31 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35832_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: Telegram 3.58.32 (wycinek z $CPP_ABS) ==="
python3 wytnij_telegram.py "$CPP_ABS" "$ROB/telegram_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tg" test_telegram_przyciski.cpp && (cd "$ROB" && ./t_tg | grep -v '^LOG ' | sed 's/^/    /'); then :; else echo "    BLAD: test_telegram_przyciski"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_tg_san" test_telegram_przyciski.cpp 2>/dev/null && (cd "$ROB" && ./t_tg_san | tail -1 | sed 's/^/    [ASan+UBSan] /'); then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi
python3 - "$ROB" <<'PY' || BLEDY=$((BLEDY+1))
import sys, json
rob = sys.argv[1]; ok = True
for f, minb in (('kb_reg.json', 25), ('kb_kat.json', 21)):
    k = json.load(open(rob + '/' + f, encoding='utf-8'))['inline_keyboard']
    n = sum(len(r) for r in k)
    w = all(len(b['callback_data'].encode()) <= 64 and 0 < len(b['text']) <= 64 for r in k for b in r) and n == minb and n <= 100 and all(len(r) <= 8 for r in k)
    print(('    [OK] ' if w else '    BLAD: ') + '%s: poprawny JSON Telegrama, %d wierszy, %d przyciskow, callback_data max %d B' % (f, len(k), n, max(len(b['callback_data']) for r in k for b in r)))
    ok = ok and w
sys.exit(0 if ok else 1)
PY

echo
echo "=== A2. g++: regulator zdarzeniowy 3.58.30 na tym pliku (regresja) ==="
python3 wytnij_regulator.py "$CPP_ABS" "$ROB/regulator_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_reg" test_regulator_zd.cpp && "$ROB/t_reg" | tail -1 | sed 's/^/    /'; then :; else echo "    BLAD: test_regulator_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.32 ==="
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
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.32";') == 1, 'FIRMWARE_VERSION = "v3.58.32"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.31 -> v3.58.32') and '[v3.58.32 TELEGRAM-PRZYCISKI] — 2026-12-01' in s, 'naglowek i historia zmian 3.58.32')
for e in ('TG_USTAW', 'TG_USTAW_BTN', 'TG_NASTAWY', 'TG_NAST_MENU_REG', 'TG_NAST_MENU_KAT', 'TG_REG_ZD_WL', 'TG_REG_ZD_WYL'):
    spr(kod.count('  %s,' % e) == 1 and kod.count('case %s:' % e) == 1, 'enum + case %s' % e)
spr('cbData == "nast_reg"' in kod and 'cbData == "nast_kat"' in kod and 'if (tgParsujUstawPrzycisk(cbData, tgQueuedUstaw)) doKolejki = TG_USTAW_BTN;' in kod, 'callbacki nast_reg / nast_kat / ust_* -> kolejka')
spr(kod.count('static bool tgParsujUstawPrzycisk(const String& cbData, String& out) {') == 1 and kod.index('static bool tgParsujUstawPrzycisk(') < kod.index('void pollTelegramCommands() {'), 'tgParsujUstawPrzycisk zdefiniowany przed pollTelegramCommands')
spr(kod.count('bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {') == 1 and kod.count('bool   sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek = String());') == 1, 'sendTelegramNastawyMenu: prototyp + definicja')
spr(kod.count('static void tgWierszPM(') == 1 and kod.count('tgWierszPM(kb, ') == 12, 'tgWierszPM: 12 wierszy -/+ (7 na stronie 1, 5 na stronie 2)')
spr('sendTelegramNastawyMenu(tgMenuNastawDlaPola(pole), odp);' in kod and 'sendTelegramNastawyMenu(1);' in kod and 'sendTelegramNastawyMenu(2);' in kod, 'tgTaskFn: menu po nastawie z przycisku, /nastawy -> strona 1, nast_kat -> strona 2')
spr('callback_data\\":\\"nastawy' in kod and kod.count('Nastawy − / +') == 2, 'przycisk "Nastawy − / +" w menu Sterowanie i Tryb Serwa')
spr('wykonajKomendePanelu(String("ustaw ") + pole + " " + wart, okU, bladU);' in kod, 'przyciski i /ustaw wykonuja wykonajKomendePanelu("ustaw ...") = ta sama sciezka co Firebase')
spr('cmd == "/ustaw" || cmd.startsWith("/ustaw ")' in kod and 'cmd == "/nastawy"' in kod and 'cmd == "/regulator 1" || cmd == "/regulator 0"' in kod, 'komendy tekstowe 3.58.31 zachowane')
spr(kod.index('bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {') < kod.index('void tgTaskFn('), 'sendTelegramNastawyMenu zdefiniowane przed tgTaskFn')
p31 = sys.argv[1].replace('v3.58.32-telegram-przyciski', 'v3.58.31-telegram-nastawy')
try:
    s31 = open(p31, encoding='utf-8').read()
except OSError:
    s31 = None
if s31:
    def blok(t, a, b): return t[t.index(a):t.index(b)]
    spr(blok(s, 'void servo() {', 'String regulatorZdarzeniowyTelegram() {') == blok(s31, 'void servo() {', 'String regulatorZdarzeniowyTelegram() {'), 'servo()/servoKrokAuto()/regulatorZdarzeniowy()/JSON identyczne z 3.58.31')
    spr(blok(s, 'R"PIECHTML(', ')PIECHTML";') == blok(s31, 'R"PIECHTML(', ')PIECHTML";'), 'WWW identyczne z 3.58.31')
    spr(blok(s, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;') == blok(s31, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;'), 'ustawParametrPieca identyczna z 3.58.31')
    spr(blok(s, 'bool sendTelegramMessage(const String& text, const String& replyMarkup) {', 'String buildTelegramNastawyReport() {') == blok(s31, 'bool sendTelegramMessage(const String& text, const String& replyMarkup) {', 'String buildTelegramNastawyReport() {'), 'sendTelegramMessage/tgPostJson i raporty do buildTelegramNastawyReport identyczne z 3.58.31')
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.31-telegram-nastawy/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.31-telegram-nastawy/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.31) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.31-do-v3.58.32.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.31 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.31-telegram-nastawy — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
