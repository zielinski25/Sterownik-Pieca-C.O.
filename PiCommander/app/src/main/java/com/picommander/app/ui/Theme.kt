package com.picommander.app.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

/** Paleta PiCommander — ciemny granat + cyjan (styl z projektu pieca). */
object Pal {
    val bg = Color(0xFF0B1220)
    val surface = Color(0xFF121B2E)
    val surface2 = Color(0xFF1A2740)
    val accent = Color(0xFF22D3EE)
    val text = Color(0xFFE6EDF7)
    val textDim = Color(0xFF94A3B8)
    val ok = Color(0xFF34D399)
    val err = Color(0xFFF87171)
    val warn = Color(0xFFFBBF24)
}

private val Scheme = darkColorScheme(
    primary = Pal.accent,
    onPrimary = Pal.bg,
    background = Pal.bg,
    onBackground = Pal.text,
    surface = Pal.surface,
    onSurface = Pal.text,
    surfaceVariant = Pal.surface2,
    onSurfaceVariant = Pal.textDim,
    error = Pal.err
)

@Composable
fun PiTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = Scheme, content = content)
}
