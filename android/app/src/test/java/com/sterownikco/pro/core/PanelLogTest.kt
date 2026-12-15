package com.sterownikco.pro.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** [0.31.135] `/api/panel-log-*` — parsowanie odpowiedzi centrali 3.59.0+. */
class PanelLogTest {

    @Test
    fun statusJestParsowany() {
        val info = parsePanelLogStatus("""{"zapis":true,"rozmiarA":16384,"rozmiarB":1024,"porcji":42,"duplikatow":3,"bledow":1}""")!!

        assertTrue(info.saving)
        assertEquals(16384L, info.sizeA)
        assertEquals(1024L, info.sizeB)
        assertEquals(42L, info.portions)
        assertEquals(3L, info.duplicates)
        assertEquals(1L, info.errors)
    }

    @Test
    fun brakPolaZapisOdrzucany() {
        assertNull(parsePanelLogStatus("""{"rozmiarA":100}"""))
    }

    @Test
    fun smiecioweOdpowiedziOdrzucane() {
        assertNull(parsePanelLogStatus(null))
        assertNull(parsePanelLogStatus(""))
        assertNull(parsePanelLogStatus("not json"))
        assertNull(parsePanelLogStatus("{}"))
    }

    @Test
    fun starszaCentralaBezLicznikow() {
        val info = parsePanelLogStatus("""{"zapis":false}""")!!

        assertFalse(info.saving)
        assertEquals(-1L, info.sizeA)   // -1 = pole nieznane, nie 0
        assertEquals(-1L, info.portions)
    }

    @Test
    fun togglePotwierdzaZmiane() {
        assertEquals(true, parsePanelLogToggle("""{"ok":true,"zapis":true}"""))
        assertEquals(false, parsePanelLogToggle("""{"ok":true,"zapis":false}"""))
        assertNull(parsePanelLogToggle("""{"ok":false}"""))
        assertNull(parsePanelLogToggle("""{"ok":true}"""))
        assertNull(parsePanelLogToggle("nonsense"))
        assertNull(parsePanelLogToggle(null))
    }

    @Test
    fun clearPotwierdzaSkasowanie() {
        assertTrue(parsePanelLogClear("""{"ok":true}"""))
        assertFalse(parsePanelLogClear("""{"ok":false}"""))
        assertFalse(parsePanelLogClear("nonsense"))
        assertFalse(parsePanelLogClear(null))
    }

    @Test
    fun rozmiarCzytelny() {
        assertEquals("—", formatPanelLogSize(-1))
        assertEquals("0 B", formatPanelLogSize(0))
        assertEquals("512 B", formatPanelLogSize(512))
        assertEquals("2.0 kB", formatPanelLogSize(2048))
        assertEquals("32.0 kB", formatPanelLogSize(32768))
    }
}
