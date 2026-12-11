package com.sterownikco.pro.core

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class WygasanieStatusTest {
    @Test
    fun parsesSeparateInformationalWarningAndItsSettings() {
        val state = PiecState()
        state.applyIncomingData(
            JSONObject("""{"wygasanie":true,"wygasanie_wyciszone":true,"wygasanie_seq":2,"dolozU":90,"dolozMin":30,"trybRegSerw":2}""")
        )

        assertTrue(state.hasData("wygasanie"))
        assertTrue(state.wygasanie)
        assertTrue(state.wygasanieWyciszone)
        assertEquals(2, state.wygasanieSeq)
        assertEquals(90, state.dolozU)
        assertEquals(30, state.dolozMin)
        assertFalse(state.hasData("dym_alarm"))
        assertFalse(state.hasData("alarm_ogrzewanie"))
    }

    @Test
    fun legacyControllerDoesNotInventWarning() {
        val state = PiecState()
        state.applyIncomingData(JSONObject("""{"online":true,"t_ogrz":52.0}"""))

        assertFalse(state.hasData("wygasanie"))
        assertFalse(state.wygasanie)
        assertFalse(state.wygasanieWyciszone)
        assertFalse(state.hasData("dolozU"))
    }

    @Test
    fun malformedOutOfRangeThresholdsAreIgnored() {
        val state = PiecState()
        state.applyIncomingData(JSONObject("""{"wygasanie":false,"dolozU":69,"dolozMin":241}"""))

        assertTrue(state.hasData("wygasanie"))
        assertFalse(state.wygasanie)
        assertFalse(state.hasData("dolozU"))
        assertFalse(state.hasData("dolozMin"))
    }
}
