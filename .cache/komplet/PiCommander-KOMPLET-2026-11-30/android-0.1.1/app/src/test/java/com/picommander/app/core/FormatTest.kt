package com.picommander.app.core

import org.junit.Assert.assertEquals
import org.junit.Test

class FormatTest {

    @Test
    fun bajty_male() {
        assertEquals("0 B", Format.bytes(0))
        assertEquals("512 B", Format.bytes(512))
        assertEquals("1023 B", Format.bytes(1023))
    }

    @Test
    fun bajty_kb() {
        assertEquals("1,0 KB", Format.bytes(1024))
        assertEquals("1,5 KB", Format.bytes(1536))
    }

    @Test
    fun bajty_mb_gb() {
        assertEquals("1,0 MB", Format.bytes(1048576))
        assertEquals("2,5 MB", Format.bytes(2621440))
        assertEquals("1,0 GB", Format.bytes(1073741824L))
    }

    @Test
    fun ujemne_traktujemy_jak_zero() {
        assertEquals("0 B", Format.bytes(-5))
    }
}
