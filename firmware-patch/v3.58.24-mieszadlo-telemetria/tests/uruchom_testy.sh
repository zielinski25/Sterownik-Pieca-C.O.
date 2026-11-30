#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.24 (MIESZADLO-TELEMETRIA: bit 3 pola state = mieszadlo).
#   A. blok MIESZADLO-TELEMETRIA + fragment telemetryBuildSnapshot() wyciety z pliku (wytnij_mieszadlo.py):
#      bit 3 gdy ON w chwili probki lub od poprzedniej probki, zatrzask kasowany, bity 0-2 nietkniete.
#   B. znaczniki 3.58.24; plik = 3.58.23 + patch (SHA); kazde zalaczenie przekaznika notuje zatrzask;
#      poza 8 hunkami plik identyczny z 3.58.23.
#   C. testy paczki 3.58.23 (A, B, B2, C, D) na tym pliku z wersja podmieniona na 3.58.23: A/B/B2 musza przejsc
#      w 100 %; w C/D dopuszczalne WYLACZNIE niezaliczenia wynikajace z celowych zmian 3.58.24 (SHA pliku,
#      naglowek, kod za wilgotnosc() = zatrzask w mieszadlo() i Firebase, kod przed blokiem ZEW2 = zatrzask i bit).
#   ./uruchom_testy.sh              SANITIZER=1 dodaje ASan+UBSan do A
#   CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh   inny plik centrali
# Wymaga: g++ (C++17), python3, patch, sha256sum. Linux albo WSL.
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35824_test"
rm -rf "$ROB"; mkdir -p "$ROB"
CXX="${CXX:-g++}"
FLAGI=(-std=c++17 -Wall -Wextra -Werror -O1 -I"$ROB")
SAN=(-fsanitize=address,undefined -fno-omit-frame-pointer)
BLEDY=0

echo "=== A. bit mieszadla w stateBits (wycinek z $CPP) ==="
python3 wytnij_mieszadlo.py "$CPP_ABS" "$ROB/mieszadlo_wycinek.h" | sed 's/^/    /'
"$CXX" "${FLAGI[@]}" test_mieszadlo_telemetria.cpp -o "$ROB/test_mieszadlo"
"$ROB/test_mieszadlo" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if [ "${SANITIZER:-0}" = "1" ]; then
  "$CXX" "${FLAGI[@]}" "${SAN[@]}" test_mieszadlo_telemetria.cpp -o "$ROB/test_mieszadlo_san"
  "$ROB/test_mieszadlo_san" | tail -1 | sed 's/^/    [ASan+UBSan] /' || BLEDY=$((BLEDY+1))
fi

echo
echo "=== B. znaczniki 3.58.24; plik = 3.58.23 + patch ==="
python3 - "$CPP_ABS" <<'PY' || BLEDY=$((BLEDY+1))
import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.24";') == 1, 'FIRMWARE_VERSION = "v3.58.24"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.23 -> v3.58.24') and '[v3.58.24] — 2026-11-30 — MIESZADLO W TELEMETRII MINUTOWEJ' in s, 'naglowek i historia zmian 3.58.24')
spr(s.count('static volatile bool g_mieszadloByloOdProbki = false;') == 1 and s.count('static constexpr uint16_t TELEMETRY_STATE_MIESZADLO_ON = (1U << 3);') == 1, 'zatrzask i stala bitu 3 zadeklarowane raz')
spr(s.count('out.stateBits |= telemetryMieszadloBit(mieszadloAktywnyStan, g_mieszadloByloOdProbki);') == 1, 'telemetryBuildSnapshot(): bit mieszadla ustawiany raz')
high = [m.end() for m in re.finditer(r'digitalWrite\(mieszadlo_przekaznik, HIGH\);', s)]
spr(len(high) == 3 and all('mieszadloZanotujZalaczenie();' in s[i:i+200] for i in high), 'kazde z 3 zalaczen przekaznika (WWW manual, automatyka, Firebase mieszadlo_wl) notuje zatrzask')
spr(s.count('[v3.58.24') == 8, 'znaczniki [v3.58.24: 8 (naglowek, changelog, zatrzask, blok, 3 zalaczenia, probka)')
spr('offsetof(TelemetrySample, stateBits) == 44' in s and 'TELEMETRY_STATE_PUMP_ON = (1U << 0)' in s, 'ABI probki i bit pompy bez zmian')
sys.exit(0 if ok else 1)
PY
if [ -f ../../v3.58.23-dht22-u2/src/main_centrala.cpp ]; then
  cp ../../v3.58.23-dht22-u2/src/main_centrala.cpp "$ROB/main_centrala.cpp"
  (cd "$ROB" && patch -s -p1 main_centrala.cpp < "$OLDPWD/../main_centrala-v3.58.23-do-v3.58.24.patch")
  A=$(sha256sum "$ROB/main_centrala.cpp" | cut -c1-64); B=$(sha256sum "$CPP_ABS" | cut -c1-64)
  if [ "$A" = "$B" ]; then echo "    [OK] 3.58.23 + patch = ten plik (SHA $B)"; else echo "    BLAD: SHA po patchu $A, plik $B"; BLEDY=$((BLEDY+1)); fi
  python3 - "$CPP_ABS" ../../v3.58.23-dht22-u2/src/main_centrala.cpp <<'PY' || BLEDY=$((BLEDY+1))
import sys, difflib
n, o = [open(a, encoding='utf-8').read() for a in sys.argv[1:3]]
r = []
def html(s): return s[s.index('R"PIECHTML('):s.index(')PIECHTML";')]
r.append(html(n) == html(o)); print(('    [OK] ' if r[-1] else '    BLAD: ') + 'HTML strony WWW identyczny jak w 3.58.23')
wn, wo = n.split('\n'), o.split('\n')
hunki = [h for h in difflib.SequenceMatcher(None, wo, wn, autojunk=False).get_opcodes() if h[0] != 'equal']
usun = [l for h in hunki for l in wo[h[1]:h[2]]]
dod = [l for h in hunki for l in wn[h[3]:h[4]]]
kod_usun = [l for l in usun if not l.strip().startswith('//')]
kod_dod = [l for l in dod if not l.strip().startswith('//')]
r.append(len(hunki) == 8 and len(kod_usun) == 1 and 'FIRMWARE_VERSION = "v3.58.23"' in kod_usun[0])
print(('    [OK] ' if r[-1] else '    BLAD: ') + '8 hunkow; jedyna usunieta linia kodu = FIRMWARE_VERSION (jest %d hunkow, -%d/+%d linii kodu)' % (len(hunki), len(kod_usun), len(kod_dod)))
dozw = ('FIRMWARE_VERSION', 'g_mieszadloByloOdProbki', 'mieszadloZanotujZalaczenie', 'TELEMETRY_STATE_MIESZADLO_ON', 'telemetryMieszadloBit', 'MIESZADLO-TELEMETRIA', 'byloOdProbki', 'return (aktywnyTeraz', '}')
r.append(all(any(d in l for d in dozw) for l in kod_dod))
print(('    [OK] ' if r[-1] else '    BLAD: ') + 'kazda dodana linia kodu dotyczy zatrzasku / bitu mieszadla (%d linii)' % len(kod_dod))
sys.exit(0 if all(r) else 1)
PY
fi

echo
echo "=== C. testy paczki 3.58.23 (A, B, B2, C, D) na tym pliku ==="
T23=../../v3.58.23-dht22-u2/tests
if [ -x "$T23/uruchom_testy.sh" ]; then
  sed 's/FIRMWARE_VERSION = "v3.58.24"/FIRMWARE_VERSION = "v3.58.23"/' "$CPP_ABS" > "$ROB/jako_35823.cpp"
  W=$(cd "$T23" && CPP_PATH="$ROB/jako_35823.cpp" ./uruchom_testy.sh 2>&1 || true)
  echo "$W" | grep -E "WSZYSTKO OK|BLEDOW|BLAD|sprawdzen|bledow" | sed 's/^/    /'
  # Liczymy tylko niezaliczenia NA POZIOMIE paczki 3.58.23 (wciecie 4 spacje); zagniezdzone wyniki jej sekcji D
  # (testy 3.58.22, wciecie 8+) ocenia sama paczka 3.58.23 linia "[OK] testy 3.58.22 ...".
  NB=$(echo "$W" | grep -cE "^    BLAD" || true)
  # Dopuszczalne: SHA (plik to 3.58.24, nie 3.58.22+patch), naglowek 3.58.23, kod za wilgotnosc() (zatrzask w
  # mieszadlo() i w komendzie Firebase), kod przed blokiem ZEW2-FILTR (zatrzask + bit w probce).
  NDOP=$(echo "$W" | grep -cE "^    BLAD: (SHA po patchu|naglowek i historia zmian 3\.58\.23|kod za wilgotnosc\(\) identyczny|kod od konca bloku ZEW2-FILTR do wilgotnosc\(\) identyczny)" || true)
  OKZEW=$(echo "$W" | grep -cE "^    (\[ASan\+UBSan\] )?(ZEW2-FILTR: 130 sprawdzen, 0 bledow|WILGOTNOSC\(\): 87 sprawdzen, 0 bledow|TELEMETRIA-DHT: 25 sprawdzen, 0 bledow)" || true)
  OKD=$(echo "$W" | grep -cE "^    \[OK\] testy 3\.58\.22" || true)
  if [ "$OKZEW" -ge 3 ] && [ "$OKD" = 1 ] && [ "$NB" = "$NDOP" ] && [ "$NB" = 4 ]; then
    echo "    [OK] testy 3.58.23: A/B/B2 w 100 % (ZEW2 130, WILGOTNOSC 87, TELEMETRIA-DHT 25 sprawdzen), D zaliczone; w C dokladnie $NB niezaliczenia i wszystkie sa skutkiem celowych zmian 3.58.24 (SHA, naglowek, zatrzask/bit mieszadla)"
  else echo "    BLAD: testy 3.58.23 (bledy A/B/B2 lub niezaliczen $NB, dopuszczalnych $NDOP)"; BLEDY=$((BLEDY+1)); fi
fi

echo; if [ "$BLEDY" = 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDOW: $BLEDY"; exit 1; fi
