#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator zmian 3.58.30 -> 3.58.31 (TELEGRAM: /ustaw, /nastawy, /regulator, przyciski regulatora, linia w /status).
Kazda zmiana jako para (stary fragment -> nowy fragment); kazdy stary fragment musi wystapic DOKLADNIE raz.
Uzycie: zastosuj_zmiany.py <main_centrala-3.58.30.cpp> <wyjscie-3.58.31.cpp>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
assert 'static const char* FIRMWARE_VERSION = "v3.58.30";' in s, 'to nie jest plik 3.58.30'

def zamien(stary, nowy, ile=1):
    global s
    n = s.count(stary)
    if n != ile:
        sys.exit('BLAD: fragment wystepuje %d razy (oczekiwano %d):\n%s' % (n, ile, stary[:300]))
    s = s.replace(stary, nowy)

# ---------------------------------------------------------------- 1. naglowek + wersja
zamien('// FIRMWARE_VERSION v3.58.29 -> v3.58.30 (2026-12-01) — SERWA: REGULATOR ZDARZENIOWY (co 1 min, przewidywanie, korekta czujnika).\n',
'''// FIRMWARE_VERSION v3.58.30 -> v3.58.31 (2026-12-01) — TELEGRAM: nastawy zdalnie (/ustaw, /nastawy, /regulator, przyciski), linia regulatora w /status.
//
// [v3.58.31 TELEGRAM-NASTAWY] — 2026-12-01
// Użytkownik jest poza domem i musi móc włączyć regulator zdarzeniowy oraz sprawdzić nastawy
// bez WWW w LAN. Dotąd Telegram miał tylko komendy odczytowe/serwisowe, a linia „Regulator”
// była wyłącznie w raporcie serw (nie w /status) — 3.58.30 obiecywała ją w /status.
//   - /status: dodana linia „🧭 Regulator: …” (ta sama, co w raporcie Serwa).
//   - /ustaw pole wartość — DOKŁADNIE ta sama ścieżka co komenda Firebase „ustaw …”
//     (wykonajKomendePanelu() -> ustawParametrPieca(): wspólna walidacja zakresów i zapis NVS),
//     wykonywana w tgTaskFn (ten sam kontekst, co komendy Firebase/LAN). Odpowiedź:
//     „✅ Ustawiono pole = w” + linia regulatora albo „❌ Odrzucone: powód”.
//   - /nastawy — raport wszystkich nastaw serw/regulatora/pompy/alarmu z nazwami pól
//     do /ustaw; /regulator — sam stan regulatora; /regulator 1|0 — skrót /ustaw trybRegSerw.
//   - podmenu „📐 Tryb Serwa”: przyciski „🧭 Regulator zdarzeniowy WŁ” / „jak dawniej (WYŁ)”
//     i „📋 Nastawy serw” (callback reg_zd_wl / reg_zd_wyl / nastawy).
//   - tekst komendy /ustaw trafia do tgQueuedUstaw (wzorzec tgQueuedText z /fbprov) i jest
//     wykonywany z kolejki tgCmdQueue (TG_USTAW / TG_NASTAWY / TG_REG_ZD_WL / TG_REG_ZD_WYL).
// Bez zmian: regulator, serwa, pompa, WWW, Firebase, LAN API, alarmy.
//
// FIRMWARE_VERSION v3.58.29 -> v3.58.30 (2026-12-01) — SERWA: REGULATOR ZDARZENIOWY (co 1 min, przewidywanie, korekta czujnika).
''')
zamien('static const char* FIRMWARE_VERSION = "v3.58.30";', 'static const char* FIRMWARE_VERSION = "v3.58.31";')

# ---------------------------------------------------------------- 2. enum kolejki TG
zamien('''  TG_TRYB_AUTO,
  TG_TRYB_RECZNY,
  TG_TRYB_BEZPIECZNY,
''', '''  TG_TRYB_AUTO,
  TG_TRYB_RECZNY,
  TG_TRYB_BEZPIECZNY,
  TG_USTAW,                // [v3.58.31] /ustaw pole wartosc (tekst w tgQueuedUstaw) — ta sama sciezka co Firebase "ustaw"
  TG_NASTAWY,              // [v3.58.31] /nastawy — raport nastaw serw/regulatora/pompy/alarmu
  TG_REG_ZD_WL,            // [v3.58.31] przycisk: regulator zdarzeniowy WL (ustaw trybRegSerw 1)
  TG_REG_ZD_WYL,           // [v3.58.31] przycisk: regulator jak dawniej (ustaw trybRegSerw 0)
''')

# ---------------------------------------------------------------- 3. prototyp raportu nastaw
zamien('''String regulatorZdarzeniowyTelegram();                          // [v3.58.30]
''', '''String regulatorZdarzeniowyTelegram();                          // [v3.58.30]
String buildTelegramNastawyReport();                            // [v3.58.31]
''')

# ---------------------------------------------------------------- 4. bufor tekstu /ustaw
zamien('static String tgQueuedText = "";', '''static String tgQueuedText = "";
static String tgQueuedUstaw = "";   // [v3.58.31] argumenty /ustaw ("pole wartosc"), wykonywane w tgTaskFn (TG_USTAW)''')

# ---------------------------------------------------------------- 5. callbacki przyciskow
zamien('''        else if (cbData == "tryb_bezpieczny")  doKolejki = TG_TRYB_BEZPIECZNY;
''', '''        else if (cbData == "tryb_bezpieczny")  doKolejki = TG_TRYB_BEZPIECZNY;
        else if (cbData == "reg_zd_wl")        doKolejki = TG_REG_ZD_WL;      // [v3.58.31]
        else if (cbData == "reg_zd_wyl")       doKolejki = TG_REG_ZD_WYL;     // [v3.58.31]
        else if (cbData == "nastawy")          doKolejki = TG_NASTAWY;        // [v3.58.31]
''')

# ---------------------------------------------------------------- 6. komendy tekstowe
zamien('''        } else if (cmd == "/version") {
          sendTelegramMessage("Obecna wersja: " + String(FIRMWARE_VERSION));
''', '''        } else if (cmd == "/version") {
          sendTelegramMessage("Obecna wersja: " + String(FIRMWARE_VERSION));
        } else if (cmd == "/ustaw" || cmd.startsWith("/ustaw ")) {
          // [v3.58.31] Nastawa przez Telegram — wykonanie w tgTaskFn (TG_USTAW), ta sama
          // sciezka co Firebase "ustaw pole wartosc" (wykonajKomendePanelu -> ustawParametrPieca).
          tgQueuedUstaw = (cmd.length() > 7) ? cmd.substring(7) : String("");
          tgKolejkujAlboOdpowiedzBledem(TG_USTAW);
        } else if (cmd == "/nastawy") {
          tgKolejkujAlboOdpowiedzBledem(TG_NASTAWY);           // [v3.58.31]
        } else if (cmd == "/regulator") {
          sendTelegramMessage(regulatorZdarzeniowyTelegram() + F("Zmiana: /regulator 1 (zdarzeniowy) albo /regulator 0 (jak dawniej). Wszystkie nastawy: /nastawy"));   // [v3.58.31]
        } else if (cmd == "/regulator 1" || cmd == "/regulator 0") {
          tgKolejkujAlboOdpowiedzBledem(cmd.endsWith("1") ? TG_REG_ZD_WL : TG_REG_ZD_WYL);   // [v3.58.31]
''')

# ---------------------------------------------------------------- 7. podmenu Tryb Serwa: przyciski regulatora + nastawy
zamien('''  txt += F("📐 <b>Tryb Pracy Serwomechanizmów</b>\\nAktualny tryb: <b>");
  txt += trybSerwaTekst(TrybSerwa);
  txt += F("</b>\\n\\nWybierz nowy tryb:");
''', '''  txt += F("📐 <b>Tryb Pracy Serwomechanizmów</b>\\nAktualny tryb: <b>");
  txt += trybSerwaTekst(TrybSerwa);
  txt += F("</b>\\n");
  txt += regulatorZdarzeniowyTelegram();   // [v3.58.31]
  txt += F("\\nWybierz nowy tryb:");
''')
zamien('''  kb += F("[{\\"text\\":\\"🔴 Bezpieczna pozycja (0°/90°)\\",\\"callback_data\\":\\"tryb_bezpieczny\\"}],");
  kb += F("[{\\"text\\":\\"« Wróć do menu\\",\\"callback_data\\":\\"menu\\"}]");
''', '''  kb += F("[{\\"text\\":\\"🔴 Bezpieczna pozycja (0°/90°)\\",\\"callback_data\\":\\"tryb_bezpieczny\\"}],");
  // [v3.58.31] regulator zdarzeniowy (3.58.30) + raport nastaw
  if (trybRegSerw == 1) kb += F("[{\\"text\\":\\"🧭 Regulator: ZDARZENIOWY ✅ (wyłącz → jak dawniej)\\",\\"callback_data\\":\\"reg_zd_wyl\\"}],");
  else                  kb += F("[{\\"text\\":\\"🧭 Regulator: jak dawniej (włącz ZDARZENIOWY)\\",\\"callback_data\\":\\"reg_zd_wl\\"}],");
  kb += F("[{\\"text\\":\\"📋 Nastawy serw i regulatora\\",\\"callback_data\\":\\"nastawy\\"}],");
  kb += F("[{\\"text\\":\\"« Wróć do menu\\",\\"callback_data\\":\\"menu\\"}]");
''')

# ---------------------------------------------------------------- 8. /status: linia regulatora
zamien('''  s += F(" • 🎛️ Tryb serw: <b>"); s += trybSerwaTekst(TrybSerwa); s += F("</b>\\n");
  if (czujnikDymuWlaczonyTemperaturowo || czyAlarmAktywny) {
''', '''  s += F(" • 🎛️ Tryb serw: <b>"); s += trybSerwaTekst(TrybSerwa); s += F("</b>\\n");
  s += F(" • "); s += regulatorZdarzeniowyTelegram();   // [v3.58.31] ta sama linia co w raporcie Serwa
  if (czujnikDymuWlaczonyTemperaturowo || czyAlarmAktywny) {
''')

# ---------------------------------------------------------------- 9. raport nastaw (definicja za raportem serw)
zamien('''  s += regulatorZdarzeniowyTelegram();   // [v3.58.30]
  s += F("🚰 <b>Pompa C.O.:</b> ");
  s += pompaJestWlaczona() ? F("<b>🟢 ZALACZONA</b>") : F("<b>⚪ WYLACZONA</b>");
  return s;
}
''', '''  s += regulatorZdarzeniowyTelegram();   // [v3.58.30]
  s += F("🚰 <b>Pompa C.O.:</b> ");
  s += pompaJestWlaczona() ? F("<b>🟢 ZALACZONA</b>") : F("<b>⚪ WYLACZONA</b>");
  return s;
}

// --- TELEGRAM - [v3.58.31] raport nastaw serw/regulatora/pompy/alarmu (komenda /nastawy, przycisk "Nastawy") ---
// Nazwy pol = dokladnie te, ktore przyjmuje /ustaw (= ustawParametrPieca()).
String buildTelegramNastawyReport() {
  String s;
  s.reserve(900);
  s += F("🧰 <b>NASTAWY SERW I REGULATORA</b>\\n");
  s += F("━━━━━━━━━━━━━━━━━━━━\\n");
  s += F("🎯 tempZadServo: <b>"); s += String(temperatura_zadana_serwo); s += F(" °C</b> | histerServo: <b>"); s += String(Histereza_Serwo); s += F(" °C</b>\\n");
  s += F("📐 katMaxKlapy: <b>"); s += String(katMaxKlapy); s += F("°</b> | katMinSyberka: <b>"); s += String(katMinSyberka); s += F("°</b>\\n");
  s += F("👣 skokKlapy: <b>"); s += String(Skok_Klapy); s += F(" %</b> | skokSyberka: <b>"); s += String(Skok_Syberka); s += F(" %</b>\\n");
  s += F("⚡ odchylTemp: <b>"); s += String(Odchyl_Temp); s += F(" °C</b> | mnoznik: <b>"); s += String(Mnoznik); s += F("</b>\\n");
  s += F("🧭 trybRegSerw: <b>"); s += String(trybRegSerw); s += (trybRegSerw == 1) ? F("</b> (zdarzeniowy)") : F("</b> (jak dawniej)");
  s += F(" | wyprzedzenieServo: <b>"); s += String(wyprzedzenieServo); s += F(" min</b> | minOdstepServo: <b>"); s += String(minOdstepServo); s += F(" min</b>\\n");
  s += regulatorZdarzeniowyTelegram();
  s += F("📐 Serwa teraz: klapa <b>"); s += String(pozycjaKlapa); s += F("°</b>, syberek <b>"); s += String(pozycjaSyberek); s += F("°</b>, tryb <b>"); s += trybSerwaTekst(TrybSerwa); s += F("</b>\\n");
  s += F("🚰 wybor: <b>"); s += String(Wybor); s += (Wybor == 1) ? F("</b> (Trociniak)") : (Wybor == 2) ? F("</b> (Kopciuch)") : F("</b> (Auto)");
  s += F(" | tempMinTrociniak: <b>"); s += String(tempMinTrociniak); s += F(" °C</b>\\n");
  s += F("🚨 progAlarmTemp: <b>"); s += String(progAlarmowyTemperatury); s += F(" °C</b>\\n");
  s += F("\\nZmiana: /ustaw pole wartość — np. /ustaw trybRegSerw 1");
  return s;
}
''')

# ---------------------------------------------------------------- 10. tgTaskFn: wykonanie
zamien('''          case TG_TRYB_MENU:
            sendTelegramTrybMenu();
            break;
''', '''          case TG_TRYB_MENU:
            sendTelegramTrybMenu();
            break;

          // [v3.58.31] /ustaw pole wartosc — ta sama sciezka co Firebase "ustaw" (wykonajKomendePanelu
          // -> ustawParametrPieca): wspolna walidacja zakresow, zapis NVS, log "tag=FB akcja=ustaw".
          // Wykonywane tutaj (tgTaskFn), czyli w tym samym kontekscie co komendy Firebase i LAN.
          case TG_USTAW:
          case TG_REG_ZD_WL:
          case TG_REG_ZD_WYL: {
            String arg = (tgCmd == TG_USTAW) ? tgQueuedUstaw : (tgCmd == TG_REG_ZD_WL) ? String("trybRegSerw 1") : String("trybRegSerw 0");
            arg.trim();
            int sp = arg.indexOf(' ');
            if (arg.length() == 0 || sp <= 0) {
              sendTelegramMessage(F("Użycie: /ustaw pole wartość — np. /ustaw trybRegSerw 1\\nLista pól i obecne wartości: /nastawy"));
              break;
            }
            String pole = arg.substring(0, sp); pole.trim();
            String wart = arg.substring(sp + 1); wart.trim();
            // echo bez znakow HTML (parse_mode=HTML)
            pole.replace("<", ""); pole.replace(">", ""); pole.replace("&", "");
            wart.replace("<", ""); wart.replace(">", ""); wart.replace("&", "");
            bool okU = true; String bladU;
            wykonajKomendePanelu(String("ustaw ") + pole + " " + wart, okU, bladU);
            zapiszLog(String(F("tag=TG akcja=ustaw pole=")) + pole + " wartosc=" + wart + (okU ? " wynik=ok" : (" wynik=odrzucone powod=" + bladU)));
            String odp;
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
''')

open(dst, 'w', encoding='utf-8').write(s)
print('zapisano', dst)
