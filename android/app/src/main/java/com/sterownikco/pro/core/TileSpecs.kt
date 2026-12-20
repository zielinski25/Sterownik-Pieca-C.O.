package com.sterownikco.pro.core

/* ══════════════════════════════════════════════════════════════════════════
   `renderDashboard()` z Piec.html — czysta funkcja: stan → specyfikacja
   kafelków (wartość, jednostka, opis, plakietka, kolor, pasek, ilustracja).
   ══════════════════════════════════════════════════════════════════════════ */

data class TilePositionMeter(
    val label: String,
    val degrees: Int?,
    val percentage: Int?,
    val pendingTarget: Boolean = false
) {
    val fraction: Double? get() = percentage?.div(100.0)
    val angleText: String get() = degrees?.let { "${it}°" } ?: "—"
    val percentageText: String get() = percentage?.let { "$it%" } ?: "—"
}

data class TileSpec(
    val id: String,
    val title: String,
    val grid: Int,
    val value: String,
    val unit: String = "",
    val desc: String = "",
    val badge: String = "LIVE",
    val badgeCls: String = "live",
    val cls: String = "c-none",
    val state: String = "",
    val frac: Double = 0.0,
    val positionMeters: List<TilePositionMeter> = emptyList(),
    val vcol: String = "",
    val sim: Boolean = false,
    val stale: Boolean = false,
    val artKey: String = "",
    /** [0.31.103] Wartość pochodzi z internetu (Open-Meteo) — kafelek dostaje mały globus. */
    val net: Boolean = false
)

internal fun buildServoPositionMeters(
    klapaDegrees: Int?,
    syberkaDegrees: Int?,
    klapaPreview: ServoPositionPreview? = null,
    syberkaPreview: ServoPositionPreview? = null,
    /** [0.31.118] zakres roboczy z centrali 3.58.29: 100 % klapy = klapaMaxDeg, 0 % syberka = syberekMinDeg. */
    klapaMaxDeg: Int = 180,
    syberekMinDeg: Int = 0
): List<TilePositionMeter> {
    fun meter(label: String, degrees: Int?, maxDegrees: Int, workMin: Int, workMax: Int, preview: ServoPositionPreview?): TilePositionMeter {
        val validPreview = preview?.takeIf {
            it.targetDegrees in 0..maxDegrees && it.requestedPercent in 0..100
        }
        val validDegrees = validPreview?.targetDegrees ?: degrees?.takeIf { it in 0..maxDegrees }
        val percentage = validPreview?.requestedPercent
            ?: validDegrees?.let { servoPercent(it, workMin, workMax) }
        return TilePositionMeter(label, validDegrees, percentage, pendingTarget = validPreview != null)
    }

    return listOf(
        meter("KLAPA", klapaDegrees, maxDegrees = 180, workMin = 0, workMax = klapaMaxDeg.coerceIn(10, 180), preview = klapaPreview),
        meter("SYBEREK", syberkaDegrees, maxDegrees = 90, workMin = syberekMinDeg.coerceIn(0, 80), workMax = 90, preview = syberkaPreview)
    )
}

data class DashboardTileDef(
    val id: String,
    val title: String,
    val grid: Int,
    val description: String,
    val defaultOn: Boolean = false
)

object TileDefs {
    val TILES = listOf(
        DashboardTileDef("zewn", "Zewnętrzna", 1, "Temperatura na zewnątrz", true),
        DashboardTileDef("ogrz", "Piec C.O.", 1, "Bieżąca temperatura pieca", true),
        DashboardTileDef("bojler", "Bojler", 1, "Temperatura wody w bojlerze", true),
        DashboardTileDef("panel", "Panel słoneczny", 1, "Temperatura kolektora", true),
        DashboardTileDef("pokoj", "Pomieszczenie", 1, "Temperatura w pomieszczeniu", true),
        DashboardTileDef("cisnienie", "Ciśnienie", 1, "Ciśnienie atmosferyczne", true),
        DashboardTileDef("wilgotnosc", "Wilgotność", 1, "Wilgotność powietrza", true),
        DashboardTileDef("powrot", "Powrót C.O.", 1, "Temperatura wody wracającej z instalacji"),
        DashboardTileDef("ogrz_sr", "Średnia pieca", 1, "Uśredniony odczyt temperatury pieca"),
        DashboardTileDef("trociny", "Temperatura trocin", 1, "Temperatura czujnika zasobnika"),
        DashboardTileDef("weather", "Pogoda teraz", 1, "Aktualna pogoda z Open-Meteo"),
        DashboardTileDef("pompa", "Pompa", 2, "Stan i wybrana strategia pompy", true),
        DashboardTileDef("serwo", "Serwo", 2, "Tryb oraz położenie klapy i syberka", true),
        DashboardTileDef("mieszadlo", "Mieszadło", 2, "Stan pracy mieszadła", true),
        DashboardTileDef("dym", "Czujnik dymu", 2, "Odczyt ADC i stan czujnika", true),
        DashboardTileDef("alarmy", "Bezpieczeństwo", 2, "Podsumowanie alarmów kotła i kolektora")
    )
    val DEFAULT_VISIBLE_IDS: Set<String> = TILES.filter { it.defaultOn }.map { it.id }.toSet()
}

/** Move a tile to the target slot while preserving the order of other dashboard sections. */
internal fun reorderTileWithinSection(
    order: List<String>,
    definitions: List<DashboardTileDef>,
    draggedId: String,
    targetId: String
): List<String> {
    if (draggedId == targetId) return order
    val byId = definitions.associateBy { it.id }
    val section = byId[draggedId]?.grid ?: return order
    if (byId[targetId]?.grid != section) return order

    val sectionOrder = order.filter { byId[it]?.grid == section }.toMutableList()
    val from = sectionOrder.indexOf(draggedId)
    val target = sectionOrder.indexOf(targetId)
    if (from < 0 || target < 0) return order

    sectionOrder.removeAt(from)
    sectionOrder.add(target.coerceIn(0, sectionOrder.size), draggedId)

    var sectionIndex = 0
    return order.map { id ->
        if (byId[id]?.grid == section) sectionOrder[sectionIndex++] else id
    }
}

/** Źródła kafelka "Zewnętrzna" (ustawienie telefonu, nie centrali). */
object OutdoorSource {
    const val ZEW1 = 1
    const val ZEW2 = 2
    const val POGODA = 3
    /** Prognoza starsza niż to = "PROGNOZA NIEAKTUALNA" (Open-Meteo odświeżane co ~30 min). */
    const val FORECAST_FRESH_MS = 2L * 60L * 60_000L
    fun isValid(source: Int) = source == ZEW1 || source == ZEW2 || source == POGODA
    fun normalize(source: Int) = if (isValid(source)) source else ZEW1
    fun isForecastFresh(fetchedAtMs: Long, nowMs: Long = System.currentTimeMillis()) =
        fetchedAtMs > 0L && nowMs - fetchedAtMs in 0L..FORECAST_FRESH_MS
    /**
     * [0.31.103] Czy zastąpić odczyt czujnika prognozą: tylko gdy auto włączone, czujnik nie jest
     * symulowany, odczytu brak lub jest nieaktualny, a prognoza jest świeża i ma liczbę.
     */
    fun shouldFallback(
        enabled: Boolean, sensorValue: Double, sensorStale: Boolean, simulated: Boolean,
        forecast: Double, forecastAtMs: Long, nowMs: Long = System.currentTimeMillis()
    ): Boolean = enabled && !simulated && (!sensorValue.isFinite() || sensorStale) &&
        forecast.isFinite() && isForecastFresh(forecastAtMs, nowMs)

    fun clock(fetchedAtMs: Long): String {
        if (fetchedAtMs <= 0L) return "—"
        val c = java.util.Calendar.getInstance().apply { timeInMillis = fetchedAtMs }
        return String.format(java.util.Locale.US, "%02d:%02d", c.get(java.util.Calendar.HOUR_OF_DAY), c.get(java.util.Calendar.MINUTE))
    }
}

/**
 * Kafelek diagnostyczny: wybór źródła nigdy nie modyfikuje stanu sterownika.
 * `forecast` / `forecastAtMs` = temperatura bieżąca Open-Meteo i czas jej pobrania (źródło 3);
 * prognoza nie zależy od łączności z centralą, więc `stale` jej nie dotyczy.
 */
internal fun outdoorTemperatureTile(
    source: Int, ds: Double, dht: Double, dsSimulated: Boolean, dsSimMinutes: Int, stale: Boolean,
    forecast: Double = Double.NaN, forecastAtMs: Long = 0L, nowMs: Long = System.currentTimeMillis(),
    netFallback: Boolean = false, feelsLike: Double = Double.NaN
): TileSpec {
    val useDht = source == OutdoorSource.ZEW2
    val simulated = !useDht && source != OutdoorSource.POGODA && dsSimulated
    val sensorValue = if (useDht) dht else ds
    // [0.31.103] Brak/nieaktualny odczyt czujnika → automatycznie temperatura z internetu (z globusem).
    val fallback = source != OutdoorSource.POGODA &&
        OutdoorSource.shouldFallback(netFallback, sensorValue, stale, simulated, forecast, forecastAtMs, nowMs)
    val useForecast = source == OutdoorSource.POGODA || fallback
    val value = if (useForecast) forecast else sensorValue
    val readingText = if (value.isFinite()) String.format(java.util.Locale.US, "%.1f", value) else "—"
    val condition = if (!value.isFinite()) "oczekiwanie na odczyt" else if (value < 0) "mróz" else if (value > 25) "upał" else "odczyt stabilny"
    val forecastFresh = OutdoorSource.isForecastFresh(forecastAtMs, nowMs)
    val sensorName = if (useDht) "Zew 2" else "Zew 1"
    // [0.31.107] Przy wartości z internetu opis (mała czcionka) niesie temperaturę odczuwalną — jak w zakładce Pogoda.
    val feels = if (useForecast && value.isFinite() && feelsLike.isFinite()) String.format(java.util.Locale.US, "%.1f", feelsLike) else null
    val description = when {
        fallback && feels != null -> sensorName + (if (!sensorValue.isFinite()) " brak danych" else " nieaktualne") + " · odcz. " + feels + " °C"
        fallback -> sensorName + (if (!sensorValue.isFinite()) " brak danych" else " nieaktualne") + " · internet z " + OutdoorSource.clock(forecastAtMs)
        useForecast && !value.isFinite() -> "Pogoda · Open-Meteo · oczekiwanie na prognozę"
        useForecast && feels != null -> "odczuwalna " + feels + " °C · z " + OutdoorSource.clock(forecastAtMs)
        useForecast -> "Pogoda · Open-Meteo · z " + OutdoorSource.clock(forecastAtMs)
        else -> sensorName + " · " + if (simulated) "symulacja ($dsSimMinutes min)" else condition
    }
    val status = when {
        simulated -> ("SYMULACJA ${dsSimMinutes}M" to "sim")
        !value.isFinite() -> ("BRAK DANYCH" to "stale")
        useForecast && !forecastFresh -> ("PROGNOZA NIEAKTUALNA" to "stale")
        useForecast -> ("PROGNOZA" to "live")
        stale -> ("NIEAKTUALNE" to "stale")
        else -> ("LIVE" to "live")
    }
    val tileStale = if (useForecast) !forecastFresh else stale
    val min = if (useDht) -40.0 else -25.0
    val max = if (useDht) 80.0 else 45.0
    val fraction = if (value.isFinite()) ((value - min) / (max - min)).coerceIn(0.0, 1.0) else 0.0
    return TileSpec(
        id = "zewn", title = "Zewnętrzna", grid = 1, value = readingText, unit = "°C",
        cls = if (!value.isFinite()) "c-none" else if (value < 0) "c-flame2" else if (value > 15) "c-ember" else "c-flame",
        frac = fraction, desc = description,
        vcol = if (value < 0) "#7dd3fc" else if (value > 15) "#ffb86b" else "",
        badge = status.first, badgeCls = status.second,
        // [0.31.106] Ilustracja zawsze pogodowa (słońce/chmury/deszcz — jak w zakładce Pogoda); globus tylko przy wartości.
        sim = simulated, stale = tileStale, artKey = "zewn",
        net = useForecast && value.isFinite()
    )
}

/** [0.31.103] Kafelek wilgotności: DHT22, a gdy brak/nieaktualny odczyt (lub DHT22 nie odpowiada — [0.31.105]) — wilgotność z Open-Meteo (globus). */
internal fun humidityTile(
    hu: Double, simulated: Boolean, simMinutes: Int, stale: Boolean,
    forecastRh: Double = Double.NaN, forecastAtMs: Long = 0L, nowMs: Long = System.currentTimeMillis(),
    netFallback: Boolean = false, dhtAlive: Boolean = true
): TileSpec {
    // [0.31.105] Centrala przy padzie DHT22 TRZYMA ostatnią wilgotność (poprzedniaWilgotnosc) i dalej ją
    // wysyła, ale t_zewn_2 (ta sama ramka DHT22) wygasza po 135 s → null. Gdy więc Zew 2 nie ma odczytu,
    // wilgotność z centrali też jest martwa — traktujemy ją jak brak danych i bierzemy z internetu.
    val dead = !simulated && !dhtAlive
    val sensorRh = if (dead) Double.NaN else hu
    val fallback = OutdoorSource.shouldFallback(netFallback, sensorRh, stale, simulated, forecastRh, forecastAtMs, nowMs)
    val value = if (fallback) forecastRh else hu
    val text = if (value.isFinite()) Math.round(value).toString() else "—"
    val condition = if (!value.isFinite()) "oczekiwanie na odczyt" else if (value > 70) "podwyższona" else "w normie"
    val desc = when {
        fallback -> "DHT22 " + (if (dead) "nie odpowiada" else if (!hu.isFinite()) "brak danych" else "nieaktualne") +
            " · internet z " + OutdoorSource.clock(forecastAtMs)
        simulated -> "symulacja ($simMinutes min)"
        dead && hu.isFinite() -> "DHT22 nie odpowiada · ostatnia wartość"
        else -> condition
    }
    val status = when {
        simulated -> ("SYMULACJA ${simMinutes}M" to "sim")
        fallback -> ("PROGNOZA" to "live")
        !hu.isFinite() -> ("BRAK DANYCH" to "stale")
        stale || dead -> ("NIEAKTUALNE" to "stale")
        else -> ("LIVE" to "live")
    }
    return TileSpec(
        id = "wilgotnosc", title = "Wilgotność", grid = 1, value = text, unit = "%",
        cls = if (value.isFinite()) "c-flame2" else "c-none",
        frac = if (value.isFinite()) ((value - 10.0) / 90.0).coerceIn(0.0, 1.0) else 0.0,
        desc = desc, badge = status.first, badgeCls = status.second,
        sim = simulated, stale = if (fallback) false else (stale || dead), artKey = "wilgotnosc", net = fallback
    )
}

fun buildTiles(m: AppModel, weatherCode: Int, isDay: Boolean): List<TileSpec> {
    val S = m.S
    fun fmt1(v: Double) = if (v.isFinite()) String.format(java.util.Locale.US, "%.1f", v) else "—"
    fun rounded(v: Double) = if (v.isFinite()) Math.round(v).toString() else "—"
    fun norm(v: Double, min: Double, max: Double) =
        if (v.isFinite() && max > min) ((v - min) / (max - min)).coerceIn(0.0, 1.0) else 0.0
    fun symDesc(pole: String, base: String): String =
        if (S.symAktywna(pole)) "symulacja (${S.sym[pole]?.min ?: 0} min)" else base
    fun badge(pole: String, dataKey: String? = null): Pair<String, String>? {
        if (S.symAktywna(pole)) return ("SYMULACJA " + (S.sym[pole]?.min ?: 0) + "M") to "sim"
        val key = dataKey ?: PiecState.SYM_POLA[pole] ?: pole
        if (!S.hasData(key)) return "BRAK DANYCH" to "stale"
        if (!S.online || !m.isFbFresh) return "NIEAKTUALNE" to "stale"
        return null
    }

    val out = ArrayList<TileSpec>()
    val stale = !S.online || !m.isFbFresh

    // Wybór działa wyłącznie na kafelku; DHT nie przejmuje symulacji DS.
    out.add(outdoorTemperatureTile(
        source = m.outdoorTileSource,
        ds = S.valOf("zewn", "t_zewn"),
        dht = S.valOf("zewn_2", "t_zewn_2"),
        dsSimulated = S.symAktywna("zewn"),
        dsSimMinutes = S.sym["zewn"]?.min ?: 0,
        stale = stale,
        forecast = m.weather?.current?.temp ?: Double.NaN,
        forecastAtMs = m.weatherFetchedAtWall,
        netFallback = m.netFallback,
        feelsLike = m.weather?.current?.feelsLike ?: Double.NaN
    ))

    // ── ogrz ────────────────────────────────────────────────────────────────
    val to = S.valOf("ogrz", "t_ogrz")
    val ogrzAlarmKnown = S.hasData("alarm_ogrzewanie")
    val ogrzAlarm = ogrzAlarmKnown && S.alarm_ogrzewanie
    val ogrzDataBadge = badge("ogrz")
    val ogrzBadge = when {
        ogrzAlarm -> "ALARM" to "alarm"
        S.symAktywna("ogrz") -> "SYMULACJA" to "sim"
        ogrzDataBadge != null -> ogrzDataBadge
        ogrzAlarmKnown -> "BRAK ALARMU" to "live"
        else -> "ALARM? BRAK DANYCH" to "stale"
    }
    out.add(
        TileSpec(
            id = "ogrz", title = "Piec C.O.", grid = 1, value = fmt1(to), unit = "°C", cls = if (to.isFinite()) "c-ember" else "c-none",
            frac = norm(to, 10.0, 99.0), desc = symDesc("ogrz", if (!to.isFinite()) "oczekiwanie na odczyt" else "śr. " + fmt1(S.valOf("ogrz_sr", "t_ogrz_sr")) + "°C") +
                if (!ogrzAlarmKnown) " · alarm: brak danych" else if (ogrzAlarm) " · alarm" else "",
            state = if (ogrzAlarm) "err" else "",
            badge = ogrzBadge.first, badgeCls = ogrzBadge.second,
            sim = S.symAktywna("ogrz"), stale = stale, artKey = "ogrz"
        )
    )

    // ── bojler ───────────────────────────────────────────────────────────────
    val tb = S.valOf("bojler", "t_bojler")
    out.add(
        TileSpec(
            id = "bojler", title = "Bojler", grid = 1, value = fmt1(tb), unit = "°C", cls = if (tb.isFinite()) "c-ember" else "c-none",
            frac = norm(tb, 10.0, 95.0),
            desc = symDesc("bojler", if (!tb.isFinite()) "oczekiwanie na odczyt" else if (tb > 48) "woda gorąca" else if (tb > 30) "woda ciepła" else "woda chłodna"),
            badge = badge("bojler")?.first ?: "LIVE", badgeCls = badge("bojler")?.second ?: "live",
            sim = S.symAktywna("bojler"), stale = stale, artKey = "bojler"
        )
    )

    // ── panel ────────────────────────────────────────────────────────────────
    val tp = S.valOf("panel", "t_panel")
    val panelAlarmKnown = S.hasData("alarm_panel")
    val panelAlarm = panelAlarmKnown && S.alarm_panel
    val panelDataBadge = badge("panel")
    val panelBadge = when {
        panelAlarm -> "ALARM" to "alarm"
        S.symAktywna("panel") -> "SYMULACJA" to "sim"
        panelDataBadge != null -> panelDataBadge
        panelAlarmKnown -> "BRAK ALARMU" to "live"
        else -> "ALARM? BRAK DANYCH" to "stale"
    }
    val panelRadiation = m.weather?.current?.let { m.radEst(it) } ?: Double.NaN
    val panelDesc = listOfNotNull(
        when {
            S.symAktywna("panel") -> symDesc("panel", "")
            !tp.isFinite() -> "oczekiwanie na odczyt"
            else -> null
        },
        if (!isDay) null else if (panelRadiation.isFinite()) {
            "Meteo: ${rounded(panelRadiation)} W/m²"
        } else {
            "Meteo: brak danych"
        }
    ).joinToString(" · ")
    out.add(
        TileSpec(
            id = "panel", title = "Panel słon.", grid = 1, value = fmt1(tp), unit = "°C", cls = if (tp.isFinite()) "c-slonce" else "c-none",
            frac = norm(tp, 0.0, 140.0),
            desc = panelDesc +
                if (!panelAlarmKnown) " · alarm: brak danych" else if (panelAlarm) " · alarm" else "",
            state = if (panelAlarm) "err" else "",
            badge = panelBadge.first, badgeCls = panelBadge.second,
            sim = S.symAktywna("panel"), stale = stale, artKey = "panel"
        )
    )

    // ── pokoj ────────────────────────────────────────────────────────────────
    val tr = S.valOf("pokoj", "t_pokoj")
    out.add(
        TileSpec(
            id = "pokoj", title = "Pomieszczenie", grid = 1, value = fmt1(tr), unit = "°C", cls = if (tr.isFinite()) "c-ok" else "c-none",
            frac = norm(tr, 8.0, 45.0), desc = symDesc("pokoj", if (!tr.isFinite()) "oczekiwanie na odczyt" else if (tr < 16.0) "zimno" else if (tr < 19.0) "chłodno" else if (tr <= 24.0) "komfort cieplny" else "ciepło"),
            badge = badge("pokoj")?.first ?: "LIVE", badgeCls = badge("pokoj")?.second ?: "live",
            sim = S.symAktywna("pokoj"), stale = stale, artKey = "pokoj"
        )
    )

    // ── cisnienie ────────────────────────────────────────────────────────────
    val pc = S.valOf("cisnienie", "cisnienie")
    out.add(
        TileSpec(
            id = "cisnienie", title = "Ciśnienie", grid = 1, value = rounded(pc), unit = "hPa",
            cls = if (pc.isFinite()) "c-fiolet" else "c-none", frac = norm(pc, 900.0, 1100.0),
            desc = symDesc("cisnienie", if (!pc.isFinite()) "oczekiwanie na odczyt" else if (pc < 1000) "niż — możliwy gorszy ciąg" else if (pc > 1020) "wyż" else "stabilnie"),
            badge = badge("cisnienie")?.first ?: "LIVE", badgeCls = badge("cisnienie")?.second ?: "live",
            sim = S.symAktywna("cisnienie"), stale = stale, artKey = "cisnienie"
        )
    )

    // ── wilgotnosc ───────────────────────────────────────────────────────────
    out.add(humidityTile(
        hu = S.valOf("wilgotnosc", "wilgotnosc"),
        simulated = S.symAktywna("wilgotnosc"),
        simMinutes = S.sym["wilgotnosc"]?.min ?: 0,
        stale = stale,
        forecastRh = m.weather?.current?.humidity ?: Double.NaN,
        forecastAtMs = m.weatherFetchedAtWall,
        netFallback = m.netFallback,
        dhtAlive = S.symAktywna("zewn_2") || (S.hasData("t_zewn_2") && S.t_zewn_2.isFinite())
    ))

    // Dodatkowe kafelki do wyboru w ustawieniach pulpitu.
    val powrot = S.valOf("ogrz_powrot", "t_powrot")
    out.add(
        TileSpec(
            id = "powrot", title = "Powrót C.O.", grid = 1, value = fmt1(powrot), unit = "°C",
            cls = if (powrot.isFinite()) "c-fiolet" else "c-none", frac = norm(powrot, 10.0, 95.0),
            desc = symDesc("ogrz_powrot", if (powrot.isFinite()) "temperatura powracającej wody" else "oczekiwanie na odczyt"),
            badge = badge("ogrz_powrot")?.first ?: "LIVE", badgeCls = badge("ogrz_powrot")?.second ?: "live",
            sim = S.symAktywna("ogrz_powrot"), stale = stale, artKey = "ogrz"
        )
    )
    val trociny = S.valOf("ogrz_trociny", "t_trociny")
    out.add(
        TileSpec(
            id = "trociny", title = "Temperatura trocin", grid = 1, value = fmt1(trociny), unit = "°C",
            cls = if (trociny.isFinite()) "c-ember" else "c-none", frac = norm(trociny, 0.0, 90.0),
            desc = symDesc("ogrz_trociny", if (trociny.isFinite()) "czujnik zasobnika" else "oczekiwanie na odczyt"),
            badge = badge("ogrz_trociny")?.first ?: "LIVE", badgeCls = badge("ogrz_trociny")?.second ?: "live",
            sim = S.symAktywna("ogrz_trociny"), stale = stale, artKey = "trociny" // [0.31.115] kocioł z lejem
        )
    )
    val ogrzAvg = S.valOf("ogrz_sr", "t_ogrz_sr")
    out.add(
        TileSpec(
            id = "ogrz_sr", title = "Średnia pieca", grid = 1, value = fmt1(ogrzAvg), unit = "°C",
            cls = if (ogrzAvg.isFinite()) "c-ember" else "c-none", frac = norm(ogrzAvg, 10.0, 99.0),
            desc = if (ogrzAvg.isFinite()) "uśredniony odczyt temperatury pieca" else "oczekiwanie na odczyt",
            badge = badge("ogrz_sr", "t_ogrz_sr")?.first ?: "LIVE",
            badgeCls = badge("ogrz_sr", "t_ogrz_sr")?.second ?: "live",
            stale = stale, artKey = "ogrz"
        )
    )
    val currentWeather = m.weather?.current
    out.add(
        TileSpec(
            id = "weather", title = "Pogoda teraz", grid = 1,
            value = currentWeather?.let { fmt1(it.temp) } ?: "—",
            unit = if (currentWeather != null) "°C" else "",
            cls = "c-flame2", frac = currentWeather?.let { ((it.temp + 20) / 60).coerceIn(0.0, 1.0) } ?: 0.0,
            desc = currentWeather?.let { Weather.desc(it.code) } ?: if (m.weatherBusy) "pobieranie danych" else "brak danych meteo",
            badge = if (currentWeather != null) "METEO" else if (m.weatherBusy) "ŁADOWANIE" else "BRAK DANYCH",
            badgeCls = if (currentWeather != null) "live" else "stale",
            state = if (currentWeather == null) "dis" else "", stale = currentWeather == null || stale,
            artKey = "zewn"
        )
    )

    // ── pompa ───────────────────────────────────────────────────────────────
    val pumpKnown = S.hasData("pompa")
    val pumpMode = m.pumpModePresentation().mode
    val strategyKnown = pumpMode != null
    val stratBadge = when {
        !pumpKnown -> "BRAK DANYCH"
        !S.pompa -> "POSTÓJ"
        strategyKnown && pumpMode == 1 -> "⏱️ CZASOWY"
        strategyKnown && pumpMode == 2 -> "🌡️ TEMP."
        strategyKnown && pumpMode == 3 -> "⚡ AUTO"
        else -> "PRACA"
    }
    val stratDesc = when {
        !pumpKnown -> "oczekiwanie na stan pompy"
        !strategyKnown -> "odebrano stan pompy; tryb pracy nieznany"
        pumpMode == 1 && S.hasAllData("czasOn", "czasOff") -> "⏱️ Czasowy: ${S.czasOn}m ON / ${S.czasOff}m OFF"
        pumpMode == 2 && S.hasAllData("tempOn", "tempOff") -> "🌡️ Temp: ON ≥ ${S.tempOn}° / OFF ≤ ${S.tempOff}°"
        pumpMode == 3 && S.hasData("tempOn") -> "⚡ Automatyczny: start przy ${S.tempOn}°C"
        else -> "stan odebrany; oczekiwanie na konfigurację"
    }
    out.add(
        TileSpec(
            id = "pompa", title = "Pompa", grid = 2,
            value = if (!pumpKnown) "—" else if (S.pompa) "WŁĄCZONA" else "WYŁĄCZONA",
            cls = if (pumpKnown) "c-flame" else "c-none", state = if (pumpKnown && S.pompa) "ok" else "",
            frac = if (pumpKnown && S.pompa) 1.0 else 0.0,
            desc = stratDesc, badge = stratBadge, badgeCls = if (pumpKnown && !stale) "live" else "stale",
            stale = stale || !pumpKnown, artKey = "pompa"
        )
    )

    // ── serwo ───────────────────────────────────────────────────────────────
    val klapaKnown = S.hasData("klapa") && S.klapa in 0..180
    val syberkaKnown = S.hasData("syberka") && S.syberka in 0..90
    val klapaPreview = m.servoPositionPreview(ServoPositionAxis.KLAPA)
    val syberkaPreview = m.servoPositionPreview(ServoPositionAxis.SYBEREK)
    val servoMode = if (klapaPreview != null || syberkaPreview != null) 2 else m.servoModePresentation().mode
    val servoKnown = servoMode != null
    val servoPositionMeters = buildServoPositionMeters(
        klapaDegrees = S.klapa.takeIf { klapaKnown },
        syberkaDegrees = S.syberka.takeIf { syberkaKnown },
        klapaPreview = klapaPreview,
        syberkaPreview = syberkaPreview,
        klapaMaxDeg = S.klapaMaxDeg(),
        syberekMinDeg = S.syberekMinDeg()
    )
    val klapaPct = servoPositionMeters[0].percentage
    val servoPositionPending = klapaPreview != null || syberkaPreview != null
    out.add(
        TileSpec(
            id = "serwo", title = "Serwo", grid = 2,
            value = servoMode?.let { PiecState.TRYB_NAZWA[it] } ?: "—",
            cls = if (servoKnown) "c-flame" else "c-none",
            state = when (servoMode) { 2 -> "warn"; 3 -> "err"; else -> "" },
            frac = if (klapaPct != null) klapaPct / 100.0 else 0.0,
            positionMeters = servoPositionMeters,
            desc = "klapa ${klapaPreview?.let { "cel ${it.requestedPercent}% (${it.targetDegrees}°)" } ?: if (klapaKnown) "${S.klapa}°" else "—"} • syberek ${syberkaPreview?.let { "cel ${it.requestedPercent}% (${it.targetDegrees}°)" } ?: if (syberkaKnown) "${S.syberka}°" else "—"}",
            // Procenty i kąty pozostają w dwóch wierszach; „CEL” pojawia się tylko po ACK,
            // gdy aplikacja czeka jeszcze na zgodny, świeży odczyt z centrali.
            badge = if (servoPositionPending) "CEL" else "",
            badgeCls = if (servoPositionPending) "active" else if (servoKnown && klapaKnown && syberkaKnown && !stale) "active" else "stale",
            stale = stale || !servoKnown || (!klapaKnown && klapaPreview == null) || (!syberkaKnown && syberkaPreview == null),
            artKey = "serwo"
        )
    )

    // ── mieszadlo ────────────────────────────────────────────────────────────
    val mixerKnown = S.hasData("mieszadlo")
    out.add(
        TileSpec(
            id = "mieszadlo", title = "Mieszadło", grid = 2,
            value = if (!mixerKnown) "—" else if (S.mieszadlo) "WŁĄCZONE" else "WYŁĄCZONE",
            cls = if (mixerKnown) "c-ok" else "c-none",
            state = if (mixerKnown && S.mieszadlo) "ok" else "",
            frac = if (mixerKnown && S.mieszadlo) 1.0 else 0.0,
            desc = when {
                !mixerKnown -> "oczekiwanie na stan mieszadła"
                S.hasAllData("rozpalanie", "rozpalanie_potwierdzone", "rozpalanie_pozostalo_s") && S.rozpalanie -> "wspólny tryb rozpalania"
                S.mieszadloWlaczony && S.hasData("mieszadloWlaczony") && S.hasAllData("mieszadloCzasOn", "mieszadloCzasOff") -> "cykl ${S.mieszadloCzasOn} s / ${S.mieszadloCzasOff} min"
                else -> "stan odebrany"
            },
            badge = if (!mixerKnown) "BRAK DANYCH" else if (S.mieszadlo) "PRACUJE" else "POSTÓJ",
            badgeCls = if (mixerKnown && !stale) "live" else "stale",
            stale = stale || !mixerKnown, artKey = "mieszadlo"
        )
    )

    // ── dym ─────────────────────────────────────────────────────────────────
    val dymV = S.valOf("dym", "dym")
    val dymSimulation = S.symAktywna("dym")
    val dymKnown = dymSimulation || S.hasData("dym")
    val dymDis = S.hasData("dym_wlaczony") && !S.dym_wlaczony && !dymSimulation
    val dymAlarmKnown = S.hasData("dym_alarm")
    val dymAlarm = dymAlarmKnown && S.dym_alarm
    val smokeBadge = when {
        dymAlarm -> "ALARM" to "alarm"
        dymSimulation -> badge("dym")!!
        !dymKnown && !dymDis -> "BRAK DANYCH" to "stale"
        dymDis -> "WYŁ." to "stale"
        !dymAlarmKnown -> "ALARM? BRAK DANYCH" to "stale"
        else -> badge("dym") ?: ("BRAK ALARMU" to "live")
    }
    out.add(
        TileSpec(
            id = "dym", title = "Czujnik dymu", grid = 2,
            value = when { dymSimulation -> rounded(dymV); dymDis -> "OFF"; dymKnown -> rounded(dymV); else -> "—" },
            unit = if (dymSimulation || (dymKnown && !dymDis)) "ADC" else "", cls = "c-none",
            state = if (dymAlarm) "err" else if (dymDis) "dis" else "",
            frac = if (dymKnown) norm(dymV, 0.0, 4095.0) else 0.0,
            desc = when {
                dymAlarm -> if (dymSimulation) "ALARM sterownika · wejście dymu symulowane"
                    else "ALARM: próg ${if (S.hasData("progAlarmDym")) S.progAlarmDym else "—"} ADC przekroczony"
                dymSimulation -> "symulacja sterownika (${S.sym["dym"]?.min ?: 0} min)"
                dymDis -> "czujnik potwierdzony jako wyłączony"
                !dymKnown -> "oczekiwanie na rzeczywisty odczyt"
                S.hasData("dym_swiezy") && S.dym_swiezy && S.hasData("progAlarmDym") -> "próg alarmu ${S.progAlarmDym}"
                else -> "odczyt z centrali"
            },
            badge = smokeBadge.first, badgeCls = smokeBadge.second,
            sim = dymSimulation, stale = stale || (!dymKnown && !dymDis), artKey = "dym"
        )
    )

    // ── skrót bezpieczeństwa ────────────────────────────────────────────────
    val anyAlarm = (S.hasData("dym_alarm") && S.dym_alarm) ||
        (S.hasData("alarm_ogrzewanie") && S.alarm_ogrzewanie) ||
        (S.hasData("alarm_panel") && S.alarm_panel)
    val alarmFlagsKnown = S.hasAllData("dym_alarm", "alarm_ogrzewanie", "alarm_panel")
    out.add(
        TileSpec(
            id = "alarmy", title = "Bezpieczeństwo", grid = 2,
            value = if (anyAlarm) "ALARM" else if (alarmFlagsKnown) "OK" else "—",
            cls = if (anyAlarm) "c-ember" else if (alarmFlagsKnown) "c-ok" else "c-none",
            state = if (anyAlarm) "err" else "",
            desc = when {
                S.hasData("dym_alarm") && S.dym_alarm -> "wykryto dym"
                S.hasData("alarm_ogrzewanie") && S.alarm_ogrzewanie -> "przekroczony próg temperatury pieca"
                S.hasData("alarm_panel") && S.alarm_panel -> "przekroczony próg temperatury panelu"
                alarmFlagsKnown -> "brak aktywnych alarmów"
                else -> "oczekiwanie na flagi alarmów sterownika"
            },
            badge = if (anyAlarm) "UWAGA" else if (alarmFlagsKnown) "BEZPIECZNIE" else "BRAK DANYCH",
            badgeCls = if (anyAlarm) "alarm" else if (alarmFlagsKnown && !stale) "live" else "stale",
            stale = stale || !alarmFlagsKnown, artKey = "dym"
        )
    )

    return out
}
