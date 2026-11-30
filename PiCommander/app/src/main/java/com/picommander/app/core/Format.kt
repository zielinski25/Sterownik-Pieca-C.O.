package com.picommander.app.core

import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** Formatowanie do UI — czysta logika (bez Androida), testy JVM w FormatTest. */
object Format {

    /** Rozmiar pliku: "512 B", "1,5 KB", "2,3 MB", "1,1 GB" (przecinek jak po polsku). */
    fun bytes(n: Long): String {
        if (n < 0) return "0 B"
        if (n < 1024) return "$n B"
        val units = listOf("KB", "MB", "GB", "TB")
        var v = n.toDouble() / 1024.0
        var u = 0
        while (v >= 1024.0 && u < units.size - 1) {
            v /= 1024.0
            u++
        }
        val s = String.format(Locale.US, "%.1f", v)
        return s.replace('.', ',') + " " + units[u]
    }

    /** Data z epoki (sekundy): "2026-11-30 14:22". */
    fun date(epochSec: Long): String {
        val fmt = SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.getDefault())
        return fmt.format(Date(epochSec * 1000L))
    }
}
