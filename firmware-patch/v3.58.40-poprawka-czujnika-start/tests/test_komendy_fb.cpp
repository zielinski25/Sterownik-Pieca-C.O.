// Test na PC [3.58.38]: checkFirebaseCommands() wyciete 1:1 z main_centrala.cpp (wytnij_komendy_fb.py) + atrapy Firebase.
// Symulujemy gniazdo /piec/cmd jako jedna zmienna (tak jak w RTDB): fbDatabase.get() zwraca jego tresc, remove() je czysci,
// a aplikacja (atrapa) wpisuje nastepna komende NATYCHMIAST po pojawieniu sie ACK — dokladnie ten wyscig, ktory gubil
// „ustaw wyprzedzenieServo 10” w 3.58.37 (ACK -> aplikacja pisze cmd2 -> spozniony DELETE kasuje cmd2).
// Sprawdzamy: (1) cmd2 wpisana zaraz po ACK NIE ginie; (2) nieudany DELETE -> duplicate bez ponownego wykonania;
// (3) nieudany ACK po udanym DELETE -> g_fbAckZalegly i ACK wysylany przy pustym gniezdzie, komenda nie wykonuje sie drugi raz;
// (4) zly token / brak komendy -> nic; (5) strazniki wczytajUstawienia: trybRegSerw 2 zostaje 2, 3 -> 0, wyprzedzenie 121 -> 30.
#include <string>
#include <vector>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <cstdlib>
struct String {
  std::string v; String(){} String(const char*c):v(c){} String(const std::string&x):v(x){}
  String(int x):v(std::to_string(x)){} String(unsigned x):v(std::to_string(x)){} String(long x):v(std::to_string(x)){}
  String(unsigned long x):v(std::to_string(x)){}
  String& operator+=(const String&o){v+=o.v;return *this;} String& operator+=(const char*o){v+=o;return *this;}
  size_t length()const{return v.size();} const char* c_str()const{return v.c_str();}
  int indexOf(const char* s)const{ size_t p=v.find(s); return p==std::string::npos?-1:(int)p; }
  int indexOf(char c)const{ size_t p=v.find(c); return p==std::string::npos?-1:(int)p; }
  String substring(int a)const{ return String(v.substr(a)); } String substring(int a,int b)const{ return String(v.substr(a,b-a)); }
  void trim(){ while(!v.empty()&&isspace((unsigned char)v.back()))v.pop_back(); size_t i=0; while(i<v.size()&&isspace((unsigned char)v[i]))i++; v=v.substr(i); }
  bool operator==(const String&o)const{return v==o.v;} bool operator==(const char*o)const{return v==o;} bool operator!=(const char*o)const{return v!=o;} bool operator!=(const String&o)const{return v!=o.v;}
};
String operator+(const String&a,const String&b){String r(a);r+=b;return r;} String operator+(const String&a,const char*b){String r(a);r+=b;return r;}
#define F(x) String(x)
unsigned long g_ms=100000; unsigned long millis(){return g_ms;}
// --- WiFi / WDT / logi
struct { int status(){return 3;} } WiFi; const int WL_CONNECTED=3;
void serwisujTWDTJesliZarejestrowany(){}
std::vector<std::string> logi; void zapiszLog(const String&m){ logi.push_back(m.v); }
struct LogThrottleStan{}; LogThrottleStan g_fbSkipCmdLogStan; const unsigned long FB_SKIP_LOG_PRZYPOMNIENIE_MS=60000;
void logThrottleWyczysc(LogThrottleStan&,const char*,const char*){} void logThrottleZglos(LogThrottleStan&,const char*,const char*,unsigned long){}
#define DLOGF(cat, level, fmt, ...) do{ (void)fmt; char _b[256]; snprintf(_b, sizeof(_b), fmt, ##__VA_ARGS__); logi.push_back(_b); }while(0)
// --- Firebase (atrapy)
bool fbAppReady=true, fbNetCircuitOpen=false; unsigned long fbNetCooldownUntilMs=0; int fbNetFailStreak=0; int netFail=0, netOk=0;
#define FB_NET_FAIL() do{netFail++;}while(0)
#define FB_NET_SUCCESS() do{netOk++;}while(0)
struct { bool ready(){return true;} } fbApp; void fbInitialize(){fbAppReady=true;}
bool fbLoopWorkerZajety(){return false;} void fbFirebaseSocketStopSafe(){}
struct Err { std::string m; String message(){return String(m);} };
struct AsyncResult { bool err=false, res=false; Err e; std::string body; bool isError(){return err;} bool isResult(){return res;} Err& error(){return e;} const char* c_str(){return body.c_str();} };
AsyncResult g_fbCmdResult, g_fbDelResult;
struct { void setHandshakeTimeout(int){} } fbSSLClient; int fbAsyncClient=0;
void fbCzekajNaWynikZLimitem(AsyncResult&, unsigned long){}
// gniazdo /piec/cmd + ack + „aplikacja”
std::string gniazdo = "null";          // tresc /piec/cmd
bool delOk = true;                     // czy DELETE sie udaje
bool ackOk = true;                     // czy zapis ACK sie udaje
std::string kolejkaApp;                // komenda, ktora aplikacja wpisze NATYCHMIAST po zobaczeniu ACK (wyscig)
std::vector<std::string> acki;         // wyslane ACK (cmdId)
std::vector<std::string> wykonane;     // wykonane komendy
struct {
  void get(int&, const char* path, AsyncResult& r){ (void)path; r.res=true; r.err=false; r.body=gniazdo; }
  void remove(int&, const char* path, AsyncResult& r){ (void)path; if(delOk){ r.res=true; gniazdo="null"; } else { r.err=true; r.e.m="timeout"; } }
} fbDatabase;
const char* CMD_TOKEN="SEKRET";
unsigned long fbTurboUntilMs=0; const unsigned long FB_TURBO_WINDOW_MS=60000UL; bool fbTurboAktywne(){ return fbTurboUntilMs!=0 && millis()<fbTurboUntilMs; }
String lastFirebaseCmdId=""; String lastFirebaseCmdText=""; bool lastFirebaseCmdOk=true; String lastFirebaseCmdError="";
bool g_fbAckZalegly=false; unsigned long fbLastSendMillis=55555;
void ustawZrodloUstawien(const char*){}
void wykonajKomendePanelu(const String& cmd, bool& ok, String& err){ wykonane.push_back(cmd.v); ok = (cmd.v.rfind("zla ",0)!=0); if(!ok) err="nieznana komenda"; }
bool fbSendCommandAck(const String& cmdId, const String&, bool, const String&){
  if(!ackOk) return false;
  acki.push_back(cmdId.v);
  // WYSCIG: aplikacja odpytuje /piec/ack co 300 ms; zobaczyla ACK -> od razu wpisuje nastepna komende do gniazda.
  if(!kolejkaApp.empty()){ gniazdo = kolejkaApp; kolejkaApp.clear(); }
  return true;
}
// strazniki
typedef unsigned char byte; byte trybRegSerw=0, wyprzedzenieServo=30; const byte TRYB_REG_SERW_DOMYSLNY=0, WYPRZEDZENIE_SERVO_MAX=120, WYPRZEDZENIE_SERVO_DOMYSLNE=30;
#include "komendy_fb_wycinek.h"

static int bledy=0;
#define SPR(w, co) do{ if(w) printf("[OK] %s\n", co); else { printf("BLAD: %s\n", co); bledy++; } }while(0)
static std::string payload(const char* id, const char* cmd){ return std::string("{\"cmd\":\"")+cmd+"\",\"id\":\""+id+"\",\"token\":\"SEKRET\",\"ts\":1}"; }
static void reset(){ gniazdo="null"; delOk=true; ackOk=true; kolejkaApp.clear(); acki.clear(); wykonane.clear(); logi.clear(); lastFirebaseCmdId=""; g_fbAckZalegly=false; fbLastSendMillis=55555; }
static bool wLogu(const char* s){ for(auto&l:logi) if(l.find(s)!=std::string::npos) return true; return false; }

int main(){
  // (1) Wyscig z 3.58.37: cmd1 wykonana, aplikacja po ACK od razu wpisuje cmd2 — cmd2 ma przezyc i wykonac sie w nastepnym cyklu.
  reset(); gniazdo=payload("A1","ustaw katMaxKlapy 81"); kolejkaApp=payload("A2","ustaw wyprzedzenieServo 10");
  checkFirebaseCommands();
  SPR(wykonane.size()==1 && wykonane[0]=="ustaw katMaxKlapy 81" && acki.size()==1 && acki[0]=="A1", "cykl 1: cmd1 wykonana i potwierdzona");
  SPR(gniazdo==payload("A2","ustaw wyprzedzenieServo 10"), "cykl 1: cmd2 wpisana przez aplikacje zaraz po ACK NIE zostala skasowana (DELETE byl przed ACK)");
  SPR(fbLastSendMillis==0, "cykl 1: status wymuszony od razu (fbLastSendMillis = 0)");
  checkFirebaseCommands();
  SPR(wykonane.size()==2 && wykonane[1]=="ustaw wyprzedzenieServo 10" && acki.size()==2 && acki[1]=="A2" && gniazdo=="null", "cykl 2: cmd2 wykonana, potwierdzona, gniazdo puste");
  SPR(!g_fbAckZalegly, "po udanych cyklach brak zaleglego ACK");

  // (2) DELETE nieudany: ACK i tak idzie; nastepny cykl = duplicate (ponowny DELETE + ACK) bez ponownego wykonania.
  reset(); gniazdo=payload("B1","pompa_wl"); delOk=false;
  checkFirebaseCommands();
  SPR(wykonane.size()==1 && acki.size()==1 && gniazdo!="null" && !g_fbAckZalegly, "DELETE nieudany: komenda wykonana, ACK wyslany, gniazdo nadal pelne, bez flagi zaleglego ACK");
  delOk=true; checkFirebaseCommands();
  SPR(wykonane.size()==1 && acki.size()==2 && gniazdo=="null" && wLogu("zdarzenie=duplicate"), "duplicate: ponowny ACK + DELETE, komenda NIE wykonana drugi raz");

  // (3) ACK nieudany po udanym DELETE: flaga zaleglego ACK, ACK przy pustym gniezdzie, bez ponownego wykonania.
  reset(); gniazdo=payload("C1","ustaw tempZadServo 56"); ackOk=false;
  checkFirebaseCommands();
  SPR(wykonane.size()==1 && acki.empty() && gniazdo=="null" && g_fbAckZalegly, "ACK nieudany: komenda wykonana, gniazdo skasowane, g_fbAckZalegly = true");
  SPR(fbLastSendMillis!=0, "ACK nieudany: return przed wymuszeniem statusu (jak w 3.58.37 przy bledzie ACK)");
  ackOk=true; checkFirebaseCommands();
  SPR(wykonane.size()==1 && acki.size()==1 && acki[0]=="C1" && !g_fbAckZalegly && wLogu("ack_zalegly_wyslany"), "pusty cykl: zalegly ACK wyslany, flaga zdjeta, komenda NIE wykonana drugi raz");
  checkFirebaseCommands();
  SPR(acki.size()==1 && wykonane.size()==1, "kolejny pusty cykl: nic sie nie dzieje");

  // (3b) ACK nieudany i DELETE nieudany: komenda zostaje w gniezdzie -> duplicate zalatwi ACK, flaga zaleglego NIE jest ustawiana.
  reset(); gniazdo=payload("D1","mieszadlo_wl"); ackOk=false; delOk=false;
  checkFirebaseCommands();
  SPR(wykonane.size()==1 && acki.empty() && gniazdo!="null" && !g_fbAckZalegly, "ACK+DELETE nieudane: flaga zaleglego nieustawiona (gniazdo pelne, duplicate zalatwi)");
  ackOk=true; delOk=true; checkFirebaseCommands();
  SPR(wykonane.size()==1 && acki.size()==1 && gniazdo=="null", "nastepny cykl: duplicate -> DELETE + ACK, bez ponownego wykonania");

  // (4) zly token / komenda odrzucona
  reset(); gniazdo="{\"cmd\":\"pompa_wl\",\"id\":\"E1\",\"token\":\"ZLY\",\"ts\":1}";
  checkFirebaseCommands();
  SPR(wykonane.empty() && acki.empty() && wLogu("bledny token"), "zly token: nic nie wykonano, brak ACK");
  reset(); gniazdo=payload("E2","zla komenda");
  checkFirebaseCommands();
  SPR(wykonane.size()==1 && acki.size()==1 && !lastFirebaseCmdOk && lastFirebaseCmdError=="nieznana komenda" && gniazdo=="null", "komenda odrzucona: NACK (ok=false, error) i gniazdo skasowane");
  reset(); checkFirebaseCommands();
  SPR(wykonane.empty() && acki.empty(), "puste gniazdo bez zaleglego ACK: nic");

  // (5) strazniki po restarcie
  trybRegSerw=2; wyprzedzenieServo=10; straznikiPoRestarcie();
  SPR(trybRegSerw==2 && wyprzedzenieServo==10, "wczytajUstawienia: tryb 2 (Ciagly PI) i wyprzedzenie 10 przezywaja restart");
  trybRegSerw=1; straznikiPoRestarcie(); SPR(trybRegSerw==1, "wczytajUstawienia: tryb 1 zostaje 1");
  trybRegSerw=3; wyprzedzenieServo=121; straznikiPoRestarcie();
  SPR(trybRegSerw==0 && wyprzedzenieServo==30, "wczytajUstawienia: smieci w NVS (tryb 3, wyprzedzenie 121) -> domyslne 0 / 30");

  printf("test_komendy_fb 3.58.38: bledow %d\n", bledy);
  return bledy ? 1 : 0;
}
