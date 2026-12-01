package com.picommander.app.ui

import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Surface
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import com.picommander.app.ui.screens.AddDeviceScreen
import com.picommander.app.ui.screens.DeviceListScreen
import com.picommander.app.ui.screens.DeviceMenuScreen
import com.picommander.app.ui.screens.FilesScreen
import com.picommander.app.ui.screens.InfoScreen
import com.picommander.app.ui.screens.MonitorScreen
import com.picommander.app.ui.screens.ProcsScreen
import com.picommander.app.ui.screens.QuickCommandsScreen
import com.picommander.app.ui.screens.StatusScreen
import com.picommander.app.ui.screens.ScannerScreen
import com.picommander.app.ui.screens.TerminalScreen
import com.picommander.app.ui.screens.WebPanelScreen

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val model = remember { AppModel(applicationContext) }
            PiTheme {
                Surface(modifier = Modifier.fillMaxSize(), color = Pal.bg) {
                    PiBackground {
                        App(model)
                    }
                }
            }
        }
    }
}

@androidx.compose.runtime.Composable
fun App(model: AppModel) {
    val ctx = LocalContext.current
    LaunchedEffect(model.toast) {
        val t = model.toast
        if (t != null) {
            Toast.makeText(ctx, t, Toast.LENGTH_SHORT).show()
            model.toast = null
        }
    }
    when (model.screen) {
        Screen.LIST -> DeviceListScreen(model)
        Screen.MENU -> DeviceMenuScreen(model)
        Screen.ADD -> AddDeviceScreen(model)
        Screen.SCANNER -> ScannerScreen(model)
        Screen.TERMINAL -> TerminalScreen(model)
        Screen.FILES -> FilesScreen(model)
        Screen.INFO -> InfoScreen(model)
        Screen.MONITOR -> MonitorScreen(model)
        Screen.PROCS -> ProcsScreen(model)
        Screen.QUICK -> QuickCommandsScreen(model)
        Screen.WEB -> WebPanelScreen(model)
        Screen.STATUS -> StatusScreen(model)
    }
}
