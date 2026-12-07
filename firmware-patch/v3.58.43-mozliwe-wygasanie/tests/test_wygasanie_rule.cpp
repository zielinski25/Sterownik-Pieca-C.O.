#include <cassert>
#include <cstdint>
#include <cstdio>
#include "../src/WygasanieRule.h"
using namespace WygasanieRule;

static Event at(State& s, uint32_t m, bool pi=true, bool tvalid=true,
                float t=50.0f, float set=60.0f, bool uvalid=true,
                float u=95.0f, bool vvalid=true, float v=0.0f,
                uint8_t threshold=90, uint8_t hold=30) {
  return update(s, m*60000UL, pi, tvalid, t, set, uvalid, u, vvalid, v, threshold, hold);
}
static Event span(State& s, uint32_t from, uint32_t to, bool pi=true,
                  bool tvalid=true, float t=50.0f, float set=60.0f,
                  bool uvalid=true, float u=95.0f, bool vvalid=true, float v=0.0f) {
  Event e=Event::None;
  for (uint32_t m=from+1; m<=to; ++m) e=at(s,m,pi,tvalid,t,set,uvalid,u,vvalid,v);
  return e;
}

int main() {
  State s;
  assert(at(s,0) == Event::None);
  assert(span(s,0,29) == Event::None && !s.active);
  assert(at(s,30) == Event::Activated && s.active && s.sequence == 1);
  assert(span(s,30,44) == Event::None);
  assert(at(s,45) == Event::Reminder && s.sequence == 2);
  assert(at(s,60) == Event::Reminder && s.sequence == 3);
  // An active warning still repeats after 15 min even if the trend turns positive.
  assert(at(s,61,true,true,50,60,true,95,true,0.1f) == Event::None);
  assert(span(s,61,75,true,true,50,60,true,95,true,0.1f) == Event::Reminder);
  assert(s.sequence == 4);
  assert(at(s,76,true,true,60.0f) == Event::ResetTemperature);
  assert(!s.active && s.sequence == 4);

  // A data outage interrupts continuity and cannot accumulate the 30-minute condition.
  assert(at(s,100) == Event::None);
  assert(at(s,101,true,false) == Event::None);
  assert(span(s,101,131) == Event::None);
  assert(at(s,132) == Event::Activated && s.sequence == 5);

  // Only air <70% for 10 continuous minutes resets an active warning.
  assert(span(s,132,142,true,true,50,60,true,69,true,0) == Event::None);
  assert(s.active);
  assert(at(s,143,true,true,50,60,true,69,true,0) == Event::ResetLowAir);
  assert(!s.active && s.sequence == 5);

  // Positive trend breaks the condition; zero trend is allowed.
  assert(at(s,150) == Event::None);
  assert(at(s,151,true,true,50,60,true,90,true,0.01f) == Event::None);
  assert(span(s,151,182,true,true,50,60,true,90,true,0) == Event::Activated);
  assert(s.sequence == 6);

  // Invalid trend can't trigger, but valid low-air readings may still perform the reset.
  assert(span(s,182,192,true,true,50,60,true,69,false,0) == Event::None);
  assert(at(s,193,true,true,50,60,true,69,false,0) == Event::ResetLowAir);
  assert(!s.active && s.sequence == 6);

  assert(at(s,200) == Event::None);
  assert(at(s,201,true,false) == Event::None);
  assert(span(s,201,231) == Event::None);
  assert(at(s,232) == Event::Activated && s.sequence == 7);
  assert(at(s,233,false) == Event::ResetMode);
  assert(!s.active && s.sequence == 7);
  assert(at(s,234,false) == Event::None);
  std::puts("OK: warunek PI, ciągłość, trend, reset, przypomnienie, monotoniczny seq");
}
