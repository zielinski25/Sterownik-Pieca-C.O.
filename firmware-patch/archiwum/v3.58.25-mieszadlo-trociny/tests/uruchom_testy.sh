#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.25 (MIESZADLO-TROCINY-PRACA: warunek pracy = trociny > 35 C z histereza 1 C).
#   A. funkcja mieszadloTrocinyPracaDozwolona() wycieta z pliku (wytnij_trociny.py): prog, histereza, stary odczyt.
#   B. znaczniki 3.58.25; plik = 3.58.24 + patch (SHA); mieszadlo() uzywa warunku trocin, nie TEMP_MIN_POMPY;
#      TEMP_MIN_POMPY dla pompy / Wyboru 3 nietkniete; HTML WWW identyczny; kazda dodana linia kodu dotyczy warunku.
#   C. testy paczki 3.58.24 (A, B, C) na tym pliku z wersja podmieniona na 3.58.24: A (bit mieszadla) w 100 %;
#      w B/C dopuszczalne WYLACZNIE niezaliczenia wynikajace z celowych zmian 3.58.25.
#   ./uruchom_testy.sh              SANITIZER=1 dodaje ASan+UBSan do A
#   CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh   inny plik centrali
# Wymaga: g++ (C++17), python3, patch, sha256sum. Linux albo WSL.
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35825_test"
rm -rf "$ROB"; mkdir -p "$ROB"
CXX="${CXX:-g++}"
FLAGI=(-std=c++17 -Wall -Wextra -Werror -O1 -I"$ROB")
SAN=(-fsanitize=address,undefined -fno-omit-frame-pointer)
BLEDY=0

echo "=== A. warunek pracy mieszadla: trociny > 35 C z histereza (wycinek z $CPP) ==="
python3 wytnij_trociny.py "$CPP_ABS" "$ROB/trociny_wycinek.h" | sed 's/^/    /'
"$CXX" "${FLAGI[@]}" test_mieszadlo_trociny.cpp -o "$ROB/test_trociny"
"$ROB/test_trociny" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if [ "${SANITIZER:-0}" = "1" ]; then
  "$CXX" "${FLAGI[@]}" "${SAN[@]}" test_mieszadlo_trociny.cpp -o "$ROB/test_trociny_san"
  "$ROB/test_trociny_san" | tail -1 | sed 's/^/    [ASan+UBSan] /' || BLEDY=$((BLEDY+1))
fi

echo
echo "=== B. znaczniki 3.58.25; plik = 3.58.24 + patch ==="
python3 - "$CPP_ABS" <<'PY' || BLEDY=$((BLEDY+1))
import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.25";') == 1, 'FIRMWARE_VERSION = "v3.58.25"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.24 -> v3.58.25') and '[v3.58.25 MIESZADLO-TROCINY-PRACA] — 2026-11-30' in s, 'naglowek i historia zmian 3.58.25')
spr(s.count('static constexpr float MIESZADLO_TROCINY_PRACA_C = 35.0f;') == 1 and s.count('static bool g_mieszadloTrocinyPracaOk = false;') == 1, 'prog 35 C i zatrzask histerezy zadeklarowane raz')
i = s.index('void mieszadlo() {'); j = s.index('\nvoid ', i + 10); m = s[i:j]
mk = '\n'.join(l for l in m.split('\n') if not l.strip().startswith('//'))
spr('TEMP_MIN_POMPY' not in mk and 'temperaturaOgrzewania ' not in mk and 'temperaturaOgrzewania\n' not in mk, 'mieszadlo() nie czyta juz t_ogrz ani TEMP_MIN_POMPY (poza komentarzem)')
spr(m.count('((rozpalanieTrybAktywny && rozpalanieAktywne) || g_mieszadloTrocinyPracaOk)') == 1, 'mieszadlo(): praca = automatyka && (Rozpalanie || warunek trocin)')
spr(m.index('g_mieszadloTrocinyPracaOk = mieszadloTrocinyPracaDozwolona(') < m.index('if (mieszadloManualOverrideUntil != 0)'), 'warunek trocin liczony przed override (aktualny po jego wygasnieciu)')
spr(m.count('mieszadloCzasZmianyFazyMs = millis();') == 1 and 'mieszadloZanotujZalaczenie();' in m, 'cykl ON/OFF i zatrzask telemetrii (3.58.24) nietkniete')
kod = [l for l in s.split('\n') if 'TEMP_MIN_POMPY' in l and not l.strip().startswith('//')]
spr(len(kod) == 5 and s.count('const float TEMP_MIN_POMPY = 55.0;') == 1 and s.count('rozpalanieAktywne && temperaturaOgrzewania >= TEMP_MIN_POMPY') == 1, 'TEMP_MIN_POMPY: 5 linii kodu (stala, pompa x3, koniec podfazy Rozpalania) — pompa / Wybor 3 bez zmian')
spr(s.count('[v3.58.25') == 4, 'znaczniki [v3.58.25: 4 (naglowek, blok, warunek przed override, linia pracaDozwolona)')
sys.exit(0 if ok else 1)
PY
if [ -f ../../v3.58.24-mieszadlo-telemetria/src/main_centrala.cpp ]; then
  cp ../../v3.58.24-mieszadlo-telemetria/src/main_centrala.cpp "$ROB/main_centrala.cpp"
  (cd "$ROB" && patch -s -p1 main_centrala.cpp < "$OLDPWD/../main_centrala-v3.58.24-do-v3.58.25.patch")
  A=$(sha256sum "$ROB/main_centrala.cpp" | cut -c1-64); B=$(sha256sum "$CPP_ABS" | cut -c1-64)
  if [ "$A" = "$B" ]; then echo "    [OK] 3.58.24 + patch = ten plik (SHA $B)"; else echo "    BLAD: SHA po patchu $A, plik $B"; BLEDY=$((BLEDY+1)); fi
  python3 - "$CPP_ABS" ../../v3.58.24-mieszadlo-telemetria/src/main_centrala.cpp <<'PY' || BLEDY=$((BLEDY+1))
import sys, difflib
n, o = [open(a, encoding='utf-8').read() for a in sys.argv[1:3]]
r = []
def html(s): return s[s.index('R"PIECHTML('):s.index(')PIECHTML";')]
r.append(html(n) == html(o)); print(('    [OK] ' if r[-1] else '    BLAD: ') + 'HTML strony WWW identyczny jak w 3.58.24')
wn, wo = n.split('\n'), o.split('\n')
hunki = [h for h in difflib.SequenceMatcher(None, wo, wn, autojunk=False).get_opcodes() if h[0] != 'equal']
usun = [l for h in hunki for l in wo[h[1]:h[2]]]
dod = [l for h in hunki for l in wn[h[3]:h[4]]]
kod_usun = [l for l in usun if not l.strip().startswith('//')]
kod_dod = [l for l in dod if not l.strip().startswith('//')]
r.append(len(hunki) == 6 and len(kod_usun) == 2 and any('FIRMWARE_VERSION = "v3.58.24"' in l for l in kod_usun) and any('temperaturaOgrzewania >= TEMP_MIN_POMPY' in l for l in kod_usun))
print(('    [OK] ' if r[-1] else '    BLAD: ') + '6 hunkow (difflib); usuniete linie kodu = FIRMWARE_VERSION i stary warunek t_ogrz (jest %d hunkow, -%d/+%d linii kodu)' % (len(hunki), len(kod_usun), len(kod_dod)))
dozw = ('FIRMWARE_VERSION', 'MIESZADLO_TROCINY_PRACA', 'g_mieszadloTrocinyPracaOk', 'mieszadloTrocinyPracaDozwolona', 'poprzednio', 'trocinyC', 'linia', 'snprintf', 'zapiszLog', 'return', '{', '}', 'pracaDozwolona')
r.append(all(l.strip() == '' or any(d in l for d in dozw) for l in kod_dod))
print(('    [OK] ' if r[-1] else '    BLAD: ') + 'kazda dodana linia kodu dotyczy warunku trocin (%d linii)' % len(kod_dod))
sys.exit(0 if all(r) else 1)
PY
fi

echo
echo "=== C. testy paczki 3.58.24 (A, B, C) na tym pliku ==="
T24=../../v3.58.24-mieszadlo-telemetria/tests
if [ -x "$T24/uruchom_testy.sh" ]; then
  sed 's/FIRMWARE_VERSION = "v3.58.25"/FIRMWARE_VERSION = "v3.58.24"/' "$CPP_ABS" > "$ROB/jako_35824.cpp"
  W=$(cd "$T24" && CPP_PATH="$ROB/jako_35824.cpp" ./uruchom_testy.sh 2>&1 || true)
  echo "$W" | grep -E "WSZYSTKO OK|BLEDOW|BLAD|sprawdzen|bledow" | sed 's/^/    /'
  # Liczymy tylko niezaliczenia NA POZIOMIE paczki 3.58.24 (wciecie 4 spacje); zagniezdzone (3.58.23, wciecie 8+)
  # ocenia sama paczka 3.58.24 swoja linia "testy 3.58.23".
  NB=$(echo "$W" | grep -cE "^    BLAD" || true)
  # Dopuszczalne: naglowek 3.58.24 (plik zaczyna sie od 3.58.25), SHA (plik to 3.58.25, nie 3.58.23+patch),
  # liczba hunkow / dodane linie kodu wzgledem 3.58.23 (doszedl warunek trocin), wynik zagniezdzonych testow 3.58.23
  # (te same 4 kategorie + warunek trocin w mieszadlo() = "kod za wilgotnosc()", juz dopuszczony tam).
  NDOP=$(echo "$W" | grep -cE "^    BLAD: (SHA po patchu|naglowek i historia zmian 3\.58\.24|8 hunkow; jedyna usunieta linia kodu|kazda dodana linia kodu dotyczy zatrzasku|testy 3\.58\.23 \()" || true)
  OKA=$(echo "$W" | grep -cE "^    (\[ASan\+UBSan\] )?MIESZADLO-TELEMETRIA: [0-9]+ sprawdzen, 0 bledow" || true)
  OKZEW=$(echo "$W" | grep -cE "^        (\[ASan\+UBSan\] )?(ZEW2-FILTR: 130 sprawdzen, 0 bledow|WILGOTNOSC\(\): 87 sprawdzen, 0 bledow|TELEMETRIA-DHT: 25 sprawdzen, 0 bledow)" || true)
  if [ "$OKA" -ge 1 ] && [ "$OKZEW" -ge 3 ] && [ "$NB" = "$NDOP" ] && [ "$NB" -le 5 ]; then
    echo "    [OK] testy 3.58.24: A (bit mieszadla) w 100 %, testy 3.58.23 A/B/B2 w 100 % (ZEW2 130, WILGOTNOSC 87, TELEMETRIA-DHT 25); $NB niezaliczen i wszystkie sa skutkiem celowych zmian 3.58.25 (naglowek, SHA, dodany kod warunku trocin)"
  else echo "    BLAD: testy 3.58.24 (A=$OKA, ZEW=$OKZEW, niezaliczen $NB, dopuszczalnych $NDOP)"; BLEDY=$((BLEDY+1)); fi
fi

echo; if [ "$BLEDY" = 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDOW: $BLEDY"; exit 1; fi
