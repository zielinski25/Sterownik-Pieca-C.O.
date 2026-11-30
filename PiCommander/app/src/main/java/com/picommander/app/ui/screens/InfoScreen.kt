package com.picommander.app.ui.screens

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.CmdParse
import com.picommander.app.core.Shell
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Screen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun InfoScreen(model: AppModel) {
    val d = model.current
    var out by remember { mutableStateOf("Łączę z urządzeniem…") }
    var loaded by remember { mutableStateOf(false) }

    LaunchedEffect(Unit) {
        if (d != null && !loaded) {
            loaded = true
            model.execOn(d, Shell.INFO) { out = it }
        }
    }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text("Informacje o urządzeniu", fontWeight = FontWeight.Bold) },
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
                    .verticalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp)
            ) {
                Text(
                    d?.name ?: "?",
                    color = Pal.accent,
                    fontSize = 18.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.padding(vertical = 8.dp)
                )
                HorizontalDivider(color = Pal.surface2)

                InfoRow("Nazwa hosta:", CmdParse.pick(out, "HOST"))
                InfoRow("System:", CmdParse.pick(out, "OS"))
                InfoRow("Jądro:", CmdParse.pick(out, "UNAME"))
                InfoRow("Architektura:", CmdParse.pick(out, "ARCH"))
                InfoRow("Czas pracy:", CmdParse.pick(out, "UPTIME"))
                InfoRow("Użytkownicy:", CmdParse.pick(out, "USERS"))

                Spacer(Modifier.height(12.dp))
                if (out.startsWith("BŁĄD")) {
                    Text(out, color = Pal.err, fontSize = 12.sp)
                }
                Text(
                    "Działa z każdym Linuksem/SSH — nie tylko Raspbian.",
                    color = Pal.textDim,
                    fontSize = 11.sp,
                    modifier = Modifier.padding(top = 8.dp)
                )
                TextButton(onClick = {
                    out = "Odświeżam…"
                    if (d != null) model.execOn(d, Shell.INFO) { out = it }
                }) { Text("ODŚWIEŻ", color = Pal.accent) }
            }
        }
    }
}

@Composable
private fun InfoRow(label: String, value: String) {
    Row(Modifier.fillMaxWidth().padding(vertical = 8.dp)) {
        Text(
            label,
            color = Pal.textDim,
            fontSize = 13.sp,
            modifier = Modifier.width(130.dp)
        )
        Text(
            value,
            color = Pal.text,
            fontSize = 13.sp,
            modifier = Modifier.weight(1f)
        )
    }
}
