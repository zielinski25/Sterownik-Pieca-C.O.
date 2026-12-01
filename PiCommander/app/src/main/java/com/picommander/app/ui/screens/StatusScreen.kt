package com.picommander.app.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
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
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.HttpClient
import com.picommander.app.core.StatusJson
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.GradientButton
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Screen
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * Odczyt statusu urządzenia ESP przez HTTP: GET /api/status (JSON).
 * Działa dla centrali (t_ogrz, pompa, klapa, fw, online…) i ryb
 * (stan LED, pompa, kamera…) — każde urządzenie z /api/status.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StatusScreen(model: AppModel) {
    val d = model.current ?: return
    var laduje by remember { mutableStateOf(true) }
    var dane by remember { mutableStateOf("") }
    var blad by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()

    suspend fun odswiez() {
        withContext(Dispatchers.IO) {
            laduje = true
            val r = HttpClient.request(
                HttpClient.Req("GET", d.httpBase() + "/api/status"),
                (d.timeoutSec * 1000).coerceIn(3000, 15000)
            )
            if (r.code in 200..299) {
                dane = r.body
                blad = null
            } else {
                blad = if (r.code == -1) "Brak odpowiedzi: ${r.body}" else "Błąd HTTP ${r.code}"
            }
            laduje = false
        }
    }

    LaunchedEffect(d.id) { odswiez() }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text("Status — ${d.name}", fontWeight = FontWeight.Bold, fontSize = 18.sp, maxLines = 1) },
                navigationIcon = {
                    TextButton(onClick = { model.screen = Screen.MENU }) {
                        Text("←", fontSize = 18.sp, color = Pal.accent)
                    }
                },
                actions = {
                    TextButton(onClick = { scope.launch { odswiez() } }) {
                        Text("↻ PONÓW", fontSize = 12.sp, color = Pal.accent, fontWeight = FontWeight.Bold)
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
            Column(Modifier.padding(pad).fillMaxSize().padding(horizontal = 12.dp)) {
                Text(
                    "GET ${d.httpBase()}/api/status",
                    color = Pal.textDim, fontSize = 11.sp,
                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.padding(top = 4.dp, bottom = 8.dp)
                )

                when {
                    laduje && dane.isEmpty() -> Text(
                        "Szukam urządzenia…", color = Pal.textDim, modifier = Modifier.padding(24.dp)
                    )
                    blad != null -> Column(
                        Modifier
                            .fillMaxWidth()
                            .background(Pal.err.copy(alpha = 0.10f), RoundedCornerShape(12.dp))
                            .padding(14.dp)
                    ) {
                        Text("Brak połączenia", color = Pal.err, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                        Text("$blad", color = Pal.textDim, fontSize = 12.sp)
                        Text(
                            "Sprawdź: urządzenie pod ${d.host}, port ${d.effHttpPort()} " +
                                "(na komputerze: ping, curl http://${d.host}/api/status).",
                            color = Pal.textDim, fontSize = 11.sp, lineHeight = 15.sp
                        )
                    }
                    else -> {
                        val wiersze = StatusJson.rows(dane)
                        if (wiersze.isEmpty()) {
                            Text("Odpowiedź (nie-JSON):", color = Pal.textDim, fontSize = 12.sp)
                            Text(
                                dane.take(1200), color = Pal.text,
                                fontFamily = FontFamily.Monospace, fontSize = 11.sp, lineHeight = 15.sp
                            )
                        } else {
                            Row(Modifier.fillMaxWidth().padding(bottom = 6.dp)) {
                                Text(
                                    "ODCZYT", color = Pal.textDim, fontSize = 10.sp,
                                    letterSpacing = 1.sp, modifier = Modifier.weight(1f)
                                )
                                Text("WARTOŚĆ", color = Pal.textDim, fontSize = 10.sp, letterSpacing = 1.sp)
                            }
                            LazyColumn(
                                verticalArrangement = Arrangement.spacedBy(6.dp),
                                contentPadding = PaddingValues(bottom = 24.dp)
                            ) {
                                items(wiersze) { (k, v) ->
                                    Row(
                                        Modifier
                                            .fillMaxWidth()
                                            .background(Pal.surface, RoundedCornerShape(10.dp))
                                            .padding(10.dp),
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Text(
                                            k, color = Pal.textDim, fontSize = 12.sp,
                                            modifier = Modifier.weight(1f),
                                            maxLines = 1, overflow = TextOverflow.Ellipsis
                                        )
                                        Spacer(Modifier.width(8.dp))
                                        val kolor = when {
                                            v.equals("true", true) -> Pal.ok
                                            v.equals("false", true) -> Pal.err
                                            v.matches(Regex("^-?[0-9.]+$")) -> Pal.accent
                                            else -> Pal.text
                                        }
                                        Text(
                                            v, color = kolor, fontSize = 13.sp,
                                            fontFamily = FontFamily.Monospace, fontWeight = FontWeight.Medium,
                                            maxLines = 1, overflow = TextOverflow.Ellipsis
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
