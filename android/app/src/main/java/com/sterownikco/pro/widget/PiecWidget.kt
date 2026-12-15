package com.sterownikco.pro.widget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.util.TypedValue
import android.view.View
import android.widget.RemoteViews
import com.sterownikco.pro.MainActivity
import com.sterownikco.pro.R
import com.sterownikco.pro.core.Prefs
import org.json.JSONObject

/* ══════════════════════════════════════════════════════════════════════════
   Widżety pulpitu (APK-only): kompaktowy, szeroki pasek i pełny panel 2×2.
   Wszystkie warianty korzystają z jednego snapshotu rzeczywistych danych.

   • Brak WorkManager/AlarmManager i updatePeriodMillis: launcher nie odpytuje
     widgetu cyklicznie. Odświeżenie następuje po nadejściu danych z aplikacji
     na pierwszym planie lub minutowego monitoringu w tle.
   • Identyczne sygnatury danych są pomijane przez 60 s; zmieniony odczyt lub
     stan alarmu odświeża widget od razu. Bez napływu danych nie ma pushu.
   • Wybór czujników jest zapisany niezależnie dla każdego appWidgetId.
   • Tapnięcie widgetu otwiera aplikację.
   ══════════════════════════════════════════════════════════════════════════ */

class PiecWidget : AppWidgetProvider() {

    override fun onUpdate(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
        renderAll(ctx)
    }

    override fun onDeleted(ctx: Context, appWidgetIds: IntArray) {
        removeConfigurations(ctx, appWidgetIds)
    }

    companion object {
        const val K_SNAP = "piec_widget_snap"
        const val K_PUSH_TS = "piec_widget_push_ts"
        const val K_PUSH_SIG = "piec_widget_push_sig"
        const val PUSH_MIN_MS = 60_000L
        /** [0.31.129] Ostatnie pozycje serw + kierunek ruchu (WidgetServoTile.encode). */
        const val K_SERVO_MOTION = "piec_widget_servo_motion"
        private const val K_WIDGET_CONFIG_PREFIX = "piec_widget_sensors_"
        private const val STARTUP_SNAPSHOT_MAX_AGE_MS = 2 * 60_000L

        /** Świeża migawka widżetu do natychmiastowego odtworzenia hero po zimnym starcie. */
        fun startupSnapshot(ctx: Context, nowMs: Long = System.currentTimeMillis()): JSONObject? = try {
            val app = ctx.applicationContext
            val prefs = Prefs(app)
            val savedAt = prefs.getLong(K_PUSH_TS, 0L)
            if (savedAt <= 0L || nowMs < savedAt || nowMs - savedAt > STARTUP_SNAPSHOT_MAX_AGE_MS) null
            else readSnapshot(app)
        } catch (e: Exception) { null }

        /** Wepchnięcie migawki z usługi / aplikacji (z throttlingiem). */
        fun push(ctx: Context, d: JSONObject) {
            val app = ctx.applicationContext
            val p = try { Prefs(app) } catch (e: Exception) { return }
            val simulationFields = listOf(
                "dym", "ogrz", "bojler", "panel", "pokoj", "zewn", "ogrz_powrot", "ogrz_trociny", "cisnienie", "wilgotnosc"
            ).flatMap { pole -> listOf("symulacja_$pole", "symulacja_${pole}_min") }
            val sig = (listOf(
                "t_ogrz", "t_bojler", "t_panel", "t_zewn", "t_zewn_2", "dym_alarm", "alarm_ogrzewanie", "alarm_panel", "online",
                "sim", "is_sim", "simulated",
                "wybor", "klapa", "syberka", "katMaxKlapy", "katMinSyberka"   // [0.31.129 / 0.31.138] kafelek serw; zakres roboczy
            ) + simulationFields).joinToString("|") { k ->
                val value: Any? = d.opt(k)
                if (value == null || d.isNull(k)) "" else value.toString()
            }
            val now = System.currentTimeMillis()
            val same = sig == (p.get(K_PUSH_SIG) ?: "")
            if (same && now - p.getLong(K_PUSH_TS, 0L) < PUSH_MIN_MS) return
            // [0.31.129] kierunek ruchu serw: porównanie z poprzednią migawką (status nie niesie celu ruchu)
            try {
                val k = WidgetServoTile.klapaDeg(d.opt("klapa")); val sy = WidgetServoTile.syberekDeg(d.opt("syberka"))
                if (k != null || sy != null) {
                    val m = WidgetServoTile.update(WidgetServoTile.decode(p.get(K_SERVO_MOTION)), k, sy, now)
                    p.set(K_SERVO_MOTION, WidgetServoTile.encode(m))
                }
            } catch (e: Exception) { /* kafelek bez strzałek */ }
            p.set(K_SNAP, d.toString())
            p.set(K_PUSH_SIG, sig)
            p.setLong(K_PUSH_TS, now)
            renderAll(app)
        }

        fun clear(ctx: Context) {
            try {
                val p = Prefs(ctx.applicationContext)
                p.remove(K_SNAP); p.remove(K_PUSH_SIG); p.setLong(K_PUSH_TS, 0L); p.remove(K_SERVO_MOTION)
            } catch (e: Exception) { /* ignore */ }
            renderAll(ctx.applicationContext)
        }

        /** Dane do ekranu konfiguracji właściwego dla istniejącej instancji. */
        internal fun setupForWidget(ctx: Context, appWidgetId: Int): WidgetSetup? {
            val spec = specForWidget(ctx, appWidgetId) ?: return null
            return WidgetSetup(
                title = spec.title,
                maxSensors = spec.slots.valueViews.size,
                sensors = SENSOR_OPTIONS.map { sensor ->
                    WidgetSensorChoice(sensor.key, sensor.label, sensor.description)
                }
            )
        }

        /** Wczytuje wybór tej instancji albo sensowne ustawienie domyślne wariantu. */
        fun selectedSensors(ctx: Context, appWidgetId: Int): List<String> {
            val spec = specForWidget(ctx, appWidgetId) ?: return emptyList()
            return selectedSensors(ctx.applicationContext, appWidgetId, spec)
        }

        /** Zapisuje wybór dla tej instancji; pusty wybór jest celowo odrzucany. */
        fun saveSelectedSensors(ctx: Context, appWidgetId: Int, keys: List<String>) {
            val spec = specForWidget(ctx, appWidgetId) ?: return
            val allowed = SENSOR_OPTIONS.map { it.key }.toSet()
            val normalized = keys.asSequence().filter { it in allowed }.distinct()
                .take(spec.slots.valueViews.size).toList()
            if (normalized.isEmpty()) return
            try {
                Prefs(ctx.applicationContext).set(configKey(appWidgetId), normalized.joinToString(","))
            } catch (e: Exception) { /* ignore */ }
        }

        /** Android nie wysyła APPWIDGET_UPDATE po konfiguracji — zlecamy render tutaj. */
        fun renderWidget(ctx: Context, appWidgetId: Int) {
            try {
                val app = ctx.applicationContext
                val mgr = AppWidgetManager.getInstance(app)
                val spec = specForWidget(app, appWidgetId) ?: return
                val snap = readSnapshot(app)
                mgr.updateAppWidget(appWidgetId, views(app, snap, spec, appWidgetId))
            } catch (e: Exception) { /* widget nie może wywalić wołającego */ }
        }

        fun removeConfigurations(ctx: Context, appWidgetIds: IntArray) {
            try {
                val prefs = Prefs(ctx.applicationContext)
                appWidgetIds.forEach { prefs.remove(configKey(it)) }
            } catch (e: Exception) { /* ignore */ }
        }

        fun renderAll(ctx: Context) {
            try {
                val app = ctx.applicationContext
                val mgr = AppWidgetManager.getInstance(app)
                val snap = readSnapshot(app)
                WIDGETS.forEach { spec ->
                    val ids = mgr.getAppWidgetIds(ComponentName(app, spec.provider))
                    ids.forEach { id -> mgr.updateAppWidget(id, views(app, snap, spec, id)) }
                }
            } catch (e: Exception) { /* widget nie może wywalić wołającego */ }
        }

        private fun readSnapshot(ctx: Context): JSONObject? = try {
            Prefs(ctx).get(K_SNAP)?.let { JSONObject(it) }
        } catch (e: Exception) { null }

        private fun configKey(appWidgetId: Int) = "$K_WIDGET_CONFIG_PREFIX$appWidgetId"

        private fun specForWidget(ctx: Context, appWidgetId: Int): WidgetSpec? = try {
            val providerName = AppWidgetManager.getInstance(ctx.applicationContext)
                .getAppWidgetInfo(appWidgetId)?.provider?.className
            WIDGETS.firstOrNull { it.provider.name == providerName }
        } catch (e: Exception) { null }

        private fun selectedSensors(ctx: Context, appWidgetId: Int, spec: WidgetSpec): List<String> {
            val valid = SENSOR_OPTIONS.map { it.key }.toSet()
            val saved = try {
                Prefs(ctx.applicationContext).get(configKey(appWidgetId))
                    ?.split(",")?.filter { it in valid }?.distinct()
                    ?.take(spec.slots.valueViews.size).orEmpty()
            } catch (e: Exception) { emptyList() }
            return (saved.ifEmpty { spec.defaultSensorKeys })
                .filter { it in valid }.distinct().take(spec.slots.valueViews.size)
                .ifEmpty { spec.defaultSensorKeys.take(spec.slots.valueViews.size) }
        }

        private val SENSOR_OPTIONS = listOf(
            WidgetSensor("t_ogrz", "PIEC C.O.", "Temperatura obiegu grzewczego", "PIEC", 2),
            WidgetSensor("t_bojler", "BOJLER C.W.U.", "Temperatura zasobnika ciepłej wody", "BOJLER", 1),
            WidgetSensor("t_panel", "PANEL SŁONECZNY", "Temperatura kolektora słonecznego", "PANEL", 5, accent = true),
            WidgetSensor("t_zewn", "ZEWNĘTRZNA", "Temperatura zewnętrzna", "ZEWN.", 0)
        )

        private val WIDGETS = listOf(
            WidgetSpec(
                provider = PiecWidget::class.java,
                layout = R.layout.widget_piec,
                slots = WidgetSlotIds(
                    cellViews = listOf(R.id.w_cell_1, R.id.w_cell_2, R.id.w_cell_3, R.id.w_cell_4),
                    labelViews = listOf(R.id.w_l_1, R.id.w_l_2, R.id.w_l_3, R.id.w_l_4),
                    valueViews = listOf(R.id.w_v_1, R.id.w_v_2, R.id.w_v_3, R.id.w_v_4),
                    rowViews = listOf(R.id.w_row_top, R.id.w_row_bottom),
                    feelsViews = listOf(R.id.w_f_1, R.id.w_f_2, R.id.w_f_3, R.id.w_f_4)
                ),
                defaultSensorKeys = listOf("t_ogrz", "t_bojler", "t_panel", "t_zewn"),
                useShortLabels = false,
                title = "Pełny · układ 2 × 2",
                valueSp = 17f, servoSp = 13f
            ),
            WidgetSpec(
                provider = PiecWidgetCompact::class.java,
                layout = R.layout.widget_piec_compact,
                slots = WidgetSlotIds(
                    cellViews = listOf(R.id.w_cell_1, R.id.w_cell_2),
                    labelViews = listOf(R.id.w_l_1, R.id.w_l_2),
                    valueViews = listOf(R.id.w_v_1, R.id.w_v_2),
                    feelsViews = listOf(R.id.w_f_1, R.id.w_f_2)
                ),
                defaultSensorKeys = listOf("t_bojler", "t_panel"),
                useShortLabels = true,
                title = "Kompaktowy · do 2 odczytów",
                valueSp = 14f, servoSp = 10f
            ),
            WidgetSpec(
                provider = PiecWidgetStrip::class.java,
                layout = R.layout.widget_piec_strip,
                slots = WidgetSlotIds(
                    cellViews = listOf(R.id.w_cell_1, R.id.w_cell_2, R.id.w_cell_3, R.id.w_cell_4),
                    labelViews = listOf(R.id.w_l_1, R.id.w_l_2, R.id.w_l_3, R.id.w_l_4),
                    valueViews = listOf(R.id.w_v_1, R.id.w_v_2, R.id.w_v_3, R.id.w_v_4),
                    feelsViews = listOf(R.id.w_f_1, R.id.w_f_2, R.id.w_f_3, R.id.w_f_4)
                ),
                defaultSensorKeys = listOf("t_ogrz", "t_bojler", "t_panel", "t_zewn"),
                useShortLabels = true,
                title = "Szeroki · do 4 odczytów",
                valueSp = 13f, servoSp = 10f
            )
        )

        private fun views(ctx: Context, d: JSONObject?, spec: WidgetSpec, appWidgetId: Int): RemoteViews {
            val v = RemoteViews(ctx.packageName, spec.layout)
            val widgetPrefs = try { Prefs(ctx.applicationContext) } catch (e: Exception) { null }
            val outdoorSource = try {
                widgetPrefs?.getInt(Prefs.K_OUTDOOR_TILE_SOURCE, 1) ?: 1
            } catch (e: Exception) { 1 }
            // [0.31.103] Brak odczytu zewnętrznego (lub stary snapshot) → temperatura z internetu z globusem.
            val netFallback = try { (widgetPrefs?.getInt(Prefs.K_NET_FALLBACK, 1) ?: 1) != 0 } catch (e: Exception) { true }
            val lastPush = try { widgetPrefs?.getLong(K_PUSH_TS, 0L) ?: 0L } catch (e: Exception) { 0L }
            val stale = lastPush <= 0L || System.currentTimeMillis() - lastPush > 5L * 60_000L
            // [0.31.102] Prognoza Open-Meteo zapisana przez aplikację (nie pochodzi ze snapshotu centrali).
            val forecast = WidgetForecast.read(
                rawTemp = try { widgetPrefs?.get(Prefs.K_POGODA_TEMP) } catch (e: Exception) { null },
                savedAtMs = try { widgetPrefs?.getLong(Prefs.K_POGODA_TS, 0L) ?: 0L } catch (e: Exception) { 0L }
            )
            // [0.31.109] Odczuwalna z tej samej prognozy (pokazywana tylko, gdy wartość na widżecie jest z internetu).
            val forecastFeels = if (forecast == null) null else WidgetForecast.read(
                rawTemp = try { widgetPrefs?.get(Prefs.K_POGODA_FEELS) } catch (e: Exception) { null },
                savedAtMs = try { widgetPrefs?.getLong(Prefs.K_POGODA_TS, 0L) ?: 0L } catch (e: Exception) { 0L }
            )
            fun resolved(sensor: WidgetSensor): WidgetSensor =
                when (WidgetOutdoorSource.key(sensor.key, outdoorSource)) {
                    // [0.31.109] Etykieta jak dawniej: ZEWNĘTRZNA / ZEWN. — a gdy wartość jest z internetu: PROGNOZA.
                    "t_zewn_2" -> sensor.copy(key = "t_zewn_2", channel = -1)
                    WidgetOutdoorSource.FORECAST_KEY -> sensor.copy(key = WidgetOutdoorSource.FORECAST_KEY, channel = -1)
                    else -> sensor
                }

            val simRaw = d?.opt("sim")
            val simMask = when (simRaw) {
                is Number -> simRaw.toDouble().takeIf {
                    it.isFinite() && it >= 0.0 && it % 1.0 == 0.0 && it < Long.MAX_VALUE.toDouble()
                }?.toLong()
                is String -> simRaw.trim().toLongOrNull()?.takeIf { it >= 0L }
                else -> null
            }
            val simFlagInvalid = listOf("is_sim", "simulated").any { key ->
                d != null && d.has(key) && d.opt(key) !is Boolean
            }
            val simMaskInvalid = d?.has("sim") == true && simRaw !is Boolean && simMask == null
            val metadataInvalid = simFlagInvalid || simMaskInvalid
            val explicitSim = d?.optBoolean("is_sim", false) == true ||
                d?.optBoolean("simulated", false) == true || simRaw == true
            val simMaskValue = simMask ?: 0L
            val sim = metadataInvalid || explicitSim || simMaskValue != 0L

            fun simulated(channel: Int): Boolean = metadataInvalid || explicitSim ||
                (channel in 0..62 && simMaskValue and (1L shl channel) != 0L)

            fun controllerSimulation(sensor: WidgetSensor): Boolean {
                val pole = when (sensor.key) {
                    "t_ogrz" -> "ogrz"
                    "t_bojler" -> "bojler"
                    "t_panel" -> "panel"
                    "t_zewn" -> "zewn"
                    else -> return false
                }
                val raw = d?.opt("symulacja_$pole")
                return raw == true || (raw is Number && raw.toDouble() == 1.0)
            }

            fun isSimulated(sensor: WidgetSensor): Boolean =
                simulated(sensor.channel) || controllerSimulation(sensor)

            fun value(sensor: WidgetSensor): Double? {
                if (sensor.key == WidgetOutdoorSource.FORECAST_KEY) return forecast
                val raw = if (d == null || !d.has(sensor.key) || d.isNull(sensor.key)) null else d.opt(sensor.key)
                return WidgetTemperatureBounds.value(sensor.key, raw, controllerSimulation(sensor))
            }

            fun degrees(sensor: WidgetSensor, x: Double?): String =
                WidgetTemperatureFormat.degrees(sensor.key, x, isSimulated(sensor))

            // [0.31.129] Trociniak (wybor=1): w miejscu PANELU pozycje serw „28%↑ 100%” — bez przestawiania widżetu.
            val servoTile = d != null &&
                WidgetServoTile.active(d.opt("wybor"), d.opt("klapa"), d.opt("syberka"))
            val servoMotion = if (!servoTile) null else try {
                WidgetServoTile.decode(widgetPrefs?.get(K_SERVO_MOTION))
            } catch (e: Exception) { null }
            val servoNow = System.currentTimeMillis()

            val selected = selectedSensors(ctx, appWidgetId, spec)
                .mapNotNull { key -> SENSOR_OPTIONS.firstOrNull { it.key == key }?.let(::resolved) }
            spec.slots.cellViews.forEachIndexed { index, cellId ->
                val sensor = selected.getOrNull(index)
                v.setViewVisibility(cellId, if (sensor == null) View.GONE else View.VISIBLE)
                if (sensor != null && servoTile && sensor.key == "t_panel") {
                    val kDeg = WidgetServoTile.klapaDeg(d!!.opt("klapa"))!!
                    val sDeg = WidgetServoTile.syberekDeg(d.opt("syberka"))!!
                    val kMax = WidgetServoTile.klapaMaxDeg(d.opt("katMaxKlapy"))
                    val sMin = WidgetServoTile.syberekMinDeg(d.opt("katMinSyberka"))
                    v.setTextViewText(spec.slots.labelViews[index], WidgetServoTile.label(spec.useShortLabels))
                    v.setTextViewText(spec.slots.valueViews[index], WidgetServoTile.valueText(kDeg, sDeg, servoMotion, servoNow, kMax, sMin))
                    v.setTextViewTextSize(spec.slots.valueViews[index], TypedValue.COMPLEX_UNIT_SP, spec.servoSp)
                    v.setTextColor(spec.slots.labelViews[index], Color.parseColor("#8EA6BA"))
                    v.setTextColor(spec.slots.valueViews[index], Color.parseColor("#EAF6FF"))
                    spec.slots.feelsViews.getOrNull(index)?.let { feelsId ->
                        val moveText = WidgetServoTile.lastMoveText(d.optJSONObject("zd")?.opt("ost_ruch_min"))
                        v.setViewVisibility(feelsId, if (moveText == null) View.GONE else View.VISIBLE)
                        if (moveText != null) v.setTextViewText(feelsId, moveText)
                    }
                } else if (sensor != null) {
                    val baseLabel = if (spec.useShortLabels) sensor.shortLabel else sensor.label
                    val labelColor = if (sensor.accent) Color.parseColor("#FFD32A") else Color.parseColor("#8EA6BA")
                    val picked = WidgetNetFallback.pick(
                        key = sensor.key, sensorValue = value(sensor), sensorStale = stale,
                        simulated = isSimulated(sensor), forecast = forecast, enabled = netFallback
                    )
                    val temperature = picked.first
                    val label = WidgetNetFallback.label(baseLabel, picked.second)
                    val valueColor = Color.parseColor(WidgetTemperatureColors.colorHex(sensor.key, temperature))
                    v.setTextViewText(spec.slots.labelViews[index], label)
                    v.setTextViewText(spec.slots.valueViews[index], degrees(sensor, temperature))
                    v.setTextViewTextSize(spec.slots.valueViews[index], TypedValue.COMPLEX_UNIT_SP, spec.valueSp)
                    v.setTextColor(spec.slots.labelViews[index], labelColor)
                    v.setTextColor(spec.slots.valueViews[index], valueColor)
                    spec.slots.feelsViews.getOrNull(index)?.let { feelsId ->
                        val feelsText = WidgetNetFallback.feelsText(picked.second, forecastFeels)
                        v.setViewVisibility(feelsId, if (feelsText == null) View.GONE else View.VISIBLE)
                        if (feelsText != null) v.setTextViewText(feelsId, feelsText)
                    }
                }
            }
            spec.slots.rowViews.forEachIndexed { rowIndex, rowId ->
                val hasVisibleCell = when (rowIndex) {
                    0 -> selected.isNotEmpty()
                    1 -> selected.size > 2
                    else -> selected.isNotEmpty()
                }
                v.setViewVisibility(rowId, if (hasVisibleCell) View.VISIBLE else View.GONE)
            }

            fun flag(key: String): Boolean? {
                if (d == null || !d.has(key) || d.isNull(key)) return null
                return when (val raw = d.opt(key)) {
                    is Boolean -> raw
                    is Number -> raw.toDouble().takeIf { it.isFinite() && (it == 0.0 || it == 1.0) }
                        ?.let { it == 1.0 }
                    else -> null
                }
            }

            // Bool `sim` oznacza cały snapshot symulowany; w takim przypadku
            // także flagi alarmowe nie są potwierdzeniem stanu sterownika.
            val alarmTrusted = !metadataInvalid && !explicitSim
            val dym = if (alarmTrusted) flag("dym_alarm") else null
            val ogrz = if (alarmTrusted) flag("alarm_ogrzewanie") else null
            val panel = if (alarmTrusted) flag("alarm_panel") else null
            val alarmKnown = dym != null && ogrz != null && panel != null
            val alarmActive = dym == true || ogrz == true || panel == true
            val activeOptions = SENSOR_OPTIONS.map(::resolved)
            val hasAnyReading = activeOptions.any { sensor -> value(sensor) != null }
            val hasRealReading = activeOptions.any { sensor -> value(sensor) != null && !isSimulated(sensor) }
            val controllerSimulationActive = listOf(
                "dym", "ogrz", "bojler", "panel", "pokoj", "zewn", "ogrz_powrot", "ogrz_trociny", "cisnienie", "wilgotnosc"
            ).any { pole ->
                val raw = d?.opt("symulacja_$pole")
                raw == true || (raw is Number && raw.toDouble() == 1.0)
            }
            val online = flag("online")
            val controllerOffline = online == false
            val oldAlarm = controllerOffline || stale
            val (statusText, statusColor) = when {
                alarmActive && oldAlarm -> "⚠ STARY ALARM" to Color.parseColor("#FBBF24")
                alarmActive -> "🚨 ALARM" to Color.parseColor("#FF5F78")
                !hasRealReading && hasAnyReading -> "⚠ SYMULACJA" to Color.parseColor("#FBBF24")
                !hasRealReading -> "○ BRAK DANYCH" to Color.parseColor("#7F93A3")
                (sim || controllerSimulationActive) && !alarmKnown -> "⚠ SYM · ALARM?" to Color.parseColor("#FBBF24")
                sim || controllerSimulationActive -> "⚠ SYMULACJA" to Color.parseColor("#FBBF24")
                !alarmKnown -> "⚠ ALARM?" to Color.parseColor("#FBBF24")
                controllerOffline || stale -> "○ NIEAKTUALNE" to Color.parseColor("#7F93A3")
                online != true -> "○ STATUS?" to Color.parseColor("#7F93A3")
                else -> "● LIVE" to Color.parseColor("#4ADE80")
            }
            v.setTextViewText(R.id.w_status, statusText)
            v.setTextColor(R.id.w_status, statusColor)
            val updatedAt = if (lastPush > 0L) java.util.Calendar.getInstance().apply { timeInMillis = lastPush } else null
            val updatedLabel = updatedAt?.let { "od " + String.format(java.util.Locale.US, "%02d:%02d",
                it.get(java.util.Calendar.HOUR_OF_DAY), it.get(java.util.Calendar.MINUTE)) } ?: "—"
            v.setTextViewText(R.id.w_time, updatedLabel)

            val open = PendingIntent.getActivity(
                ctx, 31, Intent(ctx, MainActivity::class.java),
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            // Cały widget klikalny: tap otwiera aplikację.
            v.setOnClickPendingIntent(R.id.w_root, open)
            return v
        }
    }
}

// Klucz zapisany w konfiguracji pozostaje ten sam; źródło rozstrzygamy przy renderowaniu.
internal object WidgetOutdoorSource {
    /** Klucz wirtualny — nie występuje w statusie centrali; wartość daje `WidgetForecast`. */
    const val FORECAST_KEY = "pogoda_temp"
    fun key(configuredKey: String, source: Int): String = when {
        configuredKey != "t_zewn" -> configuredKey
        source == 2 -> "t_zewn_2"
        source == 3 -> FORECAST_KEY
        else -> configuredKey
    }
}

/** [0.31.103] Zastępowanie odczytu zewnętrznego prognozą w widżecie (czysta logika — do testów). */
internal object WidgetNetFallback {
    private val OUTDOOR_KEYS = setOf("t_zewn", "t_zewn_2")
    /** @return wartość do pokazania + czy pochodzi z internetu (globus w etykiecie). */
    fun pick(key: String, sensorValue: Double?, sensorStale: Boolean, simulated: Boolean, forecast: Double?, enabled: Boolean): Pair<Double?, Boolean> {
        if (key == WidgetOutdoorSource.FORECAST_KEY) return sensorValue to (sensorValue != null)
        if (!enabled || simulated || key !in OUTDOOR_KEYS || forecast == null) return sensorValue to false
        if (sensorValue == null || sensorStale) return forecast to true
        return sensorValue to false
    }

    /** [0.31.109] Etykieta pola: z internetu → PROGNOZA, z czujnika → jak dawniej (ZEWNĘTRZNA / ZEWN.). */
    fun label(baseLabel: String, fromInternet: Boolean): String = if (fromInternet) "PROGNOZA" else baseLabel

    /** [0.31.109] Mała linijka pod wartością: „odcz. −8,2°" — tylko gdy wartość jest z internetu i odczuwalna jest znana. */
    fun feelsText(fromInternet: Boolean, feels: Double?): String? =
        if (!fromInternet || feels == null) null
        else "odcz. " + String.format(java.util.Locale.US, "%.1f", feels).replace('.', ',') + "°"
}

/** [0.31.102] Temperatura z prognozy dla widżetu: tylko świeża (≤ 2 h) i w sensownym zakresie. */
internal object WidgetForecast {
    /** [0.31.110] 3 h: usługa odświeża prognozę co 30 min, więc 3 h = kilka nieudanych prób z rzędu (brak sieci). */
    private const val FRESH_MS = 3L * 60L * 60_000L
    fun read(rawTemp: String?, savedAtMs: Long, nowMs: Long = System.currentTimeMillis()): Double? {
        if (savedAtMs <= 0L || nowMs - savedAtMs !in 0L..FRESH_MS) return null
        val t = rawTemp?.trim()?.replace(',', '.')?.toDoubleOrNull() ?: return null
        return t.takeIf { it.isFinite() && it >= -60.0 && it <= 60.0 }
    }
}

// Tylko widżet; nie zmienia walidacji ani sterowania w centrali i aplikacji.
internal object WidgetTemperatureBounds {
    private const val MIN = -25.0
    private val normalMax = mapOf("t_ogrz" to 99.0, "t_bojler" to 95.0, "t_panel" to 140.0, "t_zewn" to 45.0, "t_zewn_2" to 80.0)
    private val simulatedMax = mapOf("t_ogrz" to 160.0, "t_bojler" to 160.0, "t_panel" to 160.0, "t_zewn" to 50.0, "t_zewn_2" to 80.0)

    fun value(key: String, raw: Any?, controllerSimulated: Boolean): Double? {
        val max = (if (controllerSimulated) simulatedMax else normalMax)[key] ?: return null
        return (raw as? Number)?.toDouble()?.takeIf { it.isFinite() && it >= MIN && it <= max }
    }
}

/** Kolor temperatury jest oceniany według urządzenia, nie wspólnej skali °C. */
internal object WidgetTemperatureColors {
    private const val UNKNOWN = "#7F93A3"
    private const val COLD = "#60A5FA"
    private const val COOL = "#38BDF8"
    private const val NORMAL = "#4ADE80"
    private const val MILD = "#A3E635"
    private const val WARM = "#FBBF24"
    private const val HOT = "#FB923C"
    private const val HIGH = "#FF5F78"

    fun colorHex(sensorKey: String, temperature: Double?): String {
        val t = temperature?.takeIf { it.isFinite() } ?: return UNKNOWN
        return when (sensorKey) {
            // Komfort na zewnątrz: okolice 8–24°C są łagodne; mróz i upał są skrajne.
            "t_zewn", "t_zewn_2", "pogoda_temp" -> when {
                t < 0.0 -> COLD
                t < 8.0 -> COOL
                t < 16.0 -> NORMAL
                t < 24.0 -> MILD
                t < 30.0 -> WARM
                t < 35.0 -> HOT
                else -> HIGH
            }
            // Obieg C.O.: typowa praca to ok. 55–72°C; wysoka temperatura zaczyna się wyżej.
            "t_ogrz" -> when {
                t < 30.0 -> COLD
                t < 45.0 -> COOL
                t < 55.0 -> MILD
                t < 72.0 -> NORMAL
                t < 82.0 -> WARM
                t < 90.0 -> HOT
                else -> HIGH
            }
            // C.W.U.: 25°C to jeszcze chłodna woda; zakres 45–55°C jest ciepły.
            "t_bojler" -> when {
                t < 25.0 -> COLD
                t < 35.0 -> COOL
                t < 45.0 -> NORMAL
                t < 55.0 -> MILD
                t < 60.0 -> WARM
                t < 65.0 -> HOT
                else -> HIGH
            }
            // Kolektor słoneczny zwykle pracuje cieplej niż obieg grzewczy.
            "t_panel" -> when {
                t < 15.0 -> COLD
                t < 35.0 -> COOL
                t < 60.0 -> NORMAL
                t < 85.0 -> WARM
                t < 105.0 -> HOT
                else -> HIGH
            }
            else -> UNKNOWN
        }
    }
}

/** Compact launcher provider; boiler + solar are the default configurable sensors. */
class PiecWidgetCompact : AppWidgetProvider() {
    override fun onUpdate(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
        PiecWidget.renderAll(ctx)
    }

    override fun onDeleted(ctx: Context, appWidgetIds: IntArray) {
        PiecWidget.removeConfigurations(ctx, appWidgetIds)
    }
}

/** Wide one-row launcher provider; up to four temperature sensors are configurable. */
class PiecWidgetStrip : AppWidgetProvider() {
    override fun onUpdate(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
        PiecWidget.renderAll(ctx)
    }

    override fun onDeleted(ctx: Context, appWidgetIds: IntArray) {
        PiecWidget.removeConfigurations(ctx, appWidgetIds)
    }
}

internal data class WidgetSetup(
    val title: String,
    val maxSensors: Int,
    val sensors: List<WidgetSensorChoice>
)

internal data class WidgetSensorChoice(
    val key: String,
    val label: String,
    val description: String
)

private data class WidgetSensor(
    val key: String,
    val label: String,
    val description: String,
    val shortLabel: String,
    val channel: Int,
    val accent: Boolean = false
)

private data class WidgetSlotIds(
    val cellViews: List<Int>,
    val labelViews: List<Int>,
    val valueViews: List<Int>,
    val rowViews: List<Int> = emptyList(),
    /** [0.31.109] mała linijka „odcz. −8,2°" pod wartością (tylko gdy wartość z internetu). */
    val feelsViews: List<Int> = emptyList()
)

private data class WidgetSpec(
    val provider: Class<out AppWidgetProvider>,
    val layout: Int,
    val slots: WidgetSlotIds,
    val defaultSensorKeys: List<String>,
    val useShortLabels: Boolean,
    val title: String,
    /** Rozmiar wartości w układzie (sp) — przywracany po kafelku serw. [0.31.129] */
    val valueSp: Float,
    /** Rozmiar wartości „28%↑ 100%” kafelka KLAPA · SYBEREK (sp). [0.31.129] */
    val servoSp: Float
)
