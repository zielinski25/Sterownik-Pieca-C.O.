package com.picommander.app.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.Device
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.Pal
import com.picommander.app.ui.Screen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AddDeviceScreen(model: AppModel) {
    val e = model.editing
    var name by remember { mutableStateOf(e?.name ?: "") }
    var host by remember { mutableStateOf(e?.host ?: "") }
    var port by remember { mutableStateOf((e?.port ?: 22).toString()) }
    var user by remember { mutableStateOf(e?.user ?: "pi") }
    var password by remember { mutableStateOf(e?.password ?: "") }
    var type by remember { mutableStateOf(e?.type ?: "RPI") }
    var mac by remember { mutableStateOf(e?.mac ?: "") }
    var note by remember { mutableStateOf(e?.note ?: "") }
    var quick by remember { mutableStateOf(e?.quickCmds?.joinToString("\n") ?: "") }
    var error by remember { mutableStateOf<String?>(null) }
    var typeMenu by remember { mutableStateOf(false) }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        if (e == null) "Nowe urządzenie" else "Edycja: ${e.name}",
                        fontWeight = FontWeight.Bold
                    )
                },
                navigationIcon = {
                    TextButton(onClick = {
                        model.editing = null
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
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 12.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            OutlinedTextField(
                value = name,
                onValueChange = { name = it },
                label = { Text("Nazwa (np. Ryby, Dekoder, Pi-garaż)") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = host,
                onValueChange = { host = it },
                label = { Text("Adres IP lub nazwa w sieci") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth()
            )
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(
                    value = port,
                    onValueChange = { port = it },
                    label = { Text("Port") },
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                    modifier = Modifier.weight(1f)
                )
                OutlinedTextField(
                    value = user,
                    onValueChange = { user = it },
                    label = { Text("Użytkownik") },
                    singleLine = true,
                    modifier = Modifier.weight(1f)
                )
            }
            OutlinedTextField(
                value = password,
                onValueChange = { password = it },
                label = { Text("Hasło SSH") },
                singleLine = true,
                visualTransformation = PasswordVisualTransformation(),
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                modifier = Modifier.fillMaxWidth()
            )

            Box {
                OutlinedButton(onClick = { typeMenu = true }) {
                    Text("Typ: $type")
                }
                DropdownMenu(expanded = typeMenu, onDismissRequest = { typeMenu = false }) {
                    Device.TYPES.forEach { t ->
                        DropdownMenuItem(
                            text = { Text(t) },
                            onClick = {
                                type = t
                                typeMenu = false
                            }
                        )
                    }
                }
            }

            OutlinedTextField(
                value = mac,
                onValueChange = { mac = it },
                label = { Text("MAC (opcjonalnie, do Wake-on-LAN)") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = note,
                onValueChange = { note = it },
                label = { Text("Notatka") },
                modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = quick,
                onValueChange = { quick = it },
                label = { Text("Szybkie komendy (po jednej w linii)") },
                modifier = Modifier.fillMaxWidth().height(120.dp)
            )

            error?.let {
                Text(it, color = Pal.err, fontSize = 13.sp)
            }

            Row(
                Modifier.fillMaxWidth().padding(vertical = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Button(
                    onClick = {
                        val p = port.trim().toIntOrNull()
                        when {
                            name.isBlank() -> error = "Podaj nazwę urządzenia"
                            host.isBlank() -> error = "Podaj adres IP lub nazwę hosta"
                            p == null || p !in 1..65535 -> error = "Port musi być liczbą 1–65535"
                            else -> {
                                model.upsertDevice(
                                    Device(
                                        id = e?.id ?: model.newId(),
                                        name = name.trim(),
                                        host = host.trim(),
                                        port = p,
                                        user = user.trim(),
                                        password = password,
                                        type = type,
                                        mac = mac.trim(),
                                        note = note.trim(),
                                        quickCmds = quick.split("\n")
                                            .map { it.trim() }
                                            .filter { it.isNotBlank() }
                                    )
                                )
                                model.editing = null
                                model.screen = Screen.LIST
                            }
                        }
                    },
                    modifier = Modifier.weight(1f)
                ) { Text("ZAPISZ") }

                OutlinedButton(
                    onClick = {
                        model.editing = null
                        model.screen = Screen.LIST
                    },
                    modifier = Modifier.weight(1f)
                ) { Text("ANULUJ") }
            }
        }
    }
}
