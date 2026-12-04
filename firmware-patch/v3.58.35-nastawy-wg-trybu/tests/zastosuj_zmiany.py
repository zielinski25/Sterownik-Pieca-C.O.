#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator 3.58.34 -> 3.58.35 (NASTAWY WG TRYBU: Telegram i WWW pokazuja tylko nastawy uzywane w biezacym trybRegSerw).
Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.34> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
if 'static const char* FIRMWARE_VERSION = "v3.58.34";' not in s: sys.exit('to nie jest 3.58.34')

def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit('oczekiwano %d wystapien, jest %d:\n%s' % (n, c, old[:200]))
    s = s.replace(old, new)

# --- naglowek + wersja
rep('// FIRMWARE_VERSION v3.58.33 -> v3.58.34 (2026-12-02) — REGULATOR PI NA POWIETRZU (trybRegSerw = 2).\n',
'''// FIRMWARE_VERSION v3.58.34 -> v3.58.35 (2026-12-02) — NASTAWY WG TRYBU: Telegram i WWW pokazują tylko nastawy używane w bieżącym trybie regulatora.
//
// [v3.58.35 NASTAWY-WG-TRYBU] — 2026-12-02
// Użytkownik: „zależnie od wyboru trybu parametry nastaw mają się zmieniać dynamicznie — jedne znikają, zostają te,
// które będą używane”. Trzy tryby trybRegSerw używają różnych nastaw:
//     0 jak dawniej : tempZadServo, histerServo, katMaxKlapy, katMinSyberka, skokKlapy, skokSyberka, odchylTemp, mnoznik
//     1 zdarzeniowy : wszystkie powyższe + wyprzedzenieServo + minOdstepServo
//     2 PI powietrze: tempZadServo, wyprzedzenieServo, katMaxKlapy, katMinSyberka
//   - jedno źródło prawdy: nastawaRegUzywana(pole, tryb) (C++) i regNastawaUzywana(pole, tryb) (JS WWW) — ta sama tabela.
//   - Telegram /nastawy: wiersze −/+ tylko dla nastaw używanych; raport nastaw pomija nieużywane i dopisuje jedną linię
//     „⚪ bez znaczenia w tym trybie: …”, żeby było wiadomo, że istnieją i wrócą po zmianie trybu.
//   - WWW (panel PWA, dialog Serwo na pulpicie, zakładka Ustawienia): wiersze nieużywane ukryte (display:none),
//     przełączenie trybu (Ustaw / przycisk) od razu przebudowuje listę bez odświeżania strony.
//   - /ustaw i ustawParametrPieca() przyjmują nadal KAŻDE pole (wartości zostają w NVS; po powrocie do trybu wracają).
//   - aplikacja Android 0.31.125 robi to samo z tej samej tabeli.
// Bez zmian: regulatory (0/1/2), serwa, pompa, alarmy, spool, rekord telemetrii, status.
//
// FIRMWARE_VERSION v3.58.33 -> v3.58.34 (2026-12-02) — REGULATOR PI NA POWIETRZU (trybRegSerw = 2).
''')
rep('static const char* FIRMWARE_VERSION = "v3.58.34";', 'static const char* FIRMWARE_VERSION = "v3.58.35";')

# --- C++: tabela uzycia nastaw (za deklaracjami trybRegSerw/wyprzedzenieServo/minOdstepServo)
rep('''byte minOdstepServo = 15;                             // min, 1-60, NVS "minOdstepServo"
''', '''byte minOdstepServo = 15;                             // min, 1-60, NVS "minOdstepServo"
// [v3.58.35 NASTAWY-WG-TRYBU] Ktore nastawy maja znaczenie w danym trybie regulatora (ta sama tabela w JS WWW:
// regNastawaUzywana() i w aplikacji). Pola spoza tabeli (zadana, katy, pompa, alarmy) sa uzywane zawsze.
static bool nastawaRegUzywana(const char* pole, byte tryb) {
  if (!strcmp(pole, "wyprzedzenieServo")) return tryb >= 1;          // zdarzeniowy i PI przewiduja
  if (!strcmp(pole, "minOdstepServo"))    return tryb == 1;          // PI ma wlasny odstep (ZD_PI_ODSTEP_MIN)
  if (!strcmp(pole, "histerServo") || !strcmp(pole, "skokKlapy") || !strcmp(pole, "skokSyberka") ||
      !strcmp(pole, "odchylTemp")  || !strcmp(pole, "mnoznik"))      return tryb <= 1;   // tylko regulatory krokowe
  return true;
}
// Lista nieuzywanych nastaw w trybie (do raportow), np. "histerServo, skokKlapy, ...". Pusta dla trybu 1.
static String nastawyRegNieuzywane(byte tryb) {
  static const char* const POLA[] = { "histerServo", "wyprzedzenieServo", "minOdstepServo", "skokKlapy", "skokSyberka", "odchylTemp", "mnoznik" };
  String s;
  for (size_t i = 0; i < sizeof(POLA) / sizeof(POLA[0]); ++i) {
    if (nastawaRegUzywana(POLA[i], tryb)) continue;
    if (s.length()) s += F(", ");
    s += POLA[i];
  }
  return s;
}
''')

# --- Telegram: raport nastaw — tylko uzywane + linia o nieuzywanych
rep('''  s += F("🎯 tempZadServo: <b>"); s += String(temperatura_zadana_serwo); s += F(" °C</b> | histerServo: <b>"); s += String(Histereza_Serwo); s += F(" °C</b>\\n");
  s += F("📐 katMaxKlapy: <b>"); s += String(katMaxKlapy); s += F("°</b> | katMinSyberka: <b>"); s += String(katMinSyberka); s += F("°</b>\\n");
  s += F("👣 skokKlapy: <b>"); s += String(Skok_Klapy); s += F(" %</b> | skokSyberka: <b>"); s += String(Skok_Syberka); s += F(" %</b>\\n");
  s += F("⚡ odchylTemp: <b>"); s += String(Odchyl_Temp); s += F(" °C</b> | mnoznik: <b>"); s += String(Mnoznik); s += F("</b>\\n");
  s += F("🧭 trybRegSerw: <b>"); s += String(trybRegSerw); s += (trybRegSerw == 2) ? F("</b> (PI na powietrzu)") : (trybRegSerw == 1) ? F("</b> (zdarzeniowy)") : F("</b> (jak dawniej)");   // [v3.58.34]
  s += F(" | wyprzedzenieServo: <b>"); s += String(wyprzedzenieServo); s += F(" min</b> | minOdstepServo: <b>"); s += String(minOdstepServo); s += F(" min</b>\\n");
  s += regulatorZdarzeniowyTelegram();''',
'''  // [v3.58.35 NASTAWY-WG-TRYBU] najpierw tryb, potem tylko nastawy, ktore w nim cos znacza
  const byte tr = trybRegSerw;
  s += F("🧭 trybRegSerw: <b>"); s += String(tr); s += (tr == 2) ? F("</b> (PI na powietrzu)") : (tr == 1) ? F("</b> (zdarzeniowy)") : F("</b> (jak dawniej)");   // [v3.58.34]
  s += F("\\n🎯 tempZadServo: <b>"); s += String(temperatura_zadana_serwo); s += F(" °C</b>");
  if (nastawaRegUzywana("histerServo", tr)) { s += F(" | histerServo: <b>"); s += String(Histereza_Serwo); s += F(" °C</b>"); }
  s += F("\\n");
  if (nastawaRegUzywana("wyprzedzenieServo", tr) || nastawaRegUzywana("minOdstepServo", tr)) {
    s += F("⏩");
    if (nastawaRegUzywana("wyprzedzenieServo", tr)) { s += F(" wyprzedzenieServo: <b>"); s += String(wyprzedzenieServo); s += F(" min</b>"); }
    if (nastawaRegUzywana("minOdstepServo", tr))    { s += F(" | minOdstepServo: <b>");  s += String(minOdstepServo);    s += F(" min</b>"); }
    s += F("\\n");
  }
  s += F("📐 katMaxKlapy: <b>"); s += String(katMaxKlapy); s += F("°</b> | katMinSyberka: <b>"); s += String(katMinSyberka); s += F("°</b>\\n");
  if (nastawaRegUzywana("skokKlapy", tr)) { s += F("👣 skokKlapy: <b>"); s += String(Skok_Klapy); s += F(" %</b> | skokSyberka: <b>"); s += String(Skok_Syberka); s += F(" %</b>\\n"); }
  if (nastawaRegUzywana("odchylTemp", tr)) { s += F("⚡ odchylTemp: <b>"); s += String(Odchyl_Temp); s += F(" °C</b> | mnoznik: <b>"); s += String(Mnoznik); s += F("</b>\\n"); }
  { String nie = nastawyRegNieuzywane(tr); if (nie.length()) { s += F("⚪ bez znaczenia w tym trybie (schowane, wrócą po zmianie trybu): "); s += nie; s += F("\\n"); } }
  s += regulatorZdarzeniowyTelegram();''')

# --- Telegram: menu nastaw — wiersze tylko uzywane
rep('''    tgWierszPM(kb, "👣 skok klapy",      "skokKlapy",        Skok_Klapy,       3, 1,  100, " %",   "nast_kat");
    tgWierszPM(kb, "👣 skok syberka",    "skokSyberka",      Skok_Syberka,     2, 1,  100, " %",   "nast_kat");''',
'''    if (nastawaRegUzywana("skokKlapy", trybRegSerw))   tgWierszPM(kb, "👣 skok klapy",      "skokKlapy",        Skok_Klapy,       3, 1,  100, " %",   "nast_kat");   // [v3.58.35] wg trybu
    if (nastawaRegUzywana("skokSyberka", trybRegSerw)) tgWierszPM(kb, "👣 skok syberka",    "skokSyberka",      Skok_Syberka,     2, 1,  100, " %",   "nast_kat");''')
rep('''    tgWierszPM(kb, "↕ histereza",        "histerServo",       Histereza_Serwo,          1, 0, 50,  " °C",  "nast_reg");
    tgWierszPM(kb, "⏩ wyprzedzenie",     "wyprzedzenieServo", wyprzedzenieServo,        5, 0, 120, " min", "nast_reg");
    tgWierszPM(kb, "⏱ odstęp ruchów",    "minOdstepServo",    minOdstepServo,           5, 1, 60,  " min", "nast_reg");
    tgWierszPM(kb, "⚡ odchylenie",       "odchylTemp",        Odchyl_Temp,              1, 1, 50,  " °C",  "nast_reg");
    tgWierszPM(kb, "✖ mnożnik",          "mnoznik",           Mnoznik,                  1, 1, 10,  "",     "nast_reg");''',
'''    // [v3.58.35 NASTAWY-WG-TRYBU] tylko nastawy uzywane w biezacym trybie
    if (nastawaRegUzywana("histerServo", trybRegSerw))       tgWierszPM(kb, "↕ histereza",        "histerServo",       Histereza_Serwo,          1, 0, 50,  " °C",  "nast_reg");
    if (nastawaRegUzywana("wyprzedzenieServo", trybRegSerw)) tgWierszPM(kb, "⏩ wyprzedzenie",     "wyprzedzenieServo", wyprzedzenieServo,        5, 0, 120, " min", "nast_reg");
    if (nastawaRegUzywana("minOdstepServo", trybRegSerw))    tgWierszPM(kb, "⏱ odstęp ruchów",    "minOdstepServo",    minOdstepServo,           5, 1, 60,  " min", "nast_reg");
    if (nastawaRegUzywana("odchylTemp", trybRegSerw))        tgWierszPM(kb, "⚡ odchylenie",       "odchylTemp",        Odchyl_Temp,              1, 1, 50,  " °C",  "nast_reg");
    if (nastawaRegUzywana("mnoznik", trybRegSerw))           tgWierszPM(kb, "✖ mnożnik",          "mnoznik",           Mnoznik,                  1, 1, 10,  "",     "nast_reg");''')

# --- WWW PWA (PIECHTML): tabela JS + wiersze zalezne od trybu
rep('''  function numInput(name, desc, key, min, max, onAfterChange) {''',
'''  // [v3.58.35 NASTAWY-WG-TRYBU] ta sama tabela co nastawaRegUzywana() w C++: ktore nastawy maja znaczenie w trybie regulatora
  function regNastawaUzywana(pole, tryb) {
    if (!Number.isInteger(tryb)) return true;                       // tryb nieznany -> pokaz wszystko
    if (pole === 'wyprzedzenieServo') return tryb >= 1;
    if (pole === 'minOdstepServo') return tryb === 1;
    if (pole === 'histerServo' || pole === 'skokKlapy' || pole === 'skokSyberka' || pole === 'odchylTemp' || pole === 'mnoznik') return tryb <= 1;
    return true;
  }
  const regRow = (key, row) => live$(row, el => { el.style.display = regNastawaUzywana(key, hasData('trybRegSerw') ? S.trybRegSerw : null) ? '' : 'none'; });
  function numInput(name, desc, key, min, max, onAfterChange) {''')
rep('''      b.appendChild(sectionHeader('Automatyka (tryb Auto)'));
      b.appendChild(numInput('Temperatura zadana', '°C — punkt odniesienia', 'tempZadServo', 0, 100));
      b.appendChild(numInput('Histereza', '°C — pasmo bez reakcji', 'histerServo', 0, 50));
      b.appendChild(numInput('Kąt klapy = 100 %', '° serwa — koniec zakresu roboczego klapy (180 = jak dawniej, 36–45 = pełny otwór małej klapy)', 'katMaxKlapy', 10, 180));
      b.appendChild(numInput('Kąt syberka = 0 %', '° serwa — dolna granica syberka w Auto (0 = jak dawniej, 45 = pół-motylek niżej nie dusi)', 'katMinSyberka', 0, 80));
      b.appendChild(numInput('Skok klapy', '% zakresu roboczego na jedno wywołanie', 'skokKlapy', 1, 100));
      b.appendChild(numInput('Skok syberka', '% zakresu roboczego na jedno wywołanie', 'skokSyberka', 1, 100));
      b.appendChild(numInput('Odchylenie przyspieszające', '°C — powyżej: krok × mnożnik', 'odchylTemp', 1, 50));
      b.appendChild(numInput('Mnożnik korekty', 'Mnożnik kroku przy dużym odchyleniu', 'mnoznik', 1, 10));
      b.appendChild(sectionHeader('Regulator zdarzeniowy (3.58.30)'));
      b.appendChild(numInput('Regulator', '0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minutę trend + przewidywanie, korekta czujnika na pionie, 2 = PI na powietrzu (3.58.34): ciągłe sterowanie, kroki/histereza/mnożnik bez znaczenia', 'trybRegSerw', 0, 2));
      b.appendChild(numInput('Wyprzedzenie', 'min — o ile do przodu przewidywać temperaturę (0 = bez przewidywania, zalecane 30)', 'wyprzedzenieServo', 0, 120));
      b.appendChild(numInput('Minimalny odstęp ruchów', 'min — po ruchu serwa regulator czeka co najmniej tyle (zalecane 15)', 'minOdstepServo', 1, 60));''',
'''      // [v3.58.35 NASTAWY-WG-TRYBU] najpierw tryb regulatora, nizej tylko nastawy, ktore w nim cos znacza (regRow)
      b.appendChild(sectionHeader('Automatyka (tryb Auto)'));
      b.appendChild(numInput('Regulator', '0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minutę trend + przewidywanie, korekta czujnika na pionie, 2 = PI na powietrzu (3.58.34): ciągłe sterowanie „ile powietrza”', 'trybRegSerw', 0, 2));
      b.appendChild(live$(h('div', 'note'), el => {
        const t = hasData('trybRegSerw') ? S.trybRegSerw : null;
        el.textContent = t === 2 ? 'Tryb PI: poniżej tylko nastawy, które PI używa. Histereza, skoki, odchylenie, mnożnik i odstęp są schowane (wrócą po zmianie trybu).'
          : t === 1 ? 'Tryb zdarzeniowy: używa wszystkich nastaw poniżej.'
          : t === 0 ? 'Tryb jak dawniej: bez przewidywania i odstępu (schowane).' : 'Tryb regulatora nieznany — pokazuję wszystkie nastawy.';
      }));
      b.appendChild(numInput('Temperatura zadana', '°C — punkt odniesienia', 'tempZadServo', 0, 100));
      b.appendChild(regRow('histerServo', numInput('Histereza', '°C — pasmo bez reakcji', 'histerServo', 0, 50)));
      b.appendChild(regRow('wyprzedzenieServo', numInput('Wyprzedzenie', 'min — o ile do przodu przewidywać temperaturę (0 = bez przewidywania; zdarzeniowy 20–30, PI 10)', 'wyprzedzenieServo', 0, 120)));
      b.appendChild(regRow('minOdstepServo', numInput('Minimalny odstęp ruchów', 'min — po ruchu serwa regulator czeka co najmniej tyle (zalecane 15)', 'minOdstepServo', 1, 60)));
      b.appendChild(numInput('Kąt klapy = 100 %', '° serwa — koniec zakresu roboczego klapy (180 = jak dawniej, 36–45 = pełny otwór małej klapy)', 'katMaxKlapy', 10, 180));
      b.appendChild(numInput('Kąt syberka = 0 %', '° serwa — dolna granica syberka w Auto (0 = jak dawniej, 45 = pół-motylek niżej nie dusi)', 'katMinSyberka', 0, 80));
      b.appendChild(regRow('skokKlapy', numInput('Skok klapy', '% zakresu roboczego na jedno wywołanie', 'skokKlapy', 1, 100)));
      b.appendChild(regRow('skokSyberka', numInput('Skok syberka', '% zakresu roboczego na jedno wywołanie', 'skokSyberka', 1, 100)));
      b.appendChild(regRow('odchylTemp', numInput('Odchylenie przyspieszające', '°C — powyżej: krok × mnożnik', 'odchylTemp', 1, 50)));
      b.appendChild(regRow('mnoznik', numInput('Mnożnik korekty', 'Mnożnik kroku przy dużym odchyleniu', 'mnoznik', 1, 10)));''')

# --- WWW strona (footer JS): funkcja widocznosci + wywolania
rep('''function dpUstawWartosci(d, pola){''',
'''// [v3.58.35 NASTAWY-WG-TRYBU] ta sama tabela co nastawaRegUzywana() w C++ — chowa wiersze nastaw nieuzywanych w trybie
function regNastawaUzywana(pole, tryb){
  tryb = Number(tryb);
  if (!Number.isInteger(tryb)) return true;
  if (pole === 'wyprzedzenieServo') return tryb >= 1;
  if (pole === 'minOdstepServo') return tryb === 1;
  if (pole === 'histerServo' || pole === 'skokKlapy' || pole === 'skokSyberka' || pole === 'odchylTemp' || pole === 'mnoznik') return tryb <= 1;
  return true;
}
function ustRegWidocznosc(prefix, tryb){
  ['histerServo','wyprzedzenieServo','minOdstepServo','skokKlapy','skokSyberka','odchylTemp','mnoznik'].forEach(function(k){
    var el = document.getElementById(prefix + k);
    var row = el && el.closest ? el.closest('.row') : null;
    if (row) row.style.display = regNastawaUzywana(k, tryb) ? '' : 'none';
  });
  var info = document.getElementById(prefix + 'regInfo');
  if (info) {
    var t = Number(tryb);
    info.textContent = t === 2 ? 'Tryb PI: histereza, skoki, odchylenie, mnoznik i odstep schowane (PI ich nie uzywa).'
      : t === 1 ? 'Tryb zdarzeniowy: uzywa wszystkich nastaw.' : t === 0 ? 'Tryb jak dawniej: bez przewidywania i odstepu (schowane).' : '';
  }
}
function dpUstawWartosci(d, pola){''')
rep('''    dpUstawWartosci(d, ['tempZadServo','histerServo','katMaxKlapy','katMinSyberka','skokKlapy','skokSyberka','odchylTemp','mnoznik','trybRegSerw','wyprzedzenieServo','minOdstepServo']);''',
'''    dpUstawWartosci(d, ['tempZadServo','histerServo','katMaxKlapy','katMinSyberka','skokKlapy','skokSyberka','odchylTemp','mnoznik','trybRegSerw','wyprzedzenieServo','minOdstepServo']);
    ustRegWidocznosc('dp-', d.trybRegSerw);   // [v3.58.35]''')
rep('''    + "<div class='ust-sekcja'>Regulator zdarzeniowy (3.58.30)</div>"
    + "<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = jak dawniej (przy pompie), 1 = zdarzeniowy co 1 min, 2 = PI na powietrzu (3.58.34)</div></div>"
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='2' id='dp-trybRegSerw'>"
      + "<button class='ust-btn' onclick=\\"ustSet('trybRegSerw','dp-trybRegSerw')\\">Ustaw</button></div></div>"''',
'''    + "<div class='ust-sekcja'>Regulator (0 jak dawniej / 1 zdarzeniowy / 2 PI)</div>"
    + "<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = jak dawniej (przy pompie), 1 = zdarzeniowy co 1 min, 2 = PI na powietrzu (3.58.34)</div></div>"
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='2' id='dp-trybRegSerw'>"
      + "<button class='ust-btn' onclick=\\"ustSet('trybRegSerw','dp-trybRegSerw')\\">Ustaw</button></div></div>"
    + "<div class='row-desc' id='dp-regInfo' style='margin:-4px 0 8px'></div>"   // [v3.58.35] ktore nastawy sa schowane''')
rep('''    ustSegAktywny('seg-wybor', d.wybor);
    ustSegAktywny('seg-trybserwa', d.trybSerwa);''',
'''    ustRegWidocznosc('u-', d.trybRegSerw);   // [v3.58.35] nastawy wg trybu regulatora
    ustSegAktywny('seg-wybor', d.wybor);
    ustSegAktywny('seg-trybserwa', d.trybSerwa);''')
rep('''    if (d.ok) { ustMsg('Zapisano: ' + pole + ' = ' + d.wartosc, true); toast('Zapisano: ' + pole + ' = ' + d.wartosc, 'ok'); }''',
'''    if (d.ok) { ustMsg('Zapisano: ' + pole + ' = ' + d.wartosc, true); toast('Zapisano: ' + pole + ' = ' + d.wartosc, 'ok');
      if (pole === 'trybRegSerw') { ustRegWidocznosc('u-', d.wartosc); ustRegWidocznosc('dp-', d.wartosc); } }   // [v3.58.35] od razu przebuduj liste''')
# zakladka Ustawienia (C++ string): info pod wierszem Regulator
rep('''      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='2' id='u-trybRegSerw'>"
      "<button class='ust-btn' onclick=\\"ustSet('trybRegSerw','u-trybRegSerw')\\">Ustaw</button></div></div>"''',
'''      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='2' id='u-trybRegSerw'>"
      "<button class='ust-btn' onclick=\\"ustSet('trybRegSerw','u-trybRegSerw')\\">Ustaw</button></div></div>"
    "<div class='row-desc' id='u-regInfo' style='margin:-4px 0 8px'></div>"   // [v3.58.35] ktore nastawy sa schowane''')

# --- Ustawienia (zakladka WWW): naglowek sekcji regulatora — nie tylko "zdarzeniowy" [v3.58.35]
rep("""    "<div class='ust-sekcja'>Regulator zdarzeniowy (3.58.30)</div>"
    "<div class='row'><div><div class='row-label'>Regulator</div>""",
    """    "<div class='ust-sekcja'>Regulator serw (0 jak dawniej / 1 zdarzeniowy / 2 PI) — pokazywane tylko nastawy uzywane w wybranym trybie [3.58.35]</div>"
    "<div class='row'><div><div class='row-label'>Regulator</div>""")

open(dst, 'w', encoding='utf-8').write(s)
print('zapisano', dst)
