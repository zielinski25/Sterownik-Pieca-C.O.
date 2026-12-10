// Stub Wire (I2C) - patrz Arduino.h w tym katalogu.
#ifndef WIRE_STUB_H
#define WIRE_STUB_H
#include <cstdint>
#include <cstddef>
class TwoWire {
 public:
  void begin() {}
  void begin(int, int) {}
  void beginTransmission(int) {}
  int endTransmission() { return 0; }
  size_t write(uint8_t) { return 1; }
  size_t requestFrom(int, int) { return 0; }
  int available() { return 0; }
  int read() { return 0; }
};
static TwoWire Wire;
#endif
