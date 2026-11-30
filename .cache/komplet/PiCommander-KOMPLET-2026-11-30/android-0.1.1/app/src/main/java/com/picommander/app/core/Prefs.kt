package com.picommander.app.core

import android.content.Context
import android.content.SharedPreferences

/**
 * Wspólne SharedPreferences — jeden obiekt, klucze jako const val K_...
 * (wzór z projektu pieca: jeden Prefs na całą aplikację).
 */
class Prefs(ctx: Context) {
    private val sp: SharedPreferences =
        ctx.applicationContext.getSharedPreferences("picommander", Context.MODE_PRIVATE)

    fun loadDevices(): MutableList<Device> = DeviceStore.parse(sp.getString(K_DEVICES, "") ?: "")

    fun saveDevices(list: List<Device>) {
        sp.edit().putString(K_DEVICES, DeviceStore.dump(list)).apply()
    }

    fun getString(key: String, def: String = ""): String = sp.getString(key, def) ?: def

    fun putString(key: String, value: String) {
        sp.edit().putString(key, value).apply()
    }

    companion object {
        const val K_DEVICES = "devices"
        const val K_SCAN_CIDR = "scan_cidr"
    }
}
