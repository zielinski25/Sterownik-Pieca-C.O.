#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator zmian 3.58.29 -> 3.58.30 (REGULATOR ZDARZENIOWY). Dokumentuje KAZDA zmiane w main_centrala.cpp
jako para (stary fragment -> nowy fragment); kazdy stary fragment musi wystapic DOKLADNIE raz.
Uzycie: zastosuj_zmiany.py <main_centrala-3.58.29.cpp> <wyjscie-3.58.30.cpp>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
assert 'static const char* FIRMWARE_VERSION = "v3.58.29";' in s, 'to nie jest plik 3.58.29'

def zamien(stary, nowy, ile=1):
    global s
    n = s.count(stary)
    if n != ile:
        sys.exit('BLAD: fragment wystepuje %d razy (oczekiwano %d):\n%s' % (n, ile, stary[:300]))
    s = s.replace(stary, nowy)

# ---------------------------------------------------------------- 1. naglowek + wersja
zamien('// FIRMWARE_VERSION v3.58.28 -> v3.58.29 (2026-12-01) — SERWA: ZAKRES ROBOCZY (100 % klapy = katMaxKlapy, 0 % syberka = katMinSyberka).\n',
'''// FIRMWARE_VERSION v3.58.29 -> v3.58.30 (2026-12-01) — SERWA: REGULATOR ZDARZENIOWY (co 1 min, przewidywanie, korekta czujnika).
//
// [v3.58.30 REGULATOR-ZDARZENIOWY] — 2026-12-01
// Cztery rundy symulacji (narzedzia/symulator-serw/eksploracja*.py, ~12 000 symulowanych
// dób) wskazały ten sam regulator: zamiast ruszać serwami tylko przy zmianie fazy pompy
// (co ~21 min, po fakcie), patrzeć co minutę na trend temperatury i ruszać WCZEŚNIEJ,
// ale nie częściej niż co kilkanaście minut. Decyzja użytkownika 01.12: „na razie
// programowo” (korekta czujnika w kodzie, bez przekładania czujnika).
//   - nowy parametr trybRegSerw (0/1, domyślnie 0 = DOKŁADNIE jak dotąd, NVS
//     "trybRegSerw"): 1 = regulator zdarzeniowy. Przy 0 nic się nie zmienia.
//   - regulator zdarzeniowy (zadanie regulatorZdarzeniowy(), co 5 s obserwacja pompy,
//     co 60 s krok): odczyt `ogrz` -> KOREKTA ARTEFAKTU czujnika (między impulsami
//     pompy woda w pionie stoi i stygnie, odczyt spada o 2–5 K; sterownik uczy się
//     tego skoku przy każdym włączeniu pompy i dodaje poprawkę rosnącą z czasem od
//     impulsu) -> filtr EMA 0,2 -> nachylenie z regresji po ostatnich 30 min ->
//     przewidywana T = T + nachylenie · wyprzedzenieServo -> jeśli przewidywana
//     > zadana + histereza: jeden krok zamykania (ten sam krok co w servo(): klapa,
//     potem syberek, ×mnożnik przy |odchyłce| > odchylTemp); < zadana − histereza:
//     jeden krok otwierania; po ruchu przerwa co najmniej minOdstepServo minut.
//   - nowe nastawy: wyprzedzenieServo (min, 0–120, domyślnie 30, NVS "wyprzServo"),
//     minOdstepServo (min, 1–60, domyślnie 15, NVS "minOdstepServo"); wszystkie trzy
//     ustawiane jak reszta nastaw serw (WWW pulpit/Ustawienia, /api/ustawienia-set,
//     Firebase "ustaw trybRegSerw 1"), w /api/ustawienia-get, /api/status, /piec/status
//     i logu nastaw; diagnostyka regulatora w /api/status ("zd": tkor, v, pred, d, ruchy)
//     i w Telegram /status.
//   - servo() (stary regulator) przy trybRegSerw=1 nie rusza serwami (jedno źródło
//     ruchów); krok serw wspólny: servoKrokAuto(). Bramki bez zmian: alarmy,
//     Rozpalanie, TrybSerwa==1 (AUTO), interlock klapa/syberek, zakres roboczy 3.58.29.
//   - czujnik: odczyt poza 0–100 °C pomijany; zadana < 20 °C = regulator nieustawiony
//     (nie rusza).
//   Nastawy z symulatora (eksploracja 4, model z impulsem pompy i artefaktem czujnika):
//   trybRegSerw 1, wyprzedzenieServo 30, minOdstepServo 15, histerServo 1, skokKlapy 33,
//   skokSyberka 10, odchylTemp 3, mnoznik 2, katMaxKlapy 36, katMinSyberka 45 —
//   kocioł ±1 K zamiast ±1,75 K (RMS 0,93 vs 1,75 przy tym samym modelu).
// Bez zmian: pompa, mieszadło, DHT22, LCD, Rozpalanie, alarmy.
//
// FIRMWARE_VERSION v3.58.28 -> v3.58.29 (2026-12-01) — SERWA: ZAKRES ROBOCZY (100 % klapy = katMaxKlapy, 0 % syberka = katMinSyberka).
''')
zamien('static const char* FIRMWARE_VERSION = "v3.58.29";', 'static const char* FIRMWARE_VERSION = "v3.58.30";')

# ---------------------------------------------------------------- 2. zmienne globalne
zamien('''byte temperatura_zadana_serwo = 0;
byte Histereza_Serwo = 0;
int licznikRuchuSerwa = 0;
''', '''byte temperatura_zadana_serwo = 0;
byte Histereza_Serwo = 0;
int licznikRuchuSerwa = 0;
// [v3.58.30 REGULATOR-ZDARZENIOWY] tryb regulatora AUTO i jego nastawy.
// trybRegSerw 0 = servo() przy zmianie fazy pompy (jak dotad), 1 = regulator
// zdarzeniowy co 1 min (regulatorZdarzeniowy()). Domyslne 0 = zero zmian.
byte trybRegSerw = 0;                                 // 0/1, NVS "trybRegSerw"
byte wyprzedzenieServo = 30;                          // min, 0-120, NVS "wyprzServo"
byte minOdstepServo = 15;                             // min, 1-60, NVS "minOdstepServo"
static const byte TRYB_REG_SERW_DOMYSLNY = 0;
static const byte WYPRZEDZENIE_SERVO_MAX = 120, WYPRZEDZENIE_SERVO_DOMYSLNE = 30;
static const byte MIN_ODSTEP_SERVO_MIN = 1, MIN_ODSTEP_SERVO_MAX = 60, MIN_ODSTEP_SERVO_DOMYSLNY = 15;
''')

# ---------------------------------------------------------------- 3. ustawParametrPieca
zamien('''  } else if (pole == "odchylTemp") {
    if (w < 1 || w > 50) { err = "odchylTemp poza zakresem 1-50"; return false; }
''', '''  } else if (pole == "trybRegSerw") {   // [v3.58.30 REGULATOR-ZDARZENIOWY]
    if (w != 0 && w != 1) { err = "trybRegSerw musi byc 0 lub 1"; return false; }
    trybRegSerw = w; config.putUChar("trybRegSerw", trybRegSerw);
  } else if (pole == "wyprzedzenieServo") {   // [v3.58.30]
    if (w < 0 || w > WYPRZEDZENIE_SERVO_MAX) { err = "wyprzedzenieServo poza zakresem 0-120"; return false; }
    wyprzedzenieServo = w; config.putUChar("wyprzServo", wyprzedzenieServo);
  } else if (pole == "minOdstepServo") {   // [v3.58.30]
    if (w < MIN_ODSTEP_SERVO_MIN || w > MIN_ODSTEP_SERVO_MAX) { err = "minOdstepServo poza zakresem 1-60"; return false; }
    minOdstepServo = w; config.putUChar("minOdstepServo", minOdstepServo);
  } else if (pole == "odchylTemp") {
    if (w < 1 || w > 50) { err = "odchylTemp poza zakresem 1-50"; return false; }
''')

# ---------------------------------------------------------------- 4. log nastaw, JSON x2
zamien('''  linia += " katMinSyberka=" + String(katMinSyberka);   // [v3.58.29]
''', '''  linia += " katMinSyberka=" + String(katMinSyberka);   // [v3.58.29]
  linia += " trybRegSerw=" + String(trybRegSerw);             // [v3.58.30]
  linia += " wyprzedzenieServo=" + String(wyprzedzenieServo); // [v3.58.30]
  linia += " minOdstepServo=" + String(minOdstepServo);       // [v3.58.30]
''')
zamien('''    json += ",\\"katMinSyberka\\":" + String(katMinSyberka);   // [v3.58.29]
''', '''    json += ",\\"katMinSyberka\\":" + String(katMinSyberka);   // [v3.58.29]
    json += ",\\"trybRegSerw\\":" + String(trybRegSerw);             // [v3.58.30]
    json += ",\\"wyprzedzenieServo\\":" + String(wyprzedzenieServo); // [v3.58.30]
    json += ",\\"minOdstepServo\\":" + String(minOdstepServo);       // [v3.58.30]
''')
zamien('''  ja("\\"katMinSyberka\\":" + String(katMinSyberka) + ",");   // [v3.58.29]
''', '''  ja("\\"katMinSyberka\\":" + String(katMinSyberka) + ",");   // [v3.58.29]
  ja("\\"trybRegSerw\\":" + String(trybRegSerw) + ",");             // [v3.58.30]
  ja("\\"wyprzedzenieServo\\":" + String(wyprzedzenieServo) + ",");  // [v3.58.30]
  ja("\\"minOdstepServo\\":" + String(minOdstepServo) + ",");        // [v3.58.30]
''')
# /api/status: diagnostyka regulatora
zamien('''  j += F("\\"t_ogrz_sr\\":"); j += String(temperaturaOgrzewaniaSrednia, 1); j += F(",");
''', '''  j += F("\\"t_ogrz_sr\\":"); j += String(temperaturaOgrzewaniaSrednia, 1); j += F(",");
  j += F("\\"zd\\":"); j += regulatorZdarzeniowyJson(); j += F(",");   // [v3.58.30] diagnostyka regulatora zdarzeniowego
''')

# ---------------------------------------------------------------- 5. NVS odczyt + clamp
zamien('''  katMinSyberka            = config.getUChar("katMinSyberka", KAT_MIN_SYBERKA_DOMYSLNY); // [v3.58.29]
''', '''  katMinSyberka            = config.getUChar("katMinSyberka", KAT_MIN_SYBERKA_DOMYSLNY); // [v3.58.29]
  trybRegSerw              = config.getUChar("trybRegSerw", TRYB_REG_SERW_DOMYSLNY);         // [v3.58.30]
  wyprzedzenieServo        = config.getUChar("wyprzServo", WYPRZEDZENIE_SERVO_DOMYSLNE);     // [v3.58.30]
  minOdstepServo           = config.getUChar("minOdstepServo", MIN_ODSTEP_SERVO_DOMYSLNY);   // [v3.58.30]
''')
zamien('''  if (katMinSyberka > KAT_MIN_SYBERKA_MAX) katMinSyberka = KAT_MIN_SYBERKA_DOMYSLNY;                                           // [v3.58.29]
''', '''  if (katMinSyberka > KAT_MIN_SYBERKA_MAX) katMinSyberka = KAT_MIN_SYBERKA_DOMYSLNY;                                           // [v3.58.29]
  if (trybRegSerw > 1) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;                                                                   // [v3.58.30]
  if (wyprzedzenieServo > WYPRZEDZENIE_SERVO_MAX) wyprzedzenieServo = WYPRZEDZENIE_SERVO_DOMYSLNE;                             // [v3.58.30]
  if (minOdstepServo < MIN_ODSTEP_SERVO_MIN || minOdstepServo > MIN_ODSTEP_SERVO_MAX) minOdstepServo = MIN_ODSTEP_SERVO_DOMYSLNY; // [v3.58.30]
''')

# ---------------------------------------------------------------- 6. WWW: stan, reguly, demo, formularze
zamien('''    katMaxKlapy: NaN, katMinSyberka: NaN, // [v3.58.29] zakres roboczy serw
''', '''    katMaxKlapy: NaN, katMinSyberka: NaN, // [v3.58.29] zakres roboczy serw
    trybRegSerw: NaN, wyprzedzenieServo: NaN, minOdstepServo: NaN, // [v3.58.30] regulator zdarzeniowy
''')
zamien('''      katMaxKlapy: [10, 180], katMinSyberka: [0, 80], // [v3.58.29]
''', '''      katMaxKlapy: [10, 180], katMinSyberka: [0, 80], // [v3.58.29]
      trybRegSerw: [0, 1], wyprzedzenieServo: [0, 120], minOdstepServo: [1, 60], // [v3.58.30]
''')
zamien('''      'katMaxKlapy', 'katMinSyberka', // [v3.58.29]
''', '''      'katMaxKlapy', 'katMinSyberka', // [v3.58.29]
      'trybRegSerw', 'wyprzedzenieServo', 'minOdstepServo', // [v3.58.30]
''')
zamien('''      katMaxKlapy: 180, katMinSyberka: 0,
      progAlarmTemp: 80,''', '''      katMaxKlapy: 180, katMinSyberka: 0,
      trybRegSerw: 0, wyprzedzenieServo: 30, minOdstepServo: 15,
      progAlarmTemp: 80,''')
zamien('''      b.appendChild(numInput('Mnożnik korekty', 'Mnożnik kroku przy dużym odchyleniu', 'mnoznik', 1, 10));
''', '''      b.appendChild(numInput('Mnożnik korekty', 'Mnożnik kroku przy dużym odchyleniu', 'mnoznik', 1, 10));
      b.appendChild(sectionHeader('Regulator zdarzeniowy (3.58.30)'));
      b.appendChild(numInput('Regulator', '0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minutę trend + przewidywanie, korekta czujnika na pionie', 'trybRegSerw', 0, 1));
      b.appendChild(numInput('Wyprzedzenie', 'min — o ile do przodu przewidywać temperaturę (0 = bez przewidywania, zalecane 30)', 'wyprzedzenieServo', 0, 120));
      b.appendChild(numInput('Minimalny odstęp ruchów', 'min — po ruchu serwa regulator czeka co najmniej tyle (zalecane 15)', 'minOdstepServo', 1, 60));
''')
zamien('''      + "<button class='ust-btn' onclick=\\"ustSet('mnoznik','dp-mnoznik')\\">Ustaw</button></div></div>",
    'Serwo'
  );''', '''      + "<button class='ust-btn' onclick=\\"ustSet('mnoznik','dp-mnoznik')\\">Ustaw</button></div></div>"
    + "<div class='ust-sekcja'>Regulator zdarzeniowy (3.58.30)</div>"
    + "<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = jak dawniej (przy pompie), 1 = zdarzeniowy co 1 min</div></div>"
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='1' id='dp-trybRegSerw'>"
      + "<button class='ust-btn' onclick=\\"ustSet('trybRegSerw','dp-trybRegSerw')\\">Ustaw</button></div></div>"
    + "<div class='row'><div><div class='row-label'>Wyprzedzenie</div><div class='row-desc'>min — przewidywanie temperatury (zalecane 30)</div></div>"
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='120' id='dp-wyprzedzenieServo'>"
      + "<button class='ust-btn' onclick=\\"ustSet('wyprzedzenieServo','dp-wyprzedzenieServo')\\">Ustaw</button></div></div>"
    + "<div class='row'><div><div class='row-label'>Minimalny odstęp ruchów</div><div class='row-desc'>min — przerwa po ruchu serwa (zalecane 15)</div></div>"
      + "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='1' max='60' id='dp-minOdstepServo'>"
      + "<button class='ust-btn' onclick=\\"ustSet('minOdstepServo','dp-minOdstepServo')\\">Ustaw</button></div></div>",
    'Serwo'
  );''')
zamien('''    dpUstawWartosci(d, ['tempZadServo','histerServo','katMaxKlapy','katMinSyberka','skokKlapy','skokSyberka','odchylTemp','mnoznik']);
''', '''    dpUstawWartosci(d, ['tempZadServo','histerServo','katMaxKlapy','katMinSyberka','skokKlapy','skokSyberka','odchylTemp','mnoznik','trybRegSerw','wyprzedzenieServo','minOdstepServo']);
''')
zamien('''     'tempZadServo','histerServo','katMaxKlapy','katMinSyberka','skokKlapy','skokSyberka','odchylTemp','mnoznik',
     'progAlarmTemp',''', '''     'tempZadServo','histerServo','katMaxKlapy','katMinSyberka','skokKlapy','skokSyberka','odchylTemp','mnoznik',
     'trybRegSerw','wyprzedzenieServo','minOdstepServo', // [v3.58.30]
     'progAlarmTemp',''')
# karta Ustawienia (HTML w C-stringu) — po wierszu "Mnoznik"
i = s.index("id='u-mnoznik'")
j = s.index('</div></div>"\n', i) + len('</div></div>"\n')
s = s[:j] + '''    "<div class='ust-sekcja'>Regulator zdarzeniowy (3.58.30)</div>"
    "<div class='row'><div><div class='row-label'>Regulator</div><div class='row-desc'>0 = ruch przy zmianie fazy pompy (jak dawniej), 1 = zdarzeniowy: co minute trend + przewidywanie, korekta czujnika</div></div>"
      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='1' id='u-trybRegSerw'>"
      "<button class='ust-btn' onclick=\\"ustSet('trybRegSerw','u-trybRegSerw')\\">Ustaw</button></div></div>"
    "<div class='row'><div><div class='row-label'>Wyprzedzenie</div><div class='row-desc'>min — o ile do przodu przewidywac temperature (zalecane 30)</div></div>"
      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='0' max='120' id='u-wyprzedzenieServo'>"
      "<button class='ust-btn' onclick=\\"ustSet('wyprzedzenieServo','u-wyprzedzenieServo')\\">Ustaw</button></div></div>"
    "<div class='row'><div><div class='row-label'>Minimalny odstep ruchow</div><div class='row-desc'>min — przerwa po ruchu serwa (zalecane 15)</div></div>"
      "<div style='display:flex;gap:8px'><input class='ust-inp' type='number' min='1' max='60' id='u-minOdstepServo'>"
      "<button class='ust-btn' onclick=\\"ustSet('minOdstepServo','u-minOdstepServo')\\">Ustaw</button></div></div>"
''' + s[j:]

# ---------------------------------------------------------------- 7. Telegram /status
zamien('''  s += F("🎛️ <b>Tryb pracy:</b> <b>"); s += trybSerwaTekst(TrybSerwa); s += F("</b>\\n");
  s += F("🚰 <b>Pompa C.O.:</b> ");''', '''  s += F("🎛️ <b>Tryb pracy:</b> <b>"); s += trybSerwaTekst(TrybSerwa); s += F("</b>\\n");
  s += regulatorZdarzeniowyTelegram();   // [v3.58.30]
  s += F("🚰 <b>Pompa C.O.:</b> ");''')

# ---------------------------------------------------------------- 8. servo(): wspolny krok + wylaczenie przy trybRegSerw=1
stary_servo_start = '''void servo() {
  // Alarmy bezpieczenstwa i wymuszenie Rozpalania maja pierwszenstwo nad AUTO.
  if (alarmBezpieczenstwaSerwaAktywny()) return;
  if (rozpalanieSerwaWymuszenieAktywne()) return;
  if (TrybSerwa != 1) return;  // AUTO dziala tylko gdy TrybSerwa==1; nie
                                // wolno nadpisywac RECZNY(2)/BEZPIECZNA(3)

  float progGorny = temperatura_zadana_serwo + Histereza_Serwo;
  float progDolny = temperatura_zadana_serwo - Histereza_Serwo;

  bool czyZamykac = (temperaturaOgrzewaniaSrednia > progGorny);
  bool czyOtwierac = (temperaturaOgrzewaniaSrednia < progDolny);
  // Po alarmie dymu w Rozpalaniu nie pozwol AUTO ponownie otworzyc klapy
  // do pelna; wymaga to kolejnego, jawnego klikniecia. Zamykanie dozwolone.
  if (rozpalanieSerwaBlokadaDymu && rozpalanieSerwaDostepne && czyOtwierac) return;
  if (!czyZamykac && !czyOtwierac) return;
'''
nowy_servo_start = '''void servo() {
  // Alarmy bezpieczenstwa i wymuszenie Rozpalania maja pierwszenstwo nad AUTO.
  if (alarmBezpieczenstwaSerwaAktywny()) return;
  if (rozpalanieSerwaWymuszenieAktywne()) return;
  if (TrybSerwa != 1) return;  // AUTO dziala tylko gdy TrybSerwa==1; nie
                                // wolno nadpisywac RECZNY(2)/BEZPIECZNA(3)
  // [v3.58.30 REGULATOR-ZDARZENIOWY] gdy wlaczony regulator zdarzeniowy, to
  // ON jest jedynym zrodlem ruchow AUTO (regulatorZdarzeniowy() co 1 min);
  // stary wyzwalacz "przy zmianie fazy pompy" nie rusza wtedy serwami.
  if (trybRegSerw == 1) return;

  float progGorny = temperatura_zadana_serwo + Histereza_Serwo;
  float progDolny = temperatura_zadana_serwo - Histereza_Serwo;

  bool czyZamykac = (temperaturaOgrzewaniaSrednia > progGorny);
  bool czyOtwierac = (temperaturaOgrzewaniaSrednia < progDolny);
  if (!czyZamykac && !czyOtwierac) return;
  servoKrokAuto(czyZamykac, abs(temperaturaOgrzewaniaSrednia - temperatura_zadana_serwo));
}

// [v3.58.30] JEDEN krok regulatora AUTO (klapa LUB syberek) — wspolny dla
// starego servo() i regulatora zdarzeniowego. Logika kroku, kolejnosc
// klapa->syberek / syberek->klapa, zakres roboczy 3.58.29, interlock i
// uzasadnienie "else if" z 21.4 — bez zmian wzgledem 3.58.29 (przeniesione
// 1:1 z servo()). Zwraca true, gdy zlecono ruch serwa.
static bool servoKrokAuto(bool czyZamykac, float odchylenie) {
  bool czyOtwierac = !czyZamykac;
  // Po alarmie dymu w Rozpalaniu nie pozwol AUTO ponownie otworzyc klapy
  // do pelna; wymaga to kolejnego, jawnego klikniecia. Zamykanie dozwolone.
  if (rozpalanieSerwaBlokadaDymu && rozpalanieSerwaDostepne && czyOtwierac) return false;
  bool zlecono = false;
'''
zamien(stary_servo_start, nowy_servo_start)
# wewnatrz dawnego servo(): odchylenie juz podane; przy kazdym zlecServoRuch ustaw zlecono
zamien('''  float odchylenie = abs(temperaturaOgrzewaniaSrednia - temperatura_zadana_serwo);
  int mn = (odchylenie > Odchyl_Temp) ? (int)Mnoznik : 1;
  int SkokSyberkaStopien = krokSyberkaStopnie(Skok_Syberka, mn);''', '''  int mn = (odchylenie > Odchyl_Temp) ? (int)Mnoznik : 1;
  int SkokSyberkaStopien = krokSyberkaStopnie(Skok_Syberka, mn);''')
zamien('''      int baza = min(pozycjaKlapa, kMax);
      int nowaPozycja = max(baza - SkokKlapyStopien, 0);
      zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, nowaPozycja, 0, 180, "pozKlapa");
    }''', '''      int baza = min(pozycjaKlapa, kMax);
      int nowaPozycja = max(baza - SkokKlapyStopien, 0);
      zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, nowaPozycja, 0, 180, "pozKlapa");
      zlecono = true;
    }''')
zamien('''      int nowaPozycja = max(pozycjaSyberek - SkokSyberkaStopien, sMin);
      zlecServoRuch(ruchSyberka, serwoSyberek, pozycjaSyberek, nowaPozycja, 0, 90, "pozSyberek");
    }''', '''      int nowaPozycja = max(pozycjaSyberek - SkokSyberkaStopien, sMin);
      zlecServoRuch(ruchSyberka, serwoSyberek, pozycjaSyberek, nowaPozycja, 0, 90, "pozSyberek");
      zlecono = true;
    }''')
zamien('''      int baza = max(pozycjaSyberek, sMin);
      int nowaPozycja = min(baza + SkokSyberkaStopien, 90);
      zlecServoRuch(ruchSyberka, serwoSyberek, pozycjaSyberek, nowaPozycja, 0, 90, "pozSyberek");
    }''', '''      int baza = max(pozycjaSyberek, sMin);
      int nowaPozycja = min(baza + SkokSyberkaStopien, 90);
      zlecServoRuch(ruchSyberka, serwoSyberek, pozycjaSyberek, nowaPozycja, 0, 90, "pozSyberek");
      zlecono = true;
    }''')
zamien('''      int nowaPozycja = min(pozycjaKlapa + SkokKlapyStopien, kMax);
      zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, nowaPozycja, 0, 180, "pozKlapa");
    }
  }
}
''', '''      int nowaPozycja = min(pozycjaKlapa + SkokKlapyStopien, kMax);
      zlecServoRuch(ruchKlapy, serwoKlapa, pozycjaKlapa, nowaPozycja, 0, 180, "pozKlapa");
      zlecono = true;
    }
  }
  return zlecono;
}

// ════════════════════════════════════════════════════════
// [v3.58.30] REGULATOR ZDARZENIOWY (trybRegSerw == 1)
// ════════════════════════════════════════════════════════
// Co 5 s: obserwacja pompy i czujnika (uczenie poprawki artefaktu).
// Co 60 s: korekta odczytu -> EMA -> nachylenie (regresja, 30 min) ->
// przewidywanie -> najwyzej JEDEN krok serwa (servoKrokAuto), nie czesciej
// niz co minOdstepServo minut.
//
// Artefakt czujnika `ogrz` (pion nad kotlem): miedzy impulsami pompy woda w
// rurze stoi i stygnie — odczyt opada o 2-5 K i wraca dopiero przy pracujacej
// pompie (noc 30.11->1.12). Regulator co minute na surowym odczycie widzialby
// "spadek 10 K/h" i otwieral klape bez powodu (symulacja: RMS 1,8 — gorzej niz
// stary). Korekta: T_kor = ogrz + D * (1 - exp(-tau/8 min)), tau = minuty od
// ostatniego swiezego odczytu (pompa pracuje >= 30 s). D uczone z kazdego
// wlaczenia pompy: skok = T_swiezy - T_ostatni_przed_impulsem, D <- EMA(0,1).
// Z poprawka RMS 0,93-0,99 wobec 0,78 dla czujnika idealnego (eksploracja 4).
static const uint8_t ZD_OKNO_MIN   = 30;    // okno regresji nachylenia [min]
static const float   ZD_ALPHA      = 0.2f;  // EMA skorygowanego odczytu
static const float   ZD_TAU_ART    = 8.0f;  // stala czasowa stygniecia czujnika [min]
static const float   ZD_UCZ        = 0.1f;  // tempo uczenia D
static const float   ZD_D_START    = 3.0f;  // K, poprawka startowa (obserwacja: 2-5 K)
static const float   ZD_D_MAX      = 8.0f;  // K, sufit poprawki
static const unsigned long ZD_SWIEZY_PO_MS = 30000UL;   // pompa pracuje >= 30 s -> odczyt swiezy
static const uint8_t ZD_TAU_MIN_DO_NAUKI = 10;          // uczymy D tylko po >= 10 min postoju pompy

struct RegulatorZdStan {
  float hist[ZD_OKNO_MIN + 1];   // ring: przefiltrowane odczyty, co 1 min
  uint8_t n = 0, head = 0;
  float Tf = NAN;                // EMA
  float v = 0.0f;                // nachylenie [K/h]
  float D = ZD_D_START;          // poprawka artefaktu [K]
  float Tkor = NAN, Tpred = NAN; // ostatni skorygowany odczyt / przewidywanie
  float tauMin = 0.0f;           // minuty od ostatniego swiezego odczytu
  float ostPrzedPompa = NAN;     // ostatni odczyt przy stojacej pompie
  bool pompaPrev = false, swiezy = false, uczylWImpulsie = false;
  unsigned long pompaOnMs = 0, swiezyMs = 0, ostMinutaMs = 0, ostRuchMs = 0;
  uint32_t ruchy = 0;            // licznik ruchow od startu
  int8_t ostKierunek = 0;        // +1 otwieranie, -1 zamykanie
};
static RegulatorZdStan zd;

static inline bool zdOdczytPoprawny(float T) { return (T > 0.0f && T <= 100.0f); }

// Nachylenie [K/h] z regresji liniowej po ringu (x = kolejne minuty).
static float zdNachylenie() {
  if (zd.n < 3) return 0.0f;
  float sx = 0, sy = 0, sxx = 0, sxy = 0;
  for (uint8_t i = 0; i < zd.n; i++) {
    uint8_t idx = (uint8_t)((zd.head + (ZD_OKNO_MIN + 1) - zd.n + i) % (ZD_OKNO_MIN + 1));
    float x = (float)i, y = zd.hist[idx];
    sx += x; sy += y; sxx += x * x; sxy += x * y;
  }
  float n = (float)zd.n;
  float mian = n * sxx - sx * sx;
  if (mian <= 0.0f) return 0.0f;
  return (n * sxy - sx * sy) / mian * 60.0f;
}

// Korekta artefaktu: ile K dodac do surowego odczytu po tauMin minutach od swiezego odczytu.
static inline float zdPoprawka(float tauMin, float D) {
  if (tauMin <= 1.0f) return 0.0f;                 // minute po impulsie woda jeszcze swieza
  return D * (1.0f - expf(-(tauMin - 1.0f) / ZD_TAU_ART));
}

void regulatorZdarzeniowy() {
  const unsigned long teraz = millis();
  const bool pompa = pompaJestWlaczona();
  const float Tsur = temperaturaOgrzewania;
  const bool odczytOk = zdOdczytPoprawny(Tsur);

  // --- co 5 s: pompa i swiezosc odczytu
  if (pompa && !zd.pompaPrev) { zd.pompaOnMs = teraz; zd.swiezy = false; zd.uczylWImpulsie = false; }
  if (pompa && (teraz - zd.pompaOnMs) >= ZD_SWIEZY_PO_MS && odczytOk) {
    if (!zd.uczylWImpulsie && !isnan(zd.ostPrzedPompa) && zd.tauMin >= ZD_TAU_MIN_DO_NAUKI) {
      float ksztalt = 1.0f - expf(-(zd.tauMin - 1.0f) / ZD_TAU_ART);
      if (ksztalt > 0.3f) {
        float Dnowe = (Tsur - zd.ostPrzedPompa) / ksztalt;
        if (Dnowe < 0.0f) Dnowe = 0.0f;
        if (Dnowe > ZD_D_MAX) Dnowe = ZD_D_MAX;
        zd.D = (1.0f - ZD_UCZ) * zd.D + ZD_UCZ * Dnowe;
        DLOGF(DC_SERVO, DL_INFO, "akcja=reg_zd zdarzenie=nauka_poprawki skok=%.2f tau=%.0f D=%.2f", (double)(Tsur - zd.ostPrzedPompa), (double)zd.tauMin, (double)zd.D);
      }
      zd.uczylWImpulsie = true;
    }
    zd.swiezy = true; zd.swiezyMs = teraz; zd.tauMin = 0.0f;
  }
  if (!pompa) {
    if (odczytOk) zd.ostPrzedPompa = Tsur;
    if (zd.swiezy) zd.swiezy = false;
  }
  if (!zd.swiezy && zd.swiezyMs != 0) zd.tauMin = (float)(teraz - zd.swiezyMs) / 60000.0f;
  zd.pompaPrev = pompa;

  // --- co 60 s: krok regulatora
  if (zd.ostMinutaMs != 0 && (teraz - zd.ostMinutaMs) < 60000UL) return;
  zd.ostMinutaMs = teraz;
  if (trybRegSerw != 1) {            // regulator wylaczony — stan czysty na wypadek wlaczenia
    zd.n = 0; zd.head = 0; zd.Tf = NAN; zd.v = 0.0f; zd.Tkor = NAN; zd.Tpred = NAN;
    return;
  }
  if (!odczytOk) return;             // blad czujnika (-1 / >100): ta minuta bez pomiaru i bez ruchu

  float Tk = Tsur + (zd.swiezy ? 0.0f : zdPoprawka(zd.tauMin, zd.D));
  zd.Tkor = Tk;
  zd.Tf = isnan(zd.Tf) ? Tk : (ZD_ALPHA * Tk + (1.0f - ZD_ALPHA) * zd.Tf);
  zd.hist[zd.head] = zd.Tf;
  zd.head = (uint8_t)((zd.head + 1) % (ZD_OKNO_MIN + 1));
  if (zd.n < ZD_OKNO_MIN + 1) zd.n++;
  zd.v = zdNachylenie();
  zd.Tpred = zd.Tf + zd.v * (float)wyprzedzenieServo / 60.0f;

  // bramki jak w servo()
  if (alarmBezpieczenstwaSerwaAktywny()) return;
  if (rozpalanieSerwaWymuszenieAktywne()) return;
  if (TrybSerwa != 1) return;
  if (temperatura_zadana_serwo < 20) return;   // zadana nieustawiona (domyslne 0) — nie regulujemy

  float e = zd.Tpred - (float)temperatura_zadana_serwo;
  bool zam = (e > (float)Histereza_Serwo);
  bool otw = (e < -(float)Histereza_Serwo);
  if (!zam && !otw) return;
  if (zd.ostRuchMs != 0 && (teraz - zd.ostRuchMs) < (unsigned long)minOdstepServo * 60000UL) return;
  if (servoKrokAuto(zam, fabsf(e))) {
    zd.ostRuchMs = teraz; zd.ruchy++; zd.ostKierunek = zam ? -1 : 1;
    zapiszLog(String(F("tag=SERWO-ZD lvl=INFO zdarzenie=ruch kierunek=")) + (zam ? "zamknij" : "otworz") +
              " ogrz=" + String(Tsur, 1) + " tkor=" + String(Tk, 1) + " tf=" + String(zd.Tf, 1) +
              " v=" + String(zd.v, 2) + " pred=" + String(zd.Tpred, 1) + " zad=" + String(temperatura_zadana_serwo) +
              " D=" + String(zd.D, 2) + " tau=" + String(zd.tauMin, 0) + " klapa=" + String(pozycjaKlapa) +
              " syberek=" + String(pozycjaSyberek) + " ruchy=" + String(zd.ruchy));
  }
}

// Diagnostyka do /api/status ("zd": {...}).
String regulatorZdarzeniowyJson() {
  String j; j.reserve(160);
  j += F("{\\"tryb\\":"); j += String(trybRegSerw);
  j += F(",\\"tkor\\":"); j += isnan(zd.Tkor) ? String("null") : String(zd.Tkor, 1);
  j += F(",\\"tf\\":"); j += isnan(zd.Tf) ? String("null") : String(zd.Tf, 1);
  j += F(",\\"v\\":"); j += String(zd.v, 2);
  j += F(",\\"pred\\":"); j += isnan(zd.Tpred) ? String("null") : String(zd.Tpred, 1);
  j += F(",\\"d\\":"); j += String(zd.D, 2);
  j += F(",\\"tau\\":"); j += String(zd.tauMin, 0);
  j += F(",\\"n\\":"); j += String(zd.n);
  j += F(",\\"ruchy\\":"); j += String(zd.ruchy);
  j += F(",\\"ost_ruch_min\\":"); j += zd.ostRuchMs ? String((millis() - zd.ostRuchMs) / 60000UL) : String("null");
  j += F("}");
  return j;
}

// Linia do Telegram /status.
String regulatorZdarzeniowyTelegram() {
  String s; s.reserve(200);
  if (trybRegSerw != 1) { s += F("🧭 <b>Regulator:</b> przy zmianie fazy pompy (jak dawniej)\\n"); return s; }
  s += F("🧭 <b>Regulator:</b> zdarzeniowy — ");
  if (isnan(zd.Tpred)) { s += F("rozruch\\n"); return s; }
  s += F("skoryg. "); s += String(zd.Tkor, 1); s += F("°C, trend "); if (zd.v >= 0) s += '+'; s += String(zd.v, 1);
  s += F(" K/h, za "); s += String(wyprzedzenieServo); s += F(" min "); s += String(zd.Tpred, 1);
  s += F("°C, poprawka "); s += String(zd.D, 1); s += F(" K, ruchów "); s += String(zd.ruchy); s += F("\\n");
  return s;
}
''')
# prototypy (servoKrokAuto uzywana w servo() przed definicja; JSON/Telegram uzywane wczesniej w pliku)
zamien('''void zadanieObslugaPompy();
void servo();
''', '''void zadanieObslugaPompy();
void servo();
static bool servoKrokAuto(bool czyZamykac, float odchylenie);   // [v3.58.30]
void regulatorZdarzeniowy();                                    // [v3.58.30]
String regulatorZdarzeniowyJson();                              // [v3.58.30]
String regulatorZdarzeniowyTelegram();                          // [v3.58.30]
''')

# ---------------------------------------------------------------- 9. harmonogram
zamien('''  dodajZadanie(servo_manual,           500);   // RECZNY(2)/BEZPIECZNA(3), z alarmem i Rozpalaniem jako wyzszym priorytetem
''', '''  dodajZadanie(servo_manual,           500);   // RECZNY(2)/BEZPIECZNA(3), z alarmem i Rozpalaniem jako wyzszym priorytetem
  dodajZadanie(regulatorZdarzeniowy,  5000);   // [v3.58.30] AUTO zdarzeniowe: obserwacja pompy co 5 s, krok co 60 s (aktywne tylko przy trybRegSerw==1)
''')

open(dst, 'w', encoding='utf-8').write(s)
print('zapisano', dst)
