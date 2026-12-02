#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.36 (DZIENNIK NASTAW W FIREBASE + potwierdzenie zmiany trybu regulatora w Telegramie).
#   A.  g++: regulator PI 3.58.34 (regresja, test bez zmian). A2. regulator zdarzeniowy (regresja).
#   A3. g++: Telegram — menu wyboru trybu regulatora (reg_menu / reg_wyb_N / TAK-NIE), brak przyciskow przelaczajacych
#       od razu; nastawy wg trybu (3.58.35) i przyciski -/+ (3.58.32-34) — regresja.
#   A4. g++: rekord telemetrii (regresja).
#   A5. g++: kolejka dziennika nastaw + fbWyslijLogUstawien() (sciezka, JSON, FIFO, przepelnienie, blad sieci).
#   B.  node --check obu <script> WWW (bez zmian w 3.58.36); znaczniki 3.58.36; dispatcher callbackow Telegram;
#       zrodlo zmiany w 4 miejscach; bloki nietkniete identyczne z 3.58.35 (regulatory, serwa, WWW, spool, telemetria).
#   B2. plik = 3.58.35 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35836_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: regulator PI 3.58.34 na tym pliku — regresja (wycinek z $CPP_ABS) ==="
python3 wytnij_regulator.py "$CPP_ABS" "$ROB/regulator_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_pi" test_regulator_pi.cpp && "$ROB/t_pi" | sed 's/^/  /'; then :; else echo "    BLAD: test_regulator_pi"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_pi_san" test_regulator_pi.cpp 2>/dev/null && "$ROB/t_pi_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== A2. g++: regulator zdarzeniowy 3.58.33 (tryb 1) — regresja ==="
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_reg" test_regulator_zd.cpp && "$ROB/t_reg" | tail -1 | sed 's/^/    /'; then :; else echo "    BLAD: test_regulator_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== A3. g++: Telegram — menu wyboru trybu regulatora + regresja nastaw/przyciskow ==="
python3 wytnij_telegram.py "$CPP_ABS" "$ROB/telegram_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tg" test_telegram_przyciski.cpp && (cd "$ROB" && ./t_tg | grep -v '^LOG ' | grep '3.58.36\|bledow' | sed 's/^/    /'); then :; else echo "    BLAD: test_telegram_przyciski"; BLEDY=$((BLEDY+1)); fi
for k in kb_reg kb_kat kb_regmenu kb_regwyl; do node -e "const k=JSON.parse(require('fs').readFileSync('$ROB/$k.json','utf8')); for (const r of k.inline_keyboard) for (const b of r) { if (Buffer.byteLength(b.callback_data)>64) throw new Error('callback_data > 64 B: '+b.callback_data); } console.log('    [OK] $k.json: poprawny JSON, ' + k.inline_keyboard.length + ' wierszy, callback_data <= 64 B')" || { echo "    BLAD: $k.json"; BLEDY=$((BLEDY+1)); }; done

echo
echo "=== A4. g++: rekord telemetrii 3.58.33 — regresja ==="
python3 wytnij_telemetria.py "$CPP_ABS" "$ROB/telemetria_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tel" test_telemetria_zd.cpp && (cd "$ROB" && ./t_tel | tail -1 | sed 's/^/    /'); then :; else echo "    BLAD: test_telemetria_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== A5. g++: dziennik nastaw -> Firebase (kolejka + wysylka) ==="
python3 wytnij_dziennik.py "$CPP_ABS" "$ROB/dziennik_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_dz" test_dziennik_nastaw.cpp && (cd "$ROB" && ./t_dz | grep -v '^LOG ' | sed 's/^/    /'); then :; else echo "    BLAD: test_dziennik_nastaw"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_dz_san" test_dziennik_nastaw.cpp 2>/dev/null && (cd "$ROB" && ./t_dz_san | tail -1 | sed 's/^/    [ASan+UBSan] /'); then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.36, dispatcher Telegram, bloki nietkniete = 3.58.35 ==="
python3 - "$CPP_ABS" "$ROB" <<'PY' || BLEDY=$((BLEDY+1))
import sys, re
s = open(sys.argv[1], encoding='utf-8').read(); rob = sys.argv[2]
h = s[s.index('R"PIECHTML('):s.index(')PIECHTML";')]
sc = re.findall(r'<script>(.*?)</script>', h, re.S)
open(rob + '/www.js', 'w', encoding='utf-8').write(sc[0])
f = s[s.index('const char WIFI_STRONA_HTML_FOOTER[] PROGMEM = R"HTML('):s.index(')HTML";', s.index('const char WIFI_STRONA_HTML_FOOTER[]'))]
sc2 = re.findall(r'<script>(.*?)</script>', f, re.S)
open(rob + '/www2.js', 'w', encoding='utf-8').write('\n'.join(sc2))
print('    wyciete: <script> PWA (%d B), <script> strona WWW (%d B, %d blokow)' % (len(sc[0]), sum(len(x) for x in sc2), len(sc2)))
PY
if node --check "$ROB/www.js"; then echo "    [OK] node --check: <script> panelu PWA bez bledow skladni"; else echo "    BLAD: skladnia JS (PWA)"; BLEDY=$((BLEDY+1)); fi
if node --check "$ROB/www2.js"; then echo "    [OK] node --check: <script> strony WWW (dialogi + Ustawienia) bez bledow skladni"; else echo "    BLAD: skladnia JS (strona WWW)"; BLEDY=$((BLEDY+1)); fi
python3 - "$CPP_ABS" <<'PY' || BLEDY=$((BLEDY+1))
import sys
s = open(sys.argv[1], encoding='utf-8').read()
kod = '\n'.join(l for l in s.split('\n') if not l.lstrip().startswith('//'))
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.36";') == 1, 'FIRMWARE_VERSION = "v3.58.36"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.35 -> v3.58.36') and '[v3.58.36 DZIENNIK-NASTAW-FIREBASE] — 2026-12-02' in s, 'naglowek i historia zmian 3.58.36')
# dziennik nastaw
spr(kod.count('ustLogFbDodaj(pole, w);') == 1 and kod.index('zapiszLogUstawien("ZMIANA pole=" + pole') < kod.index('ustLogFbDodaj(pole, w);') < kod.index('zapiszLogUstawien("ZMIANA pole=" + pole') + 200, 'ustawParametrPieca: ustLogFbDodaj tuz po zapiszLogUstawien (tylko udane zmiany, bez "rozpalanie")')
spr(kod.count('ustawZrodloUstawien("www");') == 1 and kod.count('ustawZrodloUstawien("app");') == 1 and kod.count('ustawZrodloUstawien("lan");') == 1 and kod.count('ustawZrodloUstawien("tg");') == 1, 'zrodlo zmiany ustawiane w 4 miejscach: www (/api/ustawienia-set), app (/piec/cmd), lan (/api/lan/cmd), tg (TG_USTAW*)')
i_app = kod.index('ustawZrodloUstawien("app");'); spr(kod.index('wykonajKomendePanelu(cmd, wynikOk, wynikBlad);') > i_app and kod.index('wykonajKomendePanelu(cmd, wynikOk, wynikBlad);') - i_app < 120, 'app: zrodlo ustawione tuz przed wykonajKomendePanelu w checkFirebaseCommands')
spr(kod.count('bool fbWyslijLogUstawien() {') == 1 and kod.count('fbWyslijLogUstawien();') == 1 and 'if (ustLogFbOczekuje() > 0 && TG_ITER_HAS_BUDGET(tgIterStartMs) && !fbBlockedThisIter) {' in kod, 'fbWyslijLogUstawien wolane raz, w tgTaskFn, za bramka TG_ITER_HAS_BUDGET/fbBlockedThisIter')
i_tg = kod.index('void tgTaskFn('); spr(kod.index('fbWyslijLogUstawien();') > i_tg and kod.index('fbWyslijLogUstawien();') > kod.index('checkFirebaseCommands();', i_tg), 'wysylka dziennika po checkFirebaseCommands() w tej samej iteracji')
spr(kod.count('AsyncResult         g_fbUstLogResult;') == 1 and kod.count('"/piec/ustawienia_log/%s/%s-%s"') == 1 and kod.count('"/piec/ustawienia_log/bez-czasu/%lu-%s"') == 1, 'osobny AsyncResult + sciezki /piec/ustawienia_log/<data>/<godz>-<pole> i /bez-czasu/')
# ostrzezenie Telegram przy zmianie trybu
spr(kod.count('byte poprzedniTrybRegSerwTg = 255;') == 1 and kod.count('REGULATOR SERW WYŁĄCZONY') == 1 and kod.count('tag=TG akcja=powiadom_tryb_reg') == 1 and kod.index('poprzedniTrybRegSerwTg == 255') > i_tg and kod.index('poprzedniTrybRegSerwTg == 255') < kod.index('alarmOgrzewanieWlaczone != poprzedniAlarmCOTg', i_tg), 'ostrzezenie o zmianie trybu regulatora: w tgTaskFn (Core 0), przed blokiem alarmow, pierwsza iteracja tylko zapamietuje')
# dispatcher callbackow
d0 = kod.index('TgDeferCmd doKolejki = TG_NONE;'); d1 = kod.index('if (doKolejki != TG_NONE) tgKolejkujAlboOdpowiedzBledem', d0); disp = kod[d0:d1]
spr('doKolejki = TG_REG_ZD_WL' not in disp and 'doKolejki = TG_REG_ZD_WYL' not in disp, 'dispatcher: zadnego bezposredniego TG_REG_ZD_WL/WYL')
spr('cbData == "reg_menu" || cbData == "reg_zd_wl")           doKolejki = TG_REG_MENU;' in disp and 'cbData == "reg_wyb_0" || cbData == "reg_zd_wyl" || cbData == "ust_trybRegSerw_0") doKolejki = TG_REG_WYL_CONFIRM;' in disp, 'dispatcher: reg_menu/reg_zd_wl -> menu wyboru; reg_wyb_0/reg_zd_wyl/ust_trybRegSerw_0 -> TAK/NIE')
spr('cbData == "reg_wyb_1" || cbData == "ust_trybRegSerw_1") { tgQueuedUstaw = "trybRegSerw 1"; doKolejki = TG_USTAW_BTN; }' in disp and 'cbData == "reg_wyb_2" || cbData == "ust_trybRegSerw_2") { tgQueuedUstaw = "trybRegSerw 2"; doKolejki = TG_USTAW_BTN; }' in disp and 'cbData == "reg_wyl_tak")                                 { tgQueuedUstaw = "trybRegSerw 0"; doKolejki = TG_USTAW_BTN; }' in disp, 'dispatcher: reg_wyb_1/2 i reg_wyl_tak -> TG_USTAW_BTN z gotowym trybRegSerw N')
spr(disp.index('cbData == "reg_wyb_0"') < disp.index('cbData.startsWith("ust_")'), 'dispatcher: ust_trybRegSerw_0 przechwycone PRZED ogolnym ust_ (stare przyciski tez przez potwierdzenie)')
spr(kod.count('cbData == "reg_wyl_nie"') == 1 and kod.index('cbData == "reg_wyl_nie"') < d0, 'reg_wyl_nie obsluzone od razu (anulowanie bez kolejki, jak clr_logs_no)')
spr(kod.count('case TG_REG_MENU:') == 1 and kod.count('case TG_REG_WYL_CONFIRM:') == 1 and kod.count('sendTelegramRegMenu();') == 1 and kod.count('sendTelegramConfirmRegWyl();') == 1, 'executor: TG_REG_MENU -> sendTelegramRegMenu, TG_REG_WYL_CONFIRM -> sendTelegramConfirmRegWyl')
spr(kod.count('tgPrzyciskZmienTrybRegulatora();') == 2 and kod.count('\\"ust_trybRegSerw_') == 0 and kod.count('\\"reg_zd_wyl\\"') == 0 and kod.count('\\"reg_zd_wl\\"') == 0, 'menu Tryb Serwa i /nastawy: przycisk „zmien tryb…” x2, zadnego ust_trybRegSerw_N / reg_zd_* w klawiaturach')
# WWW bez zmian
spr(kod.count('function regNastawaUzywana(') == 2 and kod.count('nastawaRegUzywana("') == 14, 'WWW/Telegram 3.58.35 (nastawy wg trybu) bez zmian')
p35 = sys.argv[1].replace('v3.58.36-dziennik-nastaw-firebase', 'v3.58.35-nastawy-wg-trybu')
try:
    s35 = open(p35, encoding='utf-8').read()
except OSError:
    s35 = None
if s35:
    def blok(t, a, b):
        i = t.index(a); return t[i:t.index(b, i)]
    spr(blok(s, 'void servo() {', 'String buildTelegramStatusReport() {') == blok(s35, 'void servo() {', 'String buildTelegramStatusReport() {'), 'servo()/servoKrokAuto()/regulatory 0-1-2/JSON/Telegram status/alarmy identyczne z 3.58.35')
    spr(blok(s, 'R"PIECHTML(', ')PIECHTML";') == blok(s35, 'R"PIECHTML(', ')PIECHTML";') and blok(s, 'const char WIFI_STRONA_HTML_FOOTER[] PROGMEM = R"HTML(', ')HTML";') == blok(s35, 'const char WIFI_STRONA_HTML_FOOTER[] PROGMEM = R"HTML(', ')HTML";'), 'WWW (PWA + strona WWW) bajt w bajt jak 3.58.35')
    u = blok(s, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', '// DATA I CZAS').replace('    ustLogFbDodaj(pole, w);   // [v3.58.36] dziennik nastaw -> Firebase (wysylka z tgTaskFn)\n', '')
    spr(u == blok(s35, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', '// DATA I CZAS'), 'ustawParametrPieca = 3.58.35 + jedna linia ustLogFbDodaj (walidacja/zakresy/NVS bez zmian)')
    spr(blok(s, 'static int16_t encodeTempDiag(', 'byte minOdstepServo = 15;') == blok(s35, 'static int16_t encodeTempDiag(', 'byte minOdstepServo = 15;'), 'encodeTempDiag .. deklaracje nastaw identyczne z 3.58.35')
    spr(blok(s, 'static bool spoolR252EnsureDir() {', '// [v3.58.36] Nazwa trybu regulatora do przyciskow/komunikatow Telegram.') == blok(s35, 'static bool spoolR252EnsureDir() {', 'bool sendTelegramTrybMenu() {'), 'spool / Telegram do menu Tryb Serwa identyczne z 3.58.35')
    spr(blok(s, 'static bool tgParsujUstawPrzycisk(', 'void tgKolejkujAlboOdpowiedzBledem(') == blok(s35, 'static bool tgParsujUstawPrzycisk(', 'void tgKolejkujAlboOdpowiedzBledem(') and blok(s, 'void sendStatusToFirebase() {', 'bool fbSendCommandAck(') == blok(s35, 'void sendStatusToFirebase() {', 'bool fbSendCommandAck('), 'parser przyciskow / serializator / wysylka telemetrii i statusu identyczne z 3.58.35')
    spr(blok(s, '// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.', 'static int16_t encodeTempDiag(') == blok(s35, '// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.', 'static int16_t encodeTempDiag('), 'TelemetrySample (ABI spoola) identyczna z 3.58.35')
    pt = open(sys.argv[1].replace('src/main_centrala.cpp', 'main_centrala-v3.58.35-do-v3.58.36.patch'), encoding='utf-8').read()
    hunki = pt.split('\n@@ ')[1:]
    zle = [h.split('\n')[0] for h in hunki if '3.58.36' not in '\n'.join(l for l in h.split('\n') if l.startswith('+'))]
    spr(len(hunki) == 21 and not zle, 'patch: %d kawalkow, kazdy oznaczony 3.58.36 (%s)' % (len(hunki), zle or 'ok'))
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.35-nastawy-wg-trybu/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.35-nastawy-wg-trybu/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.35) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.35-do-v3.58.36.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.35 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.35-nastawy-wg-trybu — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
