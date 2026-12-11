package com.sterownikco.pro.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ServoPositionPreviewTest {
    @Test
    fun percentCommandsMapToTheSameIntegerDegreesAsFirmware() {
        for (percent in 0..100) {
            val flap = parseServoPositionCommand("klapa $percent")!!.preview(1_000L)
            val damper = parseServoPositionCommand("syberek $percent")!!.preview(1_000L)

            assertEquals(percent, flap.requestedPercent)
            assertEquals(percent * 180 / 100, flap.targetDegrees)
            assertEquals(percent, damper.requestedPercent)
            assertEquals(percent * 90 / 100, damper.targetDegrees)
        }
    }

    @Test
    fun parserAcceptsPercentSuffixAndClampsLikeFirmware() {
        assertEquals(
            ServoPositionCommand(ServoPositionAxis.KLAPA, 13),
            parseServoPositionCommand(" KLAPA 13% ")
        )
        assertEquals(0, parseServoPositionCommand("klapa -7")?.percent)
        assertEquals(100, parseServoPositionCommand("syberek 140")?.percent)
        assertNull(parseServoPositionCommand("klapa nope"))
        assertNull(parseServoPositionCommand("pompa_wl"))
    }

    @Test
    fun targetRemainsPendingUntilMatchingAngleArrivesOrTimesOut() {
        val target = parseServoPositionCommand("klapa 13")!!.preview(5_000L)

        assertEquals(23, target.targetDegrees)
        assertTrue(shouldKeepServoPositionPreview(target, reportedDegrees = 0, nowElapsedMs = 5_001L))
        assertTrue(shouldKeepServoPositionPreview(target, reportedDegrees = null, nowElapsedMs = 20_000L))
        assertFalse(shouldKeepServoPositionPreview(target, reportedDegrees = 23, nowElapsedMs = 20_000L))
        assertFalse(shouldKeepServoPositionPreview(target, reportedDegrees = 0, nowElapsedMs = 35_000L))
    }

    @Test
    fun ackRefreshCoversServoPumpMixerAndSettingsTiles() {
        listOf(
            "klapa 13", "syberek 50", "pompa_wl", "mieszadlo_wyl",
            "ustaw wybor 2", "symuluj ogrz 60 10", "rozpalanie_serwa",
            "alarm_sound dym syrena", "alarm_sound ogrz syrena_ratunkowa",
            "alarm_sound oba system"
        ).forEach { assertTrue("$it should refresh dashboard state", commandChangesDashboardState(it)) }

        listOf("status", "diag remote cat SERVO on", "tg_config token chat 1", "alarm_sound")
            .forEach { assertFalse("$it should not trigger a device-state refresh", commandChangesDashboardState(it)) }
    }

    @Test
    fun workingRangeFromFirmware35829MapsLikeArduinoMap() {
        // centrala 3.58.29: klapa 0..katMaxKlapy (36), syberek katMinSyberka (45)..90
        val flap50 = parseServoPositionCommand("klapa 50")!!.preview(1_000L, 0, 36)
        val flap100 = parseServoPositionCommand("klapa 100")!!.preview(1_000L, 0, 36)
        val damper0 = parseServoPositionCommand("syberek 0")!!.preview(1_000L, 45, 90)
        val damper50 = parseServoPositionCommand("syberek 50")!!.preview(1_000L, 45, 90)
        val damper100 = parseServoPositionCommand("syberek 100")!!.preview(1_000L, 45, 90)

        assertEquals(18, flap50.targetDegrees)
        assertEquals(36, flap100.targetDegrees)
        assertEquals(45, damper0.targetDegrees)
        assertEquals(67, damper50.targetDegrees)   // 45 + 50*45/100 = 67 (dzielenie całkowite jak map())
        assertEquals(90, damper100.targetDegrees)
        // zakres poza fizycznym limitem jest obcinany
        assertEquals(180, parseServoPositionCommand("klapa 100")!!.preview(1_000L, 0, 250).targetDegrees)
    }
}
