package com.sterownikco.pro.ui.chart

/** Pozycje etykiet w pikselach, obliczone na podstawie rzeczywistej szerokości tekstu. */
internal data class ChartXLabel(val timestamp: Long, val text: String, val left: Float, val width: Float)

internal fun layoutChartXLabels(
    timestamps: List<Long>,
    spanMs: Long,
    left: Float,
    right: Float,
    gap: Float,
    measureWidth: (String) -> Float
): List<ChartXLabel> {
    if (timestamps.isEmpty() || right <= left) return emptyList()
    val result = mutableListOf<ChartXLabel>()
    for (index in timestamps.indices) {
        val ts = timestamps[index]
        val fraction = if (timestamps.size == 1) 0f else index.toFloat() / timestamps.lastIndex
        val x = left + (right - left) * fraction
        val lastTick = index == timestamps.lastIndex && index > 0
        while (true) {
            val text = fmtXLabel(ts, spanMs, result.lastOrNull()?.timestamp)
            val width = measureWidth(text)
            if (width > right - left) break
            val labelLeft = (x - width / 2f).coerceIn(left, right - width)
            val previous = result.lastOrNull()
            if (previous == null || labelLeft >= previous.left + previous.width + gap) {
                result.add(ChartXLabel(ts, text, labelLeft, width))
                break
            }
            // Ostatnia etykieta ma pierwszeństwo przed pośrednimi. Po usunięciu
            // przelicz jej datę względem faktycznie widocznego poprzednika.
            if (lastTick && result.size > 1) result.removeAt(result.lastIndex) else break
        }
    }
    return result
}
