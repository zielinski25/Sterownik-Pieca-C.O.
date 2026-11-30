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
import androidx.compose.material3.Button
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
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.NetTools
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.Note
import com.picommander.app.ui.Pal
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
        Column(
            Modifier
                .padding(pad)
                .fillMaxSize()
                .padding(horizontal = 12.dp)
        ) {
            OutlinedTextField(
                value = model.scanCidr,
                onValueChange = { model.scanCidr = it },
                label = { Text("Sieć do skanowania (CIDR /24)") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth()
            )

            Row(
                Modifier.fillMaxWidth().padding(vertical = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                if (model.scanning) {
                    OutlinedButton(
                        onClick = { model.stopScan() },
                        modifier = Modifier.weight(1f),
                        contentPadding = PaddingValues(vertical = 6.dp)
                    ) { Text("PRZERWIJ", fontSize = 12.sp) }
                } else {
                    Button(
                        onClick = { model.startScan() },
                        modifier = Modifier.weight(1f),
                        contentPadding = PaddingValues(vertical = 6.dp)
                    ) { Text("START SKANOWANIA", fontSize = 12.sp) }
                }
                OutlinedButton(
                    onClick = { model.screen = Screen.LIST },
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(vertical = 6.dp)
                ) { Text("POWRÓT", fontSize = 12.sp) }
            }

            if (model.scanning || model.scanProgress > 0) {
                LinearProgressIndicator(
                    progress = {
                        if (model.scanTotal > 0) {
                            model.scanProgress.toFloat() / model.scanTotal
                        } else 0f
                    },
                    modifier = Modifier.fillMaxWidth()
                )
                Text(
                    "Przeskanowano ${model.scanProgress} / ${model.scanTotal} adresów",
                    color = Pal.textDim,
                    fontSize = 12.sp,
                    modifier = Modifier.padding(vertical = 4.dp)
                )
            }

            Note("Skan sprawdza porty: 22 (SSH), 80/8080/443 (HTTP), 23 (Telnet), 9100 (drukarka). Znalezione urządzenia dodaj jednym dotknięciem.")

            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier.fillMaxSize()
            ) {
                items(model.scanFound) { hit ->
                    Card(
                        colors = CardDefaults.cardColors(containerColor = Pal.surface),
                        shape = RoundedCornerShape(12.dp)
                    ) {
                        Row(
                            Modifier.fillMaxWidth().padding(12.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column(Modifier.weight(1f)) {
                                Text(
                                    hit.ip,
                                    color = Pal.text,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold
                                )
                                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                                    hit.ports.forEach { p ->
                                        Pill("$p ${NetTools.serviceHint(p)}", Pal.ok)
                                    }
                                }
                            }
                            Button(
                                onClick = { model.addFromScan(hit) },
                                contentPadding = PaddingValues(horizontal = 10.dp, vertical = 4.dp)
                            ) { Text("+ DODAJ", fontSize = 12.sp) }
                        }
                    }
                }
            }
        }
    }
}
