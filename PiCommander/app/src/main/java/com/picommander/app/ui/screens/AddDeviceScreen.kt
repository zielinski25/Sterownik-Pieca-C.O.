package com.picommander.app.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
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
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.Device
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.GradientButton
import com.picommander.app.ui.Pal
import com.picommander.app.ui.Screen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AddDeviceScreen(model: AppModel) {
    val e = model.editing
    var name by remember { mutableStateOf(e?.name ?: "") }
    var host by remember { mutableStateOf(e?.host ?: "") }
    var port by remember { mutableStateOf((e?.port ?: 22).toString()) }
    var httpPort by remember { mutableStateOf((e?.httpPort ?: 0).toString()) }
    var timeout by remember { mutableStateOf((e?.timeoutSec ?: 15).toString()) }
    var user by remember { mutableStateOf(e?.user ?: "") }
    var password by remember { mutableStateOf(e?.password ?: "") }
    var showPassword by remember { mutableStateOf(false) }
    var authMode by remember { mutableStateOf(e?.authMode ?: "HASLO") }
    var type by remember { mutableStateOf(e?.type ?: "INNE") }
    var mac by remember { mutableStateOf(e?.mac ?: "") }
    var note by remember { mutableStateOf(e?.note ?: "") }
    var quick by remember { mutableStateOf(e?.quickCmds?.joinToString("\n") ?: "") }
    var error by remember { mutableStateOf<String?>(null) }
    var testResult by remember { mutableStateOf<String?>(null) }
    var typeMenu by remember { mutableStateOf(false) }

    fun buildDevice(): Device? {
        val p = port.trim().toIntOrNull()
        val hp = httpPort.trim().toIntOrNull()
        val t = timeout.trim().toIntOrNull()
        return when {
            name.isBlank() -> { error = "Podaj nazwę urządzenia"; null }
            host.isBlank() -> { error = "Podaj nazwę hosta / adres IP"; null }
            p == null || p !in 1..65535 -> { error = "Port SSH musi być liczbą 1–65535"; null }
            hp == null || hp !in 0..65535 -> { error = "Port HTTP: 0 (brak) albo 1–65535"; null }
            t == null || t !in 2..120 -> { error = "Czas oczekiwania: 2–120 sekund"; null }
            else -> {
                error = null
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
                    timeoutSec = t,
                    authMode = authMode,
                    quickCmds = quick.split("\n").map { it.trim() }.filter { it.isNotBlank() },
                    httpPort = hp
                )
            }
        }
    }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        if (e == null) "Dodaj urządzenie" else "Edytuj urządzenie",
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
                .padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            Label("Nazwa urządzenia:")
            OutlinedTextField(
                value = name,
                onValueChange = { name = it },
                singleLine = true,
                modifier = Modifier.fillMaxWidth()
            )

            Label("Nazwa hosta / Adres IP:")
            Row(verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(
                    value = host,
                    onValueChange = { host = it },
                    singleLine = true,
                    modifier = Modifier.weight(1f)
                )
                Spacer(Modifier.width(8.dp))
                GradientButton(
                    text = "\uD83D\uDD0D",
                    onClick = { model.screen = Screen.SCANNER },
                    fontSize = 16
                )
            }

            Label("Port SSH:")
            OutlinedTextField(
                value = port,
                onValueChange = { port = it },
                singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                modifier = Modifier.fillMaxWidth()
            )

            Label("Port HTTP (panel WWW, 0 = brak):")
            OutlinedTextField(
                value = httpPort,
                onValueChange = { httpPort = it },
                singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                modifier = Modifier.fillMaxWidth()
            )

            Label("Czas oczekiwania (sek):")
            OutlinedTextField(
                value = timeout,
                onValueChange = { timeout = it },
                singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                modifier = Modifier.fillMaxWidth()
            )

            Label("Nazwa użytkownika:")
            OutlinedTextField(
                value = user,
                onValueChange = { user = it },
                singleLine = true,
                modifier = Modifier.fillMaxWidth()
            )

            Label("Uwierzytelnianie:")
            Row(verticalAlignment = Alignment.CenterVertically) {
                RadioButton(selected = authMode == "HASLO", onClick = { authMode = "HASLO" })
                Text("Hasło", color = Pal.text, fontSize = 14.sp)
                Spacer(Modifier.width(16.dp))
                RadioButton(selected = authMode == "KLUCZE", onClick = { authMode = "KLUCZE" })
                Text("Klucze", color = Pal.text, fontSize = 14.sp)
            }
            if (authMode == "KLUCZE") {
                Text(
                    "Klucze SSH (ED25519/RSA) — w kolejnej wersji. Na razie użyj hasła.",
                    color = Pal.warn,
                    fontSize = 11.sp
                )
            }

            Label("Hasło:")
            Row(verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(
                    value = password,
                    onValueChange = { password = it },
                    singleLine = true,
                    visualTransformation =
                        if (showPassword) VisualTransformation.None
                        else PasswordVisualTransformation(),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                    modifier = Modifier.weight(1f)
                )
                TextButton(onClick = { showPassword = !showPassword }) {
                    Text(if (showPassword) "\uD83D\uDE48" else "\uD83D\uDC41\uFE0F", fontSize = 18.sp)
                }
            }

            HorizontalDivider(color = Pal.surface2, modifier = Modifier.padding(vertical = 6.dp))

            Label("Typ (wygląd na liście):")
            Box {
                OutlinedButton(onClick = { typeMenu = true }) { Text("Typ: $type") }
                DropdownMenu(expanded = typeMenu, onDismissRequest = { typeMenu = false }) {
                    Device.TYPES.forEach { t ->
                        DropdownMenuItem(
                            text = { Text(t) },
                            onClick = {
                                type = t
                                if (t == "ESP" && (httpPort.isBlank() || httpPort == "0")) {
                                    httpPort = "80"
                                }
                                typeMenu = false
                            }
                        )
                    }
                }
            }

            Label("MAC (opcjonalnie, do Wake-on-LAN):")
            OutlinedTextField(
                value = mac,
                onValueChange = { mac = it },
                singleLine = true,
                modifier = Modifier.fillMaxWidth()
            )

            Label("Notatka:")
            OutlinedTextField(
                value = note,
                onValueChange = { note = it },
                modifier = Modifier.fillMaxWidth()
            )

            Label("Szybkie komendy (po jednej w linii):")
            OutlinedTextField(
                value = quick,
                onValueChange = { quick = it },
                modifier = Modifier.fillMaxWidth().height(110.dp)
            )

            error?.let { Text(it, color = Pal.err, fontSize = 13.sp) }

            Row(
                Modifier.fillMaxWidth().padding(top = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                GradientButton(
                    text = "TEST POŁĄCZENIA",
                    onClick = {
                        val d = buildDevice() ?: return@GradientButton
                        testResult = "Łączę z ${d.host}…"
                        model.execOn(d, "echo PiCommander-OK") { out ->
                            testResult =
                                if (out.contains("PiCommander-OK")) "✓ Połączenie OK"
                                else out.take(200)
                        }
                    },
                    modifier = Modifier.weight(1f),
                    fontSize = 12
                )
                GradientButton(
                    text = if (e == null) "ZAPISZ" else "ZAPISZ ZMIANY",
                    onClick = {
                        val d = buildDevice() ?: return@GradientButton
                        model.upsertDevice(d)
                        model.editing = null
                        model.screen = Screen.LIST
                    },
                    modifier = Modifier.weight(1f),
                    fontSize = 12
                )
            }

            testResult?.let {
                Text(
                    it,
                    color = if (it.contains("OK")) Pal.ok else Pal.textDim,
                    fontSize = 13.sp,
                    modifier = Modifier.padding(vertical = 6.dp)
                )
            }

            OutlinedButton(
                onClick = {
                    model.editing = null
                    model.screen = Screen.LIST
                },
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 10.dp)
            ) { Text("ANULUJ") }
        }
    }
}

@Composable
private fun Label(text: String) {
    Text(
        text,
        color = Pal.textDim,
        fontSize = 13.sp,
        modifier = Modifier.padding(top = 8.dp)
    )
}
