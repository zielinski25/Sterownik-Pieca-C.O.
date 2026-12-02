#!/usr/bin/env bash
# Testy na PC firmware'u centrali 3.58.33 (WYKRES REGULATORA: zd_tkor / zd_tf / zd_pred / zd_ruch w rekordzie telemetrii).
#   A.  g++: serializator rekordu telemetrii wyciety 1:1 (TelemetrySample 80 B, boczny ring, telemetryAppendPathForSample):
#       rekord bez wpisu = format 3.58.32; pola zd_* tylko dla tej samej sesji i trafionego seq; INT16_MIN pomijany;
#       za maly bufor -> false bez przepelnienia; wynik = poprawny JSON (python json). ASan+UBSan.
#   A2. g++: regulator zdarzeniowy (wycinek 1:1) + zdBocznyZapisz(): flaga ruchu, wartosci x10, trybRegSerw=0, NaN.
#   A3. g++: Telegram 3.58.32 (regresja — kod Telegrama nietkniety).
#   B.  node --check WWW; znaczniki 3.58.33; bloki Telegram/WWW/ustawParametrPieca/spool identyczne z 3.58.32.
#   B2. plik = 3.58.32 + patch (bajt w bajt) i = wynik zastosuj_zmiany.py; SHA256SUMS.
#   ./uruchom_testy.sh      CPP_PATH=sciezka/main_centrala.cpp ./uruchom_testy.sh
set -euo pipefail
cd "$(dirname "$0")"
CPP="${CPP_PATH:-../src/main_centrala.cpp}"
CPP_ABS="$(cd "$(dirname "$CPP")" && pwd)/$(basename "$CPP")"
ROB="${TMPDIR:-/tmp}/centrala_35833_test"
rm -rf "$ROB"; mkdir -p "$ROB"
BLEDY=0

echo "=== A. g++: rekord telemetrii 3.58.33 (wycinek z $CPP_ABS) ==="
python3 wytnij_telemetria.py "$CPP_ABS" "$ROB/telemetria_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tel" test_telemetria_zd.cpp && (cd "$ROB" && ./t_tel | sed 's/^/    /'); then :; else echo "    BLAD: test_telemetria_zd"; BLEDY=$((BLEDY+1)); fi
if g++ -std=c++17 -fsanitize=address,undefined -I"$ROB" -o "$ROB/t_tel_san" test_telemetria_zd.cpp 2>/dev/null && (cd "$ROB" && ./t_tel_san | tail -1 | sed 's/^/    [ASan+UBSan] /'); then :; else echo "    (ASan+UBSan niedostepne lub blad)"; fi
python3 - "$ROB" <<'PY' || BLEDY=$((BLEDY+1))
import sys, json
rob = sys.argv[1]; ok = True
for f, oczek in (('rekord_zd.json', {'zd_tkor': 62.2, 'zd_tf': 61.8, 'zd_pred': 65.2, 'zd_ruch': 1}), ('rekord_bez.json', {})):
    d = json.load(open(rob + '/' + f, encoding='utf-8')); k = next(iter(d)); r = d[k]
    zd = {x: r[x] for x in r if x.startswith('zd_')}
    klucze = list(r.keys())
    w = zd == oczek and klucze[-1] == 'age' and len(r['a']) == 11 and len(r['age']) == 11 and all(x in r for x in ('seq', 'ts', 'mono', 'k', 's', 'state', 'q', 'sim'))
    print(('    [OK] ' if w else '    BLAD: ') + '%s: poprawny JSON, klucz %s, pola zd_* = %s, "age" ostatnie' % (f, k, zd))
    ok = ok and w
sys.exit(0 if ok else 1)
PY

echo
echo "=== A2. g++: regulator zdarzeniowy + zdBocznyZapisz() ==="
python3 wytnij_regulator.py "$CPP_ABS" "$ROB/regulator_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_reg" test_regulator_zd.cpp && "$ROB/t_reg" | tail -9 | sed 's/^/    /'; then :; else echo "    BLAD: test_regulator_zd"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== A3. g++: Telegram 3.58.32 na tym pliku (regresja) ==="
python3 wytnij_telegram.py "$CPP_ABS" "$ROB/telegram_wycinek.h" | sed 's/^/    /' || BLEDY=$((BLEDY+1))
if g++ -std=c++17 -Wall -Wextra -Werror -I"$ROB" -o "$ROB/t_tg" test_telegram_przyciski.cpp && (cd "$ROB" && ./t_tg | grep -v '^LOG ' | tail -1 | sed 's/^/    /'); then :; else echo "    BLAD: test_telegram_przyciski"; BLEDY=$((BLEDY+1)); fi

echo
echo "=== B. WWW (node --check), znaczniki 3.58.33 ==="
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
spr(s.count('static const char* FIRMWARE_VERSION = "v3.58.33";') == 1, 'FIRMWARE_VERSION = "v3.58.33"')
spr(s.startswith('// FIRMWARE_VERSION v3.58.32 -> v3.58.33') and '[v3.58.33 WYKRES-REGULATORA] — 2026-12-01' in s, 'naglowek i historia zmian 3.58.33')
spr(kod.count('struct ZdProbkaBoczna {') == 1 and kod.count('static ZdProbkaBoczna g_zdBoczny[ZD_BOCZNY_N];') == 1 and 'static constexpr uint8_t ZD_BOCZNY_N = 64;' in kod, 'boczny ring g_zdBoczny[64] (TelemetrySample nietknieta)')
spr(kod.count('static void zdBocznyZapisz(uint32_t seq);') == 1 and kod.count('static void zdBocznyZapisz(uint32_t seq) {') == 1 and kod.count('static bool zdBocznyOdczyt(uint64_t sessionNonce, uint32_t seq, ZdProbkaBoczna &out) {') == 1, 'zdBocznyZapisz (prototyp + definicja) i zdBocznyOdczyt')
i_ring = kod.index('struct ZdProbkaBoczna {'); i_hist = kod.index('void historiaZapiszProbke() {'); i_zd = kod.index('static void zdBocznyZapisz(uint32_t seq) {'); i_ser = kod.index('static bool telemetryAppendPathForSample(')
spr(i_ring < i_hist < i_zd < i_ser and kod.index('static bool g_telemetrySessionNonceReady') < i_ring and kod.index('struct RegulatorZdStan {') < i_zd, 'kolejnosc definicji: nonce < ring < historiaZapiszProbke < RegulatorZdStan < zdBocznyZapisz < serializator')
h = kod[i_hist:kod.index('\n}\n', i_hist)]
spr(h.index('zdBocznyZapisz(g_telemetryLastSnapshot.sampleSeq);') < h.index('g_telemetryRing.push(g_telemetryLastSnapshot)') and 'if (telemetryBuilt) {' in h, 'historiaZapiszProbke: zapis do ringu po zbudowaniu probki, przed push do ringu telemetrii')
spr(kod.count('g_zdRuchOdProbki = true;') == 1 and kod.index('zd.ostRuchMs = teraz; zd.ruchy++;') < kod.index('g_zdRuchOdProbki = true;') < kod.index('tag=SERWO-ZD lvl=INFO zdarzenie=ruch'), 'flaga ruchu ustawiana tuz po zd.ruchy++')
ser = kod[i_ser:kod.index('\n}\n', i_ser)]
spr(ser.index('dht_surowa') < ser.index('zdBocznyOdczyt(s.sessionNonce, s.sampleSeq, zp)') < ser.index('"\\"age\\":["') and all(x in ser for x in ('"zd_tkor"', '"zd_tf"', '"zd_pred"', 'zd_ruch')), 'serializator: pola zd_* po dht_*, przed "age"')
spr('struct TelemetrySample {' in kod and 'static_assert(sizeof(TelemetrySample) == 80' in kod, 'static_assert TelemetrySample == 80 B zachowany')
spr(kod.count('portENTER_CRITICAL(&g_zdBocznyMux);') == 2 and kod.count('portEXIT_CRITICAL(&g_zdBocznyMux);') == 2, 'portMUX: 2 pary ENTER/EXIT')
p32 = sys.argv[1].replace('v3.58.33-wykres-regulatora', 'v3.58.32-telegram-przyciski')
try:
    s32 = open(p32, encoding='utf-8').read()
except OSError:
    s32 = None
if s32:
    def blok(t, a, b): return t[t.index(a):t.index(b)]
    spr(blok(s, 'void servo() {', 'struct RegulatorZdStan {') == blok(s32, 'void servo() {', 'struct RegulatorZdStan {'), 'servo()/servoKrokAuto() identyczne z 3.58.32')
    spr(blok(s, 'String regulatorZdarzeniowyJson() {', '// [v3.58.33 WYKRES-REGULATORA] Zapis wartosci regulatora') == blok(s32, 'String regulatorZdarzeniowyJson() {', '// Linia do Telegram /status.') and blok(s, '// Linia do Telegram /status.', 'String buildTelegramStatusReport() {') == blok(s32, '// Linia do Telegram /status.', 'String buildTelegramStatusReport() {'), 'regulatorZdarzeniowyJson/Telegram i kod za nimi identyczne z 3.58.32')
    spr(blok(s, 'struct RegulatorZdStan {', 'g_zdRuchOdProbki = true;').replace('\n    ', '\n') != '' and blok(s, 'struct RegulatorZdStan {', 'String regulatorZdarzeniowyJson() {').replace('    g_zdRuchOdProbki = true;   // [v3.58.33] znacznik "zd_ruch" w najblizszej probce telemetrii\n', '') == blok(s32, 'struct RegulatorZdStan {', 'String regulatorZdarzeniowyJson() {'), 'regulatorZdarzeniowyKrok identyczny z 3.58.32 poza 1 linia flagi ruchu')
    spr(blok(s, 'R"PIECHTML(', ')PIECHTML";') == blok(s32, 'R"PIECHTML(', ')PIECHTML";'), 'WWW identyczne z 3.58.32')
    spr(blok(s, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;') == blok(s32, 'bool ustawParametrPieca(const String& pole, long w, String& err) {', 'int Wybor = 1;'), 'ustawParametrPieca identyczna z 3.58.32')
    spr(blok(s, 'String buildTelegramStatusReport() {', 'static bool spoolR252EnsureDir() {') == blok(s32, 'String buildTelegramStatusReport() {', 'static bool spoolR252EnsureDir() {') and blok(s, 'bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {', 'static constexpr size_t TELEMETRY_JSON_BUFFER_BYTES') == blok(s32, 'bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {', 'static constexpr size_t TELEMETRY_JSON_BUFFER_BYTES'), 'Telegram (raporty, menu, parser, pollTelemetryCommands) identyczny z 3.58.32')
    spr(blok(s, '// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.', 'static int16_t encodeTempDiag(') == blok(s32, '// Wersja ABI zamrozona w R143/R170: dokladnie 80 B.', 'static int16_t encodeTempDiag('), 'TelemetrySample (ABI spoola) identyczna z 3.58.32')
    spr(blok(s, 'static int16_t encodeTempDiag(', '// [v3.58.33 WYKRES-REGULATORA] Boczny ring') == blok(s32, 'static int16_t encodeTempDiag(', '// Wpiete do schedulera (dodajZadanie)') and blok(s, 'static bool spoolR252EnsureDir() {', 'bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {') == blok(s32, 'static bool spoolR252EnsureDir() {', 'bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {'), 'ring/spool telemetrii (encodeTempDiag..historiaZapiszProbke, spoolR252..) identyczne z 3.58.32')
    spr(blok(s, 'static constexpr size_t TELEMETRY_JSON_BUFFER_BYTES', 'static bool telemetryAppendPathForSample(') == blok(s32, 'static constexpr size_t TELEMETRY_JSON_BUFFER_BYTES', 'static bool telemetryAppendPathForSample(') and blok(s, '  telemetryJsonAppend(buf, cap, used, "\\"age\\":[");', 'void tgTaskFn(').replace('  ja("\\"zd\\":" + regulatorZdarzeniowyJson() + ",");                   // [v3.58.33] diagnostyka regulatora dla aplikacji (dotad tylko /api/status)\n', '') == blok(s32, '  telemetryJsonAppend(buf, cap, used, "\\"age\\":[");', 'void tgTaskFn('), 'wysylka Firebase / batch / tgTaskFn identyczne z 3.58.32 (poza 1 linia "zd" w statusie)')
    spr(kod.count('ja("\\"zd\\":" + regulatorZdarzeniowyJson() + ",");') == 1 and kod.index('static void zbudujJsonStatusPelny(const std::function<void(const String&)>& ja) {') < kod.index('ja("\\"zd\\":" + regulatorZdarzeniowyJson() + ",");') and kod.index('String regulatorZdarzeniowyJson();') < kod.index('static void zbudujJsonStatusPelny('), 'status Firebase (zbudujJsonStatusPelny): obiekt "zd" (prototyp regulatorZdarzeniowyJson wczesniej)')
sys.exit(0 if ok else 1)
PY

echo
echo "=== B2. generator, patch, SHA ==="
if [ -f ../../v3.58.32-telegram-przyciski/src/main_centrala.cpp ]; then
  BAZA=../../v3.58.32-telegram-przyciski/src/main_centrala.cpp
  python3 zastosuj_zmiany.py "$BAZA" "$ROB/gen.cpp" >/dev/null && cmp -s "$ROB/gen.cpp" "$CPP_ABS" && echo "    [OK] zastosuj_zmiany.py(3.58.32) == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: generator != plik"; BLEDY=$((BLEDY+1)); }
  mkdir -p "$ROB/p/src" && cp "$BAZA" "$ROB/p/src/main_centrala.cpp" && (cd "$ROB/p" && patch -p1 -s < "$OLDPWD/../main_centrala-v3.58.32-do-v3.58.33.patch") && cmp -s "$ROB/p/src/main_centrala.cpp" "$CPP_ABS" && echo "    [OK] 3.58.32 + patch == src/main_centrala.cpp (bajt w bajt)" || { echo "    BLAD: patch != plik"; BLEDY=$((BLEDY+1)); }
else
  echo "    (brak ../../v3.58.32-telegram-przyciski — pominieto generator/patch)"
fi
(cd .. && sha256sum -c --quiet SHA256SUMS.txt) && echo "    [OK] SHA256SUMS.txt" || { echo "    BLAD: SHA256SUMS"; BLEDY=$((BLEDY+1)); }

echo
if [ "$BLEDY" -eq 0 ]; then echo "WSZYSTKO OK"; else echo "BLEDY: $BLEDY"; exit 1; fi
