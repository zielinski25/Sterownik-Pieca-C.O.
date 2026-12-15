package com.sterownikco.pro.widget

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** [0.31.129] Kafelek KLAPA · SYBEREK zamiast PANELU w trybie trociniaka. */
class WidgetServoTileTest {
    private val now = 1_700_000_000_000L

    @Test fun activeOnlyInTrociniakWithBothPositions() {
        assertTrue(WidgetServoTile.active(1, 50, 90))
        assertTrue(WidgetServoTile.active(1.0, "50", "90"))
        assertFalse(WidgetServoTile.active(2, 50, 90))      // Kopciuch
        assertFalse(WidgetServoTile.active(3, 50, 90))      // Auto
        assertFalse(WidgetServoTile.active(null, 50, 90))   // stara centrala bez pola
        assertFalse(WidgetServoTile.active(1, null, 90))
        assertFalse(WidgetServoTile.active(1, 50, null))
        assertFalse(WidgetServoTile.active(1, 181, 90))     // poza zakresem serwa
        assertFalse(WidgetServoTile.active(1, 50, 91))
        assertFalse(WidgetServoTile.active(1, -1, 90))
    }

    @Test fun percentagesUseConfiguredWorkingRangeAndLegacyDefaults() {
        // Nowa centrala: katMaxKlapy=81 oznacza, że 81° to 100% zakresu roboczego.
        assertEquals(100, WidgetServoTile.klapaPct(81, 81))
        assertEquals(49, WidgetServoTile.klapaPct(40, 81))
        assertEquals(0, WidgetServoTile.klapaPct(0, 81))
        assertEquals(0, WidgetServoTile.syberekPct(45, 45))
        assertEquals(49, WidgetServoTile.syberekPct(67, 45))
        assertEquals(100, WidgetServoTile.syberekPct(90, 45))

        // Stara centrala bez nastaw zakresu zachowuje dotychczasowe 0..180 / 0..90.
        assertEquals(180, WidgetServoTile.klapaMaxDeg(null))
        assertEquals(180, WidgetServoTile.klapaMaxDeg(9))
        assertEquals(81, WidgetServoTile.klapaMaxDeg("81"))
        assertEquals(0, WidgetServoTile.syberekMinDeg(null))
        assertEquals(0, WidgetServoTile.syberekMinDeg(81))
        assertEquals(45, WidgetServoTile.syberekMinDeg("45"))
        assertEquals(0, WidgetServoTile.klapaPct(0))
        assertEquals(28, WidgetServoTile.klapaPct(50))
        assertEquals(100, WidgetServoTile.klapaPct(180))
        assertEquals(0, WidgetServoTile.syberekPct(0))
        assertEquals(50, WidgetServoTile.syberekPct(45))
        assertEquals(100, WidgetServoTile.syberekPct(90))
    }

    @Test fun displayedPercentMatchesSerwoSheetScale() {
        val motion = WidgetServoTile.Motion(81, 90)
        assertEquals("100% 100%", WidgetServoTile.valueText(81, 90, motion, now, 81, 0))
        assertEquals("45% 100%", WidgetServoTile.valueText(81, 90, motion, now))
    }

    @Test fun directionFromConsecutiveSnapshots() {
        val m0 = WidgetServoTile.update(null, 50, 90, now)
        assertEquals("", WidgetServoTile.arrow(m0.dirK, m0.tsK, now))          // pierwsza migawka: brak kierunku
        assertEquals("28% 100%", WidgetServoTile.valueText(50, 90, m0, now))

        val m1 = WidgetServoTile.update(m0, 70, 90, now + 60_000L)               // klapa 50 → 70: otwieranie
        assertEquals(1, m1.dirK); assertEquals(0, m1.dirS)
        assertEquals("39%↑ 100%", WidgetServoTile.valueText(70, 90, m1, now + 60_000L))

        val m2 = WidgetServoTile.update(m1, 70, 60, now + 120_000L)              // syberek 90 → 60: zamykanie
        assertEquals("39%↑ 67%↓", WidgetServoTile.valueText(70, 60, m2, now + 120_000L))

        val m3 = WidgetServoTile.update(m2, 40, 60, now + 180_000L)              // klapa 70 → 40: zamykanie
        assertEquals("22%↓ 67%↓", WidgetServoTile.valueText(40, 60, m3, now + 180_000L))
    }

    @Test fun arrowDisappearsAfterTenMinutes() {
        val m = WidgetServoTile.update(WidgetServoTile.update(null, 50, 90, now), 70, 90, now + 1_000L)
        assertEquals("↑", WidgetServoTile.arrow(m.dirK, m.tsK, now + 1_000L + WidgetServoTile.ARROW_MS))
        assertEquals("", WidgetServoTile.arrow(m.dirK, m.tsK, now + 1_000L + WidgetServoTile.ARROW_MS + 1L))
        assertEquals("", WidgetServoTile.arrow(1, now, now - 1L))                // zegar cofnięty
        assertEquals("", WidgetServoTile.arrow(1, 0L, now))
    }

    @Test fun missingPositionKeepsPreviousOneWithoutFakingMovement() {
        val m0 = WidgetServoTile.update(null, 50, 90, now)
        val m1 = WidgetServoTile.update(m0, null, 90, now + 60_000L)
        assertEquals(50, m1.klapa); assertEquals(0, m1.dirK)
        val m2 = WidgetServoTile.update(m1, 50, 90, now + 120_000L)
        assertEquals(0, m2.dirK)
    }

    @Test fun motionSurvivesPrefsRoundTrip() {
        val m = WidgetServoTile.Motion(70, 60, 1, now, -1, now + 5L)
        assertEquals(m, WidgetServoTile.decode(WidgetServoTile.encode(m)))
        val empty = WidgetServoTile.Motion(null, null)
        assertEquals(empty, WidgetServoTile.decode(WidgetServoTile.encode(empty)))
        assertNull(WidgetServoTile.decode(null))
        assertNull(WidgetServoTile.decode(""))
        assertNull(WidgetServoTile.decode("1;2;3"))
        assertNull(WidgetServoTile.decode("a;b;c;d;e;f"))
    }

    @Test fun labelsAndLastMove() {
        assertEquals("KLAPA · SYBEREK", WidgetServoTile.label(false))
        assertEquals("KLAPA · SYB.", WidgetServoTile.label(true))
        assertEquals("ruch <1 min temu", WidgetServoTile.lastMoveText(0))
        assertEquals("ruch 3 min temu", WidgetServoTile.lastMoveText(3))
        assertEquals("ruch 99 min temu", WidgetServoTile.lastMoveText("99"))
        assertNull(WidgetServoTile.lastMoveText(100))
        assertNull(WidgetServoTile.lastMoveText(null))
        assertNull(WidgetServoTile.lastMoveText("brak"))
    }
}
