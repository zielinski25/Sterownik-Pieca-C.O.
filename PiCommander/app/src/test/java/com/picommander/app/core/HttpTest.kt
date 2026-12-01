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

    @Test
    fun parseReq_get_domyslny() {
        val r = HttpClient.parseReq("/api/status", "http://192.168.100.151:80")
        assertEquals("GET", r.method)
        assertEquals("http://192.168.100.151:80/api/status", r.url)
        assertEquals(null, r.body)
    }

    @Test
    fun parseReq_get_bez_slasha_w_sciezce() {
        val r = HttpClient.parseReq("api/status", "http://esp:80")
        assertEquals("GET", r.method)
        assertEquals("http://esp:80/api/status", r.url)
    }

    @Test
    fun parseReq_post_z_cialem() {
        val r = HttpClient.parseReq("POST /api/pompa-manual {\"stan\":\"auto\"}", "http://c:80")
        assertEquals("POST", r.method)
        assertEquals("http://c:80/api/pompa-manual", r.url)
        assertEquals("{\"stan\":\"auto\"}", r.body)
    }

    @Test
    fun parseReq_post_bezciala() {
        val r = HttpClient.parseReq("POST /api/x", "http://c:80")
        assertEquals("POST", r.method)
        assertEquals("http://c:80/api/x", r.url)
        assertEquals(null, r.body)
    }

    @Test
    fun parseReq_pelny_adres_zostaje() {
        val r = HttpClient.parseReq("http://192.168.100.108/api/on", "http://inny:80")
        assertEquals("GET", r.method)
        assertEquals("http://192.168.100.108/api/on", r.url)
    }

    @Test
    fun parseReq_baza_z_koncowym_slashem() {
        val r = HttpClient.parseReq("/api/status", "http://c:80/")
        assertEquals("http://c:80/api/status", r.url)
    }

    @Test
    fun htmlTitle_zwykly_tytul() {
        assertEquals("Ryby LED", HttpClient.htmlTitle("<html><head><title>Ryby LED</title></head></html>"))
    }

    @Test
    fun htmlTitle_zlamany_wiersz_i_atrybuty() {
        assertEquals("Piec C.O. v3", HttpClient.htmlTitle("<TITLE lang=\"pl\">\n  Piec   C.O. v3\n</TITLE>"))
    }

    @Test
    fun htmlTitle_bratytulu_pusty() {
        assertEquals("", HttpClient.htmlTitle("<html><body>bez tytulu</body></html>"))
        assertEquals("", HttpClient.htmlTitle(""))
    }
}
