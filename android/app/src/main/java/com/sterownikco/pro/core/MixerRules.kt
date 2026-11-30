package com.sterownikco.pro.core

/**
 * [0.31.112] Reguły automatyki mieszadła — odwzorowanie `mieszadlo()` z firmware centrali (3.58.x):
 * praca dozwolona = automatyka WŁ ∧ brak override ∧ (t_ogrz ≥ 55 °C ∨ Rozpalanie aktywne).
 * Dopiero wtedy liczy się „Czas OFF" (od nowa po każdym spełnieniu warunków), po nim ON na „Czas ON".
 */
object MixerRules {
    /** TEMP_MIN_POMPY w firmware — wspólny próg dla pompy i mieszadła. */
    const val MIN_BOILER_C = 55.0

    fun workAllowed(autoEnabled: Boolean, overrideActive: Boolean, boilerC: Double?, ignition: Boolean): Boolean {
        if (!autoEnabled || overrideActive) return false
        if (ignition) return true
        return boilerC != null && boilerC.isFinite() && boilerC >= MIN_BOILER_C
    }
}
