package com.picommander.app.ui.screens

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.GradientButton
import com.picommander.app.ui.MonoText
import com.picommander.app.ui.Pal
import com.picommander.app.ui.Screen

/** Powłoka SSH (exec) — z paskiem klawiszy u dołu jak w RaspController. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TerminalScreen(model: AppModel) {
    val d = model.current
    val clipboard = LocalClipboardManager.current
    var cmd by remember { mutableStateOf("") }
    var histIdx by remember { mutableStateOf(-1) }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        (if (d != null && d.isEsp()) "Polecenia HTTP — " else "Powłoka SSH — ") +
                                (d?.name ?: "?"),
                        fontWeight = FontWeight.Bold,
                        fontSize = 18.sp,
                        maxLines = 1
                    )
                },
                navigationIcon = {
                    TextButton(onClick = { model.screen = Screen.MENU }) {
                        Text("←", fontSize = 18.sp, color = Pal.accent)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = Pal.bg,
                    titleContentColor = Pal.text
                )
            )
        }
    ) { pad ->
        Column(
            Modifier
                .padding(pad)
                .fillMaxSize()
                .padding(horizontal = 12.dp)
        ) {
            Text(
                if (d != null && d.isEsp()) {
                    "HTTP → ${d.host}:${d.effHttpPort().coerceAtLeast(80)}"
                } else {
                    "${d?.user ?: ""}@${d?.host ?: ""}:${d?.port ?: 0}"
                },
                color = Pal.textDim,
                fontSize = 12.sp
            )

            // Szybkie komendy urządzenia
            if (d != null && d.quickCmds.isNotEmpty()) {
                Row(
                    Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    d.quickCmds.forEach { q ->
                        TextButton(
                            onClick = {
                                cmd = q
                                model.runCommand(q)
                            },
                            contentPadding = PaddingValues(horizontal = 8.dp, vertical = 2.dp)
                        ) {
                            Text("▶ $q", fontSize = 11.sp, color = Pal.accent, maxLines = 1)
                        }
                    }
                }
            }

            // Główne przyciski: wklej ze schowka / kopiuj odpowiedź / wyczyść
            Row(
                Modifier.fillMaxWidth().padding(top = 2.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                GradientButton(
                    text = "📋 WKLEJ",
                    onClick = {
                        val clip = clipboard.getText()?.text?.trim()
                        if (clip.isNullOrEmpty()) {
                            model.toast = "Schowek jest pusty"
                        } else {
                            cmd = clip
                            model.runCommand(clip)
                        }
                    },
                    fontSize = 12,
                    modifier = Modifier.weight(1f)
                )
                GradientButton(
                    text = "📄 KOPIUJ",
                    onClick = {
                        if (model.lastAnswer.isBlank()) {
                            model.toast = "Brak odpowiedzi do skopiowania"
                        } else {
                            clipboard.setText(AnnotatedString(model.lastAnswer))
                            model.termOut = ""
                            model.lastAnswer = ""
                            model.toast = "Skopiowano odpowiedź i wyczyszczono"
                        }
                    },
                    fontSize = 12,
                    modifier = Modifier.weight(1f)
                )
                OutlinedButton(
                    onClick = {
                        model.termOut = ""
                        model.lastAnswer = ""
                        model.toast = "Wyczyszczono terminal"
                    },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp)
                ) { Text("🧹 WYCZYŚĆ", fontSize = 12.sp) }
            }

            // Linia polecenia — bez okienka wpisywania (WKLEJ wykonuje od razu)
            Row(
                Modifier.fillMaxWidth().padding(vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Text(
                    "▸ " + cmd.ifBlank { "(WKLEJ wykonuje komendę od razu)" },
                    color = if (cmd.isBlank()) Pal.textDim else Pal.text,
                    fontSize = 12.sp,
                    fontFamily = FontFamily.Monospace,
                    maxLines = 2,
                    modifier = Modifier.weight(1f)
                )
                if (cmd.isNotBlank() && !model.termBusy) {
                    GradientButton(
                        text = "▶",
                        onClick = { model.runCommand(cmd) },
                        fontSize = 14
                    )
                }
            }

            HorizontalDivider(color = Pal.surface2)

            SelectionContainer {
                Column(
                    Modifier
                        .weight(1f)
                        .fillMaxWidth()
                        .verticalScroll(rememberScrollState())
                        .padding(top = 6.dp)
                ) {
                    MonoText(model.termOut)
                }
            }

            // Pasek klawiszy
            HorizontalDivider(color = Pal.surface2)
            Row(
                Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(vertical = 4.dp),
                horizontalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                KeyBtn("↑") {
                    if (model.termHistory.isNotEmpty()) {
                        histIdx = (histIdx + 1).coerceAtMost(model.termHistory.size - 1)
                        cmd = model.termHistory[histIdx]
                    }
                }
                KeyBtn("↓") {
                    if (histIdx > 0) {
                        histIdx--
                        cmd = model.termHistory[histIdx]
                    } else {
                        histIdx = -1
                        cmd = ""
                    }
                }
                KeyBtn("~") { cmd += "~" }
                KeyBtn("/") { cmd += "/" }
                KeyBtn("|") { cmd += "|" }
                KeyBtn("-") { cmd += "-" }
                KeyBtn(">") { cmd += ">" }
                KeyBtn("&") { cmd += "&" }
                KeyBtn(";") { cmd += ";" }
                KeyBtn("\"") { cmd += "\"" }
                KeyBtn("TAB") { cmd += "  " }
                KeyBtn("⌫") { if (cmd.isNotEmpty()) cmd = cmd.dropLast(1) }
                KeyBtn("CZYŚĆ") { cmd = "" }
            }
            Spacer(Modifier.width(4.dp))
        }
    }
}

@Composable
private fun KeyBtn(label: String, onClick: () -> Unit) {
    TextButton(
        onClick = onClick,
        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 2.dp)
    ) {
        Text(label, fontSize = 12.sp, color = Pal.accent, fontWeight = FontWeight.Bold)
    }
}
