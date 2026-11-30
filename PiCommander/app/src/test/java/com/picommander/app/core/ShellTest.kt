package com.picommander.app.core

import org.junit.Assert.assertEquals
import org.junit.Test

class ShellTest {

    @Test
    fun quote_zwykla_sciezka() {
        assertEquals("'/home/root'", Shell.quote("/home/root"))
    }

    @Test
    fun quote_spacje_i_polskie_znaki() {
        assertEquals("'/home/Mój Katalog/plik.txt'", Shell.quote("/home/Mój Katalog/plik.txt"))
    }

    @Test
    fun quote_apostrof_w_sciezce() {
        assertEquals("'a'\\''b'", Shell.quote("a'b"))
    }

    @Test
    fun quote_pusta_sciezka() {
        assertEquals("''", Shell.quote(""))
    }
}
