package com.picommander.app.ui.screens

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.OutlinedTextField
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.MonoText
import com.picommander.app.ui.Pal
import com.picommander.app.ui.Screen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TerminalScreen(model: AppModel) {
    val d = model.current
    var cmd by remember { mutableStateOf("") }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        "Terminal — ${d?.name ?: "?"}",
                        fontWeight = FontWeight.Bold
                    )
                },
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
        Column(
            Modifier
                .padding(pad)
                .fillMaxSize()
                .padding(horizontal = 12.dp)
        ) {
            Text(
                "${d?.user ?: ""}@${d?.host ?: ""}:${d?.port ?: 0}",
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
                            onClick = { cmd = q },
                            contentPadding = PaddingValues(horizontal = 8.dp, vertical = 2.dp)
                        ) {
                            Text(q, fontSize = 11.sp, color = Pal.accent, maxLines = 1)
                        }
                    }
                }
            }

            // Historia
            if (model.termHistory.isNotEmpty()) {
                Row(
                    Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    model.termHistory.take(5).forEach { h ->
                        TextButton(
                            onClick = { cmd = h },
                            contentPadding = PaddingValues(horizontal = 8.dp, vertical = 2.dp)
                        ) {
                            Text("↺ ${h.take(18)}", fontSize = 10.sp, color = Pal.textDim, maxLines = 1)
                        }
                    }
                }
            }

            Row(
                Modifier.fillMaxWidth().padding(vertical = 6.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                OutlinedTextField(
                    value = cmd,
                    onValueChange = { cmd = it },
                    label = { Text("Komenda") },
                    singleLine = true,
                    modifier = Modifier.weight(1f)
                )
                Button(
                    onClick = { model.runCommand(cmd) },
                    enabled = !model.termBusy && cmd.isNotBlank()
                ) {
                    Text(if (model.termBusy) "…" else "WYKONAJ", fontSize = 12.sp)
                }
            }

            SelectionContainer {
                Column(
                    Modifier
                        .fillMaxSize()
                        .verticalScroll(rememberScrollState())
                ) {
                    MonoText(model.termOut)
                }
            }
        }
    }
}
