package com.sterownikco.pro.ui.screens.sheets

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.sterownikco.pro.core.AppModel
import com.sterownikco.pro.core.formatPanelLogSize
import com.sterownikco.pro.ui.components.CheckRowEcho
import com.sterownikco.pro.ui.components.Note
import com.sterownikco.pro.ui.components.SectionHeader
import com.sterownikco.pro.ui.components.UstBtn
import com.sterownikco.pro.ui.theme.Pal
import com.sterownikco.pro.ui.theme.Txt
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * [0.31.135] „Logi panelu LCD" — przełącznik zapisu i podgląd logów przesyłanych
 * przez panel pokojowy do centrali (firmware 3.59.0+).
 *
 * Panel wysyła porcje do centrali (`POST /api/panel-log`); centrala trzyma je w
 * `panel_log_a.txt` (bieżący) i `panel_log_b.txt` (poprzedni), do 32 kB każdy.
 * Przełącznik żyje w NVS centrali i jest **ten sam, co w Telegramie**
 * (`/panel_log_wlacz` / `/panel_log_wylacz`) — to nie kopia, tylko jedno ustawienie
 * widoczne w dwóch miejscach. Podgląd i kasowanie działają przez LAN.
 */
@Composable
fun PanelLogSheet(m: AppModel) {
    val S = m.S
    S.rev.intValue // subskrypcja statusu (IP centrali)
    val info = m.panelLogInfo
    val saving = info?.saving == true
    val known = info != null
    val ip = S.ip.takeIf { S.hasData("ip") && it.isNotBlank() }
    var confirmClear by remember { mutableStateOf(false) }
    var fullBusy by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val clipboard = androidx.compose.ui.platform.LocalClipboardManager.current

    // Auto-pobranie przy otwarciu arkusza (raz).
    LaunchedEffect(Unit) {
        if (m.panelLogInfo == null && !m.panelLogLoading) m.refreshPanelLog()
    }

    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        SectionHeader("LOGI PANELU LCD")
        Note(
            "Panel pokojowy wysyła porcje logu do centrali. Centrala trzyma je w plikach " +
                "panel_log_a.txt (bieżący) i panel_log_b.txt (poprzedni), do 32 kB każdy. " +
                "Przełącznik zapis przeżywa restart i jest ten sam, co w Telegramie — " +
                "zmiana tutaj zmienia stan w centrali, a lag panelu się nie zmienia. " +
                "Podgląd i kasowanie wymagają, żeby telefon był w tej samej sieci co centrala."
        )

        // ── stan z centrali ─────────────────────────────────────────────────
        Column(
            Modifier.fillMaxWidth().background(Pal.Surface2, androidx.compose.foundation.shape.RoundedCornerShape(12.dp))
                .border(androidx.compose.foundation.BorderStroke(1.dp, Pal.Border), androidx.compose.foundation.shape.RoundedCornerShape(12.dp))
                .padding(12.dp, 14.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            Text("STAN Z CENTRALI", style = Txt.diagLbl)
            Text(
                when {
                    m.panelLogLoading -> "Łączenie…"
                    info == null -> "brak danych"
                    info.saving -> "Zapis: WŁĄCZONY"
                    else -> "Zapis: WYŁĄCZONY"
                },
                style = Txt.diagVal, fontSize = 15.sp
            )
            Text(
                if (info == null)
                    "Wciśnij „Odśwież” — stan pobiera się z centrali po LAN."
                else
                    "Pliki: ${formatPanelLogSize(info.sizeA)} + ${formatPanelLogSize(info.sizeB)} · " +
                        "porcji odebrano: ${if (info.portions < 0) "—" else info.portions} · " +
                        "duplikaty: ${if (info.duplicates < 0) "—" else info.duplicates} · " +
                        "błędne: ${if (info.errors < 0) "—" else info.errors}",
                style = Txt.diagSub
            )
        }

        // ── przełącznik ─────────────────────────────────────────────────────
        CheckRowEcho(
            name = "Zapisuj logi panelu na centrali",
            desc = when {
                ip == null -> "Brak adresu IP centrali — poczekaj na pierwszy odczyt statusu"
                info == null -> "Nie połączono z centralą po LAN"
                saving -> "Włączony · panel pisze logi, centrala je trzyma"
                else -> "Wyłączony · panel wysyła, centrala nie zapisuje"
            },
            device = saving,
            known = known && ip != null && !m.panelLogLoading
        ) { v -> m.setPanelLogSaving(v) }

        m.panelLogNote?.let { Note(it) }

        // ── akcje ───────────────────────────────────────────────────────────
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            UstBtn("Odśwież", onClick = { m.refreshPanelLog() }, modifier = Modifier.weight(1f), enabled = !m.panelLogLoading)
            UstBtn(
                if (fullBusy) "Pobieranie…" else "Kopiuj pełne logi",
                onClick = {
                fullBusy = true
                scope.launch {
                    val full = withContext(Dispatchers.IO) { m.panelLogsFull() }
                    fullBusy = false
                    if (full.isNullOrBlank()) {
                        m.showToast("Logi panelu", "Nie udało się pobrać plików z centrali", "err")
                    } else {
                        clipboard.setText(androidx.compose.ui.text.AnnotatedString(full))
                        m.showToast("Logi panelu", "Skopiowano ${full.length / 1024} kB logów (a + b)", "ok")
                    }
                }
                },
                modifier = Modifier.weight(1f),
                enabled = ip != null && !fullBusy
            )
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            if (!confirmClear) {
                UstBtn("Wyczyść logi panelu", onClick = { confirmClear = true }, variant = "danger", modifier = Modifier.fillMaxWidth(),
                    enabled = ip != null && !m.panelLogLoading)
            } else {
                UstBtn("TAK — wyczyść logi panelu", onClick = { confirmClear = false; m.clearPanelLogs() },
                    variant = "danger", modifier = Modifier.weight(1f))
                UstBtn("Anuluj", onClick = { confirmClear = false }, modifier = Modifier.weight(1f))
            }
        }

        SectionHeader("OSTATNIE LINIE (100)")
        // ── podgląd ─────────────────────────────────────────────────────────
        Column(
            Modifier.fillMaxWidth().height(260.dp)
                .background(Pal.rgba(6, 13, 24, .7f), androidx.compose.foundation.shape.RoundedCornerShape(10.dp))
                .border(androidx.compose.foundation.BorderStroke(1.dp, Pal.Border), androidx.compose.foundation.shape.RoundedCornerShape(10.dp))
                .padding(10.dp, 8.dp)
        ) {
            val lines = m.panelLogText?.lineSequence()?.toList().orEmpty()
            if (lines.isEmpty()) {
                Text(
                    if (m.panelLogText == null) "Wciśnij „Odśwież”, aby pobrać ostatnie 100 linii."
                    else "Panel jeszcze nic nie wysłał albo zapis był wyłączony.",
                    style = Txt.note
                )
            } else {
                LazyColumn(Modifier.fillMaxWidth()) {
                    items(lines.takeLast(120)) { line ->
                        Text(
                            line,
                            style = Txt.monoSm,
                            color = Pal.Text,
                            fontSize = 10.5.sp,
                            lineHeight = 14.sp,
                            modifier = Modifier.padding(vertical = 1.dp)
                        )
                    }
                }
            }
        }
    }
}
