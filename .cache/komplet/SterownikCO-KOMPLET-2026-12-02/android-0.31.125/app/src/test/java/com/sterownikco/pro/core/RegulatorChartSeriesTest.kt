package com.sterownikco.pro.core

import com.sterownikco.pro.ui.chart.buildChartView
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.nio.file.Files

/**
 * [0.31.120] Serie regulatora zdarzeniowego na wykresie (centrala 3.58.33): pola `zd_tkor` / `zd_tf` / `zd_pred` / `zd_ruch`
 * w rekordzie 1 min, obiekt `zd` w statusie, cache dnia v2, katalog serii i pasmo zadana ± histereza.
 */
class RegulatorChartSeriesTest {

    /** Rekord 1:1 z testu PC firmware'u 3.58.33 (`tests/test_telemetria_zd.cpp`), próbka z ruchem. */
    private val record33 = """{"seq":11,"ts":1796556660,"mono":660000,"a":[0,485,612,0,0,0,0,0,0,0,0],"k":0,"s":74,"state":0,"q":0,"sim":0,
        "zd_tkor":62.2,"zd_tf":61.8,"zd_pred":65.2,"zd_ruch":1,"age":[5,5,5,5,5,5,5,5,5,5,5]}"""

    /** Ten sam rekord bez pól regulatora = format 3.58.32 i starsze. */
    private val record32 = """{"seq":10,"ts":1796556600,"mono":600000,"a":[0,485,612,0,0,0,0,0,0,0,0],"k":0,"s":74,"state":0,"q":0,"sim":0,
        "age":[5,5,5,5,5,5,5,5,5,5,5]}"""

    @Test fun firmware3_58_33RecordIsParsedIntoRegulatorFields() {
        val row = Rtdb.parseRecord("2026/12/06/1122334455667788-0000000B", JSONObject(record33))
        assertNotNull(row)
        assertEquals(62.2, row!!.zd_tkor!!, 1e-9)
        assertEquals(61.8, row.zd_tf!!, 1e-9)
        assertEquals(65.2, row.zd_pred!!, 1e-9)
        assertTrue(row.zd_ruch)
        val p = row.toPoint()
        assertEquals(61.2, p.t_ogrz!!, 1e-9)          // czujnik (kanał 2) bez zmian
        assertEquals(62.2, p.zd_tkor!!, 1e-9)         // kocioł wg regulatora = czujnik + poprawka 1.0 K
        assertEquals(65.2, ChartSeries.value(p, "zd_pred")!!, 1e-9)
        assertEquals(REG_MOVE_LEVEL, ChartSeries.value(p, "reg_ruch")!!, 0.0)
        assertEquals(true, p.regMoveOn)
    }

    @Test fun olderRecordWithoutRegulatorFieldsStaysUnknownNotFalse() {
        val p = Rtdb.parseRecord("x", JSONObject(record32))!!.toPoint()
        assertNull(p.zd_tkor); assertNull(p.zd_tf); assertNull(p.zd_pred)
        assertNull("brak pól zd_* = brak informacji o ruchu (nie „bez ruchu”)", p.regMoveOn)
        assertNull(ChartSeries.value(p, "reg_ruch"))
        assertNull(ChartSeries.value(p, "zd_tkor"))
    }

    @Test fun recordWithValuesButNoMoveMeansNoMove() {
        val json = JSONObject(record33); json.remove("zd_ruch")
        val p = Rtdb.parseRecord("x", json)!!.toPoint()
        assertEquals(false, p.regMoveOn)
        assertEquals(0.0, ChartSeries.value(p, "reg_ruch")!!, 0.0)
        // sam bit ruchu bez wartości (regulator bez estymaty) też jest ruchem
        val onlyMove = JSONObject(record32).put("zd_ruch", 1)
        assertEquals(true, Rtdb.parseRecord("x", onlyMove)!!.toPoint().regMoveOn)
    }

    @Test fun outOfRangeOrSimulatedRegulatorValuesAreDropped() {
        val bad = JSONObject(record33).put("zd_tkor", 999.9).put("zd_pred", "abc")
        val p = Rtdb.parseRecord("x", bad)!!.toPoint()
        assertNull(p.zd_tkor); assertNull(p.zd_pred); assertEquals(61.8, p.zd_tf!!, 1e-9)
        val sim = JSONObject(record33).put("is_sim", true)
        val ps = Rtdb.parseRecord("x", sim)!!.toPoint()
        assertNull(ps.zd_tkor); assertNull(ps.regMoveOn)
    }

    @Test fun pointWithOnlyRegulatorDataCountsAsHavingValues() {
        val p = TelemPoint(
            ts = 1L, seq = 1L, t_zewn = null, t_bojler = null, t_ogrz = null, t_ogrz_sr = null, t_powrot = null, t_panel = null,
            t_pokoj = null, t_trociny = null, wilgotnosc = null, cisnienie = null, dym = null, klapa = null, syberka = null,
            zd_pred = 57.0
        )
        assertTrue(p.hasValues())
        assertTrue(p.copy(zd_pred = null, regMoveOn = false).hasValues())
        assertFalse(p.copy(zd_pred = null).hasValues())
    }

    @Test fun catalogHasRegulatorSeriesWithLineStylesInTemperatureGroup() {
        val byId = ChartSeries.TEMP.associateBy { it.id }
        assertEquals("dash", byId.getValue("reg_tkor").dash)
        assertEquals("dot", byId.getValue("reg_pred").dash)
        assertEquals("dot", byId.getValue("reg_tf").dash)
        assertTrue(byId.getValue("reg_tkor").on); assertTrue(byId.getValue("reg_pred").on); assertFalse(byId.getValue("reg_tf").on)
        // znaczniki ruchów: w katalogu temperatur (widoczne bez grupy POMPA), ale rysowane jak grupa pompy
        val ruch = byId.getValue("reg_ruch")
        assertEquals("pump", ruch.group); assertEquals("reg_ruch", ruch.ch)
        assertEquals("", byId.getValue("ogrz").dash)
        assertEquals(ChartSeries.ALL["zd_tkor"]?.id, "reg_tkor")
        assertTrue(ChartSeries.BOUNDS.containsKey("zd_pred"))
    }

    @Test fun chartViewScalesTemperatureAxisToRegulatorLinesButNotToMoveMarkers() {
        val base = Rtdb.parseRecord("a", JSONObject(record33))!!.toPoint()
        val rows = listOf(base, base.copy(ts = base.ts + 60_000, seq = 12, zd_pred = 70.0, regMoveOn = false))
        val series = ChartSeries.TEMP.filter { it.id in setOf("ogrz", "reg_tkor", "reg_pred", "reg_ruch") }.map { it.copy(on = true) }
        val view = buildChartView(rows, series, 1f, 1f, "COMMON", false)
        assertEquals(listOf(61.2, 61.2), view.values["ogrz"])
        assertEquals(listOf(62.2, 62.2), view.values["reg_tkor"])
        assertEquals(listOf(65.2, 70.0), view.values["reg_pred"])
        assertEquals(listOf(REG_MOVE_LEVEL, 0.0), view.values["reg_ruch"])
        assertEquals("°C", view.axisUnit)
        assertTrue("oś obejmuje przewidywanie 70 °C", view.max >= 70.0)
        assertTrue("znacznik ruchu (100) nie rozciąga osi °C", view.max < 90.0)
        assertFalse(view.dual)
    }

    @Test fun dayCacheV2RoundTripsRegulatorFieldsAndRejectsV1Files() {
        val dir = Files.createTempDirectory("reg-chart").toFile()
        try {
            val cache = TelemetryDayCache(dir)
            val row = Rtdb.parseRecord("r33", JSONObject(record33))!!
            val old = Rtdb.parseRecord("r32", JSONObject(record32))!!
            cache.write("2026-12-06", listOf(old, row))
            val back = cache.read("2026-12-06")!!.rows
            assertEquals(2, back.size)
            assertNull(back[0].zd_tkor); assertFalse(back[0].zd_ruch)
            assertEquals(62.2, back[1].zd_tkor!!, 1e-9); assertEquals(61.8, back[1].zd_tf!!, 1e-9)
            assertEquals(65.2, back[1].zd_pred!!, 1e-9); assertTrue(back[1].zd_ruch)
            // plik zapisany przez 0.31.119 (v1) nie ma pól regulatora -> odrzucony, dzień pobierze się ponownie
            java.io.File(dir, "2026-12-05.json").writeText(
                """{"v":1,"saved":1,"rows":[["old",1,1700000000,0,[60],0,0,0,0,0,0,1,2.5]]}"""
            )
            assertNull(cache.read("2026-12-05"))
            // krótszy wiersz v2 (13 pól, bez regulatora) nadal czytelny
            java.io.File(dir, "2026-12-04.json").writeText(
                """{"v":2,"saved":1,"rows":[["short",1,1700000000,0,[60],0,0,0,0,0,0,1,2.5]]}"""
            )
            val short = cache.read("2026-12-04")!!.rows.single()
            assertEquals(2.5, short.t_zewn_2!!, 0.0); assertNull(short.zd_pred); assertFalse(short.zd_ruch)
        } finally { dir.deleteRecursively() }
    }

    @Test fun statusZdObjectIsParsedAndMissingOnOlderFirmware() {
        val s = PiecState()
        s.applyIncomingData(JSONObject("""{"trybRegSerw":1,"wyprzedzenieServo":30,"tempZadServo":55,"histerServo":1,
            "zd":{"tryb":1,"tkor":56.3,"tf":56.1,"v":0.04,"pred":57.3,"d":1.9,"tau":12,"n":40,"ruchy":7,"ost_ruch_min":9}}"""))
        assertTrue(s.hasData("zd"))
        assertEquals(56.3, s.zdTkor, 1e-9); assertEquals(56.1, s.zdTf, 1e-9); assertEquals(57.3, s.zdPred, 1e-9)
        assertEquals(0.04, s.zdV, 1e-9); assertEquals(1.9, s.zdD, 1e-9); assertEquals(7, s.zdRuchy); assertEquals(9, s.zdOstRuchMin)
        // regulator bez estymaty: null-e w JSON (centrala wysyła "tkor":null) -> NaN, ale obiekt jest
        s.applyIncomingData(JSONObject("""{"zd":{"tryb":1,"tkor":null,"tf":null,"v":0.00,"pred":null,"d":0.00,"tau":0,"n":0,"ruchy":0,"ost_ruch_min":null}}"""))
        assertTrue(s.hasData("zd")); assertTrue(s.zdTkor.isNaN()); assertEquals(-1, s.zdOstRuchMin); assertEquals(0, s.zdRuchy)
        // starsza centrala (≤ 3.58.32 w Firebase) nie ma obiektu
        s.applyIncomingData(JSONObject("""{"trybRegSerw":1}"""))
        assertFalse(s.hasData("zd")); assertTrue(s.zdPred.isNaN())
    }
}
