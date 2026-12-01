package com.picommander.app.core

import org.json.JSONArray
import org.json.JSONObject

/**
 * Urządzenie w sieci domowej (Raspberry Pi, serwer, ESP, dekoder, drukarka...).
 * Logika JSON jest czysta (bez Androida) — testy JVM w DeviceTest.
 */
data class Device(
    val id: String,
    val name: String,
    val host: String,
    val port: Int = 22,
    val user: String = "pi",
    val password: String = "",
    val type: String = "INNE",
    val mac: String = "",
    val note: String = "",
    val timeoutSec: Int = 15,
    val authMode: String = "HASLO",
    val quickCmds: List<String> = emptyList(),
    val favDirs: List<String> = emptyList(),
    val httpPort: Int = 0
) {
    /** Czy urządzenie jest typu ESP (sterowanie przez HTTP, bez SSH). */
    fun isEsp(): Boolean = type == "ESP"

    /** Efektywny port panelu WWW: 0 = brak; ESP bez ustawień ma domyślnie 80. */
    fun effHttpPort(): Int = when {
        httpPort > 0 -> httpPort
        isEsp() -> 80
        else -> 0
    }

    /** Bazowy adres HTTP urządzenia: http://host:port (bez końcowego /). */
    fun httpBase(): String = "http://${host}:${effHttpPort().coerceAtLeast(80)}"
    fun toJson(): JSONObject = JSONObject().apply {
        put("id", id)
        put("name", name)
        put("host", host)
        put("port", port)
        put("user", user)
        put("password", password)
        put("type", type)
        put("mac", mac)
        put("note", note)
        put("timeoutSec", timeoutSec)
        put("authMode", authMode)
        put("quick", JSONArray(quickCmds))
        put("favs", JSONArray(favDirs))
        put("httpPort", httpPort)
    }

    companion object {
        /** Typy urządzeń — dobierz profil w UI. */
        val TYPES = listOf("RPI", "SERWER", "ESP", "DEKODER", "DRUKARKA", "INNE")

        /** Emoji typu urządzenia (wygląd kart i list). */
        fun emoji(type: String): String = when (type) {
            "RPI" -> "\uD83D\uDDA5\uFE0F"      // 🖥️
            "SERWER" -> "\uD83D\uDDC4\uFE0F"   // 🗄️
            "ESP" -> "\u26A1"                  // ⚡
            "DEKODER" -> "\uD83D\uDCFA"        // 📺
            "DRUKARKA" -> "\uD83D\uDDB6\uFE0F" // 🖨️
            else -> "\uD83D\uDCE6"             // 📦
        }

        fun fromJson(o: JSONObject): Device = Device(
            id = o.getString("id"),
            name = o.optString("name", ""),
            host = o.getString("host"),
            port = o.optInt("port", 22),
            user = o.optString("user", "pi"),
            password = o.optString("password", ""),
            type = o.optString("type", "INNE"),
            mac = o.optString("mac", ""),
            note = o.optString("note", ""),
            timeoutSec = o.optInt("timeoutSec", 15),
            authMode = o.optString("authMode", "HASLO"),
            quickCmds = jsonToList(o.optJSONArray("quick")),
            favDirs = jsonToList(o.optJSONArray("favs")),
            httpPort = o.optInt("httpPort", 0)
        )

        private fun jsonToList(arr: JSONArray?): List<String> {
            if (arr == null) return emptyList()
            return (0 until arr.length()).map { arr.getString(it) }
        }
    }
}

/** Serializacja listy urządzeń (Prefs trzyma to jako jeden string JSON). */
object DeviceStore {
    fun parse(json: String): MutableList<Device> {
        if (json.isBlank()) return mutableListOf()
        val arr = JSONArray(json)
        return (0 until arr.length()).map { Device.fromJson(arr.getJSONObject(it)) }.toMutableList()
    }

    fun dump(list: List<Device>): String {
        val arr = JSONArray()
        list.forEach { arr.put(it.toJson()) }
        return arr.toString()
    }
}
