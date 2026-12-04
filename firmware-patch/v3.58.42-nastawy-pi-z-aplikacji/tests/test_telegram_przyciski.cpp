// Test PC 3.58.32: menu nastaw z przyciskami -/+ (ust_<pole>_<wartosc>), parser callbacku, odswiezenie menu po nastawie,
// regresja /ustaw, /nastawy, przyciskow regulatora i linii w /status z 3.58.31.
// [3.58.36] zmiana trybu regulatora TYLKO przez menu wyboru (reg_menu -> reg_wyb_N) + TAK/NIE przy wylaczeniu (reg_wyl_tak/nie);
// zadnego przycisku ust_trybRegSerw_N / reg_zd_* w menu /nastawy i Tryb Serwa.
// Minimalna atrapa Arduino String + wykonajKomendePanelu(); fragmenty firmware wyciete 1:1 (wytnij_telegram.py).
// Klawiatury zapisywane do plikow kb_reg.json / kb_kat.json (walidacja JSON w uruchom_testy.sh).
#include <string>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <cstdlib>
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
  int indexOf(char c)const{auto p=v.find(c);return p==std::string::npos?-1:(int)p;} int lastIndexOf(char c)const{auto p=v.rfind(c);return p==std::string::npos?-1:(int)p;}
  String substring(int a)const{return String(v.substr(a));} String substring(int a,int b)const{return String(v.substr(a,b-a));}
  bool startsWith(const char*p)const{return v.rfind(p,0)==0;} char operator[](size_t i)const{return v[i];}
  void replace(const char*a,const char*b){size_t p=0;while((p=v.find(a,p))!=std::string::npos){v.replace(p,strlen(a),b);p+=strlen(b);}}
  const char* c_str()const{return v.c_str();}
};
#define F(x) String(x)
enum TgDeferCmd { TG_USTAW, TG_NASTAWY, TG_REG_ZD_WL, TG_REG_ZD_WYL, TG_USTAW_BTN, TG_NAST_MENU_REG, TG_NAST_MENU_KAT, TG_REG_MENU, TG_REG_WYL_CONFIRM };
byte temperatura_zadana_serwo=55, Histereza_Serwo=1, katMaxKlapy=36, katMinSyberka=45, Skok_Klapy=33, Skok_Syberka=10, Odchyl_Temp=3, Mnoznik=2, trybRegSerw=1, wyprzedzenieServo=30, minOdstepServo=15, piKp=80, piTi=20, tempMinTrociniak=40, progAlarmowyTemperatury=70, TrybSerwa=1;
int Wybor=1, pozycjaKlapa=36, pozycjaSyberek=90;
float temperaturaOgrzewania=51.5f, temperaturaOgrzewaniaSrednia=53.3f, temperaturaBojlera=47, temperaturaPaneluSlonecznego=0, temperaturaOgrzewania_Trociny=70, temperaturaOgrzewania_Powrot=41, temperaturaPomieszczenia=12, temperaturaNaZewnatrz=1.5f;
bool czujnikDymuWlaczonyTemperaturowo=false, czyAlarmAktywny=false, alarmOgrzewanieWlaczone=false, alarmPanelWlaczone=false, tgEnabled=true;
int czujnikDymuOdczyt=237; const char* FIRMWARE_VERSION="v3.58.32";
struct { int status(){return 3;} String SSID(){return "Pytka";} int RSSI(){return -84;} struct IP{String toString(){return "1.2.3.4";}}; IP localIP(){return IP();} } WiFi; const int WL_CONNECTED=3;
unsigned long millis(){return 2100000;}
String trybSerwaTekst(byte){return "AUTO";}
bool pompaJestWlaczona(){return false;}
String regulatorZdarzeniowyTelegram(){return trybRegSerw==1?String("🧭 <b>Regulator:</b> zdarzeniowy — rozruch\n"):String("🧭 <b>Regulator:</b> przy zmianie fazy pompy (jak dawniej)\n");}
String lastMsg, lastKb; int wyslane=0; bool sendTelegramMessage(const String&m,const String& kb="" ){lastMsg=m;lastKb=kb;wyslane++;return true;}
void zapiszLog(const String&m){printf("LOG %s\n",m.c_str());}
String tgQueuedUstaw;
String ostatnieZrodlo; void ustawZrodloUstawien(const char* z){ostatnieZrodlo=z;}   // [3.58.36] atrapa
int ustawCalls=0; String ustawCmd;
// atrapa: ustawia pola, ktore zna test; "foo" odrzuca
static void wykonajKomendePanelu(const String& cmd, bool& ok, String& blad){
  ustawCalls++; ustawCmd=cmd; ok=true;
  std::string c=cmd.v; size_t a=c.find(' '), b=c.rfind(' '); std::string pole=c.substr(a+1,b-a-1); int w=atoi(c.c_str()+b+1);
  if(pole=="trybRegSerw") trybRegSerw=w; else if(pole=="tempZadServo") temperatura_zadana_serwo=w; else if(pole=="wyprzedzenieServo") wyprzedzenieServo=w;
  else if(pole=="minOdstepServo") minOdstepServo=w; else if(pole=="progAlarmTemp") progAlarmowyTemperatury=w; else if(pole=="katMaxKlapy") katMaxKlapy=w;
  else if(pole=="wybor"){ if(w<1||w>3){ok=false;blad="wybor poza zakresem 1-3";} else Wybor=w; } else if(pole=="foo"){ok=false;blad="nieznane pole";}
}
#include "telegram_wycinek.h"
static bool ma(const String& s,const char* x){return s.v.find(x)!=std::string::npos;}
static int ile(const String& s,const char* x){int n=0;size_t p=0;while((p=s.v.find(x,p))!=std::string::npos){n++;p+=strlen(x);}return n;}
int main(){
  int bl=0; auto chk=[&](bool w,const char*c){printf("%s %s\n",w?"[OK]":"BLAD:",c); if(!w)bl++;};

  // --- parser callbacku ust_<pole>_<wartosc>
  String o;
  chk(tgParsujUstawPrzycisk("ust_tempZadServo_56", o) && o=="tempZadServo 56", "parser: ust_tempZadServo_56 -> 'tempZadServo 56'");
  chk(tgParsujUstawPrzycisk("ust_wyprzedzenieServo_120", o) && o=="wyprzedzenieServo 120", "parser: ust_wyprzedzenieServo_120 (25 znakow, < 64 B Telegrama)");
  chk(tgParsujUstawPrzycisk("ust_wybor_3", o) && o=="wybor 3", "parser: ust_wybor_3");
  chk(!tgParsujUstawPrzycisk("ust_", o) && !tgParsujUstawPrzycisk("ust_tempZadServo", o) && !tgParsujUstawPrzycisk("ust_tempZadServo_", o) && !tgParsujUstawPrzycisk("ust__5", o), "parser: puste pole/wartosc odrzucone");
  chk(!tgParsujUstawPrzycisk("ust_tempZad Servo_5", o) && !tgParsujUstawPrzycisk("ust_temp<b>_5", o) && !tgParsujUstawPrzycisk("ust_x_-5", o) && !tgParsujUstawPrzycisk("ust_x_5a", o) && !tgParsujUstawPrzycisk("ust_x_12345", o), "parser: spacje/HTML/minus/litery/5 cyfr odrzucone");
  chk(!tgParsujUstawPrzycisk("update", o) && !tgParsujUstawPrzycisk("nastawy", o) && !tgParsujUstawPrzycisk("tryb_menu", o), "parser: inne callbacki nie sa nastawa");

  // --- menu strona 1 (regulator i temperatury)
  wyslane=0; sendTelegramNastawyMenu(1); String kb1=lastKb;
  chk(wyslane==1 && ma(lastMsg,"NASTAWY SERW I REGULATORA") && ma(lastMsg,"Przyciski − / +"), "menu 1: tekst = raport nastaw + podpowiedz przyciskow");
  chk(ma(kb1,"\"callback_data\":\"ust_tempZadServo_54\"") && ma(kb1,"\"callback_data\":\"ust_tempZadServo_56\"") && ma(kb1,"🎯 zadana: 55 °C"), "menu 1: zadana 55 -> przyciski -1 (54) / +1 (56)");
  chk(ma(kb1,"\"ust_wyprzedzenieServo_25\"") && ma(kb1,"\"ust_wyprzedzenieServo_35\"") && ma(kb1,"\"ust_minOdstepServo_10\"") && ma(kb1,"\"ust_minOdstepServo_20\""), "menu 1: wyprzedzenie 30 -> 25/35, odstep 15 -> 10/20 (krok 5)");
  chk(ma(kb1,"\"ust_histerServo_0\"") && ma(kb1,"\"ust_histerServo_2\"") && ma(kb1,"\"ust_odchylTemp_2\"") && ma(kb1,"\"ust_odchylTemp_4\"") && ma(kb1,"\"ust_mnoznik_1\"") && ma(kb1,"\"ust_mnoznik_3\"") && ma(kb1,"\"ust_progAlarmTemp_65\"") && ma(kb1,"\"ust_progAlarmTemp_75\""), "menu 1: histereza/odchylenie/mnoznik/prog alarmu -/+");
  chk(!ma(kb1,"ust_trybRegSerw_") && !ma(kb1,"reg_zd_") && ma(kb1,"🧭 Regulator: ZDARZENIOWY — zmień tryb…\",\"callback_data\":\"reg_menu\"") && ile(kb1,"reg_menu")==1, "menu 1: regulator 1 -> JEDEN przycisk „zmień tryb…” (reg_menu), zadnego ust_trybRegSerw_N [3.58.36]");
  { trybRegSerw = 2; sendTelegramNastawyMenu(1); String kbPI = lastKb; chk(!ma(kbPI,"ust_trybRegSerw_") && ma(kbPI,"Regulator: PI NA POWIETRZU — zmień tryb…") && ma(kbPI,"\"reg_menu\""), "menu 1: regulator 2 (PI) -> przycisk „zmień tryb…”, bez ust_trybRegSerw_0 [3.58.36]");
    // [3.58.35] nastawy wg trybu: PI -> bez histerezy/odstepu/odchylenia/mnoznika, z wyprzedzeniem i zadana
    chk(!ma(kbPI,"ust_histerServo") && !ma(kbPI,"ust_minOdstepServo") && !ma(kbPI,"ust_odchylTemp") && !ma(kbPI,"ust_mnoznik") && ma(kbPI,"ust_wyprzedzenieServo") && ma(kbPI,"ust_tempZadServo") && ma(kbPI,"ust_progAlarmTemp"), "menu 1 PI: schowane histereza/odstep/odchylenie/mnoznik, sa zadana/wyprzedzenie/prog [3.58.35]");
    chk(ile(kbPI,"callback_data")==25-4*3+2*3, "menu 1 PI: 19 przyciskow (25 - 4 wiersze po 3 + [3.58.42] 2 wiersze piKp/piTi)");
    chk(ma(kbPI,"\"ust_piKp_70\"") && ma(kbPI,"\"ust_piKp_90\"") && ma(kbPI,"\"ust_piTi_10\"") && ma(kbPI,"\"ust_piTi_30\"") && ma(kbPI,"Kp ×1000") && ma(kbPI,"∫ Ti"), "menu 1 PI: wiersze Kp 80 -> 70/90, Ti 20 -> 10/30 (krok 10) [3.58.42]");
    chk(ma(lastMsg,"piKp: <b>80</b> (x1000) | piTi: <b>20 min</b>"), "raport PI: linia piKp/piTi [3.58.42]");
    chk(tgParsujUstawPrzycisk("ust_piTi_120", o) && o=="piTi 120", "parser: ust_piTi_120 [3.58.42]");
    chk(!ma(lastMsg,"histerServo:") && !ma(lastMsg,"skokKlapy:") && !ma(lastMsg,"mnoznik:") && ma(lastMsg,"wyprzedzenieServo: <b>30 min</b>") && !ma(lastMsg,"minOdstepServo: <b>") && ma(lastMsg,"bez znaczenia w tym trybie") && ma(lastMsg,"histerServo, minOdstepServo, skokKlapy, skokSyberka, odchylTemp, mnoznik"), "raport PI: tylko uzywane + linia 'bez znaczenia w tym trybie: histerServo, minOdstepServo, skokKlapy, skokSyberka, odchylTemp, mnoznik' [3.58.35]");
    sendTelegramNastawyMenu(2); String kb2PI = lastKb;
    chk(!ma(kb2PI,"ust_skokKlapy") && !ma(kb2PI,"ust_skokSyberka") && ma(kb2PI,"ust_katMaxKlapy") && ma(kb2PI,"ust_katMinSyberka") && ma(kb2PI,"ust_tempMinTrociniak"), "menu 2 PI: bez skokow, sa katy i pompa [3.58.35]");
    trybRegSerw = 0; sendTelegramNastawyMenu(1); String kb0 = lastKb;
    chk(!ma(kb0,"ust_wyprzedzenieServo") && !ma(kb0,"ust_minOdstepServo") && ma(kb0,"ust_histerServo") && ma(kb0,"ust_odchylTemp") && ma(kb0,"ust_mnoznik") && ma(lastMsg,"bez znaczenia w tym trybie (schowane, wrócą po zmianie trybu): wyprzedzenieServo, minOdstepServo"), "menu 1 tryb 0: bez wyprzedzenia/odstepu, reszta jest [3.58.35]");
    sendTelegramNastawyMenu(2); chk(ma(lastKb,"ust_skokKlapy") && ma(lastKb,"ust_skokSyberka"), "menu 2 tryb 0: skoki sa [3.58.35]");
    trybRegSerw = 1; sendTelegramNastawyMenu(1); chk(ma(lastMsg,"zmianie trybu): piKp, piTi\n") && !ma(lastMsg,"piKp: <b>") && !ma(lastKb,"ust_piKp_") && ma(lastMsg,"histerServo: <b>1 °C</b>") && ma(lastMsg,"minOdstepServo: <b>15 min</b>"), "raport tryb 1: wszystkie nastawy krokowe, 'bez znaczenia' tylko piKp, piTi [3.58.35][3.58.42]");
    chk(nastawaRegUzywana("tempZadServo", 2) && nastawaRegUzywana("katMaxKlapy", 2) && nastawaRegUzywana("katMinSyberka", 0) && nastawaRegUzywana("progAlarmTemp", 2) && !nastawaRegUzywana("wyprzedzenieServo", 0) && nastawaRegUzywana("wyprzedzenieServo", 2) && !nastawaRegUzywana("minOdstepServo", 2) && nastawaRegUzywana("minOdstepServo", 1), "tabela nastawaRegUzywana: zadana/katy/prog zawsze, wyprzedzenie 1+2, odstep tylko 1 [3.58.35]");
  }
  chk(ma(kb1,"\"callback_data\":\"nast_kat\"") && ma(kb1,"\"callback_data\":\"tryb_menu\"") && ma(kb1,"\"callback_data\":\"menu\"") && ile(kb1,"\"callback_data\":\"nast_reg\"")==7, "menu 1: nawigacja (nast_kat, tryb_menu, menu) + 7 srodkowych 'odswiez'");
  chk(ile(kb1,"callback_data")==25 && !ma(kb1,"ust_katMaxKlapy"), "menu 1: 25 przyciskow, bez pol strony 2");
  FILE* f=fopen("kb_reg.json","w"); fputs(kb1.c_str(),f); fclose(f);

  // --- menu strona 2 (katy, skoki, pompa)
  sendTelegramNastawyMenu(2); String kb2=lastKb;
  chk(ma(kb2,"\"ust_katMaxKlapy_33\"") && ma(kb2,"\"ust_katMaxKlapy_39\"") && ma(kb2,"\"ust_katMinSyberka_40\"") && ma(kb2,"\"ust_katMinSyberka_50\""), "menu 2: kat klapy 36 -> 33/39, kat syberka 45 -> 40/50");
  chk(ma(kb2,"\"ust_skokKlapy_30\"") && ma(kb2,"\"ust_skokKlapy_36\"") && ma(kb2,"\"ust_skokSyberka_8\"") && ma(kb2,"\"ust_skokSyberka_12\"") && ma(kb2,"\"ust_tempMinTrociniak_39\"") && ma(kb2,"\"ust_tempMinTrociniak_41\""), "menu 2: skoki i min T trociniaka -/+");
  chk(ma(kb2,"✅ Trociniak\",\"callback_data\":\"ust_wybor_1\"") && ma(kb2,"🚰 Kopciuch\",\"callback_data\":\"ust_wybor_2\"") && ma(kb2,"🚰 Auto\",\"callback_data\":\"ust_wybor_3\""), "menu 2: wybor pompy z zaznaczeniem aktualnego");
  chk(ma(kb2,"\"callback_data\":\"nast_reg\"") && ile(kb2,"\"callback_data\":\"nast_kat\"")==5 && !ma(kb2,"ust_tempZadServo"), "menu 2: nawigacja do strony 1, bez pol strony 1");
  f=fopen("kb_kat.json","w"); fputs(kb2.c_str(),f); fclose(f);

  // --- przyciecie do zakresu
  temperatura_zadana_serwo=100; progAlarmowyTemperatury=2; minOdstepServo=1; sendTelegramNastawyMenu(1);
  chk(ma(lastKb,"\"ust_tempZadServo_100\"") && ma(lastKb,"\"ust_tempZadServo_99\"") && ma(lastKb,"\"ust_progAlarmTemp_0\"") && ma(lastKb,"\"ust_minOdstepServo_1\"") && ma(lastKb,"\"ust_minOdstepServo_6\""), "granice: + przy 100 -> 100, - przy 2 (krok 5) -> 0, - przy 1 -> 1");
  temperatura_zadana_serwo=55; progAlarmowyTemperatury=70; minOdstepServo=15;

  // --- nastawa z przycisku: wykonanie + odswiezone menu z naglowkiem
  wyslane=0; ustawCalls=0; tgQueuedUstaw="tempZadServo 56"; tgCaseTest(TG_USTAW_BTN);
  chk(ustawCalls==1 && ustawCmd=="ustaw tempZadServo 56", "przycisk +1 zadana -> wykonajKomendePanelu('ustaw tempZadServo 56') (ta sama sciezka co Firebase)");
  chk(wyslane==1 && lastMsg.v.rfind("✅ Ustawiono <b>tempZadServo</b> = <b>56</b>\n\n",0)==0 && ma(lastMsg,"tempZadServo: <b>56 °C</b>"), "przycisk: JEDNA wiadomosc = naglowek ✅ + raport ze swieza wartoscia 56");
  chk(ma(lastKb,"\"ust_tempZadServo_55\"") && ma(lastKb,"\"ust_tempZadServo_57\"") && ma(lastKb,"🎯 zadana: 56 °C"), "przycisk: klawiatura przeliczona wokol 56 (55/57)");
  tgQueuedUstaw="katMaxKlapy 39"; tgCaseTest(TG_USTAW_BTN);
  chk(katMaxKlapy==39 && ma(lastKb,"\"ust_katMaxKlapy_42\"") && !ma(lastKb,"ust_tempZadServo"), "przycisk z pola strony 2 -> odsylana strona 2");
  tgQueuedUstaw="wybor 2"; tgCaseTest(TG_USTAW_BTN);
  chk(Wybor==2 && ma(lastKb,"✅ Kopciuch") && ma(lastKb,"🚰 Trociniak"), "przycisk wybor 2 -> Kopciuch zaznaczony");
  tgQueuedUstaw="trybRegSerw 0"; tgCaseTest(TG_USTAW_BTN);
  chk(trybRegSerw==0 && !ma(lastKb,"ust_trybRegSerw_") && ma(lastKb,"Regulator: jak dawniej (wyłączony) — zmień tryb…") && ma(lastKb,"\"reg_menu\"") && ma(lastMsg,"✅ Ustawiono <b>trybRegSerw</b> = <b>0</b>") && ostatnieZrodlo=="tg", "reg_wyl_tak (TG_USTAW_BTN trybRegSerw 0) -> menu z „zmień tryb…”, zrodlo=tg [3.58.36]");
  tgQueuedUstaw="foo 5"; wyslane=0; tgCaseTest(TG_USTAW_BTN);
  chk(wyslane==1 && lastMsg.v.rfind("❌ Odrzucone: nieznane pole\n\n",0)==0 && ma(lastKb,"inline_keyboard"), "przycisk odrzucony -> naglowek ❌ + menu (mozna klikac dalej)");
  tgQueuedUstaw="wybor 9"; tgCaseTest(TG_USTAW_BTN);
  chk(Wybor==2 && ma(lastMsg,"❌ Odrzucone: wybor poza zakresem 1-3") && ma(lastKb,"✅ Kopciuch"), "przycisk poza zakresem -> odrzucone przez ustawParametrPieca, menu strony 2");

  // --- menu nastaw z kolejki
  wyslane=0; tgCaseTest(TG_NASTAWY); chk(wyslane==1 && ma(lastKb,"ust_tempZadServo") && ma(lastMsg,"NASTAWY SERW"), "/nastawy i przycisk 'nastawy' -> menu strony 1 z przyciskami");
  tgCaseTest(TG_NAST_MENU_KAT); chk(ma(lastKb,"ust_katMaxKlapy"), "nast_kat -> strona 2");
  tgCaseTest(TG_NAST_MENU_REG); chk(ma(lastKb,"ust_tempZadServo"), "nast_reg -> strona 1");

  // --- regresja 3.58.31: /ustaw tekstowy, przyciski WL/WYL, /status, Tryb Serwa
  trybRegSerw=1; wyslane=0; tgQueuedUstaw="trybRegSerw 1"; tgCaseTest(TG_USTAW);
  chk(wyslane==1 && lastKb.length()==0 && ma(lastMsg,"✅ Ustawiono <b>trybRegSerw</b> = <b>1</b>") && ma(lastMsg,"prowadzi teraz") && ma(lastMsg,"Regulator:"), "/ustaw (tekst): odpowiedz jak w 3.58.31 (bez klawiatury, z linia regulatora)");
  tgQueuedUstaw="  foo   5 "; tgCaseTest(TG_USTAW); chk(ustawCmd=="ustaw foo 5" && ma(lastMsg,"❌ Odrzucone: nieznane pole") && ma(lastMsg,"Pola i zakresy: /nastawy"), "/ustaw foo 5 -> odrzucone z powodem");
  tgQueuedUstaw=""; ustawCalls=0; tgCaseTest(TG_USTAW); chk(ustawCalls==0 && ma(lastMsg,"Użycie"), "/ustaw bez argumentow -> uzycie, bez wykonania");
  tgQueuedUstaw="<b>x</b> <1>"; tgCaseTest(TG_USTAW); chk(ustawCmd=="ustaw bx/b 1", "znaki HTML usuniete z pola/wartosci");
  tgCaseTest(TG_REG_ZD_WYL); chk(ustawCmd=="ustaw trybRegSerw 0" && trybRegSerw==0 && ma(lastMsg,"jak dawniej"), "przycisk Tryb Serwa WYL -> ustaw trybRegSerw 0");
  tgCaseTest(TG_REG_ZD_WL); chk(ustawCmd=="ustaw trybRegSerw 1" && trybRegSerw==1, "przycisk Tryb Serwa WL -> ustaw trybRegSerw 1");
  temperatura_zadana_serwo=55; String n=buildTelegramNastawyReport(); chk(ma(n,"tempZadServo: <b>55 °C</b>") && ma(n,"trybRegSerw: <b>1</b> (zdarzeniowy)") && ma(n,"minOdstepServo: <b>15 min</b>") && ma(n,"/ustaw trybRegSerw 1") && !ma(n,"<pole>"), "raport nastaw: pola + podpowiedz, bez '<pole>'");
  String st=buildTelegramStatusReport(); chk(ma(st," • 🧭 <b>Regulator:</b> zdarzeniowy") && st.v.find("Tryb serw")<st.v.find("Regulator"), "/status: linia Regulator po Tryb serw");
  sendTelegramTrybMenu(); chk(ma(lastKb,"\"callback_data\":\"nastawy\"") && ma(lastKb,"Nastawy − / +") && !ma(lastKb,"reg_zd_") && !ma(lastKb,"ust_trybRegSerw_") && ma(lastKb,"Regulator: ZDARZENIOWY — zmień tryb…\",\"callback_data\":\"reg_menu\"") && ile(lastKb,"reg_menu")==1, "menu Tryb Serwa: Nastawy -/+ i JEDEN przycisk „zmień tryb…” (bez reg_zd_wl/wyl, bez PI) [3.58.36]");

  // --- [3.58.36] menu wyboru trybu regulatora + potwierdzenie wylaczenia
  trybRegSerw=1; wyslane=0; ustawCalls=0; tgCaseTest(TG_REG_MENU);
  chk(wyslane==1 && ustawCalls==0 && ma(lastMsg,"Tryb regulatora serw") && ma(lastMsg,"Obecnie: <b>ZDARZENIOWY</b>") && ma(lastMsg,"wyłączenie (0) wymaga jeszcze potwierdzenia"), "reg_menu: tekst z obecnym trybem i opisem 0/1/2, NIC nie zmienia [3.58.36]");
  chk(ma(lastKb,"✅ 1 — zdarzeniowy\",\"callback_data\":\"reg_menu\"") && !ma(lastKb,"\"reg_wyb_1\"") && ma(lastKb,"2 — PI na powietrzu\",\"callback_data\":\"reg_wyb_2\"") && ma(lastKb,"⛔ 0 — wyłącz regulator (jak dawniej)\",\"callback_data\":\"reg_wyb_0\"") && ma(lastKb,"Anuluj (nic nie zmieniaj)\",\"callback_data\":\"nast_reg\"") && ile(lastKb,"callback_data")==4, "reg_menu tryb 1: biezacy ✅ nieaktywny, reg_wyb_2, reg_wyb_0 (⛔), Anuluj -> nast_reg; 4 przyciski [3.58.36]");
  FILE* f3=fopen("kb_regmenu.json","w"); fputs(lastKb.c_str(),f3); fclose(f3);
  trybRegSerw=0; tgCaseTest(TG_REG_MENU); chk(ma(lastKb,"✅ 0 — wyłącz regulator (jak dawniej)\",\"callback_data\":\"reg_menu\"") && ma(lastKb,"\"reg_wyb_1\"") && ma(lastKb,"\"reg_wyb_2\"") && !ma(lastKb,"\"reg_wyb_0\"") && ma(lastMsg,"Obecnie: <b>jak dawniej (wyłączony)</b>"), "reg_menu tryb 0: 0 nieaktywne, 1 i 2 aktywne [3.58.36]");
  trybRegSerw=2; tgCaseTest(TG_REG_MENU); chk(ma(lastKb,"✅ 2 — PI na powietrzu\",\"callback_data\":\"reg_menu\"") && ma(lastKb,"\"reg_wyb_1\"") && ma(lastKb,"\"reg_wyb_0\""), "reg_menu tryb 2: 2 nieaktywne [3.58.36]");
  wyslane=0; ustawCalls=0; tgCaseTest(TG_REG_WYL_CONFIRM);
  chk(wyslane==1 && ustawCalls==0 && trybRegSerw==2 && ma(lastMsg,"Wyłączyć regulator serw?") && ma(lastMsg,"Obecnie: <b>PI NA POWIETRZU</b>") && ma(lastKb,"TAK — wyłącz regulator\",\"callback_data\":\"reg_wyl_tak\"") && ma(lastKb,"NIE — zostaw\",\"callback_data\":\"reg_wyl_nie\"") && ile(lastKb,"callback_data")==2, "reg_wyb_0 -> pytanie TAK/NIE, regulator NIE zmieniony [3.58.36]");
  FILE* f4=fopen("kb_regwyl.json","w"); fputs(lastKb.c_str(),f4); fclose(f4);
  tgQueuedUstaw="trybRegSerw 2"; trybRegSerw=1; tgCaseTest(TG_USTAW_BTN); chk(trybRegSerw==2 && ma(lastMsg,"✅ Ustawiono <b>trybRegSerw</b> = <b>2</b>") && ma(lastKb,"Regulator: PI NA POWIETRZU — zmień tryb…"), "reg_wyb_2 (TG_USTAW_BTN trybRegSerw 2) -> PI, menu odswiezone [3.58.36]");
  tgQueuedUstaw="trybRegSerw 2"; trybRegSerw=1; tgCaseTest(TG_USTAW); chk(trybRegSerw==2 && ma(lastMsg,"regulator PI na powietrzu (3.58.34)"), "/ustaw trybRegSerw 2 (tekst): opis trybu 2 poprawny (bylo: „jak dawniej”) [3.58.36]");
  tgQueuedUstaw="trybRegSerw 0"; tgCaseTest(TG_USTAW); chk(trybRegSerw==0 && ma(lastMsg,"jak dawniej"), "/ustaw trybRegSerw 0 (tekst): opis „jak dawniej” [3.58.36]");
  printf("%d bledow\n",bl); return bl?1:0; }
