package com.picommander.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Mała plakietka statusu/typu. */
@Composable
fun Pill(text: String, color: Color = Pal.accent) {
    Box(
        modifier = Modifier
            .background(color.copy(alpha = 0.15f), RoundedCornerShape(50))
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
        fontSize = 12.sp,
        fontWeight = FontWeight.Bold,
        modifier = Modifier.padding(top = 12.dp, bottom = 4.dp)
    )
}

/** Tekst monospace (terminal, pliki). */
@Composable
fun MonoText(text: String, size: Int = 13) {
    Text(
        text,
        color = Pal.text,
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
