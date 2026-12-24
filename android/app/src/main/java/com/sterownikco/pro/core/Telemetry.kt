package com.sterownikco.pro.core

import kotlin.math.abs
import kotlin.math.roundToInt

/* ══════════════════════════════════════════════════════════════════════════
   SZEREGI WYKRESÓW + FILTR ANOMALII — przeniesione 1:1 z Piec.html
   (`historyParseRecord`, `TEMP_SERIES`, `filterSeriesGlitches` v5).
   ══════════════════════════════════════════════════════════════════════════ */

/** Surowy rekord ze shardu `/piec/telemetry/1m/v1/RRRR/MM/DD`. */
data class TelemRow(
    val id: String, val seq: Long, val ts: Long, val mono: Long,
    val a: List<Double>, val k: Long, val s: Long, val state: Long, val q: Long,
    /** Bit i oznacza, że kanał i tej próbki pochodził z symulacji. */
    val sim: Long,
    /** Jawny znacznik całego rekordu (`is_sim` / `simulated`). */
    val simulated: Boolean = false,
    /** Czy pole `state` było obecne i poprawne; starsze rekordy bez stanu pozostają nieznane. */
    val stateKnown: Boolean = false,
    /** Opcjonalne diagnostyczne temperatury w °C, tylko z nowego formatu. */
    val t_zewn_2: Double? = null,
    /** [0.31.120] Regulator zdarzeniowy (centrala ≥ 3.58.33): kocioł wg regulatora, po filtrze, przewidywanie (°C). */
    val zd_tkor: Double? = null,
    val zd_tf: Double? = null,
    val zd_pred: Double? = null,
    /** [0.31.120] `"zd_ruch":1` — regulator ruszył serwami od poprzedniej próbki. */
    val zd_ruch: Boolean = false,
    /** [0.31.128] `"zd_u"` — powietrze regulatora PI 0..100 % (centrala ≥ 3.58.37, tylko tryb Ciągły PI); null = brak. */
    val zd_u: Double? = null
)

/** Rekord po mapowaniu kanałów; bitmapa zachowuje odczyty z aktywnych symulacji. */
data class TelemPoint(
    /** Unix timestamp in milliseconds, shared by cloud, local archive, and live points. */
    val ts: Long, val seq: Long,
    val t_zewn: Double?, val t_bojler: Double?, val t_ogrz: Double?, val t_ogrz_sr: Double?,
    val t_powrot: Double?, val t_panel: Double?, val t_pokoj: Double?, val t_trociny: Double?,
    val wilgotnosc: Double?, val cisnienie: Double?, val dym: Double?,
    val klapa: Double?, val syberka: Double?,
    /** Bit i oznacza, że kanał i tej próbki pochodził z symulacji sterownika. */
    val sim: Long = 0L,
    /** Jawny znacznik całego rekordu — takie rekordy demonstracyjne nadal pomijamy. */
    val simulated: Boolean = false,
    /** Świeży snapshot statusu sterownika; nie może zostać odrzucony jako anomalia końcowa. */
    val isLive: Boolean = false,
    /** Stan pompy z bitu 0 `state`; null oznacza brak wiarygodnego pola stanu. */
    val pumpOn: Boolean? = null,
    /** [0.31.112] Stan mieszadła z bitu 3 `state` (centrala ≥ 3.58.24: pracowało w chwili próbki lub od poprzedniej). */
    val mixerOn: Boolean? = null,
    /** Id rekordu RTDB, używane do deduplikacji nakładających się odczytów archiwum. */
    val sourceId: String = "",
    val t_zewn_2: Double? = null,
    /** [0.31.120] Regulator zdarzeniowy (centrala ≥ 3.58.33): „jak soft widzi piec” — kocioł wg regulatora (odczyt + poprawka
     *  artefaktu), po filtrze EMA i przewidywanie za `wyprzedzenieServo` min. null = centrala bez tych pól / regulator WYŁ. */
    val zd_tkor: Double? = null,
    val zd_tf: Double? = null,
    val zd_pred: Double? = null,
    /** [0.31.120] true = regulator ruszył serwami od poprzedniej próbki; false = rekord 3.58.33 bez ruchu; null = brak informacji. */
    val regMoveOn: Boolean? = null,
    /** [0.31.128] Powietrze regulatora PI 0..100 % (centrala ≥ 3.58.37); null = tryb Podstawowy/Trend lub starsza centrala. */
    val zd_u: Double? = null,
    /** Forecast values attached to chart-only hourly rows from Open-Meteo. */
    val meteoTemp: Double? = null,
    val meteoHumidity: Double? = null,
    val meteoWind: Double? = null,
    val meteoGust: Double? = null,
    val meteoCloud: Double? = null,
    val meteoPrecip: Double? = null,
    val meteoPrecipProb: Double? = null,
    val meteoPressure: Double? = null,
    val meteoUv: Double? = null
) {
    fun hasValues(): Boolean = pumpOn != null || mixerOn != null || regMoveOn != null || listOf(
        t_zewn, t_bojler, t_ogrz, t_ogrz_sr, t_powrot, t_panel, t_pokoj, t_trociny,
        wilgotnosc, cisnienie, dym, klapa, syberka, t_zewn_2, zd_tkor, zd_tf, zd_pred, zd_u,
        meteoTemp, meteoHumidity, meteoWind, meteoGust, meteoCloud, meteoPrecip, meteoPrecipProb, meteoPressure, meteoUv
    ).any { it != null && it.isFinite() }

    fun isSimulated(key: String): Boolean {
        if (simulated) return true
        val channel = SIM_CHANNELS[key] ?: return false
        return channel in 0..62 && (sim and (1L shl channel)) != 0L
    }
}

/**
 * Wynik pobrania historii: punkty wykresu oraz diagnostyka ruchu sieciowego.
 *
 * `daysFromCache` — dni wzięte z pamięci bez sieci, `daysDownloaded` — dni
 * pobrane lub dociągnięte przyrostowo, `daysStale` — dni, których nie udało
 * się odświeżyć (pokazane z pamięci), `daysFailed` — dni bez żadnych danych.
 */
data class HistoryFetch(
    val points: List<TelemPoint> = emptyList(),
    val daysRequested: Int = 0,
    val daysFromCache: Int = 0,
    val daysDownloaded: Int = 0,
    val daysStale: Int = 0,
    val daysFailed: Int = 0,
    val firstError: String? = null
)

/**
 * Chronological merge for the chart's archived telemetry and live status feed.
 * Keep equal-time archive/live observations (the renderer can show both), but
 * replace duplicate live polls at the exact same timestamp with the newest one.
 */
fun mergeChartPoints(history: List<TelemPoint>, live: List<TelemPoint>): List<TelemPoint> {
    val latestLiveByTimestamp = LinkedHashMap<Long, TelemPoint>()
    live.forEach { latestLiveByTimestamp[it.ts] = it }

    return (history + latestLiveByTimestamp.values).sortedWith(
        compareBy<TelemPoint> { it.ts }
            .thenBy { if (it.isLive) 1 else 0 }
            .thenBy { it.seq }
    )
}

/** Keep the plotted data inside the selected wall-clock interval, inclusive. */
internal fun filterChartWindow(points: List<TelemPoint>, startMs: Long, endMs: Long): List<TelemPoint> {
    if (endMs < startMs) return emptyList()
    return points.filter { it.ts in startMs..endMs }
}

/**
 * [v0.31.33 ESP-HISTORY] Parser lokalnego archiwum centrali — `GET /api/history`.
 * Układ 14 kolumn (dokładnie jak `historiaLiniaCsv()` w `main_centrala.cpp`):
 *   0 etykieta „RRRR-MM-DD GG:MM”, 1 t_zewn, 2 t_bojler, 3 t_ogrz, 4 t_ogrz_sr,
 *   5 t_powrot, 6 t_panel, 7 t_pokoj, 8 pompa (0/1), 9 cisnienie, 10 wilgotnosc,
 *   11 klapa %, 12 syberka %, 13 czas_unix (dopisany w v3.0.0.2).
 *
 * Dlaczego to jest potrzebne: telefon dotąd rysował wykresy wyłącznie z chmury,
 * więc próbki, których chmura nie dostała (np. 10 z 24.10 10:04–10:13), nie
 * pojawiały się na wykresie nigdy. Centrala ma je u siebie w `/hist_short.csv`
 * i wystawia przez `/api/history` — tutaj je czytamy.
 *
 * Odporność: ostatnia kolumna bywa `,0` (stare pliki), dlatego czas bierzemy
 * z ostatniej kolumny, która wygląda na unix, a gdy takiej nie ma — z etykiety.
 * Wynik jest zawsze w milisekundach, tak samo jak `TelemPoint.ts` z chmury i statusu.
 */
fun parseEspHistoryCsv(csv: String): List<TelemPoint> {
    if (csv.isBlank()) return emptyList()
    val out = ArrayList<TelemPoint>()
    var seq = 0L
    csv.lineSequence().forEach { raw ->
        val line = raw.trim().trimEnd('\r')
        if (line.isEmpty() || line.startsWith("etykieta")) return@forEach
        val c = line.split(',')
        if (c.size < 14) return@forEach
        val tsMs = espHistoryTimestampMillis(c) ?: return@forEach
        fun num(i: Int): Double? = c.getOrNull(i)?.trim()?.toDoubleOrNull()?.takeIf { it.isFinite() }
        val pump = c.getOrNull(8)?.trim()?.toIntOrNull()?.let { it != 0 }
        out.add(
            TelemPoint(
                ts = tsMs, seq = ++seq,
                t_zewn = num(1), t_bojler = num(2), t_ogrz = num(3), t_ogrz_sr = num(4),
                t_powrot = num(5), t_panel = num(6), t_pokoj = num(7), t_trociny = null,
                wilgotnosc = num(10), cisnienie = num(9), dym = null,
                klapa = num(11), syberka = num(12),
                sim = 0L, simulated = false, isLive = false, pumpOn = pump
            )
        )
        Unit
    }
    // Kolejność rosnąca po czasie + jeden wiersz na znacznik (ostatni wygrywa).
    val byTs = LinkedHashMap<Long, TelemPoint>()
    out.sortedBy { it.ts }.forEach { byTs[it.ts] = it }
    return byTs.values.toList()
}

private const val ESP_HISTORY_MIN_TS_SECONDS = 1_600_000_000L
private const val ESP_HISTORY_MAX_TS_SECONDS = 2_200_000_000L

/** Czas próbki w ms: unix sekundowy z CSV, a gdy go brak — etykieta lokalna `RRRR-MM-DD GG:MM`. */
private fun espHistoryTimestampMillis(cols: List<String>): Long? {
    for (i in cols.indices.reversed()) {
        val valueSeconds = cols[i].trim().toLongOrNull() ?: continue
        if (valueSeconds in ESP_HISTORY_MIN_TS_SECONDS..ESP_HISTORY_MAX_TS_SECONDS) {
            return valueSeconds * 1000L
        }
    }
    val label = cols.firstOrNull()?.trim() ?: return null
    return try {
        val fmt = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm", java.util.Locale.US)
        fmt.isLenient = false
        fmt.parse(label)?.time
    } catch (e: Exception) {
        null
    }
}

private val SIM_CHANNELS = mapOf(
    "t_zewn" to 0, "t_bojler" to 1, "t_ogrz" to 2, "t_ogrz_sr" to 3,
    "t_powrot" to 4, "t_panel" to 5, "t_pokoj" to 6, "t_trociny" to 7,
    "wilgotnosc" to 8, "cisnienie" to 9, "dym" to 10, "klapa" to 11, "syberka" to 12
)

private val SIM_BOUNDS_BY_CHANNEL = mapOf(
    0 to (-30.0 to 50.0), 1 to (0.0 to 160.0), 2 to (0.0 to 160.0), 3 to (0.0 to 160.0),
    4 to (-30.0 to 120.0), 5 to (-30.0 to 160.0), 6 to (-50.0 to 50.0), 7 to (-30.0 to 120.0),
    8 to (0.0 to 100.0), 9 to (970.0 to 1040.0), 10 to (0.0 to 4095.0)
)

/**
 * Mapowanie wykonywane po ewentualnej korekcie `TelemRow` w RTDB readerze.
 * `TelemPoint` celowo nie przenosi session/mono, dlatego rozpoznawanie sesji
 * musi zakończyć się przed tym etapem.
 */
fun TelemRow.toPoint(): TelemPoint {
    fun isSimulatedChannel(channel: Int): Boolean =
        channel in 0..62 && (sim and (1L shl channel)) != 0L

    fun getVal(idx: Int, channel: Int, scale: Double, minB: Double?, maxB: Double?): Double? {
        if (simulated || idx !in a.indices) return null
        val qVal = ((q shr (channel * 2)) and 3).toInt()
        val raw = a[idx]
        if (!raw.isFinite() || qVal >= 2) return null
        if (raw <= -1200 || raw >= 15000) return null // -1270 = odłączony DS18B20
        val v = raw * scale
        val simBounds = if (isSimulatedChannel(channel)) SIM_BOUNDS_BY_CHANNEL[channel] else null
        val lo = simBounds?.first ?: minB
        val hi = simBounds?.second ?: maxB
        if (lo != null && v < lo) return null
        if (hi != null && v > hi) return null
        return (v * 10).roundToInt() / 10.0
    }

    fun getServoVal(deg: Long, maxDeg: Double, channel: Int): Double? {
        if (simulated || deg < 0L || deg.toDouble() > maxDeg) return null
        return deg.toDouble() / maxDeg * 100.0
    }

    return TelemPoint(
        ts = ts * 1000, seq = seq,
        t_zewn = getVal(0, 0, .1, -25.0, 45.0),
        t_bojler = getVal(1, 1, .1, 0.0, 95.0),
        t_ogrz = getVal(2, 2, .1, 0.0, 99.0),
        t_ogrz_sr = getVal(3, 3, .1, 0.0, 99.0),
        t_powrot = getVal(4, 4, .1, 0.0, 95.0),
        t_panel = getVal(5, 5, .1, -10.0, 140.0),
        t_pokoj = getVal(6, 6, .1, 8.0, 45.0),
        t_trociny = getVal(7, 7, .1, 0.0, 90.0),
        wilgotnosc = getVal(8, 8, .1, 10.0, 100.0),
        cisnienie = getVal(9, 9, .1, 900.0, 1100.0),
        dym = getVal(10, 10, 1.0, 0.0, 4095.0),
        klapa = getServoVal(k, 180.0, 11),
        syberka = getServoVal(s, 90.0, 12),
        sim = sim, simulated = simulated,
        pumpOn = if (stateKnown) (state and PUMP_ON_STATE_BIT) != 0L else null,
        mixerOn = if (stateKnown) (state and MIXER_ON_STATE_BIT) != 0L else null,
        sourceId = id,
        // Diagnostyka ma osobne opcjonalne pola, nie przepisuje kanałów V1.
        t_zewn_2 = t_zewn_2?.takeIf { !simulated && it.isFinite() && it in -40.0..80.0 },
        // [0.31.120] Pola regulatora (3.58.33) — również poza kanałami V1; zakres jak kocioł z zapasem na przewidywanie.
        zd_tkor = zd_tkor?.takeIf { !simulated && it.isFinite() && it in REG_TEMP_RANGE },
        zd_tf = zd_tf?.takeIf { !simulated && it.isFinite() && it in REG_TEMP_RANGE },
        zd_pred = zd_pred?.takeIf { !simulated && it.isFinite() && it in REG_TEMP_RANGE },
        // Rekord 3.58.33 z wartościami regulatora mówi też „bez ruchu”; rekord bez pól zd_* nic nie mówi (null).
        regMoveOn = when {
            simulated -> null
            zd_ruch -> true
            zd_tkor != null || zd_tf != null || zd_pred != null -> false
            else -> null
        },
        // [0.31.128] powietrze PI (3.58.37) — 0..100 %, tylko w trybie Ciągły PI
        zd_u = zd_u?.takeIf { !simulated && it.isFinite() && it in 0.0..100.0 }
    )
}

/** [0.31.120] Dopuszczalny zakres temperatur regulatora zdarzeniowego (`zd_tkor`/`zd_tf`/`zd_pred`) w rekordzie i statusie. */
val REG_TEMP_RANGE = -20.0..150.0

/** [0.31.120] Wartość serii `reg_ruch` w minucie z ruchem serw (ChartEngine rysuje pionową kreskę przez cały wykres, nie słupek). */
const val REG_MOVE_LEVEL = 100.0

/** Bit 0 pola `state` oznacza, że pompa C.O. pracuje. */
const val PUMP_ON_STATE_BIT = 1L

/** [0.31.112] Bit 3 pola `state`: mieszadło pracowało (centrala ≥ 3.58.24; starsze firmware ma tu zawsze 0). */
const val MIXER_ON_STATE_BIT = 8L

/** Wysokość pionowej kreski mieszadła na wykresie (0.31.114) — niżej niż linia PRACA pompy (100), żeby się nie nakładały. */
const val MIXER_ON_LEVEL = 85.0

/** Parsuje liczbowy bitmask `state`; null pozostaje stanem nieznanym, a nie OFF. */
fun parseTelemetryState(rawState: Any?): Long? {
    val number = rawState as? Number ?: return null
    if (number is Long) return number.takeIf { it >= 0L }
    return number.toDouble().takeIf {
        it.isFinite() && it >= 0.0 && it < Long.MAX_VALUE.toDouble() && it % 1.0 == 0.0
    }?.toLong()
}

/** Opis serii wykresu — pola identyczne jak TEMP_SERIES / SERVO_SERIES. */
data class SeriesDef(
    val id: String, val label: String, val ch: String, val idx: Int, val qCh: Int,
    val unit: String, val group: String, val accent: String, val rgb: String,
    var on: Boolean, val servo: Boolean = false,
    /** [0.31.120] Styl linii: "" = ciągła, "dash" = kreskowana, "dot" = kropkowana (serie regulatora). */
    val dash: String = ""
)

object ChartSeries {
    /**
     * [0.31.123] Zakres roboczy serw (centrala 3.58.29): klapa 0..katMaxKlapy°, syberek katMinSyberka..90°.
     * `TelemPoint.klapa/syberka` trzymają % PEŁNEGO zakresu serwa (0..180° / 0..90°) — tak są zapisane w pamięci
     * telefonu i w archiwum — a na wykresie pokazujemy % zakresu ROBOCZEGO, jak Dashboard i arkusz Serwo.
     * Ustawia AppModel przy każdym statusie. 01.12: klapa 36/36° (100 % w Serwo) rysowała się jako 20 %.
     */
    @Volatile var klapaMaxDeg: Int = 180
    @Volatile var syberekMinDeg: Int = 0

    fun klapaWorkPct(fullPct: Double?): Double? {
        if (fullPct == null || !fullPct.isFinite()) return null
        val maxDeg = klapaMaxDeg.coerceIn(10, 180)
        return (fullPct * 1.8 / maxDeg * 100.0).coerceIn(0.0, 100.0)
    }

    fun syberekWorkPct(fullPct: Double?): Double? {
        if (fullPct == null || !fullPct.isFinite()) return null
        val minDeg = syberekMinDeg.coerceIn(0, 80)
        return ((fullPct * 0.9 - minDeg) / (90.0 - minDeg) * 100.0).coerceIn(0.0, 100.0)
    }

    val TEMP = listOf(
        SeriesDef("ogrz", "Ogrz.", "t_ogrz", 2, 2, "°C", "temp", "#ff5f78", "255,95,120", true),
        SeriesDef("ogrzsr", "Ogrz. śr.", "t_ogrz_sr", 3, 3, "°C", "temp", "#ffd166", "255,209,102", true),
        SeriesDef("bojler", "Bojler", "t_bojler", 1, 1, "°C", "temp", "#ffb04a", "255,176,74", true),
        SeriesDef("zewn", "Zew 1", "t_zewn", 0, 0, "°C", "temp", "#55d7ff", "85,215,255", true),
        SeriesDef("zewn_2", "Zew 2", "t_zewn_2", -1, -1, "°C", "temp", "#69e6ad", "105,230,173", false),
        // [0.31.120] Regulator zdarzeniowy (centrala ≥ 3.58.33): „jak soft widzi piec” vs czujnik Ogrz.
        SeriesDef("reg_tkor", "Kocioł wg reg.", "zd_tkor", -1, -1, "°C", "temp", "#ffffff", "255,255,255", true, dash = "dash"),
        SeriesDef("reg_pred", "Oczekiwana", "zd_pred", -1, -1, "°C", "temp", "#e879f9", "232,121,249", true, dash = "dot"),
        SeriesDef("reg_tf", "Kocioł filtr.", "zd_tf", -1, -1, "°C", "temp", "#94a3b8", "148,163,184", false, dash = "dot"),
        // Znaczniki ruchów regulatora: grupa "pump" (pionowe kreski przez cały wykres), ale w katalogu temperatur,
        // żeby były widoczne razem z liniami regulatora bez włączania grupy POMPA.
        SeriesDef("reg_ruch", "Ruchy reg.", "reg_ruch", -1, -1, "STAN", "pump", "#60a5fa", "96,165,250", true),
        SeriesDef("powrot", "Powrót", "t_powrot", 4, 4, "°C", "temp", "#a879ff", "168,121,255", false),
        SeriesDef("panel", "Panel", "t_panel", 5, 5, "°C", "temp", "#ffd32a", "255,211,42", false),
        SeriesDef("pokoj", "Pokój", "t_pokoj", 6, 6, "°C", "temp", "#c084fc", "192,132,252", false),
        SeriesDef("trociny", "Trociny", "t_trociny", 7, 7, "°C", "temp", "#fb7185", "251,113,133", false),
        SeriesDef("wilgotnosc", "Wilgotność", "wilgotnosc", 8, 8, "%", "rh", "#00d4f5", "0,212,245", false),
        SeriesDef("cisnienie", "Ciśnienie", "cisnienie", 9, 9, "hPa", "pressure", "#45d98b", "69,217,139", false),
        SeriesDef("dym", "Dym ADC", "dym", 10, 10, "ADC", "smoke", "#f06292", "240,98,146", false)
    )
    val SERVO = listOf(
        SeriesDef("servo_flap", "Klapa", "klapa", -1, -1, "%", "position", "#ff6fc7", "255,111,199", true, servo = true),
        SeriesDef("servo_damper", "Syberek", "syberka", -1, -1, "%", "position", "#45d98b", "69,217,139", true, servo = true),
        // [0.31.128] Powietrze regulatora PI (centrala ≥ 3.58.37): ile powietrza „chce” regulator, zanim serwa ruszą (próg 10°).
        // Ta sama oś % co serwa; w trybie Podstawowy/Trend linia pusta.
        SeriesDef("reg_u", "Powietrze PI", "zd_u", -1, -1, "%", "position", "#38bdf8", "56,189,248", true, dash = "dash")
    )
    val PUMP = listOf(
        SeriesDef("pompa", "Pompa CO", "pompa", -1, -1, "STAN", "pump", "#4ade80", "74,222,128", true),
        // [0.31.112] mieszadło obok pompy; [0.31.114] rysowane jako pionowe kreski (ChartEngine), wysokość MIXER_ON_LEVEL
        SeriesDef("mieszadlo", "Mieszadło", "mieszadlo", -1, -1, "STAN", "pump", "#fbbf24", "251,191,36", true)
    )
    val WEATHER = listOf(
        SeriesDef("meteo_temp", "Meteo temp.", "meteo_temp", -1, -1, "°C", "temp", "#c084fc", "192,132,252", true),
        SeriesDef("meteo_wind", "Wiatr", "meteo_wind", -1, -1, "km/h", "wind", "#38bdf8", "56,189,248", true),
        SeriesDef("meteo_gust", "Porywy", "meteo_gust", -1, -1, "km/h", "wind", "#60a5fa", "96,165,250", false),
        SeriesDef("meteo_cloud", "Zachmurzenie", "meteo_cloud", -1, -1, "%", "rh", "#94a3b8", "148,163,184", false),
        SeriesDef("meteo_humidity", "Wilgotność meteo", "meteo_humidity", -1, -1, "%", "rh", "#22d3ee", "34,211,238", false),
        SeriesDef("meteo_rain_prob", "Szansa opadu", "meteo_rain_prob", -1, -1, "%", "rh", "#60a5fa", "96,165,250", false),
        SeriesDef("meteo_rain", "Opad", "meteo_rain", -1, -1, "mm", "rain", "#3b82f6", "59,130,246", false),
        SeriesDef("meteo_pressure", "Ciśnienie meteo", "meteo_pressure", -1, -1, "hPa", "pressure", "#4ade80", "74,222,128", false),
        SeriesDef("meteo_uv", "Indeks UV", "meteo_uv", -1, -1, "UV", "uv", "#fbbf24", "251,191,36", false)
    )
    val ALL: Map<String, SeriesDef> = (TEMP + SERVO + PUMP + WEATHER).associateBy { it.ch }

    val BOUNDS = mapOf(
        "t_ogrz" to (0.0 to 99.0), "t_ogrz_sr" to (0.0 to 99.0), "t_bojler" to (0.0 to 95.0),
        "t_powrot" to (0.0 to 95.0), "t_panel" to (-10.0 to 140.0), "t_trociny" to (0.0 to 90.0),
        "t_pokoj" to (8.0 to 45.0), "t_zewn" to (-25.0 to 45.0), "t_zewn_2" to (-40.0 to 80.0), "wilgotnosc" to (10.0 to 100.0),
        "cisnienie" to (900.0 to 1100.0), "dym" to (0.0 to 4095.0), "klapa" to (0.0 to 100.0),
        "syberka" to (0.0 to 100.0), "pompa" to (0.0 to 100.0), "mieszadlo" to (0.0 to 100.0),
        "zd_tkor" to (REG_TEMP_RANGE.start to REG_TEMP_RANGE.endInclusive), "zd_tf" to (REG_TEMP_RANGE.start to REG_TEMP_RANGE.endInclusive),
        "zd_pred" to (REG_TEMP_RANGE.start to REG_TEMP_RANGE.endInclusive), "reg_ruch" to (0.0 to 100.0),
        "zd_u" to (0.0 to 100.0), "meteo_temp" to (-60.0 to 60.0),
        "meteo_humidity" to (0.0 to 100.0), "meteo_wind" to (0.0 to 250.0),
        "meteo_gust" to (0.0 to 300.0), "meteo_cloud" to (0.0 to 100.0),
        "meteo_rain" to (0.0 to 500.0), "meteo_rain_prob" to (0.0 to 100.0),
        "meteo_pressure" to (800.0 to 1200.0), "meteo_uv" to (0.0 to 25.0)
    )

    fun value(p: TelemPoint, key: String): Double? = when (key) {
        "t_zewn" -> p.t_zewn; "t_zewn_2" -> p.t_zewn_2; "t_bojler" -> p.t_bojler; "t_ogrz" -> p.t_ogrz; "t_ogrz_sr" -> p.t_ogrz_sr
        "t_powrot" -> p.t_powrot; "t_panel" -> p.t_panel; "t_pokoj" -> p.t_pokoj; "t_trociny" -> p.t_trociny
        "wilgotnosc" -> p.wilgotnosc; "cisnienie" -> p.cisnienie; "dym" -> p.dym
        "klapa" -> klapaWorkPct(p.klapa); "syberka" -> syberekWorkPct(p.syberka)
        "pompa" -> p.pumpOn?.let { if (it) 100.0 else 0.0 }
        "mieszadlo" -> p.mixerOn?.let { if (it) MIXER_ON_LEVEL else 0.0 }
        "zd_tkor" -> p.zd_tkor; "zd_tf" -> p.zd_tf; "zd_pred" -> p.zd_pred
        "zd_u" -> p.zd_u   // [0.31.128]
        "meteo_temp" -> p.meteoTemp
        "meteo_humidity" -> p.meteoHumidity
        "meteo_wind" -> p.meteoWind
        "meteo_gust" -> p.meteoGust
        "meteo_cloud" -> p.meteoCloud
        "meteo_rain" -> p.meteoPrecip
        "meteo_rain_prob" -> p.meteoPrecipProb
        "meteo_pressure" -> p.meteoPressure
        "meteo_uv" -> p.meteoUv
        "reg_ruch" -> p.regMoveOn?.let { if (it) REG_MOVE_LEVEL else 0.0 }
        else -> null
    }

    /** Zakresy, które firmware dopuszcza tylko dla aktywnych symulacji. */
    val SIM_BOUNDS = mapOf(
        "t_ogrz" to (0.0 to 160.0), "t_ogrz_sr" to (0.0 to 160.0), "t_bojler" to (0.0 to 160.0),
        "t_powrot" to (-30.0 to 120.0), "t_panel" to (-30.0 to 160.0), "t_trociny" to (-30.0 to 120.0),
        "t_pokoj" to (-50.0 to 50.0), "t_zewn" to (-30.0 to 50.0), "wilgotnosc" to (0.0 to 100.0),
        "cisnienie" to (970.0 to 1040.0), "dym" to (0.0 to 4095.0)
    )

    /** `filterSeriesGlitches(rows, key, group)` — granice fizyczne + Hampel. */
    fun filterGlitches(rows: List<TelemPoint>, key: String, group: String, enabled: Boolean = true): List<Double?> {
        val rawAll = rows.map { value(it, key) }
        // [0.31.128] zd_u to wartość policzona przez regulator (nie czujnik) — skoki 0→100 % są prawdziwe, bez Hampela.
        if (group == "pump" || key == "zd_u" || !enabled || rows.size < 3) return rawAll
        val b = BOUNDS[key]
        val jump = when (group) {
            "temp" -> 12.0; "rh" -> 20.0; "pressure" -> 4.0; "position" -> 15.0; else -> 400.0
        }
        val simulated = rows.map { it.isSimulated(key) }
        val cleaned = rawAll.mapIndexed { i, v ->
            if (v == null || !v.isFinite()) null
            else if (simulated[i]) v.takeIf { SIM_BOUNDS[key]?.let { (lo, hi) -> v >= lo && v <= hi } ?: true }
            else v.takeIf { b == null || (v >= b.first && v <= b.second) }
        }
        val n = rows.size
        val out = arrayOfNulls<Double>(n)
        for (i in 0 until n) {
            val v = cleaned[i] ?: continue
            // Zachowaj przebieg symulacji dokładnie; nie filtruj skoku wejścia/wyjścia
            // Hampel-em i nie porównuj go z sąsiednią serią fizyczną.
            if (simulated[i]) { out[i] = v; continue }
            // Ostatnia próbka pochodzi bezpośrednio ze świeżego pollingu RTDB.
            // Filtr nie może ukryć prawdziwej nagłej zmiany względem historii.
            if (i == n - 1 && rows[i].isLive) { out[i] = v; continue }
            val past = ArrayList<Double>(4)
            var k = i - 1
            while (k >= 0 && past.size < 4) {
                if (simulated[k]) break
                val c = cleaned[k]
                if (c != null) {
                    if (rows[i].ts - rows[k].ts > 3_600_000L) break
                    past.add(c)
                }
                k--
            }
            val future = ArrayList<Double>(4)
            k = i + 1
            while (k < n && future.size < 4) {
                if (simulated[k]) break
                val c = cleaned[k]
                if (c != null) {
                    if (rows[k].ts - rows[i].ts > 3_600_000L) break
                    future.add(c)
                }
                k++
            }
            if (past.isEmpty() && future.isEmpty()) { out[i] = v; continue }
            if (past.isEmpty() && future.isNotEmpty() && abs(v - future[0]) <= jump) { out[i] = v; continue }
            if (future.isEmpty() && past.isNotEmpty() && abs(v - past[0]) <= jump) { out[i] = v; continue }
            var matchesPast = false
            if (past.isNotEmpty()) {
                val pMed = past.sorted()[past.size / 2]
                if (abs(v - pMed) <= jump) matchesPast = true
            }
            var matchesFuture = false
            if (future.isNotEmpty()) {
                val fMed = future.sorted()[future.size / 2]
                if (abs(v - fMed) <= jump && (future.size >= 2 || past.isEmpty())) matchesFuture = true
            }
            out[i] = if (matchesPast || matchesFuture) v else null
        }
        return out.toList()
    }
}
