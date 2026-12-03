#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.26 (IKONA-TROCINIAK: ILU.trociny na WWW + ikona czujnika trocin w Ustawieniach).
#   A. node: caly <script> strony WWW przechodzi `node --check`; IIFE ILU wyciete z pliku i uruchomione —
#      ILU.trociny.svg/ico/key (lej, korpus jak Piec C.O., plomien wg t_trociny, domkniecia tagow), ILU.ogrz bez zmian.
#   B. znaczniki 3.58.26; plik = 3.58.25 + patch (SHA); poza HTML plik identyczny z 3.58.25 (zmiana tylko WWW);
#      czujnik ogrz_trociny uzywa ILU.trociny.ico() z bezpiecznym fallbackiem na emoji.
#   C. testy paczki 3.58.25 (A, B, C) na tym pliku z wersja podmieniona: A (warunek trocin) w 100 %;
#      dopuszczalne WYLACZNIE niezaliczenia wynikajace z celowych zmian 3.58.26 (naglowek, SHA, HTML).
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
# Wymaga: node (>= 14), python3, patch, sha256sum, g++ (dla C). Linux albo WSL.
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35826_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. WWW: skladnia JS + ILU.trociny (node) ==="
python3 - "$CPP_ABS" "$ROB" <<'PY' || BLEDY=$((BLEDY+1))
import sys, re
s = open(sys.argv[1], encoding='utf-8').read(); rob = sys.argv[2]
h = s[s.index('R"PIECHTML('):s.index(')PIECHTML";')]
sc = re.findall(r'<script>(.*?)</script>', h, re.S)
open(rob + '/www.js', 'w', encoding='utf-8').write(sc[0])
i = h.index("(function (global) {\n  'use strict';\n  const NS = 'http://www.w3.org/2000/svg';")
k = "})(typeof window !== 'undefined' ? window : (typeof global !== 'undefined' ? global : this));"
j = h.index(k, i) + len(k)
open(rob + '/ilu.js', 'w', encoding='utf-8').write(h[i:j])
print('    wyciete: <script> (%d B), IIFE ILU (%d B)' % (len(sc[0]), j - i))
PY
if node --check "$ROB/www.js"; then echo "    [OK] node --check: caly <script> WWW bez bledow skladni"; else echo "    BLAD: skladnia JS"; BLEDY=$((BLEDY+1)); fi
node test_ikona_trociniak.js "$ROB/ilu.js" | sed 's/^/    /' || BLEDY=$((BLEDY+1))

echo
echo "=== B. znaczniki 3.58.26; plik = 3.58.25 + patch; zmiana tylko w HTML ==="
python3 - "$CPP_ABS" <<'PY' || BLEDY=$((BLEDY+1))
import sys
s = open(sys.argv[1], encoding='utf-8').read()
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.26";') == 1, 'FIRMWARE_VERSION = "v3.58.26"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.25 -> v3.58.26') and '[v3.58.26 IKONA-TROCINIAK] — 2026-11-30' in s, 'naglowek i historia zmian 3.58.26')
spr(s.count('ILU.trociny = {') == 1 and s.count("ico: () => ILU.trociny.svg({ t_trociny: 40 })") == 1, 'ILU.trociny zdefiniowane raz (svg + ico + key)')
spr(s.count("key: 't_trociny', ico: (ILU.trociny && ILU.trociny.ico) ? ILU.trociny.ico() : '🪵' }") == 1 and s.count("ico: '🪵'") == 0, 'czujnik ogrz_trociny: ikona ILU.trociny z fallbackiem na emoji')
spr(s.count('[v3.58.26') == 2, 'znaczniki [v3.58.26: 2 (naglowek, ILU.trociny)')
spr(s.count('MIESZADLO_TROCINY_PRACA_C = 35.0f') == 1 and s.count('TELEMETRY_STATE_MIESZADLO_ON = (1U << 3)') == 1, 'warunek trocin (3.58.25) i bit telemetrii (3.58.24) nietkniete')
sys.exit(0 if ok else 1)
PY
if [ -f ../../v3.58.25-mieszadlo-trociny/src/main_centrala.cpp ]; then
  cp ../../v3.58.25-mieszadlo-trociny/src/main_centrala.cpp "$ROB/main_centrala.cpp"
  (cd "$ROB" && patch -s -p1 main_centrala.cpp < "$OLDPWD/../main_centrala-v3.58.25-do-v3.58.26.patch")
  A=$(sha256sum "$ROB/main_centrala.cpp" | cut -c1-64); B=$(sha256sum "$CPP_ABS" | cut -c1-64)
  if [ "$A" = "$B" ]; then echo "    [OK] 3.58.25 + patch = ten plik (SHA $B)"; else echo "    BLAD: SHA po patchu $A, plik $B"; BLEDY=$((BLEDY+1)); fi
  python3 - "$CPP_ABS" ../../v3.58.25-mieszadlo-trociny/src/main_centrala.cpp <<'PY' || BLEDY=$((BLEDY+1))
import sys
n, o = [open(a, encoding='utf-8').read() for a in sys.argv[1:3]]
def bez_html(s):
    i = s.index('R"PIECHTML('); j = s.index(')PIECHTML";')
    return s[:i] + s[j:]
bn = bez_html(n).replace('v3.58.26', 'v3.58.25')
bo = bez_html(o)
# naglowek (historia zmian) rozni sie celowo — porownujemy od pierwszej linii wspolnej (FIRMWARE_VERSION v3.58.24 -> v3.58.25)
k = '// FIRMWARE_VERSION v3.58.24 -> v3.58.25'
r1 = bn[bn.index(k):] == bo[bo.index(k):]
print(('    [OK] ' if r1 else '    BLAD: ') + 'poza HTML i naglowkiem plik identyczny z 3.58.25 (zero zmian w sterowaniu)')
sys.exit(0 if r1 else 1)
PY
fi

echo
echo "=== C. testy paczki 3.58.25 (A, B, C) na tym pliku ==="
T25=../../v3.58.25-mieszadlo-trociny/tests
if [ -x "$T25/uruchom_testy.sh" ]; then
  sed 's/FIRMWARE_VERSION = "v3.58.26"/FIRMWARE_VERSION = "v3.58.25"/' "$CPP_ABS" > "$ROB/jako_35825.cpp"
  W=$(cd "$T25" && CPP_PATH="$ROB/jako_35825.cpp" ./uruchom_testy.sh 2>&1 || true)
  echo "$W" | grep -E "WSZYSTKO OK|BLEDOW|BLAD|sprawdzen|bledow" | sed 's/^/    /'
  NB=$(echo "$W" | grep -cE "^    BLAD" || true)
  # Dopuszczalne: naglowek 3.58.25 (plik zaczyna sie od 3.58.26), SHA (plik to 3.58.26), HTML WWW (celowo inny),
  # liczba hunkow / dodane linie (doszedl HTML), wynik zagniezdzonych testow 3.58.24 (te same przyczyny).
  NDOP=$(echo "$W" | grep -cE "^    BLAD: (SHA po patchu|naglowek i historia zmian 3\.58\.25|HTML strony WWW identyczny|6 hunkow \(difflib\)|kazda dodana linia kodu dotyczy warunku trocin|testy 3\.58\.24 \()" || true)
  OKA=$(echo "$W" | grep -cE "^    (\[ASan\+UBSan\] )?MIESZADLO-TROCINY-PRACA: 19 sprawdzen, 0 bledow" || true)
  OKB=$(echo "$W" | grep -cE "^        (\[ASan\+UBSan\] )?MIESZADLO-TELEMETRIA: 11 sprawdzen, 0 bledow" || true)
  if [ "$OKA" -ge 1 ] && [ "$OKB" -ge 1 ] && [ "$NB" = "$NDOP" ] && [ "$NB" -le 6 ]; then
    echo "    [OK] testy 3.58.25: A (warunek trocin 19/19) i 3.58.24 A (bit mieszadla 11/11) w 100 %; $NB niezaliczen i wszystkie sa skutkiem celowych zmian 3.58.26 (naglowek, SHA, HTML)"
  else echo "    BLAD: testy 3.58.25 (A=$OKA, A24=$OKB, niezaliczen $NB, dopuszczalnych $NDOP)"; BLEDY=$((BLEDY+1)); fi
fi

echo; if [ "$BLEDY" = 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDOW: $BLEDY"; exit 1; fi
