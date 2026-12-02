#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.35 (NASTAWY WG TRYBU: Telegram/WWW pokazuja tylko nastawy uzywane w biezacym trybie regulatora).
#   A.  g++: regulator PI 3.58.34 (regresja, test bez zmian). A2. regulator zdarzeniowy (regresja).
#   A3. g++: Telegram — nastawaRegUzywana(), raport i menu /nastawy wg trybu 0/1/2 (+ regresja 3.58.32-34).
#   A4. g++: rekord telemetrii (regresja).
#   B.  node --check obu <script> WWW; tabela JS regNastawaUzywana (2 kopie) = tabela C++; znaczniki 3.58.35;
#       bloki nietkniete identyczne z 3.58.34 (regulatory, serwa, ustawParametrPieca, spool, serializator, parser).
#   B2. plik = 3.58.34 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35835_test"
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
echo "=== A3. g++: Telegram — nastawy wg trybu (raport + menu) ==="
python3 wytnij_telegram.py "$CPP_ABS" "$ROB/telegram_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tg" test_telegram_przyciski.cpp && (cd "$ROB" && ./t_tg | grep -v '^LOG ' | grep '3.58.35\|bledow' | sed 's/^/    /'); then :; else echo "    BLAD: test_telegram_przyciski"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== A4. g++: rekord telemetrii 3.58.33 — regresja ==="
python3 wytnij_telemetria.py "$CPP_ABS" "$ROB/telemetria_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tel" test_telemetria_zd.cpp && (cd "$ROB" && ./t_tel | tail -1 | sed 's/^/    /'); then :; else echo "    BLAD: test_telemetria_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.35, bloki nietkniete = 3.58.34 ==="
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
node - "$ROB" <<'JS' || BLEDY=$((BLEDY+1))
// tabela JS (obie kopie) = tabela C++ (test A3 sprawdza C++); tu sprawdzamy JS wprost
const fs = require('fs'); const rob = process.argv[2];
let ok = true; const spr = (w, co) => { console.log((w ? '    [OK] ' : '    BLAD: ') + co); ok = ok && w; };
for (const [plik, nazwa] of [['/www.js', 'PWA'], ['/www2.js', 'strona WWW']]) {
  const src = fs.readFileSync(rob + plik, 'utf8');
  const m = src.match(/function regNastawaUzywana\(pole, tryb\) ?\{[\s\S]*?\n {0,2}\}/);
  if (!m) { spr(false, nazwa + ': brak regNastawaUzywana'); continue; }
  const f = new Function('return ' + m[0])();
  const T = { 0: { histerServo: 1, wyprzedzenieServo: 0, minOdstepServo: 0, skokKlapy: 1, skokSyberka: 1, odchylTemp: 1, mnoznik: 1, tempZadServo: 1, katMaxKlapy: 1 },
              1: { histerServo: 1, wyprzedzenieServo: 1, minOdstepServo: 1, skokKlapy: 1, skokSyberka: 1, odchylTemp: 1, mnoznik: 1, tempZadServo: 1, katMaxKlapy: 1 },
              2: { histerServo: 0, wyprzedzenieServo: 1, minOdstepServo: 0, skokKlapy: 0, skokSyberka: 0, odchylTemp: 0, mnoznik: 0, tempZadServo: 1, katMaxKlapy: 1 } };
  let w = true; for (const t in T) for (const k in T[t]) if (!!f(k, Number(t)) !== !!T[t][k]) { w = false; console.log('      roznica: ' + nazwa + ' ' + k + ' tryb ' + t); }
  w = w && f('histerServo', null) === true && f('histerServo', NaN) === true;
  spr(w, nazwa + ': regNastawaUzywana = tabela C++ (0: bez wyprzedzenia/odstepu; 1: wszystko; 2: tylko zadana/wyprzedzenie/katy; nieznany tryb -> wszystko)');
}
process.exit(ok ? 0 : 1);
JS
python3 - "$CPP_ABS" <<'PY' || BLEDY=$((BLEDY+1))
import sys
s = open(sys.argv[1], encoding='utf-8').read()
kod = '\n'.join(l for l in s.split('\n') if not l.lstrip().startswith('//'))
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.35";') == 1, 'FIRMWARE_VERSION = "v3.58.35"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.34 -> v3.58.35') and '[v3.58.35 NASTAWY-WG-TRYBU] — 2026-12-02' in s, 'naglowek i historia zmian 3.58.35')
spr(kod.count('static bool nastawaRegUzywana(const char* pole, byte tryb) {') == 1 and kod.count('static String nastawyRegNieuzywane(byte tryb) {') == 1 and kod.index('byte minOdstepServo = 15;') < kod.index('static bool nastawaRegUzywana(') < kod.index('String buildTelegramNastawyReport() {'), 'nastawaRegUzywana/nastawyRegNieuzywane raz, po deklaracjach nastaw, przed Telegramem')
spr(kod.count('function regNastawaUzywana(') == 2 and kod.count('function ustRegWidocznosc(prefix, tryb)') == 1 and kod.count("ustRegWidocznosc('u-', d.trybRegSerw)") == 1 and kod.count("ustRegWidocznosc('dp-', d.trybRegSerw)") == 1 and kod.count("ustRegWidocznosc('u-', d.wartosc); ustRegWidocznosc('dp-', d.wartosc);") == 1, 'WWW: 2 kopie tabeli JS, ustRegWidocznosc wolane przy wczytaniu (u-, dp-) i po zapisie trybRegSerw')
spr(kod.count("regRow('histerServo'") == 1 and kod.count("regRow('wyprzedzenieServo'") == 1 and kod.count("regRow('minOdstepServo'") == 1 and kod.count("regRow('skokKlapy'") == 1 and kod.count("regRow('skokSyberka'") == 1 and kod.count("regRow('odchylTemp'") == 1 and kod.count("regRow('mnoznik'") == 1 and kod.count("regRow('tempZadServo'") == 0 and kod.count("regRow('katMaxKlapy'") == 0, 'PWA: 7 wierszy przez regRow (zadana i katy zawsze widoczne)')
spr(kod.count('nastawaRegUzywana("') == 14, 'Telegram: 14 uzyc nastawaRegUzywana (raport 7 + menu 7)')
spr(kod.count("id='u-regInfo'") == 1 and kod.count("id='dp-regInfo'") == 1, 'WWW: info o schowanych nastawach (u-regInfo, dp-regInfo)')
p34 = sys.argv[1].replace('v3.58.35-nastawy-wg-trybu', 'v3.58.34-regulator-pi')
try:
    s34 = open(p34, encoding='utf-8').read()
except OSError:
    s34 = None
if s34:
    def blok(t, a, b): return t[t.index(a):t.index(b)]
    spr(blok(s, 'void servo() {', 'String buildTelegramStatusReport() {') == blok(s34, 'void servo() {', 'String buildTelegramStatusReport() {'), 'servo()/servoKrokAuto()/regulatory 0-1-2/JSON/Telegram status/alarmy identyczne z 3.58.34')
    spr(blok(s, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;') == blok(s34, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;'), 'ustawParametrPieca identyczna z 3.58.34 (kazde pole nadal przyjmowane)')
    spr(blok(s, 'static int16_t encodeTempDiag(', 'static bool nastawaRegUzywana(') == blok(s34, 'static int16_t encodeTempDiag(', '// [v3.58.35 NASTAWY-WG-TRYBU] Ktore nastawy maja znaczenie') if False else blok(s, 'static int16_t encodeTempDiag(', 'byte minOdstepServo = 15;') == blok(s34, 'static int16_t encodeTempDiag(', 'byte minOdstepServo = 15;'), 'encodeTempDiag .. deklaracje nastaw identyczne z 3.58.34')
    spr(blok(s, 'static bool spoolR252EnsureDir() {', 'bool sendTelegramTrybMenu() {') == blok(s34, 'static bool spoolR252EnsureDir() {', 'bool sendTelegramTrybMenu() {') and blok(s, 'bool sendTelegramTrybMenu() {', 'bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {') == blok(s34, 'bool sendTelegramTrybMenu() {', 'bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {'), 'spool / Telegram do sendTelegramNastawyMenu identyczne z 3.58.34')
    spr(blok(s, 'static bool tgParsujUstawPrzycisk(', 'void tgTaskFn(') == blok(s34, 'static bool tgParsujUstawPrzycisk(', 'void tgTaskFn('), 'parser przyciskow / serializator / wysylka Firebase identyczne z 3.58.34')
    spr(blok(s, '// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.', 'static int16_t encodeTempDiag(') == blok(s34, '// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.', 'static int16_t encodeTempDiag('), 'TelemetrySample (ABI spoola) identyczna z 3.58.34')
    pt = open(sys.argv[1].replace('src/main_centrala.cpp', 'main_centrala-v3.58.34-do-v3.58.35.patch'), encoding='utf-8').read()
    hunki = pt.split('\n@@ ')[1:]
    zle = [h.split('\n')[0] for h in hunki if '3.58.35' not in '\n'.join(l for l in h.split('\n') if l.startswith('+'))]
    spr(len(hunki) == 14 and not zle, 'patch: 14 kawalkow, kazdy oznaczony 3.58.35 (%s)' % (zle or 'ok'))
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.34-regulator-pi/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.34-regulator-pi/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.34) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.34-do-v3.58.35.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.34 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.34-regulator-pi — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
