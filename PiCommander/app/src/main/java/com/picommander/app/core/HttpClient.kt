package com.picommander.app.core

import java.net.HttpURLConnection
import java.net.URL

/**
 * Prosty klient HTTP dla urządzeń bez SSH (ESP32/ESP8266, panele WWW, kamery).
 * Czysty JVM — testy w HttpTest. Bez nowych zależności (java.net).
 */
object HttpClient {

    /** Buduje adres http://host:port/sciezka (sciezka bez / tez dziala). */
    fun url(host: String, port: Int, path: String): String {
        val p = if (path.startsWith("/")) path else "/$path"
        return "http://$host:$port$p"
    }

    data class HttpRes(val code: Int, val body: String) {
        /** Tekst do okna terminala: naglowek HTTP + poczatek tresci. */
        fun asText(): String = if (code == -1) "BŁĄD: $body" else "HTTP $code\n${body.take(2000)}"
    }

    /** GET z limitem czasu i rozmiaru odpowiedzi; błąd = HttpRes(-1, opis). */
    fun get(rawUrl: String, timeoutMs: Int = 5000, maxBytes: Int = 2048): HttpRes {
        return try {
            val conn = URL(rawUrl).openConnection() as HttpURLConnection
            try {
                conn.connectTimeout = timeoutMs
                conn.readTimeout = timeoutMs
                conn.requestMethod = "GET"
                conn.instanceFollowRedirects = true
                val code = conn.responseCode
                val stream = if (code in 200..299) conn.inputStream else conn.errorStream
                val body = stream?.use { ins ->
                    val buf = ByteArray(maxBytes)
                    var n = 0
                    while (n < maxBytes) {
                        val r = ins.read(buf, n, maxBytes - n)
                        if (r == -1) break
                        n += r
                    }
                    buf.decodeToString(0, n)
                } ?: ""
                HttpRes(code, body)
            } finally {
                conn.disconnect()
            }
        } catch (e: Exception) {
            HttpRes(-1, e.message ?: "brak połączenia")
        }
    }
}
