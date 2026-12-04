package com.sterownikco.pro.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** [0.31.122] Kierunek ruchu z pozycji serw + analiza „czy regulator ma rację”. */
class RegulatorAnalysisTest {

    private fun pt(min: Int, ogrz: Double?, syb: Double? = 70.0, klapa: Double? = 0.0, pred: Double? = null, move: Boolean? = null, pump: Boolean? = false) =
        TelemPoint(
            ts = 1_700_000_000_000L + min * 60_000L, seq = min.toLong(),
            t_zewn = null, t_bojler = null, t_ogrz = ogrz, t_ogrz_sr = null, t_powrot = null, t_panel = null, t_pokoj = null, t_trociny = null,
            wilgotnosc = null, cisnienie = null, dym = null, klapa = klapa, syberka = syb,
            pumpOn = pump, zd_pred = pred, regMoveOn = move
        )

    @Test fun directionFromServoDeltaToPreviousSample() {
        val rows = listOf(pt(0, 55.0, syb = 66.0), pt(1, 55.0, syb = 70.0, move = true), pt(2, 55.0, syb = 70.0))
        assertEquals(1, regMoveDirection(rows, 1))                       // syberek 66→70 = otwarcie
        val close = listOf(pt(0, 55.0, syb = 70.0, klapa = 30.0), pt(1, 55.0, syb = 70.0, klapa = 0.0, move = true))
        assertEquals(-1, regMoveDirection(close, 1))                     // klapa 30→0 = domknięcie
    }

    @Test fun directionFallsBackToNextSampleWhenServoStillMoving() {
        val rows = listOf(pt(0, 55.0, syb = 70.0), pt(1, 55.0, syb = 70.0, move = true), pt(2, 55.0, syb = 60.0))
        assertEquals(-1, regMoveDirection(rows, 1))
    }

    @Test fun directionUnknownWithoutPositionsOrAcrossGap() {
        val rows = listOf(pt(0, 55.0, syb = null, klapa = null), pt(1, 55.0, syb = null, klapa = null, move = true))
        assertEquals(0, regMoveDirection(rows, 1))
        val gap = listOf(pt(0, 55.0, syb = 50.0), pt(10, 55.0, syb = 70.0, move = true))   // 10 min przerwy — nie wiążemy
        assertEquals(0, regMoveDirection(gap, 1))
    }

    @Test fun analysisCountsBandTimeForecastErrorAndMovesAgainst() {
        // 60 min: czujnik 53 (pod pasmem 54..56) przez 40 min, potem 55 (w paśmie) przez 20 min.
        val rows = ArrayList<TelemPoint>()
        for (m in 0 until 60) {
            val ogrz = if (m < 40) 53.0 else 55.0
            // prognoza o 20 min do przodu: zawsze 60 → błąd wobec Ogrz.(t+20) = 7 lub 5
            val syb = when { m < 10 -> 70.0; m < 30 -> 60.0; else -> 70.0 }
            rows.add(pt(m, ogrz, syb = syb, pred = 60.0, move = (m == 10 || m == 30)))
        }
        val a = analyzeRegulator(rows, zad = 55.0, hist = 1.0, wMin = 20)!!
        assertEquals(60, a.samples)
        assertEquals(20 * 100.0 / 60, a.inBandPct, 1e-9)
        assertEquals(2, a.moves)
        assertEquals(1, a.closes); assertEquals(1, a.opens)
        // domknięcie o m=10 przy czujniku 53 (pod pasmem) = pod prąd; otwarcie o m=30 przy 53 = zgodne
        assertEquals(1, a.movesAgainst)
        // pary prognoza→rzeczywistość: m=0..39 (target ≤ 59): 20 par z błędem 7 (target < 40) + 20 par z błędem 5
        assertEquals(40, a.errPairs)
        assertEquals(6.0, a.meanAbsErr, 1e-9)
        assertTrue(a.verdict.isNotBlank())
    }

    @Test fun analysisNeedsSetpointAndEnoughSamples() {
        val rows = (0 until 5).map { pt(it, 55.0) }
        assertNull(analyzeRegulator(rows, 55.0, 1.0, 20))
        assertNull(analyzeRegulator((0 until 30).map { pt(it, 55.0) }, 0.0, 1.0, 20))
        val ok = analyzeRegulator((0 until 30).map { pt(it, 55.0) }, 55.0, 1.0, 0)!!
        assertEquals(100.0, ok.inBandPct, 1e-9)
        assertTrue(ok.meanAbsErr.isNaN())                                 // wyprzedzenie 0 = brak oceny prognozy
        assertEquals("Regulator trzyma pasmo. Nic nie zmieniaj.", ok.verdict)
    }
}
