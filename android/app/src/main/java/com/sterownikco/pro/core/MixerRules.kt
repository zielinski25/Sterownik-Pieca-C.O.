package com.sterownikco.pro.core

/**
 * [0.31.112] Reguły automatyki mieszadła — odwzorowanie `mieszadlo()` z firmware centrali.
 * praca dozwolona = automatyka WŁ ∧ brak override ∧ (warunek temperaturowy ∨ Rozpalanie aktywne).
 * Dopiero wtedy liczy się „Czas OFF” (od nowa po każdym spełnieniu warunków), po nim ON na „Czas ON”.
 *
 * [0.31.113] Warunek temperaturowy zależy od wersji centrali (pole `fw` w /piec/status):
 *  - do 3.58.24:  piec (t_ogrz) ≥ 55 °C  (TEMP_MIN_POMPY);
 *  - od 3.58.25:  trociny > 35 °C, z histerezą 1 °C (trzyma do ≤ 34 °C) — [MIESZADLO-TROCINY-PRACA].
 */
object MixerRules {
    /** TEMP_MIN_POMPY w firmware — próg pieca dla mieszadła do 3.58.24 (dla pompy nadal obowiązuje). */
    const val MIN_BOILER_C = 55.0

    /** MIESZADLO_TROCINY_PRACA_C w firmware 3.58.25+. */
    const val SAWDUST_ON_C = 35.0

    /** MIESZADLO_TROCINY_PRACA_HISTEREZA_C — po załączeniu warunek trzyma do SAWDUST_ON_C − histereza. */
    const val SAWDUST_HYSTERESIS_C = 1.0

    /** Od tej wersji centrali obowiązuje warunek trocin (zamiast pieca). */
    private val SAWDUST_RULE_SINCE = intArrayOf(3, 58, 25)

    enum class TempRule { BOILER, SAWDUST }

    /** Parsuje "v3.58.25" / "3.58.25" → [3, 58, 25]; null, gdy pusty lub nie do rozpoznania. */
    fun parseFirmware(fw: String?): IntArray? {
        if (fw.isNullOrBlank()) return null
        val m = Regex("""(\d+)\.(\d+)\.(\d+)""").find(fw) ?: return null
        return IntArray(3) { m.groupValues[it + 1].toInt() }
    }

    /** Która reguła temperaturowa obowiązuje w tej centrali; nieznana wersja → BOILER (stara, ostrożnie). */
    fun tempRule(fw: String?): TempRule {
        val v = parseFirmware(fw) ?: return TempRule.BOILER
        for (i in 0 until 3) {
            if (v[i] != SAWDUST_RULE_SINCE[i]) return if (v[i] > SAWDUST_RULE_SINCE[i]) TempRule.SAWDUST else TempRule.BOILER
        }
        return TempRule.SAWDUST
    }

    /** Warunek trocin 3.58.25 (funkcja czysta jak `mieszadloTrocinyPracaDozwolona()` w firmware). */
    fun sawdustAllowed(previous: Boolean, fresh: Boolean, sawdustC: Double?): Boolean {
        if (!fresh || sawdustC == null || !sawdustC.isFinite()) return previous
        if (sawdustC > SAWDUST_ON_C) return true
        if (sawdustC <= SAWDUST_ON_C - SAWDUST_HYSTERESIS_C) return false
        return previous
    }

    /** Reguła do 3.58.24: piec ≥ 55 °C. */
    fun workAllowed(autoEnabled: Boolean, overrideActive: Boolean, boilerC: Double?, ignition: Boolean): Boolean {
        if (!autoEnabled || overrideActive) return false
        if (ignition) return true
        return boilerC != null && boilerC.isFinite() && boilerC >= MIN_BOILER_C
    }

    /** Reguła 3.58.25+: trociny > 35 °C (z histerezą; `previous` = ostatnia decyzja). */
    fun workAllowedSawdust(
        autoEnabled: Boolean, overrideActive: Boolean, sawdustC: Double?, fresh: Boolean, previous: Boolean, ignition: Boolean
    ): Boolean {
        if (!autoEnabled || overrideActive) return false
        if (ignition) return true
        return sawdustAllowed(previous, fresh, sawdustC)
    }
}
