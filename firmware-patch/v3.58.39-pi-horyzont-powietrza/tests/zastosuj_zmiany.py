#!/usr/bin/env python3
# Zmiany v3.58.38 -> v3.58.39 (HORYZONT PRZEWIDYWANIA ~ POWIETRZE, TREND OD 10 PROBEK, EMA 0,4, OTA: zapasowe /releases/latest)
"""Generator 3.58.38 -> 3.58.39. Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.38> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz."""
import sys, pathlib
src, dst = sys.argv[1], sys.argv[2]
s = pathlib.Path(src).read_text(encoding="utf-8")
if 'static const char* FIRMWARE_VERSION = "v3.58.38";' not in s: sys.exit('to nie jest 3.58.38')

def rep(old, new, count=1):
    global s
    c = s.count(old)
    assert c == count, f"oczekiwano {count} wystapien, jest {c}: {old[:70]!r}"
    s = s.replace(old, new)

# ── 1. naglowek + wersja ───────────────────────────────────────────────
HDR = """// FIRMWARE_VERSION v3.58.38 -> v3.58.39 (2026-12-03) — REGULATOR PI: horyzont przewidywania zalezny od powietrza, trend od 10 probek, EMA 0,4; OTA: zapasowe /releases/latest.
//
// [v3.58.39 PI-HORYZONT-POWIETRZA] — 2026-12-03
// Dane: pierwsza pelna noc na „Ciagly PI” (02/03.12, zadana 55, wyprzedzenie 10): srednia 56,1 °C, w ±2 °C 74 %, ale
// 59 ruchow serw w 7 h (8,5/h) — regulator krazyl w cyklu granicznym o okresie ~42–60 min (syberek 0 -> 90 -> 0, u 4 -> 50 -> 4,
// temperatura 53 -> 60 -> 53). Identyfikacja na wszystkich eksportach 26.11–03.12 (38 okien 2 h): wzmocnienie „powietrze ->
// temperatura” zmienia sie ~50x w ciagu doby (mediana 0,4 °C/min przy pelnym powietrzu, swiezy zasyp 1,3–2). Symulacje
// (symulacje/siatka.py, 31 wariantow x 5 stanow paliwa x 3 punkty pracy x 2 zwloki ognia): slaby ogien chce przewidywania
// 10+ min, mocny chce 0–5 min; skalowanie kp nie pomaga, skalowanie HORYZONTU pomaga. Wybrany wariant „Y”:
//   - zdNachylenie(): trend liczony dopiero od ZD_MIN_PROBEK = 10 probek w oknie (bylo 3) i skalowany n/31 do pelnego okna.
//     Po restarcie 02.12 20:22 trzy pierwsze punkty (dolek po pompie) daly -24 K/h -> „za 10 min 51,9” -> u 5 -> 42 w minute
//     -> przestrzal do 62 °C. Dotyczy trybu 1 i 2 (oba uzywaja zdNachylenie()).
//   - ZD_ALPHA 0,2 -> 0,4 (EMA mniej opoznia; kwantyzacja czujnika 0,25 °C uwzgledniona w symulacji).
//   - Horyzont: w trybie PI (trybRegSerw 2, u zainicjowane) Tpred = Tf + v * wyprzedzenieServo * min(1, u / ZD_PI_WYPRZ_U) / 60,
//     ZD_PI_WYPRZ_U = 0,5 — przy >= 50 % powietrza pelne Wyprzedzenie z nastawy, przy 10 % -> 1/5 nastawy. Fizyka: w rownowadze
//     wzmocnienie ognia ~ straty / (przeciek + (1-przeciek)*u), wiec male u = mocny ogien = szybka odpowiedz, a przewidywanie
//     wzmacnia wtedy szum po pompie zamiast pomagac. Tryb 1 (Trend): horyzont jak dotad (pelne wyprzedzenieServo).
//     Skuteczny horyzont: nowe pole zd.wyprzEff, w JSON statusu "zd":{..,"wyprz":N} (minuty, calkowite) i w Telegramie
//     „za N min” (bylo: nastawa). Aplikacja 0.31.129 pokazuje „za N min” z tego pola.
//   Symulacja (72 kombinacje przeciek/artefakt/okres pompy/zwloka/wzmocnienie): |e| wody 0,66 vs 0,90, najgorszy 1,86 vs 2,69,
//   ruchy 4,6/h vs 5,6/h; na „plancie nocnym” |e| 0,41 vs 0,81, ruchy 5,0/h vs 9,7/h, przestrzal +1,3 vs +2,3.
//
// [v3.58.39 OTA-ZAPASOWY-LATEST] — 2026-12-03
// 02.12 18:16–19:00 lista GitHub GET /releases?per_page=1 zwracala [] (indeks GitHuba), choc release 3.58.38 istnial i byl
// dostepny pod /releases/tags/3.58.38 i /releases/latest. Telegram-OTA: „Nie udalo sie sprawdzic wersji: Brak pola tag_name”.
//   - sprawdzNajnowszaWersjeGithub(): gdy lista zwroci 200 bez tag_name (pusta tablica) -> druga proba na /releases/latest
//     (otaGithubLatestUrl()). Parsowanie i reszta sciezki OTA bez zmian (ten sam tag, ten sam permalink do firmware.bin).
// Bez zmian: serwa, pompa, alarmy, spool, rekord telemetrii, /ustaw, WWW, Firebase (poza polem "wyprz" w "zd"), dziennik nastaw.
//
"""
assert s.startswith('// FIRMWARE_VERSION v3.58.37 -> v3.58.38')
s = HDR + s
rep('static const char* FIRMWARE_VERSION = "v3.58.38";', 'static const char* FIRMWARE_VERSION = "v3.58.39";')

# ── 2. stale regulatora ───────────────────────────────────────────────
rep('''static const float   ZD_ALPHA      = 0.2f;  // EMA skorygowanego odczytu''',
    '''static const float   ZD_ALPHA      = 0.4f;  // EMA skorygowanego odczytu ([v3.58.39] 0,2 -> 0,4: mniej opoznienia, symulacje/siatka.py wariant Y)
static const uint8_t ZD_MIN_PROBEK = 10;    // [v3.58.39] trend dopiero od tylu probek w oknie (od 3: po restarcie dolek po pompie dawal -24 K/h)''')

rep('''static const uint8_t ZD_PI_ODSTEP_MIN = 5;    // min miedzy zleceniami ruchu''',
    '''static const uint8_t ZD_PI_ODSTEP_MIN = 5;    // min miedzy zleceniami ruchu
static const float   ZD_PI_WYPRZ_U = 0.5f;    // [v3.58.39] powietrze, od ktorego horyzont = pelne wyprzedzenieServo (nizej: proporcjonalnie krocej)''')

# ── 3. stan: skuteczny horyzont ───────────────────────────────────────
rep('''  int celK = -1, celS = -1;      // cel (klapa, syberek) z ostatniego kroku PI
};
static RegulatorZdStan zd;''',
    '''  int celK = -1, celS = -1;      // cel (klapa, syberek) z ostatniego kroku PI
  float wyprzEff = 0.0f;         // [v3.58.39] skuteczny horyzont przewidywania [min] z ostatniego kroku (PI: ~ powietrze; tryb 1: nastawa)
};
static RegulatorZdStan zd;''')

# ── 4. zdNachylenie: od 10 probek, skalowane do pelnego okna ──────────
rep('''static float zdNachylenie() {
  if (zd.n < 3) return 0.0f;''',
    '''static float zdNachylenie() {
  if (zd.n < ZD_MIN_PROBEK) return 0.0f;   // [v3.58.39] bylo 3''')
rep('''  float n = (float)zd.n;
  float mian = n * sxx - sx * sx;
  if (mian <= 0.0f) return 0.0f;
  return (n * sxy - sx * sy) / mian * 60.0f;
}''',
    '''  float n = (float)zd.n;
  float mian = n * sxx - sx * sx;
  if (mian <= 0.0f) return 0.0f;
  float v = (n * sxy - sx * sy) / mian * 60.0f;
  if (zd.n < ZD_OKNO_MIN + 1) v *= n / (float)(ZD_OKNO_MIN + 1);   // [v3.58.39] krotkie okno = mniejsze zaufanie do trendu
  return v;
}''')

# ── 5. horyzont zalezny od powietrza ──────────────────────────────────
rep('''  zd.v = zdNachylenie();
  zd.Tpred = zd.Tf + zd.v * (float)wyprzedzenieServo / 60.0f;''',
    '''  zd.v = zdNachylenie();
  float wyprz = (float)wyprzedzenieServo;
  if (trybRegSerw == 2 && zd.u >= 0.0f) wyprz *= min(1.0f, zd.u / ZD_PI_WYPRZ_U);   // [v3.58.39] malo powietrza = mocny ogien = krotszy horyzont
  zd.wyprzEff = wyprz;
  zd.Tpred = zd.Tf + zd.v * wyprz / 60.0f;''')

# ── 6. JSON + Telegram: skuteczny horyzont ────────────────────────────
rep('''  j += F(",\\"n\\":"); j += String(zd.n);
  j += F(",\\"ruchy\\":"); j += String(zd.ruchy);''',
    '''  j += F(",\\"n\\":"); j += String(zd.n);
  j += F(",\\"wyprz\\":"); j += String((int)lroundf(zd.wyprzEff));   // [v3.58.39] skuteczny horyzont [min]
  j += F(",\\"ruchy\\":"); j += String(zd.ruchy);''')
rep('''  s += F(" K/h, za "); s += String(wyprzedzenieServo); s += F(" min "); s += String(zd.Tpred, 1);''',
    '''  s += F(" K/h, za "); s += String((int)lroundf(zd.wyprzEff)); s += F(" min "); s += String(zd.Tpred, 1);   // [v3.58.39] skuteczny horyzont''')

rep('''" ogrz=" + String(Tsur, 1) + " tkor=" + String(Tk, 1) + " tf=" + String(zd.Tf, 1) + " v=" + String(zd.v, 2) + " pred=" + String(zd.Tpred, 1) +''',
    '''" ogrz=" + String(Tsur, 1) + " tkor=" + String(Tk, 1) + " tf=" + String(zd.Tf, 1) + " v=" + String(zd.v, 2) + " pred=" + String(zd.Tpred, 1) + " wyprz=" + String((int)lroundf(zd.wyprzEff)) +   // [v3.58.39] + wyprz''')

# ── 7. OTA: zapasowe /releases/latest ─────────────────────────────────
rep('''String otaGithubApiUrl() {
  return "https://api.github.com/repos/" + String(GITHUB_OWNER) + "/" + String(GITHUB_REPO) + "/releases?per_page=1";
}''',
    '''String otaGithubApiUrl() {
  return "https://api.github.com/repos/" + String(GITHUB_OWNER) + "/" + String(GITHUB_REPO) + "/releases?per_page=1";
}
// [v3.58.39 OTA-ZAPASOWY-LATEST] drugi adres, gdy lista wyzej zwroci 200 z pusta tablica (02.12: indeks GitHuba przez ~45 min
// nie pokazywal swiezo opublikowanego release, choc /releases/latest i /releases/tags/<tag> dzialaly).
String otaGithubLatestUrl() {
  return "https://api.github.com/repos/" + String(GITHUB_OWNER) + "/" + String(GITHUB_REPO) + "/releases/latest";
}''')
rep('''bool sprawdzNajnowszaWersjeGithub(String &tagOut, String &bladOut) {
  WiFiClientSecure client;
  client.setInsecure();     // jak tgClient — bez weryfikacji certyfikatu (patrz komentarz przy #include WiFiClientSecure.h)
  client.setTimeout(8);

  HTTPClient http;
  http.setUserAgent("SterownikCO-ESP32");
  http.setTimeout(8000);

  if (!http.begin(client, otaGithubApiUrl())) {
    bladOut = "http.begin() nieudane";
    return false;
  }
''',
    '''// [v3.58.39] Jedno zapytanie o tag pod podanym adresem. Zwraca: 1 = tag w tagOut, 0 = odpowiedz 200 bez tag_name (pusta lista),
// -1 = blad (bladOut). Wywolywane dla listy, a przy 0 — dla /releases/latest.
static int otaPobierzTag(const String &url, String &tagOut, String &bladOut) {
  WiFiClientSecure client;
  client.setInsecure();     // jak tgClient — bez weryfikacji certyfikatu (patrz komentarz przy #include WiFiClientSecure.h)
  client.setTimeout(8);

  HTTPClient http;
  http.setUserAgent("SterownikCO-ESP32");
  http.setTimeout(8000);

  if (!http.begin(client, url)) {
    bladOut = "http.begin() nieudane";
    return -1;
  }
''')
rep('''  if (kodHttp != 200) {
    bladOut = "GitHub API zwrocilo kod " + String(kodHttp);
    http.end();
    return false;
  }

  String body = http.getString();
  http.end();
  serwisujTWDTJesliZarejestrowany();
''',
    '''  if (kodHttp != 200) {
    bladOut = "GitHub API zwrocilo kod " + String(kodHttp);
    http.end();
    return -1;
  }

  String body = http.getString();
  http.end();
  serwisujTWDTJesliZarejestrowany();
''')
rep('''  int p = body.indexOf("\\"tag_name\\":\\"");
  if (p < 0) { bladOut = "Brak pola tag_name w odpowiedzi"; return false; }
  p += strlen("\\"tag_name\\":\\"");
  int e = body.indexOf('"', p);
  if (e < 0) { bladOut = "Nie udalo sie sparsowac tag_name"; return false; }

  tagOut = body.substring(p, e);
  return true;
}''',
    '''  int p = body.indexOf("\\"tag_name\\":\\"");
  if (p < 0) { bladOut = "Brak pola tag_name w odpowiedzi"; return 0; }   // [v3.58.39] 0 = pusta lista -> sprobuj /releases/latest
  p += strlen("\\"tag_name\\":\\"");
  int e = body.indexOf('"', p);
  if (e < 0) { bladOut = "Nie udalo sie sparsowac tag_name"; return -1; }

  tagOut = body.substring(p, e);
  return 1;
}

bool sprawdzNajnowszaWersjeGithub(String &tagOut, String &bladOut) {
  int r = otaPobierzTag(otaGithubApiUrl(), tagOut, bladOut);
  if (r == 1) return true;
  if (r < 0) return false;
  // [v3.58.39 OTA-ZAPASOWY-LATEST] lista pusta (200, bez tag_name) — ten sam tag powinien byc pod /releases/latest
  String bladLatest;
  r = otaPobierzTag(otaGithubLatestUrl(), tagOut, bladLatest);
  if (r == 1) return true;
  bladOut = "Lista release pusta (" + bladOut + "), /releases/latest: " + bladLatest;
  return false;
}''')

pathlib.Path(dst).write_text(s, encoding="utf-8")
print("OK: 3.58.38 -> 3.58.39, %d zamian + naglowek, %d B" % (14, len(s.encode('utf-8'))))
