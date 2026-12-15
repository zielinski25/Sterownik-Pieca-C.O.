package com.sterownikco.pro.core

import com.sterownikco.pro.ui.chart.buildChartView
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class TelemetryChartTest {
    private fun point(ts: Long, temp: Double, live: Boolean = false) = TelemPoint(
        ts = ts, seq = ts,
        t_zewn = null, t_bojler = null, t_ogrz = temp, t_ogrz_sr = null,
        t_powrot = null, t_panel = null, t_pokoj = null, t_trociny = null,
        wilgotnosc = null, cisnienie = null, dym = null, klapa = null, syberka = null,
        isLive = live
    )

    private fun pumpPoint(state: Long, stateKnown: Boolean = true) = TelemRow(
        id = "session-1", seq = 1, ts = 1_000, mono = 0,
        a = emptyList(), k = -1, s = -1, state = state, q = 0, sim = 0,
        stateKnown = stateKnown
    ).toPoint()

    @Test
    fun pumpSeriesMapsStateBitToOnAndOffAndKeepsMissingStateUnknown() {
        val on = pumpPoint(state = PUMP_ON_STATE_BIT)
        val off = pumpPoint(state = 0L)
        val unknown = pumpPoint(state = 0L, stateKnown = false)
        val simulatedRecord = TelemRow(
            id = "session-1", seq = 2, ts = 2_000, mono = 0,
            a = emptyList(), k = -1, s = -1, state = PUMP_ON_STATE_BIT, q = 0, sim = 0,
            simulated = true, stateKnown = true
        ).toPoint()

        assertEquals(true, on.pumpOn)
        assertEquals(100.0, ChartSeries.value(on, "pompa")!!, 0.001)
        assertEquals(false, off.pumpOn)
        assertEquals(0.0, ChartSeries.value(off, "pompa")!!, 0.001)
        assertNull(unknown.pumpOn)
        assertNull(ChartSeries.value(unknown, "pompa"))
        assertEquals(true, simulatedRecord.pumpOn)
        assertTrue(on.hasValues())
    }

    @Test
    fun missingOrInvalidTelemetryStateRemainsUnknown() {
        assertNull(parseTelemetryState(null))
        assertNull(parseTelemetryState("0"))
        assertNull(parseTelemetryState(1.5))
        assertEquals(0L, parseTelemetryState(0))
        assertEquals(PUMP_ON_STATE_BIT, parseTelemetryState(1L))
    }

    @Test
    fun pumpChartUsesFixedCategoricalScale() {
        val rows = listOf(
            point(1_000, 20.0).copy(pumpOn = false),
            point(61_000, 21.0).copy(pumpOn = true)
        )

        val view = buildChartView(
            dataset = rows, catalog = ChartSeries.PUMP, zoom = 1f, offset = 1f,
            mode = "COMMON", glitch = true
        )

        assertEquals(0.0, view.min, 0.001)
        assertEquals(100.0, view.max, 0.001)
        assertEquals("", view.axisUnit)
    }

    @Test
    fun pumpCanBeCombinedWithTemperatureAndServoSeries() {
        val rows = listOf(
            point(1_000, 20.0).copy(pumpOn = false, klapa = 25.0, syberka = 50.0),
            point(61_000, 21.0).copy(pumpOn = true, klapa = 50.0, syberka = 75.0)
        )

        val combined = buildChartView(
            dataset = rows,
            catalog = ChartSeries.TEMP.take(1) + ChartSeries.SERVO + ChartSeries.PUMP,
            zoom = 1f,
            offset = 1f,
            mode = "COMMON",
            glitch = true
        )
        val servoAndPump = buildChartView(
            dataset = rows,
            catalog = ChartSeries.SERVO + ChartSeries.PUMP,
            zoom = 1f,
            offset = 1f,
            mode = "COMMON",
            glitch = true
        )

        assertTrue(combined.dual)
        assertEquals("position", combined.secGroup)
        assertEquals("°C", combined.axisUnit)
        assertEquals("%", servoAndPump.axisUnit)
        assertEquals(0.0, servoAndPump.min, 0.001)
        assertEquals(100.0, servoAndPump.max, 0.001)
    }

    @Test
    fun forecastSeriesExposeWeatherValuesAndUseUnitAwareAxes() {
        val first = point(1_000, 0.0).copy(
            meteoTemp = 8.0, meteoWind = 12.0, meteoGust = 18.0,
            meteoCloud = 35.0, meteoPrecipProb = 20.0, meteoPressure = 1008.0, meteoUv = 1.0
        )
        val second = point(3_601_000, 0.0).copy(
            meteoTemp = 12.0, meteoWind = 24.0, meteoGust = 31.0,
            meteoCloud = 70.0, meteoPrecipProb = 65.0, meteoPressure = 1002.0, meteoUv = 4.0
        )

        assertEquals(24.0, ChartSeries.value(second, "meteo_wind")!!, 0.001)
        assertEquals(70.0, ChartSeries.value(second, "meteo_cloud")!!, 0.001)
        assertEquals(18.0, ChartSeries.value(first, "meteo_gust")!!, 0.001)
        val view = buildChartView(
            dataset = listOf(first, second),
            catalog = ChartSeries.WEATHER
                .filter { it.id in setOf("meteo_temp", "meteo_wind", "meteo_gust") }
                .map { it.copy(on = true) },
            zoom = 1f, offset = 1f, mode = "COMMON", glitch = false
        )
        assertTrue(view.dual)
        assertEquals("wind", view.secGroup)
        assertEquals("°C", view.axisUnit)
        assertEquals("km/h", view.secUnit)
        assertEquals(0.0, view.secMin, 0.001)
        assertTrue(view.secMax >= 31.0)
    }

    @Test
    fun pumpTransitionsRemainBinaryAndAreNotSmoothedAway() {
        val rows = listOf(
            point(1_000, 20.0).copy(pumpOn = false),
            point(61_000, 20.0).copy(pumpOn = true),
            point(121_000, 21.0).copy(pumpOn = false)
        )

        val filtered = ChartSeries.filterGlitches(rows, "pompa", "pump")

        assertEquals(listOf(0.0, 100.0, 0.0), filtered)
    }

    @Test
    fun freshLiveEndpointIsNotHiddenByStepFilter() {
        val rows = listOf(point(1_000, 76.0), point(61_000, 76.0), point(121_000, 53.5, live = true))

        val filtered = ChartSeries.filterGlitches(rows, "t_ogrz", "temp")

        assertEquals(53.5, filtered.last()!!, 0.001)
    }

    @Test
    fun historicalEndpointOutlierStillGetsFiltered() {
        val rows = listOf(point(1_000, 76.0), point(61_000, 76.0), point(121_000, 53.5))

        val filtered = ChartSeries.filterGlitches(rows, "t_ogrz", "temp")

        assertNull(filtered.last())
    }

    @Test
    fun liveEndpointStillMustPassPhysicalSensorBounds() {
        val rows = listOf(point(1_000, 76.0), point(61_000, 76.0), point(121_000, 150.0, live = true))

        val filtered = ChartSeries.filterGlitches(rows, "t_ogrz", "temp")

        assertNull(filtered.last())
    }

    @Test
    fun historyAndLivePointsAreMergedChronologically() {
        val history = listOf(point(1_000, 30.0), point(3_000, 32.0))
        val live = listOf(point(4_000, 34.0, live = true), point(2_000, 31.0, live = true))

        val merged = mergeChartPoints(history, live)

        assertEquals(listOf(1_000L, 2_000L, 3_000L, 4_000L), merged.map { it.ts })
    }

    @Test
    fun liveObservationAtSameTimeFollowsArchiveObservation() {
        val history = listOf(point(1_000, 30.0), point(2_000, 32.0))
        val live = listOf(point(2_000, 35.0, live = true))

        val merged = mergeChartPoints(history, live)

        assertEquals(listOf(1_000L, 2_000L, 2_000L), merged.map { it.ts })
        assertEquals(32.0, merged[1].t_ogrz!!, 0.001)
        assertEquals(35.0, merged[2].t_ogrz!!, 0.001)
    }

    @Test
    fun duplicateLiveTimestampKeepsNewestSnapshot() {
        val live = listOf(point(2_000, 31.0, live = true), point(2_000, 33.0, live = true))

        val merged = mergeChartPoints(emptyList(), live)

        assertEquals(1, merged.size)
        assertEquals(33.0, merged.single().t_ogrz!!, 0.001)
    }

    /** [0.31.112] bit 3 `state` = mieszadło; poziom PRACA 85 (niżej niż pompa), brak pola state → nieznany. */
    @Test
    fun mixerSeriesMapsStateBit3AndStaysBelowPump() {
        val both = pumpPoint(state = PUMP_ON_STATE_BIT or MIXER_ON_STATE_BIT)
        val onlyMixer = pumpPoint(state = MIXER_ON_STATE_BIT)
        val none = pumpPoint(state = 0L)
        val unknown = pumpPoint(state = 0L, stateKnown = false)
        assertEquals(true, both.mixerOn); assertEquals(true, both.pumpOn)
        assertEquals(true, onlyMixer.mixerOn); assertEquals(false, onlyMixer.pumpOn)
        assertEquals(MIXER_ON_LEVEL, ChartSeries.value(onlyMixer, "mieszadlo")!!, 0.001)
        assertTrue(MIXER_ON_LEVEL >= 50.0 && MIXER_ON_LEVEL < 100.0)
        assertEquals(0.0, ChartSeries.value(none, "mieszadlo")!!, 0.001)
        assertNull(unknown.mixerOn)
        assertNull(ChartSeries.value(unknown, "mieszadlo"))
        assertTrue(ChartSeries.PUMP.any { it.ch == "mieszadlo" && it.group == "pump" })
        assertTrue(onlyMixer.copy(pumpOn = null).hasValues())
    }

    /** [0.31.112] reguły automatyki mieszadła jak w firmware: auto ∧ !override ∧ (piec ≥ 55 ∨ rozpalanie). */
    @Test
    fun mixerRulesMirrorFirmware() {
        assertTrue(MixerRules.workAllowed(true, false, 55.0, false))
        assertTrue(MixerRules.workAllowed(true, false, 20.0, true))
        assertTrue(!MixerRules.workAllowed(true, false, 43.5, false))   // screen 30.11: piec 43,5 °C → stoi
        assertTrue(!MixerRules.workAllowed(false, false, 70.0, false))
        assertTrue(!MixerRules.workAllowed(true, true, 70.0, false))
        assertTrue(!MixerRules.workAllowed(true, false, null, false))
    }

    /** [0.31.113] centrala 3.58.25+: trociny > 35 °C z histerezą 1 °C; wybór reguły po polu fw. */
    @Test
    fun mixerSawdustRuleMirrorsFirmware35825() {
        assertEquals(MixerRules.TempRule.BOILER, MixerRules.tempRule("v3.58.24"))
        assertEquals(MixerRules.TempRule.SAWDUST, MixerRules.tempRule("v3.58.25"))
        assertEquals(MixerRules.TempRule.SAWDUST, MixerRules.tempRule("3.59.0"))
        assertEquals(MixerRules.TempRule.BOILER, MixerRules.tempRule(""))
        assertEquals(MixerRules.TempRule.BOILER, MixerRules.tempRule(null))
        // próg > 35 (nie >=), histereza do <= 34
        assertTrue(!MixerRules.sawdustAllowed(false, true, 35.0))
        assertTrue(MixerRules.sawdustAllowed(false, true, 35.1))
        assertTrue(MixerRules.sawdustAllowed(true, true, 34.5))
        assertTrue(!MixerRules.sawdustAllowed(true, true, 34.0))
        // stary / brak odczytu nie zmienia decyzji
        assertTrue(!MixerRules.sawdustAllowed(false, false, 80.0))
        assertTrue(MixerRules.sawdustAllowed(true, false, 10.0))
        assertTrue(MixerRules.sawdustAllowed(true, true, null))
        assertTrue(!MixerRules.sawdustAllowed(false, true, Double.NaN))
        // screen 30.11: piec 43,5 °C bez znaczenia — trociny 40 °C → pracuje
        assertTrue(MixerRules.workAllowedSawdust(true, false, 40.0, true, false, false))
        assertTrue(!MixerRules.workAllowedSawdust(true, true, 40.0, true, false, false))
        assertTrue(!MixerRules.workAllowedSawdust(false, false, 40.0, true, false, false))
        assertTrue(MixerRules.workAllowedSawdust(true, false, 20.0, true, false, true))
    }
}
