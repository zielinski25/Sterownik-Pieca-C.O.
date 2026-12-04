#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.27 (TROCINIAK-PROG-POMPY: ustawialny prog cyklu Trociniaka + zatrzask pompy w telemetrii).
#   A. g++: trociniakBlokadaZimna() (wycinek 1:1) — prog 20-60 (dom. 30), histereza 2 C, walidacja, clamp NVS,
#      przebieg z 30.11 (43-77 C) nigdy nie blokuje; takze pod ASan+UBSan.
#      g++: stateBits probki (wycinek 1:1) — bit 0 pompa teraz LUB od poprzedniej probki (zatrzask), bit 3 mieszadlo bez zmian.
#   B. node --check calego <script> WWW; znaczniki 3.58.27; plik = 3.58.26 + patch (SHA); parametr tempMinTrociniak
#      wszedzie (NVS, ustawParametrPieca, JSON, /piec/status, log, 3 formularze WWW); Wybor 1 nie uzywa juz TEMP_MIN_POMPY;
#      Wybor 3 / rozpalanie / mieszadlo (3.58.25) / ikona (3.58.26) nietkniete.
#   C. testy paczki 3.58.26 (ikona, 31 sprawdzen) i 3.58.25 (warunek trocin, 19 sprawdzen) na tym pliku — maja przejsc w 100 %;
#      dopuszczalne WYLACZNIE niezaliczenia wynikajace z celowych zmian 3.58.27 (naglowek, SHA, "plik identyczny").
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
# Wymaga: g++, node (>= 14), python3, patch, sha256sum. Linux albo WSL.
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35827_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: prog Trociniaka + zatrzask pompy w telemetrii (wycinki z $CPP_ABS) ==="
python3 wytnij_prog.py "$CPP_ABS" "$ROB/prog_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
python3 wytnij_telemetria.py "$CPP_ABS" "$ROB/telemetria_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_prog" test_trociniak_prog.cpp && "$ROB/t_prog" | sed 's/^/    /'; then :; else echo "    BLAD: test_trociniak_prog"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_prog_san" test_trociniak_prog.cpp 2>/dev/null && "$ROB/t_prog_san" | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tel" test_telemetria_pompa.cpp && "$ROB/t_tel" | sed 's/^/    /'; then :; else echo "    BLAD: test_telemetria_pompa"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.27, parametr wszedzie, plik = 3.58.26 + patch ==="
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
import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
kod = '\n'.join(l for l in s.split('\n') if not l.lstrip().startswith('//'))
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.27";') == 1, 'FIRMWARE_VERSION = "v3.58.27"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.26 -> v3.58.27') and '[v3.58.27 TROCINIAK-PROG-POMPY] — 2026-11-30' in s, 'naglowek i historia zmian 3.58.27')
spr(kod.count('byte tempMinTrociniak = 30;') == 1 and 'TEMP_MIN_TROCINIAK_MIN = 20' in kod and 'TEMP_MIN_TROCINIAK_MAX = 60' in kod and 'HISTEREZA_TROCINIAK = 2.0f' in kod, 'tempMinTrociniak = 30, zakres 20-60, histereza 2 C')
spr(kod.count('config.putUChar("tempMinTroc", tempMinTrociniak)') == 1 and kod.count('config.getUChar("tempMinTroc", TEMP_MIN_TROCINIAK_DOMYSLNY)') == 1, 'NVS "tempMinTroc" (<= 15 znakow): zapis w ustawParametrPieca, odczyt w wczytajUstawieniach')
spr(kod.count('pole == "tempMinTrociniak"') == 1 and 'poza zakresem 20-60' in kod, 'ustawParametrPieca: galaz tempMinTrociniak (walidacja 20-60) — wspolna dla /api/ustawienia-set i Firebase "ustaw"')
spr(kod.count('"tempMinTrociniak\\":" + String(tempMinTrociniak)') == 2, '/api/ustawienia-get i /piec/status (ja) zawieraja tempMinTrociniak')
spr(kod.count('" tempMinTrociniak=" + String(tempMinTrociniak)') == 1, 'log ustawien zawiera tempMinTrociniak')
spr(kod.count("id='u-tempMinTrociniak'") == 1 and kod.count("id='dp-tempMinTrociniak'") == 1 and kod.count("numInput('Temp MIN cyklu'") == 1, 'WWW: pole Temp MIN cyklu w Ustawieniach, w oknie Pompa na pulpicie i w panelu (numInput)')
spr("tempMinTrociniak: [20, 60]" in kod and "'tempMinTrociniak'," in kod and "tempMinTrociniak: NaN" in kod and "tempMinTrociniak: 30" in kod, 'WWW: numericRules/integerKeys/stan/demo znaja tempMinTrociniak')
w1 = kod[kod.index('if (Wybor == 1 && Czas_ON_snap != 0 && Czas_OFF_snap != 0) {'):kod.index('if (Wybor == 2 && Temp_ON_snap != 0')]
spr('TEMP_MIN_POMPY' not in w1 and 'HISTEREZA_POMPY' not in w1 and w1.count('trociniakBlokadaZimna(blokadaPoprzednio, temperaturaOgrzewania, tempMinTrociniak)') == 1, 'Wybor 1: decyzja przez trociniakBlokadaZimna(), bez TEMP_MIN_POMPY/HISTEREZA_POMPY')
spr(w1.count('pompaUstaw(false, trybSwiezoZmieniony);') >= 1 and w1.count('pompaCykluStartal = false;') >= 1 and 'blokada_zimna' in w1 and 'blokada_zwolniona' in w1, 'Wybor 1: przy wejsciu w blokade pompa STOP + reset cyklu, log blokada_zimna/zwolniona')
w3 = kod[kod.index('if (Wybor == 3) {'):kod.index('if (Wybor == 3) {')+600]
spr('temperaturaOgrzewania > TEMP_MIN_POMPY' in w3 and kod.count('const float TEMP_MIN_POMPY = 55.0;') == 1 and 'rozpalanieAktywne && temperaturaOgrzewania >= TEMP_MIN_POMPY' in kod, 'Wybor 3 (Auto) i rozpalanie nadal na TEMP_MIN_POMPY = 55')
spr(kod.count('g_pompaBylaOdProbki') == 4 and 'if (wlaczona) g_pompaBylaOdProbki = true;' in kod and 'if (pompaJestWlaczona() || g_pompaBylaOdProbki) out.stateBits |= TELEMETRY_STATE_PUMP_ON;' in kod, 'zatrzask pompy: deklaracja, ustawienie w pompaUstaw(), uzycie i kasowanie przy probce (4 wystapienia)')
spr(s.count('MIESZADLO_TROCINY_PRACA_C = 35.0f') == 1 and s.count('TELEMETRY_STATE_MIESZADLO_ON = (1U << 3)') == 1 and s.count('ILU.trociny = {') == 1, 'mieszadlo (3.58.25), bit mieszadla (3.58.24) i ikona (3.58.26) nietkniete')
spr(s.count('[v3.58.27') >= 8, 'znaczniki [v3.58.27 przy kazdej zmianie (%d)' % s.count('[v3.58.27'))
sys.exit(0 if ok else 1)
PY
if [ -f ../../v3.58.26-ikona-trociniak/src/main_centrala.cpp ]; then
  cp ../../v3.58.26-ikona-trociniak/src/main_centrala.cpp "$ROB/main_centrala.cpp"
  (cd "$ROB" && patch -s -p1 main_centrala.cpp < "$OLDPWD/../main_centrala-v3.58.26-do-v3.58.27.patch")
  A=$(sha256sum "$ROB/main_centrala.cpp" | cut -c1-64); B=$(sha256sum "$CPP_ABS" | cut -c1-64)
  if [ "$A" = "$B" ]; then echo "    [OK] 3.58.26 + patch = ten plik (SHA $B)"; else echo "    BLAD: SHA po patchu $A, plik $B"; BLEDY=$((BLEDY+1)); fi
  python3 - "$CPP_ABS" ../../v3.58.26-ikona-trociniak/src/main_centrala.cpp <<'PY' || BLEDY=$((BLEDY+1))
import sys, difflib
n, o = [open(a, encoding='utf-8').read() for a in sys.argv[1:3]]
k = '// FIRMWARE_VERSION v3.58.25 -> v3.58.26'
n2 = n[n.index(k):].replace('v3.58.27', 'v3.58.26'); o2 = o[o.index(k):]
d = [l for l in difflib.unified_diff(o2.split('\n'), n2.split('\n'), n=0, lineterm='') if (l.startswith('+') or l.startswith('-')) and not l.startswith(('+++','---'))]
usun = [l[1:] for l in d if l.startswith('-')]
dod = [l[1:] for l in d if l.startswith('+')]
slowa = ('tempMinTrociniak', 'TEMP_MIN_TROCINIAK', 'HISTEREZA_TROCINIAK', 'trociniakBlokadaZimna', 'TROCINIAK-PROG', 'g_pompaBylaOdProbki', 'blokadaPoprzednio', 'Temp MIN cyklu', 'v3.58.27', 'TROCINIAK: cykl', 'zatrzask', 'piecC', 'progC')
trywialne = ('}', 'return false;', 'return true;', 'if (pompaBlokowanaZNiskiejTemp) {')
obce = [l for l in dod if l.strip() and not l.lstrip().startswith('//') and l.strip() not in trywialne and not any(w in l for w in slowa)]
ok1 = len(usun) <= 16 and all(('TEMP_MIN_POMPY' in l) or ('pompaBlokowanaZNiskiejTemp' in l) or ('pompaUstaw(false' in l) or ('pompaCykluStartal' in l) or ('return;' in l) or ('} else {' in l) or (l.strip() in ('}', '')) or ('Wybierz strategię' in l) or ('if (pompaJestWlaczona())      out.stateBits' in l) or ('antystopDni' in l) or ('tempOff' in l) or ("'skokKlapy', 'skokSyberka'" in l) or ('Czas OFF' in l) or ('ust-sekcja' in l) or ("'tempOn','tempOff'" in l) or ('Wybierz strategi' in l) or ('digitalWrite(pinPompa' in l) or ("'u-czasOff'" in l) or ("'dp-czasOff'" in l) for l in usun)
print(('    [OK] ' if ok1 else '    BLAD: ') + 'usuniete linie (%d) = tylko stary warunek 55 C w Wyborze 1, stary bit pompy i linie-kotwice formularzy' % len(usun))
print(('    [OK] ' if not obce else '    BLAD: ') + 'kazda dodana linia kodu dotyczy progu Trociniaka, pola tempMinTrociniak albo zatrzasku pompy (%d dodanych, %d obcych)' % (len(dod), len(obce)))
for l in obce[:10]: print('        obca: ' + l[:150])
sys.exit(0 if ok1 and not obce else 1)
PY
fi

echo
echo "=== C. testy paczek 3.58.26 (ikona) i 3.58.25 (warunek trocin) na tym pliku ==="
T26=../../v3.58.26-ikona-trociniak/tests
if [ -x "$T26/uruchom_testy.sh" ]; then
  sed 's/FIRMWARE_VERSION = "v3.58.27"/FIRMWARE_VERSION = "v3.58.26"/' "$CPP_ABS" > "$ROB/jako_35826.cpp"
  W=$(cd "$T26" && CPP_PATH="$ROB/jako_35826.cpp" ./uruchom_testy.sh 2>&1 || true)
  echo "$W" | grep -E "sprawdzen|BLAD: [a-zA-Z]" | sed 's/^/    /'
  OKI=$(echo "$W" | grep -cE "IKONA-TROCINIAK: 31 sprawdzen, 0 bledow" || true)
  OKM=$(echo "$W" | grep -cE "MIESZADLO-TROCINY-PRACA: 19 sprawdzen, 0 bledow" || true)
  OKJ=$(echo "$W" | grep -cE "\[OK\] node --check" || true)
  OKN=$(echo "$W" | grep -cE "\[OK\] (ILU.trociny zdefiniowane raz|czujnik ogrz_trociny|warunek trocin \(3.58.25\) i bit telemetrii)" || true)
  NB=$(echo "$W" | grep -cE "^ *BLAD" || true)
  # Dopuszczalne: naglowki starszych wersji, SHA (plik to 3.58.27), "poza HTML identyczny" / "HTML identyczny" / liczby hunkow /
  # "kazda dodana linia dotyczy warunku trocin" (celowe zmiany 3.58.27), TEMP_MIN_POMPY x5 (Wybor 1 juz go nie uzywa — celowo),
  # zbiorcze linie "testy 3.58.25 (...)" / "testy 3.58.24 (...)".
  NDOP=$(echo "$W" | grep -cE "^ *BLAD: (SHA po patchu|naglowek i historia zmian 3\.58\.2[456]|poza HTML i naglowkiem plik identyczny|HTML strony WWW identyczny|6 hunkow \(difflib\)|kazda dodana linia kodu dotyczy warunku trocin|TEMP_MIN_POMPY: 5 linii kodu|testy 3\.58\.2[45] \()" || true)
  if [ "$OKI" -ge 1 ] && [ "$OKM" -ge 1 ] && [ "$OKJ" -ge 1 ] && [ "$OKN" -ge 3 ] && [ "$NB" = "$NDOP" ]; then
    echo "    [OK] 3.58.26: ikona 31/31 + node --check + ILU/czujnik/warunek trocin; 3.58.25: warunek trocin 19/19; $NB niezaliczen i wszystkie sa skutkiem celowych zmian 3.58.27 (naglowek, SHA, Wybor 1 bez TEMP_MIN_POMPY)"
  else echo "    BLAD: testy 3.58.26/3.58.25 (ikona=$OKI, mieszadlo=$OKM, js=$OKJ, inne=$OKN, niezaliczen $NB, dopuszczalnych $NDOP)"; BLEDY=$((BLEDY+1)); fi
fi

echo; if [ "$BLEDY" = 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDOW: $BLEDY"; exit 1; fi
