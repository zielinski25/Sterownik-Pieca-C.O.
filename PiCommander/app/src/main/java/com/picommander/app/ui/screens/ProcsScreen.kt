package com.picommander.app.ui.screens

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.ExperimentalMaterial3Api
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
import com.picommander.app.core.Shell
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.MonoText
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Screen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProcsScreen(model: AppModel) {
    val d = model.current
    var out by remember { mutableStateOf("Pobieram listę procesów…") }
    var loaded by remember { mutableStateOf(false) }

    LaunchedEffect(Unit) {
        if (d != null && !loaded) {
            loaded = true
            model.execOn(d, Shell.PROCS) { out = it }
        }
    }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text("Lista procesów", fontWeight = FontWeight.Bold) },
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
                TextButton(onClick = {
                    out = "Odświeżam…"
                    if (d != null) model.execOn(d, Shell.PROCS) { out = it }
                }) { Text("ODŚWIEŻ", color = Pal.accent) }

                SelectionContainer {
                    Column(
                        Modifier
                            .fillMaxSize()
                            .verticalScroll(rememberScrollState())
                    ) {
                        MonoText(out, size = 11)
                    }
                }
            }
        }
    }
}
