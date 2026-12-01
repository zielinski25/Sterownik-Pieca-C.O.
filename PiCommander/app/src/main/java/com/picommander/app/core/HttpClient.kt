package com.picommander.app.core

import java.io.BufferedReader
import java.io.InputStreamReader
import java.io.OutputStreamWriter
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

    /** Jedno zadanie HTTP: metoda + URL + opcjonalne cialo (POST/PUT). */
    data class Req(val method: String, val url: String, val body: String? = null)

    /**
     * Parsuje specyfikacje polecenia na zadanie HTTP. Czysta funkcja (testy JVM).
     * Skladnia:
     *   "/api/status"                        -> GET  <baza>/api/status
     *   "http://host/api/x"                  -> GET  http://host/api/x
     *   "POST /api/pompa-manual {json}"      -> POST <baza>/api/pompa-manual z cialem
     *   "POST /api/x"                        -> POST bezciala
     * Bez przedrostka metody = GET (jak dawniej). Baza moze miec koncowy /.
     */
    fun parseReq(spec: String, base: String): Req {
        val s = spec.trim()
        val up = s.uppercase()
        if (up.startsWith("POST ") || up.startsWith("PUT ") || up.startsWith("DELETE ") ||
            up.startsWith("GET ")
        ) {
            val sp = s.indexOf(' ')
            val method = s.substring(0, sp).uppercase()
            val rest = s.substring(sp + 1).trim()
            val path: String
            val body: String?
            val bodyIdx = rest.indexOf(' ')
            if (bodyIdx > 0) {
                path = rest.substring(0, bodyIdx)
                body = rest.substring(bodyIdx + 1).trim().ifEmpty { null }
            } else {
                path = rest
                body = null
            }
            return Req(method, join(base, path), body)
        }
        return Req("GET", join(base, s), null)
    }

    private fun join(base: String, path: String): String {
        val b = base.trimEnd('/')
        return if (path.startsWith("http")) path
        else if (path.startsWith("/")) b + path
        else "$b/$path"
    }

    /** GET z limitem czasu i rozmiaru odpowiedzi; błąd = HttpRes(-1, opis). */
    fun get(rawUrl: String, timeoutMs: Int = 5000, maxBytes: Int = 2048): HttpRes =
        request(Req("GET", rawUrl), timeoutMs, maxBytes)

    /** Dowolne zadanie HTTP (GET/POST/PUT/DELETE). Błąd sieci = kod -1. */
    fun request(req: Req, timeoutMs: Int = 5000, maxBytes: Int = 2048): HttpRes {
        return try {
            val conn = URL(req.url).openConnection() as HttpURLConnection
            try {
                conn.connectTimeout = timeoutMs
                conn.readTimeout = timeoutMs
                conn.requestMethod = req.method
                conn.instanceFollowRedirects = true
                if (req.body != null) {
                    conn.doOutput = true
                    conn.setRequestProperty("Content-Type", "application/json; charset=utf-8")
                    OutputStreamWriter(conn.outputStream, Charsets.UTF_8).use { it.write(req.body) }
                }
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

    /**
     * Wyciąga tytuł <title>…</title> ze strony WWW — po tym poznajemy
     * w skanerze, CO TO ZA urządzenie (np. „Ryby LED", „Piec C.O.").
     * Brak tytułu = pusty tekst. Czysta funkcja (testy JVM).
     */
    fun htmlTitle(body: String): String {
        val m = Regex("<title[^>]*>([\\s\\S]*?)</title>", RegexOption.IGNORE_CASE).find(body)
            ?: return ""
        return m.groupValues[1]
            .replace(Regex("\\s+"), " ")
            .trim()
            .take(48)
    }
}
