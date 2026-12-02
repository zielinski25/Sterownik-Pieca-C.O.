#!/usr/bin/env python3
# Zmiany v3.58.37 -> v3.58.38 (ZGUBIONA KOMENDA w /piec/cmd + TRYB PI PO RESTARCIE)
"""Generator 3.58.37 -> 3.58.38. Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.37> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz."""
import sys, pathlib
src, dst = sys.argv[1], sys.argv[2]
s = pathlib.Path(src).read_text(encoding="utf-8")
if 'static const char* FIRMWARE_VERSION = "v3.58.37";' not in s: sys.exit('to nie jest 3.58.37')

def rep(old, new, count=1):
    global s
    c = s.count(old)
    assert c == count, f"oczekiwano {count} wystapien, jest {c}: {old[:70]!r}"
    s = s.replace(old, new)

# ── 1. naglowek + wersja ───────────────────────────────────────────────
HDR = """// FIRMWARE_VERSION v3.58.37 -> v3.58.38 (2026-12-02) — DWIE POPRAWKI: zgubiona komenda w /piec/cmd + tryb PI tracony po restarcie.
//
// [v3.58.38 ZGUBIONA-KOMENDA] — 2026-12-02
// Objaw (uzytkownik, aplikacja 0.31.127): „zmienie Wyprzedzenie z 20 na 10, patrze za chwile — znow jest 20”.
// Przyczyna: /piec/cmd to JEDNO gniazdo. checkFirebaseCommands() po wykonaniu komendy robil: (1) ACK do /piec/ack,
// (2) DELETE /piec/cmd. Aplikacja widzi ACK (odpytuje /piec/ack co 300 ms) i NATYCHMIAST wpisuje do gniazda
// nastepna komende, ktora czekala w kolejce (druga nastawa z rzedu, np. „Kat klapy 81” a potem „Wyprzedzenie 10”).
// Spozniony DELETE z kroku (2) kasowal ja NIEPRZECZYTANA: brak ACK, aplikacja po 15 s zdejmowala echo i pokazywala
// stara wartosc ze statusu. Ten sam mechanizm mogl skasowac komende wpisana tuz po heartbeacie podglad_wl.
//   - Kolejnosc odwrocona: wykonaj -> DELETE /piec/cmd -> ACK. Aplikacja dostaje ACK dopiero, gdy gniazdo jest juz
//     puste, wiec jej nastepna komenda nie ma czego „zlapac”. Dotyczy tez sciezki duplicate (ponowny ACK).
//   - Gdy DELETE sie udal, a ACK nie (siec): flaga g_fbAckZalegly — przy nastepnym cyklu z pustym gniazdem ACK jest
//     ponawiany (wczesniej gwarantowal to sam duplikat komendy w gniezdzie; teraz gniazdo juz jest puste).
//     Komenda NIE jest wykonywana drugi raz.
//   - Para: Android 0.31.128 (po ACK czeka, az gniazdo bedzie puste; przy braku ACK i pustym gniezdzie wysyla
//     komende ponownie) — dziala tez ze starsza centrala.
//
// [v3.58.38 TRYB-PI-PO-RESTARCIE] — 2026-12-02
// Przyczyna: wczytajUstawienia() ma od 3.58.30 straznik „if (trybRegSerw > 1) trybRegSerw = 0”. 3.58.34 dodalo tryb 2 (PI),
// ale straznika nie podniesiono — po KAZDYM restarcie/OTA tryb „Ciagly PI” wracal w RAM do 0 (Podstawowy), choc NVS dalej
// trzymal 2 (status pokazywal Podstawowy, trzeba bylo PI wybierac na nowo; klapa stala na 180 przez caly dzien 02.12 do 15:40).
//   - Straznik: „> 2”. Nic poza tym.
// Bez zmian: regulatory (0/1/2), serwa, pompa, alarmy, spool, rekord telemetrii, status, /ustaw, WWW, Telegram, dziennik nastaw.
//
"""
assert s.startswith('// FIRMWARE_VERSION v3.58.36 -> v3.58.37')
s = HDR + s
rep('static const char* FIRMWARE_VERSION = "v3.58.37";', 'static const char* FIRMWARE_VERSION = "v3.58.38";')

# ── 2. straznik trybu regulatora po restarcie ─────────────────────────
rep('''  if (trybRegSerw > 1) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;                                                                   // [v3.58.30]''',
    '''  if (trybRegSerw > 2) trybRegSerw = TRYB_REG_SERW_DOMYSLNY;                                                                   // [v3.58.30] [v3.58.38] 2 = PI (bylo > 1: PI ginal po restarcie)''')

# ── 3. flaga zaleglego ACK (obok lastFirebaseCmdId) ───────────────────
rep('''String              lastFirebaseCmdId = "";''',
    '''String              lastFirebaseCmdId = "";
bool                g_fbAckZalegly = false;   // [v3.58.38] DELETE /piec/cmd sie udal, ACK nie — ponow ACK przy pustym gniezdzie (bez ponownego wykonania)''')

# ── 4. puste gniazdo: ponow zalegly ACK ───────────────────────────────
rep('''  String body = String(fbCmdResult.c_str());
  if (body == "null" || body.length() < 5) return;   // brak oczekujacej komendy
''', '''  String body = String(fbCmdResult.c_str());
  if (body == "null" || body.length() < 5) {         // brak oczekujacej komendy
    if (g_fbAckZalegly && lastFirebaseCmdId.length() > 0) {   // [v3.58.38] komenda juz skasowana, ACK jeszcze nie doszedl
      if (fbSendCommandAck(lastFirebaseCmdId, lastFirebaseCmdText, lastFirebaseCmdOk, lastFirebaseCmdError)) {
        g_fbAckZalegly = false;
        zapiszLog(String(F("tag=FB-CMD lvl=INFO zdarzenie=ack_zalegly_wyslany cmdId=")) + lastFirebaseCmdId);
      }
    }
    return;
  }
''')

# ── 5. kolejnosc: wykonaj -> DELETE -> ACK ────────────────────────────
rep('''  if (cmdId == lastFirebaseCmdId) {
    zapiszLog(String(F("tag=FB-CMD lvl=INFO zdarzenie=duplicate cmdId=")) + cmdId + " akcja=retry_ack");
    if (!fbSendCommandAck(lastFirebaseCmdId, lastFirebaseCmdText, lastFirebaseCmdOk, lastFirebaseCmdError)) return;
  } else {''', '''  if (cmdId == lastFirebaseCmdId) {
    zapiszLog(String(F("tag=FB-CMD lvl=INFO zdarzenie=duplicate cmdId=")) + cmdId + " akcja=retry_ack");
    // [v3.58.38] ACK dopiero po DELETE (nizej) — jak w sciezce normalnej.
  } else {''')

rep('''    // ACK dopiero po wykonaniu/zwalidowaniu komendy.
    if (!fbSendCommandAck(lastFirebaseCmdId, lastFirebaseCmdText, lastFirebaseCmdOk, lastFirebaseCmdError)) return;
  }

  // DELETE /piec/cmd — usun komende dopiero po udanym ACK.
  // ponownie przy nastepnym pollingu.
  {''', '''    // [v3.58.38 ZGUBIONA-KOMENDA] ACK przeniesiony ZA DELETE (patrz nizej). Bylo: ACK tutaj, DELETE potem —
    // aplikacja po ACK od razu wpisywala nastepna komende do /piec/cmd, a spozniony DELETE ja kasowal.
  }

  // DELETE /piec/cmd — usun komende PRZED ACK ([v3.58.38]; wczesniej po ACK). Gdy DELETE sie nie uda,
  // komenda zostaje w gniezdzie i nastepny cykl trafi w sciezke duplicate (bez ponownego wykonania).
  bool fbCmdUsunieta = false;   // [v3.58.38]
  {''')

rep('''      // [FB-CMD-ID/RETRY-DELETE] Nie oznaczamy komendy jako wykonanej drugi
      // raz. Przy następnym GET ten sam cmdId ponowi ACK i DELETE bez ponownego
      // uruchamiania sprzętu.
    } else {
      DLOGF(DC_FIREBASE, DL_INFO, "FB-CMD zdarzenie=delete_ok t=%lums", (unsigned long)(millis() - _tDel));
    }
  }
''', '''      // [FB-CMD-ID/RETRY-DELETE] Nie oznaczamy komendy jako wykonanej drugi
      // raz. Przy następnym GET ten sam cmdId ponowi ACK i DELETE bez ponownego
      // uruchamiania sprzętu.
    } else {
      DLOGF(DC_FIREBASE, DL_INFO, "FB-CMD zdarzenie=delete_ok t=%lums", (unsigned long)(millis() - _tDel));
      fbCmdUsunieta = true;
    }
  }

  // [v3.58.38] ACK po DELETE. Gdy DELETE nie wyszedl — ACK i tak wysylamy (aplikacja nie czeka w nieskonczonosc),
  // a komenda w gniezdzie wroci jako duplicate i DELETE zostanie ponowiony. Gdy ACK nie wyszedl, a gniazdo jest
  // juz puste — g_fbAckZalegly: ponowienie ACK przy nastepnym cyklu z pustym gniazdem.
  if (!fbSendCommandAck(lastFirebaseCmdId, lastFirebaseCmdText, lastFirebaseCmdOk, lastFirebaseCmdError)) {
    g_fbAckZalegly = fbCmdUsunieta;
    return;
  }
  g_fbAckZalegly = false;
''')

pathlib.Path(dst).write_text(s, encoding="utf-8")
print("OK: 3.58.37 -> 3.58.38, %d zamian + naglowek, %d B" % (7, len(s.encode('utf-8'))))
