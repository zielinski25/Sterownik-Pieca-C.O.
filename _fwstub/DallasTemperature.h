// Stub DallasTemperature - patrz Arduino.h w tym katalogu.
#ifndef DALLAS_STUB_H
#define DALLAS_STUB_H
#include "OneWire.h"
class DallasTemperature {
 public:
  DallasTemperature(OneWire*) {}
  void begin() {}
  void requestTemperatures() {}
  float getTempCByIndex(int) { return -127.0f; }  // -127 = brak czujnika
};
#endif
