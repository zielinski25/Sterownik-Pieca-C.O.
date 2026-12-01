package com.picommander.app.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.EmptyState
import com.picommander.app.ui.IconCircle
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Screen

/** Szybkie komendy urządzenia — dotknij, żeby wykonać (wynik w terminalu). */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QuickCommandsScreen(model: AppModel) {
    val d = model.current

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text("Polecenia niestandardowe", fontWeight = FontWeight.Bold) },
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
        PiBackground {
            Column(
                Modifier
                    .padding(pad)
                    .fillMaxSize()
                    .padding(horizontal = 16.dp)
            ) {
                val cmds = d?.quickCmds ?: emptyList()
                if (d != null && d.isEsp()) {
                    Row(
                        Modifier.fillMaxWidth().padding(top = 10.dp, bottom = 2.dp),
                        horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp)
                    ) {
                        com.picommander.app.ui.GradientButton(
                            text = "＋ szablony: RYBY",
                            onClick = { model.addQuickTemplates(d, SZABLONY_RYBY) },
                            modifier = Modifier.weight(1f),
                            fontSize = 11
                        )
                        com.picommander.app.ui.GradientButton(
                            text = "＋ szablony: CENTRALA",
                            onClick = { model.addQuickTemplates(d, SZABLONY_CENTRALA) },
                            modifier = Modifier.weight(1f),
                            fontSize = 11
                        )
                    }
                }
                if (cmds.isEmpty()) {
                    EmptyState(
                        emoji = "⚡",
                        title = "Brak szybkich komend",
                        subtitle = "Dodaj je w „Edytuj urządzenie → Szybkie komendy”\n(po jednej w linii)."
                    )
                } else {
                    LazyColumn(
                        verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp),
                        modifier = Modifier.fillMaxSize().padding(top = 8.dp)
                    ) {
                        items(cmds) { cmd ->
                            Card(
                                colors = CardDefaults.cardColors(containerColor = Pal.surface),
                                shape = RoundedCornerShape(14.dp),
                                elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        model.runCommand(cmd)
                                        model.screen = Screen.TERMINAL
                                    }
                            ) {
                                Row(
                                    Modifier.fillMaxWidth().padding(12.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    IconCircle("▶", size = 34)
                                    Spacer(Modifier.width(12.dp))
                                    Text(
                                        cmd,
                                        color = Pal.text,
                                        fontSize = 13.sp,
                                        fontFamily = FontFamily.Monospace
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

/** Gotowe żądania dla ryb (Ryby_LED): /api/quick/* — jedno dotknięcie = akcja. */
private val SZABLONY_RYBY = listOf(
    "/api/status",
    "/api/quick/led_off",
    "/api/quick/led_test",
    "/api/quick/pump_on",
    "/api/quick/pump_off",
    "/api/quick/camera_on",
    "/api/quick/camera_off",
    "/api/quick/restart"
)

/** Gotowe żądania dla centrali pieca: status, historia, pompa, serwo. */
private val SZABLONY_CENTRALA = listOf(
    "/api/status",
    "/api/history",
    "/api/history/long",
    "/api/solar-archive",
    "/api/pompa-manual?stan=ON",
    "/api/pompa-manual?stan=auto",
    "/api/servo-manual?stan=auto",
    "/api/wifi/list"
)
