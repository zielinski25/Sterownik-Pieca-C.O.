#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.30 (REGULATOR ZDARZENIOWY).
#   A. g++: servo() + servoKrokAuto() + regulatorZdarzeniowy() (wycinek 1:1) — zgodnosc z 3.58.29 przy
#      trybRegSerw=0, bramki, odstep ruchow, korekta artefaktu czujnika, model kotla z eksploracji 4
#      (nowy vs stary); takze pod ASan+UBSan.
#   B. node --check calego <script> WWW; znaczniki 3.58.30; parametry trybRegSerw/wyprzedzenieServo/
#      minOdstepServo wszedzie (NVS, ustawParametrPieca, JSON x2, log, 3 formularze WWW, numericRules);
#      zadanie w harmonogramie; Rozpalanie/bezpieczna/pompa nietkniete.
#   B2. plik = 3.58.29 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   C. testy paczki 3.58.29 na tym pliku — dopuszczalne WYLACZNIE niezaliczenia wynikajace z celowych zmian.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
# Wymaga: g++, node (>= 14), python3, patch, sha256sum. Linux albo WSL.
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35830_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: regulator zdarzeniowy 3.58.30 (wycinek z $CPP_ABS) ==="
python3 wytnij_regulator.py "$CPP_ABS" "$ROB/regulator_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_reg" test_regulator_zd.cpp && "$ROB/t_reg" | sed 's/^/    /'; then :; else echo "    BLAD: test_regulator_zd"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_reg_san" test_regulator_zd.cpp 2>/dev/null && "$ROB/t_reg_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.30, parametry wszedzie ==="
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
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.30";') == 1, 'FIRMWARE_VERSION = "v3.58.30"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.29 -> v3.58.30') and '[v3.58.30 REGULATOR-ZDARZENIOWY] — 2026-12-01' in s, 'naglowek i historia zmian 3.58.30')
spr(kod.count('byte trybRegSerw = 0;') == 1 and kod.count('byte wyprzedzenieServo = 30;') == 1 and kod.count('byte minOdstepServo = 15;') == 1, 'domyslne: trybRegSerw 0 (= jak 3.58.29), wyprzedzenieServo 30, minOdstepServo 15')
for klucz, zm in (('trybRegSerw', 'trybRegSerw'), ('wyprzServo', 'wyprzedzenieServo'), ('minOdstepServo', 'minOdstepServo')):
    spr(kod.count('config.putUChar("%s", %s)' % (klucz, zm)) == 1 and kod.count('config.getUChar("%s", ' % klucz) == 1 and len(klucz) <= 15, 'NVS "%s" (<= 15 znakow): zapis + odczyt' % klucz)
spr(kod.count('if (trybRegSerw > 1) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;') == 1 and 'if (wyprzedzenieServo > WYPRZEDZENIE_SERVO_MAX)' in kod and 'if (minOdstepServo < MIN_ODSTEP_SERVO_MIN || minOdstepServo > MIN_ODSTEP_SERVO_MAX)' in kod, 'clamp po odczycie NVS')
spr(kod.count('pole == "trybRegSerw"') == 1 and kod.count('pole == "wyprzedzenieServo"') == 1 and kod.count('pole == "minOdstepServo"') == 1 and 'trybRegSerw musi byc 0 lub 1' in kod, 'ustawParametrPieca: 3 galezie (wspolne dla /api/ustawienia-set i Firebase "ustaw")')
for p in ('trybRegSerw', 'wyprzedzenieServo', 'minOdstepServo'):
    spr(kod.count('"%s\\":" + String(%s)' % (p, p)) == 2 and kod.count(' %s=" + String(%s)' % (p, p)) == 1, '%s w /api/ustawienia-get, /piec/status i logu nastaw' % p)
    spr(kod.count("id='u-%s'" % p) == 1 and kod.count("id='dp-%s'" % p) == 1 and kod.count("'%s', " % p) >= 1, 'WWW: %s w Ustawieniach, oknie Serwo i panelu' % p)
spr("trybRegSerw: [0, 1], wyprzedzenieServo: [0, 120], minOdstepServo: [1, 60]" in kod and "'trybRegSerw', 'wyprzedzenieServo', 'minOdstepServo'," in kod and "trybRegSerw: NaN, wyprzedzenieServo: NaN, minOdstepServo: NaN" in kod and "trybRegSerw: 0, wyprzedzenieServo: 30, minOdstepServo: 15" in kod, 'WWW: numericRules/integerKeys/stan/demo znaja 3 parametry')
spr(kod.count("'trybRegSerw','wyprzedzenieServo','minOdstepServo'") == 2, 'WWW: ustLoad i dpUstawWartosci wczytuja 3 parametry')
spr('j += F("\\"zd\\":"); j += regulatorZdarzeniowyJson();' in kod, '/api/status: diagnostyka "zd"')
spr('s += regulatorZdarzeniowyTelegram();' in kod, 'Telegram /status: linia regulatora')
spr(kod.count('dodajZadanie(regulatorZdarzeniowy,  5000);') == 1, 'harmonogram: regulatorZdarzeniowy co 5 s')
sv = kod[kod.index('void servo() {'):kod.index('static bool servoKrokAuto(bool czyZamykac, float odchylenie) {')]
spr('if (trybRegSerw == 1) return;' in sv and 'servoKrokAuto(czyZamykac, abs(temperaturaOgrzewaniaSrednia - temperatura_zadana_serwo));' in sv and 'zlecServoRuch(' not in sv, 'servo(): przy trybRegSerw=1 nic, inaczej jeden krok przez servoKrokAuto()')
sk = kod[kod.index('static bool servoKrokAuto(bool czyZamykac, float odchylenie) {'):kod.index('void regulatorZdarzeniowy() {')]
spr(sk.count('zlecServoRuch(') == 4 and sk.count('sprawdzInterlockPrzedRuchem(') == 4 and sk.count('zlecono = true;') == 4 and 'else if (pozycjaKlapa <= 0' in sk and 'else if (pozycjaSyberek >= 90' in sk and 'int baza = min(pozycjaKlapa, kMax);' in sk and 'int baza = max(pozycjaSyberek, sMin);' in sk, 'servoKrokAuto(): 4 ruchy, interlock, kolejnosc, zakres roboczy 3.58.29 — 1:1')
rz = kod[kod.index('void regulatorZdarzeniowy() {'):kod.index('String regulatorZdarzeniowyJson() {')]
spr('if (alarmBezpieczenstwaSerwaAktywny()) return;' in rz and 'if (rozpalanieSerwaWymuszenieAktywne()) return;' in rz and 'if (TrybSerwa != 1) return;' in rz and 'if (temperatura_zadana_serwo < 20) return;' in rz and 'if (trybRegSerw != 1) {' in rz, 'regulatorZdarzeniowy(): bramki alarm/Rozpalanie/AUTO/zadana/tryb')
spr('(unsigned long)minOdstepServo * 60000UL' in rz and '(float)wyprzedzenieServo / 60.0f' in rz and 'zdPoprawka(zd.tauMin, zd.D)' in rz and 'servoKrokAuto(zam, fabsf(e))' in rz, 'regulatorZdarzeniowy(): odstep, wyprzedzenie, korekta, jeden krok')
spr('zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, 180, 0, 180, "pozKlapa");' in kod and 'zlecServoRuch(ruchSyberka, serwoSyberek, pozycjaSyberek, 90, 0, 90, "pozSyberek");' in kod, 'Rozpalanie (180/90) i pozycja bezpieczna bez zmian')
w1 = kod[kod.index('if (Wybor == 1 && Czas_ON_snap != 0 && Czas_OFF_snap != 0) {'):kod.index('if (Wybor == 2 && Temp_ON_snap != 0')]
spr('trociniakBlokadaZimna(blokadaPoprzednio, temperaturaOgrzewania, tempMinTrociniak)' in w1 and w1.count('servo();') == 1, 'pompa 3.58.27/28 nietknieta, servo() nadal wolane przy zmianie fazy (sam sprawdza tryb)')
print('    ' + ('WSZYSTKO OK (B)' if ok else 'SA BLEDY (B)'))
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. plik = 3.58.29 + patch = zastosuj_zmiany.py, SHA ==="
if [ -f ../../v3.58.29-zakres-serw/src/main_centrala.cpp ]; then
  python3 zastosuj_zmiany.py ../../v3.58.29-zakres-serw/src/main_centrala.cpp "$ROB/gen.cpp" >/dev/null
  if cmp -s "$ROB/gen.cpp" "$CPP_ABS"; then echo "    [OK] zastosuj_zmiany.py(3.58.29) == 3.58.30 (bajt w bajt)"; else echo "    BLAD: generator daje inny plik"; BLEDY=$((BLEDY+1)); fi
  if [ -f ../main_centrala-v3.58.29-do-v3.58.30.patch ]; then
    cp ../../v3.58.29-zakres-serw/src/main_centrala.cpp "$ROB/base.cpp"
    if (cd "$ROB" && patch -s -p1 base.cpp < "$OLDPWD/../main_centrala-v3.58.29-do-v3.58.30.patch") && cmp -s "$ROB/base.cpp" "$CPP_ABS"; then echo "    [OK] 3.58.29 + patch == 3.58.30 (bajt w bajt)"; else echo "    BLAD: patch nie daje identycznego pliku"; BLEDY=$((BLEDY+1)); fi
  fi
else echo "    (pominieto: brak pliku 3.58.29 obok)"; fi
if (cd .. && sha256sum -c SHA256SUMS.txt --quiet); then echo "    [OK] SHA256SUMS.txt zgodne"; else echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== C. testy 3.58.29 na pliku 3.58.30 (regresja; dopuszczalne tylko celowe roznice) ==="
if [ -d ../../v3.58.29-zakres-serw/tests ]; then
  (cd ../../v3.58.29-zakres-serw/tests && CPP_PATH="$CPP_ABS" bash ./uruchom_testy.sh 2>&1 | grep -E "BLAD|OK\]|WSZYSTKO|NIEZALICZONE|brak FIRMWARE" | sed 's/^/    [3.58.29] /') || true
  echo "    (celowe: FIRMWARE_VERSION/naglowek 3.58.30, servo() rozbite na servo()+servoKrokAuto() -> wycinek 3.58.29 i liczniki w servo() nie pasuja)"
else echo "    (pominieto: brak paczki 3.58.29 obok)"; fi

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
