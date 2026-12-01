package com.sterownikco.pro.core

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** [0.31.119] pola regulatora zdarzeniowego z centrali 3.58.30 (`/piec/status`). */
class PiecStateRegulatorFieldsTest {
    @Test
    fun regulatorFieldsAreParsedFromStatus() {
        val state = PiecState()
        state.applyIncomingData(
            JSONObject("""{"trybRegSerw":1,"wyprzedzenieServo":30,"minOdstepServo":15}""")
        )

        assertEquals(1, state.trybRegSerw)
        assertEquals(30, state.wyprzedzenieServo)
        assertEquals(15, state.minOdstepServo)
        assertTrue(state.hasAllData("trybRegSerw", "wyprzedzenieServo", "minOdstepServo"))
    }

    @Test
    fun olderFirmwareWithoutRegulatorFieldsReportsNoData() {
        val state = PiecState()
        state.applyIncomingData(JSONObject("""{"tempZadServo":55,"histerServo":1}"""))

        assertEquals(0, state.trybRegSerw)
        assertFalse(state.hasData("trybRegSerw"))
        assertFalse(state.hasData("wyprzedzenieServo"))
        assertFalse(state.hasData("minOdstepServo"))
    }

    @Test
    fun outOfRangeValuesAreRejected() {
        val state = PiecState()
        state.applyIncomingData(JSONObject("""{"trybRegSerw":2,"wyprzedzenieServo":121,"minOdstepServo":0}"""))

        assertFalse(state.hasData("trybRegSerw"))
        assertFalse(state.hasData("wyprzedzenieServo"))
        assertFalse(state.hasData("minOdstepServo"))
    }
}
