package com.sterownikco.pro.widget

import android.content.Context
import android.os.SystemClock
import android.util.Log
import com.sterownikco.pro.core.OutdoorSource
import com.sterownikco.pro.core.Prefs
import com.sterownikco.pro.core.Weather
import okhttp3.OkHttpClient
import java.util.concurrent.TimeUnit

/**
 * [0.31.110] Odświeżanie prognozy dla WIDŻETU w tle.
 *
 * Dotąd prognozę (`piec_pogoda_temp_v1` + czas) zapisywała wyłącznie aplikacja na pierwszym planie.
 * Widżet uznaje ją za świeżą przez 2 h — jeśli telefon leżał dłużej bez otwierania aplikacji,
 * prognoza wygasała i pole ZEWN. pokazywało „—" zamiast temperatury z internetu.
 *
 * Teraz usługa monitoringu (pętla minutowa) woła [refreshIfDue]: gdy auto-zastępowanie jest włączone
 * (albo źródłem kafelka jest Pogoda), a zapisana prognoza ma ponad 30 min, pobiera bieżące dane
 * Open-Meteo (1 dzień) i zapisuje temp / RH / odczuwalną + czas, po czym przerysowuje widżety.
 * Nie dotyka cache zakładki Pogoda ([Prefs.K_WEATHER_CACHE]) — ta ma własny klucz (liczba dni).
 */
internal object WidgetForecastRefresher {
    private const val TAG = "WidgetForecast"
    /** Prognoza młodsza niż tyle nie jest odświeżana (Open-Meteo i tak aktualizuje co ~15 min). */
    const val REFRESH_AFTER_MS = 30L * 60_000L
    /** Po nieudanej próbie następna najwcześniej za tyle (nie młócimy sieci przy braku zasięgu). */
    const val RETRY_AFTER_MS = 5L * 60_000L

    @Volatile private var lastAttemptElapsed = 0L

    private val http: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(8, TimeUnit.SECONDS).readTimeout(10, TimeUnit.SECONDS)
            .callTimeout(15, TimeUnit.SECONDS)
            .followRedirects(false).followSslRedirects(false).retryOnConnectionFailure(false)
            .build()
    }

    /** Czysta decyzja (do testów): czy teraz pobierać. */
    fun isDue(enabled: Boolean, savedAtMs: Long, nowMs: Long, lastAttemptElapsed: Long, nowElapsed: Long): Boolean {
        if (!enabled) return false
        if (lastAttemptElapsed > 0L && nowElapsed - lastAttemptElapsed < RETRY_AFTER_MS) return false
        if (savedAtMs <= 0L) return true
        val age = nowMs - savedAtMs
        return age < 0L || age >= REFRESH_AFTER_MS
    }

    suspend fun refreshIfDue(ctx: Context) {
        val app = ctx.applicationContext
        val prefs = try { Prefs(app) } catch (e: Exception) { return }
        val enabled = prefs.getInt(Prefs.K_NET_FALLBACK, 1) != 0 ||
            prefs.getInt(Prefs.K_OUTDOOR_TILE_SOURCE, 1) == OutdoorSource.POGODA
        val savedAt = prefs.getLong(Prefs.K_POGODA_TS, 0L)
        val nowElapsed = SystemClock.elapsedRealtime()
        if (!isDue(enabled, savedAt, System.currentTimeMillis(), lastAttemptElapsed, nowElapsed)) return
        lastAttemptElapsed = nowElapsed
        val lat = prefs.get(Prefs.K_LAT) ?: "51.066389"
        val lon = prefs.get(Prefs.K_LON) ?: "21.509167"
        val real = try { Weather.fetch(http, lat, lon, 1) } catch (e: Exception) { null }
        if (real == null) {
            Log.w(TAG, "Prognoza dla widżetu: brak odpowiedzi Open-Meteo, ponowię za ${RETRY_AFTER_MS / 60_000} min")
            return
        }
        val cur = real.data.current
        if (!cur.temp.isFinite()) return
        try {
            prefs.set(Prefs.K_POGODA_TEMP, String.format(java.util.Locale.US, "%.1f", cur.temp))
            if (cur.humidity.isFinite()) prefs.set(Prefs.K_POGODA_RH, Math.round(cur.humidity).toString())
            prefs.set(Prefs.K_POGODA_FEELS, if (cur.feelsLike.isFinite()) String.format(java.util.Locale.US, "%.1f", cur.feelsLike) else "")
            prefs.setLong(Prefs.K_POGODA_TS, System.currentTimeMillis())
        } catch (e: Exception) {
            return
        }
        Log.i(TAG, "Prognoza dla widżetu odświeżona w tle: ${cur.temp} °C")
        try { PiecWidget.renderAll(app) } catch (e: Exception) { /* widżet nie może wywalić usługi */ }
    }
}
