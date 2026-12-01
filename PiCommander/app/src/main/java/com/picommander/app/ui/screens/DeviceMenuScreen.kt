package com.picommander.app.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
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
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.IconCircle
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Pill
import com.picommander.app.ui.Screen

/** Menu funkcji urządzenia — układ jak w RaspController (lista pozycji z ikonami). */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DeviceMenuScreen(model: AppModel) {
    val d = model.current

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text(d?.name ?: "?", fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    TextButton(onClick = { model.screen = Screen.LIST }) {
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
                    .verticalScroll(rememberScrollState())
                    .padding(horizontal = 14.dp)
            ) {
                if (d != null) {
                    Row(
                        Modifier.fillMaxWidth().padding(bottom = 8.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        IconCircle(com.picommander.app.core.Device.emoji(d.type), size = 36)
                        Spacer(Modifier.width(10.dp))
                        Column {
                            Text(
                                "${d.user}@${d.host}:${d.port}",
                                color = Pal.textDim,
                                fontSize = 12.sp
                            )
                            Pill(d.type)
                        }
                    }
                }

                val isEsp = d != null && d.isEsp()
                val hasHttp = d != null && d.effHttpPort() > 0

                if (hasHttp) {
                    MenuItem("\uD83C\uDF10", "Panel WWW i terminal", "Strona urządzenia + terminal :8080 (skróty u góry)") {
                        model.screen = Screen.WEB
                    }
                    MenuItem("\uD83D\uDCF4", "Status urządzenia", "Odczyt /api/status: czujniki, stan, wersje") {
                        model.screen = Screen.STATUS
                    }
                }
                if (!isEsp) {
                    MenuItem("\uD83D\uDDA5\uFE0F", "Powłoka SSH", "Wykonuj komendy na urządzeniu") {
                        model.screen = Screen.TERMINAL
                    }
                    MenuItem("\uD83D\uDCC1", "Menedżer plików", "Przeglądaj, edytuj, wgrywaj i pobieraj pliki") {
                        model.filesPath = ""
                        model.files.clear()
                        model.screen = Screen.FILES
                        model.refreshFiles()
                    }
                }
                MenuItem("\u26A1", "Polecenia niestandardowe",
                    if (isEsp) "Szybkie żądania HTTP jednym dotknięciem"
                    else "Szybkie komendy jednym dotknięciem") {
                    model.screen = Screen.QUICK
                }
                if (!isEsp) {
                    MenuItem("\u2139\uFE0F", "Informacje o urządzeniu", "System, uptime, architektura") {
                        model.screen = Screen.INFO
                    }
                    MenuItem("\uD83D\uDCCA", "Monitorowanie", "Obciążenie, RAM, dysk") {
                        model.screen = Screen.MONITOR
                    }
                    MenuItem("\uD83D\uDCCB", "Lista procesów", "Co działa na urządzeniu") {
                        model.screen = Screen.PROCS
                    }
                }
                MenuItem("✏️", "Edytuj urządzenie", "Dane połączenia, hasło, notatki") {
                    model.editing = d
                    model.screen = Screen.ADD
                }
                if (!isEsp) {
                    MenuItem("⚡", "Wake-on-LAN", "Wybudź urządzenie magicznym pakietem") {
                        if (d != null) model.sendWol(d)
                    }
                }
                MenuItem("\uD83D\uDD0D", "Test połączenia", "Sprawdź, czy urządzenie odpowiada") {
                    if (d != null) model.testDevice(d)
                }
                MenuItem("\uD83D\uDDD1\uFE0F", "Usuń urządzenie", "Usuń z listy", danger = true) {
                    if (d != null) model.removeDevice(d)
                    model.screen = Screen.LIST
                }
            }
        }
    }
}

@Composable
private fun MenuItem(
    emoji: String,
    title: String,
    subtitle: String,
    danger: Boolean = false,
    onClick: () -> Unit
) {
    Card(
        colors = CardDefaults.cardColors(containerColor = Pal.surface),
        shape = RoundedCornerShape(14.dp),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp)
            .clickable(onClick = onClick)
    ) {
        Row(
            Modifier.fillMaxWidth().padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconCircle(emoji, if (danger) Pal.err else Pal.accent, size = 38)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(
                    title,
                    color = if (danger) Pal.err else Pal.text,
                    fontSize = 15.sp,
                    fontWeight = FontWeight.Medium
                )
                Text(subtitle, color = Pal.textDim, fontSize = 11.sp)
            }
            Text("›", color = Pal.textDim, fontSize = 22.sp)
        }
    }
}
