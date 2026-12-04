#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator 3.58.33 -> 3.58.34 (REGULATOR PI: trybRegSerw = 2).
Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.33> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz - inaczej skrypt przerywa (ochrona przed cicha zmiana innego miejsca)."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
if 'static const char* FIRMWARE_VERSION = "v3.58.33";' not in s: sys.exit('to nie jest 3.58.33')

def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit('oczekiwano %d wystapien, jest %d:\n%s' % (n, c, old[:160]))
    s = s.replace(old, new)

# --- naglowek + wersja
rep('// FIRMWARE_VERSION v3.58.32 -> v3.58.33 (2026-12-01) — WYKRES REGULATORA: zd_tkor / zd_tf / zd_pred / zd_ruch w rekordzie telemetrii 1 min.\n',
'''// FIRMWARE_VERSION v3.58.33 -> v3.58.34 (2026-12-02) — REGULATOR PI NA POWIETRZU (trybRegSerw = 2).
//
// [v3.58.34 REGULATOR-PI] — 2026-12-02
// Noc 01/02.12 (pierwsza z katMaxKlapy 72, gdy klapa realnie steruje piecem) pokazała granicę regulatora
// krokowego 3.58.30: ruch „pod prąd” o 02:35 (domknięcie 49→3° przy czujniku spadającym 0,5 °C/min, bo
// trend z 31 min Tf „pamięta” szczyt jeszcze kwadrans), przestrzał 60,5 °C po dołożeniu, 73 % czasu
// w paśmie ±2 °C. Symulacje na kopii regulatora zweryfikowanej na tym zapisie (narzedzia/symulator-serw/
// eksploracja5.py, eksploracja6.py): nastawy dają ≤ 10 %, regulator PI w dziedzinie POWIETRZA — 97 %
// w ±2 °C, RMS 0,95 zamiast 1,74, maks. 57,4 zamiast 58,6, ~24 ruchy serw / 8 h (dziś 15).
//   - trybRegSerw = 2 (NVS, /ustaw, WWW, Telegram, aplikacja): ten sam tor pomiarowy co tryb 1
//     (korekta artefaktu D, EMA, trend 30 min, przewidywanie za wyprzedzenieServo), ale zamiast
//     „jeden krok w górę/dół” regulator prowadzi CIĄGŁĄ wielkość u = powietrze 0..1:
//       u += KP·(e − e_poprz) + KI·e,  e = zadana − przewidywanie  (KP 0,08 /°C, KI 0,004 /°C/min)
//     i przelicza u na kąty odwrotną geometrią (klapa 16×7 cm, kąt klapy = serwo·100/180: A = 161·sin α/112; syberek pół-motylek:
//     D = 1 − ½cos s; u = (0,3 + 0,7·A)·D³): u ≥ 0,3 → klapa 0..katMaxKlapy przy syberku 90;
//     u < 0,3 → klapa 0, syberek 90..katMinSyberka. Anty-windup: całka nie rośnie, gdy u na granicy.
//   - serwo rusza, gdy cel różni się o ≥ 5° (klapa) / ≥ 8° (syberek) albo dotyka granicy zakresu,
//     nie częściej niż co ZD_PI_ODSTEP_MIN = 5 min (minOdstepServo dotyczy trybu 1), zawsze JEDNO
//     serwo na minutę (interlock jak w servoKrokAuto: domykanie klapa→syberek, otwieranie syberek→klapa).
//   - histerServo / skokKlapy / skokSyberka / odchylTemp / mnoznik nie mają w trybie 2 znaczenia.
//     Przełączenie 2→1 lub 1→2 jest natychmiastowe i bezpieczne (u startuje z bieżących pozycji serw).
//   - status "zd" dostaje "u" (powietrze w %), Telegram /status pokazuje „PI, powietrze NN %”,
//     przycisk w /nastawy cyklicznie 0 → 1 → 2 → 0, w „Tryb Serwa” osobny przycisk „PI”.
//   - tryb 1 i servoKrokAuto() bajt w bajt jak 3.58.33 (test PC). servo() (tryb 0) nie rusza serwami
//     także przy trybie 2; zd_* w rekordzie telemetrii i w statusie — także w trybie 2.
// Bez zmian: pompa, mieszadło, DHT22, LCD, Rozpalanie, alarmy, spool, TelemetrySample.
//
// FIRMWARE_VERSION v3.58.32 -> v3.58.33 (2026-12-01) — WYKRES REGULATORA: zd_tkor / zd_tf / zd_pred / zd_ruch w rekordzie telemetrii 1 min.
''')
rep('static const char* FIRMWARE_VERSION = "v3.58.33";', 'static const char* FIRMWARE_VERSION = "v3.58.34";')

# --- parametr: 0/1/2
rep('''// trybRegSerw 0 = servo() przy zmianie fazy pompy (jak dotad), 1 = regulator
// zdarzeniowy co 1 min (regulatorZdarzeniowy()). Domyslne 0 = zero zmian.
byte trybRegSerw = 0;                                 // 0/1, NVS "trybRegSerw"''',
'''// trybRegSerw 0 = servo() przy zmianie fazy pompy (jak dotad), 1 = regulator
// zdarzeniowy co 1 min (regulatorZdarzeniowy()), 2 = [v3.58.34] regulator PI
// na powietrzu (ten sam tor pomiarowy, ciagle u -> katy). Domyslne 0 = zero zmian.
byte trybRegSerw = 0;                                 // 0/1/2, NVS "trybRegSerw"''')
rep('''    if (w != 0 && w != 1) { err = "trybRegSerw musi byc 0 lub 1"; return false; }''',
    '''    if (w != 0 && w != 1 && w != 2) { err = "trybRegSerw musi byc 0, 1 lub 2"; return false; }   // [v3.58.34] 2 = PI''')

# --- WWW
rep("      trybRegSerw: [0, 1], wyprzedzenieServo: [0, 120], minOdstepServo: [1, 60], // [v3.58.30]",
    "      trybRegSerw: [0, 2], wyprzedzenieServo: [0, 120], minOdstepServo: [1, 60], // [v3.58.30] [v3.58.34] 2 = PI")
rep("      b.appendChild(numInput('Regulator', '0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minutę trend + przewidywanie, korekta czujnika na pionie', 'trybRegSerw', 0, 1));",
    "      b.appendChild(numInput('Regulator', '0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minutę trend + przewidywanie, korekta czujnika na pionie, 2 = PI na powietrzu (3.58.34): ciągłe sterowanie, kroki/histereza/mnożnik bez znaczenia', 'trybRegSerw', 0, 2));")
rep('''    + "<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = jak dawniej (przy pompie), 1 = zdarzeniowy co 1 min</div></div>"
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='1' id='dp-trybRegSerw'>"''',
'''    + "<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = jak dawniej (przy pompie), 1 = zdarzeniowy co 1 min, 2 = PI na powietrzu (3.58.34)</div></div>"
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='2' id='dp-trybRegSerw'>"''')
rep('''    "<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minute trend + przewidywanie, korekta czujnika</div></div>"
      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='1' id='u-trybRegSerw'>"''',
'''    "<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minute trend + przewidywanie, korekta czujnika, 2 = PI na powietrzu (3.58.34)</div></div>"
      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='2' id='u-trybRegSerw'>"''')

# --- Telegram
rep('''  s += F("🧭 trybRegSerw: <b>"); s += String(trybRegSerw); s += (trybRegSerw == 1) ? F("</b> (zdarzeniowy)") : F("</b> (jak dawniej)");''',
    '''  s += F("🧭 trybRegSerw: <b>"); s += String(trybRegSerw); s += (trybRegSerw == 2) ? F("</b> (PI na powietrzu)") : (trybRegSerw == 1) ? F("</b> (zdarzeniowy)") : F("</b> (jak dawniej)");   // [v3.58.34]''')
rep('''  if (trybRegSerw == 1) kb += F("[{\\"text\\":\\"🧭 Regulator: ZDARZENIOWY ✅ (wyłącz → jak dawniej)\\",\\"callback_data\\":\\"reg_zd_wyl\\"}],");
  else                  kb += F("[{\\"text\\":\\"🧭 Regulator: jak dawniej (włącz ZDARZENIOWY)\\",\\"callback_data\\":\\"reg_zd_wl\\"}],");''',
'''  if (trybRegSerw == 1)      kb += F("[{\\"text\\":\\"🧭 Regulator: ZDARZENIOWY ✅ (wyłącz → jak dawniej)\\",\\"callback_data\\":\\"reg_zd_wyl\\"}],");
  else if (trybRegSerw == 2) kb += F("[{\\"text\\":\\"🧭 Regulator: PI NA POWIETRZU ✅ (→ zdarzeniowy)\\",\\"callback_data\\":\\"reg_zd_wl\\"}],");   // [v3.58.34]
  else                       kb += F("[{\\"text\\":\\"🧭 Regulator: jak dawniej (włącz ZDARZENIOWY)\\",\\"callback_data\\":\\"reg_zd_wl\\"}],");
  if (trybRegSerw != 2)      kb += F("[{\\"text\\":\\"🧪 Regulator PI na powietrzu (3.58.34)\\",\\"callback_data\\":\\"ust_trybRegSerw_2\\"}],");   // [v3.58.34]''')
rep('''    if (trybRegSerw == 1) kb += F("[{\\"text\\":\\"🧭 Regulator: ZDARZENIOWY ✅ (wyłącz → jak dawniej)\\",\\"callback_data\\":\\"ust_trybRegSerw_0\\"}],");
    else                  kb += F("[{\\"text\\":\\"🧭 Regulator: jak dawniej (włącz ZDARZENIOWY)\\",\\"callback_data\\":\\"ust_trybRegSerw_1\\"}],");''',
'''    // [v3.58.34] przycisk cykliczny 0 → 1 → 2 → 0
    if (trybRegSerw == 1)      kb += F("[{\\"text\\":\\"🧭 Regulator: ZDARZENIOWY ✅ (→ PI na powietrzu)\\",\\"callback_data\\":\\"ust_trybRegSerw_2\\"}],");
    else if (trybRegSerw == 2) kb += F("[{\\"text\\":\\"🧭 Regulator: PI NA POWIETRZU ✅ (→ jak dawniej)\\",\\"callback_data\\":\\"ust_trybRegSerw_0\\"}],");
    else                       kb += F("[{\\"text\\":\\"🧭 Regulator: jak dawniej (→ ZDARZENIOWY)\\",\\"callback_data\\":\\"ust_trybRegSerw_1\\"}],");''')
rep('''  if (trybRegSerw != 1) { s += F("🧭 <b>Regulator:</b> przy zmianie fazy pompy (jak dawniej)\\n"); return s; }
  s += F("🧭 <b>Regulator:</b> zdarzeniowy — ");''',
'''  if (trybRegSerw == 0) { s += F("🧭 <b>Regulator:</b> przy zmianie fazy pompy (jak dawniej)\\n"); return s; }
  if (trybRegSerw == 2) { s += F("🧭 <b>Regulator:</b> PI na powietrzu "); s += String((int)lroundf(zd.u * 100.0f)); s += F(" % — "); }   // [v3.58.34]
  else s += F("🧭 <b>Regulator:</b> zdarzeniowy — ");''')

# --- servo(): tryb 2 tez blokuje stary wyzwalacz
rep('''  // stary wyzwalacz "przy zmianie fazy pompy" nie rusza wtedy serwami.
  if (trybRegSerw == 1) return;''',
'''  // stary wyzwalacz "przy zmianie fazy pompy" nie rusza wtedy serwami. [v3.58.34] tak samo przy PI (2).
  if (trybRegSerw >= 1) return;''')

# --- stan regulatora: pola PI
rep('''  uint32_t ruchy = 0;            // licznik ruchow od startu
  int8_t ostKierunek = 0;        // +1 otwieranie, -1 zamykanie
};
static RegulatorZdStan zd;''',
'''  uint32_t ruchy = 0;            // licznik ruchow od startu
  int8_t ostKierunek = 0;        // +1 otwieranie, -1 zamykanie
  // [v3.58.34 REGULATOR-PI] tryb 2
  float u = -1.0f;               // powietrze 0..1 (-1 = jeszcze nie zainicjowane z pozycji serw)
  float ePoprz = 0.0f;           // poprzedni blad (czlon P przyrostowy)
  bool ePoprzOk = false;
  unsigned long ostRuchPiMs = 0; // ostatnie zlecenie ruchu w trybie PI
  int celK = -1, celS = -1;      // cel (klapa, syberek) z ostatniego kroku PI
};
static RegulatorZdStan zd;

// [v3.58.34 REGULATOR-PI] Stale PI (z eksploracji 6: kp 0,08 / ki 0,004 / W 10, progi 5°/8°, odstep 5 min).
static const float ZD_PI_KP = 0.08f;          // 1/°C  (na zmiane bledu)
static const float ZD_PI_KI = 0.004f;         // 1/(°C·min)
static const float ZD_PI_LEAK = 0.30f;        // przeciek: ile powietrza wchodzi przy klapie 0 i syberku 90
static const float ZD_PI_Q = 3.0f;            // wykladnik przelotu syberka
static const int   ZD_PI_PROG_K = 10;          // ° klapy — mniejsza roznica nie rusza serwa
static const int   ZD_PI_PROG_S = 10;          // ° syberka
static const uint8_t ZD_PI_ODSTEP_MIN = 5;    // min miedzy zleceniami ruchu

// geometria (jak w symulatorze): A klapy 0..1, D syberka 0,5..1, u = (leak + (1-leak)·A)·D^q
// kat podniesienia klapy = kat serwa · 100/180 (sznurek na szpuli: 180° serwa = ~100° klapy, pomiar uzytkownika 01.12)
static inline float zdPiA(int k) { float kk = constrain((float)k, 0.0f, 180.0f) * (100.0f / 180.0f); if (kk > 90.0f) kk = 90.0f; float a = 161.0f * sinf(kk * (float)M_PI / 180.0f) / 112.0f; return a > 1.0f ? 1.0f : a; }
static inline float zdPiD(int s) { float ss = constrain((float)s, 0.0f, 90.0f); return 1.0f - 0.5f * cosf(ss * (float)M_PI / 180.0f); }
static inline float zdPiUzPozycji(int k, int s) { return (ZD_PI_LEAK + (1.0f - ZD_PI_LEAK) * zdPiA(k)) * powf(zdPiD(s), ZD_PI_Q); }
// odwrotna geometria: u -> (klapa, syberek) w zakresie roboczym kMax / sMin
static void zdPiMapuj(float u, int kMax, int sMin, int &k, int &s) {
  u = constrain(u, 0.0f, 1.0f);
  if (u >= ZD_PI_LEAK) {
    float A = (u - ZD_PI_LEAK) / (1.0f - ZD_PI_LEAK) * 112.0f / 161.0f; if (A > 1.0f) A = 1.0f;
    k = (int)lroundf(asinf(A) * 180.0f / (float)M_PI * (180.0f / 100.0f)); if (k > kMax) k = kMax; if (k < 0) k = 0; s = 90;
  } else {
    float D = powf(u / ZD_PI_LEAK, 1.0f / ZD_PI_Q); float c = 2.0f * (1.0f - D); c = constrain(c, -1.0f, 1.0f);
    s = (int)lroundf(acosf(c) * 180.0f / (float)M_PI); if (s < sMin) s = sMin; if (s > 90) s = 90; k = 0;
  }
}
static inline float zdPiUmin(int sMin) { return ZD_PI_LEAK * powf(zdPiD(sMin), ZD_PI_Q); }
static inline float zdPiUmax(int kMax) { return ZD_PI_LEAK + (1.0f - ZD_PI_LEAK) * zdPiA(kMax); }

// Krok PI (co 60 s, po policzeniu zd.Tpred i bramkach). Zwraca true, gdy zlecono ruch serwa.
static bool regulatorPiKrok(unsigned long teraz, float e) {
  const int kMax = katMaxKlapy, sMin = katMinSyberka;
  const float lo = zdPiUmin(sMin), hi = zdPiUmax(kMax);
  if (zd.u < 0.0f) { zd.u = constrain(zdPiUzPozycji(pozycjaKlapa, pozycjaSyberek), lo, hi); zd.ePoprz = e; zd.ePoprzOk = true; }
  if (!zd.ePoprzOk) { zd.ePoprz = e; zd.ePoprzOk = true; }
  float du = ZD_PI_KP * (e - zd.ePoprz) + ZD_PI_KI * e;
  // anty-windup: na granicy nie calkuj dalej w te sama strone
  if ((zd.u >= hi - 1e-4f && e > 0.0f) || (zd.u <= lo + 1e-4f && e < 0.0f)) du = ZD_PI_KP * (e - zd.ePoprz);
  zd.u = constrain(zd.u + du, lo, hi); zd.ePoprz = e;
  int k, s; zdPiMapuj(zd.u, kMax, sMin, k, s);
  if (zd.u >= hi - 1e-4f) { k = kMax; s = 90; } else if (zd.u <= lo + 1e-4f) { k = 0; s = sMin; }   // na granicy dokladnie skrajna pozycja (bez bledu zaokraglenia)
  zd.celK = k; zd.celS = s;
  bool kDalej = abs(k - pozycjaKlapa) >= ZD_PI_PROG_K || ((k == 0 || k == kMax) && k != pozycjaKlapa);
  bool sDalej = abs(s - pozycjaSyberek) >= ZD_PI_PROG_S || ((s == sMin || s == 90) && s != pozycjaSyberek);
  if (!kDalej && !sDalej) return false;
  if (zd.ostRuchPiMs != 0 && (teraz - zd.ostRuchPiMs) < (unsigned long)ZD_PI_ODSTEP_MIN * 60000UL) return false;
  if (ruchKlapy.aktywny || ruchSyberka.aktywny) return false;
  if (rozpalanieSerwaBlokadaDymu && rozpalanieSerwaDostepne && (k > pozycjaKlapa || s > pozycjaSyberek)) return false;
  // JEDNO serwo na minute, kolejnosc jak servoKrokAuto: domykanie klapa -> syberek, otwieranie syberek -> klapa
  if (kDalej && k < pozycjaKlapa) { sprawdzInterlockPrzedRuchem(true);  zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, k, 0, 180, "pozKlapa"); }
  else if (sDalej && s > pozycjaSyberek) { sprawdzInterlockPrzedRuchem(false); zlecServoRuch(ruchSyberka, serwoSyberek, pozycjaSyberek, s, 0, 90, "pozSyberek"); }
  else if (kDalej) { sprawdzInterlockPrzedRuchem(true);  zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, k, 0, 180, "pozKlapa"); }
  else { sprawdzInterlockPrzedRuchem(false); zlecServoRuch(ruchSyberka, serwoSyberek, pozycjaSyberek, s, 0, 90, "pozSyberek"); }
  zd.ostRuchPiMs = teraz;
  return true;
}''')

# --- regulatorZdarzeniowy: reset tylko przy 0; tryb 2 -> PI
rep('''  if (trybRegSerw != 1) {            // regulator wylaczony — stan czysty na wypadek wlaczenia
    zd.n = 0; zd.head = 0; zd.Tf = NAN; zd.v = 0.0f; zd.Tkor = NAN; zd.Tpred = NAN;
    return;
  }''',
'''  if (trybRegSerw == 0) {            // regulator wylaczony — stan czysty na wypadek wlaczenia ([v3.58.34] 1 i 2 licza dalej)
    zd.n = 0; zd.head = 0; zd.Tf = NAN; zd.v = 0.0f; zd.Tkor = NAN; zd.Tpred = NAN;
    zd.u = -1.0f; zd.ePoprzOk = false;
    return;
  }
  if (trybRegSerw != 2) { zd.u = -1.0f; zd.ePoprzOk = false; }   // [v3.58.34] po powrocie do PI start z pozycji serw''')
rep('''  float e = zd.Tpred - (float)temperatura_zadana_serwo;
  bool zam = (e > (float)Histereza_Serwo);''',
'''  float e = zd.Tpred - (float)temperatura_zadana_serwo;
  if (trybRegSerw == 2) {            // [v3.58.34 REGULATOR-PI] ciagle u zamiast kroku
    if (regulatorPiKrok(teraz, -e)) {
      zd.ostRuchMs = teraz; zd.ruchy++; zd.ostKierunek = (zd.celK + zd.celS > pozycjaKlapa + pozycjaSyberek) ? 1 : -1;
      g_zdRuchOdProbki = true;
      zapiszLog(String(F("tag=SERWO-PI lvl=INFO zdarzenie=ruch u=")) + String(zd.u, 3) + " cel_k=" + String(zd.celK) + " cel_s=" + String(zd.celS) +
                " ogrz=" + String(Tsur, 1) + " tkor=" + String(Tk, 1) + " tf=" + String(zd.Tf, 1) + " v=" + String(zd.v, 2) + " pred=" + String(zd.Tpred, 1) +
                " zad=" + String(temperatura_zadana_serwo) + " klapa=" + String(pozycjaKlapa) + " syberek=" + String(pozycjaSyberek) + " ruchy=" + String(zd.ruchy));
    }
    return;
  }
  bool zam = (e > (float)Histereza_Serwo);''')

# --- JSON: u
rep('''  j += F(",\\"ost_ruch_min\\":"); j += zd.ostRuchMs ? String((millis() - zd.ostRuchMs) / 60000UL) : String("null");
  j += F("}");''',
'''  j += F(",\\"ost_ruch_min\\":"); j += zd.ostRuchMs ? String((millis() - zd.ostRuchMs) / 60000UL) : String("null");
  if (trybRegSerw == 2 && zd.u >= 0.0f) { j += F(",\\"u\\":"); j += String((int)lroundf(zd.u * 100.0f)); }   // [v3.58.34] powietrze %
  j += F("}");''')

# --- boczny ring: tez przy 2
rep('''  if (trybRegSerw == 1 && !isnan(zd.Tf)) {
    p.flagi |= 1;''', '''  if (trybRegSerw >= 1 && !isnan(zd.Tf)) {   // [v3.58.34] tryb 1 i 2
    p.flagi |= 1;''')

open(dst, 'w', encoding='utf-8').write(s)
print('zapisano', dst)
