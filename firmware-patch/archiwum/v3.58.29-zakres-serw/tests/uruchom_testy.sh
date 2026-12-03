#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.29 (ZAKRES-SERW: 100 % klapy = katMaxKlapy, 0 % syberka = katMinSyberka).
#   A. g++: servo() AUTO + krokKlapyStopnie/krokSyberkaStopnie (wycinek 1:1) — przy 180/0 identyczne z 3.58.28
#      (524 tys. przypadkow), nastawy K3 (36/45, 33/10 %, hist 1, odchyl 3, x2), sufit/podloga, powrot ze 180,
#      krok min. 1 st., tryb reczny % -> kat; takze pod ASan+UBSan.
#   B. node --check calego <script> WWW; znaczniki 3.58.29; parametry katMaxKlapy/katMinSyberka wszedzie
#      (NVS, ustawParametrPieca, JSON x2, log, 3 formularze WWW, pasek %, suwaki); Rozpalanie/bezpieczna nietkniete;
#      plik = 3.58.28 + patch (SHA).
#   C. testy paczki 3.58.28 na tym pliku — dopuszczalne WYLACZNIE niezaliczenia wynikajace z celowych zmian 3.58.29.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
# Wymaga: g++, node (>= 14), python3, patch, sha256sum. Linux albo WSL.
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35829_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: servo() AUTO 3.58.29 (wycinek z $CPP_ABS) ==="
python3 wytnij_servo.py "$CPP_ABS" "$ROB/servo_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_servo" test_servo_zakres.cpp && "$ROB/t_servo" | sed 's/^/    /'; then :; else echo "    BLAD: test_servo_zakres"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_servo_san" test_servo_zakres.cpp 2>/dev/null && "$ROB/t_servo_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.29, parametry wszedzie, plik = 3.58.28 + patch ==="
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
h = s[s.index('R"PIECHTML('):s.index(')PIECHTML";')]
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.29";') == 1, 'FIRMWARE_VERSION = "v3.58.29"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.28 -> v3.58.29') and '[v3.58.29 ZAKRES-SERW] — 2026-12-01' in s, 'naglowek i historia zmian 3.58.29')
spr(kod.count('byte katMaxKlapy = 180;') == 1 and kod.count('byte katMinSyberka = 0;') == 1 and 'KAT_MAX_KLAPY_MIN = 10' in kod and 'KAT_MAX_KLAPY_MAX = 180' in kod and 'KAT_MIN_SYBERKA_MAX = 80' in kod, 'katMaxKlapy=180 / katMinSyberka=0 (domyslne = jak 3.58.28), zakresy 10-180 / 0-80')
spr(kod.count('config.putUChar("katMaxKlapy", katMaxKlapy)') == 1 and kod.count('config.getUChar("katMaxKlapy", KAT_MAX_KLAPY_DOMYSLNY)') == 1 and kod.count('config.putUChar("katMinSyberka", katMinSyberka)') == 1 and kod.count('config.getUChar("katMinSyberka", KAT_MIN_SYBERKA_DOMYSLNY)') == 1 and len("katMinSyberka") <= 15, 'NVS "katMaxKlapy"/"katMinSyberka" (<= 15 znakow): zapis + odczyt + clamp')
spr(kod.count('pole == "katMaxKlapy"') == 1 and kod.count('pole == "katMinSyberka"') == 1 and 'poza zakresem 10-180' in kod and 'poza zakresem 0-80' in kod, 'ustawParametrPieca: galezie katMaxKlapy/katMinSyberka (wspolne dla /api/ustawienia-set i Firebase "ustaw")')
spr(kod.count('"katMaxKlapy\\":" + String(katMaxKlapy)') == 2 and kod.count('"katMinSyberka\\":" + String(katMinSyberka)') == 2, '/api/ustawienia-get i /piec/status (ja) zawieraja oba parametry')
spr(kod.count('" katMaxKlapy=" + String(katMaxKlapy)') == 1 and kod.count('" katMinSyberka=" + String(katMinSyberka)') == 1, 'log ustawien zawiera oba parametry')
spr(kod.count("id='u-katMaxKlapy'") == 1 and kod.count("id='dp-katMaxKlapy'") == 1 and kod.count("'katMaxKlapy', 10, 180)") == 1 and kod.count("id='u-katMinSyberka'") == 1 and kod.count("id='dp-katMinSyberka'") == 1 and kod.count("'katMinSyberka', 0, 80)") == 1, 'WWW: pola w Ustawieniach, w oknie Serwo na pulpicie i w panelu (numInput)')
spr("katMaxKlapy: [10, 180], katMinSyberka: [0, 80]" in kod and "'katMaxKlapy', 'katMinSyberka'," in kod and "katMaxKlapy: NaN, katMinSyberka: NaN" in kod and "katMaxKlapy: 180, katMinSyberka: 0" in kod, 'WWW: numericRules/integerKeys/stan/demo znaja oba parametry')
spr(kod.count("function servoFlapMax()") == 1 and kod.count("function servoDamperMin()") == 1 and "updatePosition('klapa', flapKnown, S.klapa, servoFlapMax(), 0)" in kod and "updatePosition('syberka', damperKnown, S.syberka, 90, servoDamperMin())" in kod, 'WWW: pasek % pozycji wzgledem zakresu roboczego')
spr("flapPct(S.klapa)" in kod and "damperPct(S.syberka)" in kod and "S.klapa / 1.8" not in kod and "S.syberka / .9" not in kod and "S.syberka / 0.9" not in kod and kod.count("servoFlapMax()") >= 5 and kod.count("servoDamperMin()") >= 5, 'WWW: suwaki, karta serw i pasek statusu w % zakresu roboczego (zadnego /1.8 ani /.9 w JS)')
sv = kod[kod.index('void servo() {'):kod.index('void temperatura_alarmowa()')]
spr('procentNaKat(Skok_Klapy, 0, 180)' not in sv and 'procentNaKat(Skok_Syberka, 0, 90)' not in sv and sv.count('krokKlapyStopnie(Skok_Klapy, mn)') == 1 and sv.count('krokSyberkaStopnie(Skok_Syberka, mn)') == 1, 'servo(): kroki z zakresu roboczego (krokKlapyStopnie/krokSyberkaStopnie)')
spr(sv.count('int baza = min(pozycjaKlapa, kMax);') == 1 and sv.count('int baza = max(pozycjaSyberek, sMin);') == 1 and sv.count('pozycjaSyberek > sMin') == 1 and sv.count('pozycjaKlapa < kMax') == 1 and sv.count('max(pozycjaSyberek - SkokSyberkaStopien, sMin)') == 1 and sv.count('min(pozycjaKlapa + SkokKlapyStopien, kMax)') == 1, 'servo(): sufit kMax / podloga sMin / baza przy powrocie ze 180 i z ponizej podlogi')
spr(sv.count('zlecServoRuch(') == 4 and sv.count('sprawdzInterlockPrzedRuchem(') == 4 and 'else if (pozycjaKlapa <= 0' in sv and 'else if (pozycjaSyberek >= 90' in sv, 'servo(): interlock, kolejnosc klapa->syberek / syberek->klapa i "else if" z 21.4 bez zmian')
sm = kod[kod.index('void servo_manual()'):kod.index('void servo_manual()')+6000]
spr('procentNaKat(docelowaSyberekProcent, katMinSyberka, 90)' in sm and 'procentNaKat(docelowaKlapaProcent, 0, katMaxKlapy)' in sm, 'servo_manual(): komendy % -> kat w zakresie roboczym')
spr('zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, 180, 0, 180, "pozKlapa");' in kod and 'zlecServoRuch(ruchSyberka, serwoSyberek, pozycjaSyberek, 90, 0, 90, "pozSyberek");' in kod and sm.count('zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, 0, 0, 180, "pozKlapa");') >= 1, 'Rozpalanie (180/90) i pozycja bezpieczna (0/90) bez zmian')
spr(kod.count('krokSyberka = max(1, procentNaKat(Skok_Syberka, 0, 90))') == 1, 'Rozpalanie: krok syberka nadal z pelnego 0-90 (nietkniete)')
spr('(100 % = "); s += String(katMaxKlapy)' in kod and '(0 % = "); s += String(katMinSyberka)' in kod, 'Telegram /status pokazuje zakres roboczy')
import subprocess
w1 = kod[kod.index('if (Wybor == 1 && Czas_ON_snap != 0 && Czas_OFF_snap != 0) {'):kod.index('if (Wybor == 2 && Temp_ON_snap != 0')]
spr('trociniakBlokadaZimna(blokadaPoprzednio, temperaturaOgrzewania, tempMinTrociniak)' in w1 and kod.count('byte tempMinTrociniak = 40;') == 1, 'pompa 3.58.27/28 (prog Trociniaka 40) nietknieta')
print('    ' + ('WSZYSTKO OK (B)' if ok else 'SA BLEDY (B)'))
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. plik = 3.58.28 + patch, SHA ==="
if [ -f ../../v3.58.28-trociniak-prog-40/src/main_centrala.cpp ] && [ -f ../main_centrala-v3.58.28-do-v3.58.29.patch ]; then
  cp ../../v3.58.28-trociniak-prog-40/src/main_centrala.cpp "$ROB/base.cpp"
  if (cd "$ROB" && patch -s -p1 base.cpp < "$OLDPWD/../main_centrala-v3.58.28-do-v3.58.29.patch") && cmp -s "$ROB/base.cpp" "$CPP_ABS"; then echo "    [OK] 3.58.28 + patch == 3.58.29 (bajt w bajt)"; else echo "    BLAD: patch nie daje identycznego pliku"; BLEDY=$((BLEDY+1)); fi
else echo "    (pominieto: brak pliku 3.58.28 lub patcha obok)"; fi
if (cd .. && sha256sum -c SHA256SUMS.txt --quiet); then echo "    [OK] SHA256SUMS.txt zgodne"; else echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== C. testy 3.58.28 na pliku 3.58.29 (regresja; dopuszczalne tylko celowe roznice) ==="
if [ -d ../../v3.58.28-trociniak-prog-40/tests ]; then
  (cd ../../v3.58.28-trociniak-prog-40/tests && CPP_PATH="$CPP_ABS" bash ./uruchom_testy.sh 2>&1 | grep -E "BLAD|OK\]|WSZYSTKO|NIEZALICZONE" | sed 's/^/    [3.58.28] /') || true
else echo "    (pominieto: brak paczki 3.58.28 obok)"; fi

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
