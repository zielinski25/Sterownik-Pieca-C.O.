package com.picommander.app.core

import org.junit.Assert.assertEquals
import org.junit.Test

class HttpTest {

    @Test
    fun url_bez_slasha_w_sciezce() {
        assertEquals("http://192.168.100.108:80/api/on", HttpClient.url("192.168.100.108", 80, "/api/on"))
    }

    @Test
    fun url_ze_slashem_w_sciezce() {
        assertEquals("http://esp:8080/x", HttpClient.url("esp", 8080, "x"))
    }

    @Test
    fun asText_zwykla_odpowiedz() {
        assertEquals("HTTP 200\nOK", HttpClient.HttpRes(200, "OK").asText())
    }

    @Test
    fun asText_blad_sieci() {
        assertEquals("BŁĄD: brak", HttpClient.HttpRes(-1, "brak").asText())
    }

    @Test
    fun asText_tnie_dlugie_tresci() {
        val long = "a".repeat(5000)
        val out = HttpClient.HttpRes(200, long).asText()
        assertEquals(2000 + "HTTP 200\n".length, out.length)
    }
}
