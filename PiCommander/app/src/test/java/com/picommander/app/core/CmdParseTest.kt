package com.picommander.app.core

import org.junit.Assert.assertEquals
import org.junit.Test

class CmdParseTest {

    @Test
    fun parsuje_linie_pc_klucz() {
        val out = """
            jakes tam smieci z stderr
            PC_HOST: zgemmah82h
            PC_ARCH: armv7l
            PC_OS: Debian GNU/Linux 11 (bullseye)
        """.trimIndent()
        val map = CmdParse.labeled(out)
        assertEquals("zgemmah82h", map["HOST"])
        assertEquals("armv7l", map["ARCH"])
        assertEquals("Debian GNU/Linux 11 (bullseye)", map["OS"])
    }

    @Test
    fun wartosci_z_dwukropkami_zostaja_w_calosci() {
        val out = "PC_UNAME: Linux tv 5.15.0 #1 SMP Mon Jan 1 00:00:00 2024"
        assertEquals("Linux tv 5.15.0 #1 SMP Mon Jan 1 00:00:00 2024", CmdParse.pick(out, "UNAME"))
    }

    @Test
    fun brak_klucza_daje_zastepczy() {
        assertEquals("—", CmdParse.pick("PC_HOST: x", "MEM"))
        assertEquals("brak", CmdParse.pick("PC_MEM: ", "MEM", "brak"))
    }

    @Test
    fun ignoruje_linie_bez_pc() {
        val map = CmdParse.labeled("bash: free: not found\nPC_MEM: 123\nlosowy tekst: 1")
        assertEquals(1, map.size)
        assertEquals("123", map["MEM"])
    }
}
