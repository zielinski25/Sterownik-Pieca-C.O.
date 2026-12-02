#!/usr/bin/env python3
# Zmiany v3.58.35 -> v3.58.36 (dziennik nastaw w Firebase + potwierdzenie zmiany trybu regulatora w Telegramie)
"""Generator 3.58.35 -> 3.58.36 (DZIENNIK NASTAW W FIREBASE + potwierdzenie zmiany trybu regulatora w Telegramie).
Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.35> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz."""
import sys, pathlib
src, dst = sys.argv[1], sys.argv[2]
s = pathlib.Path(src).read_text(encoding="utf-8")
if 'static const char* FIRMWARE_VERSION = "v3.58.35";' not in s: sys.exit('to nie jest 3.58.35')
n0 = len(s)

def rep(old, new, count=1):
    global s
    c = s.count(old)
    assert c == count, f"oczekiwano {count} wystapien, jest {c}: {old[:70]!r}"
    s = s.replace(old, new)

# ── 1. naglowek + wersja ───────────────────────────────────────────────
HDR = """// FIRMWARE_VERSION v3.58.35 -> v3.58.36 (2026-12-02) — DZIENNIK NASTAW W FIREBASE + POTWIERDZENIE ZMIANY TRYBU REGULATORA.
//
// [v3.58.36 DZIENNIK-NASTAW-FIREBASE] — 2026-12-02
// Powod: incydent 02.12 05:21 — przypadkowe klikniecie w Telegramie (/nastawy, strona 1: pelnoszeroki cykliczny
// przycisk „Regulator…” tuz pod wierszem „mnoznik −/+”) wylaczylo regulator (trybRegSerw 0) bez zadnego
// potwierdzenia ani ostrzezenia; Firebase nie trzymal historii nastaw, wiec z aplikacji nie dalo sie tego ustalic.
//   - Firebase: kazda UDANA zmiana w ustawParametrPieca() (WWW, LAN, aplikacja przez /piec/cmd, Telegram) trafia do
//     kolejki RAM (16 wpisow) i jest wysylana z tgTaskFn (Core 0, ta sama bramka co sendStatusToFirebase()) pod
//     /piec/ustawienia_log/<RRRR-MM-DD>/<GG-MM-SS>-<pole> = {ts, pole, wartosc, zrodlo, fw} (~90 B/wpis).
//     zrodlo: "www" (LAN /api/ustawienia-set), "lan" (/api/lan/cmd), "app" (Firebase /piec/cmd), "tg" (Telegram).
//     /log_ustawien.txt na centrali zostaje bez zmian. Brak sieci: wpisy czekaja w kolejce (najstarszy nadpisywany).
//   - Telegram: przyciski bezposrednio przelaczajace tryb regulatora (cykliczny w /nastawy, reg_zd_wl/reg_zd_wyl
//     i „PI” w menu Tryb Serwa) ZASTAPIONE jednym „🧭 Regulator: <tryb> — zmien tryb…”, ktory otwiera osobne menu
//     wyboru 0/1/2 (+ Anuluj). Wybor 0 (wylaczenie) wymaga jeszcze TAK/NIE. Stare przyciski w starych
//     wiadomosciach (ust_trybRegSerw_0, reg_zd_wyl) tez prowadza przez potwierdzenie.
//   - Telegram: osobne, glosne ostrzezenie przy KAZDEJ zmianie trybu regulatora z DOWOLNEGO zrodla
//     („⚠️ REGULATOR SERW WYLACZONY” przy 0, „ℹ️ Regulator: …” przy 1/2) — porownanie poprzedniej wartosci
//     w tgTaskFn (jak alarmy), nie z Core 1.
//   - aplikacja Android 0.31.126: potwierdzenie przed zmiana trybu regulatora + lista „Dziennik nastaw” z tego wezla.
// Bez zmian: regulatory (0/1/2), serwa, pompa, alarmy, spool, rekord telemetrii, status, /ustaw.
//
"""
rep("// FIRMWARE_VERSION v3.58.34 -> v3.58.35 (2026-12-02)", HDR + "// FIRMWARE_VERSION v3.58.34 -> v3.58.35 (2026-12-02)")
rep('static const char* FIRMWARE_VERSION = "v3.58.35";', 'static const char* FIRMWARE_VERSION = "v3.58.36";')

# ── 2. enum kolejki Telegram ──────────────────────────────────────────
rep("""  TG_NAST_MENU_KAT,        // [v3.58.32] menu nastaw, strona 2: katy, skoki, pompa
""", """  TG_NAST_MENU_KAT,        // [v3.58.32] menu nastaw, strona 2: katy, skoki, pompa
  TG_REG_MENU,             // [v3.58.36] menu wyboru trybu regulatora (0/1/2 + Anuluj) — zamiast bezposrednich przyciskow
  TG_REG_WYL_CONFIRM,      // [v3.58.36] pytanie TAK/NIE przed wylaczeniem regulatora (trybRegSerw 0)
""")

# ── 3. AsyncResult dla dziennika nastaw ───────────────────────────────
rep("""AsyncResult         g_fbAckResult;    // SET /piec/ack
""", """AsyncResult         g_fbAckResult;    // SET /piec/ack
AsyncResult         g_fbUstLogResult; // [v3.58.36] SET /piec/ustawienia_log/... (dziennik nastaw)
""")

# ── 4. kolejka zmian nastaw (przed ustawParametrPieca) ───────────────
KOLEJKA = r'''//=========================
// [v3.58.36 DZIENNIK-NASTAW-FIREBASE] Kolejka zmian nastaw -> Firebase
//=========================
// Kazda UDANA zmiana w ustawParametrPieca() (z WWW, LAN, aplikacji przez
// /piec/cmd albo z Telegramu) trafia do malej kolejki w RAM. tgTaskFn (Core 0,
// ten sam kontekst co sendStatusToFirebase()) wysyla po jednym wpisie na
// iteracje pod /piec/ustawienia_log/<RRRR-MM-DD>/<GG-MM-SS>-<pole> =
// {ts, pole, wartosc, zrodlo, fw}. Dzieki temu historia nastaw jest widoczna
// z aplikacji i z eksportu bazy, a nie tylko w /log_ustawien.txt na centrali.
// Kolejka jest tylko buforem: przy braku sieci wpisy czekaja (max 16, potem
// najstarszy jest nadpisywany i liczony w g_ustLogFbPominiete). Dostep z obu
// rdzeni (AsyncWebServer / tgTaskFn) — stad portMUX jak przy g_zdBocznyMux.
#define UST_LOG_FB_MAX 16
struct UstLogFbWpis {
  uint32_t ts;        // unix UTC (0 = czas nieznany w chwili zmiany)
  uint32_t ms;        // millis() w chwili zmiany (klucz zapasowy, gdy brak czasu)
  char data[11];      // "RRRR-MM-DD" albo "" gdy czas nieznany
  char godz[9];       // "GG-MM-SS"
  char pole[25];
  char zrodlo[6];     // "www" | "lan" | "app" | "tg" | "?"
  long wartosc;
};
static UstLogFbWpis g_ustLogFb[UST_LOG_FB_MAX];
static uint8_t  g_ustLogFbHead = 0, g_ustLogFbCount = 0;
static uint32_t g_ustLogFbPominiete = 0;   // nadpisane przez pelna kolejke (brak sieci)
static uint32_t g_ustLogFbWyslane = 0;
static portMUX_TYPE g_ustLogFbMux = portMUX_INITIALIZER_UNLOCKED;
// Zrodlo biezacej zmiany — ustawia wywolujacy tuz przed ustawParametrPieca()
// / wykonajKomendePanelu("ustaw ..."). Domyslnie "www" (endpoint LAN ustawia
// je i tak jawnie). Wyscig miedzy rdzeniami jest mozliwy tylko teoretycznie
// (dwie zmiany nastaw w tej samej milisekundzie z dwoch zrodel) i kosztuje
// co najwyzej zla etykiete zrodla w jednym wpisie.
static char g_ustawZrodlo[6] = "www";
void ustawZrodloUstawien(const char* z) {
  strncpy(g_ustawZrodlo, z ? z : "?", sizeof(g_ustawZrodlo) - 1);
  g_ustawZrodlo[sizeof(g_ustawZrodlo) - 1] = 0;
}
const char* ostatnieZrodloUstawien() { return g_ustawZrodlo; }
DateTime pobierzCzas();                                         // definicja nizej (DATA I CZAS)
static uint32_t dataLokalnaNaUnixUtc(const DateTime &localTime); // definicja nizej

static void ustLogFbDodaj(const String& pole, long w) {
  UstLogFbWpis e{};
  e.ms = millis();
  e.wartosc = w;
  strncpy(e.pole, pole.c_str(), sizeof(e.pole) - 1);
  strncpy(e.zrodlo, g_ustawZrodlo, sizeof(e.zrodlo) - 1);
  DateTime now = pobierzCzas();
  if (now.year() > 2000) {   // ten sam prog "czas znany" co formatujZnacznikCzasu()
    snprintf(e.data, sizeof(e.data), "%04u-%02u-%02u", (unsigned)now.year() % 10000u, (unsigned)now.month() % 100u, (unsigned)now.day() % 100u);
    snprintf(e.godz, sizeof(e.godz), "%02u-%02u-%02u", (unsigned)now.hour() % 100u, (unsigned)now.minute() % 100u, (unsigned)now.second() % 100u);
    e.ts = dataLokalnaNaUnixUtc(now);
  }
  portENTER_CRITICAL(&g_ustLogFbMux);
  uint8_t idx;
  if (g_ustLogFbCount >= UST_LOG_FB_MAX) {       // pelna: nadpisz najstarszy
    idx = g_ustLogFbHead;
    g_ustLogFbHead = (uint8_t)((g_ustLogFbHead + 1) % UST_LOG_FB_MAX);
    g_ustLogFbPominiete++;
  } else {
    idx = (uint8_t)((g_ustLogFbHead + g_ustLogFbCount) % UST_LOG_FB_MAX);
    g_ustLogFbCount++;
  }
  g_ustLogFb[idx] = e;
  portEXIT_CRITICAL(&g_ustLogFbMux);
}
static bool ustLogFbPodejrzyj(UstLogFbWpis& out) {
  bool jest = false;
  portENTER_CRITICAL(&g_ustLogFbMux);
  if (g_ustLogFbCount > 0) { out = g_ustLogFb[g_ustLogFbHead]; jest = true; }
  portEXIT_CRITICAL(&g_ustLogFbMux);
  return jest;
}
static void ustLogFbZdejmij() {
  portENTER_CRITICAL(&g_ustLogFbMux);
  if (g_ustLogFbCount > 0) { g_ustLogFbHead = (uint8_t)((g_ustLogFbHead + 1) % UST_LOG_FB_MAX); g_ustLogFbCount--; }
  portEXIT_CRITICAL(&g_ustLogFbMux);
}
uint8_t ustLogFbOczekuje() { return g_ustLogFbCount; }

'''
rep("""// ktory wczesniej byl budowany bezposrednio w handlerze AsyncWebServer).
//=========================
bool ustawParametrPieca(const String& pole, long w, String& err) {""",
"""// ktory wczesniej byl budowany bezposrednio w handlerze AsyncWebServer).
//=========================
""" + KOLEJKA + """bool ustawParametrPieca(const String& pole, long w, String& err) {""")

rep("""  if (pole != "rozpalanie") {
    zapiszLogUstawien("ZMIANA pole=" + pole + " wartosc=" + String(w));
  }
  return true;
}""", """  if (pole != "rozpalanie") {
    zapiszLogUstawien("ZMIANA pole=" + pole + " wartosc=" + String(w));
    ustLogFbDodaj(pole, w);   // [v3.58.36] dziennik nastaw -> Firebase (wysylka z tgTaskFn)
  }
  return true;
}""")

# ── 5. zrodlo zmiany w 4 miejscach ────────────────────────────────────
rep("""    bool ok = ustawParametrPieca(pole, w, err);

    if (ok) {""", """    ustawZrodloUstawien("www");   // [v3.58.36] dziennik nastaw: zrodlo
    bool ok = ustawParametrPieca(pole, w, err);

    if (ok) {""")
rep("""    bool wynikOk = true;
    String wynikBlad;
    wykonajKomendePanelu(cmd, wynikOk, wynikBlad);
    lastFirebaseCmdOk = wynikOk;""", """    bool wynikOk = true;
    String wynikBlad;
    ustawZrodloUstawien("app");   // [v3.58.36] dziennik nastaw: zrodlo (aplikacja / WWW zdalne przez /piec/cmd)
    wykonajKomendePanelu(cmd, wynikOk, wynikBlad);
    lastFirebaseCmdOk = wynikOk;""")
rep("""  bool ok = true;
  String blad;
  wykonajKomendePanelu(cmd, ok, blad);
  if (!ok && blad.length() == 0) blad = "blad";""", """  bool ok = true;
  String blad;
  ustawZrodloUstawien("lan");   // [v3.58.36] dziennik nastaw: zrodlo
  wykonajKomendePanelu(cmd, ok, blad);
  if (!ok && blad.length() == 0) blad = "blad";""")
rep("""            bool okU = true; String bladU;
            wykonajKomendePanelu(String("ustaw ") + pole + " " + wart, okU, bladU);""",
"""            bool okU = true; String bladU;
            ustawZrodloUstawien("tg");   // [v3.58.36] dziennik nastaw: zrodlo
            wykonajKomendePanelu(String("ustaw ") + pole + " " + wart, okU, bladU);""")

# ── 6. wysylka do Firebase (po fbSendCommandAck) ──────────────────────
WYS = r'''
// [v3.58.36 DZIENNIK-NASTAW-FIREBASE] Jeden wpis z kolejki zmian nastaw ->
// /piec/ustawienia_log/<RRRR-MM-DD>/<GG-MM-SS>-<pole>. Wolane TYLKO z tgTaskFn
// (Core 0), za ta sama bramka TG_ITER_HAS_BUDGET/fbBlockedThisIter co
// sendStatusToFirebase()/checkFirebaseCommands(). Wzorzec 1:1 fbSendCommandAck():
// maly set<object_t>, limit 4 s, przy bledzie fbAppReady=false + FB_NET_FAIL()
// (wpis ZOSTAJE w kolejce i pojdzie przy nastepnej probie).
// Zwraca true, gdy nic nie bylo do wyslania albo wyslano; false przy bledzie.
bool fbWyslijLogUstawien() {
  UstLogFbWpis e;
  if (!ustLogFbPodejrzyj(e)) return true;
  if (!fbAppReady || !fbApp.ready()) {
    fbInitialize();
    if (!fbAppReady) return false;
  }
  if (fbLoopWorkerZajety() || fbNetCircuitOpen) return false;

  char path[96];
  if (e.data[0]) snprintf(path, sizeof(path), "/piec/ustawienia_log/%s/%s-%s", e.data, e.godz, e.pole);
  else           snprintf(path, sizeof(path), "/piec/ustawienia_log/bez-czasu/%lu-%s", (unsigned long)e.ms, e.pole);

  String json;
  json.reserve(160);
  json += "{\"ts\":";          json += String((unsigned long)e.ts);
  json += ",\"pole\":\"";      json += fbJsonEscape(String(e.pole));
  json += "\",\"wartosc\":";   json += String(e.wartosc);
  json += ",\"zrodlo\":\"";    json += fbJsonEscape(String(e.zrodlo));
  json += "\",\"fw\":\"";      json += FIRMWARE_VERSION;
  json += "\"}";

  object_t dane(json.c_str());
  g_fbUstLogResult = AsyncResult{};
  AsyncResult& wynik = g_fbUstLogResult;
  unsigned long t0 = millis();
  fbSSLClient.setHandshakeTimeout(8);
  serwisujTWDTJesliZarejestrowany();
  fbDatabase.set<object_t>(fbAsyncClient, path, dane, wynik);
  fbCzekajNaWynikZLimitem(wynik, 4000UL);

  if (wynik.isError() || !wynik.isResult()) {
    char _buf[224];
    snprintf(_buf, sizeof(_buf), "tag=FB-USTLOG lvl=ERR zdarzenie=%s blad=\"%s\" t=%lums pole=%s czeka=%u",
             wynik.isError() ? "error" : "timeout",
             wynik.isError() ? wynik.error().message().c_str() : "",
             (unsigned long)(millis() - t0), e.pole, (unsigned)g_ustLogFbCount);
    zapiszLog(String(_buf));
    fbAppReady = false;
    fbFirebaseSocketStopSafe();
    FB_NET_FAIL();
    return false;
  }
  ustLogFbZdejmij();
  g_ustLogFbWyslane++;
  DLOGF(DC_FIREBASE, DL_INFO, "FB-USTLOG zdarzenie=ok t=%lums pole=%s wartosc=%ld zrodlo=%s czeka=%u",
        (unsigned long)(millis() - t0), e.pole, e.wartosc, e.zrodlo, (unsigned)g_ustLogFbCount);
  FB_NET_SUCCESS();
  return true;
}
'''
rep("""  DLOGF(DC_FIREBASE, DL_INFO, "FB-ACK zdarzenie=ok t=%lums cmdId=%s ok=%d",
                (unsigned long)(millis() - _fbAckT), cmdId.c_str(), ok ? 1 : 0);
  FB_NET_SUCCESS();
  return true;
}
""", """  DLOGF(DC_FIREBASE, DL_INFO, "FB-ACK zdarzenie=ok t=%lums cmdId=%s ok=%d",
                (unsigned long)(millis() - _fbAckT), cmdId.c_str(), ok ? 1 : 0);
  FB_NET_SUCCESS();
  return true;
}
""" + WYS)

# ── 7. wywolanie w tgTaskFn (po checkFirebaseCommands) ────────────────
rep("""      if (!fbAppReady) fbBlockedThisIter = true;
    }
    // [DIAG-POLICY] Remote diagnostics ma najnizszy priorytet.""",
"""      if (!fbAppReady) fbBlockedThisIter = true;
    }
    // [v3.58.36 DZIENNIK-NASTAW-FIREBASE] jeden wpis kolejki zmian nastaw na iteracje,
    // ta sama bramka co wyzej; przy pustej kolejce fbWyslijLogUstawien() wraca od razu.
    if (ustLogFbOczekuje() > 0 && TG_ITER_HAS_BUDGET(tgIterStartMs) && !fbBlockedThisIter) {
      fbWyslijLogUstawien();
      if (!fbAppReady) fbBlockedThisIter = true;
    }
    // [DIAG-POLICY] Remote diagnostics ma najnizszy priorytet.""")

# ── 8. ostrzezenie Telegram przy zmianie trybu regulatora ─────────────
rep("""bool poprzedniAlarmCOTg    = false;
bool poprzedniAlarmPanelTg = false;
byte poprzedniAlarmDymTg   = 0;
""", """bool poprzedniAlarmCOTg    = false;
bool poprzedniAlarmPanelTg = false;
byte poprzedniAlarmDymTg   = 0;
byte poprzedniTrybRegSerwTg = 255;   // [v3.58.36] 255 = jeszcze nie zainicjowane (pierwsza iteracja tylko zapamietuje)
""")
rep("""    if (alarmOgrzewanieWlaczone != poprzedniAlarmCOTg) {
      String trescAlarmCO = alarmOgrzewanieWlaczone""",
"""    // [v3.58.36] Glosne ostrzezenie przy KAZDEJ zmianie trybu regulatora serw, z DOWOLNEGO
    // zrodla (Telegram, aplikacja, WWW, LAN). Incydent 02.12 05:21: przypadkowe klikniecie
    // w /nastawy wylaczylo regulator i przez 4 godziny nikt o tym nie wiedzial. Ten sam
    // wzorzec co alarmy nizej: porownanie z poprzednia wartoscia tutaj, na Core 0.
    if (poprzedniTrybRegSerwTg == 255) {
      poprzedniTrybRegSerwTg = trybRegSerw;
    } else if (trybRegSerw != poprzedniTrybRegSerwTg) {
      String t;
      t.reserve(260);
      if (trybRegSerw == 0)      t += F("⚠️ <b>REGULATOR SERW WYŁĄCZONY</b> — serwa znów ruszają tylko przy zmianie fazy pompy (jak dawniej).\\nJeśli to pomyłka: /nastawy → „zmień tryb regulatora…”.");
      else if (trybRegSerw == 1) t += F("ℹ️ Regulator serw: <b>ZDARZENIOWY</b> (tryb 1).");
      else                       t += F("ℹ️ Regulator serw: <b>PI NA POWIETRZU</b> (tryb 2).");
      t += F("\\nByło: "); t += String((int)poprzedniTrybRegSerwTg);
      t += F(" → jest: "); t += String((int)trybRegSerw);
      t += F(", źródło: "); t += ostatnieZrodloUstawien();
      sendTelegramMessage(t);
      zapiszLog(String(F("tag=TG akcja=powiadom_tryb_reg bylo=")) + String((int)poprzedniTrybRegSerwTg) + " jest=" + String((int)trybRegSerw) + " zrodlo=" + ostatnieZrodloUstawien());
      poprzedniTrybRegSerwTg = trybRegSerw;
    }
    if (alarmOgrzewanieWlaczone != poprzedniAlarmCOTg) {
      String trescAlarmCO = alarmOgrzewanieWlaczone""")

# ── 9. menu Telegram: Tryb Serwa ──────────────────────────────────────
rep("""  // [v3.58.31] regulator zdarzeniowy (3.58.30) + raport nastaw
  if (trybRegSerw == 1)      kb += F("[{\\"text\\":\\"🧭 Regulator: ZDARZENIOWY ✅ (wyłącz → jak dawniej)\\",\\"callback_data\\":\\"reg_zd_wyl\\"}],");
  else if (trybRegSerw == 2) kb += F("[{\\"text\\":\\"🧭 Regulator: PI NA POWIETRZU ✅ (→ zdarzeniowy)\\",\\"callback_data\\":\\"reg_zd_wl\\"}],");   // [v3.58.34]
  else                       kb += F("[{\\"text\\":\\"🧭 Regulator: jak dawniej (włącz ZDARZENIOWY)\\",\\"callback_data\\":\\"reg_zd_wl\\"}],");
  if (trybRegSerw != 2)      kb += F("[{\\"text\\":\\"🧪 Regulator PI na powietrzu (3.58.34)\\",\\"callback_data\\":\\"ust_trybRegSerw_2\\"}],");   // [v3.58.34]
""", """  // [v3.58.36] zamiast bezposrednich przelacznikow — jeden przycisk otwierajacy menu wyboru trybu (z potwierdzeniem)
  kb += tgPrzyciskZmienTrybRegulatora();
""")

# ── 10. menu Telegram: /nastawy strona 1 ──────────────────────────────
rep("""    // [v3.58.34] przycisk cykliczny 0 → 1 → 2 → 0
    if (trybRegSerw == 1)      kb += F("[{\\"text\\":\\"🧭 Regulator: ZDARZENIOWY ✅ (→ PI na powietrzu)\\",\\"callback_data\\":\\"ust_trybRegSerw_2\\"}],");
    else if (trybRegSerw == 2) kb += F("[{\\"text\\":\\"🧭 Regulator: PI NA POWIETRZU ✅ (→ jak dawniej)\\",\\"callback_data\\":\\"ust_trybRegSerw_0\\"}],");
    else                       kb += F("[{\\"text\\":\\"🧭 Regulator: jak dawniej (→ ZDARZENIOWY)\\",\\"callback_data\\":\\"ust_trybRegSerw_1\\"}],");
""", """    // [v3.58.36] BYLO: przycisk cykliczny 0 → 1 → 2 → 0 (jedno klikniecie zmienialo tryb — incydent 02.12 05:21).
    // TERAZ: przycisk otwiera osobne menu wyboru trybu; wylaczenie (0) wymaga jeszcze TAK/NIE.
    kb += tgPrzyciskZmienTrybRegulatora();
""")

# ── 11. nowe menu wyboru trybu + potwierdzenie (przed sendTelegramTrybMenu) ──
MENU = r'''// [v3.58.36] Nazwa trybu regulatora do przyciskow/komunikatow Telegram.
static const __FlashStringHelper* tgTrybRegNazwa(byte tryb) {
  if (tryb == 1) return F("ZDARZENIOWY");
  if (tryb == 2) return F("PI NA POWIETRZU");
  return F("jak dawniej (wyłączony)");
}

// [v3.58.36] Jeden wiersz klawiatury: "🧭 Regulator: <tryb> — zmień tryb…" -> callback reg_menu.
// Uzywany w menu Tryb Serwa i na stronie 1 /nastawy ZAMIAST przyciskow przelaczajacych tryb od razu.
static String tgPrzyciskZmienTrybRegulatora() {
  String kb;
  kb.reserve(120);
  kb += F("[{\"text\":\"🧭 Regulator: ");
  kb += tgTrybRegNazwa(trybRegSerw);
  kb += F(" — zmień tryb…\",\"callback_data\":\"reg_menu\"}],");
  return kb;
}

// [v3.58.36] Menu wyboru trybu regulatora: 0 / 1 / 2 + Anuluj. Biezacy tryb oznaczony ✅ i nieaktywny
// (callback reg_menu tylko odswieza to menu). Wybor 1/2 -> TG_USTAW_BTN (tgQueuedUstaw = "trybRegSerw N");
// wybor 0 -> TG_REG_WYL_CONFIRM (dodatkowe TAK/NIE), bo to wylaczenie regulatora.
bool sendTelegramRegMenu() {
  String txt;
  txt.reserve(700);
  txt += F("🧭 <b>Tryb regulatora serw</b>\nObecnie: <b>");
  txt += tgTrybRegNazwa(trybRegSerw);
  txt += F("</b>\n\n");
  txt += F("0 — <b>jak dawniej</b>: serwa ruszają tylko przy zmianie fazy pompy (regulator wyłączony)\n");
  txt += F("1 — <b>zdarzeniowy</b>: co minutę trend + przewidywanie, krok klapy/syberka\n");
  txt += F("2 — <b>PI na powietrzu</b>: ciągłe sterowanie „ile powietrza” (3.58.34)\n\n");
  txt += F("Wybierz nowy tryb. Zmiana 1/2 następuje od razu po wybraniu, wyłączenie (0) wymaga jeszcze potwierdzenia.");

  String kb;
  kb.reserve(520);
  kb += F("{\"inline_keyboard\":[");
  kb += F("[{\"text\":\""); kb += (trybRegSerw == 1) ? "✅ " : "";
  kb += F("1 — zdarzeniowy\",\"callback_data\":\""); kb += (trybRegSerw == 1) ? F("reg_menu") : F("reg_wyb_1"); kb += F("\"}],");
  kb += F("[{\"text\":\""); kb += (trybRegSerw == 2) ? "✅ " : "";
  kb += F("2 — PI na powietrzu\",\"callback_data\":\""); kb += (trybRegSerw == 2) ? F("reg_menu") : F("reg_wyb_2"); kb += F("\"}],");
  kb += F("[{\"text\":\""); kb += (trybRegSerw == 0) ? "✅ " : "⛔ ";
  kb += F("0 — wyłącz regulator (jak dawniej)\",\"callback_data\":\""); kb += (trybRegSerw == 0) ? F("reg_menu") : F("reg_wyb_0"); kb += F("\"}],");
  kb += F("[{\"text\":\"« Anuluj (nic nie zmieniaj)\",\"callback_data\":\"nast_reg\"}]");
  kb += F("]}");
  return sendTelegramMessage(txt, kb);
}

// [v3.58.36] Potwierdzenie wylaczenia regulatora (wzor: sendTelegramConfirmClearLogs()).
// TAK -> reg_wyl_tak (TG_USTAW_BTN z "trybRegSerw 0"); NIE -> reg_wyl_nie (obsluzone od razu w pollTelegramCommands()).
bool sendTelegramConfirmRegWyl() {
  String txt;
  txt += F("⚠️ <b>Wyłączyć regulator serw?</b>\nObecnie: <b>");
  txt += tgTrybRegNazwa(trybRegSerw);
  txt += F("</b>\nPo wyłączeniu serwa ruszą tylko przy zmianie fazy pompy (jak dawniej), bez trendu i przewidywania.");

  String kb;
  kb += F("{\"inline_keyboard\":[[");
  kb += F("{\"text\":\"TAK — wyłącz regulator\",\"callback_data\":\"reg_wyl_tak\"},");
  kb += F("{\"text\":\"NIE — zostaw\",\"callback_data\":\"reg_wyl_nie\"}");
  kb += F("]]}");
  return sendTelegramMessage(txt, kb);
}

'''
rep("""bool sendTelegramTrybMenu() {
  String txt;
  txt += F("📐 <b>Tryb Pracy Serwomechanizmów</b>\\nAktualny tryb: <b>");""",
MENU + """bool sendTelegramTrybMenu() {
  String txt;
  txt += F("📐 <b>Tryb Pracy Serwomechanizmów</b>\\nAktualny tryb: <b>");""")

# ── 12. dispatch callbackow ───────────────────────────────────────────
rep("""      } else if (cbData == "restart_no") {
        sendTelegramMessage(F("Anulowano restart."));
      } else if (cbData.length() > 0) {""",
"""      } else if (cbData == "restart_no") {
        sendTelegramMessage(F("Anulowano restart."));
      } else if (cbData == "reg_wyl_nie") {   // [v3.58.36]
        sendTelegramMessage(F("Anulowano — tryb regulatora bez zmian."));
      } else if (cbData.length() > 0) {""")
rep("""        else if (cbData == "reg_zd_wl")        doKolejki = TG_REG_ZD_WL;      // [v3.58.31]
        else if (cbData == "reg_zd_wyl")       doKolejki = TG_REG_ZD_WYL;     // [v3.58.31]
""", """        // [v3.58.36] zmiana trybu regulatora TYLKO przez menu wyboru (+ TAK/NIE przy wylaczeniu).
        // Stare przyciski ze starych wiadomosci (reg_zd_wl/reg_zd_wyl/ust_trybRegSerw_N) tez tu trafiaja.
        else if (cbData == "reg_menu" || cbData == "reg_zd_wl")           doKolejki = TG_REG_MENU;
        else if (cbData == "reg_wyb_0" || cbData == "reg_zd_wyl" || cbData == "ust_trybRegSerw_0") doKolejki = TG_REG_WYL_CONFIRM;
        else if (cbData == "reg_wyb_1" || cbData == "ust_trybRegSerw_1") { tgQueuedUstaw = "trybRegSerw 1"; doKolejki = TG_USTAW_BTN; }
        else if (cbData == "reg_wyb_2" || cbData == "ust_trybRegSerw_2") { tgQueuedUstaw = "trybRegSerw 2"; doKolejki = TG_USTAW_BTN; }
        else if (cbData == "reg_wyl_tak")                                 { tgQueuedUstaw = "trybRegSerw 0"; doKolejki = TG_USTAW_BTN; }
""")

# ── 13. executor: nowe case'y + poprawny opis trybu 2 ────────────────
rep("""          case TG_NAST_MENU_KAT:
            sendTelegramNastawyMenu(2);   // [v3.58.32] strona 2: katy, skoki, pompa
            break;
""", """          case TG_NAST_MENU_KAT:
            sendTelegramNastawyMenu(2);   // [v3.58.32] strona 2: katy, skoki, pompa
            break;

          case TG_REG_MENU:              // [v3.58.36] menu wyboru trybu regulatora
            sendTelegramRegMenu();
            break;

          case TG_REG_WYL_CONFIRM:       // [v3.58.36] TAK/NIE przed wylaczeniem regulatora
            sendTelegramConfirmRegWyl();
            break;
""")
rep("""              if (pole == "trybRegSerw") odp += (wart == "1") ? F("Serwami prowadzi teraz regulator zdarzeniowy (3.58.30).") : F("Serwa wróciły do sterowania przy zmianie fazy pompy (jak dawniej).");""",
"""              if (pole == "trybRegSerw") odp += (wart == "1") ? F("Serwami prowadzi teraz regulator zdarzeniowy (3.58.30).") : (wart == "2") ? F("Serwami prowadzi teraz regulator PI na powietrzu (3.58.34).") : F("Serwa wróciły do sterowania przy zmianie fazy pompy (jak dawniej).");   // [v3.58.36] takze tryb 2""")

pathlib.Path(dst).write_text(s, encoding="utf-8")
print("OK", n0, "->", len(s))
