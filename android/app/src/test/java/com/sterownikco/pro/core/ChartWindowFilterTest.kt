package com.sterownikco.pro.core

import org.junit.Assert.assertEquals
import org.junit.Test

class ChartWindowFilterTest {
    @Test
    fun keepsOnlyRowsInsideTheSelectedIntervalIncludingEndpoints() {
        val rows = listOf(999L, 1_000L, 1_500L, 2_000L, 2_001L).map(::point)

        assertEquals(
            listOf(1_000L, 1_500L, 2_000L),
            filterChartWindow(rows, startMs = 1_000L, endMs = 2_000L).map { it.ts }
        )
    }

    @Test
    fun invalidWindowIsEmpty() {
        assertEquals(emptyList<TelemPoint>(), filterChartWindow(listOf(point(1_500L)), 2_000L, 1_000L))
    }

    private fun point(ts: Long) = TelemPoint(
        ts = ts, seq = 0L,
        t_zewn = null, t_bojler = null, t_ogrz = null, t_ogrz_sr = null,
        t_powrot = null, t_panel = null, t_pokoj = null, t_trociny = null,
        wilgotnosc = null, cisnienie = null, dym = null, klapa = null, syberka = null
    )
}
