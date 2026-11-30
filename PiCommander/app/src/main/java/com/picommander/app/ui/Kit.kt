package com.picommander.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Paleta PiCommander 0.3.0 — jasny układ jak RaspController: biel + teal. */
object Pal {
    val bg = Color(0xFFF3F6F8)
    val bgTop = Color(0xFFFFFFFF)
    val surface = Color(0xFFFFFFFF)
    val surface2 = Color(0xFFE9F0F3)
    val accent = Color(0xFF0FA3B1)
    val accent2 = Color(0xFF14B8C4)
    val text = Color(0xFF222B36)
    val textDim = Color(0xFF6B7A8C)
    val ok = Color(0xFF2BB673)
    val err = Color(0xFFE05252)
    val warn = Color(0xFFF2A93B)
}

private val Scheme = androidx.compose.material3.lightColorScheme(
    primary = Pal.accent,
    onPrimary = Color.White,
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
    androidx.compose.material3.MaterialTheme(colorScheme = Scheme, content = content)
}

/** Tło ekranu: delikatny gradient bieli. */
@Composable
fun PiBackground(content: @Composable () -> Unit) {
    Box(
        Modifier
            .fillMaxSize()
            .background(Brush.verticalGradient(listOf(Pal.bgTop, Pal.bg)))
    ) {
        content()
    }
}

/** Przycisk główny — gradient teal, biały tekst (jak „TEST POŁĄCZENIA" w RaspController). */
@Composable
fun GradientButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    fontSize: Int = 12
) {
    Box(
        modifier = modifier
            .background(
                Brush.horizontalGradient(listOf(Pal.accent, Pal.accent2)),
                RoundedCornerShape(50)
            )
            .clickable(onClick = onClick)
            .padding(vertical = 12.dp, horizontal = 14.dp),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text,
            color = Color.White,
            fontSize = fontSize.sp,
            fontWeight = FontWeight.Bold,
            maxLines = 1
        )
    }
}

/** Okrągła ikona-emoji w kolorowym kółku. */
@Composable
fun IconCircle(emoji: String, color: Color = Pal.accent, size: Int = 42) {
    Box(
        modifier = Modifier
            .size(size.dp)
            .background(color.copy(alpha = 0.12f), RoundedCornerShape(50)),
        contentAlignment = Alignment.Center
    ) {
        Text(emoji, fontSize = (size / 2).sp)
    }
}

/** Kropka statusu online/offline (jak w RaspController). */
@Composable
fun Dot(online: Boolean, size: Int = 10) {
    Box(
        Modifier
            .size(size.dp)
            .background(if (online) Pal.ok else Pal.err, RoundedCornerShape(50))
    )
}

/** Pusty stan ekranu — duża ikona + tytuł + opis. */
@Composable
fun EmptyState(emoji: String, title: String, subtitle: String) {
    Column(
        Modifier.fillMaxWidth().padding(top = 40.dp, start = 24.dp, end = 24.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(emoji, fontSize = 56.sp)
        Text(
            title,
            color = Pal.text,
            fontSize = 18.sp,
            fontWeight = FontWeight.Bold,
            textAlign = TextAlign.Center,
            modifier = Modifier.padding(top = 12.dp)
        )
        Text(
            subtitle,
            color = Pal.textDim,
            fontSize = 13.sp,
            textAlign = TextAlign.Center,
            modifier = Modifier.padding(top = 6.dp)
        )
    }
}

/** Mała plakietka statusu/typu. */
@Composable
fun Pill(text: String, color: Color = Pal.accent) {
    Box(
        modifier = Modifier
            .background(color.copy(alpha = 0.12f), RoundedCornerShape(50))
            .padding(horizontal = 8.dp, vertical = 2.dp)
    ) {
        Text(text, color = color, fontSize = 11.sp, fontWeight = FontWeight.Medium)
    }
}

/** Nagłówek sekcji. */
@Composable
fun SectionHeader(text: String) {
    Text(
        text,
        color = Pal.textDim,
        fontSize = 13.sp,
        fontWeight = FontWeight.Bold,
        modifier = Modifier.padding(top = 12.dp, bottom = 4.dp)
    )
}

/** Tekst monospace (terminal, pliki). */
@Composable
fun MonoText(text: String, size: Int = 13, color: Color = Pal.text) {
    Text(
        text,
        color = color,
        fontSize = size.sp,
        fontFamily = FontFamily.Monospace,
        modifier = Modifier.fillMaxWidth()
    )
}

/** Prosty pasek opisu nad listą. */
@Composable
fun Note(text: String) {
    Column(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
        Text(text, color = Pal.textDim, fontSize = 12.sp)
    }
}
