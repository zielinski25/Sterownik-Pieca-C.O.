package com.sterownikco.pro.ui.screens.sheets

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.sterownikco.pro.core.AppModel
import com.sterownikco.pro.ui.components.Note
import com.sterownikco.pro.ui.components.SectionHeader
import com.sterownikco.pro.ui.components.UstBtn

/**
 * [0.31.136] „Zarządzanie plikami" — usuwanie plików na centrali (LittleFS) i
 * plików panelu pokojowego (trzymanych przez centralę).
 *
 * Panel fizycznie nie ma trwałej pamięci plików — jego logi lądują w centrali
 * (`panel_log_a.txt` / `panel_log_b.txt`). Panel dotykowy jest tu nietknięty.
 *
 * Wszystkie akcje wymagają sieci LAN (jak w Wi-Fi/RTC/OTA lokalnego) i
 * dwustopniowego potwierdzenia; żadna nie udaje sukcesu bez odpowiedzi centrali.
 */
@Composable
fun FilesManageSheet(m: AppModel) {
    val S = m.S
    S.rev.intValue // subskrypcja statusu (IP centrali)
    val ip = S.ip.takeIf { S.hasData("ip") && it.isNotBlank() }
    val busy = m.filesOpBusy
    var confirmCentral by remember { mutableStateOf(false) }
    var confirmKrytyczny by remember { mutableStateOf(false) }
    var confirmUstawien by remember { mutableStateOf(false) }
    var confirmPanelReset by remember { mutableStateOf(false) }

    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        SectionHeader("ZARZĄDZANIE PLIKAMI")
        Note(
            "Kasowanie jest natychmiastowe i nieodwracalne. Wszystko dzieje się w centrali — " +
                "telefon musi być w tej samej sieci. Nic tu nie rusza ustawień, nastaw czy firmware."
        )

        SectionHeader("NA CENTRALI (LITTLEFS)")
        Note(
            "„Logi centrali” = pliki log_a.txt + log_b.txt i bufory w pamięci RAM (dokładnie to samo, " +
                "co przycisk „Wyczyść logi Flash” w Telegramie). Historia temperatur (hist_short.csv / " +
                "hist_long.csv) czyści się w „Zapis historii na flash”, bo tam jest powiązana z przełącznikiem."
        )
        ConfirmRow(
            question = if (!confirmCentral) "Wyczyść logi centrali (log_a/log_b + RAM)"
            else "NA PEWNO — usunąć logi centrali?",
            armed = confirmCentral,
            enabled = ip != null && !busy,
            onArm = { confirmCentral = true },
            onConfirm = { confirmCentral = false; m.clearCentralLogs() },
            onDisarm = { confirmCentral = false }
        )
        ConfirmRow(
            question = if (!confirmKrytyczny) "Usuń /log_krytyczny.txt (historia alarmów)"
            else "NA PEWNO — usunąć log alarmów?",
            armed = confirmKrytyczny,
            enabled = ip != null && !busy,
            onArm = { confirmKrytyczny = true },
            onConfirm = { confirmKrytyczny = false; m.deleteCentralFile("/log_krytyczny.txt") },
            onDisarm = { confirmKrytyczny = false }
        )
        ConfirmRow(
            question = if (!confirmUstawien) "Usuń /log_ustawien.txt (dziennik nastaw)"
            else "NA PEWNO — usunąć dziennik nastaw?",
            armed = confirmUstawien,
            enabled = ip != null && !busy,
            onArm = { confirmUstawien = true },
            onConfirm = { confirmUstawien = false; m.deleteCentralFile("/log_ustawien.txt") },
            onDisarm = { confirmUstawien = false }
        )

        SectionHeader("NA PANELU POKOJOWYM")
        Note(
            "Panel nie ma własnej trwałej pamięci plików — jego logi trzyma centrala " +
                "(panel_log_a.txt / panel_log_b.txt, do 32 kB). Zwykłe kasowanie samych plików " +
                "logów panelu jest w „Logi panelu LCD” (obok przełącznika i podglądu). " +
                "Tutaj celowo zostaje tylko pełne kasowanie z wyzerowaniem liczników."
        )
        ConfirmRow(
            question = if (!confirmPanelReset) "Pełne kasowanie panelu (pliki + licznik i sesja)"
            else "NA PEWNO — pełny reset liczników panelu?",
            armed = confirmPanelReset,
            enabled = ip != null && !busy,
            onArm = { confirmPanelReset = true },
            onConfirm = { confirmPanelReset = false; m.resetPanelLogs() },
            onDisarm = { confirmPanelReset = false }
        )

        SectionHeader("CZEGO TEN EKRAN NIE RUSZA")
        Note(
            "Plik oczekującego firmware panelu (panel_firmware.bin) celowo NIE jest tu wystawiany — " +
                "jego skasowanie wymaga świadomej decyzji w zakładce OTA. Pliki historii usuwa wyłącznie " +
                "„Zapis historii na flash”. Chroniona historia nigdy nie jest kasowana przez ten ekran."
        )

        m.filesOpNote?.let { Note(it) }
    }
}

/** Przycisk-potwierdzenie: pierwsze dotknięcie uzbraja, drugie wykonuje. */
@Composable
private fun ConfirmRow(
    question: String,
    armed: Boolean,
    enabled: Boolean,
    onArm: () -> Unit,
    onConfirm: () -> Unit,
    onDisarm: () -> Unit,
) {
    if (!armed) {
        UstBtn(question, onClick = onArm, variant = "plain", modifier = Modifier.fillMaxWidth(), enabled = enabled)
        return
    }
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        UstBtn(question, onClick = onConfirm, variant = "danger", modifier = Modifier.weight(2f), enabled = enabled)
        UstBtn("Anuluj", onClick = onDisarm, modifier = Modifier.weight(1f), enabled = enabled)
    }
}
