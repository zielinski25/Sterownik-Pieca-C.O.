package com.picommander.app.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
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
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.Device
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.Dot
import com.picommander.app.ui.EmptyState
import com.picommander.app.ui.IconCircle
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Screen

@Composable
fun DeviceListScreen(model: AppModel) {
    LaunchedEffect(Unit) { model.refreshOnline() }

    Scaffold(
        containerColor = Pal.bg,
        floatingActionButton = {
            FloatingActionButton(
                onClick = {
                    model.editing = null
                    model.screen = Screen.ADD
                },
                containerColor = Pal.accent,
                contentColor = Color.White
            ) {
                Text("+", fontSize = 26.sp, fontWeight = FontWeight.Bold)
            }
        }
    ) { pad ->
        PiBackground {
            Column(
                Modifier
                    .padding(pad)
                    .fillMaxSize()
                    .padding(horizontal = 16.dp)
            ) {
                Text(
                    "PiCommander",
                    color = Pal.accent,
                    fontSize = 26.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.padding(top = 16.dp, bottom = 12.dp)
                )

                Text("Lista urządzeń:", color = Pal.textDim, fontSize = 15.sp)
                HorizontalDivider(
                    modifier = Modifier.padding(top = 6.dp, bottom = 4.dp),
                    color = Pal.surface2
                )

                if (model.devices.isEmpty()) {
                    EmptyState(
                        emoji = "\uD83D\uDCE1", // 📡
                        title = "Brak urządzeń",
                        subtitle = "Naciśnij + i dodaj urządzenie (np. dekoder TV, Raspberry, ESP)\n albo użyj skanera sieci."
                    )
                    Spacer(Modifier.height(8.dp))
                    Card(
                        colors = CardDefaults.cardColors(containerColor = Pal.surface),
                        shape = RoundedCornerShape(14.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { model.screen = Screen.SCANNER }
                    ) {
                        Row(
                            Modifier.fillMaxWidth().padding(14.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            IconCircle("\uD83D\uDD0D", size = 38) // 🔍
                            Spacer(Modifier.width(12.dp))
                            Text(
                                "Skanuj sieć — szukaj urządzeń",
                                color = Pal.text,
                                fontSize = 15.sp,
                                fontWeight = FontWeight.Medium
                            )
                        }
                    }
                } else {
                    Card(
                        colors = CardDefaults.cardColors(containerColor = Pal.surface),
                        shape = RoundedCornerShape(14.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(top = 8.dp)
                            .clickable { model.screen = Screen.SCANNER }
                    ) {
                        Row(
                            Modifier.fillMaxWidth().padding(12.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            IconCircle("\uD83D\uDD0D", size = 34) // 🔍
                            Spacer(Modifier.width(12.dp))
                            Text(
                                "Skanuj sieć",
                                color = Pal.accent,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.Medium
                            )
                        }
                    }

                    LazyColumn(
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier.fillMaxSize().padding(top = 8.dp)
                    ) {
                        items(model.devices, key = { it.id }) { d ->
                            DeviceRow(
                                model = model,
                                d = d,
                                onClick = {
                                    model.current = d
                                    model.screen = Screen.MENU
                                }
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun DeviceRow(model: AppModel, d: Device, onClick: () -> Unit) {
    Card(
        colors = CardDefaults.cardColors(containerColor = Pal.surface),
        shape = RoundedCornerShape(14.dp),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
    ) {
        Row(
            Modifier.fillMaxWidth().padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconCircle(Device.emoji(d.type))
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(
                    d.name,
                    color = Pal.text,
                    fontSize = 16.sp,
                    fontWeight = FontWeight.Bold
                )
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Dot(model.onlineMap[d.id] ?: false)
                    Spacer(Modifier.width(6.dp))
                    Text(
                        d.host,
                        color = Pal.textDim,
                        fontSize = 12.sp,
                        fontFamily = FontFamily.Monospace
                    )
                }
            }
            Text("›", color = Pal.textDim, fontSize = 24.sp)
        }
    }
}
