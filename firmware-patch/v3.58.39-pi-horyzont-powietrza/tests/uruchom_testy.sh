#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.39 (PI: HORYZONT ~ POWIETRZE, TREND OD 10 PROBEK, EMA 0,4; OTA: zapasowe /releases/latest).
#   A.  g++: regulator PI (regresja 3.58.34-38 + sekcja D: zmiany 3.58.39 — trend od 10 probek skalowany n/31, EMA 0,4,
#       horyzont = wyprzedzenie * min(1, u/0,5) tylko w trybie 2, pole "wyprz" w JSON/Telegramie/logu).
#   A2. g++: regulator zdarzeniowy (regresja).
#   A3. g++: Telegram (regresja 3.58.32-36).
#   A4. g++: rekord telemetrii (regresja 3.58.33-37, zd_u).
#   A5. g++: dziennik nastaw (regresja 3.58.36).
#   A6. g++: checkFirebaseCommands (regresja 3.58.38: DELETE przed ACK, zalegly ACK, straznik trybu po restarcie).
#   A7. g++: [3.58.39] sprawdzNajnowszaWersjeGithub z atrapa HTTPClient: lista '[]' -> /releases/latest; blad HTTP bez 2. proby.
#   B.  node --check WWW; znaczniki 3.58.39; bloki nietkniete identyczne z 3.58.38 (nastawy, ustawParametrPieca, WWW, serwa, servo(),
#       PI mapowanie/krok, bramki i tryb 1 w regulatorZdarzeniowy, telemetria, Firebase, checkFirebaseCommands, OTA poza
#       sprawdzNajnowszaWersjeGithub, wczytajUstawienia, setup/loop); patch = 16 kawalkow.
#   B2. plik = 3.58.38 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35839_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: regulator PI 3.58.34 na tym pliku — regresja + [3.58.39] sekcja D (wycinek z $CPP_ABS) ==="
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
echo "=== A6. g++: checkFirebaseCommands — regresja 3.58.38 (DELETE przed ACK, zalegly ACK, straznik trybu po restarcie) ==="
python3 wytnij_komendy_fb.py "$CPP_ABS" "$ROB/komendy_fb_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_cmd" test_komendy_fb.cpp && "$ROB/t_cmd" | sed 's/^/    /'; then :; else echo "    BLAD: test_komendy_fb"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_cmd_san" test_komendy_fb.cpp 2>/dev/null && "$ROB/t_cmd_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== A7. g++: [3.58.39] sprawdzNajnowszaWersjeGithub — lista pusta -> zapasowe /releases/latest ==="
python3 wytnij_ota.py "$CPP_ABS" "$ROB/ota_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_ota" test_ota_github.cpp && "$ROB/t_ota" | sed 's/^/    /'; then :; else echo "    BLAD: test_ota_github"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_ota_san" test_ota_github.cpp 2>/dev/null && "$ROB/t_ota_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.39, bloki nietkniete = 3.58.38 ==="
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
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.39";') == 1, 'FIRMWARE_VERSION = "v3.58.39"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.38 -> v3.58.39') and '[v3.58.39 PI-HORYZONT-POWIETRZA] — 2026-12-03' in s and '[v3.58.39 OTA-ZAPASOWY-LATEST] — 2026-12-03' in s, 'naglowek i historia zmian 3.58.39')
spr(kod.count('static const float   ZD_ALPHA      = 0.4f;') == 1 and kod.count('static const uint8_t ZD_MIN_PROBEK = 10;') == 1 and kod.count('static const float   ZD_PI_WYPRZ_U = 0.5f;') == 1, 'stale: ZD_ALPHA 0,4, ZD_MIN_PROBEK 10, ZD_PI_WYPRZ_U 0,5')
spr(kod.count('if (zd.n < ZD_MIN_PROBEK) return 0.0f;') == 1 and kod.count('if (zd.n < ZD_OKNO_MIN + 1) v *= n / (float)(ZD_OKNO_MIN + 1);') == 1 and 'if (zd.n < 3) return 0.0f;' not in kod, 'zdNachylenie: od ZD_MIN_PROBEK probek, skalowanie n/31')
spr(kod.count('if (trybRegSerw == 2 && zd.u >= 0.0f) wyprz *= min(1.0f, zd.u / ZD_PI_WYPRZ_U);') == 1 and kod.count('zd.Tpred = zd.Tf + zd.v * wyprz / 60.0f;') == 1 and 'zd.v * (float)wyprzedzenieServo / 60.0f' not in kod, 'horyzont ~ powietrze tylko w trybie 2; Tpred z wyprz')
spr(kod.count('float wyprzEff = 0.0f;') == 1 and kod.count('j += F(",\\"wyprz\\":"); j += String((int)lroundf(zd.wyprzEff));') == 1 and kod.count('s += F(" K/h, za "); s += String((int)lroundf(zd.wyprzEff));') == 1 and kod.count('" wyprz=" + String((int)lroundf(zd.wyprzEff))') == 1, 'zd.wyprzEff w JSON "wyprz", Telegramie "za N min" i logu SERWO-PI')
spr(kod.count('String otaGithubLatestUrl() {') == 1 and kod.count('static int otaPobierzTag(const String &url, String &tagOut, String &bladOut) {') == 1 and kod.count('otaPobierzTag(otaGithubApiUrl(), tagOut, bladOut)') == 1 and kod.count('otaPobierzTag(otaGithubLatestUrl(), tagOut, bladLatest)') == 1, 'OTA: otaPobierzTag dla listy, przy 0 (brak tag_name) dla /releases/latest')
spr(kod.count('if (trybRegSerw > 2) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;') == 1, 'wczytajUstawienia: straznik trybu > 2 (3.58.38) bez zmian')
p38 = sys.argv[1].replace('v3.58.39-pi-horyzont-powietrza', 'v3.58.38-zgubiona-komenda-tryb-po-restarcie')
try:
    s38 = open(p38, encoding='utf-8').read()
except OSError:
    s38 = None
if s38:
    def blok(t, a, b, od=0):
        i = t.index(a, od); return t[i:t.index(b, i)]
    def rowne(a, b, opis):
        spr(blok(s, a, b) == blok(s38, a, b), opis)
    spr(blok(s, 'static const char* FIRMWARE_VERSION = "v3.58.3', 'static const float   ZD_ALPHA')[50:] == blok(s38, 'static const char* FIRMWARE_VERSION = "v3.58.3', 'static const float   ZD_ALPHA')[50:], 'od FIRMWARE_VERSION do stalych regulatora (nastawy, ustawParametrPieca, WWW, Telegram, spool, telemetria, serwa, servo(), servoKrokAuto) identyczne z 3.58.38')
    rowne('static const float   ZD_D_START', '  int celK = -1, celS = -1;', 'stale ZD (poza ALPHA/MIN_PROBEK), struct RegulatorZdStan identyczne z 3.58.38')
    rowne('static RegulatorZdStan zd;', 'static const uint8_t ZD_PI_ODSTEP_MIN = 5;', 'stale PI (kp/ki/leak/q/progi/odstep) identyczne z 3.58.38')
    rowne('static inline float zdPiA(int k)', 'static float zdNachylenie() {', 'zdPiA/zdPiD/zdPiUzPozycji/zdPiMapuj/zdPiUmin/zdPiUmax/regulatorPiKrok identyczne z 3.58.38')
    rowne('  float sx = 0, sy = 0, sxx = 0, sxy = 0;', '  float n = (float)zd.n;', 'zdNachylenie: regresja po ringu identyczna z 3.58.38')
    rowne('static inline float zdPoprawka(', '  zd.v = zdNachylenie();', 'zdPoprawka, regulatorZdarzeniowy do zd.v (pompa, nauka D, EMA, ring) identyczne z 3.58.38')
    rowne('  // bramki jak w servo()', '" pred=" + String(zd.Tpred, 1) +', 'regulatorZdarzeniowy: bramki, e = Tpred - zadana, wywolanie regulatorPiKrok identyczne z 3.58.38')
    rowne('" zad=" + String(temperatura_zadana_serwo)', '  j += F(",\\"n\\":"); j += String(zd.n);', 'tryb 1 (zam/otw/servoKrokAuto), regulatorZdarzeniowyJson do pola "n" identyczne z 3.58.38')
    rowne('  j += F(",\\"ruchy\\":");', '  s += F(" K/h, za ");', 'JSON od "ruchy", zdBocznyZapisz, Telegram do "trend" identyczne z 3.58.38')
    rowne('  s += F("°C, poprawka ");', 'String otaGithubApiUrl() {', 'od Telegramu regulatora do OTA (alarmy, Firebase status, checkFirebaseCommands, telemetria, dziennik nastaw) identyczne z 3.58.38')
    spr(blok(s, 'String otaGithubDownloadUrl(const String &tag) {', '// [v3.58.39] Jedno zapytanie o tag') == blok(s38, 'String otaGithubDownloadUrl(const String &tag) {', 'bool sprawdzNajnowszaWersjeGithub(String &tagOut, String &bladOut) {'), 'otaGithubDownloadUrl + komentarze OTA identyczne z 3.58.38')
    E = 'int porownajWersje(const String &a, const String &b) {'
    spr(s[s.index(E):] == s38[s38.index(E):], 'od porownajWersje do konca pliku (OTA pobieranie, panel, tgTaskFn, wczytajUstawienia, setup/loop) identyczne z 3.58.38')
    rowne('bool ustawParametrPieca(const String& pole, long w, String& err) {', '// DATA I CZAS', 'ustawParametrPieca identyczne z 3.58.38')
    rowne('R"PIECHTML(', ')PIECHTML";', 'WWW (PWA) bajt w bajt jak 3.58.38')
    rowne('void checkFirebaseCommands() {', '// [FIX-LATENCY, 2026-09-13] Komenda zostala wlasnie wykonana', 'checkFirebaseCommands identyczne z 3.58.38')
    # cialo otaPobierzTag = dawne sprawdzNajnowszaWersjeGithub poza return (-1/0/1) i sygnatura
    a39 = blok(s, 'static int otaPobierzTag(const String &url, String &tagOut, String &bladOut) {', '\nbool sprawdzNajnowszaWersjeGithub(')
    a38 = blok(s38, 'bool sprawdzNajnowszaWersjeGithub(String &tagOut, String &bladOut) {', '\n// [FIX-OTA-DOWNGRADE, ta sesja]')
    norm = lambda t: t.replace('return -1;', 'return X;').replace('return 0; }   // [v3.58.39] 0 = pusta lista -> sprobuj /releases/latest', 'return X; }').replace('return 1;', 'return X;').replace('return false;', 'return X;').replace('return true;', 'return X;').replace('http.begin(client, url)', 'http.begin(client, otaGithubApiUrl())').split('\n', 1)[1]
    spr(norm(a39) == norm(a38), 'otaPobierzTag = dawne sprawdzNajnowszaWersjeGithub (ta sama sciezka HTTP/TWDT/parsowanie; roznia sie tylko adres z parametru i kody powrotu)')
    pt = open(sys.argv[1].replace('src/main_centrala.cpp', 'main_centrala-v3.58.38-do-v3.58.39.patch'), encoding='utf-8').read()
    hunki = pt.split('\n@@ ')[1:]
    zle = [h.split('\n')[0] for h in hunki if '3.58.39' not in '\n'.join(l for l in h.split('\n') if l.startswith('+')) and not all('return -1;' in l or 'http.begin(client, url)' in l for l in h.split('\n') if l.startswith('+'))]
    spr(len(hunki) == 16 and not zle, 'patch: %d kawalkow (naglowek, wersja, ALPHA+MIN_PROBEK, WYPRZ_U, wyprzEff, zdNachylenie x2, Tpred, log, JSON, Telegram, OTA x5), kazdy oznaczony 3.58.39 albo tylko "return false -> -1" w otaPobierzTag (%s)' % (len(hunki), zle or 'ok'))
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.38-zgubiona-komenda-tryb-po-restarcie/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.38-zgubiona-komenda-tryb-po-restarcie/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.38) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.38-do-v3.58.39.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.38 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.38-zgubiona-komenda-tryb-po-restarcie — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
