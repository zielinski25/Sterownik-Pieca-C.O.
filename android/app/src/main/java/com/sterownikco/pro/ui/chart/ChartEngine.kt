package com.sterownikco.pro.ui.chart

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.runtime.Composable
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.input.pointer.PointerInputScope
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.sterownikco.pro.core.ChartSeries
import com.sterownikco.pro.core.SeriesDef
import com.sterownikco.pro.core.TelemPoint
import com.sterownikco.pro.core.chartTimestampFraction
import com.sterownikco.pro.core.nearestChartTimestampIndex
import com.sterownikco.pro.core.regMoveDirection
import com.sterownikco.pro.ui.theme.Pal
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt
import kotlin.math.roundToLong

/* ══════════════════════════════════════════════════════════════════════════
   SILNIK RYSOWANIA WYKRESU — port `updateChartCanvas()` (Piec.html 7289-7700).
   Skala, podwójna oś Y, filtry anomalia, pasma obszarowe, linie alarmowe,
   style SMOOTH/STEPPED, kursor z dymkiem — wszystko tak jak w oryginale.
   ══════════════════════════════════════════════════════════════════════════ */

fun hexColor(hex: String): Color {
    val h = hex.removePrefix("#")
    return try {
        if (h.length == 6) Color(0xFF000000L or h.toLong(16)) else Color(0xFF000000L or h.padEnd(6, '0').toLong(16))
    } catch (e: Exception) { Pal.Cyan }
}

fun rgbColor(rgb: String, alpha: Float): Color {
    val p = rgb.split(",").map { it.trim().toIntOrNull() ?: 0 }
    return Color(argb(p.getOrNull(0) ?: 0, p.getOrNull(1) ?: 0, p.getOrNull(2) ?: 0, alpha))
}

private fun argb(r: Int, g: Int, b: Int, a: Float): ULong {
    val ai = (a * 255).roundToInt().coerceIn(0, 255).toLong()
    val ri = r.coerceIn(0, 255).toLong(); val gi = g.coerceIn(0, 255).toLong(); val bi = b.coerceIn(0, 255).toLong()
    return ((ai shl 24) or (ri shl 16) or (gi shl 8) or bi).toULong()
}

/** Wynik przeliczenia okna widocznego + osi (część `updateChartCanvas` przed rysowaniem). */
class ChartView(
    val rows: List<TelemPoint>,
    val cat: List<SeriesDef>,
    val values: Map<String, List<Double?>>,
    val min: Double, val max: Double, val axisUnit: String,
    val dual: Boolean, val secGroup: String?, val secMin: Double, val secMax: Double,
    val secUnit: String, val secColor: String,
    val padLeft: Float, val padRight: Float
) {
    val span: String
        get() = if (rows.isEmpty()) "—" else {
            val a = rows.first().ts; val b = rows.last().ts
            val m = (b - a) / 60000.0
            if (m < 60) "${m.roundToInt()} min" else if (m < 1440) "${(m / 60 * 10).roundToInt() / 10.0} h"
            else "${(m / 1440).roundToInt()} dni"
        }
}

/**
 * `updateChartCanvas` — dobór widocznego okna (zoom/offset), serii, skali osi
 * lewej i prawej (podwójna oś dla kombinacji °C/%/hPa/ADC).
 */
fun buildChartView(
    dataset: List<TelemPoint>,
    catalog: List<SeriesDef>,
    zoom: Float,
    offset: Float,
    mode: String,
    glitch: Boolean
): ChartView {
    val cat = catalog.filter { it.on }
    val total = dataset.size
    val visibleCount = max(4, Math.round(total / max(zoom, 0.01f)).toInt())
    val maxStart = max(0, total - visibleCount)
    val startIdx = max(0, min(maxStart, Math.round(maxStart * (1 - offset)).toInt()))
    val endIdx = min(total, startIdx + visibleCount)
    val rows = dataset.subList(max(0, startIdx), max(0, endIdx))

    val hasTemp = cat.any { it.group == "temp" }
    val hasServo = cat.any { it.group == "position" }
    val hasRh = cat.any { it.group == "rh" }
    val hasPress = cat.any { it.group == "pressure" }
    val hasSmoke = cat.any { it.group == "smoke" }
    val hasWind = cat.any { it.group == "wind" }
    val hasRain = cat.any { it.group == "rain" }
    val hasUv = cat.any { it.group == "uv" }
    var dual = false; var secGroup: String? = null; var secUnit = "%"; var secMin = 0.0; var secMax = 100.0; var secColor = "#ff6fc7"
    when {
        (hasTemp || hasRh) && hasServo -> { dual = true; secGroup = "position"; secUnit = "%"; secMin = 0.0; secMax = 100.0; secColor = "#ff6fc7" }
        hasTemp && hasRh -> { dual = true; secGroup = "rh"; secUnit = "%"; secMin = 0.0; secMax = 100.0; secColor = "#00d4f5" }
        (hasTemp || hasRh || hasPress || hasServo) && hasWind -> { dual = true; secGroup = "wind"; secUnit = "km/h"; secColor = "#38bdf8" }
        (hasTemp || hasRh || hasPress || hasServo || hasWind) && hasRain -> { dual = true; secGroup = "rain"; secUnit = "mm"; secColor = "#3b82f6" }
        (hasTemp || hasRh || hasPress || hasServo || hasWind || hasRain) && hasUv -> { dual = true; secGroup = "uv"; secUnit = "UV"; secColor = "#fbbf24" }
        (hasTemp || hasRh) && hasPress -> { dual = true; secGroup = "pressure"; secUnit = "hPa"; secColor = "#45d98b" }
        (hasTemp || hasRh || hasPress || hasServo) && hasSmoke -> { dual = true; secGroup = "smoke"; secUnit = "ADC"; secColor = "#f06292" }
        hasPress && hasServo -> { dual = true; secGroup = "position"; secUnit = "%"; secMin = 0.0; secMax = 100.0; secColor = "#ff6fc7" }
    }
    val primCat = if (dual) cat.filter { it.group != secGroup } else cat
    val primHasLong = primCat.any { it.group == "pressure" || it.group == "smoke" }
    val secHasLong = dual && (secGroup == "pressure" || secGroup == "smoke")
    val padLeft = if (primHasLong) 56f else 40f
    val padRight = if (dual) (if (secHasLong) 56f else 38f) else 14f

    val values = HashMap<String, List<Double?>>()
    cat.forEach { s -> values[s.id] = ChartSeries.filterGlitches(rows, s.ch, s.group, glitch) }

    var minVal = Double.POSITIVE_INFINITY; var maxVal = Double.NEGATIVE_INFINITY; var axisUnit = "°C"
    val pumpOnly = cat.isNotEmpty() && cat.all { it.group == "pump" }
    val positionOnly = cat.isNotEmpty() && cat.all { it.group == "position" }
    if (pumpOnly) {
        minVal = 0.0; maxVal = 100.0; axisUnit = ""
    } else if (positionOnly || mode == "NORMALIZED") {
        minVal = 0.0; maxVal = 100.0; axisUnit = "%"
    } else {
        fun rangeFor(group: String): Pair<Double, Double>? {
            var lo = Double.POSITIVE_INFINITY; var hi = Double.NEGATIVE_INFINITY
            primCat.filter { it.group == group }.forEach { s ->
                (values[s.id] ?: emptyList()).forEach { v ->
                    if (v != null && v.isFinite()) { lo = min(lo, v); hi = max(hi, v) }
                }
            }
            return if (lo == Double.POSITIVE_INFINITY) null else lo to hi
        }
        when {
            primCat.any { it.group == "temp" } -> {
                axisUnit = "°C"
                var (lo, hi) = rangeFor("temp") ?: (20.0 to 70.0)
                val spanV = max(6.0, hi - lo)
                minVal = floor(lo - spanV * 0.08); maxVal = ceil(hi + spanV * 0.08)
            }
            primCat.any { it.group == "rh" } -> { minVal = 0.0; maxVal = 100.0; axisUnit = "%" }
            primCat.any { it.group == "pressure" } -> {
                axisUnit = "hPa"
                var (lo, hi) = rangeFor("pressure") ?: (990.0 to 1030.0)
                val spanV = max(4.0, hi - lo)
                minVal = floor(lo - spanV * 0.1); maxVal = ceil(hi + spanV * 0.1)
            }
            primCat.any { it.group == "smoke" } -> {
                axisUnit = "ADC"
                var (lo, hi) = rangeFor("smoke") ?: (0.0 to 500.0)
                val spanV = max(50.0, hi - lo)
                minVal = max(0.0, floor(lo - spanV * 0.08)); maxVal = ceil(hi + spanV * 0.12)
            }
            primCat.any { it.group == "position" } -> { minVal = 0.0; maxVal = 100.0; axisUnit = "%" }
            primCat.any { it.group == "wind" } -> {
                val hi = rangeFor("wind")?.second ?: 30.0
                minVal = 0.0; maxVal = max(10.0, ceil(hi * 1.12)); axisUnit = "km/h"
            }
            primCat.any { it.group == "rain" } -> {
                val hi = rangeFor("rain")?.second ?: 1.0
                minVal = 0.0; maxVal = max(.5, ceil(hi * 1.2 * 2.0) / 2.0); axisUnit = "mm"
            }
            primCat.any { it.group == "uv" } -> {
                val hi = rangeFor("uv")?.second ?: 1.0
                minVal = 0.0; maxVal = max(1.0, ceil(hi)); axisUnit = "UV"
            }
            else -> { minVal = 0.0; maxVal = 100.0; axisUnit = "" }
        }
    }
    if (dual) {
        when (secGroup) {
            "pressure", "smoke", "wind", "rain", "uv" -> {
                var lo = Double.POSITIVE_INFINITY; var hi = Double.NEGATIVE_INFINITY
                cat.filter { it.group == secGroup }.forEach { s ->
                    (values[s.id] ?: emptyList()).forEach { v ->
                        if (v != null && v.isFinite()) { lo = min(lo, v); hi = max(hi, v) }
                    }
                }
                if (lo == Double.POSITIVE_INFINITY) {
                    when (secGroup) {
                        "pressure" -> { lo = 990.0; hi = 1030.0 }
                        "wind" -> { lo = 0.0; hi = 30.0 }
                        "rain" -> { lo = 0.0; hi = 1.0 }
                        "uv" -> { lo = 0.0; hi = 1.0 }
                        else -> { lo = 0.0; hi = 500.0 }
                    }
                }
                when (secGroup) {
                    "wind" -> { secMin = 0.0; secMax = max(10.0, ceil(hi * 1.12)) }
                    "rain" -> { secMin = 0.0; secMax = max(.5, ceil(hi * 1.2 * 2.0) / 2.0) }
                    "uv" -> { secMin = 0.0; secMax = max(1.0, ceil(hi)) }
                    else -> {
                        val sp = if (secGroup == "pressure") max(4.0, hi - lo) else max(50.0, hi - lo)
                        secMin = if (secGroup == "pressure") floor(lo - sp * 0.1) else max(0.0, floor(lo - sp * 0.08))
                        secMax = ceil(hi + if (secGroup == "pressure") sp * 0.1 else sp * 0.12)
                    }
                }
            }
            else -> { secMin = 0.0; secMax = 100.0 }
        }
    }
    return ChartView(rows, cat, values, minVal, maxVal, axisUnit, dual, secGroup, secMin, secMax, secUnit, secColor,
        padLeft, padRight)
}

/**
 * Jeden detektor gestow wykresu: tap = kursor, 2× tap = reset widoku,
 * poziomy drag z otwartym inspektorem = przesuwanie próbki, bez inspektora = pan,
 * szczypniecie = zoom z kotwica w srodku palcow. Pionowych dragów nie konsumujemy.
 */
private suspend fun PointerInputScope.chartGestures(
    padL: Float,
    plotW: Float,
    onTap: (Offset, Float, Float) -> Unit,
    onDoubleTap: () -> Unit,
    onHorizontalDrag: (Float, Float) -> Unit,
    onPinch: (Float, Float) -> Unit
) {
    val slop = viewConfiguration.touchSlop
    val dblTimeout = viewConfiguration.doubleTapTimeoutMillis
    var lastUpT = 0L
    var lastUpX = 0f
    awaitEachGesture {
        awaitFirstDown(requireUnconsumed = false)
        var mode = 0 // 0=tap? 1=horizontal drag 2=pinch 3=obcy (pion/scroll)
        var downX = 0f
        var downY = 0f
        var lastX = 0f
        var d0 = 0f
        var haveDown = false
        do {
            val ev = awaitPointerEvent()
            val pressed = ev.changes.filter { it.pressed }
            if (pressed.isEmpty()) {
                if (haveDown && mode == 0) {
                    val now = System.currentTimeMillis()
                    if (now - lastUpT < dblTimeout && abs(downX - lastUpX) < slop * 2) {
                        onDoubleTap()
                        lastUpT = 0L
                    } else {
                        onTap(Offset(downX, downY), padL, plotW)
                        lastUpT = now
                        lastUpX = downX
                    }
                } else lastUpT = 0L
                break
            }
            if (!haveDown) {
                haveDown = true
                downX = pressed[0].position.x
                downY = pressed[0].position.y
                lastX = downX
            }
            if (pressed.size >= 2) {
                val a = pressed[0].position
                val b = pressed[1].position
                val d = (a - b).getDistance()
                if (mode != 2) { mode = 2; d0 = d }
                else if (d0 > 0f && d > 0f && plotW > 0f) {
                    val cx = (a.x + b.x) / 2f
                    onPinch(d / d0, ((cx - padL) / plotW).coerceIn(0f, 1f))
                    d0 = d
                }
                pressed.forEach { it.consume() }
            } else if (mode == 2 || mode == 3) {
                // Puszczono palec w trakcie pincha — koniec gestu, bez tapa.
                if (mode == 2) mode = 3
                pressed.forEach { it.consume() }
            } else {
                val p = pressed[0]
                if (mode == 0 && (abs(p.position.x - downX) > slop || abs(p.position.y - downY) > slop)) {
                    mode = if (abs(p.position.x - downX) > abs(p.position.y - downY)) 1 else 3
                    lastX = p.position.x
                }
                if (mode == 1) {
                    val dx = p.position.x - lastX
                    lastX = p.position.x
                    if (plotW > 0f && dx != 0f) onHorizontalDrag(p.position.x, dx)
                    p.consume()
                }
                // mode 3 (pion): nie konsumujemy — verticalScroll strony przejmuje
            }
        } while (true)
    }
}

/** Rysowanie — odpowiednik `updateChartCanvas` na Compose Canvasie. */
@Composable
fun ChartCanvas(
    view: ChartView,
    modifier: Modifier = Modifier,
    alarmLines: Boolean = false,
    alarmLevels: Map<String, Double> = emptyMap(),
    /** [0.31.120] Pasmo „zadana ± histereza” regulatora serw (°C, dolna..górna) na wspólnej osi temperatur; null = nie rysuj. */
    regBand: Pair<Double, Double>? = null,
    /** [0.31.122] Celownik: wyprzedzenie regulatora w minutach (strzałka od ostatniej próbki do prognozy, oś wydłużona); 0 = wyłączony. */
    regAimW: Int = 0,
    regRoom: Int = 0,
    /** [0.31.122] Kreseczki u dołu w minutach z pracą pompy (gdy seria Pompa nie jest rysowana). */
    pumpTicks: Boolean = false,
    /** [0.31.122] „Prognoza vs rzeczywistość”: seria `zd_pred` przesunięta w prawo o tyle minut; 0 = bez przesunięcia. */
    predShiftW: Int = 0,
    mode: String = "COMMON",
    lineStyle: String = "SMOOTH",
    crossIdx: Int? = null,
    onCross: (Int?) -> Unit = {},
    onPan: (Float) -> Unit = {},
    onPinch: (Float, Float) -> Unit = { _, _ -> },
    onResetView: () -> Unit = {}
) {
    val measurer = rememberTextMeasurer()
    val famRes = androidx.compose.ui.platform.LocalFontFamilyResolver.current
    // Gesty używają świeżych czasów próbek bez restartu detektora.
    val rowTimestampsState = rememberUpdatedState(view.rows.map { it.ts })
    val viewState = rememberUpdatedState(view)
    val inspectorActiveState = rememberUpdatedState(crossIdx != null)
    val onCrossState = rememberUpdatedState(onCross)
    val onPanState = rememberUpdatedState(onPan)
    val onPinchState = rememberUpdatedState(onPinch)
    val onResetViewState = rememberUpdatedState(onResetView)
    val padLKey = view.padLeft
    val padRKey = view.padRight
    // [0.31.122] Wydłużenie osi czasu o wyprzedzenie regulatora (celownik / przesunięta prognoza) — tylko na wspólnej osi °C.
    val lastRowForAim = view.rows.lastOrNull()
    val regOverlayOk = mode == "COMMON" && view.axisUnit == "°C" && view.rows.size >= 2
    val aimActive = regOverlayOk && regAimW > 0 && lastRowForAim?.zd_pred != null && lastRowForAim.zd_tf != null &&
        view.cat.any { it.ch == "zd_pred" }
    val shiftActive = regOverlayOk && predShiftW > 0 && view.cat.any { it.ch == "zd_pred" } && view.rows.any { it.zd_pred != null }
    val extendMs = max(if (aimActive) regAimW else 0, if (shiftActive) predShiftW else 0) * 60_000L
    val dataFrac = if (extendMs > 0L) {
        val span = (view.rows.last().ts - view.rows.first().ts).coerceAtLeast(1L)
        span.toFloat() / (span + extendMs).toFloat()
    } else 1f
    val dataFracState = rememberUpdatedState(dataFrac)
    Canvas(
        modifier = modifier.clipToBounds().pointerInput(padLKey, padRKey) {
            val padL = padLKey.dp.toPx()
            val plotW = (size.width - padL - padRKey.dp.toPx()).coerceAtLeast(0f)
            chartGestures(
                padL = padL,
                plotW = plotW,
                onTap = { pos, pl, pw ->
                    // [v0.31.33 TIMELINE] Trafiamy w probke po CZASIE jej znacznika,
                    // a nie po numerze w tabeli — inaczej po przerwie w danych
                    // kursor pokazywal wartosc z zupelnie innej godziny.
                    chartSampleIndexAtTimeX(pos.x, pl, pw * dataFracState.value, viewState.value.rows)?.let { onCrossState.value(it) }
                },
                onDoubleTap = { onCrossState.value(null); onResetViewState.value() },
                onHorizontalDrag = { x, dx ->
                    if (inspectorActiveState.value) {
                        // Gdy inspektor jest otwarty, przesuwamy próbkę pod palcem zamiast panoramować wykres.
                        chartSampleIndexAtTimeX(x, padL, plotW * dataFracState.value, viewState.value.rows)?.let { onCrossState.value(it) }
                    } else if (plotW > 0f && dx != 0f) {
                        onPanState.value(dx / plotW)
                    }
                },
                onPinch = { factor, anchor -> onPinchState.value(factor, anchor) }
            )
        }
    ) {
        val w = size.width; val h = size.height
        val padLeft = view.padLeft.dp.toPx(); val padRight = view.padRight.dp.toPx()
        val padTop = 16.dp.toPx(); val padBottom = 24.dp.toPx()
        val plotW = (w - padLeft - padRight).coerceAtLeast(0f)
        val plotH = (h - padTop - padBottom).coerceAtLeast(0f)
        val xDomainStartMs = view.rows.firstOrNull()?.ts ?: 0L
        val xDomainEndMs = view.rows.lastOrNull()?.ts?.takeIf { it > xDomainStartMs } ?: (xDomainStartMs + 1L)
        fun xForTimestamp(timestampMs: Long): Float =
            padLeft + chartTimestampFraction(timestampMs, xDomainStartMs, xDomainEndMs) * plotW
        val axis = TextStyle(fontSize = 8.5.sp, color = Pal.AxisText)
        val axisX = TextStyle(fontSize = 9.sp, color = Pal.AxisText)
        fun measure(txt: String, st: TextStyle) = measurer.measure(AnnotatedString(txt), st, density = this, fontFamilyResolver = famRes)
        val axisSec = TextStyle(fontSize = 8.5.sp, color = hexColor(view.secColor))
        val pumpOnly = view.cat.isNotEmpty() && view.cat.all { it.group == "pump" }
        // [0.31.54] Pompa wraca na CAŁĄ wysokość wykresu — tak było przed 0.31.34 i tak
        // chce uzytkownik (29.10: "wczesniej bylo do samej gory, a teraz nisko takie
        // pierdki"). Powód, dla którego 0.31.34 to zwęziło, został rozwiązany inaczej:
        // w trybie mieszanym pompa jest teraz rysowana jako PÓŁPRZEZROCZYSTA KOLUMNA
        // (patrz blok "LINIA PRACY POMPY" niżej), a nie gruba kreska — więc nie
        // zaslania temperatur, mimo ze siega do gornej krawedzi.
        val pumpInset = 3.dp.toPx()
        fun pumpY(v: Double): Float = padTop + pumpInset + (plotH - pumpInset * 2f) * (1 - (v / 100.0).toFloat())

        // FIX-BRAK-DANYCH: uczciwy komunikat jak w HTML (zamiast pustego boxa)
        val hasPts = view.values.values.any { vs -> vs.any { v -> v != null && v.isFinite() } }
        if (view.rows.size < 2 || view.cat.isEmpty() || !hasPts) {
            val tp = measure(
                "Brak danych dla wybranych serii w tym oknie",
                TextStyle(fontSize = 12.sp, fontWeight = FontWeight.SemiBold, color = Pal.rgba(148, 163, 184, .95f))
            )
            drawText(tp, topLeft = Offset((w - tp.size.width) / 2f, padTop + plotH / 2f - tp.size.height / 2f))
            return@Canvas
        }

        // siatka + lewa oś Y; pompa jest kategorią binarną, więc ma tylko poziomy PRACA/STOP.
        val ySteps = if (pumpOnly) 1 else 4
        for (i in 0..ySteps) {
            val yVal = view.min + (view.max - view.min) * (1 - i.toDouble() / ySteps)
            val yPos = padTop + (plotH / ySteps) * i
            drawLine(Pal.rgba(255, 255, 255, .06f), Offset(padLeft, yPos), Offset(w - padRight, yPos), 0.8.dp.toPx())
            val unitLabel = if (view.axisUnit == "°C") "°" else if (view.axisUnit.isNotEmpty()) " " + view.axisUnit else ""
            val axisLabel = if (pumpOnly) {
                when (i) { 0 -> "PRACA"; ySteps -> "STOP"; else -> "" }
            } else Math.round(yVal).toString() + unitLabel
            if (axisLabel.isNotEmpty()) {
                val tp = measure(axisLabel, axis)
                drawText(tp, topLeft = Offset(padLeft - 6.dp.toPx() - tp.size.width, yPos - tp.size.height / 2f))
            }
        }
        // prawa oś Y
        if (view.dual) {
            for (i in 0..ySteps) {
                val sVal = Math.round(view.secMin + (view.secMax - view.secMin) * (1 - i.toDouble() / ySteps))
                val yPos = padTop + (plotH / ySteps) * i
                val tp = measure(sVal.toString() + (if (view.secUnit.isNotEmpty()) " " + view.secUnit else ""), axisSec)
                drawText(tp, topLeft = Offset(w - padRight + 5.dp.toPx(), yPos - tp.size.height / 2f))
            }
        }
        // [0.31.120] Pasmo regulatora serw: zadana ± histereza (np. 54..56 °C) jako półprzezroczysty pas
        // z cienką linią środkową — widać, czy „Kocioł wg reg.” siedzi w paśmie i kiedy regulator ma prawo ruszyć.
        if (regBand != null && mode == "COMMON" && view.axisUnit == "°C" && view.max > view.min) {
            fun yOf(v: Double) = padTop + plotH * (1 - ((v - view.min) / (view.max - view.min))).toFloat()
            val lo = regBand.first; val hi = regBand.second
            if (hi >= view.min && lo <= view.max) {
                val yTop = yOf(min(hi, view.max)); val yBot = yOf(max(lo, view.min))
                clipRect(padLeft, padTop, w - padRight, padTop + plotH) {
                    drawRect(Pal.rgba(255, 255, 255, .07f), topLeft = Offset(padLeft, yTop), size = Size(plotW, max(1f, yBot - yTop)))
                    val yMid = yOf((lo + hi) / 2.0)
                    if (yMid in padTop..(padTop + plotH)) {
                        drawLine(Pal.rgba(255, 255, 255, .35f), Offset(padLeft, yMid), Offset(w - padRight, yMid), 0.8.dp.toPx(),
                            pathEffect = PathEffect.dashPathEffect(floatArrayOf(2.dp.toPx(), 3.dp.toPx())))
                    }
                }
            }
        }
        // Wszystkie cztery poziomy odniesienia dla serii temperatur na wspólnej osi °C.
        if (alarmLines && mode == "COMMON" && view.axisUnit == "°C") {
            listOf(
                "lolo" to Pal.Violet,
                "lo" to Pal.Cyan,
                "hi" to Pal.Accent,
                "hihi" to Pal.Err
            ).forEach { (k, c) ->
                val v = alarmLevels[k] ?: return@forEach
                if (v <= view.max && v >= view.min) {
                    val y = padTop + plotH * (1 - ((v - view.min) / (view.max - view.min))).toFloat()
                    drawLine(c.copy(alpha = .6f), Offset(padLeft, y), Offset(w - padRight, y), 1f.dp.toPx(),
                        pathEffect = PathEffect.dashPathEffect(floatArrayOf(4.dp.toPx(), 4.dp.toPx())))
                }
            }
        }
        // [v0.31.33 TIMELINE] Oś X w CZASIE: podziałki co równe minuty/godziny,
        // niezależnie od tego, ile próbek akurat jest w oknie. Dzięki temu
        // przerwa w danych jest widoczna jako odstęp, a nie znika.
        val lastDataTs = view.rows.last().ts
        val timeAxis = ChartTimeAxis(view.rows.first().ts, lastDataTs + extendMs, padLeft, plotW)
        val axisFuture = TextStyle(fontSize = 9.sp, color = Pal.AxisText.copy(alpha = .45f))
        val xSteps = 4
        var previousLabelTs: Long? = null
        for (i in 0..xSteps) {
            val ts = timeAxis.tsAtFraction(i.toDouble() / xSteps)
            val xPos = timeAxis.xOfFraction(i.toDouble() / xSteps)
            val lbl = fmtXLabel(ts, timeAxis.spanMs, previousLabelTs)
            val tp = measure(lbl, if (ts > lastDataTs) axisFuture else axisX)
            // Etykieta skrajna nie może wyjechać poza pole wykresu (wcześniej
            // pierwsza i ostatnia były ucinane przy krawędzi).
            val labelX = (xPos - tp.size.width / 2f)
                .coerceIn(padLeft, (w - padRight - tp.size.width).coerceAtLeast(padLeft))
            drawText(tp, topLeft = Offset(labelX, h - 8.dp.toPx() - tp.size.height / 2f))
            previousLabelTs = ts
        }

        // [0.31.41] Cale oznaczenie luk zdjete na prosbe uzytkownika.
        // 0.31.34 dodawalo dwie pionowe kreski, 0.31.39 napisy "luka ... min",
        // 0.31.40 zostawilo same kreski. Uzytkownik: kreski tez sa zbedne.
        // Przerwa w danych jest widoczna sama z siebie — jako puste miejsce
        // miedzy probkami (tak samo jak w widoku HTML). Nic nie rysujemy.

        // [0.31.122] Strefa przyszłości (za ostatnią próbką) — przyciemniona, z podpisem „za N min”.
        if (extendMs > 0L) {
            val xNow = timeAxis.xOf(lastDataTs)
            clipRect(padLeft, padTop, w - padRight, padTop + plotH) {
                drawRect(Pal.rgba(0, 0, 0, .30f), topLeft = Offset(xNow, padTop), size = Size((w - padRight - xNow).coerceAtLeast(0f), plotH))
                drawLine(Pal.rgba(0, 212, 245, .55f), Offset(xNow, padTop), Offset(xNow, padTop + plotH), 1f.dp.toPx(),
                    pathEffect = PathEffect.dashPathEffect(floatArrayOf(2.dp.toPx(), 3.dp.toPx())))
            }
            val tp = measure("za ${(extendMs / 60_000L)} min", TextStyle(fontSize = 7.5.sp, color = Pal.rgba(0, 212, 245, .85f)))
            drawText(tp, topLeft = Offset(min(xNow + 4.dp.toPx(), w - padRight - tp.size.width), padTop + 1.dp.toPx()))
        }
        // [0.31.122] Kreseczki załączeń pompy u dołu — momenty, w których czujnik kotła jest „świeży” (po nich ocenia się
        // poprawkę regulatora). Tylko gdy sama seria Pompa nie jest rysowana i okno nie jest dłuższe niż 2 doby.
        if (pumpTicks && !pumpOnly && regOverlayOk && view.cat.none { it.ch == "pompa" } && timeAxis.spanMs <= 48L * 3_600_000L) {
            val tickColor = Pal.rgba(56, 189, 248, .6f)
            var lastX = Float.NEGATIVE_INFINITY
            val yBot = padTop + plotH
            view.rows.forEach { r ->
                if (r.pumpOn != true) return@forEach
                val x = timeAxis.xOf(r.ts)
                if (x - lastX < 1.5f) return@forEach
                lastX = x
                drawLine(tickColor, Offset(x, yBot), Offset(x, yBot - 6.dp.toPx()), 1.5.dp.toPx())
            }
        }

        // serie
        // [0.31.47] POWOD ZACINANIA: kazda probka tworzyla osobny SegPoint i osobny
        // odcinek sciezki PRZY KAZDYM odrysowaniu. 7 dni = 10 081 probek, 30 dni
        // ok. 43 000; przy 6 seriach to kilkaset tysiecy obiektow na klatke.
        // Teraz dzielimy os X na koszyki szerokosci jednego piksela i z kazdego
        // bierzemy MINIMUM i MAKSIMUM — czyli najwyzej 2 punkty na piksel.
        // Ksztalt, szczyty i dolki zostaja te same, a punktow jest ~10x mniej.

        val maxBuckets = max(200, plotW.toInt())
        // [0.31.49 SZYBKOSC] Jedna kreska, jedno pioro i jeden pedzel na cala klatke.
        // Wczesniej PathEffect i Stroke powstawaly wewnatrz rysowania kazdego
        // odcinka kazdej serii — czyli nawet kilkaset obiektow na jedno odrysowanie.
        val dashFx = PathEffect.dashPathEffect(floatArrayOf(6.dp.toPx(), 4.dp.toPx()))
        val strokeSolid = Stroke(width = 2.dp.toPx())
        val strokeDash = Stroke(width = 2.dp.toPx(), pathEffect = dashFx)
        // [0.31.120] Serie regulatora: własny styl (SeriesDef.dash) — kreskowana (Kocioł wg reg.) / kropkowana (Oczekiwana),
        // cieńsze niż czujniki, żeby nie zasłaniały prawdziwej temperatury.
        val strokeRegDash = Stroke(width = 1.6.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(7.dp.toPx(), 5.dp.toPx())))
        val strokeRegDot = Stroke(width = 1.8.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(1.5.dp.toPx(), 3.5.dp.toPx())))
        val regMoveFx = PathEffect.dashPathEffect(floatArrayOf(3.dp.toPx(), 3.dp.toPx()))
        view.cat.forEach { s ->
            // [0.31.91] Pompa: linia schodkowa. Pozioma kreska na gorze
            // oznacza PRACE, na dole STOP. Bez zielonego wypelnienia.
            val vals = view.values[s.id] ?: return@forEach
            // [0.31.114] Mieszadlo: pracuje krotko (np. 30 s co 10 min), wiec zamiast
            // linii schodkowej rysujemy PIONOWA KRESKE w kazdej minucie z praca
            // (od dolu do poziomu MIXER_ON_LEVEL) — bez poziomej linii STOP.
            // Sasiednie minuty z praca lacza sie w jeden slupek.
            // [0.31.120] Ruchy regulatora zdarzeniowego (3.58.33, "zd_ruch"): pionowa kreskowana linia przez caly
            // wykres w minucie ruchu — widac, po ktorym ruchu krzywa kotla zawraca. Bez slupkow, bez linii STOP.
            if (s.ch == "reg_ruch") {
                val accent = hexColor(s.accent).copy(alpha = .8f)
                var lastX = Float.NEGATIVE_INFINITY
                clipRect(padLeft, padTop, w - padRight, padTop + plotH) {
                    view.rows.forEachIndexed { idx, r ->
                        val v = vals.getOrNull(idx) ?: return@forEachIndexed
                        if (!v.isFinite() || v < 50.0) return@forEachIndexed
                        val x = timeAxis.xOf(r.ts)
                        if (x - lastX < 1.5f) return@forEachIndexed   // dwa ruchy w tym samym pikselu = jedna kreska
                        lastX = x
                        drawLine(accent, Offset(x, padTop), Offset(x, padTop + plotH), 1.2.dp.toPx(), pathEffect = regMoveFx)
                        // [0.31.122] Trójkąt z kierunkiem: ▲ otwarcie (z pozycji serw rośnie), ▼ domknięcie; bez kierunku = jak dawniej (▲).
                        val dir = regMoveDirection(view.rows, idx)
                        val tri = Path()
                        val yBase = padTop + plotH - 8.dp.toPx()
                        val yTip = padTop + plotH - 1.dp.toPx()
                        if (dir < 0) {
                            tri.moveTo(x - 4.dp.toPx(), yBase); tri.lineTo(x + 4.dp.toPx(), yBase); tri.lineTo(x, yTip); tri.close()
                        } else {
                            tri.moveTo(x, yBase); tri.lineTo(x - 4.dp.toPx(), yTip); tri.lineTo(x + 4.dp.toPx(), yTip); tri.close()
                        }
                        drawPath(tri, accent)
                    }
                }
                return@forEach
            }
            if (s.ch == "mieszadlo") {
                val accent = hexColor(s.accent)
                val half = 1.25.dp.toPx()
                val yTop = pumpY(com.sterownikco.pro.core.MIXER_ON_LEVEL)
                val yBot = pumpY(0.0)
                var runX1 = Float.NaN
                var runX2 = Float.NaN
                var runLastTs = 0L
                fun flushRun() {
                    if (!runX1.isNaN()) {
                        clipRect(padLeft, padTop, w - padRight, padTop + plotH) {
                            drawRect(accent, topLeft = Offset(runX1 - half, yTop), size = Size(runX2 - runX1 + half * 2f, yBot - yTop))
                        }
                    }
                    runX1 = Float.NaN; runX2 = Float.NaN
                }
                view.rows.forEachIndexed { idx, r ->
                    val v = vals.getOrNull(idx)
                    val on = v != null && v.isFinite() && v >= 50.0
                    if (on) {
                        val x = timeAxis.xOf(r.ts)
                        // przerwa > 2 min (np. brak probki) rozdziela slupki
                        if (!runX1.isNaN() && r.ts - runLastTs > 150_000L) flushRun()
                        if (runX1.isNaN()) runX1 = x
                        runX2 = x
                        runLastTs = r.ts
                    } else if (!runX1.isNaN()) {
                        flushRun()
                    }
                }
                flushRun()
                return@forEach
            }
            // [0.31.47] Min/max dla trybu NORMALIZED liczone RAZ na serie, a nie dla
            // kazdej probki. Poprzednio vals.filterNotNull()+min()+max() stało
            // WEWNATRZ petli po wierszach — koszt rzedu n^2 (7 dni ~100 mln operacji
            // i 10 tys. alokacji list), czyli realne zawieszenie po wlaczeniu trybu.
            var normLo = 0.0
            var normHi = 100.0
            if (mode == "NORMALIZED") {
                var lo = Double.POSITIVE_INFINITY
                var hi = Double.NEGATIVE_INFINITY
                vals.forEach { v -> if (v != null && v.isFinite()) { if (v < lo) lo = v; if (v > hi) hi = v } }
                if (lo != Double.POSITIVE_INFINITY) { normLo = lo; normHi = hi }
            }
            val stride = if (view.rows.size > maxBuckets)
                (view.rows.size + maxBuckets - 1) / maxBuckets else 1
            var lastTs = 0L
            val segs = ArrayList<ArrayList<SegPoint>>()
            var cur = ArrayList<SegPoint>()
            var bCount = 0
            var bSim = false
            var minIdx = -1
            var minY = 0f
            var maxIdx = -1
            var maxY = 0f

            // [0.31.122] „Prognoza vs rzeczywistość”: Oczekiwana rysowana w chwili, KTÓREJ dotyczy (t + wyprzedzenie).
            val shiftMs = if (shiftActive && s.ch == "zd_pred") predShiftW * 60_000L else 0L
            fun dodajPunkt(i: Int, y: Float) {
                val row = view.rows[i]
                cur.add(SegPoint(timeAxis.xOf(row.ts + shiftMs), y, vals[i] ?: 0.0, row.ts, i, row.isSimulated(s.ch)))
            }

            fun zamknijKoszyk() {
                if (bCount == 0) return
                if (minIdx >= 0 && maxIdx >= 0) {
                    if (minIdx == maxIdx) {
                        dodajPunkt(minIdx, minY)
                    } else if (minIdx < maxIdx) {
                        dodajPunkt(minIdx, minY); dodajPunkt(maxIdx, maxY)
                    } else {
                        dodajPunkt(maxIdx, maxY); dodajPunkt(minIdx, minY)
                    }
                }
                bCount = 0; minIdx = -1; maxIdx = -1
            }

            fun zamknijOdcinek() {
                zamknijKoszyk()
                if (cur.isNotEmpty()) { segs.add(cur); cur = ArrayList() }
            }

            view.rows.forEachIndexed { idx, r ->
                val v = vals.getOrNull(idx)
                if (v != null && v.isFinite()) {
                    val y = when {
                        s.group == "pump" -> pumpY(v)
                        view.dual && s.group == view.secGroup ->
                            padTop + plotH * (1 - ((v - view.secMin) / max(1.0, view.secMax - view.secMin)).toFloat())
                        mode == "NORMALIZED" -> {
                            val nv = if (normHi > normLo) (v - normLo) / (normHi - normLo) else 0.5
                            padTop + plotH * (1 - nv.toFloat())
                        }
                        else -> padTop + plotH * (1 - ((v - view.min) / max(1e-9, view.max - view.min)).toFloat())
                    }
                    val sim = r.isSimulated(s.ch)
                    // Prognoza pogody jest godzinowa, telemetryczne serie są gęstsze.
                    // Nie rozrywaj linii meteo przy każdej kolejnej godzinie.
                    val maxGapMs = if (s.ch.startsWith("meteo_")) 3 * 3_600_000L else 360_000L
                    // Przerwa w danych zamyka odcinek (bez tego linia przecialaby luke).
                    if (lastTs != 0L && r.ts - lastTs > maxGapMs) zamknijOdcinek()
                    // Zmiana fizyczna/symulacja tez zamyka odcinek — inaczej kreskowanie
                    // zamalowaloby sie na calej dlugosci.
                    if (bCount > 0 && sim != bSim) zamknijOdcinek()
                    if (bCount == 0) { bSim = sim; minIdx = idx; minY = y; maxIdx = idx; maxY = y }
                    else {
                        if (y < minY) { minY = y; minIdx = idx }
                        if (y > maxY) { maxY = y; maxIdx = idx }
                    }
                    bCount++
                    lastTs = r.ts
                    if (bCount >= stride) zamknijKoszyk()
                } else if (!s.ch.startsWith("meteo_")) {
                    // W wykresie łączonym prognoza ma osobny wiersz godzinowy;
                    // pomiń wiersze telemetrii bez wartości meteo, nie przerywając linii.
                    zamknijOdcinek()
                    lastTs = 0L
                }
            }
            zamknijOdcinek()
            // Kolor serii liczony raz; pod wykresem celowo nie rysujemy wypełnienia.
            // Zostaje tylko czytelna kreska wykresu.
            val accent = hexColor(s.accent)
            segs.forEach { seg ->
                if (seg.isEmpty()) return@forEach
                fun drawStrokeRun(run: List<SegPoint>, isSimulated: Boolean) {
                    if (run.isEmpty()) return
                    val line = Path()
                    val useSteps = lineStyle == "STEPPED" || s.group == "pump"
                    if (useSteps || run.size < 3) {
                        run.forEachIndexed { i, p ->
                            if (i == 0) line.moveTo(p.x, p.y)
                            else {
                                if (useSteps) line.lineTo(p.x, run[i - 1].y)
                                line.lineTo(p.x, p.y)
                            }
                        }
                    } else {
                        line.moveTo(run[0].x, run[0].y)
                        for (i in 0 until run.size - 1) {
                            val p0 = run[if (i == 0) 0 else i - 1]
                            val p1 = run[i]
                            val p2 = run[i + 1]
                            val p3 = run[min(i + 2, run.size - 1)]
                            line.cubicTo(
                                p1.x + (p2.x - p0.x) / 6f, p1.y + (p2.y - p0.y) / 6f,
                                p2.x - (p3.x - p1.x) / 6f, p2.y - (p3.y - p1.y) / 6f,
                                p2.x, p2.y
                            )
                        }
                    }
                    // Only edges touching a simulated sample get the dashed style;
                    // genuine-to-genuine edges retain the series' ordinary stroke.
                    // [0.31.49] PathEffect i Stroke sa gotowe (patrz dashFx/strokeSolid
                    // wyzej) — tutaj tylko wybor, zero alokacji.
                    val style = when {
                        isSimulated -> strokeDash
                        s.dash == "dash" -> strokeRegDash
                        s.dash == "dot" -> strokeRegDot
                        else -> strokeSolid
                    }
                    // Catmull–Rom bezier tangents can overshoot the mapped y-range.
                    clipRect(padLeft, padTop, w - padRight, padTop + plotH) {
                        drawPath(line, accent, style = style)
                    }
                }

                if (seg.size > 1) {
                    // Group edges (not samples), so the transition edge is dashed
                    // while adjacent genuine sections stay continuous and solid.
                    var firstEdge = 0
                    while (firstEdge < seg.size - 1) {
                        val isSimulated = seg[firstEdge].simulated || seg[firstEdge + 1].simulated
                        var lastEdge = firstEdge
                        while (lastEdge + 1 < seg.size - 1 &&
                            (seg[lastEdge + 1].simulated || seg[lastEdge + 2].simulated) == isSimulated) {
                            lastEdge++
                        }
                        drawStrokeRun(seg.subList(firstEdge, lastEdge + 2), isSimulated)
                        firstEdge = lastEdge + 1
                    }
                } else {
                    // Keep an isolated simulated sample visible even without a line.
                    val point = seg.first()
                    clipRect(padLeft, padTop, w - padRight, padTop + plotH) {
                        if (point.simulated) {
                            drawCircle(Pal.CanvasBg, 3.5.dp.toPx(), center = Offset(point.x, point.y))
                            drawCircle(accent, 3.dp.toPx(), center = Offset(point.x, point.y),
                                style = Stroke(width = 1.5.dp.toPx(), pathEffect =
                                    PathEffect.dashPathEffect(floatArrayOf(2.dp.toPx(), 1.5.dp.toPx())))
                            )
                        } else {
                            drawCircle(accent, 3.dp.toPx(), center = Offset(point.x, point.y))
                        }
                    }
                }
            }
        }

        // [0.31.122] CELOWNIK — jedna strzałka: od ostatniej próbki (Tf, czyli to, z czego regulator liczy trend)
        // do prognozy za wyprzedzenie min. Kolor = werdykt względem pasma: zielony w paśmie, pomarańczowy za wysoko
        // (regulator domknie), niebieski za nisko (otworzy); bez pasma — kolor serii Oczekiwana.
        if (aimActive && lastRowForAim != null && view.max > view.min) {
            val tf = lastRowForAim.zd_tf!!; val pred = lastRowForAim.zd_pred!!
            fun yOf(v: Double) = padTop + plotH * (1 - ((v - view.min) / (view.max - view.min))).toFloat()
            val x1 = timeAxis.xOf(lastRowForAim.ts); val y1 = yOf(tf)
            val x2 = timeAxis.xOf(lastRowForAim.ts + regAimW * 60_000L); val y2 = yOf(pred)
            val predAccent = view.cat.firstOrNull { it.ch == "zd_pred" }?.let { hexColor(it.accent) } ?: Pal.Cyan
            val verdict = regBand?.let { b -> when { pred > b.second -> 1; pred < b.first -> -1; else -> 0 } }
            val col = when (verdict) { 0 -> Color(0xFF4ADE80); 1 -> Color(0xFFFB923C); -1 -> Color(0xFF38BDF8); else -> predAccent }
            clipRect(padLeft, padTop, w - padRight, padTop + plotH) {
                drawLine(col, Offset(x1, y1), Offset(x2, y2), 2.4.dp.toPx())
                val ang = kotlin.math.atan2(y2 - y1, x2 - x1)
                val sz = 9.dp.toPx()
                val head = Path()
                head.moveTo(x2, y2)
                head.lineTo(x2 - sz * kotlin.math.cos(ang - 0.45f), y2 - sz * kotlin.math.sin(ang - 0.45f))
                head.lineTo(x2 - sz * kotlin.math.cos(ang + 0.45f), y2 - sz * kotlin.math.sin(ang + 0.45f))
                head.close()
                drawPath(head, col)
                drawCircle(col, 3.5.dp.toPx(), center = Offset(x1, y1))
            }
            val valTxt = measure(String.format(java.util.Locale.US, "%.1f°", pred), TextStyle(fontSize = 9.5.sp, fontWeight = FontWeight.Bold, color = col))
            val above = y2 <= padTop + plotH / 2f
            val ty = if (above) y2 + 6.dp.toPx() else y2 - 6.dp.toPx() - valTxt.size.height
            drawText(valTxt, topLeft = Offset((x2 - valTxt.size.width - 2.dp.toPx()).coerceAtLeast(padLeft), ty.coerceIn(padTop, padTop + plotH - valTxt.size.height)))
            if (verdict != null) {
                // [0.31.123] Gdy serwa stoją na granicy zakresu, „→ otworzy / domknie” kłamie — regulator nie ma już czym.
                val cap = when (verdict) {
                    0 -> "celuje w pasmo — bez ruchu"
                    1 -> if (regRoom < 0) "celuje za wysoko — wszystko już domknięte" else "celuje za wysoko → domknie"
                    else -> if (regRoom > 0) "celuje za nisko — wszystko już otwarte (100 %)" else "celuje za nisko → otworzy"
                }
                val capTxt = measure(cap, TextStyle(fontSize = 7.5.sp, fontWeight = FontWeight.SemiBold, color = col))
                drawText(capTxt, topLeft = Offset(w - padRight - capTxt.size.width - 3.dp.toPx(), padTop + 12.dp.toPx()))
            }
        }

        // kursor z dymkiem (`chartCrosshairIdx`)
        run {
            val idx = crossIdx
            if (idx != null && idx >= 0 && idx < view.rows.size) {
                // Kursor stoi na CZASIE próbki — tak samo jak linia serii.
                val x = timeAxis.xOf(view.rows[idx].ts)
                clipRect(padLeft, padTop, w - padRight, padTop + plotH) {
                    drawLine(Pal.rgba(0, 212, 245, .7f), Offset(x, padTop), Offset(x, padTop + plotH), 1.2.dp.toPx(),
                        pathEffect = PathEffect.dashPathEffect(floatArrayOf(3.dp.toPx(), 3.dp.toPx())))
                    view.cat.forEach { s ->
                        val vals = view.values[s.id] ?: return@forEach
                        val v = vals.getOrNull(idx)
                        if (s.ch == "reg_ruch") return@forEach   // [0.31.120] znacznik ruchu nie ma punktu na osi
                        if (v != null && v.isFinite()) {
                            // [0.31.47] To samo co przy rysowaniu serii: min/max trybu
                            // NORMALIZED liczone raz, nie przy kazdym ruchu palca.
                            var cLo = 0.0
                            var cHi = 100.0
                            if (mode == "NORMALIZED") {
                                var lo = Double.POSITIVE_INFINITY
                                var hi = Double.NEGATIVE_INFINITY
                                vals.forEach { x -> if (x != null && x.isFinite()) { if (x < lo) lo = x; if (x > hi) hi = x } }
                                if (lo != Double.POSITIVE_INFINITY) { cLo = lo; cHi = hi }
                            }
                            val y = when {
                                s.group == "pump" -> pumpY(v)
                                view.dual && s.group == view.secGroup ->
                                    padTop + plotH * (1 - ((v - view.secMin) / max(1.0, view.secMax - view.secMin)).toFloat())
                                mode == "NORMALIZED" -> {
                                    val nv = if (cHi > cLo) (v - cLo) / (cHi - cLo) else 0.5
                                    padTop + plotH * (1 - nv.toFloat())
                                }
                                else -> padTop + plotH * (1 - ((v - view.min) / max(1e-9, view.max - view.min)).toFloat())
                            }
                            val xs = if (shiftActive && s.ch == "zd_pred") timeAxis.xOf(view.rows[idx].ts + predShiftW * 60_000L) else x
                            drawCircle(Color.White, 4.dp.toPx(), center = Offset(xs, y))
                            drawCircle(hexColor(s.accent), 3.dp.toPx(), center = Offset(xs, y))
                        }
                    }
                }
            }
        }
    }
}

/**
 * [v0.31.33 TIMELINE] Jedna geometria osi X dla rysowania, kursora i gestów.
 * Wcześniej wszystko liczyło się z numeru próbki (`idx / (n-1)`), więc każda
 * przerwa w transmisji „znikała": 10-minutowa dziura zajmowała tyle samo
 * miejsca co minuta, a etykiety kłamały (np. prawa krawędź 10:34, choć dane
 * sięgały 11:26). Teraz x = (czas próbki − czas pierwszej) / (czas ostatniej − …).
 */
internal class ChartTimeAxis(
    val t0: Long,
    val t1: Long,
    val padLeft: Float,
    val plotWidth: Float
) {
    /** Szerokość okna w ms; 1 przy zdegenerowanym czasie (jedna próbka/ten sam ts). */
    val spanMs: Long get() = (t1 - t0).coerceAtLeast(1L)
    val degenerate: Boolean get() = t1 <= t0

    fun xOfFraction(fraction: Double): Float {
        val f = fraction.coerceIn(0.0, 1.0)
        return padLeft + plotWidth * f.toFloat()
    }

    fun tsAtFraction(fraction: Double): Long =
        t0 + (spanMs * fraction.coerceIn(0.0, 1.0)).toLong()

    fun xOf(ts: Long): Float =
        xOfFraction((ts - t0).toDouble() / spanMs.toDouble())

    /** Znacznik czasu pod palcem (do etykiet i testów). */
    fun tsAtX(x: Float): Long {
        if (!plotWidth.isFinite() || plotWidth <= 0f) return t0
        return tsAtFraction(((x - padLeft) / plotWidth).toDouble())
    }
}

/**
 * [v0.31.33 TIMELINE] Najbliższa próbka pod palcem przy osi czasowej.
 * Gdy znaczniki są zdegenerowane (wszystkie równe), wracamy do starego
 * mapowania indeksowego — inaczej nie dałoby się nic wskazać.
 */
internal fun chartSampleIndexAtTimeX(
    x: Float,
    padLeft: Float,
    plotWidth: Float,
    rows: List<TelemPoint>
): Int? {
    if (rows.size < 2 || !plotWidth.isFinite() || plotWidth <= 0f || !x.isFinite()) return null
    val axis = ChartTimeAxis(rows.first().ts, rows.last().ts, padLeft, plotWidth)
    if (axis.degenerate) return chartSampleIndexAtX(x, padLeft, plotWidth, rows.size)
    val target = axis.tsAtX(x)
    // rows są posortowane rosnąco po ts — bisekcja na pierwszy znacznik >= target
    var lo = 0
    var hi = rows.size - 1
    while (lo < hi) {
        val mid = (lo + hi) / 2
        if (rows[mid].ts < target) lo = mid + 1 else hi = mid
    }
    val left = (lo - 1).coerceAtLeast(0)
    val right = lo
    val dLeft = kotlin.math.abs(rows[left].ts - target)
    val dRight = kotlin.math.abs(rows[right].ts - target)
    return if (dRight < dLeft) right else left
}

internal fun chartSampleIndexAtX(x: Float, padLeft: Float, plotWidth: Float, sampleCount: Int): Int? {
    if (sampleCount < 2 || !plotWidth.isFinite() || plotWidth <= 0f) return null
    val fraction = ((x - padLeft) / plotWidth).coerceIn(0f, 1f)
    return (fraction * (sampleCount - 1)).roundToInt()
}

/** Resolve a touch against elapsed time, so scrubbing follows the plotted timestamps. */
internal fun chartSampleIndexAtX(x: Float, padLeft: Float, plotWidth: Float, sortedTimestamps: List<Long>): Int? {
    if (sortedTimestamps.size < 2 || !plotWidth.isFinite() || plotWidth <= 0f) return null
    val fraction = ((x - padLeft) / plotWidth).coerceIn(0f, 1f)
    val startMs = sortedTimestamps.first()
    val endMs = sortedTimestamps.last()
    val spanMs = (endMs - startMs).coerceAtLeast(1L)
    val targetMs = startMs + (spanMs.toDouble() * fraction).roundToLong()
    return nearestChartTimestampIndex(sortedTimestamps, targetMs)
}

private class SegPoint(val x: Float, val y: Float, val v: Double, val ts: Long, val idx: Int, val simulated: Boolean)

/**
 * Labels the date only when it establishes context or crosses a calendar boundary:
 * full date at the first tick/month change, day number at day changes, time otherwise.
 */
fun fmtXLabel(ts: Long, spanMs: Long, previousTs: Long? = null): String {
    val calendar = java.util.Calendar.getInstance().apply { timeInMillis = ts }
    val previous = previousTs?.let { java.util.Calendar.getInstance().apply { timeInMillis = it } }
    fun p(value: Int) = if (value < 10) "0$value" else value.toString()

    val day = p(calendar.get(java.util.Calendar.DAY_OF_MONTH))
    val month = p(calendar.get(java.util.Calendar.MONTH) + 1)
    val year = calendar.get(java.util.Calendar.YEAR)
    val hour = p(calendar.get(java.util.Calendar.HOUR_OF_DAY))
    val minute = p(calendar.get(java.util.Calendar.MINUTE))

    val datePrefix = when {
        previous == null -> "$day.$month"
        previous != null && year != previous.get(java.util.Calendar.YEAR) -> "$day.$month.$year"
        previous != null && calendar.get(java.util.Calendar.MONTH) != previous.get(java.util.Calendar.MONTH) -> "$day.$month"
        previous != null && calendar.get(java.util.Calendar.DAY_OF_MONTH) != previous.get(java.util.Calendar.DAY_OF_MONTH) -> day
        else -> null
    }

    return when {
        // Przy krótkim, gęstym zakresie data jest już podana na etykietach
        // suwaka; na osi zostawiamy same godziny, bez sekund i ścisku.
        spanMs < 2 * 3_600_000L -> "$hour:$minute"
        spanMs < 48 * 3_600_000L -> listOfNotNull(datePrefix, "$hour:$minute").joinToString(" ")
        datePrefix != null -> datePrefix
        else -> "$hour:$minute"
    }
}
