// =====================================================================
// CZUJNIK WILGOTNOSCI ZIARNA NIR - FIRMWARE  wer. 7
// Zsynchronizowany z dokumentacja wer. 8 (8.12.2026).
//
// UWAGA NA NAZWE PLIKU: "firmware_nir_wer4.ino" to nazwa HISTORYCZNA.
// Firmware w srodku jest w wersji 6 - nazwy nie zmieniam, bo Arduino IDE
// wymaga, zeby plik .ino nazywal sie tak jak folder szkicu, a ten folder
// jest juz na dyskach uzytkownika. Numer wersji czytaj z tej linii, nie
// z nazwy pliku.
//
// CO SIE ZMIENILO W WER. 6 (tura 55-56) - NAJWAZNIEJSZE:
//   - I_TYP_uA = {82.11, 63.82, 87.54, 13.74} - PO POPRAWKACH E4 i E1.
//     Zrodlo: stale_projektu.licz() (resp() z noty BPW34 Fig. 7).
//     UWAGA: Ch4 ma teraz tylko 13,7 uA, czyli 13 % zakresu i SNR 24.
//     (Bylo "SNR 44" - poprawione 8.12.2026: 44 liczylo sie z zawyzona
//      czuloscia widmowa Ch3 mnozona przez wszystkie kanaly.)
//     To wystarcza, ale bez zapasu - przy slabszej diodzie Ch4 zejdzie
//     pod 10 % i wtedy potrzebny bedzie GAIN_SIXTEEN.
//   - Jedna wartosc Rf = 4,7 kOhm dla wszystkich czterech kanalow.
//   - PGA +-0,512 V (nie +-1,024 V): najwyzszy kanal to 80 % zakresu
//     (411 mV z 512 mV). Wczesniej stalo tu "47 %" - to byla wartosc
//     sprzed poprawki E4, jeszcze z fotopradami zanizonymi o dzielnik 0,78.
//
// CO SIE ZMIENILO W WER. 4 (nadal aktualne):
//   0a. Rf JEST JEDEN: 4,7 kOhm, wspolny dla wszystkich kanalow.
//       Rozne poziomy sygnalu (1,60 / 1,04 / 0,33 / 0,19 V) zalatwia
//       przelaczanie ZAKRESU PGA (0,256 / 0,512 / 1,024 / 2,048 V),
//       ktore i tak jest w measureChannelAuto_mV. Wczesniejsza wersja
//       miala osobny Rf na kanal - to bylo niepotrzebne i komplikowalo
//       plytke. Szczegoly: dokument 03, rozdz. 9-10.
//   0b. Auto-gain NIE MOZE startowac od +-0,256 V. Przy wzorcu PTFE
//       (odbicie ~0,99) sygnal jest ~1,4x wiekszy niz przy ziarnie
//       (R ~ 0,72), wiec pomiar "rozpoznawczy" obcinal sie na FS i
//       wybieral za niski zakres. Teraz start od +-1,024 V.
//   0c. Napiecie mierzone jest na wyjsciu TIA. Poniewaz Rf jest wspolny,
//       stosunek napiec = stosunek pradu - dzielenie przez Rf sie skraca.
//       Zostawiona jest jawna forma, zeby w kodzie bylo widac, ze liczy
//       sie prad, a nie napiecie.
//
// CO SIE ZMIENILO WOBEC WERSJI Z ZIP-a "paczka-pl":
//   1. Rf = 4,7 kOhm (NIE 10 MOhm). Poprzednia wersja byla o 3 rzedy
//      wielkosci niedopasowana do wybranego wzmocnienia - na plytce
//      z Rf 4,7k firmware "myślal", ze ma 10M i skalowal zle.
//   2. Usunieta koncepcja "refGainRatio" (przelaczanie Rf miedzy
//      wzorcem PTFE a ziarnem). Przy Rf 4,7 kOhm sygnal PTFE tez sie
//      miesci w zakresie, wiec przelaczanie jest niepotrzebne - a bylo
//      zrodlem bledu. Zostaje jeden Rf, jedna kalibracja.
//   3. Normalizacja liczona jako R = (V_ziarno / V_PTFE) * R_PTFE,
//      bez zadnych stalych "100x" wpisywanych z reki.
//   4. Dodana kompensacja temperatury (DS18B20 obowiazkowy).
//   5. Progi przesterowania liczone z rzeczywistego zakresu PGA,
//      a nie z jednej stalej 2950 mV.
//   6. Dobor wzmocnienia PGA: kolejnosc progów byla odwrotna
//      (najpierw +/-4,096 V), co przy slabym sygnale dawalo 3 bitty
//      mniej niz trzeba. Teraz start od najczulszego zakresu.
//
// CZEGO NIE ROZWIAZUJE (swiadomie): ubicia probki. To kwestia
// mechaniczna (stala miarka + docisk) i kalibracji, nie kodu.
// =====================================================================

#include <Wire.h>
#include <Adafruit_ADS1X15.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <math.h>

// =====================================================================
// WYBIERZ PROFIL DIOD LED (odkomentuj DOKLADNIE JEDNA linie!):
// =====================================================================
#define PROFILE_PL_ETAP1   // 100% Polska (TME): 880nm (LL-503) + 940nm (TSAL6400)
// #define PROFILE_PL_MIX  // Polecany: 880nm + 940nm (TME) + 3x970nm (Thorlabs) + 1050nm (RS PL/Thorlabs)
// #define PROFILE_PL_LASER// 100% PL z laserem 980nm (LCU982561A, klasa 3B!) + 1050nm (RS PL)
// #define PROFILE_REF_4LED// Referencyjny Thorlabs: 910 / 930 / 970 / 1050 nm

#if defined(PROFILE_PL_ETAP1)
  const int   NUM_CH       = 2;
  const int   PIN_LED[4]   = { 25, 26, -1, -1 }; // 0: 880nm, 1: 940nm
  const char* NAME_LED[4]  = { "880nm", "940nm", "-", "-" };
  const float LAMBDA_NM[4] = { 880.0f, 940.0f, 0.0f, 0.0f };
  const char* PROFILE_NAME = "PL ETAP 1 (TME: 880 + 940 nm)";
#elif defined(PROFILE_PL_MIX)
  const int   NUM_CH       = 4;
  const int   PIN_LED[4]   = { 25, 26, 27, 14 }; // 0:880, 1:940, 2:970, 3:1050
  const char* NAME_LED[4]  = { "880nm", "940nm", "970nm", "1050nm" };
  const float LAMBDA_NM[4] = { 880.0f, 940.0f, 970.0f, 1050.0f };
  const char* PROFILE_NAME = "PL MIESZANY (880/940 TME + 970 + 1050 nm)";
#elif defined(PROFILE_PL_LASER)
  const int   NUM_CH       = 4;
  const int   PIN_LED[4]   = { 25, 26, 27, 14 }; // GPIO27 -> wejscie ENABLE sterownika lasera!
  const char* NAME_LED[4]  = { "880nm", "940nm", "980nm_L", "1050nm" };
  const float LAMBDA_NM[4] = { 880.0f, 940.0f, 980.0f, 1050.0f };
  const char* PROFILE_NAME = "PL 100% LASER (880/940 + 980nm 3B + 1050 nm)";
#else
  const int   NUM_CH       = 4;
  const int   PIN_LED[4]   = { 25, 26, 27, 14 }; // 0:910, 1:930, 2:970, 3:1050
  const char* NAME_LED[4]  = { "910nm", "930nm", "970nm", "1050nm" };
  const float LAMBDA_NM[4] = { 910.0f, 930.0f, 970.0f, 1050.0f };
  const char* PROFILE_NAME = "REF 4-LED Thorlabs (910/930/970/1050 nm)";
#endif

const int PIN_DS18B20 = 4;
const int PIN_LID_SW  = 32; // zwarty do GND gdy klapka ZAMKNIETA (ochrona oczu!)

Adafruit_ADS1115 ads;
OneWire oneWire(PIN_DS18B20);
DallasTemperature tempSensor(&oneWire);

// --- Rezystor sprzezenia TIA - JEDEN, WSPOLNY (wer. 4, poprawione) ---
// Wartosc: 4,7 kOhm, 1 %, 0,1 W, SMD 0805. Z dokumentu 03 rozdz. 9.4.
// Poprzednia wersja miala osobny Rf na kanal - to bylo NIE POTRZEBNE.
// WER. 6 (tura 55): po przebudowie optyki (pierscien R = 10 mm, okno
// fi 40 mm, kat 35,5 st. - dokument 01 rozdz. 3) WSZYSTKIE kanaly mieszcza
// sie na JEDNYM zakresie PGA +-0,512 V. Nie ma potrzeby przelaczac zakresu
// miedzy kanalami - jeden pomiar na kanal wystarcza.
//   Ch1 82,1 uA -> 386 mV -> 75 % skali
//   Ch2 63,8 uA -> 300 mV -> 59 % skali
//   Ch3 87,5 uA -> 411 mV -> 80 % skali  <- najblizej sufitu
//   Ch4 13,7 uA ->  65 mV -> 13 % skali
// Funkcja measureChannelAuto_mV zostaje jako ZABEZPIECZENIE: jesli po
// montazu okaze sie, ze ktorys kanal jest mocniejszy niz zakladal MC
// (rozrzut mocy diod +-20 %, wzorzec PTFE 1,4x jasniejszy od ziarna),
// sama wybierze wyzszy zakres. PO POPRAWCE E1 (tura 69) PRZELACZA i to jest
// normalne: ziarno Ch3 = 411 mV (80 % zakresu +-0,512 V), wzorzec PTFE =
// 576 mV (113 %), wiec wzorzec idzie na +-1,024 V. Bezpieczne, bo R liczy
// sie z napiec bezwzglednych [mV], a nie z surowych LSB.
const float Rf_ohm = 4700.0f;
// WER. 7 (tura 69): fotoprady PO DWÓCH poprawkach naraz:
//   E4 - odbicie ziarna liczone dwa razy (raz jako R, raz jako RHO=0,78),
//        przez co stare 50.9/42.1/49.9/25.4 byly o 1,37x za niskie;
//   E1 - krzywa czulosci BPW34 byla MOJA, nie z noty Fig. 7. Nota daje
//        R(1050) = 0,14 zamiast 0,42, czyli 3x mniej niz zakladalem.
// Skutek E1: Ch4 spada z 34,8 do 13,7 uA (kanal referencyjny!), Ch3 rosnie
// do 87,5 uA bo jego czulosc wzgl. byla zanizona o 13 %.
// Teraz wartosci biora sie wprost z dokumentacja/stale_projektu.py, funkcja licz().
// Kontrola: test_spojnosci.py, KONTROLA 3b - porownuje te stale z modelem.
const float I_TYP_uA[4] = { 82.11f, 63.82f, 87.54f, 13.74f };

// Wzorzec PTFE - mierzony przy KAZDYM pomiarze (komenda 'r').
// To normalizuje moc lasera i brud na oknie.
// Wer. 4: start od NAN, nie od 1000 mV. Stara wartosc 1000 mV byla
// "zapasem", ktory dawal R = 0,075 i A = 1,12 - czyli WIARYGODNIE
// wygladajaca bzdure, gdy ktos zapomnial zmierzyc wzorzec. Teraz
// firmware odmawia policzenia R, dopoki 'r' nie zostanie wykonane.
float refPTFE_mV[4] = { NAN, NAN, NAN, NAN };

// Przykladowe puste wspolczynniki (WPISZ WLASNE po kalibracji!)
// WZOR JEST JEDEN - ten, ktory faktycznie liczy kod w petli (komenda 'm'):
//   Wilgotnosc[%] = c0 + c1*A0 + c2*A1 + c3*dA_H2O + c4*(T - 20) + c5
// gdzie dA_H2O to cecha wodna liczona z A0, A2, A3 (patrz kod 'm').
//
// POPRAWIONE 8.12.2026: poprzedni komentarz mowil
//   "c0 + c1*A0 + c2*A1 + c3*A2 + c4*A3 + c5*(T - 20)"
// czyli 7 skladnikow i indeksy przesuniete o jeden wzgledem tablicy [6].
// Ktos wpisujacy wspolczynniki z tego komentarza trafilby o jedno pole
// obok - a blad wyszedlby dopiero na kalibracji, po dniach pracy.
float calPszenica[6] = { 0, 0, 0, 0, 0, 0 };

bool isLidClosed() {
  return digitalRead(PIN_LID_SW) == LOW;
}

void allLedsOff() {
  for (int i = 0; i < NUM_CH; i++) {
    if (PIN_LED[i] >= 0) digitalWrite(PIN_LED[i], LOW);
  }
}

// Usredniony odczyt roznicowy AIN0 - AIN1 w mV (znosi V_bias = +0,26 V)
float readDiff_mV(int samples) {
  double sum = 0.0;
  for (int i = 0; i < samples; i++) {
    int16_t raw = ads.readADC_Differential_0_1();
    sum += ads.computeVolts(raw) * 1000.0;
  }
  return (float)(sum / samples);
}

// Detekcja synchroniczna: (LIGHT - srednie DARK przed i po) x cycles
// Znosi offset DC wzmacniacza (nawet ±4,5 mV w MCP6002-I/P!) i stale swiatlo otoczenia.
float measureChannel_mV(int ch, int cycles = 15, int settleMs = 25) {
  if (PIN_LED[ch] < 0) return NAN;
  double acc = 0.0;
  for (int c = 0; c < cycles; c++) {
    if (!isLidClosed()) {
      allLedsOff();
      return NAN;
    }
    digitalWrite(PIN_LED[ch], LOW);
    delay(settleMs);
    float dark1 = readDiff_mV(4);

    digitalWrite(PIN_LED[ch], HIGH);
    delay(settleMs); // dla Rf=100MΩ, Cf=10pF: tau = 1 ms -> 25 ms daje pelne ustalenie
    float light = readDiff_mV(4);

    digitalWrite(PIN_LED[ch], LOW);
    delay(settleMs);
    float dark2 = readDiff_mV(4);

    acc += (light - 0.5f * (dark1 + dark2));
  }
  return (float)(acc / cycles);
}

// Zakresy PGA ADS1115 [V] i odpowiadajace im wzmocnienia
const float PGA_FS[5]  = { 0.256f, 0.512f, 1.024f, 2.048f, 4.096f };
const int   PGA_GAIN[5] = { GAIN_SIXTEEN, GAIN_EIGHT, GAIN_FOUR, GAIN_TWO, GAIN_ONE };

// Dobor wzmocnienia: wybieramy NAJCZULSZYZ zakres, ktory jeszcze nie
// obcina sygnalu, z 15 % zapasu. Poprzednia wersja startowala od
// +-4,096 V i schodzila w dol tylko przy bardzo malym sygnale - przez
// co typowy sygnal 745 mV byl mierzony na zakresie +-1,024 V, choc
// moglby byc na +-0,8 V. Teraz startujemy od dolu.
float measureChannelAuto_mV(int ch) {
  // Start od +-1,024 V (wer. 4, punkt 0b). Wzorzec PTFE daje ~1,4x
  // wiekszy sygnal niz ziarno, a najwiekszy kanal ma 248 mV przy ziarnie,
  // czyli ~347 mV przy PTFE. Start od +-0,256 V moglby obciac ten pomiar
  // na FS i wybrac za niski zakres. +-1,024 V jest bezpieczne i nadal
  // daje LSB 31 uV, czyli 100x mniej niz sygnal na 1 % wilgotnosci.
  ads.setGain(GAIN_FOUR);              // ±1,024 V
  float v = measureChannel_mV(ch, 3, 25);
  if (isnan(v)) return NAN;
  float a = fabsf(v);

  int idx = 4;                          // domyslnie +-4,096 V
  for (int i = 0; i < 5; i++) {
    if (a < PGA_FS[i] * 0.85f) { idx = i; break; }
  }
  ads.setGain(PGA_GAIN[idx]);

  // Jesli sygnal przekracza wybrany zakres, ADC nasyca sie na FS.
  // Wykrywamy to po wyniku bliskim FS i zglaszamy - lepiej wiedziec.
  float out = measureChannel_mV(ch, 15, 25);
  if (fabsf(out) > PGA_FS[idx] * 0.97f) {
    Serial.printf("  UWAGA: kanal %d nasycony (%.1f mV przy zakresie +-%.3f V)\n",
                  ch, out, PGA_FS[idx]);
  }
  return out;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_LID_SW, INPUT_PULLUP);
  for (int i = 0; i < NUM_CH; i++) {
    if (PIN_LED[i] >= 0) {
      pinMode(PIN_LED[i], OUTPUT);
      digitalWrite(PIN_LED[i], LOW);
    }
  }
  Wire.begin(21, 22);
  if (!ads.begin(0x48)) {
    Serial.println("BLAD: Nie wykryto ADS1115 pod adresem 0x48!");
    while (1) delay(500);
  }
  ads.setDataRate(RATE_ADS1115_128SPS); // dobre tlumienie szumu ~7,8 ms/probke
  tempSensor.begin();

  Serial.print("\n=== NIT Analizator Zboz — ");
  Serial.print(PROFILE_NAME);
  Serial.println(" ===");
  Serial.println("Komendy: 'r' = wzorzec PTFE | 'm' = pomiar ziarna | 'g' = konfiguracja | 'd' = test ciemny");
  Serial.printf("CSV_HDR;T_C;mV_%s;mV_%s;mV_%s;mV_%s;A0;A1;A2;A3;dA_H2O;MC_pct\n",
                NAME_LED[0], NAME_LED[1], NAME_LED[2], NAME_LED[3]);
}

void loop() {
  if (!Serial.available()) return;
  char cmd = Serial.read();

  if (cmd == 'd') {
    // Diagnostyka TIA bez wlaczania LED (sprawdzenie offsetu i test pilotem TV!)
    allLedsOff();
    ads.setGain(GAIN_ONE);
    float rawDiff = readDiff_mV(8);
    float vAin0 = ads.computeVolts(ads.readADC_SingleEnded(0));
    float vAin1 = ads.computeVolts(ads.readADC_SingleEnded(1));
    Serial.printf("DIAG: AIN0=%.4f V | AIN1(V_bias)=%.4f V | (AIN0-AIN1)=%.2f mV | klapka=%s\n",
                  vAin0, vAin1, rawDiff, isLidClosed() ? "ZAMKNIETA" : "OTWARTA");
    return;
  }

  if (cmd == 'r' || cmd == 'm') {
    if (!isLidClosed()) {
      allLedsOff();
      Serial.println("BLOKADA: Zamknij gorna klapke komory (ochrona oczu IR)!");
      return;
    }
  }

  if (cmd == 'r') {
    Serial.println("--- POMIAR WZORCA PTFE (bez zworki - Rf jest stale na kanale) ---");
    for (int i = 0; i < NUM_CH; i++) {
      refPTFE_mV[i] = measureChannelAuto_mV(i);
      Serial.printf("  %s: %.4f mV\n", NAME_LED[i], refPTFE_mV[i]);
    }
    allLedsOff();
  }
  else if (cmd == 'm') {
    tempSensor.requestTemperatures();
    float tempC = tempSensor.getTempCByIndex(0);
    if (tempC <= -100.0f) tempC = NAN; // brak podlaczonego DS18B20 (OK w Etapie 1)

    float sig[4] = { NAN, NAN, NAN, NAN };
    float A[4]   = { NAN, NAN, NAN, NAN };

    if (isnan(tempC)) {
      Serial.println("--- POMIAR ZIARNA (T = BRAK DS18B20!) ---");
      Serial.println("    UWAGA: bez temperatury blad wynosi do +-0,9 % wilgotnosci");
      Serial.println("    na 10 K. Podlacz DS18B20 przed kalibracja.");
    } else {
      Serial.printf("--- POMIAR ZIARNA (T = %.2f C) ---\n", tempC);
    }

    for (int i = 0; i < NUM_CH; i++) {
      sig[i] = measureChannelAuto_mV(i);
      if (isnan(sig[i])) {
        Serial.println("PRZERWANO: otwarto klapke w trakcie pomiaru!");
        allLedsOff();
        return;
      }
      // Prog przesterowania: 97 % zakresu +-1,024 V (wer. 6).
      // Po przebudowie optyki sygnaly to 127-261 mV, wiec prog 993 mV
      // zadziala tylko przy realnym uszkodzeniu (np. zgubiony ziarnik
      // i odbicie od golego PTFE, ktore jest 1,4x jasniejsze).
      if (fabsf(sig[i]) > 993.0f) {
        Serial.printf("  %s: PRZESTEROWANIE (%.1f mV przy Rf %.0f Ohm) - sprawdz Rf!\n",
                      NAME_LED[i], sig[i], Rf_ohm);
      } else if (sig[i] <= 0.05f) {
        Serial.printf("  %s: ZA SLABY SYGNAL (%.4f mV) - sprawdz LED, okno i Rf!\n",
                      NAME_LED[i], sig[i]);
      } else if (refPTFE_mV[i] <= 0.05f || isnan(refPTFE_mV[i])) {
        Serial.printf("  %s: %9.4f mV | brak wzorca PTFE (wpisz najpierw 'r'!)\n", NAME_LED[i], sig[i]);
      } else {
        // Refleksja wzgledna: R = sygnal_ziarna / sygnal_PTFE.
        // PTFE ma odbicie ~0,99, wiec R ~ 0,99 * (V_ziarno/V_PTFE).
        // ZADNYCH stalych "ratio" - to bylo zrodlem bledu wersji 2.
        // Wer. 4: przeliczamy napiecie na prad (I = V/Rf), bo Rf rozni
        // sie miedzy kanalami. Stosunek pradu jest niezalezny od Rf,
        // wiec normalizacja jest poprawna takze przy roznych Rf.
        // Wspolny Rf, wiec stosunek napiec = stosunek pradu. Dzielenie
        // przez Rf skrocilo sie - zostawiam jawna forme, zeby bylo widac,
        // ze to prad, a nie napiecie.
        float I_ziarno = sig[i]         / Rf_ohm;
        float I_PTFE   = refPTFE_mV[i]  / Rf_ohm;
        float R = I_ziarno / I_PTFE;
        A[i] = -log10f(R);
        Serial.printf("  %s: %9.4f mV | R = %.5f | A = %.5f\n", NAME_LED[i], sig[i], R, A[i]);
      }
    }
    allLedsOff();

    float dA_H2O = NAN;
    if (NUM_CH == 4 && !isnan(A[0]) && !isnan(A[2]) && !isnan(A[3])) {
      float slope = (A[3] - A[0]) / (LAMBDA_NM[3] - LAMBDA_NM[0]);
      float baseW = A[0] + slope * (LAMBDA_NM[2] - LAMBDA_NM[0]);
      dA_H2O = A[2] - baseW;
      Serial.printf("  dA_H2O (%.0f vs %.0f-%.0f nm) = %.5f\n",
                    LAMBDA_NM[2], LAMBDA_NM[0], LAMBDA_NM[3], dA_H2O);
    } else if (NUM_CH == 2 && !isnan(A[0]) && !isnan(A[1])) {
      dA_H2O = A[1] - A[0]; // Etap 1 test: roznica 940 - 880 nm (tylko pogladowo!)
      Serial.printf("  dA_test (940 - 880 nm) = %.5f\n", dA_H2O);
    }

    // --- wilgotnosc z kalibracji (wielomian na dwoch kanalach) ---
    // MC[%] = c0 + c1*A0 + c2*A1 + c3*dA + c4*(T-20)
    // Wspolczynniki sa ZEROWE do czasu kalibracji - wtedy trzeba je wpisac.
    float mc = NAN;
    bool calibrated = (calPszenica[0] != 0.0f || calPszenica[1] != 0.0f);
    if (calibrated && !isnan(A[0]) && !isnan(A[1])) {
      float T = isnan(tempC) ? 20.0f : tempC;
      float dA = isnan(dA_H2O) ? 0.0f : dA_H2O;
      mc = calPszenica[0] + calPszenica[1] * A[0] + calPszenica[2] * A[1]
         + calPszenica[3] * dA + calPszenica[4] * (T - 20.0f) + calPszenica[5];
      Serial.printf("  WILGOTNOSC = %.2f %% (kalibracja aktywna)\n", mc);
    } else {
      Serial.println("  WILGOTNOSC = brak kalibracji (wspolczynniki zerowe)");
    }

    Serial.printf("CSV;%.2f;%.4f;%.4f;%.4f;%.4f;%.5f;%.5f;%.5f;%.5f;%.5f;%.2f\n",
                  tempC, sig[0], sig[1], sig[2], sig[3], A[0], A[1], A[2], A[3], mc);
  }
  else if (cmd == 'g') {
    // Wersja 2 przelaczala tu "refGainRatio". Wersja 4 nie przelacza Rf,
    // wiec komenda pokazuje konfiguracje sprzetowa - do sprawdzenia,
    // czy plytka zgadza sie z dokumentacja.
    Serial.println("--- KONFIGURACJA SPRZETOWA ---");
    Serial.printf("  Rf (TIA)        = %.0f Ohm (jeden, wspolny - dokument 03, rozdz. 9.4)\n", Rf_ohm);
    Serial.println("  Fotoprady typowe i napiecia:");
    for (int i = 0; i < NUM_CH; i++) {
      Serial.printf("    %-9s %5.0f uA -> %5.0f mV\n",
                    NAME_LED[i], I_TYP_uA[i], I_TYP_uA[i] * 1e-6f * Rf_ohm * 1000.0f);
    }
    Serial.printf("  PGA             = %s (dobierany automatycznie)\n",
                  ads.getGain() == GAIN_SIXTEEN ? "+-0,256 V" :
                  ads.getGain() == GAIN_EIGHT   ? "+-0,512 V" :
                  ads.getGain() == GAIN_FOUR    ? "+-1,024 V" :
                  ads.getGain() == GAIN_TWO     ? "+-2,048 V" : "+-4,096 V");
    Serial.printf("  Ilosc kanalow   = %d\n", NUM_CH);
    Serial.printf("  Klapka          = %s\n", isLidClosed() ? "ZAMKNIETA" : "OTWARTA");
  }
}
