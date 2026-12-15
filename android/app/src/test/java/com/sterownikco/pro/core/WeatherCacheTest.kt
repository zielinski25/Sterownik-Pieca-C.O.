package com.sterownikco.pro.core

import org.junit.Assert.*
import org.junit.Test

class WeatherCacheTest {
    private val key = WeatherRequestKey("51.0", "21.0", 7)

    @Test fun cachedDataRetainsTimestampAndExactLocationAndDays() {
        val raw = """{"current":{"temperature_2m":0},"hourly":{"time":[]}}"""
        val saved = WeatherCache.encode(key, raw, 1000L)
        val restored = WeatherCache.decode(saved, key, 2000L)!!
        assertEquals(1000L, restored.savedAtMs)
        assertNotNull(Weather.parseCached(restored.raw, 7))
        assertNull(WeatherCache.decode(saved, key.copy(lat = "52"), 2000L))
        assertNull(WeatherCache.decode(saved, key.copy(lon = "22"), 2000L))
        assertNull(WeatherCache.decode(saved, key.copy(days = 14), 2000L))
    }

    @Test fun hourlyWeatherChartFieldsAreReadFromForecast() {
        val raw = """{"hourly":{"time":["2026-12-15T16:00","2026-12-15T17:00"],"temperature_2m":[4,5],"wind_speed_10m":[12,15],"wind_gusts_10m":[20,24],"relative_humidity_2m":[72,68],"cloud_cover":[80,55],"precipitation":[0.2,0.0],"precipitation_probability":[45,10],"surface_pressure":[1004,1003],"uv_index":[0,0]}}"""
        val weather = Weather.parseCached(raw, 7)!!
        val nextHour = weather.hourly[1]
        assertEquals(15.0, nextHour.wind, 0.001)
        assertEquals(24.0, nextHour.windGusts!!, 0.001)
        assertEquals(68.0, nextHour.humidity!!, 0.001)
        assertEquals(55.0, nextHour.cloud, 0.001)
        assertEquals(1003.0, nextHour.pressure!!, 0.001)
        assertEquals(0.0, nextHour.uv!!, 0.001)
    }

    @Test fun chartHistoryWindowExcludesFutureHoursAndKeepsTheCurrentHour() {
        val hours = listOf(
            WHour(1_000L, 2.0, 4.0, 20.0, 0.0, null, 0, true),
            WHour(2_000L, 3.0, 5.0, 30.0, 0.0, null, 0, true),
            WHour(3_000L, 4.0, 6.0, 40.0, 0.0, null, 0, true)
        )

        assertEquals(listOf(2_000L), Weather.chartHistoryWindow(hours, 1_500L, 2_500L).map { it.time })
    }

    @Test fun historicalHoursKeepObservedWeatherFieldsAndDoNotInventRainProbability() {
        val raw = """{"hourly":{"time":["2026-12-14T16:00"],"temperature_2m":[2],"wind_speed_10m":[9],"wind_gusts_10m":[15],"relative_humidity_2m":[81],"cloud_cover":[90],"precipitation":[0.4],"surface_pressure":[1001],"uv_index":[0]}}"""
        val hour = Weather.parseCached(raw, 2)!!.hourly.single()

        assertEquals(2.0, hour.temp, 0.001)
        assertEquals(9.0, hour.wind, 0.001)
        assertEquals(15.0, hour.windGusts!!, 0.001)
        assertEquals(0.4, hour.precip, 0.001)
        assertNull(hour.precipProb)
        assertEquals(1001.0, hour.pressure!!, 0.001)
    }

    @Test fun corruptOrFutureCacheIsNotTreatedAsFresh() {
        val saved = WeatherCache.encode(key, "{}", 2000L)
        assertNull(WeatherCache.decode(saved, key, 1000L))
        assertNull(WeatherCache.decode("bad json", key, 1000L))
        assertNull(WeatherCache.decode(null, key, 1000L))
        assertNull(WeatherCache.decode("x".repeat(1_000_001), key, 1000L))
    }
}
