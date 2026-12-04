// [3.58.39] Test PC: sprawdzNajnowszaWersjeGithub() z atrapa HTTPClient — lista /releases?per_page=1 pusta ("[]", kod 200)
// -> druga proba /releases/latest; lista z tagiem -> bez drugiej proby; blad HTTP -> bez drugiej proby; oba puste -> czytelny blad.
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <map>
struct String {
  std::string s;
  String() {}
  String(const char* c) : s(c) {}
  String(const std::string& c) : s(c) {}
  String(int v) : s(std::to_string(v)) {}
  String& operator+=(const String& o) { s += o.s; return *this; }
  int indexOf(const char* w) const { size_t p = s.find(w); return p == std::string::npos ? -1 : (int)p; }
  int indexOf(char c, int od) const { size_t p = s.find(c, od); return p == std::string::npos ? -1 : (int)p; }
  String substring(int a, int b) const { return String(s.substr(a, b - a)); }
  int length() const { return (int)s.size(); }
  const char* c_str() const { return s.c_str(); }
};
String operator+(const String& a, const String& b) { String r(a); r += b; return r; }
String operator+(const String& a, const char* b) { String r(a); r += String(b); return r; }
String operator+(const char* a, const String& b) { String r(a); r += b; return r; }
static const char* GITHUB_OWNER = "zielinski25";
static const char* GITHUB_REPO  = "Sterownik-Pieca-C.O.";
struct WiFiClientSecure { void setInsecure() {} void setTimeout(int) {} };
// atrapa: odpowiedz per adres (kod, tresc); dziennik odwiedzonych adresow
static std::map<std::string, std::pair<int, std::string>> g_odp;
static std::vector<std::string> g_odwiedzone;
static bool g_beginFail = false;
struct HTTPClient {
  std::string url;
  void setUserAgent(const char*) {}
  void setTimeout(int) {}
  bool begin(WiFiClientSecure&, const String& u) { url = u.s; g_odwiedzone.push_back(u.s); return !g_beginFail; }
  int GET() { auto it = g_odp.find(url); return it == g_odp.end() ? 404 : it->second.first; }
  String getString() { return String(g_odp[url].second); }
  void end() {}
};
static int g_twdt = 0;
void serwisujTWDTJesliZarejestrowany() { g_twdt++; }
#include "ota_wycinek.h"

static int bledy = 0, ok = 0;
static void spr(bool w, const char* co) { printf("    [%s] %s\n", w ? "OK" : "BLAD", co); if (w) ok++; else bledy++; }
static const char* LISTA = "https://api.github.com/repos/zielinski25/Sterownik-Pieca-C.O./releases?per_page=1";
static const char* LATEST = "https://api.github.com/repos/zielinski25/Sterownik-Pieca-C.O./releases/latest";
static const char* REL = "{\"url\":\"https://api.github.com/repos/zielinski25/Sterownik-Pieca-C.O./releases/466745407\",\"id\":466745407,\"tag_name\":\"3.58.38\",\"name\":\"3.58.38\",\"assets\":[{\"name\":\"firmware.bin\",\"size\":2804768}]}";
static void reset() { g_odp.clear(); g_odwiedzone.clear(); g_beginFail = false; }
int main() {
  char b[300]; String tag, blad;
  spr(otaGithubApiUrl().s == LISTA && otaGithubLatestUrl().s == LATEST && otaGithubDownloadUrl("3.58.39").s == "https://github.com/zielinski25/Sterownik-Pieca-C.O./releases/download/3.58.39/firmware.bin",
      "adresy: lista ?per_page=1, /releases/latest, permalink firmware.bin");
  // 1) normalnie: lista ma tag -> jedno zapytanie
  reset(); g_odp[LISTA] = {200, std::string("[") + REL + "]"}; g_odp[LATEST] = {200, REL}; tag = ""; blad = "";
  bool r = sprawdzNajnowszaWersjeGithub(tag, blad);
  snprintf(b, sizeof b, "lista z release: true, tag '%s', 1 zapytanie (%zu), blad pusty", tag.c_str(), g_odwiedzone.size()); spr(r && tag.s == "3.58.38" && g_odwiedzone.size() == 1 && blad.length() == 0, b);
  // 2) indeks GitHuba pusty (02.12 18:16-19:00): lista "[]" 200 -> /releases/latest
  reset(); g_odp[LISTA] = {200, "[]"}; g_odp[LATEST] = {200, REL}; tag = ""; blad = "";
  r = sprawdzNajnowszaWersjeGithub(tag, blad);
  snprintf(b, sizeof b, "lista '[]' (200) -> zapasowe /releases/latest: true, tag '%s', 2 zapytania (%s -> %s)", tag.c_str(), g_odwiedzone.size() > 0 ? "lista" : "-", g_odwiedzone.size() > 1 && g_odwiedzone[1] == LATEST ? "latest" : "?");
  spr(r && tag.s == "3.58.38" && g_odwiedzone.size() == 2 && g_odwiedzone[0] == LISTA && g_odwiedzone[1] == LATEST, b);
  // 3) oba puste / latest 404 (stan z 02.12 20:05) -> false, komunikat z obu prob
  reset(); g_odp[LISTA] = {200, "[]"}; g_odp[LATEST] = {404, "{\"message\":\"Not Found\"}"}; tag = ""; blad = "";
  r = sprawdzNajnowszaWersjeGithub(tag, blad);
  snprintf(b, sizeof b, "lista '[]', latest 404: false, blad '%s'", blad.c_str());
  spr(!r && blad.s == "Lista release pusta (Brak pola tag_name w odpowiedzi), /releases/latest: GitHub API zwrocilo kod 404", b);
  // 4) blad HTTP listy (403 limit API) -> bez drugiej proby, jak dawniej
  reset(); g_odp[LISTA] = {403, "{\"message\":\"API rate limit exceeded\"}"}; g_odp[LATEST] = {200, REL}; tag = ""; blad = "";
  r = sprawdzNajnowszaWersjeGithub(tag, blad);
  snprintf(b, sizeof b, "lista 403: false, blad '%s', 1 zapytanie (bez /latest — limit API nie jest 'pusta lista')", blad.c_str()); spr(!r && blad.s == "GitHub API zwrocilo kod 403" && g_odwiedzone.size() == 1, b);
  // 5) http.begin nieudane
  reset(); g_beginFail = true; tag = ""; blad = ""; r = sprawdzNajnowszaWersjeGithub(tag, blad); spr(!r && blad.s == "http.begin() nieudane" && g_odwiedzone.size() == 1, "http.begin() nieudane: false, 1 proba");
  // 6) urwany JSON (tag_name bez zamykajacego cudzyslowu) -> blad parsowania, bez drugiej proby
  reset(); g_odp[LISTA] = {200, "[{\"id\":1,\"tag_name\":\"3.58.3"}; g_odp[LATEST] = {200, REL}; tag = ""; blad = ""; r = sprawdzNajnowszaWersjeGithub(tag, blad);
  spr(!r && blad.s == "Nie udalo sie sparsowac tag_name" && g_odwiedzone.size() == 1, "urwany JSON: 'Nie udalo sie sparsowac tag_name', bez drugiej proby");
  // 7) lista z 2 release: pierwszy tag (najnowszy) — jak dawniej
  reset(); g_odp[LISTA] = {200, std::string("[{\"id\":2,\"tag_name\":\"3.58.39\",\"assets\":[]},") + REL + "]"}; tag = ""; blad = ""; r = sprawdzNajnowszaWersjeGithub(tag, blad);
  spr(r && tag.s == "3.58.39", "lista z 2 release: pierwszy tag_name (3.58.39)");
  spr(g_twdt > 0, "serwisujTWDTJesliZarejestrowany wolane (watchdog karmiony w trakcie HTTP)");
  printf("  WYNIK test_ota_github 3.58.39: %d OK, %d bledow\n", ok, bledy);
  return bledy ? 1 : 0;
}
