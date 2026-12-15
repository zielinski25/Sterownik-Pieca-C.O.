package com.sterownikco.pro.ui.screens.sheets

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.sterownikco.pro.core.AppModel
import com.sterownikco.pro.ui.components.Note
import com.sterownikco.pro.ui.components.Pill
import com.sterownikco.pro.ui.components.SectionHeader
import com.sterownikco.pro.ui.components.Seg
import com.sterownikco.pro.ui.components.UstBtn
import com.sterownikco.pro.ui.theme.Pal
import com.sterownikco.pro.ui.theme.Txt

/**
 * [0.31.126] „Dziennik nastaw” — historia zmian nastaw zapisywana przez centralę (3.58.36+) w Firebase pod
 * `/piec/ustawienia_log/<RRRR-MM-DD>/<GG-MM-SS>-<pole>` = `{ts, pole, wartosc, zrodlo, fw}`.
 *
 * Po co: 02.12 o 05:21 regulator serw został wyłączony przypadkowym kliknięciem w Telegramie i przez 4 godziny nikt
 * nie wiedział, co się stało — Firebase nie trzymał żadnej historii nastaw (status nadpisywany, komendy kasowane).
 * Teraz każda udana zmiana (aplikacja, Telegram, WWW, LAN) ma tu swój wiersz z godziną i źródłem.
 */
@Composable
fun UstLogSheet(m: AppModel) {
    LaunchedEffect(Unit) { if (m.ustLog.isEmpty()) m.loadUstLog() }

    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        SectionHeader("DZIENNIK NASTAW (FIREBASE)")
        Note(
            "Każda udana zmiana nastawy zapisana przez centralę: godzina, pole, nowa wartość i skąd przyszła " +
                "(app = aplikacja / WWW zdalne, tg = Telegram, www = strona WWW w sieci lokalnej, lan = komenda LAN). " +
                "Wymaga centrali 3.58.36+. To ta sama lista, co /log_ustawien.txt na centrali, ale dostępna z telefonu."
        )
        Seg(listOf(3 to "3 dni", 7 to "7 dni", 30 to "30 dni"), current = m.ustLogDni) { d -> m.loadUstLog(d) }
        UstBtn(if (m.ustLogLoading) "Pobieram…" else "Odśwież", onClick = { m.loadUstLog() }, modifier = Modifier.fillMaxWidth(),
            enabled = !m.ustLogLoading, variant = "primary")
        if (m.ustLogStatus.isNotEmpty()) Text(m.ustLogStatus, style = Txt.note.copy(fontSize = 10.5.sp), color = Pal.TextDim)

        var ostatniDzien = ""
        m.ustLog.forEach { w ->
            if (w.data != ostatniDzien) {
                ostatniDzien = w.data
                Text(
                    if (w.data == "bez-czasu") "BEZ CZASU (centrala nie znała zegara)" else w.data,
                    style = Txt.note.copy(fontSize = 11.sp, fontWeight = FontWeight.ExtraBold), color = Pal.Cyan,
                    modifier = Modifier.padding(top = 6.dp)
                )
            }
            UstLogRow(w)
        }
    }
}

@Composable
private fun UstLogRow(w: AppModel.UstLogWpis) {
    val wylRegulatora = w.pole == "trybRegSerw" && w.wartosc == 0L
    val akcent = when {
        wylRegulatora -> Pal.Err
        w.pole == "trybRegSerw" -> Pal.Warn
        else -> Pal.BorderStrong
    }
    Row(
        Modifier.fillMaxWidth()
            .background(if (wylRegulatora) Pal.rgba(255, 95, 120, .10f) else Pal.Surface2, RoundedCornerShape(10.dp))
            .border(1.dp, akcent, RoundedCornerShape(10.dp))
            .padding(horizontal = 10.dp, vertical = 7.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Text(w.godzina, style = Txt.note.copy(fontSize = 11.sp, fontWeight = FontWeight.Bold), color = Pal.Text, modifier = Modifier.width(58.dp))
        Column(Modifier.weight(1f)) {
            Text(
                ustLogNazwaPola(w.pole) + " = " + if (w.poprzednia != Long.MIN_VALUE)
                    ustLogWartosc(w.copy(wartosc = w.poprzednia)) + " → " + ustLogWartosc(w)
                else ustLogWartosc(w),
                style = Txt.note.copy(fontSize = 11.5.sp, fontWeight = FontWeight.Bold),
                color = if (wylRegulatora) Pal.Err else Pal.White
            )
            Text(
                (if (w.pole != ustLogNazwaPola(w.pole)) w.pole + " · " else "") + (if (w.fw.isNotEmpty()) "centrala " + w.fw else ""),
                style = Txt.note.copy(fontSize = 9.5.sp), color = Pal.TextDim
            )
        }
        Pill(
            when (w.zrodlo) { "app" -> "aplikacja"; "tg" -> "Telegram"; "www" -> "WWW"; "lan" -> "LAN"; else -> w.zrodlo },
            color = when (w.zrodlo) { "tg" -> Pal.Telegram; "app" -> Pal.Cyan; else -> Pal.TextDim },
            bg = Pal.rgba(255, 255, 255, .06f)
        )
    }
}

/** Czytelne nazwy pól (jak w zakładce Serwa / Pompa); nieznane pole → surowa nazwa. */
internal fun ustLogNazwaPola(pole: String): String = when (pole) {
    "trybRegSerw" -> "Tryb regulatora"
    "tempZadServo" -> "Temperatura zadana"
    "histerServo" -> "Histereza"
    "wyprzedzenieServo" -> "Wyprzedzenie"
    "minOdstepServo" -> "Minimalny odstęp ruchów"
    "piKp" -> "Wzmocnienie Kp (×1000)"   // [0.31.130]
    "piTi" -> "Czas całkowania Ti"
    "dolozU" -> "Próg powietrza ostrzeżenia Dołóż"
    "dolozMin" -> "Czas warunku ostrzeżenia Dołóż" // [0.31.131]
    "dolozDeficyt" -> "Deficyt temperatury ostrzeżenia" // [0.31.134]
    "dolozPrzyp" -> "Przypomnienie ostrzeżenia" // [0.31.134]
    "dolozTrend" -> "Próg trendu ostrzeżenia" // [0.31.134]
    "odchylTemp" -> "Odchylenie przyspieszające"
    "mnoznik" -> "Mnożnik korekty"
    "katMaxKlapy" -> "Kąt klapy max"
    "katMinSyberka" -> "Kąt syberka min"
    "skokKlapy" -> "Skok klapy"
    "skokSyberka" -> "Skok syberka"
    "progAlarmTemp" -> "Próg alarmu temperatury"
    "tempMinTrociniak" -> "Min. T trociniaka"
    "wybor" -> "Strategia pompy"
    "trybSerwa" -> "Tryb serw"
    else -> pole
}

private fun ustLogWartosc(w: AppModel.UstLogWpis): String {
    if (w.wartosc == Long.MIN_VALUE) return "?"
    return when (w.pole) {
        "trybRegSerw" -> "${w.wartosc} (${regTrybNazwa(w.wartosc.toInt())})"
        "wybor" -> when (w.wartosc.toInt()) { 1 -> "1 (Trociniak)"; 2 -> "2 (Kopciuch)"; 3 -> "3 (Auto)"; else -> w.wartosc.toString() }
        "trybSerwa" -> when (w.wartosc.toInt()) { 1 -> "1 (Auto)"; 2 -> "2 (Ręczny)"; 3 -> "3 (Bezpieczny)"; else -> w.wartosc.toString() }
        "tempZadServo", "histerServo", "odchylTemp", "progAlarmTemp", "tempMinTrociniak" -> "${w.wartosc} °C"
        "wyprzedzenieServo", "minOdstepServo", "piTi", "dolozMin" -> "${w.wartosc} min"
        "dolozU" -> "${w.wartosc}%" // [0.31.131]
        "piKp" -> "${w.wartosc} (= ${"%.3f".format(w.wartosc / 1000.0)})"
        "katMaxKlapy", "katMinSyberka" -> "${w.wartosc}°"
        "skokKlapy", "skokSyberka" -> "${w.wartosc} %"
        else -> w.wartosc.toString()
    }
}
