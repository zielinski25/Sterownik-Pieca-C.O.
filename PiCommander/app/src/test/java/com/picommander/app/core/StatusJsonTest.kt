package com.picommander.app.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class StatusJsonTest {

    @Test
    fun proste_pola() {
        val rows = StatusJson.rows("""{"t_ogrz":55.5,"pompa":true,"fw":"3.58.23"}""")
        assertEquals(3, rows.size)
        assertEquals("55.5", rows.first { it.first == "t_ogrz" }.second)
        assertEquals("true", rows.first { it.first == "pompa" }.second)
        assertEquals("3.58.23", rows.first { it.first == "fw" }.second)
    }

    @Test
    fun zagniezdzenia_jako_kropki() {
        val rows = StatusJson.rows("""{"led":{"r":10,"g":20},"ok":1}""")
        assertEquals("10", rows.first { it.first == "led.r" }.second)
        assertEquals("20", rows.first { it.first == "led.g" }.second)
        assertEquals("1", rows.first { it.first == "ok" }.second)
    }

    @Test
    fun nie_json_daje_pusta_liste() {
        assertTrue(StatusJson.rows("HTTP 404 not found").isEmpty())
        assertTrue(StatusJson.rows("").isEmpty())
    }

    @Test
    fun posortowane_po_kluczu() {
        val rows = StatusJson.rows("""{"b":2,"a":1,"c":3}""")
        assertEquals(listOf("a", "b", "c"), rows.map { it.first })
    }
}
