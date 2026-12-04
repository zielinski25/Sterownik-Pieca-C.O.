#!/usr/bin/env python3
# Zmiany v3.58.40 -> v3.58.41 (TELEMETRIA NAUKI REGULATORA: zd_v co minute, zd_d + zd_skok w probce po nauce poprawki)
"""Generator 3.58.40 -> 3.58.41. Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.40> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz."""
import sys, pathlib
src, dst = sys.argv[1], sys.argv[2]
s = pathlib.Path(src).read_text(encoding="utf-8")
if 'static const char* FIRMWARE_VERSION = "v3.58.40";' not in s: sys.exit('to nie jest 3.58.40')

def rep(old, new, count=1):
    global s
    c = s.count(old)
    assert c == count, f"oczekiwano {count} wystapien, jest {c}: {old[:70]!r}"
    s = s.replace(old, new)

HDR = """// FIRMWARE_VERSION v3.58.40 -> v3.58.41 (2026-12-03) — TELEMETRIA NAUKI REGULATORA: "zd_v" (trend) co minute, "zd_d" + "zd_skok" w probce po nauce poprawki czujnika.
//
// [v3.58.41 TELEMETRIA-NAUKI-REGULATORA] — 2026-12-03
// Stan regulatora, ktorego NIE bylo w archiwum (historia Firebase): nauczona poprawka artefaktu czujnika D i trend v. Byly tylko
// „na zywo” (/api/status "zd", Telegram /status) i w DLOG (ring RAM, ginie po restarcie). Do analizy nocy D trzeba bylo odtwarzac
// z zd_tkor - odczyt i czasu od pompy (zgrubnie: 0,1 °C / 1 min). Teraz do rekordu telemetrii 1 min (opcjonalne pola, jak zd_u):
//   - "zd_v":<K/h, 1 miejsce, ze znakiem> — w kazdej probce z zd_tkor/zd_tf/zd_pred (ten sam bit 0 bocznego ringu), tuz za zd_pred.
//   - "zd_d":<D, 2 miejsca> i "zd_skok":<surowy skok odczytu przy tym impulsie, 1 miejsce> — TYLKO w pierwszej probce po zdarzeniu
//     nauki (nowy bit 3 ringu; jak zd_ruch), za zd_u, przed "age". ~70 wpisow/dobe (jeden na impuls pompy po >= 10 min postoju).
//   - ZdProbkaBoczna 12 -> 20 B po wyrownaniu (ring 64: 768 -> 1280 B RAM). TelemetrySample (80 B, ABI spoola) NIETKNIETA.
//   - regulatorZdarzeniowy(): po nauce D ustawia g_zdNaukaD / g_zdNaukaSkok / g_zdNaukaOdProbki; zdBocznyZapisz() zbiera do ringu
//     i zeruje flage (jak g_zdRuchOdProbki). Logika regulatora, stale, serwa — bez zmian.
//   - Odbiorcy (Android 0.31.1xx, panel, symulacje/dane.py) ignoruja nieznane pola — bez zmian po ich stronie.
// Bez zmian: regulator (PI i tryb 1), stale 3.58.40 (ZD_D_START 1,0, ZD_UCZ 0,25), serwa, pompa, alarmy, WWW, Firebase (poza
// nowymi polami rekordu), dziennik nastaw, Telegram, OTA.
//
"""
assert s.startswith('// FIRMWARE_VERSION v3.58.39 -> v3.58.40')
s = HDR + s
rep('static const char* FIRMWARE_VERSION = "v3.58.40";', 'static const char* FIRMWARE_VERSION = "v3.58.41";')

# 1. boczny ring: nowe pola + flagi
rep('''  uint8_t flagi = 0;       // bit0 = wartosci obecne, bit1 = ruch serw od poprzedniej probki, bit2 = uProc obecne [v3.58.37]
  uint8_t uProc = 255;     // [v3.58.37] powietrze regulatora PI 0..100 % (255 = brak; tylko trybRegSerw 2)
};''',
    '''  uint8_t flagi = 0;       // bit0 = wartosci obecne, bit1 = ruch serw od poprzedniej probki, bit2 = uProc obecne [v3.58.37], bit3 = nauka poprawki od poprzedniej probki (dX100/skokX10) [v3.58.41]
  uint8_t uProc = 255;     // [v3.58.37] powietrze regulatora PI 0..100 % (255 = brak; tylko trybRegSerw 2)
  int16_t vX10 = INT16_MIN;    // [v3.58.41] trend [K/h] x10 (INT16_MIN = brak); razem z bit0
  int16_t dX100 = INT16_MIN;   // [v3.58.41] nauczona poprawka artefaktu D x100 — tylko z bit3
  int16_t skokX10 = INT16_MIN; // [v3.58.41] surowy skok odczytu przy tym impulsie pompy x10 — tylko z bit3
};''')
rep('''static volatile bool g_zdRuchOdProbki = false;   // ustawiane w regulatorZdarzeniowyKrok() przy ruchu, zerowane przy probce
''',
    '''static volatile bool g_zdRuchOdProbki = false;   // ustawiane w regulatorZdarzeniowyKrok() przy ruchu, zerowane przy probce
static volatile bool g_zdNaukaOdProbki = false;  // [v3.58.41] nauka poprawki D od poprzedniej probki (wartosci ponizej), zerowane przy probce
static volatile float g_zdNaukaD = 0.0f;         // [v3.58.41] D po tej nauce
static volatile float g_zdNaukaSkok = 0.0f;      // [v3.58.41] surowy skok odczytu (Tsur - ostPrzedPompa) przy tej nauce
''')

# 2. regulator: po nauce D -> znacznik do telemetrii
rep('''        zd.D = (1.0f - ZD_UCZ) * zd.D + ZD_UCZ * Dnowe;
        DLOGF(DC_SERVO, DL_INFO, "akcja=reg_zd zdarzenie=nauka_poprawki skok=%.2f tau=%.0f D=%.2f", (double)(Tsur - zd.ostPrzedPompa), (double)zd.tauMin, (double)zd.D);
''',
    '''        zd.D = (1.0f - ZD_UCZ) * zd.D + ZD_UCZ * Dnowe;
        DLOGF(DC_SERVO, DL_INFO, "akcja=reg_zd zdarzenie=nauka_poprawki skok=%.2f tau=%.0f D=%.2f", (double)(Tsur - zd.ostPrzedPompa), (double)zd.tauMin, (double)zd.D);
        g_zdNaukaD = zd.D; g_zdNaukaSkok = Tsur - zd.ostPrzedPompa; g_zdNaukaOdProbki = true;   // [v3.58.41] zd_d / zd_skok w najblizszej probce telemetrii
''')

# 3. zdBocznyZapisz: v co minute, D+skok po nauce
rep('''    p.predX10 = x10(zd.Tpred);
  }
  if (g_zdRuchOdProbki) { p.flagi |= 2; g_zdRuchOdProbki = false; }
''',
    '''    p.predX10 = x10(zd.Tpred);
    p.vX10 = x10(zd.v);          // [v3.58.41] trend K/h do wykresu/analizy
  }
  if (g_zdRuchOdProbki) { p.flagi |= 2; g_zdRuchOdProbki = false; }
  if (g_zdNaukaOdProbki) {       // [v3.58.41] nauka poprawki czujnika od poprzedniej probki: D (x100) i surowy skok (x10)
    const float dd = g_zdNaukaD, sk = g_zdNaukaSkok;
    p.flagi |= 8;
    p.dX100 = (isfinite(dd) && dd >= 0.0f && dd <= 300.0f) ? (int16_t)lroundf(dd * 100.0f) : (int16_t)INT16_MIN;
    p.skokX10 = x10(sk);
    g_zdNaukaOdProbki = false;
  }
''')

# 4. rekord JSON
rep('''      if (zp.flagi & 1) { dodajX10("zd_tkor", zp.tkorX10); dodajX10("zd_tf", zp.tfX10); dodajX10("zd_pred", zp.predX10); }
      if (zp.flagi & 2) telemetryJsonAppend(buf, cap, used, "\\"zd_ruch\\":1,");
      if ((zp.flagi & 4) && zp.uProc <= 100) telemetryJsonAppend(buf, cap, used, "\\"zd_u\\":%u,", (unsigned)zp.uProc);   // [v3.58.37] powietrze PI 0..100 %
''',
    '''      if (zp.flagi & 1) { dodajX10("zd_tkor", zp.tkorX10); dodajX10("zd_tf", zp.tfX10); dodajX10("zd_pred", zp.predX10); dodajX10("zd_v", zp.vX10); }   // [v3.58.41] + zd_v (K/h)
      if (zp.flagi & 2) telemetryJsonAppend(buf, cap, used, "\\"zd_ruch\\":1,");
      if ((zp.flagi & 4) && zp.uProc <= 100) telemetryJsonAppend(buf, cap, used, "\\"zd_u\\":%u,", (unsigned)zp.uProc);   // [v3.58.37] powietrze PI 0..100 %
      if (zp.flagi & 8) {   // [v3.58.41] nauka poprawki czujnika od poprzedniej probki: D (2 miejsca, >= 0) i surowy skok odczytu
        if (zp.dX100 != INT16_MIN && zp.dX100 >= 0) telemetryJsonAppend(buf, cap, used, "\\"zd_d\\":%u.%02u,", (unsigned)zp.dX100 / 100U, (unsigned)zp.dX100 % 100U);
        dodajX10("zd_skok", zp.skokX10);
      }
''')

pathlib.Path(dst).write_text(s, encoding="utf-8")
print("OK: 3.58.40 -> 3.58.41, 7 zamian + naglowek, %d B" % len(s.encode('utf-8')))
