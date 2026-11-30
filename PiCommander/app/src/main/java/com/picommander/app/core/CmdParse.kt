package com.picommander.app.core

/**
 * Parser odpowiedzi komend w formacie „PC_KLUCZ: wartosc" — czysta logika,
 * testy JVM w CmdParseTest. Używane przez ekrany Informacje/Monitorowanie.
 */
object CmdParse {

    /** Mapa z linii „PC_KLUCZ: wartość" (inne linie ignorowane). */
    fun labeled(output: String): Map<String, String> {
        val map = LinkedHashMap<String, String>()
        for (line in output.lines()) {
            val t = line.trim()
            if (!t.startsWith("PC_")) continue
            val rest = t.substring(3)
            val c = rest.indexOf(": ")
            if (c > 0) {
                map[rest.substring(0, c)] = rest.substring(c + 2).trim()
            }
        }
        return map
    }

    /** Wartość klucza albo tekst zastępczy. */
    fun pick(output: String, key: String, fallback: String = "—"): String =
        labeled(output)[key]?.ifBlank { fallback } ?: fallback
}
