#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.38 (ZGUBIONA KOMENDA w /piec/cmd + TRYB PI PO RESTARCIE).
#   A.  g++: regulator PI (regresja 3.58.34-37).
#   A2. g++: regulator zdarzeniowy (regresja).
#   A3. g++: Telegram (regresja 3.58.32-36).
#   A4. g++: rekord telemetrii (regresja 3.58.33-37, zd_u).
#   A5. g++: dziennik nastaw (regresja 3.58.36).
#   A6. g++: [3.58.38] kolejnosc wykonaj -> DELETE -> ACK w checkFirebaseCommands (wycinek 1:1 z pliku, atrapy Firebase):
#       druga komenda wpisana zaraz po ACK NIE ginie; DELETE nieudany -> duplicate bez ponownego wykonania; ACK nieudany po
#       udanym DELETE -> g_fbAckZalegly i ACK przy pustym gniezdzie; straznik trybu regulatora po restarcie (2 zostaje 2, 3 -> 0).
#   B.  node --check WWW; znaczniki 3.58.38; bloki nietkniete identyczne z 3.58.37 (regulatory, serwa, WWW, spool, status Firebase,
#       dziennik nastaw, TelemetrySample, ustawParametrPieca, wykonajKomendePanelu); patch = 8 kawalkow.
#   B2. plik = 3.58.37 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35838_test"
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
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tel" test_telemetria_zd.cpp && (cd "$ROB" && ./t_tel | grep '3.58.37\|bledow' | sed 's/^/    /'); then :; else echo "    BLAD: test_telemetria_zd"; BLEDY=$((BLEDY+1)); fi
node -e "const r=Object.values(JSON.parse(require('fs').readFileSync('$ROB/rekord_u.json','utf8')))[0]; if (!(Number.isInteger(r.zd_u) && r.zd_u>=0 && r.zd_u<=100 && r.zd_ruch===1 && typeof r.zd_pred==='number')) throw new Error(JSON.stringify(r)); console.log('    [OK] rekord_u.json: poprawny JSON, zd_u='+r.zd_u+' (liczba calkowita 0..100), zd_pred='+r.zd_pred)" || { echo "    BLAD: rekord_u.json"; BLEDY=$((BLEDY+1)); }

echo
echo "=== A5. g++: dziennik nastaw -> Firebase (kolejka + wysylka) ==="
python3 wytnij_dziennik.py "$CPP_ABS" "$ROB/dziennik_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_dz" test_dziennik_nastaw.cpp && (cd "$ROB" && ./t_dz | grep -v '^LOG ' | sed 's/^/    /'); then :; else echo "    BLAD: test_dziennik_nastaw"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_dz_san" test_dziennik_nastaw.cpp 2>/dev/null && (cd "$ROB" && ./t_dz_san | tail -1 | sed 's/^/    [ASan+UBSan] /'); then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== A6. g++: [3.58.38] checkFirebaseCommands — DELETE przed ACK, zalegly ACK, straznik trybu po restarcie ==="
python3 wytnij_komendy_fb.py "$CPP_ABS" "$ROB/komendy_fb_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_cmd" test_komendy_fb.cpp && "$ROB/t_cmd" | sed 's/^/    /'; then :; else echo "    BLAD: test_komendy_fb"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_cmd_san" test_komendy_fb.cpp 2>/dev/null && "$ROB/t_cmd_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.38, bloki nietkniete = 3.58.37 ==="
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
if node --check "$ROB/www2.js"; then echo "    [OK] node --check: <script> strony WWW bez bledow skladni"; else echo "    BLAD: skladnia JS (strona WWW)"; BLEDY=$((BLEDY+1)); fi
python3 - "$CPP_ABS" <<'PY' || BLEDY=$((BLEDY+1))
import sys
s = open(sys.argv[1], encoding='utf-8').read()
kod = '\n'.join(l for l in s.split('\n') if not l.lstrip().startswith('//'))
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.38";') == 1, 'FIRMWARE_VERSION = "v3.58.38"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.37 -> v3.58.38') and '[v3.58.38 ZGUBIONA-KOMENDA] — 2026-12-02' in s and '[v3.58.38 TRYB-PI-PO-RESTARCIE] — 2026-12-02' in s, 'naglowek i historia zmian 3.58.38')
spr(kod.count('if (trybRegSerw > 2) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;') == 1 and 'if (trybRegSerw > 1) trybRegSerw' not in kod, 'wczytajUstawienia: straznik trybu regulatora > 2 (PI przezywa restart)')
spr(kod.count('bool                g_fbAckZalegly = false;') == 1, 'flaga g_fbAckZalegly zadeklarowana raz')
i_f = kod.index('void checkFirebaseCommands() {'); f = kod[i_f:i_f + 20000]
i_exe = f.index('wykonajKomendePanelu(cmd, wynikOk, wynikBlad);'); i_del = f.index('fbDatabase.remove(fbAsyncClient, "/piec/cmd", fbDelResult);'); i_ack = f.index('if (!fbSendCommandAck(lastFirebaseCmdId, lastFirebaseCmdText, lastFirebaseCmdOk, lastFirebaseCmdError)) {', i_exe)
spr(i_exe < i_del < i_ack, 'checkFirebaseCommands: wykonaj -> DELETE /piec/cmd -> ACK (w tej kolejnosci)')
spr(f.count('fbSendCommandAck(') == 2, 'checkFirebaseCommands: ACK w 2 miejscach (zalegly przy pustym gniezdzie + po DELETE), brak ACK przed DELETE')
spr('g_fbAckZalegly = fbCmdUsunieta;' in f and 'g_fbAckZalegly = false;' in f and 'if (g_fbAckZalegly && lastFirebaseCmdId.length() > 0)' in f, 'zalegly ACK: ustawiany tylko po udanym DELETE, ponawiany przy pustym gniezdzie, kasowany po udanym ACK')
spr(f.index('if (g_fbAckZalegly && lastFirebaseCmdId.length() > 0)') < i_exe, 'zalegly ACK sprawdzany PRZED parsowaniem komendy (galaz "null")')
p37 = sys.argv[1].replace('v3.58.38-zgubiona-komenda-tryb-po-restarcie', 'v3.58.37-powietrze-pi-wykres')
try:
    s37 = open(p37, encoding='utf-8').read()
except OSError:
    s37 = None
if s37:
    def blok(t, a, b):
        i = t.index(a); return t[i:t.index(b, i)]
    STR_OLD = '  if (trybRegSerw > 1) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;                                                                   // [v3.58.30]'
    STR_NEW = '  if (trybRegSerw > 2) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;                                                                   // [v3.58.30] [v3.58.38] 2 = PI (bylo > 1: PI ginal po restarcie)'
    spr(blok(s, 'static const char* FIRMWARE_VERSION = "v3.58.3', 'String              lastFirebaseCmdId = "";')[50:] == blok(s37, 'static const char* FIRMWARE_VERSION = "v3.58.3', 'String              lastFirebaseCmdId = "";')[50:], 'od FIRMWARE_VERSION do lastFirebaseCmdId identyczne z 3.58.37')
    spr(blok(s, 'String              lastFirebaseCmdText', 'void sendStatusToFirebase() {') == blok(s37, 'String              lastFirebaseCmdText', 'void sendStatusToFirebase() {'), 'od lastFirebaseCmdText do sendStatusToFirebase (nastawy, ustawParametrPieca, regulatory 0-1-2, serwa, WWW, Telegram, spool, telemetria, wykonajKomendePanelu, dziennik nastaw) identyczne z 3.58.37')
    spr(blok(s, 'void sendStatusToFirebase() {', 'void checkFirebaseCommands() {') == blok(s37, 'void sendStatusToFirebase() {', 'void checkFirebaseCommands() {'), 'sendStatusToFirebase, fbSendCommandAck identyczne z 3.58.37')
    E = '// [FIX-LATENCY, 2026-09-13] Komenda zostala wlasnie wykonana'
    spr(s[s.index(E):] == s37[s37.index(E):].replace(STR_OLD, STR_NEW), 'od konca checkFirebaseCommands do konca pliku (tgTaskFn, wczytajUstawienia, setup/loop) identyczne z 3.58.37 poza straznikiem trybu')
    spr(blok(s, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', '// DATA I CZAS') == blok(s37, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', '// DATA I CZAS'), 'ustawParametrPieca identyczne z 3.58.37')
    spr(blok(s, 'R"PIECHTML(', ')PIECHTML";') == blok(s37, 'R"PIECHTML(', ')PIECHTML";'), 'WWW (PWA) bajt w bajt jak 3.58.37')
    pt = open(sys.argv[1].replace('src/main_centrala.cpp', 'main_centrala-v3.58.37-do-v3.58.38.patch'), encoding='utf-8').read()
    hunki = pt.split('\n@@ ')[1:]
    zle = [h.split('\n')[0] for h in hunki if '3.58.38' not in '\n'.join(l for l in h.split('\n') if l.startswith('+'))]
    spr(len(hunki) == 8 and not zle, 'patch: %d kawalkow (naglowek, wersja, flaga, puste gniazdo, duplicate, DELETE, ACK, straznik), kazdy oznaczony 3.58.38 (%s)' % (len(hunki), zle or 'ok'))
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.37-powietrze-pi-wykres/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.37-powietrze-pi-wykres/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.37) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.37-do-v3.58.38.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.37 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.37-powietrze-pi-wykres — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
