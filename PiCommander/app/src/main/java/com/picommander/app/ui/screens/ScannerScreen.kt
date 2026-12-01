package com.picommander.app.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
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
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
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
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.NetTools
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.EmptyState
import com.picommander.app.ui.GradientButton
import com.picommander.app.ui.IconCircle
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Pill
import com.picommander.app.ui.Screen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ScannerScreen(model: AppModel) {
    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text("Skaner sieci", fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    TextButton(onClick = {
                        model.stopScan()
                        model.screen = Screen.LIST
                    }) { Text("←", fontSize = 18.sp, color = Pal.accent) }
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
                    .padding(horizontal = 14.dp)
            ) {
                OutlinedTextField(
                    value = model.scanCidr,
                    onValueChange = { model.scanCidr = it },
                    label = { Text("Sieć do skanowania (CIDR /24)") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )

                Row(
                    Modifier.fillMaxWidth().padding(vertical = 10.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    if (model.scanning) {
                        OutlinedButton(
                            onClick = { model.stopScan() },
                            modifier = Modifier.weight(1f),
                            contentPadding = PaddingValues(vertical = 10.dp)
                        ) {
                            Text("PRZERWIJ", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                        }
                    } else {
                        GradientButton(
                            text = "▶ START SKANOWANIA",
                            onClick = { model.startScan() },
                            modifier = Modifier.weight(1f)
                        )
                    }
                    OutlinedButton(
                        onClick = { model.screen = Screen.LIST },
                        modifier = Modifier.weight(1f),
                        contentPadding = PaddingValues(vertical = 10.dp)
                    ) {
                        Text("POWRÓT", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    }
                }

                if (model.scanning || model.scanProgress > 0) {
                    val pct =
                        if (model.scanTotal > 0) model.scanProgress * 100 / model.scanTotal else 0
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        LinearProgressIndicator(
                            progress = {
                                if (model.scanTotal > 0) {
                                    model.scanProgress.toFloat() / model.scanTotal
                                } else 0f
                            },
                            modifier = Modifier.weight(1f).height(8.dp),
                            color = Pal.accent,
                            trackColor = Pal.surface2
                        )
                        Text(
                            "$pct%",
                            color = Pal.accent,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.padding(start = 10.dp)
                        )
                    }
                    Row(
                        Modifier.fillMaxWidth().padding(top = 6.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            "Przeskanowano ${model.scanProgress} / ${model.scanTotal}",
                            color = Pal.textDim,
                            fontSize = 12.sp,
                            modifier = Modifier.weight(1f)
                        )
                        Pill("Znaleziono: ${model.scanFound.size}", Pal.ok)
                    }
                }

                Spacer(Modifier.height(8.dp))

                when {
                    model.scanning && model.scanFound.isEmpty() -> {
                        EmptyState(
                            emoji = "\uD83D\uDD0D", // 🔍
                            title = "Szukam urządzeń…",
                            subtitle = "Sprawdzam porty 22, 80, 8080, 5000, 443, 23, 9100, 8000.\nTo potrwa kilkadziesiąt sekund."
                        )
                    }
                    !model.scanning && model.scanProgress == model.scanTotal &&
                            model.scanTotal > 0 && model.scanFound.isEmpty() -> {
                        EmptyState(
                            emoji = "\uD83E\uDD14", // 🤔
                            title = "Nic nie znaleziono",
                            subtitle = "Sprawdź, czy telefon jest w tej samej sieci co urządzenia,\nspróbuj ponownie albo dodaj urządzenie ręcznie."
                        )
                    }
                    else -> {
                        LazyColumn(
                            verticalArrangement = Arrangement.spacedBy(10.dp),
                            modifier = Modifier.fillMaxSize()
                        ) {
                            items(model.scanFound) { hit ->
                                val znana = model.devices.firstOrNull { it.host == hit.ip }?.name
                                val nazwa = when {
                                    znana != null -> "$znana · z listy"
                                    hit.title.isNotBlank() -> hit.title
                                    else -> NetTools.deviceLabel(hit.ports)
                                }
                                Card(
                                    colors = CardDefaults.cardColors(containerColor = Pal.surface),
                                    shape = RoundedCornerShape(14.dp),
                                    border = BorderStroke(1.dp, Pal.ok.copy(alpha = 0.12f))
                                ) {
                                    Row(
                                        Modifier.fillMaxWidth().padding(12.dp),
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        IconCircle("\uD83C\uDF10", Pal.ok, size = 38) // 🌐
                                        Spacer(Modifier.width(10.dp))
                                        Column(Modifier.weight(1f)) {
                                            Text(
                                                nazwa,
                                                color = Pal.text,
                                                fontSize = 15.sp,
                                                fontWeight = FontWeight.Bold,
                                                maxLines = 1,
                                                overflow = TextOverflow.Ellipsis
                                            )
                                            Text(
                                                hit.ip,
                                                color = Pal.textDim,
                                                fontSize = 12.sp,
                                                fontFamily = FontFamily.Monospace
                                            )
                                            // chipy portów po 2 w rzędzie — bez rozdmuchiwania karty
                                            hit.ports.chunked(2).forEach { rzad ->
                                                Row(
                                                    horizontalArrangement = Arrangement.spacedBy(4.dp),
                                                    modifier = Modifier.padding(top = 4.dp)
                                                ) {
                                                    rzad.forEach { p ->
                                                        Text(
                                                            "$p ${NetTools.serviceHint(p)}",
                                                            color = Pal.accent,
                                                            fontSize = 10.sp,
                                                            maxLines = 1,
                                                            modifier = Modifier
                                                                .background(
                                                                    Pal.accent.copy(alpha = 0.12f),
                                                                    RoundedCornerShape(999.dp)
                                                                )
                                                                .padding(horizontal = 8.dp, vertical = 3.dp)
                                                        )
                                                    }
                                                }
                                            }
                                        }
                                        Spacer(Modifier.width(8.dp))
                                        GradientButton(
                                            text = "+ DODAJ",
                                            onClick = { model.addFromScan(hit) },
                                            fontSize = 11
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
}
