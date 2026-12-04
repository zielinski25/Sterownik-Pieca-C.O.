#!/usr/bin/env python3
# Zmiany v3.58.36 -> v3.58.37 (POWIETRZE PI NA WYKRESIE: pole "zd_u" w rekordzie telemetrii 1 min)
"""Generator 3.58.36 -> 3.58.37. Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.36> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz."""
import sys, pathlib
src, dst = sys.argv[1], sys.argv[2]
s = pathlib.Path(src).read_text(encoding="utf-8")
if 'static const char* FIRMWARE_VERSION = "v3.58.36";' not in s: sys.exit('to nie jest 3.58.36')

def rep(old, new, count=1):
    global s
    c = s.count(old)
    assert c == count, f"oczekiwano {count} wystapien, jest {c}: {old[:70]!r}"
    s = s.replace(old, new)

# ── 1. naglowek + wersja ───────────────────────────────────────────────
HDR = """// FIRMWARE_VERSION v3.58.36 -> v3.58.37 (2026-12-02) — POWIETRZE REGULATORA PI NA WYKRESIE: pole "zd_u" w rekordzie telemetrii 1 min.
//
// [v3.58.37 POWIETRZE-PI-WYKRES] — 2026-12-02
// Powod: w trybie PI (trybRegSerw 2) wykres w aplikacji pokazuje tylko ZE regulator ruszyl serwami (zd_ruch), a nie ILE
// powietrza zadal. Wartosc u (0..1) jest tylko w statusie na zywo ("zd":{"u":..}), wiec po fakcie nie widac, kiedy PI dal
// 100 % i piec mimo to nie grzal (koniec paliwa) ani jak schodzil do zera po przestrzale.
//   - ZdProbkaBoczna (boczny ring 64 probek z 3.58.33): nowe pole uProc (0..100, 255 = brak) + bit2 flag "u obecne".
//     Rozmiar 12 B (bylo 11 B z wyrownaniem do 12) — RAM bez zmian.
//   - zdBocznyZapisz(): przy trybRegSerw == 2 i zd.u >= 0 zapisuje lroundf(u*100). Tryb 0/1: bit nieustawiony.
//   - telemetryAppendPathForSample(): opcjonalne pole "zd_u":<0..100> tuz za "zd_ruch", przed "age" (jak zd_tkor/zd_tf/zd_pred
//     — starsze rekordy i tryby 0/1 go nie maja; aplikacja traktuje brak jako null).
//   - TelemetrySample (80 B, ABI spoola), serializator, regulatory 0/1/2, servo(), WWW, Telegram, Firebase status,
//     dziennik nastaw — bajt w bajt jak 3.58.36.
// Para: Android 0.31.128 (seria „Powietrze PI” na osi %, obok serw).
//
"""
assert s.startswith('// FIRMWARE_VERSION v3.58.35 -> v3.58.36')
s = HDR + s
rep('static const char* FIRMWARE_VERSION = "v3.58.36";', 'static const char* FIRMWARE_VERSION = "v3.58.37";')

# ── 2. ring: pole uProc + bit2 ─────────────────────────────────────────
rep('''  int16_t predX10 = 0;     // przewidywanie za wyprzedzenieServo min, x10
  uint8_t flagi = 0;       // bit0 = wartosci obecne, bit1 = ruch serw od poprzedniej probki
};''', '''  int16_t predX10 = 0;     // przewidywanie za wyprzedzenieServo min, x10
  uint8_t flagi = 0;       // bit0 = wartosci obecne, bit1 = ruch serw od poprzedniej probki, bit2 = uProc obecne [v3.58.37]
  uint8_t uProc = 255;     // [v3.58.37] powietrze regulatora PI 0..100 % (255 = brak; tylko trybRegSerw 2)
};''')

# ── 3. zapis u do ringu ────────────────────────────────────────────────
rep('''  if (g_zdRuchOdProbki) { p.flagi |= 2; g_zdRuchOdProbki = false; }
  portENTER_CRITICAL(&g_zdBocznyMux);
  g_zdBoczny[seq % ZD_BOCZNY_N] = p;''', '''  if (g_zdRuchOdProbki) { p.flagi |= 2; g_zdRuchOdProbki = false; }
  if (trybRegSerw == 2 && zd.u >= 0.0f && isfinite(zd.u)) {   // [v3.58.37] powietrze PI do wykresu (tylko tryb 2, po inicjalizacji u)
    p.flagi |= 4;
    p.uProc = (uint8_t)lroundf(constrain(zd.u, 0.0f, 1.0f) * 100.0f);
  }
  portENTER_CRITICAL(&g_zdBocznyMux);
  g_zdBoczny[seq % ZD_BOCZNY_N] = p;''')

# ── 4. pole w rekordzie telemetrii ─────────────────────────────────────
rep('''      if (zp.flagi & 2) telemetryJsonAppend(buf, cap, used, "\\"zd_ruch\\":1,");
    }''', '''      if (zp.flagi & 2) telemetryJsonAppend(buf, cap, used, "\\"zd_ruch\\":1,");
      if ((zp.flagi & 4) && zp.uProc <= 100) telemetryJsonAppend(buf, cap, used, "\\"zd_u\\":%u,", (unsigned)zp.uProc);   // [v3.58.37] powietrze PI 0..100 %
    }''')

pathlib.Path(dst).write_text(s, encoding="utf-8")
print("OK: 3.58.36 -> 3.58.37, %d zamian + naglowek, %d B" % (4, len(s.encode('utf-8'))))
