package com.sterownikco.pro.ui.art

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class HeroAnimationTest {
    @Test
    fun addOnDisappearsAtOrBelowIdleThresholdAndReturnsAboveIt() {
        assertFalse(Ilu.shouldShowTrociniak(30f))
        assertFalse(Ilu.shouldShowTrociniak(Float.NaN))
        assertTrue(Ilu.shouldShowTrociniak(30.1f))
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
    fun heroUsesLiveTemperaturesAndAnimationLayers() {
        val svg = Ilu.heroKotlowia(ArtState(tTrociny = 69.5f, tBojler = 45.8f, tOgrz = 49.7f))

        assertTrue(svg.contains("69.5°C"))
        assertTrue(svg.contains("45.8°C"))
        assertTrue(svg.contains("49.7°C"))
        assertTrue(svg.contains("heat-trociniak-outer"))
        assertTrue(svg.contains("heat-tunnel-core"))
        assertTrue(svg.contains("heat-boiler-outer"))
    }
}
