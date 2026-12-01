#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator zmian 3.58.31 -> 3.58.32 (TELEGRAM: nastawy PRZYCISKAMI -/+ zamiast wpisywania /ustaw).
Kazda zmiana jako para (stary fragment -> nowy fragment); kazdy stary fragment musi wystapic DOKLADNIE raz.
Uzycie: zastosuj_zmiany.py <main_centrala-3.58.31.cpp> <wyjscie-3.58.32.cpp>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
assert 'static const char* FIRMWARE_VERSION = "v3.58.31";' in s, 'to nie jest plik 3.58.31'

def zamien(stary, nowy, ile=1):
    global s
    n = s.count(stary)
    if n != ile:
        sys.exit('BLAD: fragment wystepuje %d razy (oczekiwano %d):\n%s' % (n, ile, stary[:300]))
    s = s.replace(stary, nowy)

# ---------------------------------------------------------------- 1. naglowek + wersja
zamien('// FIRMWARE_VERSION v3.58.30 -> v3.58.31 (2026-12-01) — TELEGRAM: nastawy zdalnie (/ustaw, /nastawy, /regulator, przyciski), linia regulatora w /status.\n',
'''// FIRMWARE_VERSION v3.58.31 -> v3.58.32 (2026-12-01) — TELEGRAM: nastawy PRZYCISKAMI − / + (bez wpisywania /ustaw).
//
// [v3.58.32 TELEGRAM-PRZYCISKI] — 2026-12-01
// Użytkownik: „w Telegramie chcę mieć przycisk, a nie z palca pisać komendy”. 3.58.31 dała /ustaw
// (tekst) — teraz każda nastawa ma wiersz przycisków [−krok] [nazwa: wartość] [+krok].
//   - /nastawy (i przycisk „📋 Nastawy” w „Tryb Serwa” / „Sterowanie”) wysyła raport nastaw
//     Z KLAWIATURĄ: strona 1 „regulator i temperatury” (regulator WŁ/WYŁ, zadana ±1, histereza ±1,
//     wyprzedzenie ±5, odstęp ruchów ±5, odchylenie ±1, mnożnik ±1, próg alarmu ±5),
//     strona 2 „kąty, skoki, pompa” (kąt klapy max ±3, kąt syberka min ±5, skok klapy ±3,
//     skok syberka ±2, min T trociniaka ±1, wybór pompy Trociniak/Kopciuch/Auto).
//   - przycisk −/+ niesie GOTOWĄ wartość docelową: callback „ust_<pole>_<wartość>”
//     (tgParsujUstawPrzycisk(): tylko [A-Za-z0-9] w polu, tylko cyfry w wartości) -> ta sama
//     kolejka i ten sam kod co /ustaw (TG_USTAW_BTN -> wykonajKomendePanelu("ustaw …") ->
//     ustawParametrPieca(): wspólna walidacja zakresów + zapis NVS). Po wykonaniu centrala
//     odsyła menu jeszcze raz z nagłówkiem „✅ Ustawiono …” / „❌ Odrzucone …” i świeżymi
//     wartościami, więc można klikać dalej. Środkowy przycisk wiersza = odśwież.
//   - wartości −/+ są przycinane do zakresu pola (na granicy przycisk ustawia tę samą wartość).
//   - nowe wpisy kolejki: TG_USTAW_BTN, TG_NAST_MENU_REG, TG_NAST_MENU_KAT; callbacki nast_reg,
//     nast_kat, ust_*. Komendy tekstowe z 3.58.31 (/ustaw, /nastawy, /regulator) działają jak dotąd.
// Bez zmian: regulator, serwa, pompa, WWW, Firebase, LAN API, alarmy, ustawParametrPieca().
//
// FIRMWARE_VERSION v3.58.30 -> v3.58.31 (2026-12-01) — TELEGRAM: nastawy zdalnie (/ustaw, /nastawy, /regulator, przyciski), linia regulatora w /status.
''')
zamien('static const char* FIRMWARE_VERSION = "v3.58.31";', 'static const char* FIRMWARE_VERSION = "v3.58.32";')

# ---------------------------------------------------------------- 2. enum kolejki TG
zamien('''  TG_REG_ZD_WYL,           // [v3.58.31] przycisk: regulator jak dawniej (ustaw trybRegSerw 0)
''', '''  TG_REG_ZD_WYL,           // [v3.58.31] przycisk: regulator jak dawniej (ustaw trybRegSerw 0)
  TG_USTAW_BTN,            // [v3.58.32] przycisk -/+ (ust_<pole>_<wartosc> w tgQueuedUstaw) — jak TG_USTAW, ale odpowiedzia jest odswiezone menu nastaw
  TG_NAST_MENU_REG,        // [v3.58.32] menu nastaw, strona 1: regulator i temperatury
  TG_NAST_MENU_KAT,        // [v3.58.32] menu nastaw, strona 2: katy, skoki, pompa
''')

# ---------------------------------------------------------------- 3. prototyp menu nastaw
zamien('''bool   sendTelegramTrybMenu();
''', '''bool   sendTelegramTrybMenu();
bool   sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek = String());   // [v3.58.32] 1 = regulator/temperatury, 2 = katy/skoki/pompa
''')

# ---------------------------------------------------------------- 4. raport nastaw: ostatnia linia (podpowiedz przyciskow)
zamien('''  s += F("\\nZmiana: /ustaw pole wartość — np. /ustaw trybRegSerw 1");
  return s;
}
''', '''  s += F("\\nPrzyciski − / + zmieniają nastawę o jeden krok (zapis od razu). Środek wiersza = odśwież. Ręcznie: /ustaw pole wartość, np. /ustaw trybRegSerw 1");   // [v3.58.32]
  return s;
}
''')

# ---------------------------------------------------------------- 5. przyciski "Nastawy" w menu Sterowanie i Tryb Serwa
zamien('''  kb += F("[{\\"text\\":\\"📐 Tryb Serwa\\",\\"callback_data\\":\\"tryb_menu\\"},");
  kb += F("{\\"text\\":\\"🚪 Klapa / Syberek\\",\\"callback_data\\":\\"serwa\\"}],");
''', '''  kb += F("[{\\"text\\":\\"📐 Tryb Serwa\\",\\"callback_data\\":\\"tryb_menu\\"},");
  kb += F("{\\"text\\":\\"🚪 Klapa / Syberek\\",\\"callback_data\\":\\"serwa\\"}],");
  kb += F("[{\\"text\\":\\"🧰 Nastawy − / + (regulator, temperatury, kąty)\\",\\"callback_data\\":\\"nastawy\\"}],");   // [v3.58.32]
''')
zamien('''  kb += F("[{\\"text\\":\\"📋 Nastawy serw i regulatora\\",\\"callback_data\\":\\"nastawy\\"}],");
  kb += F("[{\\"text\\":\\"« Wróć do menu\\",\\"callback_data\\":\\"menu\\"}]");
  kb += F("]}");

  return sendTelegramMessage(txt, kb);
}
''', '''  kb += F("[{\\"text\\":\\"🧰 Nastawy − / + (zadana, wyprzedzenie, odstęp, kąty…)\\",\\"callback_data\\":\\"nastawy\\"}],");   // [v3.58.32]
  kb += F("[{\\"text\\":\\"« Wróć do menu\\",\\"callback_data\\":\\"menu\\"}]");
  kb += F("]}");

  return sendTelegramMessage(txt, kb);
}

// --- TELEGRAM - menu nastaw z przyciskami -/+ ---
// [v3.58.32] Jeden wiersz klawiatury: [-krok] [etykieta: wartosc jedn] [+krok]. Przyciski -/+ niosa
// GOTOWA wartosc docelowa (callback "ust_<pole>_<wartosc>"), przycieta do zakresu pola; srodkowy
// przycisk odswieza menu (callback `odswiez`). Wartosc i tak przechodzi przez ustawParametrPieca().
static void tgWierszPM(String& kb, const char* etykieta, const char* pole, int cur, int krok, int lo, int hi, const char* jedn, const char* odswiez) {
  int m = cur - krok; if (m < lo) m = lo;
  int p = cur + krok; if (p > hi) p = hi;
  kb += F("[{\\"text\\":\\"-"); kb += String(krok); kb += F("\\",\\"callback_data\\":\\"ust_"); kb += pole; kb += '_'; kb += String(m); kb += F("\\"},");
  kb += F("{\\"text\\":\\""); kb += etykieta; kb += F(": "); kb += String(cur); kb += jedn; kb += F("\\",\\"callback_data\\":\\""); kb += odswiez; kb += F("\\"},");
  kb += F("{\\"text\\":\\"+"); kb += String(krok); kb += F("\\",\\"callback_data\\":\\"ust_"); kb += pole; kb += '_'; kb += String(p); kb += F("\\"}],");
}

// [v3.58.32] Na ktorej stronie menu nastaw jest dane pole (po nastawie z przycisku odsylamy te sama strone).
static uint8_t tgMenuNastawDlaPola(const String& pole) {
  if (pole == "katMaxKlapy" || pole == "katMinSyberka" || pole == "skokKlapy" || pole == "skokSyberka" ||
      pole == "tempMinTrociniak" || pole == "wybor") return 2;
  return 1;
}

// [v3.58.32] Raport nastaw (buildTelegramNastawyReport) + klawiatura -/+. ktore: 1 = regulator i temperatury,
// 2 = katy, skoki, pompa. naglowek: np. "✅ Ustawiono ..." po nastawie z przycisku.
bool sendTelegramNastawyMenu(uint8_t ktore, const String& naglowek) {
  String txt = naglowek;
  txt += buildTelegramNastawyReport();

  String kb;
  kb.reserve(2400);
  kb += F("{\\"inline_keyboard\\":[");
  if (ktore == 2) {
    tgWierszPM(kb, "📐 kąt klapy max",   "katMaxKlapy",      katMaxKlapy,      3, 10, 180, "°",    "nast_kat");
    tgWierszPM(kb, "📐 kąt syberka min", "katMinSyberka",    katMinSyberka,    5, 0,  80,  "°",    "nast_kat");
    tgWierszPM(kb, "👣 skok klapy",      "skokKlapy",        Skok_Klapy,       3, 1,  100, " %",   "nast_kat");
    tgWierszPM(kb, "👣 skok syberka",    "skokSyberka",      Skok_Syberka,     2, 1,  100, " %",   "nast_kat");
    tgWierszPM(kb, "🪵 min T trociniak", "tempMinTrociniak", tempMinTrociniak, 1, 20, 60,  " °C",  "nast_kat");
    kb += F("[{\\"text\\":\\""); kb += (Wybor == 1) ? "✅ " : "🚰 "; kb += F("Trociniak\\",\\"callback_data\\":\\"ust_wybor_1\\"},");
    kb += F("{\\"text\\":\\"");  kb += (Wybor == 2) ? "✅ " : "🚰 "; kb += F("Kopciuch\\",\\"callback_data\\":\\"ust_wybor_2\\"},");
    kb += F("{\\"text\\":\\"");  kb += (Wybor == 3) ? "✅ " : "🚰 "; kb += F("Auto\\",\\"callback_data\\":\\"ust_wybor_3\\"}],");
    kb += F("[{\\"text\\":\\"🧭 Regulator i temperatury »\\",\\"callback_data\\":\\"nast_reg\\"}],");
  } else {
    if (trybRegSerw == 1) kb += F("[{\\"text\\":\\"🧭 Regulator: ZDARZENIOWY ✅ (wyłącz → jak dawniej)\\",\\"callback_data\\":\\"ust_trybRegSerw_0\\"}],");
    else                  kb += F("[{\\"text\\":\\"🧭 Regulator: jak dawniej (włącz ZDARZENIOWY)\\",\\"callback_data\\":\\"ust_trybRegSerw_1\\"}],");
    tgWierszPM(kb, "🎯 zadana",          "tempZadServo",      temperatura_zadana_serwo, 1, 0, 100, " °C",  "nast_reg");
    tgWierszPM(kb, "↕ histereza",        "histerServo",       Histereza_Serwo,          1, 0, 50,  " °C",  "nast_reg");
    tgWierszPM(kb, "⏩ wyprzedzenie",     "wyprzedzenieServo", wyprzedzenieServo,        5, 0, 120, " min", "nast_reg");
    tgWierszPM(kb, "⏱ odstęp ruchów",    "minOdstepServo",    minOdstepServo,           5, 1, 60,  " min", "nast_reg");
    tgWierszPM(kb, "⚡ odchylenie",       "odchylTemp",        Odchyl_Temp,              1, 1, 50,  " °C",  "nast_reg");
    tgWierszPM(kb, "✖ mnożnik",          "mnoznik",           Mnoznik,                  1, 1, 10,  "",     "nast_reg");
    tgWierszPM(kb, "🚨 próg alarmu",     "progAlarmTemp",     progAlarmowyTemperatury,  5, 0, 100, " °C",  "nast_reg");
    kb += F("[{\\"text\\":\\"📐 Kąty, skoki, pompa »\\",\\"callback_data\\":\\"nast_kat\\"}],");
  }
  kb += F("[{\\"text\\":\\"« Tryb Serwa\\",\\"callback_data\\":\\"tryb_menu\\"},{\\"text\\":\\"« Menu\\",\\"callback_data\\":\\"menu\\"}]");
  kb += F("]}");

  return sendTelegramMessage(txt, kb);
}
''')

# ---------------------------------------------------------------- 6. parser callbacku ust_<pole>_<wartosc> (przed pollTelegramCommands)
zamien('''static String tgQueuedUstaw = "";   // [v3.58.31] argumenty /ustaw ("pole wartosc"), wykonywane w tgTaskFn (TG_USTAW)
''', '''static String tgQueuedUstaw = "";   // [v3.58.31] argumenty /ustaw ("pole wartosc"), wykonywane w tgTaskFn (TG_USTAW)

// [v3.58.32] Callback przycisku -/+ "ust_<pole>_<wartosc>" -> "pole wartosc" (do tgQueuedUstaw).
// Pole: 1-24 znakow [A-Za-z0-9]; wartosc: 1-4 cyfry. Cokolwiek innego -> false (przycisk ignorowany).
static bool tgParsujUstawPrzycisk(const String& cbData, String& out) {
  if (!cbData.startsWith("ust_")) return false;
  String r = cbData.substring(4);
  int us = r.lastIndexOf('_');
  if (us <= 0 || us >= (int)r.length() - 1) return false;
  String pole = r.substring(0, us);
  String wart = r.substring(us + 1);
  if (pole.length() > 24 || wart.length() > 4) return false;
  for (size_t i = 0; i < pole.length(); ++i) {
    char c = pole[i];
    if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9'))) return false;
  }
  for (size_t i = 0; i < wart.length(); ++i) {
    if (wart[i] < '0' || wart[i] > '9') return false;
  }
  out = pole + " " + wart;
  return true;
}
''')

# ---------------------------------------------------------------- 7. callbacki
zamien('''        else if (cbData == "nastawy")          doKolejki = TG_NASTAWY;        // [v3.58.31]
''', '''        else if (cbData == "nastawy")          doKolejki = TG_NASTAWY;        // [v3.58.31]
        else if (cbData == "nast_reg")         doKolejki = TG_NAST_MENU_REG;  // [v3.58.32]
        else if (cbData == "nast_kat")         doKolejki = TG_NAST_MENU_KAT;  // [v3.58.32]
        else if (cbData.startsWith("ust_")) {                                 // [v3.58.32] przycisk -/+ : ust_<pole>_<wartosc>
          if (tgParsujUstawPrzycisk(cbData, tgQueuedUstaw)) doKolejki = TG_USTAW_BTN;
        }
''')

# ---------------------------------------------------------------- 8. tgTaskFn: case TG_USTAW (+ TG_USTAW_BTN) i menu nastaw
zamien('''          case TG_USTAW:
          case TG_REG_ZD_WL:
          case TG_REG_ZD_WYL: {
            String arg = (tgCmd == TG_USTAW) ? tgQueuedUstaw : (tgCmd == TG_REG_ZD_WL) ? String("trybRegSerw 1") : String("trybRegSerw 0");
''', '''          case TG_USTAW:
          case TG_USTAW_BTN:       // [v3.58.32] przycisk -/+ : to samo, ale odpowiedzia jest odswiezone menu nastaw
          case TG_REG_ZD_WL:
          case TG_REG_ZD_WYL: {
            String arg = (tgCmd == TG_USTAW || tgCmd == TG_USTAW_BTN) ? tgQueuedUstaw : (tgCmd == TG_REG_ZD_WL) ? String("trybRegSerw 1") : String("trybRegSerw 0");
''')
zamien('''            String odp;
            if (okU) {
              odp = F("✅ Ustawiono <b>"); odp += pole; odp += F("</b> = <b>"); odp += wart; odp += F("</b>\\n");
              odp += regulatorZdarzeniowyTelegram();
              if (pole == "trybRegSerw") odp += (wart == "1") ? F("Serwami prowadzi teraz regulator zdarzeniowy (3.58.30).") : F("Serwa wróciły do sterowania przy zmianie fazy pompy (jak dawniej).");
            } else {
              odp = F("❌ Odrzucone: "); odp += bladU.length() ? bladU : String(F("nieznane pole albo zła wartość")); odp += F("\\nPola i zakresy: /nastawy");
            }
            sendTelegramMessage(odp);
            break;
          }

          case TG_NASTAWY:
            sendTelegramMessage(buildTelegramNastawyReport());   // [v3.58.31]
            break;
''', '''            String odp;
            if (okU) {
              odp = F("✅ Ustawiono <b>"); odp += pole; odp += F("</b> = <b>"); odp += wart; odp += F("</b>\\n");
            } else {
              odp = F("❌ Odrzucone: "); odp += bladU.length() ? bladU : String(F("nieznane pole albo zła wartość")); odp += F("\\n");
            }
            if (tgCmd == TG_USTAW_BTN) {
              // [v3.58.32] nastawa z przycisku: odsylamy te sama strone menu ze swiezymi wartosciami (mozna klikac dalej)
              odp += F("\\n");
              sendTelegramNastawyMenu(tgMenuNastawDlaPola(pole), odp);
              break;
            }
            if (okU) {
              odp += regulatorZdarzeniowyTelegram();
              if (pole == "trybRegSerw") odp += (wart == "1") ? F("Serwami prowadzi teraz regulator zdarzeniowy (3.58.30).") : F("Serwa wróciły do sterowania przy zmianie fazy pompy (jak dawniej).");
            } else {
              odp += F("Pola i zakresy: /nastawy");
            }
            sendTelegramMessage(odp);
            break;
          }

          case TG_NASTAWY:
          case TG_NAST_MENU_REG:
            sendTelegramNastawyMenu(1);   // [v3.58.32] raport nastaw + przyciski -/+ (strona 1: regulator i temperatury)
            break;

          case TG_NAST_MENU_KAT:
            sendTelegramNastawyMenu(2);   // [v3.58.32] strona 2: katy, skoki, pompa
            break;
''')

open(dst, 'w', encoding='utf-8').write(s)
print('OK: zapisano', dst)
