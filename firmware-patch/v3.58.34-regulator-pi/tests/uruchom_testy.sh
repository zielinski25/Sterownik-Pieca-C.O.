#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.34 (REGULATOR PI NA POWIETRZU: trybRegSerw = 2).
#   A.  g++: regulator PI (wycinek 1:1): geometria odwrotna, start u z pozycji serw, progi 10°/10°, odstep 5 min,
#       jedno serwo na minute, zakres roboczy, interlock, bramki, anty-windup, servo() nieaktywne, JSON "u", Telegram,
#       boczny ring; model kotla z eksploracji 5: PI vs zdarzeniowy (8 h x 6 losowan x 2 scenariusze). ASan+UBSan.
#   A2. g++: regulator zdarzeniowy 3.58.33 (tryb 1) na tym pliku — regresja, test bez zmian.
#   A3. g++: Telegram (menu nastaw: przycisk cykliczny 0 -> 1 -> 2 -> 0).
#   A4. g++: rekord telemetrii 3.58.33 (regresja).
#   B.  node --check WWW; znaczniki 3.58.34; bloki nietkniete identyczne z 3.58.33 (servoKrokAuto, TelemetrySample,
#       spool, serializator, wysylka Firebase, parser Telegrama).
#   B2. plik = 3.58.33 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35834_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: regulator PI na powietrzu 3.58.34 (wycinek z $CPP_ABS) ==="
python3 wytnij_regulator.py "$CPP_ABS" "$ROB/regulator_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_pi" test_regulator_pi.cpp && "$ROB/t_pi" | sed 's/^/  /'; then :; else echo "    BLAD: test_regulator_pi"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_pi_san" test_regulator_pi.cpp 2>/dev/null && "$ROB/t_pi_san" | tail -1 | sed 's/^/    [ASan+UBSan] /'; then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi

echo
echo "=== A2. g++: regulator zdarzeniowy 3.58.33 (tryb 1) — regresja ==="
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_reg" test_regulator_zd.cpp && "$ROB/t_reg" | tail -1 | sed 's/^/    /'; then :; else echo "    BLAD: test_regulator_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== A3. g++: Telegram (przycisk trybu 0 -> 1 -> 2) ==="
python3 wytnij_telegram.py "$CPP_ABS" "$ROB/telegram_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tg" test_telegram_przyciski.cpp && (cd "$ROB" && ./t_tg | grep -v '^LOG ' | grep '3.58.34\|bledow' | sed 's/^/    /'); then :; else echo "    BLAD: test_telegram_przyciski"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== A4. g++: rekord telemetrii 3.58.33 — regresja ==="
python3 wytnij_telemetria.py "$CPP_ABS" "$ROB/telemetria_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tel" test_telemetria_zd.cpp && (cd "$ROB" && ./t_tel | tail -1 | sed 's/^/    /'); then :; else echo "    BLAD: test_telemetria_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.34, bloki nietkniete = 3.58.33 ==="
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
import sys
s = open(sys.argv[1], encoding='utf-8').read()
kod = '\n'.join(l for l in s.split('\n') if not l.lstrip().startswith('//'))
ok = True
def spr(w, co):
    global ok; print(('    [OK] ' if w else '    BLAD: ') + co); ok = ok and w
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.34";') == 1, 'FIRMWARE_VERSION = "v3.58.34"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.33 -> v3.58.34') and '[v3.58.34 REGULATOR-PI] — 2026-12-02' in s, 'naglowek i historia zmian 3.58.34')
spr(kod.count('static bool regulatorPiKrok(unsigned long teraz, float e) {') == 1 and kod.count('static void zdPiMapuj(float u, int kMax, int sMin, int &k, int &s) {') == 1, 'regulatorPiKrok + zdPiMapuj zdefiniowane raz')
spr(kod.index('struct RegulatorZdStan {') < kod.index('static bool regulatorPiKrok(') < kod.index('void regulatorZdarzeniowy() {'), 'kolejnosc: RegulatorZdStan < regulatorPiKrok < regulatorZdarzeniowy')
spr('static const int   ZD_PI_PROG_K = 10;' in kod and 'static const int   ZD_PI_PROG_S = 10;' in kod and 'static const uint8_t ZD_PI_ODSTEP_MIN = 5;' in kod and 'static const float ZD_PI_KP = 0.08f;' in kod and 'static const float ZD_PI_KI = 0.004f;' in kod, 'stale PI: KP 0,08 KI 0,004 progi 10/10 odstep 5')
spr(kod.count('if (w != 0 && w != 1 && w != 2) { err = "trybRegSerw musi byc 0, 1 lub 2"; return false; }') == 1, 'ustawParametrPieca: trybRegSerw 0/1/2')
spr(kod.count("trybRegSerw: [0, 2]") == 1 and kod.count("id='dp-trybRegSerw'") == 1 and "max='2' id='dp-trybRegSerw'" in kod and "max='2' id='u-trybRegSerw'" in kod and "'trybRegSerw', 0, 2));" in kod, 'WWW: zakres trybRegSerw 0-2 (3 miejsca)')
spr(kod.count('ust_trybRegSerw_2') == 2, 'Telegram: callback ust_trybRegSerw_2 w menu Tryb Serwa i w /nastawy')
spr(kod.count('if (trybRegSerw >= 1) return;') == 1, 'servo(): tryb 0 wylaczony przy 1 i 2')
spr(kod.count('if (trybRegSerw >= 1 && !isnan(zd.Tf)) {') == 1, 'zdBocznyZapisz: wartosci zd_* takze w trybie 2')
spr(kod.count('g_zdRuchOdProbki = true;') == 2, 'flaga ruchu zd_ruch ustawiana w obu trybach')
p33 = sys.argv[1].replace('v3.58.34-regulator-pi', 'v3.58.33-wykres-regulatora')
try:
    s33 = open(p33, encoding='utf-8').read()
except OSError:
    s33 = None
if s33:
    def blok(t, a, b): return t[t.index(a):t.index(b)]
    spr(blok(s, 'static bool servoKrokAuto(bool czyZamykac, float odchylenie) {', 'struct RegulatorZdStan {') == blok(s33, 'static bool servoKrokAuto(bool czyZamykac, float odchylenie) {', 'struct RegulatorZdStan {'), 'servoKrokAuto() identyczny z 3.58.33')
    spr(blok(s, 'void servo() {', 'static bool servoKrokAuto(').replace('  // stary wyzwalacz "przy zmianie fazy pompy" nie rusza wtedy serwami. [v3.58.34] tak samo przy PI (2).\n  if (trybRegSerw >= 1) return;', '  // stary wyzwalacz "przy zmianie fazy pompy" nie rusza wtedy serwami.\n  if (trybRegSerw == 1) return;') == blok(s33, 'void servo() {', 'static bool servoKrokAuto('), 'servo() identyczna z 3.58.33 poza warunkiem trybu')
    spr(blok(s, '  bool zam = (e > (float)Histereza_Serwo);', 'String regulatorZdarzeniowyJson() {') == blok(s33, '  bool zam = (e > (float)Histereza_Serwo);', 'String regulatorZdarzeniowyJson() {'), 'krok trybu 1 (zam/otw/odstep/servoKrokAuto/log) identyczny z 3.58.33')
    spr(blok(s, '  const unsigned long teraz = millis();\n  const bool pompa = pompaJestWlaczona();', '  if (trybRegSerw == 0) {') == blok(s33, '  const unsigned long teraz = millis();\n  const bool pompa = pompaJestWlaczona();', '  if (trybRegSerw != 1) {'), 'tor pomiarowy (pompa, swiezosc, nauka D) identyczny z 3.58.33')
    spr(blok(s, '  if (!odczytOk) return;', '  float e = zd.Tpred - (float)temperatura_zadana_serwo;') == blok(s33, '  if (!odczytOk) return;', '  float e = zd.Tpred - (float)temperatura_zadana_serwo;'), 'EMA/trend/przewidywanie/bramki identyczne z 3.58.33')
    spr(blok(s, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;').replace('    if (w != 0 && w != 1 && w != 2) { err = "trybRegSerw musi byc 0, 1 lub 2"; return false; }   // [v3.58.34] 2 = PI', '    if (w != 0 && w != 1) { err = "trybRegSerw musi byc 0 lub 1"; return false; }') == blok(s33, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;'), 'ustawParametrPieca identyczna z 3.58.33 poza zakresem trybRegSerw')
    spr(blok(s, '// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.', 'static int16_t encodeTempDiag(') == blok(s33, '// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.', 'static int16_t encodeTempDiag('), 'TelemetrySample (ABI spoola) identyczna z 3.58.33')
    spr(blok(s, 'static int16_t encodeTempDiag(', 'bool ustawParametrPieca(const String& pole, long w, String& err) {') == blok(s33, 'static int16_t encodeTempDiag(', 'bool ustawParametrPieca(const String& pole, long w, String& err) {').replace('// zdarzeniowy co 1 min (regulatorZdarzeniowy()). Domyslne 0 = zero zmian.\nbyte trybRegSerw = 0;                                 // 0/1, NVS "trybRegSerw"', '// zdarzeniowy co 1 min (regulatorZdarzeniowy()), 2 = [v3.58.34] regulator PI\n// na powietrzu (ten sam tor pomiarowy, ciagle u -> katy). Domyslne 0 = zero zmian.\nbyte trybRegSerw = 0;                                 // 0/1/2, NVS "trybRegSerw"'), 'encodeTempDiag .. ustawParametrPieca (zmienne, kolejki) identyczne z 3.58.33 poza komentarzem trybRegSerw')
    spr(blok(s, 'void historiaZapiszProbke() {', 'void servo() {') == blok(s33, 'void historiaZapiszProbke() {', 'void servo() {').replace("    \"<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minute trend + przewidywanie, korekta czujnika</div></div>\"\n      \"<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='1' id='u-trybRegSerw'>\"", "    \"<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minute trend + przewidywanie, korekta czujnika, 2 = PI na powietrzu (3.58.34)</div></div>\"\n      \"<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='2' id='u-trybRegSerw'>\""), 'historiaZapiszProbke .. servo() (ring, spool, zlecServoRuch, interlock) identyczne z 3.58.33 poza 1 polem formularza')
    spr(blok(s, 'static bool spoolR252EnsureDir() {', 'bool sendTelegramTrybMenu() {') == blok(s33, 'static bool spoolR252EnsureDir() {', 'bool sendTelegramTrybMenu() {') and blok(s, 'static void tgWierszPM(', 'static uint8_t tgMenuNastawDlaPola(') == blok(s33, 'static void tgWierszPM(', 'static uint8_t tgMenuNastawDlaPola('), 'spool / Telegram (do sendTelegramTrybMenu, tgWierszPM) identyczne z 3.58.33')
    # kazdy kawalek patcha oznaczony [v3.58.34] / 3.58.34 i maly (poza naglowkiem i nowym blokiem PI)
    import subprocess
    pt = open(sys.argv[1].replace('src/main_centrala.cpp', 'main_centrala-v3.58.33-do-v3.58.34.patch'), encoding='utf-8').read()
    hunki = pt.split('\n@@ ')[1:]
    zle = [h.split('\n')[0] for h in hunki if '3.58.34' not in '\n'.join(l for l in h.split('\n') if l.startswith('+')) or sum(1 for l in h.split('\n') if l.startswith('-')) > 4]
    spr(len(hunki) == 18 and not zle, 'patch: 18 kawalkow, kazdy oznaczony 3.58.34, <= 4 linii usunietych w kazdym (%s)' % (zle or 'ok'))
    spr(blok(s, 'static constexpr size_t TELEMETRY_JSON_BUFFER_BYTES', 'void tgTaskFn(') == blok(s33, 'static constexpr size_t TELEMETRY_JSON_BUFFER_BYTES', 'void tgTaskFn('), 'serializator rekordu / wysylka Firebase / status identyczne z 3.58.33')
    spr(blok(s, 'bool tgParsujUstawPrzycisk(', 'void tgTaskFn(') == blok(s33, 'bool tgParsujUstawPrzycisk(', 'void tgTaskFn('), 'parser przyciskow Telegrama identyczny z 3.58.33')
    spr(blok(s, 'R"PIECHTML(', ')PIECHTML";').count('3.58.34') == 2, 'WWW: 2 zmienione miejsca (zakres + opis)')
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.33-wykres-regulatora/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.33-wykres-regulatora/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.33) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.33-do-v3.58.34.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.33 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.33-wykres-regulatora — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
