// Test PC 3.58.36: kolejka dziennika nastaw (ustLogFbDodaj / Podejrzyj / Zdejmij, nadpisywanie przy pelnej)
// + fbWyslijLogUstawien(): sciezka /piec/ustawienia_log/<data>/<godz>-<pole>, JSON {ts,pole,wartosc,zrodlo,fw},
// zdjecie z kolejki TYLKO po sukcesie, przy bledzie wpis zostaje i fbAppReady=false.
// Atrapy: Arduino String, DateTime, portMUX, FirebaseClient (set<object_t>), makra FB_NET_*.
#include <string>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <cstdlib>
#include <ctime>
typedef uint8_t byte;
struct String {
  std::string v; String(){} String(const char*c):v(c){} String(const std::string&x):v(x){}
  String(int x):v(std::to_string(x)){} String(unsigned x):v(std::to_string(x)){} String(long x):v(std::to_string(x)){}
  String(unsigned long x):v(std::to_string(x)){}
  String& operator+=(const String&o){v+=o.v;return *this;} String& operator+=(const char*o){v+=o;return *this;}
  void reserve(size_t){} size_t length()const{return v.size();} const char* c_str()const{return v.c_str();}
};
struct DateTime { int y,mo,d,h,mi,s; DateTime(int Y,int M,int D,int H,int I,int S):y(Y),mo(M),d(D),h(H),mi(I),s(S){}
  uint16_t year()const{return y;} uint8_t month()const{return mo;} uint8_t day()const{return d;} uint8_t hour()const{return h;} uint8_t minute()const{return mi;} uint8_t second()const{return s;} };
DateTime g_teraz(2026,12,2,5,21,0); bool g_czasZnany=true;
DateTime pobierzCzas(){ return g_czasZnany ? g_teraz : DateTime(2000,1,1,0,0,0); }
unsigned long g_ms=123456; unsigned long millis(){return g_ms;}
typedef int portMUX_TYPE;
#define portMUX_INITIALIZER_UNLOCKED 0
int g_krytyczne=0; void portENTER_CRITICAL(portMUX_TYPE*){g_krytyczne++;} void portEXIT_CRITICAL(portMUX_TYPE*){g_krytyczne--;}
// dataLokalnaNaUnixUtc 1:1 jak w firmware (mktime z TZ srodowiska; test ustawia TZ=CET-1CEST)
static uint32_t dataLokalnaNaUnixUtc(const DateTime &localTime) {
  struct tm tmLocal = {}; tmLocal.tm_year=(int)localTime.year()-1900; tmLocal.tm_mon=(int)localTime.month()-1; tmLocal.tm_mday=(int)localTime.day();
  tmLocal.tm_hour=(int)localTime.hour(); tmLocal.tm_min=(int)localTime.minute(); tmLocal.tm_sec=(int)localTime.second(); tmLocal.tm_isdst=-1;
  const time_t unixUtc = mktime(&tmLocal); if (unixUtc <= 0 || (uint64_t)unixUtc > UINT32_MAX) return 0; return (uint32_t)unixUtc; }
// --- atrapy Firebase
bool fbAppReady=true, fbNetCircuitOpen=false; int initCalls=0, sukcesy=0, porazki=0, stopy=0; const char* FIRMWARE_VERSION="v3.58.36";
struct { bool ready(){return true;} } fbApp;
void fbInitialize(){initCalls++; fbAppReady=true;}
bool fbLoopWorkerZajety(){return false;}
struct object_t { std::string j; object_t(const char*s):j(s){} };
struct Err { std::string m; String message(){return String(m);} };
struct AsyncResult { bool err=false, res=false; Err e; bool isError(){return err;} bool isResult(){return res;} Err& error(){return e;} };
AsyncResult g_fbUstLogResult;
struct { void setHandshakeTimeout(int){} } fbSSLClient;
void serwisujTWDTJesliZarejestrowany(){}
int fbAsyncClient=0; std::string ostPath, ostJson; int tryb=0; // 0 = ok, 1 = error, 2 = timeout
struct { template<class T> void set(int&, const char* path, T& d, AsyncResult& r){ ostPath=path; ostJson=d.j; if(tryb==0){r.res=true;} else if(tryb==1){r.err=true; r.e.m="permission denied";} } } fbDatabase;
void fbCzekajNaWynikZLimitem(AsyncResult&, uint32_t){}
std::string ostLog; void zapiszLog(const String&m){ostLog=m.v; printf("LOG %s\n",m.c_str());}
void fbFirebaseSocketStopSafe(){stopy++;}
#define FB_NET_FAIL() do { porazki++; } while(0)
#define FB_NET_SUCCESS() do { sukcesy++; } while(0)
#define DLOGF(...) do{}while(0)
String fbJsonEscape(const String& in){ std::string o; for(char c: in.v){ if(c=='"'||c=='\\') o+='\\'; o+=c; } return String(o); }
#include "dziennik_wycinek.h"
static bool ma(const std::string& s,const char* x){return s.find(x)!=std::string::npos;}
int main(){
  setenv("TZ","CET-1CEST,M3.5.0,M10.5.0/3",1); tzset();
  int bl=0; auto chk=[&](bool w,const char*c){printf("%s %s\n",w?"[OK]":"BLAD:",c); if(!w)bl++;};
  chk(ustLogFbOczekuje()==0 && strcmp(ostatnieZrodloUstawien(),"www")==0, "start: pusta kolejka, domyslne zrodlo www");
  // --- dodanie wpisu z czasem
  ustawZrodloUstawien("tg"); ustLogFbDodaj(String("trybRegSerw"), 0);
  UstLogFbWpis e; chk(ustLogFbOczekuje()==1 && ustLogFbPodejrzyj(e) && strcmp(e.pole,"trybRegSerw")==0 && e.wartosc==0 && strcmp(e.zrodlo,"tg")==0, "dodaj: pole/wartosc/zrodlo");
  chk(strcmp(e.data,"2026-12-02")==0 && strcmp(e.godz,"05-21-00")==0 && e.ts==1796185260UL, "dodaj: data 2026-12-02, godz 05-21-00, ts = 1796185260 (04:21:00 UTC)");
  chk(g_krytyczne==0, "sekcje krytyczne domkniete");
  // --- wysylka OK
  tryb=0; bool w = fbWyslijLogUstawien();
  chk(w && ostPath=="/piec/ustawienia_log/2026-12-02/05-21-00-trybRegSerw", "wyslij: sciezka /piec/ustawienia_log/2026-12-02/05-21-00-trybRegSerw");
  chk(ostJson=="{\"ts\":1796185260,\"pole\":\"trybRegSerw\",\"wartosc\":0,\"zrodlo\":\"tg\",\"fw\":\"v3.58.36\"}", "wyslij: JSON {ts,pole,wartosc,zrodlo,fw}");
  printf("    %s\n    %s\n", ostPath.c_str(), ostJson.c_str());
  chk(ustLogFbOczekuje()==0 && sukcesy==1 && porazki==0 && fbAppReady, "wyslij OK: zdjete z kolejki, FB_NET_SUCCESS");
  chk(fbWyslijLogUstawien() && sukcesy==1, "pusta kolejka: true bez wysylki");
  // --- blad sieci: wpis zostaje
  ustawZrodloUstawien("app"); g_teraz=DateTime(2026,12,2,9,34,41); ustLogFbDodaj(String("katMaxKlapy"), 180);
  tryb=1; w = fbWyslijLogUstawien();
  chk(!w && ustLogFbOczekuje()==1 && !fbAppReady && porazki==1 && stopy==1 && ma(ostLog,"tag=FB-USTLOG lvl=ERR zdarzenie=error") && ma(ostLog,"permission denied") && ma(ostLog,"pole=katMaxKlapy czeka=1"), "blad: wpis ZOSTAJE, fbAppReady=false, FB_NET_FAIL, log FB-USTLOG error");
  tryb=2; w = fbWyslijLogUstawien();   // fbAppReady=false -> fbInitialize() (atrapa przywraca) -> timeout
  chk(!w && initCalls==1 && ustLogFbOczekuje()==1 && ma(ostLog,"zdarzenie=timeout"), "timeout: fbInitialize() + wpis zostaje, log timeout");
  tryb=0; w = fbWyslijLogUstawien();
  chk(w && ustLogFbOczekuje()==0 && ostPath=="/piec/ustawienia_log/2026-12-02/09-34-41-katMaxKlapy" && ma(ostJson,"\"wartosc\":180,\"zrodlo\":\"app\""), "po powrocie sieci: ten sam wpis wyslany (180, app)");
  // --- brak czasu -> klucz zapasowy bez-czasu/<millis>-<pole>, ts=0
  g_czasZnany=false; g_ms=777; ustawZrodloUstawien("lan"); ustLogFbDodaj(String("mnoznik"), 1); g_czasZnany=true;
  fbWyslijLogUstawien(); chk(ostPath=="/piec/ustawienia_log/bez-czasu/777-mnoznik" && ma(ostJson,"\"ts\":0,") && ma(ostJson,"\"zrodlo\":\"lan\""), "czas nieznany: /bez-czasu/777-mnoznik, ts=0");
  // --- przepelnienie: 20 wpisow -> 16, 4 najstarsze nadpisane, FIFO zachowane
  for (int i=0;i<20;i++){ g_teraz=DateTime(2026,12,2,10,0,i); ustLogFbDodaj(String("tempZadServo"), 40+i); }
  chk(ustLogFbOczekuje()==16 && g_ustLogFbPominiete==4 && ustLogFbPodejrzyj(e) && e.wartosc==44 && strcmp(e.godz,"10-00-04")==0, "przepelnienie: 16 w kolejce, 4 pominiete, pierwszy = 44 (10:00:04)");
  int n=0; long ost=-1; bool rosnie=true; while(ustLogFbOczekuje()>0){ ustLogFbPodejrzyj(e); if(e.wartosc<=ost) rosnie=false; ost=e.wartosc; ustLogFbZdejmij(); n++; }
  chk(n==16 && rosnie && ost==59 && ustLogFbOczekuje()==0, "FIFO: 16 wpisow rosnaco 44..59, kolejka pusta");
  ustLogFbZdejmij(); chk(ustLogFbOczekuje()==0, "zdejmij z pustej: nic sie nie dzieje");
  // --- obciecie dlugich napisow (pole 24 znaki, zrodlo 5)
  ustawZrodloUstawien("bardzo-dlugie"); ustLogFbDodaj(String("abcdefghijklmnopqrstuvwxyz0123"), 7);
  ustLogFbPodejrzyj(e); chk(strlen(e.pole)==24 && strlen(e.zrodlo)==5 && strcmp(e.zrodlo,"bardz")==0, "obciecie: pole 24 znaki, zrodlo 5 (bez przepelnienia bufora)");
  chk(g_krytyczne==0, "sekcje krytyczne domkniete (koniec)");
  printf("%d bledow\n",bl); return bl?1:0; }
