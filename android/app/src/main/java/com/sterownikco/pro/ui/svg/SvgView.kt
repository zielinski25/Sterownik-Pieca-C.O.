package com.sterownikco.pro.ui.svg

import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalView

/* ══════════════════════════════════════════════════════════════════════════
   Odpowiednik wstrzykiwania <svg> do <div class="illu"> w Piec.html:
   komponent rysuje mark-up SVG (już sparsowany i zakejlowany) na Canvasie,
   a mapa animacji zastępuje CSS @keyframes. Rysowanie jest ograniczone do
   widocznych ilustracji i 30 klatek/s, żeby przewijanie nie walczyło z animacją.
   ══════════════════════════════════════════════════════════════════════════ */

private const val ANIMATION_FRAME_NS = 33_333_333L // około 30 FPS

@Composable
fun SvgView(
    src: String?,
    modifier: Modifier = Modifier,
    tint: Color = Color.Unspecified,
    animated: Boolean = true,
    animFor: (Float) -> Map<String, Anim> = { NO_ANIM }
) {
    if (src.isNullOrEmpty()) return
    val parsed = remember(src) { Svg.parse(src) }
    val hostView = LocalView.current
    var inViewport by remember { mutableStateOf(true) }
    var clock by remember { mutableFloatStateOf(0f) }

    val viewportAwareModifier = modifier.onGloballyPositioned { coordinates ->
        val bounds = coordinates.boundsInWindow()
        val viewWidth = hostView.width.toFloat()
        val viewHeight = hostView.height.toFloat()
        if (viewWidth > 0f && viewHeight > 0f) {
            val visible = bounds.right > 0f && bounds.left < viewWidth &&
                bounds.bottom > 0f && bounds.top < viewHeight
            if (visible != inViewport) inViewport = visible
        }
    }

    LaunchedEffect(parsed, animated, inViewport) {
        if (!animated || !inViewport) return@LaunchedEffect
        val start = withFrameNanos { it }
        var lastUpdate = start
        while (true) {
            val now = withFrameNanos { it }
            if (now - lastUpdate >= ANIMATION_FRAME_NS) {
                clock = (now - start) / 1_000_000_000f
                lastUpdate = now
            }
        }
    }

    Canvas(viewportAwareModifier) {
        val anim = if (animated) animFor(clock) else NO_ANIM
        drawSvg(parsed, anim = anim, currentColor = tint)
    }
}
