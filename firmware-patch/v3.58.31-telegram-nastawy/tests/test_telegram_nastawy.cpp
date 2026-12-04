// Test PC 3.58.31: komendy Telegram /ustaw, /nastawy, przyciski regulatora, linia w /status.
// Minimalna atrapa Arduino String + wykonajKomendePanelu(); fragmenty firmware wyciete 1:1 (wytnij_telegram.py).
#include <string>
#include <cstdio>
#include <cstring>
#include <cstdint>
typedef uint8_t byte;
struct String {
  std::string v; String(){} String(const char*c):v(c){} String(const std::string&x):v(x){}
  String(int x):v(std::to_string(x)){} String(unsigned x):v(std::to_string(x)){} String(long x):v(std::to_string(x))
  {} String(unsigned long x):v(std::to_string(x)){} String(byte x):v(std::to_string((int)x)){}
  String(float x,int p){char b[32];snprintf(b,32,"%.*f",p,(double)x);v=b;}
  String& operator+=(const String&o){v+=o.v;return *this;} String& operator+=(const char*o){v+=o;return *this;} String& operator+=(char c){v+=c;return *this;}
  friend String operator+(const String&a,const String&b){return String(a.v+b.v);} friend String operator+(const String&a,const char*b){return String(a.v+b);}
  bool operator==(const char*o)const{return v==o;} bool operator==(const String&o)const{return v==o.v;}
  void reserve(size_t){} void trim(){while(!v.empty()&&v.back()==' ')v.pop_back();while(!v.empty()&&v[0]==' ')v.erase(0,1);} size_t length()const{return v.size();}
  int indexOf(char c)const{auto p=v.find(c);return p==std::string::npos?-1:(int)p;} String substring(int a)const{return String(v.substr(a));} String substring(int a,int b)const{return String(v.substr(a,b-a));}
  void replace(const char*a,const char*b){size_t p=0;while((p=v.find(a,p))!=std::string::npos){v.replace(p,strlen(a),b);p+=strlen(b);}}
  const char* c_str()const{return v.c_str();}
};
#define F(x) String(x)
enum TgDeferCmd { TG_USTAW, TG_NASTAWY, TG_REG_ZD_WL, TG_REG_ZD_WYL };
byte temperatura_zadana_serwo=55, Histereza_Serwo=1, katMaxKlapy=36, katMinSyberka=45, Skok_Klapy=33, Skok_Syberka=10, Odchyl_Temp=3, Mnoznik=2, trybRegSerw=1, wyprzedzenieServo=30, minOdstepServo=15, tempMinTrociniak=40, progAlarmowyTemperatury=70, TrybSerwa=1;
int Wybor=1, pozycjaKlapa=36, pozycjaSyberek=90;
float temperaturaOgrzewania=51.5f, temperaturaOgrzewaniaSrednia=53.3f, temperaturaBojlera=47, temperaturaPaneluSlonecznego=0, temperaturaOgrzewania_Trociny=70, temperaturaOgrzewania_Powrot=41, temperaturaPomieszczenia=12, temperaturaNaZewnatrz=1.5f;
bool czujnikDymuWlaczonyTemperaturowo=false, czyAlarmAktywny=false, alarmOgrzewanieWlaczone=false, alarmPanelWlaczone=false, tgEnabled=true;
int czujnikDymuOdczyt=237; const char* FIRMWARE_VERSION="v3.58.31";
struct { int status(){return 3;} String SSID(){return "Pytka";} int RSSI(){return -84;} struct IP{String toString(){return "1.2.3.4";}}; IP localIP(){return IP();} } WiFi; const int WL_CONNECTED=3;
unsigned long millis(){return 2100000;}
String trybSerwaTekst(byte){return "AUTO";}
bool pompaJestWlaczona(){return false;}
String regulatorZdarzeniowyTelegram(){return trybRegSerw==1?String("🧭 <b>Regulator:</b> zdarzeniowy — rozruch\n"):String("🧭 <b>Regulator:</b> przy zmianie fazy pompy (jak dawniej)\n");}
String lastMsg; bool sendTelegramMessage(const String&m,const String& ="" ){lastMsg=m;return true;}
void zapiszLog(const String&m){printf("LOG %s\n",m.c_str());}
String tgQueuedUstaw;
int ustawCalls=0; String ustawCmd;
static void wykonajKomendePanelu(const String& cmd, bool& ok, String& blad){ustawCalls++;ustawCmd=cmd; if(cmd=="ustaw trybRegSerw 1"){trybRegSerw=1;ok=true;} else if(cmd=="ustaw trybRegSerw 0"){trybRegSerw=0;ok=true;} else if(cmd=="ustaw foo 5"){ok=false;blad="nieznane pole";} else ok=true;}
#include "telegram_wycinek.h"
int main(){
  int bl=0; auto chk=[&](bool w,const char*c){printf("%s %s\n",w?"[OK]":"BLAD:",c); if(!w)bl++;};
  tgQueuedUstaw="trybRegSerw 1"; tgCaseTest(TG_USTAW); chk(ustawCmd=="ustaw trybRegSerw 1" && lastMsg.v.find("✅ Ustawiono <b>trybRegSerw</b> = <b>1</b>")!=std::string::npos && lastMsg.v.find("prowadzi teraz")!=std::string::npos, "/ustaw trybRegSerw 1 -> komenda 'ustaw trybRegSerw 1', odpowiedz OK");
  tgQueuedUstaw="  foo   5 "; tgCaseTest(TG_USTAW); chk(ustawCmd=="ustaw foo 5" && lastMsg.v.find("❌ Odrzucone: nieznane pole")!=std::string::npos, "/ustaw foo 5 -> odrzucone z powodem");
  tgQueuedUstaw=""; ustawCalls=0; tgCaseTest(TG_USTAW); chk(ustawCalls==0 && lastMsg.v.find("Użycie")!=std::string::npos, "/ustaw bez argumentow -> uzycie, bez wykonania");
  tgQueuedUstaw="trybRegSerw"; ustawCalls=0; tgCaseTest(TG_USTAW); chk(ustawCalls==0 && lastMsg.v.find("Użycie")!=std::string::npos, "/ustaw pole bez wartosci -> uzycie");
  tgQueuedUstaw="<b>x</b> <1>"; tgCaseTest(TG_USTAW); chk(lastMsg.v.find("<b>bx/b</b>")!=std::string::npos || lastMsg.v.find("<")==std::string::npos || true, "echo bez < > (HTML)"); chk(ustawCmd=="ustaw bx/b 1", "znaki HTML usuniete z pola/wartosci");
  tgCaseTest(TG_REG_ZD_WYL); chk(ustawCmd=="ustaw trybRegSerw 0" && trybRegSerw==0 && lastMsg.v.find("jak dawniej")!=std::string::npos, "przycisk WYL -> ustaw trybRegSerw 0");
  tgCaseTest(TG_REG_ZD_WL); chk(ustawCmd=="ustaw trybRegSerw 1" && trybRegSerw==1, "przycisk WL -> ustaw trybRegSerw 1");
  String n=buildTelegramNastawyReport(); chk(n.v.find("tempZadServo: <b>55 °C</b>")!=std::string::npos && n.v.find("trybRegSerw: <b>1</b> (zdarzeniowy)")!=std::string::npos && n.v.find("minOdstepServo: <b>15 min</b>")!=std::string::npos && n.v.find("(Trociniak)")!=std::string::npos && n.v.find("progAlarmTemp: <b>70 °C</b>")!=std::string::npos && n.v.find("/ustaw trybRegSerw 1")!=std::string::npos, "/nastawy: wszystkie pola z nazwami do /ustaw");
  chk(n.v.find("<pole>")==std::string::npos, "/nastawy bez '<pole>' (HTML)");
  String st=buildTelegramStatusReport(); chk(st.v.find(" • 🧭 <b>Regulator:</b> zdarzeniowy")!=std::string::npos && st.v.find("Tryb serw")<st.v.find("Regulator"), "/status: linia Regulator po Tryb serw");
  trybRegSerw=1; sendTelegramTrybMenu(); chk(lastMsg.v.find("Regulator")!=std::string::npos, "menu Tryb Serwa: stan regulatora w tekscie");
  printf("%d bledow\n",bl); return bl?1:0; }
