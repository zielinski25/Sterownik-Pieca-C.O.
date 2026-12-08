// =====================================================================
// STUBY DO KOMPILACJI firmware_nir_wer4.ino BEZ ARDUINO IDE
//
// PO CO: zeby sprawdzic, ze firmware sie kompiluje, nie majac Arduino.
// To NIE jest emulator - nie liczy nic sensownego, sluzy tylko skladni
// i typom. Zweryfikowane 8.12.2026: firmware przechodzi -fsyntax-only.
//
// URUCHOMIENIE (z katalogu glownego repo):
//   cp dokumentacja/firmware_nir_wer4.ino _fwstub/fw.cpp
//   cd _fwstub && g++ -std=c++17 -fsyntax-only -I. -include Arduino.h fw.cpp
//
// UWAGA: -include Arduino.h jest KONIECZNE. Bez niego kompilator nie zna
// LOW/HIGH/pinMode, bo .ino w Arduino IDE dostaje je automatycznie.
// =====================================================================
#ifndef ARDUINO_STUB_H
#define ARDUINO_STUB_H

#include <cstdint>
#include <cstddef>
#include <cstdio>
#include <cmath>

#define HIGH 0x1
#define LOW  0x0
#define INPUT        0x0
#define OUTPUT       0x1
#define INPUT_PULLUP 0x2

inline void pinMode(int, int) {}
inline void digitalWrite(int, int) {}
inline int  digitalRead(int) { return LOW; }
inline void delay(unsigned long) {}

class SerialStub {
 public:
  void begin(long) {}
  int available() { return 0; }
  int read() { return -1; }
  void print(const char*) {}
  void println(const char*) {}
  // printf jest wariantem: (format, ...) - wystarczy, ze sie kompiluje
  void printf(const char*, ...) {}
};
static SerialStub Serial;

#endif  // ARDUINO_STUB_H
