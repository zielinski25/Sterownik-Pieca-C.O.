// [v3.58.43] Pure, host-testable state machine for the informational „Możliwe wygasanie” warning.
#pragma once

#include <stdint.h>

// Pure, hardware-independent state machine for the 3.58.43 informational warning.
// The caller owns data freshness/validity and supplies only measurements from a valid regulator sample.
namespace WygasanieRule {

enum class Event : uint8_t { None, Activated, Reminder, ResetTemperature, ResetLowAir, ResetMode };

struct State {
  bool active = false;
  uint32_t sequence = 0;
  bool conditionRunning = false;
  uint32_t conditionSinceMs = 0;
  bool lowAirRunning = false;
  uint32_t lowAirSinceMs = 0;
  bool lastEvaluationKnown = false;
  uint32_t lastEvaluationMs = 0;
  uint32_t lastMessageMs = 0;
};

static const uint32_t kContinuityGapMs = 90000UL;
static const uint32_t kResetLowAirMs = 10UL * 60000UL;
static const uint32_t kReminderMs = 15UL * 60000UL; // user-requested phone/Telegram reminder interval

inline void clearTransient(State& s) {
  const uint32_t sequence = s.sequence;
  s = State{};
  s.sequence = sequence;
}

inline Event update(State& s, uint32_t nowMs, bool piMode,
                    bool temperatureValid, float temperatureC, float setpointC,
                    bool airValid, float airPercent,
                    bool trendValid, float trendCPerHour,
                    uint8_t airThresholdPercent, uint8_t holdMinutes) {
  if (!piMode) {
    const bool wasActive = s.active;
    clearTransient(s);
    return wasActive ? Event::ResetMode : Event::None;
  }

  // The specified upper-temperature reset does not depend on the trend estimator.
  if (temperatureValid && setpointC >= 20.0f && temperatureC >= setpointC) {
    const bool wasActive = s.active;
    clearTransient(s);
    return wasActive ? Event::ResetTemperature : Event::None;
  }

  const bool baseSampleValid = temperatureValid && setpointC >= 20.0f && airValid;
  if (!baseSampleValid) {
    s.conditionRunning = false;
    s.lowAirRunning = false;
    s.lastEvaluationKnown = false;
    return Event::None;
  }

  if (s.lastEvaluationKnown && (uint32_t)(nowMs - s.lastEvaluationMs) > kContinuityGapMs) {
    s.conditionRunning = false;
    s.lowAirRunning = false;
  }
  s.lastEvaluationKnown = true;
  s.lastEvaluationMs = nowMs;

  if (airPercent < 70.0f) {
    if (!s.lowAirRunning) {
      s.lowAirRunning = true;
      s.lowAirSinceMs = nowMs;
    }
    if (s.active && (uint32_t)(nowMs - s.lowAirSinceMs) >= kResetLowAirMs) {
      clearTransient(s);
      return Event::ResetLowAir;
    }
  } else {
    s.lowAirRunning = false;
  }

  const bool condition = trendValid && airPercent >= (float)airThresholdPercent &&
                         temperatureC < setpointC && trendCPerHour <= 0.0f;
  if (!trendValid) s.conditionRunning = false;
  if (!s.active) {
    if (!condition) {
      s.conditionRunning = false;
      return Event::None;
    }
    if (!s.conditionRunning) {
      s.conditionRunning = true;
      s.conditionSinceMs = nowMs;
      return Event::None;
    }
    if ((uint32_t)(nowMs - s.conditionSinceMs) >= (uint32_t)holdMinutes * 60000UL) {
      s.active = true;
      s.sequence++;
      s.lastMessageMs = nowMs;
      return Event::Activated;
    }
    return Event::None;
  }

  // Once active, keep reminding at the configured interval until an explicit reset;
  // a short-lived recovery in the trend must not silently end an unacknowledged warning.
  if ((uint32_t)(nowMs - s.lastMessageMs) >= kReminderMs) {
    s.sequence++;
    s.lastMessageMs = nowMs;
    return Event::Reminder;
  }
  return Event::None;
}

} // namespace WygasanieRule
