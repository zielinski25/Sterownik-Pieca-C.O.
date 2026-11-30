package com.picommander.app.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.Device
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.EmptyState
import com.picommander.app.ui.GradientButton
import com.picommander.app.ui.IconCircle
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Pill
import com.picommander.app.ui.Screen

@Composable
fun DeviceListScreen(model: AppModel) {
    var toDelete by remember { mutableStateOf<Device?>(null) }

    PiBackground {
        Column(
            Modifier
                .fillMaxSize()
                .padding(horizontal = 14.dp)
        ) {
            // Nagłówek
            Text(
                "PiCommander",
                color = Pal.text,
                fontSize = 28.sp,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(top = 16.dp)
            )
            Row(
                Modifier.fillMaxWidth().padding(top = 2.dp, bottom = 12.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    "Twoje urządzenia w sieci",
                    color = Pal.textDim,
                    fontSize = 13.sp,
                    modifier = Modifier.weight(1f)
                )
                Pill("${model.devices.size} urzadzen")
            }

            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                GradientButton(
                    text = "+ DODAJ URZĄDZENIE",
                    onClick = {
                        model.editing = null
                        model.screen = Screen.ADD
                    },
                    modifier = Modifier.weight(1f)
                )
                OutlinedButton(
                    onClick = { model.screen = Screen.SCANNER },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 10.dp)
                ) {
                    Text("📡 SKANUJ SIEĆ", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                }
            }

            if (model.devices.isEmpty()) {
                EmptyState(
                    emoji = "\uD83D\uDCE1", // 📡
                    title = "Brak urządzeń",
                    subtitle = "Dodaj urządzenie ręcznie albo przeskanuj sieć.\nPo dodaniu wejdziesz w Terminal i Pliki."
                )
            } else {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                    modifier = Modifier.fillMaxSize().padding(top = 12.dp)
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
        shape = RoundedCornerShape(16.dp),
        border = BorderStroke(1.dp, Pal.accent.copy(alpha = 0.10f)),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(Modifier.fillMaxWidth().padding(14.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                IconCircle(Device.emoji(d.type))
                Spacer(Modifier.width(12.dp))
                Column(Modifier.weight(1f)) {
                    Text(
                        d.name,
                        color = Pal.text,
                        fontSize = 17.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        "${d.user}@${d.host}:${d.port}",
                        color = Pal.textDim,
                        fontSize = 12.sp,
                        fontFamily = FontFamily.Monospace
                    )
                }
                Pill(d.type)
            }

            if (d.note.isNotBlank()) {
                Text(
                    d.note,
                    color = Pal.textDim,
                    fontSize = 12.sp,
                    modifier = Modifier.padding(top = 6.dp)
                )
            }

            Spacer(Modifier.height(12.dp))

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                GradientButton(
                    text = "▶ TERMINAL",
                    onClick = {
                        model.current = d
                        model.termOut = "Wpisz komende i nacisnij WYKONAJ."
                        model.screen = Screen.TERMINAL
                    },
                    modifier = Modifier.weight(1f),
                    fontSize = 11
                )
                OutlinedButton(
                    onClick = {
                        model.current = d
                        model.filesPath = ""
                        model.files.clear()
                        model.screen = Screen.FILES
                        model.refreshFiles()
                    },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 6.dp, vertical = 8.dp)
                ) {
                    Text("📁 PLIKI", fontSize = 11.sp, fontWeight = FontWeight.Bold)
                }
                OutlinedButton(
                    onClick = { model.testDevice(d) },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 6.dp, vertical = 8.dp)
                ) {
                    Text("TEST", fontSize = 11.sp, fontWeight = FontWeight.Bold)
                }
            }

            Row(
                Modifier.fillMaxWidth().padding(top = 2.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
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
                    Text("✏️ Edytuj", fontSize = 12.sp, color = Pal.textDim)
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
