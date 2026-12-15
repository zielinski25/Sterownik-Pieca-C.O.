package com.sterownikco.pro.ui.svg

import android.graphics.Paint
import android.graphics.Typeface
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path

/* ══════════════════════════════════════════════════════════════════════════
   Model drzewa SVG — grafika przeniesiona 1:1 z Piec.html (obiekt ILU.*).
   Panel HTML buduje ilustracje kafelków, hero kocioł+bojler, pogodę i ikony
   jako gotowe mark-upy SVG; natywna aplikacja parsuje TE SAME mark-upy.
   ══════════════════════════════════════════════════════════════════════════ */

class SvgNode(
    val tag: String,
    val attrs: Map<String, String>,
    val children: List<SvgNode>,
    val text: String
) {
    fun attr(name: String): String? = attrs[name]?.takeIf { it.isNotEmpty() }

    fun num(name: String, def: Float = Float.NaN): Float = attr(name)?.toFloatOrNull() ?: def

    val classes: List<String> by lazy(LazyThreadSafetyMode.NONE) {
        attr("class")?.split(' ')?.filter { it.isNotBlank() } ?: emptyList()
    }

    /* ── Poniższe pola są liczone RAZ na węzeł, nie raz na klatkę animacji.
       Wcześniej renderer co klatkę dzielił `class`/`style`, parsował `d` ścieżki
       i tworzył Paint dla każdego tekstu — przy 30 kl./s i kilkudziesięciu
       kształtach dawało to setki alokacji na sekundę (przycinanie, GC). ── */

    /** Właściwości atrybutu `style` sparsowane do mapy. */
    internal val styleProps: Map<String, String> by lazy(LazyThreadSafetyMode.NONE) {
        val raw = attr("style") ?: return@lazy emptyMap()
        val out = HashMap<String, String>(6)
        for (part in raw.split(';')) {
            val p = part.trim()
            if (p.isEmpty()) continue
            val i = p.indexOf(':')
            if (i > 0) out[p.substring(0, i).trim()] = p.substring(i + 1).trim()
        }
        out
    }

    /** Cache `stroke-dasharray` — bez ponownego dzielenia i Regex co klatkę. */
    internal val dashArray: FloatArray? by lazy(LazyThreadSafetyMode.NONE) {
        val d = attr("stroke-dasharray")?.trim() ?: return@lazy null
        if (d == "none") return@lazy null
        val nums = d.split(Regex("[\\s,]+")).mapNotNull { it.toFloatOrNull() }.filter { it > 0f }
        if (nums.isEmpty()) null
        else if (nums.size % 2 == 1) (nums + nums).toFloatArray() else nums.toFloatArray()
    }

    /** Ścieżka kształtu budowana raz; animacja tylko ją rysuje. */
    internal val path: Path? by lazy(LazyThreadSafetyMode.NONE) { buildShapePath(this) }

    /** Statyczne transformacje (`transform` + `style:transform`) — raz na węzeł. */
    internal val transformOps: List<Array<String>> by lazy(LazyThreadSafetyMode.NONE) {
        parseTransform(attr("transform")) + parseTransform(styleProps["transform"])
    }

    /** `transform-origin` z atrybutu style (albo 0,0, gdy go nie ma). */
    internal val animOrigin: Offset by lazy(LazyThreadSafetyMode.NONE) {
        parseOrigin(styleProps["transform-origin"])
    }

    /** Współdzielony Paint tekstu — ustawienia czcionki zależą tylko od węzła. */
    internal val textPaint: Paint by lazy(LazyThreadSafetyMode.NONE) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        val fs = num("font-size", 8f).let { if (it.isNaN()) 8f else it }
        p.textSize = fs
        val weight = attr("font-weight")?.toIntOrNull() ?: 400
        p.typeface = if (weight >= 600) Typeface.create(Typeface.DEFAULT, Typeface.BOLD) else Typeface.DEFAULT
        val ls = num("letter-spacing", 0f)
        if (!ls.isNaN() && ls > 0f) p.letterSpacing = ls / p.textSize
        p
    }
}

/** Gradient z <defs> — współrzędne w jednostkach bbox (0..1). */
class SvgGrad(
    val radial: Boolean,
    val x1: Float, val y1: Float, val x2: Float, val y2: Float,
    val cx: Float, val cy: Float, val r: Float,
    val stops: List<Pair<Float, Color>>
)

class ParsedSvg(
    val vb: Rect,
    val root: List<SvgNode>,
    val grads: Map<String, SvgGrad>,
    val clips: Map<String, List<SvgNode>>
)

/** Animacja warstwy (odpowiednik @keyframes): obrót, skala, przesunięcie, alpha, offset kreskowania. */
data class Anim(
    val rotDeg: Float = 0f,
    val pivotX: Float = 0f,
    val pivotY: Float = 0f,
    val sx: Float = 1f,
    val sy: Float = 1f,
    val dx: Float = 0f,
    val dy: Float = 0f,
    val alpha: Float = 1f,
    val dashOffset: Float = 0f,
    val hidden: Boolean = false
)

val NO_ANIM: Map<String, Anim> = emptyMap()
