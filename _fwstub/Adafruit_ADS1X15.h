// Stub ADS1115 - patrz Arduino.h w tym katalogu.
// UWAGA: readADC_SingleEnded zwraca 0, wiec nic sensownego nie policzy.
// To kompiluje i sprawdza typy, nie symuluje ukladu.
#ifndef ADS1X15_STUB_H
#define ADS1X15_STUB_H
#include <cstdint>
#include <cstddef>

#define GAIN_TWOTHIRDS 0
#define GAIN_ONE       1
#define GAIN_TWO       2
#define GAIN_FOUR      4
#define GAIN_EIGHT     8
#define GAIN_SIXTEEN   16
#define RATE_ADS1115_128SPS 4

class Adafruit_ADS1115 {
 public:
  bool begin(int = 0x48) { return true; }
  void setGain(int) {}
  int  getGain() { return GAIN_ONE; }
  void setDataRate(int) {}
  int16_t readADC_SingleEnded(int) { return 0; }
  int16_t readADC_Differential_0_1() { return 0; }
  float computeVolts(int16_t) { return 0.0f; }
};
#endif
