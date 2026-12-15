package com.sterownikco.pro.ui.art

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class HeroAnimationTest {
    @Test
    fun heroWaitsForFirstTrociniakStatusInsteadOfShowingMisleadingBoilerFallback() {
        assertTrue(Ilu.shouldWaitForInitialTrociniakStatus(initialStatusReceived = false, readingKnown = false))
        assertFalse(Ilu.shouldWaitForInitialTrociniakStatus(initialStatusReceived = false, readingKnown = true))
        assertFalse(Ilu.shouldWaitForInitialTrociniakStatus(initialStatusReceived = true, readingKnown = false))
    }

    @Test
    fun addOnRequiresMeaningfulHeatAboveAmbient() {
        assertFalse(Ilu.shouldShowTrociniak(30f))
        assertFalse(Ilu.shouldShowTrociniak(Float.NaN))
        assertFalse(Ilu.shouldShowTrociniak(32f, 32f)) // summer ambient is not evidence of fire
        assertFalse(Ilu.shouldShowTrociniak(37f, 32f)) // must exceed ambient by more than 5°C
        assertTrue(Ilu.shouldShowTrociniak(37.1f, 32f))
        assertFalse(Ilu.shouldShowTrociniak(35f))
        assertTrue(Ilu.shouldShowTrociniak(35.1f)) // fallback if outdoor sensor is unavailable
    }

    @Test
    fun heroFireAnimationChangesWithTelemetryTemperature() {
        val cold = Ilu.anim(0f, ArtState(tTrociny = 25f, tOgrz = 25f))
        val hot = Ilu.anim(0f, ArtState(tTrociny = 70f, tOgrz = 70f))

        assertTrue(hot.getValue("heat-trociniak-outer").alpha > cold.getValue("heat-trociniak-outer").alpha)
        assertTrue(hot.getValue("heat-tunnel-core").alpha > cold.getValue("heat-tunnel-core").alpha)
        assertTrue(hot.getValue("heat-boiler-outer").alpha > cold.getValue("heat-boiler-outer").alpha)
    }

    @Test
    fun heroFlamesMoveBetweenAnimationFrames() {
        val art = ArtState(tTrociny = 69.5f, tOgrz = 49.7f)
        val firstFrame = Ilu.anim(0f, art)
        val laterFrame = Ilu.anim(.2f, art)

        assertTrue(
            kotlin.math.abs(firstFrame.getValue("heat-trociniak-outer").sy - laterFrame.getValue("heat-trociniak-outer").sy) > .01f
        )
        assertTrue(
            kotlin.math.abs(firstFrame.getValue("heat-tunnel-core").sy - laterFrame.getValue("heat-tunnel-core").sy) > .01f
        )
    }

    @Test
    fun heroUsesLiveTemperaturesAndMatchingOrangeTemperatureBadges() {
        val svg = Ilu.heroKotlowia(ArtState(tTrociny = 69.5f, tBojler = 45.8f, tOgrz = 49.7f))

        assertTrue(svg.contains("69.5°C"))
        assertTrue(svg.contains("45.8°C"))
        assertTrue(svg.contains("49.7°C"))
        assertTrue(svg.contains(">TROCINIAK</text>"))
        assertTrue(svg.contains(">PIEC C.O.</text>"))
        assertTrue(svg.contains("stroke=\"#f97316\""))
        assertTrue(svg.contains("heat-trociniak-outer"))
        assertTrue(svg.contains("heat-tunnel-core"))
        assertTrue(svg.contains("heat-boiler-outer"))
    }

    @Test
    fun flameLayersStayInSyncWithoutLooseFlickerShapes() {
        val art = ArtState(tTrociny = 73.5f, tOgrz = 55f)
        val frame = Ilu.anim(.2f, art)
        val svg = Ilu.heroKotlowia(art)

        assertTrue(frame.getValue("heat-trociniak-outer").sy > 1f)
        assertTrue(frame.getValue("heat-trociniak-outer").sy == frame.getValue("heat-trociniak-inner").sy)
        assertTrue(frame.getValue("heat-trociniak-outer").rotDeg == frame.getValue("heat-trociniak-inner").rotDeg)
        assertTrue(frame.getValue("heat-boiler-outer").sy == frame.getValue("heat-boiler-inner").sy)
        assertFalse(svg.contains("lick"))
        assertTrue(kotlin.math.abs(Ilu.anim(0f, art).getValue("tunnel-ember-core-1").dx -
            Ilu.anim(.2f, art).getValue("tunnel-ember-core-1").dx) > .01f)
        assertTrue(frame.getValue("tunnel-ember-core-1").alpha > 0f)
        assertTrue(frame.getValue("tunnel-flow-dash").dashOffset != Ilu.anim(0f, art).getValue("tunnel-flow-dash").dashOffset)
    }
}
