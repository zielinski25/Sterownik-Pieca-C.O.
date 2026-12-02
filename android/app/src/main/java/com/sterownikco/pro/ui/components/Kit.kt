package com.sterownikco.pro.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import kotlinx.coroutines.delay
import com.sterownikco.pro.ui.icons.AppIcon
import com.sterownikco.pro.ui.theme.Dimens
import com.sterownikco.pro.ui.theme.Pal
import com.sterownikco.pro.ui.theme.Txt

/* ══════════════════════════════════════════════════════════════════════════
   KIT — odpowiedniki pomocników DOM z Piec.html:
   `h('div','card')`, `sectionHeader`, `note`, `seg`, `ust-btn`, `row`,
   `numInput`, `toggleRow`, `slider`, `.pill`, `.badge`.
   ══════════════════════════════════════════════════════════════════════════ */

/** `.card` — karta z `--surface`, radius 16, border `--border`. */
@Composable
fun Card(
    modifier: Modifier = Modifier,
    bg: Color = Pal.Surface,
    contentPadding: androidx.compose.foundation.layout.PaddingValues = PaddingValues(12.dp, 11.dp),
    content: @Composable ColumnScope.() -> Unit
) {
    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(bg, RoundedCornerShape(Dimens.radiusCard))
            .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(Dimens.radiusCard))
            .padding(contentPadding),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) { content() }
}

@Composable
fun SectionHeader(text: String, modifier: Modifier = Modifier) {
    Row(modifier = modifier.fillMaxWidth().padding(top = 2.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(text.uppercase(), style = Txt.secHead)
        Spacer(Modifier.size(8.dp))
        Box(Modifier.weight(1f).height(1.dp).background(Pal.Border))
    }
}

@Composable
fun Note(text: String, modifier: Modifier = Modifier) {
    Text(text, style = Txt.note, modifier = modifier.fillMaxWidth().background(
        Pal.Surface2, RoundedCornerShape(10.dp)).padding(10.dp, 9.dp))
}

@Composable
fun Pill(text: String, color: Color = Pal.Cyan, bg: Color = Pal.rgba(0, 212, 245, .12f), modifier: Modifier = Modifier) {
    Box(
        modifier = modifier.background(bg, RoundedCornerShape(999.dp)).padding(horizontal = 7.dp, vertical = 3.dp)
    ) { Text(text, style = Txt.pill, color = color) }
}

/** `.seg` — segmentowany wybór (44 px wys., aktywny = cyjan tło #00131F). */
@Composable
fun <T> Seg(
    options: List<Pair<T, String>>,
    current: T,
    columns: Int = options.size,
    icons: Map<T, String> = emptyMap(),
    onPick: (T) -> Unit
) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        options.chunked(columns).forEach { rowItems ->
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.fillMaxWidth()) {
                rowItems.forEach { (v, label) ->
                    val on = v == current
                    val fg = if (on) Color(0xFF00131F) else Pal.TextDim
                    Box(
                        modifier = Modifier.weight(1f).height(36.dp)
                            .background(if (on) Pal.Cyan else Pal.Surface2, RoundedCornerShape(10.dp))
                            .border(BorderStroke(1.dp, if (on) Pal.Cyan else Pal.Border), RoundedCornerShape(10.dp))
                            .clickable { onPick(v) },
                        contentAlignment = Alignment.Center
                    ) {
                        val icon = icons[v]
                        if (icon != null) {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                                AppIcon(icon, size = 15.dp, tint = fg)
                                Text(label, style = Txt.seg, color = fg, textAlign = TextAlign.Center)
                            }
                        } else {
                            Text(label, style = Txt.seg, color = fg, textAlign = TextAlign.Center)
                        }
                    }
                }
            }
        }
    }
}

/** `.ust-btn` — przycisk ustawień (42 px). `variant`: primary | danger | plain. */
@Composable
fun UstBtn(
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    variant: String = "plain",
    enabled: Boolean = true
) {
    val bg = when (variant) {
        "primary" -> Pal.rgba(0, 212, 245, .16f)
        "danger" -> Pal.rgba(255, 95, 120, .16f)
        else -> Pal.Surface2
    }
    val bd = when (variant) {
        "primary" -> Pal.Cyan; "danger" -> Pal.Err; else -> Pal.BorderStrong
    }
    val fg = when (variant) {
        "primary" -> Pal.Cyan; "danger" -> Pal.Err; else -> Pal.Text
    }
    Box(
        modifier = modifier.height(42.dp).background(if (enabled) bg else bg.copy(alpha = bg.alpha * .4f), RoundedCornerShape(11.dp))
            .border(BorderStroke(1.dp, if (enabled) bd else Pal.Border), RoundedCornerShape(11.dp))
            .clickable(enabled = enabled) { onClick() }
            .padding(horizontal = 12.dp),
        contentAlignment = Alignment.Center
    ) { Text(label, style = Txt.btn, color = fg, textAlign = TextAlign.Center) }
}

/** `.row` — wiersz etykieta + kontrolka (nazwa + opis pod spodem). */
@Composable
fun RowLabel(name: String, desc: String?, trailing: @Composable () -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Column(Modifier.weight(1f)) {
            Text(name, style = Txt.rowLabel)
            if (!desc.isNullOrEmpty()) Text(desc, style = Txt.rowDesc)
        }
        trailing()
    }
}

/**
 * [0.31.127] Nastawa liczbowa BEZ wpisywania i BEZ przycisku „Ustaw”: wiersz [−] [wartość] [+].
 *  - „−” / „+” wysyłają od razu `ustaw <pole> <wartość±krok>`;
 *  - dotknięcie wartości otwiera listę do wyboru (zakres min–max), wybór = natychmiastowa wysyłka;
 *  - po wysłaniu wiersz pokazuje wartość DOCELOWĄ (echo) z podpisem „Wysyłanie…”, aż świeży status
 *    centrali ją potwierdzi (albo po 15 s echo znika i wraca wartość z centrali — czyli uczciwie widać,
 *    że się nie udało). Bez tego pole wracało do starej wartości na 8–30 s i wyglądało na niezapisane,
 *    dopóki karty nie zamknęło się i nie otworzyło ponownie.
 * Krok: 1 dla zakresów do 300, 5 do 1000, 10 powyżej (np. próg ADC 0–4095).
 */
@Composable
fun NumRow(
    name: String,
    desc: String?,
    value: Int,
    min: Int,
    max: Int,
    known: Boolean = true,
    unit: String = "",
    onCommit: (Int) -> Unit
) {
    var pending by remember { mutableStateOf<Int?>(null) }
    var open by remember { mutableStateOf(false) }
    // Status dogonił echo — zdejmij echo, dalej pokazujemy prawdę z centrali.
    LaunchedEffect(pending, value) { if (pending != null && value == pending) pending = null }
    // Brak potwierdzenia w 15 s — zdejmij echo (UI wróci do stanu z centrali).
    LaunchedEffect(pending) {
        val cel = pending ?: return@LaunchedEffect
        delay(15_000)
        if (pending == cel) pending = null
    }
    val shown = pending ?: value
    val step = numStep(min, max)
    val unitSp = if (unit.isEmpty()) "" else (if (unit == "°" || unit == "%") unit else " $unit")
    fun wyslij(v: Int) {
        val c = v.coerceIn(min, max)
        if (c == shown && pending == null) return
        pending = c
        onCommit(c)
    }
    RowLabel(name, if (pending != null) "Wysyłanie $pending$unitSp… czekam na potwierdzenie centrali" else desc) {
        NumMiniBtn("−", enabled = known && shown > min) { wyslij(shown - step) }
        Box(
            Modifier.width(64.dp).height(38.dp)
                .background(if (pending != null) Pal.rgba(0, 212, 245, .16f) else Pal.Surface2, RoundedCornerShape(9.dp))
                .border(BorderStroke(1.dp, if (pending != null) Pal.Cyan else Pal.BorderStrong), RoundedCornerShape(9.dp))
                .clickable(enabled = known) { open = true },
            contentAlignment = Alignment.Center
        ) {
            Text(
                if (known) "$shown$unitSp" else "—",
                style = Txt.inp.copy(fontSize = 13.sp, textAlign = TextAlign.Center),
                color = if (!known) Pal.TextDim else if (pending != null) Pal.Cyan else Pal.White
            )
        }
        NumMiniBtn("+", enabled = known && shown < max) { wyslij(shown + step) }
    }
    if (open) {
        NumPickerDialog(name, desc, shown, min, max, step, unitSp, onDismiss = { open = false }) { v ->
            open = false
            wyslij(v)
        }
    }
}

/** Krok dla „−/+” i listy wyboru: 1 (zakres ≤ 300), 5 (≤ 1000), 10 (np. ADC 0–4095). */
internal fun numStep(min: Int, max: Int): Int {
    val zakres = max - min
    return when {
        zakres <= 300 -> 1
        zakres <= 1000 -> 5
        else -> 10
    }
}

@Composable
private fun NumMiniBtn(label: String, enabled: Boolean, onClick: () -> Unit) {
    Box(
        Modifier.size(38.dp)
            .background(if (enabled) Pal.Surface2 else Pal.Surface2.copy(alpha = .4f), RoundedCornerShape(9.dp))
            .border(BorderStroke(1.dp, if (enabled) Pal.BorderStrong else Pal.Border), RoundedCornerShape(9.dp))
            .clickable(enabled = enabled) { onClick() },
        contentAlignment = Alignment.Center
    ) { Text(label, style = Txt.btn.copy(fontSize = 16.sp), color = if (enabled) Pal.Text else Pal.TextDim) }
}

/** Lista wartości min..max (co `step`, zawsze z wartością bieżącą); dotknięcie = wybór i wysyłka. */
@Composable
fun NumPickerDialog(
    name: String,
    desc: String?,
    current: Int,
    min: Int,
    max: Int,
    step: Int,
    unitSp: String,
    onDismiss: () -> Unit,
    onPick: (Int) -> Unit
) {
    val values = remember(min, max, step, current) {
        val l = ArrayList<Int>()
        var v = min
        while (v <= max) { l += v; v += step }
        if (l.last() != max) l += max
        if (current in min..max && current !in l) { l += current; l.sort() }
        l
    }
    val idx = values.indexOf(current).coerceAtLeast(0)
    val listState = rememberLazyListState(initialFirstVisibleItemIndex = (idx - 3).coerceAtLeast(0))
    Dialog(onDismissRequest = onDismiss) {
        Column(
            Modifier.fillMaxWidth()
                .background(Pal.Surface2, RoundedCornerShape(16.dp))
                .border(1.dp, Pal.BorderStrong, RoundedCornerShape(16.dp))
                .padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(name, style = Txt.sheetTitle)
            if (!desc.isNullOrEmpty()) Text(desc, style = Txt.rowDesc)
            Text("Zakres $min–$max$unitSp · dotknij wartość — zostanie wysłana od razu", style = Txt.note.copy(fontSize = 9.5.sp), color = Pal.TextDim)
            LazyColumn(state = listState, modifier = Modifier.fillMaxWidth().height(300.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                items(values.size) { i ->
                    val v = values[i]
                    val on = v == current
                    Box(
                        Modifier.fillMaxWidth().height(40.dp)
                            .background(if (on) Pal.Cyan else Color(0xFF040911), RoundedCornerShape(9.dp))
                            .border(BorderStroke(1.dp, if (on) Pal.Cyan else Pal.Border), RoundedCornerShape(9.dp))
                            .clickable { onPick(v) },
                        contentAlignment = Alignment.Center
                    ) {
                        Text("$v$unitSp" + (if (on) "  ✓" else ""), style = Txt.inp.copy(fontSize = 14.sp), color = if (on) Color(0xFF00131F) else Pal.White)
                    }
                }
            }
            UstBtn("Anuluj", onClick = onDismiss, modifier = Modifier.fillMaxWidth())
        }
    }
}

/** `.chk` — pole zaznaczenia w stylu panelu. */
@Composable
fun CheckRow(
    name: String,
    desc: String?,
    checked: Boolean,
    known: Boolean = true,
    onChange: (Boolean) -> Unit
) {
    RowLabel(name, desc) {
        Box(
            modifier = Modifier.size(24.dp).background(
                if (known && checked) Pal.Cyan else Pal.Surface2, RoundedCornerShape(7.dp)
            ).border(BorderStroke(1.dp, if (known && checked) Pal.Cyan else Pal.BorderStrong), RoundedCornerShape(7.dp))
                .clickable(enabled = known) { onChange(!checked) },
            contentAlignment = Alignment.Center
        ) {
            if (known && checked) AppIcon("check", size = 15.dp, tint = Color(0xFF00131F))
            else if (!known) Text("?", style = Txt.rowDesc, color = Pal.TextDim)
        }
    }
}

/**
 * [0.31.23] CheckRow dla stanu, który mieszka w CENTRALI, a nie w aplikacji.
 *
 * Problem, który to naprawia: klik w CheckRow wysyła komendę i dostaje ACK
 * w ~0,3–2 s, ale sam kwadracik czyta wyłącznie status, który przychodzi
 * co 8 s. Efekt: toast „Potwierdzone przez sterownik", a kwadracik pusty
 * jeszcze przez kilka sekund — wygląda jak zepsuty.
 *
 * Rozwiązanie: po kliknięciu kwadracik pokazuje stan DOCELOWY (echo), podpis
 * mówi „Wysyłanie…". Gdy przyjdzie świeży status zgodny z echem — echo znika
 * i zostaje prawda z centrali. Jeśli w 12 s nic nie przyjdzie, echo znika samo
 * i UI wraca do stanu z centrali (czyli uczciwie pokazuje, że się nie udało).
 */
@Composable
fun CheckRowEcho(
    name: String,
    desc: String?,
    device: Boolean,
    known: Boolean = true,
    pendingText: String = "Wysyłanie… czekam na potwierdzenie centrali",
    onSend: (Boolean) -> Unit
) {
    var pending by remember { mutableStateOf<Boolean?>(null) }

    // Status dogonił echo — zdejmij echo, dalej pokazujemy prawdę z centrali.
    LaunchedEffect(pending, device) {
        if (pending != null && device == pending) pending = null
    }
    // Brak potwierdzenia w 12 s — zdejmij echo (UI wroci do stanu z centrali).
    LaunchedEffect(pending) {
        val cel = pending ?: return@LaunchedEffect
        delay(12_000)
        if (pending == cel) pending = null
    }

    CheckRow(
        name = name,
        desc = if (pending != null) pendingText else desc,
        checked = pending ?: device,
        known = known
    ) { v ->
        pending = v
        onSend(v)
    }
}

/** `.slider` — suwak z etykietą i wartością (panel: `<div class="h"><span>…</span><b></b></div>`). */
@Composable
fun SliderRow(
    name: String,
    value: Float,
    min: Float,
    max: Float,
    step: Float?,
    fmt: (Float) -> String,
    onValue: (Float) -> Unit,
    onCommit: ((Float) -> Unit)? = null
) {
    var v by remember(value) { mutableFloatStateOf(value) }
    Column(Modifier.fillMaxWidth().padding(vertical = 2.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text(name, style = Txt.rowLabel, modifier = Modifier.weight(1f))
            Text(fmt(v), style = Txt.monoVal, color = Pal.White)
        }
        Slider(
            value = v,
            onValueChange = { n -> v = if (step != null && step > 0f) (Math.round(n / step) * step) else n; onValue(v) },
            valueRange = min..max,
            colors = SliderDefaults.colors(thumbColor = Pal.Cyan, activeTrackColor = Pal.Cyan, inactiveTrackColor = Pal.Surface3)
        )
        if (onCommit != null) {
            UstBtn("Zastosuj", onClick = {
                onCommit(v)
            }, variant = "primary", modifier = Modifier.fillMaxWidth())
        }
    }
}

/** Nagłówek karty ustawień z ikoną (`.setcard`: 36 px ikona, tytuł 11.5, opis 8.8). */
@Composable
fun SetCard(
    icon: String,
    title: String,
    desc: String,
    tint: Color = Pal.Cyan,
    modifier: Modifier = Modifier,
    onClick: (() -> Unit)? = null,
    trailing: (@Composable () -> Unit)? = null
) {
    Row(
        modifier = modifier.fillMaxWidth()
            .background(Pal.Surface, RoundedCornerShape(Dimens.radiusCard))
            .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(Dimens.radiusCard))
            .then(if (onClick != null) Modifier.clickable { onClick() } else Modifier)
            .padding(11.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Box(
            modifier = Modifier.size(36.dp).background(
                Brush.linearGradient(listOf(Pal.rgba(0, 212, 245, .16f), Color.Transparent)),
                RoundedCornerShape(11.dp)
            ).border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(11.dp)),
            contentAlignment = Alignment.Center
        ) { AppIcon(icon, size = 19.dp, tint = tint) }
        Column(Modifier.weight(1f)) {
            Text(title, style = Txt.cardTitle)
            Text(desc, style = Txt.cardDesc)
        }
        if (trailing != null) trailing() else AppIcon("next", size = 16.dp, tint = Pal.TextDim2)
    }
}

/** `.btnrow` z `manualRow(prefix)` — wymuszenie ręczne + powrót do Auto. */
@Composable
fun ManualRow(
    prefix: String,
    onSend: (String) -> Unit,
    modifier: Modifier = Modifier,
    selectedCommand: String? = null
) {
    Row(modifier = modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        listOf("Wymuś WŁ." to prefix + "_wl", "Wymuś WYŁ." to prefix + "_wyl", "Auto" to prefix + "_auto")
            .forEach { (label, cmd) ->
                Box(Modifier.weight(1f)) {
                    UstBtn(
                        label = label,
                        onClick = { onSend(cmd) },
                        modifier = Modifier.fillMaxWidth(),
                        variant = if (cmd == selectedCommand) "primary" else "plain"
                    )
                }
            }
    }
}
