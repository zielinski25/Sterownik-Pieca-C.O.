#!/usr/bin/env python3
# Zmiany v3.58.41 -> v3.58.42 (NASTAWY PI Z APLIKACJI: piKp / piTi zamiast stalych ZD_PI_KP / ZD_PI_KI)
"""Generator 3.58.41 -> 3.58.42. Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.41> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz (albo tyle, ile podano)."""
import sys, pathlib
src, dst = sys.argv[1], sys.argv[2]
s = pathlib.Path(src).read_text(encoding="utf-8")
if 'static const char* FIRMWARE_VERSION = "v3.58.41";' not in s: sys.exit('to nie jest 3.58.41')

def rep(old, new, count=1):
    global s
    c = s.count(old)
    assert c == count, f"oczekiwano {count} wystapien, jest {c}: {old[:70]!r}"
    s = s.replace(old, new)

HDR = """// FIRMWARE_VERSION v3.58.41 -> v3.58.42 (2026-12-03) — NASTAWY REGULATORA PI Z APLIKACJI: "piKp" (Kp x 1000) i "piTi" (czas calkowania, min) zamiast stalych w kodzie.
//
// [v3.58.42 NASTAWY-PI-Z-APLIKACJI] — 2026-12-03
// Dotad Kp i Ki regulatora PI (tryb 2) byly stalymi w kodzie (ZD_PI_KP 0,08, ZD_PI_KI 0,004 = Kp/20 min) i kazda proba
// zmiany wymagala nowego firmware'u. Przeglad grudnia (symulacje/WYNIKI-przeglad-grudzien.md) i test skokowy 03.12 pokazaly,
// ze calka jest prawdopodobnie kilka razy za szybka (oscylacja 60 min w nocy; piec odpowiada po ~15 min i dochodzi do poziomu
// ponad godzine) — ale pewna wartosc trzeba dobrac na piecu. Dlatego dwie nowe nastawy, jak wyprzedzenieServo/minOdstepServo:
//   - "piKp"  — wzmocnienie Kp x 1000 (byte, 5–250; 80 = 0,080 1/°C jak dotad), NVS "piKp".
//   - "piTi"  — czas calkowania Ti w minutach (byte, 5–240; 20 = jak dotad), NVS "piTi".  Ki = Kp / Ti  (0,080/20 = 0,004).
//   - regulatorPiKrok(): du = kp·(e − e_poprz) + (kp/Ti)·e z biezacych nastaw (odczyt co minute, zmiana dziala od nastepnego kroku,
//     bez resetu calki u). Anty-windup bez zmian.
//   - Nastawy uzywane TYLKO w trybie 2 (nastawaRegUzywana / regNastawaUzywana: schowane w trybach 0 i 1, w raportach „bez znaczenia”).
//   - Komenda "ustaw piKp N" / "ustaw piTi N" (Firebase /piec/cmd, WWW /api/ustawienia, Telegram przyciski ust_piKp_N / ust_piTi_N
//     krok 10 / 10), dziennik nastaw (log_ustawien, /piec/ustawienia_log), /api/status, /api/ustawienia-get, /piec/ustawienia,
//     walidacja po restarcie (smieci w NVS -> domyslne 80 / 20), WWW pulpit + strona Ustawienia (wiersze „Wzmocnienie Kp” i
//     „Czas calkowania Ti” tylko w trybie PI).
//   - Domyslne = dzisiejsze stale -> samo wgranie NIE zmienia regulacji. Aplikacja Android 0.31.130 pokazuje oba pola w arkuszu
//     Serwo (sekcja regulatora, tryb Ciagly PI); starsza aplikacja po prostu ich nie zna.
// Bez zmian: reszta regulatora (ZD_* 3.58.39–41, progi 10°, odstep 5 min, geometria), tryb 1, serwa, pompa, alarmy, telemetria 3.58.41, OTA.
//
"""
rep('// FIRMWARE_VERSION v3.58.40 -> v3.58.41 (2026-12-03) — TELEMETRIA NAUKI REGULATORA: "zd_v" (trend) co minute, "zd_d" + "zd_skok" w probce po nauce poprawki czujnika.\n//\n',
    HDR)
rep('static const char* FIRMWARE_VERSION = "v3.58.41";', 'static const char* FIRMWARE_VERSION = "v3.58.42";')

# ── WWW PWA: stan, zakresy, lista pol, domyslne, widocznosc wg trybu, wiersze ──
rep("    trybRegSerw: NaN, wyprzedzenieServo: NaN, minOdstepServo: NaN, // [v3.58.30] regulator zdarzeniowy\n",
    "    trybRegSerw: NaN, wyprzedzenieServo: NaN, minOdstepServo: NaN, // [v3.58.30] regulator zdarzeniowy\n"
    "    piKp: NaN, piTi: NaN, // [v3.58.42] nastawy PI (Kp x 1000, Ti min)\n")
rep("      trybRegSerw: [0, 2], wyprzedzenieServo: [0, 120], minOdstepServo: [1, 60], // [v3.58.30] [v3.58.34] 2 = PI\n",
    "      trybRegSerw: [0, 2], wyprzedzenieServo: [0, 120], minOdstepServo: [1, 60], // [v3.58.30] [v3.58.34] 2 = PI\n"
    "      piKp: [5, 250], piTi: [5, 240], // [v3.58.42]\n")
rep("      'trybRegSerw', 'wyprzedzenieServo', 'minOdstepServo', // [v3.58.30]\n",
    "      'trybRegSerw', 'wyprzedzenieServo', 'minOdstepServo', // [v3.58.30]\n"
    "      'piKp', 'piTi', // [v3.58.42]\n")
rep("      trybRegSerw: 0, wyprzedzenieServo: 30, minOdstepServo: 15,\n",
    "      trybRegSerw: 0, wyprzedzenieServo: 30, minOdstepServo: 15,\n"
    "      piKp: 80, piTi: 20, // [v3.58.42]\n")
# regNastawaUzywana wystepuje 2x (PWA + strona WWW) — ta sama tabela
rep("    if (pole === 'wyprzedzenieServo') return tryb >= 1;\n    if (pole === 'minOdstepServo') return tryb === 1;\n",
    "    if (pole === 'wyprzedzenieServo') return tryb >= 1;\n    if (pole === 'minOdstepServo') return tryb === 1;\n"
    "    if (pole === 'piKp' || pole === 'piTi') return tryb === 2;   // [v3.58.42] tylko PI\n")
rep("  if (pole === 'wyprzedzenieServo') return tryb >= 1;\n  if (pole === 'minOdstepServo') return tryb === 1;\n",
    "  if (pole === 'wyprzedzenieServo') return tryb >= 1;\n  if (pole === 'minOdstepServo') return tryb === 1;\n"
    "  if (pole === 'piKp' || pole === 'piTi') return tryb === 2;   // [v3.58.42] tylko PI\n")
rep("      b.appendChild(regRow('minOdstepServo', numInput('Minimalny odstęp ruchów', 'min — po ruchu serwa regulator czeka co najmniej tyle (zalecane 15)', 'minOdstepServo', 1, 60)));\n",
    "      b.appendChild(regRow('minOdstepServo', numInput('Minimalny odstęp ruchów', 'min — po ruchu serwa regulator czeka co najmniej tyle (zalecane 15)', 'minOdstepServo', 1, 60)));\n"
    "      b.appendChild(regRow('piKp', numInput('Wzmocnienie Kp (×1000)', 'ile powietrza na 1 °C błędu; 80 = 0,080 (dotychczas). Mniej = spokojniej, więcej = ostrzej', 'piKp', 5, 250)));   // [v3.58.42]\n"
    "      b.appendChild(regRow('piTi', numInput('Czas całkowania Ti', 'min — po ilu minutach całka „dokręci” tyle co Kp; 20 = dotychczas; piec odpowiada po ~15 min, więc 50–90 spokojniej', 'piTi', 5, 240)));   // [v3.58.42]\n")
rep("  ['histerServo','wyprzedzenieServo','minOdstepServo','skokKlapy','skokSyberka','odchylTemp','mnoznik'].forEach(function(k){\n",
    "  ['histerServo','wyprzedzenieServo','minOdstepServo','piKp','piTi','skokKlapy','skokSyberka','odchylTemp','mnoznik'].forEach(function(k){   // [v3.58.42] + piKp/piTi\n")
rep("""      + "<button class='ust-btn' onclick=\\"ustSet('minOdstepServo','dp-minOdstepServo')\\">Ustaw</button></div></div>",
    'Serwo'
""",
    """      + "<button class='ust-btn' onclick=\\"ustSet('minOdstepServo','dp-minOdstepServo')\\">Ustaw</button></div></div>"
    + "<div class='row'><div><div class='row-label'>Wzmocnienie Kp (×1000)</div><div class='row-desc'>80 = 0,080 (dotychczas); tylko tryb PI</div></div>"   // [v3.58.42]
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='5' max='250' id='dp-piKp'>"
      + "<button class='ust-btn' onclick=\\"ustSet('piKp','dp-piKp')\\">Ustaw</button></div></div>"
    + "<div class='row'><div><div class='row-label'>Czas całkowania Ti</div><div class='row-desc'>min — 20 = dotychczas; 50–90 spokojniej; tylko tryb PI</div></div>"   // [v3.58.42]
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='5' max='240' id='dp-piTi'>"
      + "<button class='ust-btn' onclick=\\"ustSet('piTi','dp-piTi')\\">Ustaw</button></div></div>",
    'Serwo'
""")
rep("    dpUstawWartosci(d, ['tempZadServo','histerServo','katMaxKlapy','katMinSyberka','skokKlapy','skokSyberka','odchylTemp','mnoznik','trybRegSerw','wyprzedzenieServo','minOdstepServo']);\n",
    "    dpUstawWartosci(d, ['tempZadServo','histerServo','katMaxKlapy','katMinSyberka','skokKlapy','skokSyberka','odchylTemp','mnoznik','trybRegSerw','wyprzedzenieServo','minOdstepServo','piKp','piTi']);   // [v3.58.42]\n")
rep("     'trybRegSerw','wyprzedzenieServo','minOdstepServo', // [v3.58.30]\n",
    "     'trybRegSerw','wyprzedzenieServo','minOdstepServo', // [v3.58.30]\n     'piKp','piTi', // [v3.58.42]\n")
# strona WWW Ustawienia (HTML w C-stringu)
rep("""      "<button class='ust-btn' onclick=\\"ustSet('minOdstepServo','u-minOdstepServo')\\">Ustaw</button></div></div>"
    "</div></div>"
""",
    """      "<button class='ust-btn' onclick=\\"ustSet('minOdstepServo','u-minOdstepServo')\\">Ustaw</button></div></div>"
    "<div class='row'><div><div class='row-label'>Wzmocnienie Kp (x1000)</div><div class='row-desc'>80 = 0,080 (dotychczas); tylko tryb PI</div></div>"   // [v3.58.42]
      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='5' max='250' id='u-piKp'>"
      "<button class='ust-btn' onclick=\\"ustSet('piKp','u-piKp')\\">Ustaw</button></div></div>"
    "<div class='row'><div><div class='row-label'>Czas calkowania Ti</div><div class='row-desc'>min — 20 = dotychczas; 50–90 spokojniej; tylko tryb PI</div></div>"   // [v3.58.42]
      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='5' max='240' id='u-piTi'>"
      "<button class='ust-btn' onclick=\\"ustSet('piTi','u-piTi')\\">Ustaw</button></div></div>"
    "</div></div>"
""")

# ── C++: zmienne, tabela uzycia wg trybu, stale zakresow ──
rep('byte minOdstepServo = 15;                             // min, 1-60, NVS "minOdstepServo"\n',
    'byte minOdstepServo = 15;                             // min, 1-60, NVS "minOdstepServo"\n'
    '// [v3.58.42 NASTAWY-PI-Z-APLIKACJI] Kp i Ti regulatora PI (tryb 2) jako nastawy; Ki = Kp / Ti. Domyslne = dawne stale.\n'
    'byte piKp = 80;                                       // Kp x 1000 (80 = 0,080 1/°C), 5-250, NVS "piKp"\n'
    'byte piTi = 20;                                       // czas calkowania, min, 5-240, NVS "piTi"\n')
rep('  if (!strcmp(pole, "minOdstepServo"))    return tryb == 1;          // PI ma wlasny odstep (ZD_PI_ODSTEP_MIN)\n',
    '  if (!strcmp(pole, "minOdstepServo"))    return tryb == 1;          // PI ma wlasny odstep (ZD_PI_ODSTEP_MIN)\n'
    '  if (!strcmp(pole, "piKp") || !strcmp(pole, "piTi")) return tryb == 2;   // [v3.58.42] tylko PI\n')
rep('  static const char* const POLA[] = { "histerServo", "wyprzedzenieServo", "minOdstepServo", "skokKlapy", "skokSyberka", "odchylTemp", "mnoznik" };\n',
    '  static const char* const POLA[] = { "histerServo", "wyprzedzenieServo", "minOdstepServo", "piKp", "piTi", "skokKlapy", "skokSyberka", "odchylTemp", "mnoznik" };   // [v3.58.42] + piKp/piTi\n')
rep('static const byte MIN_ODSTEP_SERVO_MIN = 1, MIN_ODSTEP_SERVO_MAX = 60, MIN_ODSTEP_SERVO_DOMYSLNY = 15;\n',
    'static const byte MIN_ODSTEP_SERVO_MIN = 1, MIN_ODSTEP_SERVO_MAX = 60, MIN_ODSTEP_SERVO_DOMYSLNY = 15;\n'
    'static const byte PI_KP_MIN = 5, PI_KP_MAX = 250, PI_KP_DOMYSLNY = 80;     // [v3.58.42] x 1000\n'
    'static const byte PI_TI_MIN = 5, PI_TI_MAX = 240, PI_TI_DOMYSLNY = 20;     // [v3.58.42] min\n')

# ── komenda ustaw ──
rep('''  } else if (pole == "minOdstepServo") {   // [v3.58.30]
    if (w < MIN_ODSTEP_SERVO_MIN || w > MIN_ODSTEP_SERVO_MAX) { err = "minOdstepServo poza zakresem 1-60"; return false; }
    minOdstepServo = w; config.putUChar("minOdstepServo", minOdstepServo);
''',
'''  } else if (pole == "minOdstepServo") {   // [v3.58.30]
    if (w < MIN_ODSTEP_SERVO_MIN || w > MIN_ODSTEP_SERVO_MAX) { err = "minOdstepServo poza zakresem 1-60"; return false; }
    minOdstepServo = w; config.putUChar("minOdstepServo", minOdstepServo);
  } else if (pole == "piKp") {   // [v3.58.42]
    if (w < PI_KP_MIN || w > PI_KP_MAX) { err = "piKp poza zakresem 5-250"; return false; }
    piKp = w; config.putUChar("piKp", piKp);
  } else if (pole == "piTi") {   // [v3.58.42]
    if (w < PI_TI_MIN || w > PI_TI_MAX) { err = "piTi poza zakresem 5-240"; return false; }
    piTi = w; config.putUChar("piTi", piTi);
''')

# ── dziennik nastaw, /api/status, /api/ustawienia-get?, Firebase /piec/ustawienia ──
rep('  linia += " minOdstepServo=" + String(minOdstepServo);       // [v3.58.30]\n',
    '  linia += " minOdstepServo=" + String(minOdstepServo);       // [v3.58.30]\n'
    '  linia += " piKp=" + String(piKp) + " piTi=" + String(piTi); // [v3.58.42]\n')
rep('    json += ",\\"minOdstepServo\\":" + String(minOdstepServo);       // [v3.58.30]\n',
    '    json += ",\\"minOdstepServo\\":" + String(minOdstepServo);       // [v3.58.30]\n'
    '    json += ",\\"piKp\\":" + String(piKp) + ",\\"piTi\\":" + String(piTi);   // [v3.58.42]\n')
rep('  ja("\\"minOdstepServo\\":" + String(minOdstepServo) + ",");        // [v3.58.30]\n',
    '  ja("\\"minOdstepServo\\":" + String(minOdstepServo) + ",");        // [v3.58.30]\n'
    '  ja("\\"piKp\\":" + String(piKp) + ",\\"piTi\\":" + String(piTi) + ",");   // [v3.58.42]\n')

# ── Telegram: raport i przyciski ──
rep('''    if (nastawaRegUzywana("minOdstepServo", tr))    { s += F(" | minOdstepServo: <b>");  s += String(minOdstepServo);    s += F(" min</b>"); }
    s += F("\\n");
  }
''',
'''    if (nastawaRegUzywana("minOdstepServo", tr))    { s += F(" | minOdstepServo: <b>");  s += String(minOdstepServo);    s += F(" min</b>"); }
    s += F("\\n");
  }
  if (nastawaRegUzywana("piKp", tr)) { s += F("🎛 piKp: <b>"); s += String(piKp); s += F("</b> (x1000) | piTi: <b>"); s += String(piTi); s += F(" min</b>\\n"); }   // [v3.58.42]
''')
rep('    if (nastawaRegUzywana("minOdstepServo", trybRegSerw))    tgWierszPM(kb, "⏱ odstęp ruchów",    "minOdstepServo",    minOdstepServo,           5, 1, 60,  " min", "nast_reg");\n',
    '    if (nastawaRegUzywana("minOdstepServo", trybRegSerw))    tgWierszPM(kb, "⏱ odstęp ruchów",    "minOdstepServo",    minOdstepServo,           5, 1, 60,  " min", "nast_reg");\n'
    '    if (nastawaRegUzywana("piKp", trybRegSerw))              tgWierszPM(kb, "🎛 Kp ×1000",         "piKp",              piKp,                     10, 5, 250, "",     "nast_reg");   // [v3.58.42]\n'
    '    if (nastawaRegUzywana("piTi", trybRegSerw))              tgWierszPM(kb, "∫ Ti",                "piTi",              piTi,                     10, 5, 240, " min", "nast_reg");   // [v3.58.42]\n')

# ── NVS: odczyt + straznik ──
rep('  minOdstepServo           = config.getUChar("minOdstepServo", MIN_ODSTEP_SERVO_DOMYSLNY);   // [v3.58.30]\n',
    '  minOdstepServo           = config.getUChar("minOdstepServo", MIN_ODSTEP_SERVO_DOMYSLNY);   // [v3.58.30]\n'
    '  piKp                     = config.getUChar("piKp", PI_KP_DOMYSLNY);                        // [v3.58.42]\n'
    '  piTi                     = config.getUChar("piTi", PI_TI_DOMYSLNY);                        // [v3.58.42]\n')
rep('  if (minOdstepServo < MIN_ODSTEP_SERVO_MIN || minOdstepServo > MIN_ODSTEP_SERVO_MAX) minOdstepServo = MIN_ODSTEP_SERVO_DOMYSLNY; // [v3.58.30]\n',
    '  if (minOdstepServo < MIN_ODSTEP_SERVO_MIN || minOdstepServo > MIN_ODSTEP_SERVO_MAX) minOdstepServo = MIN_ODSTEP_SERVO_DOMYSLNY; // [v3.58.30]\n'
    '  if (piKp < PI_KP_MIN || piKp > PI_KP_MAX) piKp = PI_KP_DOMYSLNY;                                                            // [v3.58.42]\n'
    '  if (piTi < PI_TI_MIN || piTi > PI_TI_MAX) piTi = PI_TI_DOMYSLNY;                                                            // [v3.58.42]\n')

# ── regulator PI: stale -> nastawy ──
rep('''// [v3.58.34 REGULATOR-PI] Stale PI (z eksploracji 6: kp 0,08 / ki 0,004 / W 10, progi 5°/8°, odstep 5 min).
static const float ZD_PI_KP = 0.08f;          // 1/°C  (na zmiane bledu)
static const float ZD_PI_KI = 0.004f;         // 1/(°C·min)
''',
'''// [v3.58.34 REGULATOR-PI] Stale PI (z eksploracji 6: kp 0,08 / ki 0,004 / W 10, progi 5°/8°, odstep 5 min).
// [v3.58.42] Kp i Ki NIE sa juz stalymi: nastawy piKp (x1000) / piTi (min), Ki = Kp / Ti — patrz zdPiKp() / zdPiKi().
static inline float zdPiKp() { return (float)piKp / 1000.0f; }                 // 1/°C  (na zmiane bledu)
static inline float zdPiKi() { return zdPiKp() / (float)(piTi < 1 ? 1 : piTi); } // 1/(°C·min)
''')
rep('''  float du = ZD_PI_KP * (e - zd.ePoprz) + ZD_PI_KI * e;
  // anty-windup: na granicy nie calkuj dalej w te sama strone
  if ((zd.u >= hi - 1e-4f && e > 0.0f) || (zd.u <= lo + 1e-4f && e < 0.0f)) du = ZD_PI_KP * (e - zd.ePoprz);
''',
'''  const float kp = zdPiKp(), ki = zdPiKi();   // [v3.58.42] z nastaw piKp / piTi
  float du = kp * (e - zd.ePoprz) + ki * e;
  // anty-windup: na granicy nie calkuj dalej w te sama strone
  if ((zd.u >= hi - 1e-4f && e > 0.0f) || (zd.u <= lo + 1e-4f && e < 0.0f)) du = kp * (e - zd.ePoprz);
''')

pathlib.Path(dst).write_text(s, encoding="utf-8")
print("zapisano", dst, len(s), "B")
