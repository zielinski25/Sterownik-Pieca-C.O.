package com.picommander.app.ui.screens

import android.webkit.WebView
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ExperimentalMaterial3Api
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
import androidx.compose.ui.viewinterop.AndroidView
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.Pal
import com.picommander.app.ui.PiBackground
import com.picommander.app.ui.Screen

/**
 * Panel WWW urządzenia (ESP32/ESP8266, kamery, serwery) — wbudowana przeglądarka
 * z paskiem skrótów: Główna, Terminal :8080 (ryby), Panel /control, Status, Historia.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun WebPanelScreen(model: AppModel) {
    val d = model.current
    val start = if (d != null) {
        "http://${d.host}:${d.effHttpPort().coerceAtLeast(80)}/"
    } else ""
    var url by remember { mutableStateOf(start) }
    var ladowanyPrzezNas by remember { mutableStateOf(start) }

    val baza = if (d != null) "http://${d.host}" else ""
    val port = d?.effHttpPort()?.coerceAtLeast(80) ?: 80
    val skroty = if (d != null) listOf(
        "Główna" to "$baza:$port/",
        "Terminal :8080" to "$baza:8080/terminal",
        "Panel /control" to "$baza:$port/control",
        "Status /api/status" to "$baza:$port/api/status",
        "Historia /api/history" to "$baza:$port/api/history"
    ) else emptyList()

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text("Panel WWW — ${d?.name ?: "?"}", fontWeight = FontWeight.Bold, fontSize = 18.sp, maxLines = 1) },
                navigationIcon = {
                    TextButton(onClick = { model.screen = Screen.MENU }) {
                        Text("←", fontSize = 18.sp, color = Pal.accent)
                    }
                },
                actions = {
                    TextButton(onClick = { model.openInBrowser(url) }) {
                        Text("↗ w przeglądarce", fontSize = 11.sp, color = Pal.accent)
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
            ) {
                // pasek skrótów URL — ryby (terminal :8080), centrala (Piec.html) i każde WWW
                Row(
                    Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState())
                        .padding(horizontal = 12.dp, vertical = 4.dp),
                    horizontalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    skroty.forEach { (etykieta, cel) ->
                        val aktywny = url == cel
                        Text(
                            etykieta,
                            color = if (aktywny) Pal.surface else Pal.textDim,
                            fontSize = 11.sp,
                            fontWeight = if (aktywny) FontWeight.Bold else FontWeight.Normal,
                            modifier = Modifier
                                .background(
                                    if (aktywny) Pal.accent else Pal.surface2,
                                    RoundedCornerShape(999.dp)
                                )
                                .clickable { url = cel }
                                .padding(horizontal = 12.dp, vertical = 7.dp)
                        )
                    }
                }
                Text(
                    url,
                    color = Pal.textDim,
                    fontSize = 11.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 12.dp, vertical = 2.dp)
                )
                AndroidView(
                    factory = { ctx ->
                        WebView(ctx).apply {
                            settings.javaScriptEnabled = true
                            settings.domStorageEnabled = true
                            settings.userAgentString = "PiCommander"
                            loadUrl(start)
                        }
                    },
                    update = { w ->
                        if (url != ladowanyPrzezNas) {
                            ladowanyPrzezNas = url
                            w.loadUrl(url)
                        }
                    },
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(horizontal = 4.dp)
                )
            }
        }
    }
}
