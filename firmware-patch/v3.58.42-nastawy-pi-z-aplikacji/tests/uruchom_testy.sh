#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.42 (NASTAWY PI Z APLIKACJI: piKp / piTi zamiast stalych ZD_PI_KP / ZD_PI_KI).
#   A.  g++: regulator PI (regresja 3.58.34-41) + [3.58.42] sekcja E: Kp = piKp/1000, Ki = Kp/Ti, zmiana w locie, bez /0.
#   A2. g++: regulator zdarzeniowy (regresja 3.58.33-40) + [3.58.41] po nauce D: znacznik, D i skok do bocznego ringu; vX10 co probke.
#   A3. g++: Telegram (regresja 3.58.32-40).
#   A4. g++: rekord telemetrii (regresja 3.58.33-37) + [3.58.41] zd_v / zd_d / zd_skok: kolejnosc, format, pominiecia, ring 18 B.
#   A5. g++: dziennik nastaw (regresja 3.58.36).
#   A6. g++: checkFirebaseCommands (regresja 3.58.38).
#   A7. g++: sprawdzNajnowszaWersjeGithub (regresja 3.58.39: lista '[]' -> /releases/latest).
#   B.  node --check WWW; znaczniki 3.58.42 (nastawy, komenda ustaw, NVS, regulator, WWW x2, Telegram, Firebase, dziennik);
#       poza nimi plik identyczny z 3.58.41; patch = 24 kawalkow, kazdy oznaczony 3.58.42.
#   B2. plik = 3.58.41 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35842_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: regulator PI 3.58.34 na tym pliku — regresja + [3.58.42] sekcja E: nastawy piKp/piTi (wycinek z $CPP_ABS) ==="
python3 wytnij_regulator.py "$CPP_ABS" "$ROB/regulator_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_pi" test_regulator_pi.cpp && "$ROB/t_pi" | sed 's/^/  /'; then :; else echo "    BLAD: test_regulator_pi"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_pi_san" test_regulator_pi.cpp 2>/dev/null && "$ROB/t_pi_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== A2. g++: regulator zdarzeniowy 3.58.33 (tryb 1) — regresja + [3.58.41] nauka D -> boczny ring ==="
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_reg" test_regulator_zd.cpp && "$ROB/t_reg" | grep '3.58.4[01]\|WYNIK' | sed 's/^/    /'; then :; else echo "    BLAD: test_regulator_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== A3. g++: Telegram — menu wyboru trybu regulatora + regresja nastaw/przyciskow ==="
python3 wytnij_telegram.py "$CPP_ABS" "$ROB/telegram_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tg" test_telegram_przyciski.cpp && (cd "$ROB" && ./t_tg | grep -v '^LOG ' | grep '3.58.42\|bledow' | sed 's/^/    /'); then :; else echo "    BLAD: test_telegram_przyciski"; BLEDY=$((BLEDY+1)); fi
for k in kb_reg kb_kat kb_regmenu kb_regwyl; do node -e "const k=JSON.parse(require('fs').readFileSync('$ROB/$k.json','utf8')); for (const r of k.inline_keyboard) for (const b of r) { if (Buffer.byteLength(b.callback_data)>64) throw new Error('callback_data > 64 B: '+b.callback_data); } console.log('    [OK] $k.json: poprawny JSON, ' + k.inline_keyboard.length + ' wierszy, callback_data <= 64 B')" || { echo "    BLAD: $k.json"; BLEDY=$((BLEDY+1)); }; done

echo
echo "=== A4. g++: rekord telemetrii 3.58.33 — regresja + [3.58.41] zd_v / zd_d / zd_skok ==="
python3 wytnij_telemetria.py "$CPP_ABS" "$ROB/telemetria_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tel" test_telemetria_zd.cpp && (cd "$ROB" && ./t_tel | grep '3.58.41\|bledow' | sed 's/^/    /'); then :; else echo "    BLAD: test_telemetria_zd"; BLEDY=$((BLEDY+1)); fi
node -e "const r=Object.values(JSON.parse(require('fs').readFileSync('$ROB/rekord_nauka.json','utf8')))[0]; if (!(typeof r.zd_v==='number' && r.zd_v===-1.2 && r.zd_d===0.67 && r.zd_skok===0.8 && r.zd_u===37)) throw new Error(JSON.stringify(r)); console.log('    [OK] rekord_nauka.json: poprawny JSON, zd_v='+r.zd_v+', zd_d='+r.zd_d+', zd_skok='+r.zd_skok)" || { echo "    BLAD: rekord_nauka.json"; BLEDY=$((BLEDY+1)); }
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
echo "=== B. WWW (node --check), znaczniki 3.58.42, reszta pliku = 3.58.41 ==="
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
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.42";') == 1, 'FIRMWARE_VERSION = "v3.58.42"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.41 -> v3.58.42') and '[v3.58.42 NASTAWY-PI-Z-APLIKACJI] — 2026-12-03' in s and '[v3.58.41 TELEMETRIA-NAUKI-REGULATORA] — 2026-12-03' in s, 'naglowek i historia zmian 3.58.42 (+ zachowana 3.58.41)')
spr(kod.count('byte piKp = 80;') == 1 and kod.count('byte piTi = 20;') == 1 and kod.count('static const byte PI_KP_MIN = 5, PI_KP_MAX = 250, PI_KP_DOMYSLNY = 80;') == 1 and kod.count('static const byte PI_TI_MIN = 5, PI_TI_MAX = 240, PI_TI_DOMYSLNY = 20;') == 1, 'nastawy piKp 80 / piTi 20 + zakresy 5-250 / 5-240')
spr(kod.count('static inline float zdPiKp() { return (float)piKp / 1000.0f; }') == 1 and kod.count('static inline float zdPiKi() { return zdPiKp() / (float)(piTi < 1 ? 1 : piTi); }') == 1 and 'ZD_PI_KP' not in kod and 'ZD_PI_KI' not in kod, 'regulator: zdPiKp()/zdPiKi() zamiast stalych ZD_PI_KP/ZD_PI_KI (stalych nie ma w kodzie)')
spr(kod.count('const float kp = zdPiKp(), ki = zdPiKi();') == 1 and kod.count('float du = kp * (e - zd.ePoprz) + ki * e;') == 1 and kod.count('du = kp * (e - zd.ePoprz);') == 1, 'regulatorPiKrok: du z nastaw, anty-windup z kp')
spr(kod.count('} else if (pole == "piKp") {') == 1 and kod.count('} else if (pole == "piTi") {') == 1 and kod.count('config.putUChar("piKp", piKp);') == 1 and kod.count('config.putUChar("piTi", piTi);') == 1, 'komenda ustaw piKp / piTi -> NVS')
spr(kod.count('config.getUChar("piKp", PI_KP_DOMYSLNY)') == 1 and kod.count('config.getUChar("piTi", PI_TI_DOMYSLNY)') == 1 and kod.count('if (piKp < PI_KP_MIN || piKp > PI_KP_MAX) piKp = PI_KP_DOMYSLNY;') == 1 and kod.count('if (piTi < PI_TI_MIN || piTi > PI_TI_MAX) piTi = PI_TI_DOMYSLNY;') == 1, 'wczytajUstawienia: odczyt NVS + straznik zakresu')
spr(kod.count('!strcmp(pole, "piKp") || !strcmp(pole, "piTi")) return tryb == 2;') == 1 and kod.count('"minOdstepServo", "piKp", "piTi", "skokKlapy"') == 1 and kod.count("if (pole === 'piKp' || pole === 'piTi') return tryb === 2;") == 2, 'nastawaRegUzywana (C++ i 2x JS): piKp/piTi tylko w trybie 2')
spr(kod.count('linia += " piKp=" + String(piKp) + " piTi=" + String(piTi);') == 1 and kod.count('json += ",\\"piKp\\":" + String(piKp) + ",\\"piTi\\":" + String(piTi);') == 1 and kod.count('ja("\\"piKp\\":" + String(piKp) + ",\\"piTi\\":" + String(piTi) + ",");') == 1, 'dziennik nastaw, /api/status, Firebase /piec/ustawienia')
spr(kod.count('tgWierszPM(kb, "🎛 Kp ×1000",         "piKp",') == 1 and kod.count('tgWierszPM(kb, "∫ Ti",                "piTi",') == 1 and kod.count('s += F("🎛 piKp: <b>");') == 1, 'Telegram: 2 wiersze przyciskow (krok 10) + linia raportu')
spr(kod.count("id='dp-piKp'") == 1 and kod.count("id='dp-piTi'") == 1 and kod.count("id='u-piKp'") == 1 and kod.count("id='u-piTi'") == 1 and kod.count("regRow('piKp'") == 1 and kod.count("regRow('piTi'") == 1 and kod.count("piKp: [5, 250], piTi: [5, 240]") == 1 and kod.count("piKp: 80, piTi: 20") == 1, 'WWW: pulpit PWA (regRow x2, zakresy, domyslne), dialog Serwo (dp-), strona Ustawienia (u-)')
spr(kod.count('static const float   ZD_UCZ        = 0.25f;') == 1 and kod.count('static const float   ZD_D_START    = 1.0f;') == 1 and kod.count('static const float   ZD_ALPHA      = 0.4f;') == 1 and kod.count('static const uint8_t ZD_PI_ODSTEP_MIN = 5;') == 1 and kod.count('static const int   ZD_PI_PROG_K = 10;') == 1, '3.58.39-41 zachowane: ZD_UCZ 0,25, ZD_D_START 1,0, ZD_ALPHA 0,4, odstep 5, prog 10')
p41 = sys.argv[1].replace('v3.58.42-nastawy-pi-z-aplikacji', 'v3.58.41-telemetria-nauki-regulatora')
try:
    s41 = open(p41, encoding='utf-8').read()
except OSError:
    s41 = None
if s41:
    import difflib
    a = [l for l in s41.split('\n')]; b = [l for l in s.split('\n')]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    zmienione = [(tag, a[i1:i2], b[j1:j2]) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal']
    a41 = set(l.rstrip(',') for l in a)   # linia 'minOdstepServo' z dialogu Serwo traci tylko przecinek na koncu
    bez = [z for z in zmienione if not all(('3.58.42' in l or 'piKp' in l or 'piTi' in l or 'PI_KP' in l or 'PI_TI' in l or 'zdPiK' in l or l.strip().startswith('//') or 'kp * (e - zd.ePoprz)' in l or l.rstrip(',') in a41) for l in z[2])]
    spr(not bez and 0 < len(zmienione) <= 30, 'kazda roznica wzgledem 3.58.41 dotyczy piKp/piTi/3.58.42 (%d blokow roznic%s)' % (len(zmienione), '' if not bez else '; OBCE: ' + repr(bez[0][2][:2])))
    E = '  telemetryJsonAppend(buf, cap, used, "\\"age\\":[");'
    i42 = s.index('static const float ZD_PI_LEAK = 0.30f;'); i41 = s41.index('static const float ZD_PI_LEAK = 0.30f;')
    spr(s[i42:s.index('  const float kp = zdPiKp(), ki = zdPiKi();')] == s41[i41:s41.index('  float du = ZD_PI_KP * (e - zd.ePoprz)')], 'od ZD_PI_LEAK do kroku PI (geometria, mapowanie, start u) identyczne z 3.58.41')
    spr(s[s.index('  zd.u = constrain(zd.u + du, lo, hi); zd.ePoprz = e;'):s.index('String buildTelegramNastawyReport() {')] == s41[s41.index('  zd.u = constrain(zd.u + du, lo, hi); zd.ePoprz = e;'):s41.index('String buildTelegramNastawyReport() {')], 'od konca kroku PI do raportu Telegram (regulator zdarzeniowy, nauka D, serwa, ring, telemetria) identyczne z 3.58.41')
    pt = open(sys.argv[1].replace('src/main_centrala.cpp', 'main_centrala-v3.58.41-do-v3.58.42.patch'), encoding='utf-8').read()
    hunki = pt.split('\n@@ ')[1:]
    zle = [h.split('\n')[0] for h in hunki if not any(('3.58.42' in l or 'piKp' in l or 'piTi' in l) for l in h.split('\n') if l.startswith('+'))]
    spr(20 <= len(hunki) <= 30 and not zle, 'patch: %d kawalkow, kazdy oznaczony 3.58.42 / piKp / piTi (%s)' % (len(hunki), zle or 'ok'))
sys.exit(0 if ok else 1)
PY

echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.41-telemetria-nauki-regulatora/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.41-telemetria-nauki-regulatora/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.41) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.41-do-v3.58.42.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.41 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.41-telemetria-nauki-regulatora — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
