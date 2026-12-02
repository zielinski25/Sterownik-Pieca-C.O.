#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator zmian 3.58.32 -> 3.58.33 (WYKRES REGULATORA: zd_tkor / zd_tf / zd_pred / zd_ruch w minutowym rekordzie telemetrii).
Kazda zmiana jako para (stary fragment -> nowy fragment); kazdy stary fragment musi wystapic DOKLADNIE raz.
Uzycie: zastosuj_zmiany.py <main_centrala-3.58.32.cpp> <wyjscie-3.58.33.cpp>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
assert 'static const char* FIRMWARE_VERSION = "v3.58.32";' in s, 'to nie jest plik 3.58.32'

def zamien(stary, nowy, ile=1):
    global s
    n = s.count(stary)
    if n != ile:
        sys.exit('BLAD: fragment wystepuje %d razy (oczekiwano %d):\n%s' % (n, ile, stary[:300]))
    s = s.replace(stary, nowy)

# ---------------------------------------------------------------- 1. naglowek + wersja
zamien('// FIRMWARE_VERSION v3.58.31 -> v3.58.32 (2026-12-01) — TELEGRAM: nastawy PRZYCISKAMI − / + (bez wpisywania /ustaw).\n',
'''// FIRMWARE_VERSION v3.58.32 -> v3.58.33 (2026-12-01) — WYKRES REGULATORA: zd_tkor / zd_tf / zd_pred / zd_ruch w rekordzie telemetrii 1 min.
//
// [v3.58.33 WYKRES-REGULATORA] — 2026-12-01
// Użytkownik chce na wykresie w aplikacji zobaczyć, „jak soft widzi temperaturę, a jak jest na piecu”:
// obok czujnika kotła linie skorygowanej/przefiltrowanej temperatury regulatora zdarzeniowego i jego
// przewidywania, plus znaczniki ruchów serw. Dotąd minutowy rekord historii (Firebase piec/telemetry/1m)
// zawierał tylko czujniki.
//   - do rekordu JSON dochodzą OPCJONALNE pola (jak t_zewn_2 w 3.58.14): "zd_tkor" (odczyt + poprawka
//     artefaktu), "zd_tf" (po filtrze EMA — to z tego regulator liczy trend), "zd_pred" (przewidywanie
//     za wyprzedzenieServo min) w °C z 1 miejscem, oraz "zd_ruch":1, gdy regulator ruszył serwami od
//     poprzedniej próbki. Pola pojawiają się tylko, gdy trybRegSerw=1 i regulator ma już estymatę;
//     starsze aplikacje/WWW ignorują nieznane pola.
//   - 80-bajtowa próbka TelemetrySample (ABI R143/R170, spool) jest NIETKNIĘTA: wartości trzymane
//     w bocznym ringu g_zdBoczny[64] indeksowanym sampleSeq (ostatnie 64 minuty bieżącej sesji),
//     zapisywanym w historiaZapiszProbke() tuż po zbudowaniu próbki i odczytywanym w
//     telemetryAppendPathForSample() po (sessionNonce, sampleSeq). Próbki odtwarzane ze spoola po
//     restarcie albo starsze niż 64 min nie mają tych pól (świadomie — bez zmiany formatu spoola).
//   - dostęp do ringu pod portMUX (zapis w zadaniu historii, odczyt w zadaniu wysyłki).
//   - status Firebase /piec/status (zbudujJsonStatusPelny) dostaje obiekt "zd" = regulatorZdarzeniowyJson()
//     (dotąd był tylko w LAN /api/status) — aplikacja dorysowuje z niego punkt „na żywo” i pokazuje
//     diagnostykę regulatora w arkuszu Serwa bez LAN-u.
// Bez zmian: regulator (poza ustawieniem flagi g_zdRuchOdProbki przy ruchu), serwa, Telegram, WWW,
// /api/history (CSV), format spoola, ustawParametrPieca().
//
// FIRMWARE_VERSION v3.58.31 -> v3.58.32 (2026-12-01) — TELEGRAM: nastawy PRZYCISKAMI − / + (bez wpisywania /ustaw).
''')
zamien('static const char* FIRMWARE_VERSION = "v3.58.32";', 'static const char* FIRMWARE_VERSION = "v3.58.33";')

# ---------------------------------------------------------------- 2. boczny ring + prototypy (przed historiaZapiszProbke)
zamien('''// Wpiete do schedulera (dodajZadanie), co HISTORIA_PROBKA_MS.
void historiaZapiszProbke() {
  if (!historiaBufor) return;
''', '''// [v3.58.33 WYKRES-REGULATORA] Boczny ring wartosci regulatora zdarzeniowego do rekordu telemetrii.
// Nie zmienia 80-bajtowej TelemetrySample (ABI spoola); indeksowany sampleSeq biezacej sesji.
struct ZdProbkaBoczna {
  uint32_t seq = 0;
  int16_t tkorX10 = 0;     // odczyt + poprawka artefaktu, x10 (INT16_MIN = brak)
  int16_t tfX10 = 0;       // po filtrze EMA, x10
  int16_t predX10 = 0;     // przewidywanie za wyprzedzenieServo min, x10
  uint8_t flagi = 0;       // bit0 = wartosci obecne, bit1 = ruch serw od poprzedniej probki
};
static constexpr uint8_t ZD_BOCZNY_N = 64;
static ZdProbkaBoczna g_zdBoczny[ZD_BOCZNY_N];
static portMUX_TYPE g_zdBocznyMux = portMUX_INITIALIZER_UNLOCKED;
static volatile bool g_zdRuchOdProbki = false;   // ustawiane w regulatorZdarzeniowyKrok() przy ruchu, zerowane przy probce
static void zdBocznyZapisz(uint32_t seq);        // definicja za RegulatorZdStan (nizej w pliku)
static bool zdBocznyOdczyt(uint64_t sessionNonce, uint32_t seq, ZdProbkaBoczna &out) {
  if (!g_telemetrySessionNonceReady || sessionNonce != g_telemetrySessionNonce) return false;
  portENTER_CRITICAL(&g_zdBocznyMux);
  out = g_zdBoczny[seq % ZD_BOCZNY_N];
  portEXIT_CRITICAL(&g_zdBocznyMux);
  return out.seq == seq && out.flagi != 0;
}

// Wpiete do schedulera (dodajZadanie), co HISTORIA_PROBKA_MS.
void historiaZapiszProbke() {
  if (!historiaBufor) return;
''')

# ---------------------------------------------------------------- 3. zapis do ringu po zbudowaniu probki
zamien('''  if (telemetryBuilt) {
    if (g_telemetryRing.push(g_telemetryLastSnapshot)) {
''', '''  if (telemetryBuilt) {
    zdBocznyZapisz(g_telemetryLastSnapshot.sampleSeq);   // [v3.58.33] wartosci regulatora do tej probki
    if (g_telemetryRing.push(g_telemetryLastSnapshot)) {
''')

# ---------------------------------------------------------------- 4. flaga ruchu w regulatorze
zamien('''    zd.ostRuchMs = teraz; zd.ruchy++; zd.ostKierunek = zam ? -1 : 1;
''', '''    zd.ostRuchMs = teraz; zd.ruchy++; zd.ostKierunek = zam ? -1 : 1;
    g_zdRuchOdProbki = true;   // [v3.58.33] znacznik "zd_ruch" w najblizszej probce telemetrii
''')

# ---------------------------------------------------------------- 5. definicja zdBocznyZapisz (za RegulatorZdStan)
zamien('''// Linia do Telegram /status.
String regulatorZdarzeniowyTelegram() {
''', '''// [v3.58.33 WYKRES-REGULATORA] Zapis wartosci regulatora do bocznego ringu dla probki `seq`.
// Wolane z historiaZapiszProbke() (co 60 s). Wartosci tylko przy trybRegSerw=1 i gotowej estymacie;
// flaga ruchu niezaleznie od trybu (przy 0 regulator nie rusza, wiec i tak jej nie bedzie).
static void zdBocznyZapisz(uint32_t seq) {
  ZdProbkaBoczna p;
  p.seq = seq;
  auto x10 = [](float t) -> int16_t { return (isfinite(t) && t > -200.0f && t < 200.0f) ? (int16_t)lroundf(t * 10.0f) : (int16_t)INT16_MIN; };
  if (trybRegSerw == 1 && !isnan(zd.Tf)) {
    p.flagi |= 1;
    p.tkorX10 = x10(zd.Tkor);
    p.tfX10 = x10(zd.Tf);
    p.predX10 = x10(zd.Tpred);
  }
  if (g_zdRuchOdProbki) { p.flagi |= 2; g_zdRuchOdProbki = false; }
  portENTER_CRITICAL(&g_zdBocznyMux);
  g_zdBoczny[seq % ZD_BOCZNY_N] = p;
  portEXIT_CRITICAL(&g_zdBocznyMux);
}

// Linia do Telegram /status.
String regulatorZdarzeniowyTelegram() {
''')

# ---------------------------------------------------------------- 6. emisja pol w rekordzie JSON (przed "age")
zamien('''      if (kod == 0) dodajTemp("dht_surowa", s.tempDiagReserved, -32767, 32767);
    }
  }
  telemetryJsonAppend(buf, cap, used, "\\"age\\":[");
''', '''      if (kod == 0) dodajTemp("dht_surowa", s.tempDiagReserved, -32767, 32767);
    }
  }
  // [v3.58.33 WYKRES-REGULATORA] opcjonalne pola regulatora zdarzeniowego (boczny ring, ta sama sesja)
  {
    ZdProbkaBoczna zp;
    if (zdBocznyOdczyt(s.sessionNonce, s.sampleSeq, zp)) {
      auto dodajX10 = [&](const char *key, int16_t value) {
        if (value == INT16_MIN) return;
        const int v = value;
        const unsigned mag = (unsigned)(v < 0 ? -v : v);
        telemetryJsonAppend(buf, cap, used, "\\"%s\\":%s%u.%u,", key, v < 0 ? "-" : "", mag / 10U, mag % 10U);
      };
      if (zp.flagi & 1) { dodajX10("zd_tkor", zp.tkorX10); dodajX10("zd_tf", zp.tfX10); dodajX10("zd_pred", zp.predX10); }
      if (zp.flagi & 2) telemetryJsonAppend(buf, cap, used, "\\"zd_ruch\\":1,");
    }
  }
  telemetryJsonAppend(buf, cap, used, "\\"age\\":[");
''')

# ---------------------------------------------------------------- 7. "zd" w statusie Firebase (/piec/status)
zamien(r'''  ja("\"minOdstepServo\":" + String(minOdstepServo) + ",");        // [v3.58.30]
''', r'''  ja("\"minOdstepServo\":" + String(minOdstepServo) + ",");        // [v3.58.30]
  ja("\"zd\":" + regulatorZdarzeniowyJson() + ",");                   // [v3.58.33] diagnostyka regulatora dla aplikacji (dotad tylko /api/status)
''')

open(dst, 'w', encoding='utf-8').write(s)
print('OK: zapisano', dst)
