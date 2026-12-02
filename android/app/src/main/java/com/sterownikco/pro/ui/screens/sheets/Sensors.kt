package com.sterownikco.pro.ui.screens.sheets

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.sterownikco.pro.core.AppModel
import com.sterownikco.pro.core.OutdoorSource
import com.sterownikco.pro.core.PiecState
import com.sterownikco.pro.core.SensorDef
import com.sterownikco.pro.ui.screens.SolarMultiDayForecast
import com.sterownikco.pro.ui.screens.endOfDayGain
import com.sterownikco.pro.ui.screens.endOfDaySub
import com.sterownikco.pro.core.Weather
import com.sterownikco.pro.ui.components.ManualRow
import com.sterownikco.pro.ui.components.Note
import com.sterownikco.pro.ui.components.Pill
import com.sterownikco.pro.ui.components.NumRow
import com.sterownikco.pro.ui.components.SectionHeader
import com.sterownikco.pro.ui.components.Seg
import com.sterownikco.pro.ui.components.UstBtn
import com.sterownikco.pro.ui.theme.Pal
import com.sterownikco.pro.ui.theme.Txt
import com.sterownikco.pro.ui.icons.AppIcon

/* ══════════════════════════════════════════════════════════════════════════
   Arkusze czujników — port `sensorModalContent()` / `symulacjaSekcjaHtml()` /
   `MENUS.czujniki` / `MENUS.dym` / `overheat()` (Piec.html 5104-5345, 5574).
   ══════════════════════════════════════════════════════════════════════════ */

/** `.status-pill` (+ `.sim`); `.ok`/`.err` korzystają z barw `.pill`. */
@Composable
fun StatusPill(text: String, cls: String) {
    val (fg, bg) = when (cls) {
        "sim" -> Pal.Cyan to Pal.rgba(0, 212, 245, .15f)
        "err" -> Pal.Err to Pal.rgba(255, 95, 120, .18f)
        "stale" -> Pal.TextDim to Pal.rgba(148, 163, 184, .10f)
        else -> Pal.Live to Pal.rgba(74, 222, 128, .12f)
    }
    val bd = when (cls) {
        "sim" -> Pal.rgba(0, 212, 245, .4f)
        "err" -> Pal.rgba(255, 95, 120, .45f)
        "stale" -> Pal.rgba(148, 163, 184, .25f)
        else -> Pal.rgba(74, 222, 128, .35f)
    }
    Box(
        Modifier.padding(start = 6.dp)
            .background(bg, RoundedCornerShape(999.dp))
            .border(BorderStroke(1.dp, bd), RoundedCornerShape(999.dp))
            .padding(horizontal = 7.dp, vertical = 3.dp)
    ) { Text(text, style = Txt.pill, color = fg) }
}

/**
 * `symulacjaSekcjaHtml(pole, etykieta, jednostka, min, max, krok, statusKey)` —
 * przycisk „Symulacja” rozwijający panel z suwakami wartości / czasu.
 */
@Composable
fun SymUnit(m: AppModel, pole: String, etykieta: String, jednostka: String, min: Double, max: Double, krok: Double, statusKey: String = pole) {
    val S = m.S
    val simBounds = PiecState.SYM_BOUNDS[pole]
    val controlMin = simBounds?.first ?: min
    val controlMax = simBounds?.second ?: max
    val f: (Double) -> String = { v -> if (krok >= 1.0) Math.round(v).toString() else S.fmt1(v) }
    var open by remember(pole) { mutableStateOf(S.symAktywna(pole)) }
    val initialValue = S.valOf(pole, statusKey).takeIf { it.isFinite() } ?: (controlMin + controlMax) / 2.0
    var value by remember(pole) { mutableFloatStateOf(initialValue.toFloat()) }
    var czas by remember(pole) { mutableIntStateOf((S.sym[pole]?.min ?: 60).coerceIn(5, 180)) }

    Column(Modifier.fillMaxWidth().padding(top = 4.dp)) {
        SectionHeader("Symulacja — $etykieta")
        Seg(listOf(0 to "Symulacja"), current = if (open) 0 else -1, columns = 1, onPick = { open = !open })
        if (open) {
            Column(
                Modifier.fillMaxWidth().padding(top = 10.dp)
                    .background(Pal.rgba(17, 31, 53, .65f), RoundedCornerShape(12.dp))
                    .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(12.dp))
                    .padding(12.dp, 14.dp),
                verticalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                Text(
                    if (pole == "dym")
                        "⚠ TEST NA ŻYWYM STEROWNIKU: przekroczenie progu może uruchomić prawdziwy alarm i buzzer oraz poruszyć klapą i syberkiem. Wyłączenie symulacji nie kasuje alarmu natychmiast — decyduje histereza centrali."
                    else
                        "Test wysyłany do sterownika. Wartość trafia do jego normalnej logiki i może wpłynąć na rzeczywiste urządzenia.",
                    style = Txt.tiny, color = if (pole == "dym") Pal.Err else Pal.Warn,
                    modifier = Modifier.padding(bottom = 6.dp)
                )
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("Wartość", style = Txt.rowDesc, modifier = Modifier.weight(1f))
                    Text("${f(value.toDouble())} $jednostka", style = Txt.monoVal, color = Pal.White)
                }
                Slider(
                    value = value.coerceIn(controlMin.toFloat(), controlMax.toFloat()),
                    onValueChange = { v ->
                        val step = krok.toFloat().coerceAtLeast(0.1f)
                        value = min.toFloat() + Math.round((v - min.toFloat()) / step) * step
                    },
                    valueRange = controlMin.toFloat()..controlMax.toFloat(),
                    colors = SliderDefaults.colors(thumbColor = Pal.Cyan, activeTrackColor = Pal.Cyan, inactiveTrackColor = Pal.Surface3)
                )
                Row(Modifier.fillMaxWidth().padding(top = 10.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text("Czas trwania", style = Txt.rowDesc, modifier = Modifier.weight(1f))
                    Text("$czas min", style = Txt.monoVal, color = Pal.White)
                }
                Slider(
                    value = czas.toFloat(), onValueChange = { v -> czas = Math.round(v / 5f) * 5 },
                    valueRange = 5f..180f,
                    colors = SliderDefaults.colors(thumbColor = Pal.Cyan, activeTrackColor = Pal.Cyan, inactiveTrackColor = Pal.Surface3)
                )
                Row(Modifier.fillMaxWidth().padding(top = 12.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    UstBtn("Zastosuj", variant = "primary", modifier = Modifier.weight(1f), onClick = {
                        m.send("symuluj $pole ${f(value.toDouble())} $czas")
                        open = true
                        m.refreshSheet()
                    })
                    UstBtn("Wyłącz teraz", variant = "danger", modifier = Modifier.weight(1f), onClick = {
                        m.send("symuluj_stop $pole")
                        m.refreshSheet()
                    })
                }
            }
        }
        val info = when {
            S.symAktywna(pole) && m.isFbFresh && S.online ->
                "Aktywna na sterowniku — jeszcze ok. ${S.sym[pole]?.min ?: 0} min"
            S.symAktywna(pole) -> "Ostatnio zgłoszona symulacja — status sterownika nieaktualny"
            open -> "Brak aktywnej symulacji zgłoszonej przez sterownik"
            else -> ""
        }
        if (info.isNotEmpty()) {
            Text(info, style = Txt.rowDesc.copy(fontSize = 9.5.sp, fontWeight = FontWeight.Bold, lineHeight = 13.sp),
                color = Pal.Warn, modifier = Modifier.fillMaxWidth().padding(top = 6.dp).padding(vertical = 4.dp))
        }
    }
}

/** Nagłówek karty czujnika (`.sensor-full-card` → `.sensor-full-header` + stopka zakresów). */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun SensorFullCard(m: AppModel, sen: SensorDef, listStyle: Boolean, onClickHeader: (() -> Unit)? = null) {
    val S = m.S
    val cur = S.valOf(sen.id, sen.key)
    val sim = S.symAktywna(sen.id)
    val available = S.hasData(sen.key)
    val stale = !m.isFbFresh || !S.online
    val pill = when {
        sen.id == "dym" && S.hasData("dym_alarm") && S.dym_alarm -> "ALARM" to "err"
        sen.id == "dym" && !S.hasData("dym_alarm") -> "STAN ALARMU — BRAK DANYCH" to "stale"
        sim -> Pair(
            if (stale) "SYMULACJA · DANE NIEAKTUALNE" else "SYMULACJA STEROWNIKA",
            if (stale) "stale" else "sim"
        )
        sen.id == "dym" && S.hasData("dym_wlaczony") && !S.dym_wlaczony -> "WYŁ." to "stale"
        !available -> "BRAK DANYCH" to "stale"
        stale -> "NIEAKTUALNE" to "stale"
        sen.id == "dym" -> "BRAK ALARMU" to "ok"
        else -> "LIVE" to "ok"
    }
    Column(
        Modifier.fillMaxWidth().background(Pal.Surface2, RoundedCornerShape(14.dp))
            .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(14.dp))
            .then(if (onClickHeader != null) Modifier.clickable { onClickHeader() } else Modifier)
            .padding(12.dp, 14.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text(if (sen.ico.isNotEmpty()) sen.ico else "🌡️", fontSize = 20.sp)
                    Column {
                        Text(sen.name, style = Txt.cardTitle)
                        Text(
                            if (sen.id == "dym" && !listStyle) "Przetwornik optyczny MQ-2 · ADC1 GPIO36" else sen.bus,
                            style = Txt.cardDesc, modifier = Modifier.padding(top = 2.dp)
                        )
                    }
                }
            }
            Column(horizontalAlignment = Alignment.End) {
                Text(
                    (if (sim) "~" else "") + SensorDef.fmt(sen, cur) + " " + sen.unit,
                    style = Txt.monoVal.copy(fontSize = 15.sp, color = Pal.Cyan)
                )
                StatusPill(pill.first, pill.second)
            }
        }
        if (!listStyle) {
            // Trzy dlugie napisy nie mieszcza sie w jednym wierszu — Row + SpaceBetween
            // sklejal je w "…ADCMagistrala:…MQ-2Odczyt:…". FlowRow ladnie je zawija.
            FlowRow(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(10.dp),
                verticalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                Text("Zakres roboczy: ${sen.min} do ${sen.max} ${sen.unit}", style = Txt.tiny)
                Text("Magistrala: ${sen.bus.split("·")[0].trim()}", style = Txt.tiny)
                Text(
                    when {
                        sim -> "Odczyt: symulacja sterownika — używana przez jego logikę, nie pomiar fizyczny"
                        available -> if (stale) "Odczyt: ostatnia odebrana wartość (nieaktualna)" else "Odczyt: odebrany ze sterownika"
                        else -> "Odczyt: oczekiwanie na dane sterownika"
                    },
                    style = Txt.tiny.copy(color = if (sim) Pal.Warn else if (available && !stale) Pal.Live else Pal.TextDim)
                )
            }
        }
    }
}

/** `sensorModalContent(sen)` — karta telemetryczna + sekcja symulacji. */
@Composable
fun SensorModal(m: AppModel, sen: SensorDef) {
    if (sen.id == "zewn") {
        SectionHeader("Źródło kafelka Zewnętrzna")
        Seg(
            listOf(
                OutdoorSource.ZEW1 to "Zew 1 · DS18B20",
                OutdoorSource.ZEW2 to "Zew 2 · DHT22",
                OutdoorSource.POGODA to "Pogoda · Open-Meteo"
            ),
            current = m.outdoorTileSource,
            columns = 2,
            icons = mapOf(OutdoorSource.POGODA to "globe")
        ) { source -> m.chooseOutdoorTileSource(source) }
        Note("Wybór dotyczy kafelka i widżetu telefonu. Pogoda to temperatura bieżąca z prognozy Open-Meteo dla ustawionej lokalizacji (nie pomiar). Sterowanie i symulacja poniżej dotyczą Zew 1 (DS18B20).")
        NetFallbackPicker(m)
        SensorFullCard(m, sen.copy(name = "Zew 1 · DS18B20"), listStyle = false)
        SensorFullCard(m, sen.copy(
            id = "zewn_2", name = "Zew 2 · DHT22", bus = "DHT22 · temperatura",
            key = "t_zewn_2", min = -40.0, max = 80.0, step = 0.1
        ), listStyle = false)
        ForecastSourceCard(m)
    } else if (sen.id == "wilgotnosc") {
        SensorFullCard(m, sen, listStyle = false)
        NetFallbackPicker(m)
        val rh = m.weather?.current?.humidity
        val fresh = OutdoorSource.isForecastFresh(m.weatherFetchedAtWall)
        Note(
            if (rh != null && rh.isFinite() && fresh)
                "Wilgotność z internetu (Open-Meteo): " + Math.round(rh) + " % · pobrano o " + OutdoorSource.clock(m.weatherFetchedAtWall) +
                    ". Używana na kafelku tylko wtedy, gdy DHT22 nie daje odczytu lub dane centrali są nieaktualne."
            else "Brak świeżej prognozy Open-Meteo — przy braku odczytu DHT22 kafelek pokaże BRAK DANYCH."
        )
    } else {
        SensorFullCard(m, sen, listStyle = false)
    }
    if (sen.id == "ogrz") BoilerSetpointSection(m)
    if (sen.id == "panel") SolarMetricsCard(m)
    SymUnit(m, sen.id, sen.name, sen.unit, sen.min, sen.max, sen.step, sen.key)
}

/**
 * [0.31.111] Zadana temperatura pieca w arkuszu „Piec C.O. (kocioł)" — to samo ustawienie co w arkuszu Serwo
 * (sekcja „Automatyka") i w okienku po stuknięciu w obrazek pieca na Pulpicie. Wysyła `tempZadServo`
 * / `histerServo` do centrali; serwa dociągają do zadanej tylko w trybie AUTO.
 */
@Composable
fun BoilerSetpointSection(m: AppModel) {
    val S = m.S
    SectionHeader("Temperatura zadana pieca")
    NumRow("Temperatura zadana pieca", "°C — do tej temperatury serwa regulują klapę i syberek", S.tempZadServo, 0, 100, unit = "°C", known = S.hasData("tempZadServo")) { v ->
        m.commitNum("Temperatura zadana pieca", "tempZadServo", 0, 100, v)
    }
    NumRow("Histereza", "°C — pasmo bez reakcji wokół zadanej", S.histerServo, 0, 50, unit = "°C", known = S.hasData("histerServo")) { v ->
        m.commitNum("Histereza", "histerServo", 0, 50, v)
    }
    val mode = m.servoModePresentation().mode
    val modeName = mode?.let { PiecState.TRYB_NAZWA[it] } ?: "—"
    Note(
        when (mode) {
            1 -> "Tryb serw: AUTO — serwa pracują do zadanej temperatury."
            2 -> "Tryb serw: RĘCZNY — serwa stoją w pozycji ręcznej i NIE regulują do zadanej. Przełącz na Auto w arkuszu Serwo."
            3 -> "Tryb serw: BEZPIECZNY — serwa w pozycji bezpiecznej; regulacja do zadanej wyłączona."
            else -> "Tryb serw: $modeName — oczekiwanie na stan z centrali."
        }
    )
    UstBtn("Otwórz arkusz Serwo (tryb Auto / Ręczny)", onClick = { m.openSheet("serwo") })
}

/** [0.31.103] Wspólny przełącznik: brak odczytu czujnika → automatycznie wartość z internetu (z globusem). */
@Composable
fun NetFallbackPicker(m: AppModel) {
    SectionHeader("Gdy czujnik nie daje odczytu")
    Seg(
        listOf(true to "Auto · z internetu", false to "Pokaż brak danych"),
        current = m.netFallback,
        icons = mapOf(true to "globe")
    ) { on -> m.chooseNetFallback(on) }
    Note("Dotyczy temperatury zewnętrznej (Zew 1 / Zew 2) i wilgotności — na kafelku i w widżecie. Wartość zastępcza ma mały globus i plakietkę PROGNOZA; nie wpływa na sterowanie piecem.")
}

/** [0.31.102] Karta trzeciego źródła: temperatura bieżąca Open-Meteo (prognoza, nie pomiar). */
@Composable
fun ForecastSourceCard(m: AppModel) {
    val cur = m.weather?.current
    val temp = cur?.temp ?: Double.NaN
    val fetchedAt = m.weatherFetchedAtWall
    val fresh = OutdoorSource.isForecastFresh(fetchedAt)
    val pill = when {
        m.weatherBusy -> "POBIERANIE…" to Pal.TextDim
        !temp.isFinite() -> "BRAK PROGNOZY" to Pal.TextDim
        !fresh -> "PROGNOZA NIEAKTUALNA" to Pal.Warn
        else -> "PROGNOZA" to Pal.Live
    }
    fun f1(v: Double?) = if (v != null && v.isFinite()) String.format(java.util.Locale.US, "%.1f", v) else "—"
    Column(
        Modifier.fillMaxWidth().background(Pal.Surface2, RoundedCornerShape(14.dp))
            .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(14.dp))
            .padding(12.dp, 14.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Row(Modifier.weight(1f), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                AppIcon("globe", size = 22.dp, tint = Pal.Cyan)
                Column {
                    Text("Pogoda · Open-Meteo", style = Txt.cardTitle)
                    Text("prognoza · temperatura bieżąca (2 m)", style = Txt.rowDesc, color = Pal.TextDim)
                }
            }
            Pill(pill.first, color = pill.second, bg = pill.second.copy(alpha = .14f))
        }
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text(f1(temp), style = Txt.diagVal, color = if (temp.isFinite()) Pal.Text else Pal.TextDim)
            Text(" °C", style = Txt.rowDesc, color = Pal.TextDim)
            Spacer(Modifier.weight(1f))
            Text(
                if (cur == null) "odczuwalna —" else "odczuwalna " + f1(cur.feelsLike) + " °C",
                style = Txt.rowDesc, color = Pal.TextDim
            )
        }
        Text(
            if (fetchedAt > 0L) "Pobrano o " + OutdoorSource.clock(fetchedAt) + " · odświeżanie co ok. 30 min gdy aplikacja działa; widżet używa ostatniego pobrania."
            else "Jeszcze nie pobrano prognozy — sprawdź łączność z internetem i lokalizację w Ustawieniach.",
            style = Txt.tiny, color = if (fresh || fetchedAt <= 0L) Pal.TextDim else Pal.Warn
        )
        UstBtn("Odśwież prognozę", onClick = { m.refreshWeather(force = true, announce = true) }, enabled = !m.weatherBusy)
    }
}

/** `MENUS.czujniki` — lista 10 czujników + podsumowanie magistral. */
@Composable
fun SensorListSheet(m: AppModel) {
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Column(
            Modifier.fillMaxWidth().background(Pal.Surface2, RoundedCornerShape(12.dp))
                .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(12.dp)).padding(12.dp, 14.dp)
        ) {
            Text("MAGISTRALA CZUJNIKÓW TELEMETRYCZNYCH", style = Txt.diagLbl)
            val received = SensorDef.ALL.count { m.S.hasData(it.key) }
            Text("$received / ${SensorDef.ALL.size} odczytów odebranych", style = Txt.diagVal, modifier = Modifier.padding(top = 4.dp))
            Text(
                if (received == 0) "Oczekiwanie na rzeczywiste dane sterownika."
                else "Licznik dotyczy pól z ostatniej odpowiedzi Firebase; brak pola nie jest zastępowany wartością przykładową.",
                style = Txt.diagSub, modifier = Modifier.padding(top = 4.dp)
            )
        }
        Note("Symulacje są wysyłane do sterownika i używane przez jego normalną logikę; wartości symulowane są oznaczone i pomijane w historii. Test dymu może uruchomić prawdziwy alarm, buzzer oraz ruch serw.")
        SensorDef.ALL.forEach { sen ->
            Column(Modifier.fillMaxWidth()) {
                SensorFullCard(m, sen, listStyle = true)
                SymUnit(m, sen.id, sen.name, sen.unit, sen.min, sen.max, sen.step, sen.key)
            }
        }
    }
}

/** `MENUS.dym` — karta MQ-2 + progi alarmu + cykl pracy czujnika. */
@Composable
fun DymSheet(m: AppModel) {
    val S = m.S
    val sen = SensorDef.byId("dym")!!
    SensorFullCard(m, sen, listStyle = false)
    SectionHeader("Ustawienia alarmu dymu")
    NumRow("Próg alarmu", "Surowy odczyt ADC czujnika (0-4095)", S.progAlarmDym, 0, 4095, known = S.hasData("progAlarmDym")) { v ->
        m.commitNum("Próg alarmu", "progAlarmDym", 0, 4095, v)
    }
    SectionHeader("Aktywacja od temperatury pieca")
    NumRow("Próg temperatury", "°C — poniżej tej temp. pieca czujnik jest wyłączony (histereza 3°C)", S.dymProgTemp, 0, 200, unit = "°C", known = S.hasData("dymProgTemp")) { v ->
        m.commitNum("Próg temperatury", "dymProgTemp", 0, 200, v)
    }
    Row(Modifier.fillMaxWidth().padding(vertical = 5.dp)) {
        Text("Tryb pracy po aktywacji", style = Txt.rowLabel, modifier = Modifier.weight(1f))
    }
    val smokeModePresentation = m.smokeModePresentation()
    Seg(listOf(0 to "Impulsowo", 1 to "Ciągle"), current = smokeModePresentation.mode ?: -1, onPick = { v ->
        m.setSmokeMode(v)
    })
    if (smokeModePresentation.awaitingStatus) {
        Note("Sterownik potwierdził zmianę trybu; oczekuję na świeży odczyt centrali.")
    }
    SectionHeader("Cykl pracy czujnika (tryb Impulsowo)")
    NumRow("Czas WŁ.", "s — rozgrzewanie + pomiar", S.dymCzasOn, 20, 600, unit = "s", known = S.hasData("dymCzasOn")) { v -> m.commitNum("Czas WŁ.", "dymCzasOn", 20, 600, v) }
    NumRow("Czas WYŁ.", "s — między pomiarami", S.dymCzasOff, 10, 600, unit = "s", known = S.hasData("dymCzasOff")) { v -> m.commitNum("Czas WYŁ.", "dymCzasOff", 10, 600, v) }
    NumRow("Czas stabilizacji", "s — część Czasu WŁ. zanim odczyt zaufany (dotyczy obu trybów)", S.dymCzasStabilizacji, 5, 590, unit = "s", known = S.hasData("dymCzasStabilizacji")) { v ->
        m.commitNum("Czas stabilizacji", "dymCzasStabilizacji", 5, 590, v)
    }
    SymUnit(m, "dym", "Dym", "ADC", 0.0, 4095.0, 1.0)
}

/** `overheat(panel)` — próg przegrzania pieca / kolektora. */
@Composable
fun OverheatSheet(m: AppModel, panel: Boolean) {
    val S = m.S
    if (panel) SolarMetricsCard(m)
    SectionHeader("Zabezpieczenie przed przegrzaniem")
    Note("Wspólny próg dla pieca C.O. i panelu słonecznego — histereza: piec -10°C, panel -4°C.")
    NumRow("Próg alarmu przegrzania", "°C", S.progAlarmTemp, 0, 100, unit = "°C", known = S.hasData("progAlarmTemp")) { v ->
        m.commitNum("Próg alarmu przegrzania", "progAlarmTemp", 0, 100, v)
    }
    if (panel) SymUnit(m, "panel", "Panel słoneczny", "°C", -30.0, 160.0, 0.5)
    else SymUnit(m, "ogrz", "Piec C.O.", "°C", 0.0, 160.0, 0.5)
}

@Composable
private fun SolarMetricsCard(m: AppModel) {
    // [0.31.30] Czy do końca doby zostało jeszcze słońce — ten sam warunek co karta
    // „DO KOŃCA DNIA” na ekranie Pogoda. Bez tego po zachodzie wychodziło „+0,0 °C”,
    // co czyta się jak awaria modelu, a jest poprawnym wynikiem.
    val sunnyHours = m.weather?.hourly.orEmpty()
    val sunLeft = Weather.sunLeftToday(sunnyHours)
    val s = m.S
    val solar = m.solar
    val panelTemp = s.valOf("panel", "t_panel")
    val outsideTemp = s.valOf("zewn", "t_zewn")
    val panelSim = s.symAktywna("panel")
    val outsideSim = s.symAktywna("zewn")
    val deltaKnown = s.hasData("t_panel") && s.hasData("t_zewn") && !panelSim && !outsideSim
    val delta = if (deltaKnown) s.t_panel - s.t_zewn else Double.NaN
    val panelText = if (panelTemp.isFinite()) (if (panelSim) "~" else "") + s.fmt1(panelTemp) + "°C" else "—"
    val outsideText = if (outsideTemp.isFinite()) (if (outsideSim) "~" else "") + s.fmt1(outsideTemp) + "°C" else "—"

    Column(
        Modifier.fillMaxWidth()
            .background(Pal.Surface2, RoundedCornerShape(12.dp))
            .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(12.dp))
            .padding(horizontal = 12.dp, vertical = 8.dp)
    ) {
        Text("BILANS SOLARNY", style = Txt.diagLbl)
        Spacer(Modifier.height(2.dp))
        // [0.31.28] Każda liczba mówi wprost, skąd pochodzi: „zmierzone" to czujnik,
        // „szacunek" to wyliczenie z prognozy. Zniknęły sumy narastające — nie dały
        // się obronić (sumowały każdy drobny wzrost, także szum czujnika).
        SolarMetricRow("Panel teraz / powietrze", "$panelText / $outsideText")
        SolarMetricRow(
            "Różnica panel − powietrze",
            if (delta.isFinite()) (if (delta >= 0) "+" else "") + s.fmt1(delta) + "°C" else "brak danych"
        )
        // [0.31.32] Ze znakiem i bez kłamstwa „brak próbek z dziś”, gdy próbki są.
        SolarMetricRow(
            if (solar.todayHasData && solar.todayGain < -0.05) "Spadek dziś · zmierzone"
            else "Zysk dziś · zmierzone",
            when {
                !solar.todayHasData -> "brak próbek z dziś"
                solar.todayGain > 0.05 -> "+${s.fmt1(solar.todayGain)}°C"
                solar.todayGain < -0.05 -> "−${s.fmt1(-solar.todayGain)}°C"
                else -> "0.0°C · bez zmian"
            }
        )
        // [0.31.79] Wartość i opis bierzemy z FUNKCJI, których używa kafelek
        // „DO KOŃCA DNIA" (Weather.kt). Do 0.31.78 arkusz miał własny when-branch:
        // pokazywał samo „bez słońca do końca dnia" (bez liczby), a po zachodzie
        // gubił wartość całkowicie — więc karta +0,1 °C nie miała odpowiednika.
        // [0.31.80] Opis w OSOBNEJ linii, nie doklejony do liczby. Zmierzone:
        // „+0,1°C · bez słońca · woda się jeszcze ociepla do północy" to 459 dp
        // przy 308 dp miejsca (360 dp ekranu), a wiersz ma maxLines = 1 — kończył
        // się więc wielokropkiem. Teraz liczba jest sama (identyczna jak w kafelku),
        // a opis pod spodem ma całą szerokość.
        run {
            val v = endOfDayGain(solar, sunLeft)
            val sub = endOfDaySub(solar, sunLeft)
            SolarMetricRow("Do końca dnia · szacunek", v, sub)
        }
        // [0.31.77] Wiersz „Pobrania ciepłej wody" usunięty razem z kafelkiem
        // na karcie BILANS — powód: zgadywanie ze spadku temperatury, nie pomiar.
        // [0.31.78] Nota poprawiona językowo: było „z chmury, co minutę, także
        // gdy aplikacja była zamknięta" (zawiłe) i „Zysk = o ile °C ogrzała się
        // woda" (mieszanie pojęć: zysk to różnica, nie wartość).
        Text(
            // [0.31.35] „Zmierzone" liczy się też z historii chmury (co minutę),
            // a nie tylko z próbek zebranych przy otwartej aplikacji.
            // [0.31.36] Woda liczona z czujnika ZBIORNIKA (wcześniej brany był kolektor),
            // a pobranie to spadek podtrzymany, nie pojedyncze drgnięcie o 0,3 °C.
            "Zysk = różnica temperatur wody w zbiorniku słonecznym 100 l na dachu " +
                "(czujnik w zbiorniku, nie bojler pieca): ostatni odczyt minus pierwszy " +
                "z dzisiaj. Minus = woda się wychłodziła. „Zmierzone” pochodzi " +
                "z czujnika — z chmury, co minutę, także gdy aplikacja była zamknięta. " +
                "„Szacunek” to wyliczenie z prognozy słońca, nie pomiar. Liczby pobrań " +
                "wody tu nie ma: w telemetrii nie ma sygnału zaworu, więc każde " +
                "wykrywanie pobrania byłoby zgadywaniem.",
            fontSize = 7.5.sp, color = Pal.TextDim2, lineHeight = 10.sp,
            modifier = Modifier.padding(top = 6.dp)
        )
        SolarMultiDayForecast(m)
    }
}

@Composable
private fun SolarMetricRow(title: String, value: String, sub: String = "") {
    Column {
        Box(Modifier.fillMaxWidth().height(1.dp).background(Pal.Border))
        Row(
            Modifier.fillMaxWidth().padding(vertical = 8.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                title,
                style = Txt.rowLabel.copy(fontSize = 9.5.sp, lineHeight = 12.sp),
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f)
            )
            Text(
                value,
                style = Txt.monoVal.copy(fontSize = 9.5.sp, lineHeight = 12.sp, color = Color(0xFFFFD32A)),
                textAlign = TextAlign.End,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.padding(start = 8.dp)
            )
        }
        // [0.31.80] Opcjonalny opis pod liczbą — cała szerokość wiersza, więc nie
        // konkuruje z tytułem o miejsce i nie kończy się wielokropkiem.
        if (sub.isNotEmpty()) {
            Text(
                sub,
                fontSize = 8.5.sp, lineHeight = 11.sp, color = Pal.TextDim2,
                modifier = Modifier.padding(bottom = 8.dp)
            )
        }
    }
}
