package com.picommander.app.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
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
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.Device
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.Note
import com.picommander.app.ui.Pal
import com.picommander.app.ui.Pill
import com.picommander.app.ui.Screen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DeviceListScreen(model: AppModel) {
    var toDelete by remember { mutableStateOf<Device?>(null) }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text("PiCommander", fontWeight = FontWeight.Bold) },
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
            Row(
                Modifier.fillMaxWidth().padding(vertical = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Button(
                    onClick = {
                        model.editing = null
                        model.screen = Screen.ADD
                    },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp)
                ) {
                    Text("+ DODAJ URZĄDZENIE", fontSize = 12.sp)
                }
                OutlinedButton(
                    onClick = { model.screen = Screen.SCANNER },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp)
                ) {
                    Text("SKANUJ SIEĆ", fontSize = 12.sp)
                }
            }

            if (model.devices.isEmpty()) {
                Note("Brak urządzeń. Dodaj ręcznie albo przeskanuj sieć. Po dodaniu wejdź w Terminal lub Pliki.")
            }

            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier.fillMaxSize()
            ) {
                items(model.devices, key = { it.id }) { d ->
                    DeviceCard(
                        model = model,
                        d = d,
                        onEdit = {
                            model.editing = d
                            model.screen = Screen.ADD
                        },
                        onDelete = { toDelete = d }
                    )
                }
            }
        }
    }

    toDelete?.let { d ->
        AlertDialog(
            onDismissRequest = { toDelete = null },
            title = { Text("Usunąć urządzenie?") },
            text = { Text("„${d.name}” (${d.host}) zostanie usunięte z listy.") },
            confirmButton = {
                TextButton(onClick = {
                    model.removeDevice(d)
                    toDelete = null
                }) { Text("USUŃ", color = Pal.err) }
            },
            dismissButton = {
                TextButton(onClick = { toDelete = null }) { Text("ANULUJ") }
            }
        )
    }
}

@Composable
private fun DeviceCard(
    model: AppModel,
    d: Device,
    onEdit: () -> Unit,
    onDelete: () -> Unit
) {
    Card(
        colors = CardDefaults.cardColors(containerColor = Pal.surface),
        shape = RoundedCornerShape(12.dp)
    ) {
        Column(Modifier.fillMaxWidth().padding(12.dp)) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text(
                    d.name,
                    color = Pal.text,
                    fontSize = 17.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f)
                )
                Pill(d.type)
            }
            Text("${d.user}@${d.host}:${d.port}", color = Pal.textDim, fontSize = 12.sp)
            if (d.note.isNotBlank()) {
                Text(d.note, color = Pal.textDim, fontSize = 12.sp)
            }

            Row(
                Modifier.fillMaxWidth().padding(top = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                Button(
                    onClick = {
                        model.current = d
                        model.termOut = "Wpisz komendę i naciśnij WYKONAJ."
                        model.screen = Screen.TERMINAL
                    },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 6.dp, vertical = 4.dp)
                ) {
                    Text("▶ Terminal", fontSize = 12.sp)
                }
                OutlinedButton(
                    onClick = {
                        model.current = d
                        model.filesPath = ""
                        model.files.clear()
                        model.screen = Screen.FILES
                        model.refreshFiles()
                    },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 6.dp, vertical = 4.dp)
                ) {
                    Text("📁 Pliki", fontSize = 12.sp)
                }
                OutlinedButton(
                    onClick = { model.testDevice(d) },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 6.dp, vertical = 4.dp)
                ) {
                    Text("Test", fontSize = 12.sp)
                }
            }

            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                TextButton(
                    onClick = { model.sendWol(d) },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 6.dp, vertical = 2.dp)
                ) {
                    Text("⚡ WoL", fontSize = 12.sp, color = Pal.accent)
                }
                TextButton(
                    onClick = onEdit,
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 6.dp, vertical = 2.dp)
                ) {
                    Text("Edytuj", fontSize = 12.sp, color = Pal.textDim)
                }
                TextButton(
                    onClick = onDelete,
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 6.dp, vertical = 2.dp)
                ) {
                    Text("Usuń", fontSize = 12.sp, color = Pal.err)
                }
            }
        }
    }
}
