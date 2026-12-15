package com.sterownikco.pro.core

import org.json.JSONObject
import java.util.Locale

/**
 * [0.31.135] Logi panelu LCD (centrala 3.59.0+).
 *
 * Panel pokojowy wysyła porcje logu do centrali (`POST /api/panel-log`),
 * a centrala trzyma dwa pliki: `panel_log_a.txt` (bieżący) i `panel_log_b.txt`
 * (poprzedni), do 32 kB każdy. Przełącznik „zapisuj logi panelu" żyje w NVS
 * centrali — to **ten sam przełącznik, co Telegram** (`/panel_log_wlacz` /
 * `/panel_log_wylacz`). Aplikacja korzysta z tych samych endpointów HTTP co
 * strona WWW, więc nic po stronie firmware nie trzeba wgrywać.
 *
 * Wartości w [PanelLogInfo] pochodzą z `GET /api/panel-log-status`.
 * `-1` = pole nieobecne (np. starsza centrala niż 3.59.0).
 */
data class PanelLogInfo(
    val saving: Boolean,
    val sizeA: Long,
    val sizeB: Long,
    val portions: Long,
    val duplicates: Long,
    val errors: Long,
)

/** Czytelny rozmiar pliku, np. `512 B` / `12,3 kB`; `—` gdy bajty nieznane. */
fun formatPanelLogSize(bytes: Long): String = when {
    bytes < 0 -> "—"
    bytes < 1024 -> "$bytes B"
    else -> String.format(Locale.ROOT, "%.1f kB", bytes / 1024.0)
}

/** Sparsuj odpowiedź `/api/panel-log-status`. `null` gdy czegokolwiek brakuje. */
fun parsePanelLogStatus(body: String?): PanelLogInfo? {
    if (body.isNullOrBlank()) return null
    return try {
        val o = JSONObject(body)
        if (!o.has("zapis")) return null
        PanelLogInfo(
            saving = o.optBoolean("zapis", false),
            sizeA = o.optLong("rozmiarA", -1L),
            sizeB = o.optLong("rozmiarB", -1L),
            portions = o.optLong("porcji", -1L),
            duplicates = o.optLong("duplikatow", -1L),
            errors = o.optLong("bledow", -1L),
        )
    } catch (e: Exception) {
        null
    }
}

/** Sparsuj odpowiedź `/api/panel-log-toggle` (po POST). `null` = brak potwierdzenia. */
fun parsePanelLogToggle(body: String?): Boolean? {
    if (body.isNullOrBlank()) return null
    return try {
        val o = JSONObject(body)
        if (!o.has("ok") || !o.optBoolean("ok", false)) return null
        if (!o.has("zapis")) return null
        o.optBoolean("zapis")
    } catch (e: Exception) {
        null
    }
}

/** Sparsuj odpowiedź `/api/panel-log-clear`. `true` = wyczyszczone. */
fun parsePanelLogClear(body: String?): Boolean {
    if (body.isNullOrBlank()) return false
    return try {
        JSONObject(body).optBoolean("ok", false)
    } catch (e: Exception) {
        false
    }
}
