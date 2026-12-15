package com.sterownikco.pro.ui.screens.sheets

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import com.sterownikco.pro.core.AppModel
import com.sterownikco.pro.core.MixerRules
import com.sterownikco.pro.core.ServoPositionAxis
import com.sterownikco.pro.core.ServoPositionPreview
import com.sterownikco.pro.ui.components.CheckRowEcho
import com.sterownikco.pro.ui.components.ManualRow
import com.sterownikco.pro.ui.components.Note
import com.sterownikco.pro.ui.components.NumRow
import com.sterownikco.pro.ui.components.Pill
import com.sterownikco.pro.ui.components.RowLabel
import com.sterownikco.pro.ui.components.SectionHeader
import com.sterownikco.pro.ui.components.Seg
import com.sterownikco.pro.ui.components.SliderRow
import com.sterownikco.pro.ui.components.UstBtn
import com.sterownikco.pro.ui.theme.Pal
import com.sterownikco.pro.ui.theme.Txt
import kotlinx.coroutines.delay

/* ══════════════════════════════════════════════════════════════════════════
   Arkusze sterowania: `MENUS.pompa` / `serwo` / `mieszadlo` / `czas`
   (Piec.html 5386-5562) — karty strategii, diagramy trociniaka/kopciucha,
   panel ręczny serwa, override i RTC.
   ══════════════════════════════════════════════════════════════════════════ */

/** `.pump-strat-opt` (`.on` = cyan 15 % + poświata `--cyan-glow`). */
@Composable
private fun RowScope.StratOpt(ico: String, title: String, sub: String, on: Boolean, onClick: () -> Unit) {
    Column(
        Modifier.weight(1f).background(
            if (on) Pal.rgba(0, 212, 245, .15f) else Pal.Surface2, RoundedCornerShape(12.dp)
        ).border(BorderStroke(1.dp, if (on) Pal.Cyan else Pal.Border), RoundedCornerShape(12.dp))
            .clickable { onClick() }.padding(horizontal = 6.dp, vertical = 10.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(2.dp)
    ) {
        Text(ico, fontSize = 16.sp, modifier = Modifier.padding(bottom = 4.dp))
        Text(title, fontSize = 9.5.sp, fontWeight = FontWeight.ExtraBold, color = Pal.White)
        Text(sub, fontSize = 7.5.sp, color = Pal.TextDim, modifier = Modifier.padding(top = 2.dp))
    }
}

/** `.pump-diagram-box` — kontener diagramu (rgba(14,23,38,.75), radius 14). */
@Composable
private fun DiagramBox(content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier.fillMaxWidth().padding(vertical = 10.dp)
            .background(Color(0xBF0E1726), RoundedCornerShape(14.dp))
            .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(14.dp))
            .padding(12.dp, 14.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
        content = content
    )
}

@Composable
private fun DiagHead(title: String, right: String) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Text(title, fontSize = 9.sp, fontWeight = FontWeight.ExtraBold, color = Pal.Cyan, modifier = Modifier.weight(1f))
        Text(right, fontSize = 8.sp, color = Pal.TextDim)
    }
}

/** `MENUS.pompa` — strategie Trociniak / Kopciuch / Auto + diagramy + nastawy. */
@Composable
fun PompaSheet(m: AppModel) {
    val S = m.S
    val modePresentation = m.pumpModePresentation()
    val wybor = modePresentation.mode ?: -1
    val modeKnown = modePresentation.mode != null
    Note("Wybierz strategię pracy pompy. TROCINIAK: cykl Czas ON / Czas OFF, gdy piec ma co najmniej \"Temp MIN cyklu\" (centrala 3.58.28, domyślnie 40 °C). KOPCIUCH: załącza przy Temp START, wyłącza przy Temp STOP. AUTO: osobny tryb — pompa pracuje przy piecu powyżej 55 °C aż do ustabilizowania powrotu, potem przerwa Czas OFF; poniżej 55 °C stoi.")
    if (!modeKnown) Note("Aktualny tryb: oczekiwanie na odczyt z centrali.")
    Row(Modifier.fillMaxWidth().padding(vertical = 10.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        StratOpt("⏱️", "TROCINIAK", "Tryb Czasowy", wybor == 1) {
            m.setPumpMode(1)
        }
        StratOpt("🌡️", "KOPCIUCH", "Temperaturowy", wybor == 2) {
            m.setPumpMode(2)
        }
        StratOpt("⚡", "AUTO", "Inteligentny", wybor == 3) {
            m.setPumpMode(3)
        }
    }
    if (modePresentation.awaitingStatus) {
        Note("Sterownik potwierdził zmianę strategii; oczekuję na świeży odczyt centrali.")
    }

    if (wybor == 1) {
        val cycleKnown = S.hasAllData("czasOn", "czasOff") && S.czasOn in 1..180 && S.czasOff in 1..180
        DiagramBox {
            if (cycleKnown) {
                val totalMin = S.czasOn + S.czasOff
                val pctOn = Math.round(S.czasOn * 100.0 / totalMin).toInt()
                DiagHead("⏱️ TROCINIAK — CYKL CZASOWY POMPY", "Pełny cykl: $totalMin min")
                Row(Modifier.fillMaxWidth().height(22.dp), verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        Modifier.weight(pctOn.toFloat().coerceAtLeast(0.01f)).fillMaxHeight()
                            .background(Brush.horizontalGradient(listOf(Color(0xFF4ADE80), Color(0xFF22C55E))))
                    ) {
                        Box(Modifier.fillMaxWidth().fillMaxHeight(), contentAlignment = Alignment.Center) {
                            Text("PRACA: ${S.czasOn}m ($pctOn%)", fontSize = 8.sp, fontWeight = FontWeight.ExtraBold, color = Color(0xFF022C10))
                        }
                    }
                    Box(
                        Modifier.weight((100 - pctOn).toFloat().coerceAtLeast(0.01f)).fillMaxHeight()
                            .background(Color(0x1AFFFFFF))
                    ) {
                        Box(Modifier.fillMaxWidth().fillMaxHeight(), contentAlignment = Alignment.Center) {
                            Text("POSTÓJ: ${S.czasOff}m (${100 - pctOn}%)", fontSize = 8.sp, fontWeight = FontWeight.ExtraBold, color = Pal.TextDim)
                        }
                    }
                }
                Row(Modifier.fillMaxWidth().padding(top = 6.dp)) {
                    Text("🟢 Załączenie pompy przez ${S.czasOn} min", fontSize = 7.5.sp, color = Pal.TextDim, modifier = Modifier.weight(1f))
                    Text("⚪ Przerwa/odpoczynek kotła ${S.czasOff} min", fontSize = 7.5.sp, color = Pal.TextDim)
                }
                // [0.31.116] prog cyklu z centrali 3.58.27; starsza centrala nie wysyla pola -> stary sztywny prog 55 °C
                val progTxt = if (S.hasData("tempMinTrociniak")) "cykl działa od ${S.tempMinTrociniak} °C pieca (poniżej pompa stoi, powrót przy ${S.tempMinTrociniak + 2} °C)"
                              else "centrala starsza niż 3.58.27: cykl działa dopiero od 55 °C pieca (powrót przy 60 °C)"
                Text("🌡️ $progTxt", fontSize = 7.5.sp, color = Pal.TextDim, modifier = Modifier.padding(top = 2.dp))
            } else {
                DiagHead("⏱️ TROCINIAK — CYKL CZASOWY POMPY", "—")
                Text("Oczekiwanie na prawidłowe nastawy cyklu z centrali.", fontSize = 8.sp, color = Pal.TextDim)
            }
        }
    }
    if (wybor == 2) {
        val minScale = 20
        val maxScale = 90
        val thresholdsKnown = S.hasAllData("tempOff", "tempOn") && S.tempOff in 0..100 && S.tempOn in 0..100
        val tempKnown = S.hasData("t_ogrz") && S.t_ogrz.isFinite()
        val pumpKnown = S.hasData("pompa")
        val curTemp = S.t_ogrz
        DiagramBox {
            val hysteresis = if (thresholdsKnown) "Histereza: ${S.tempOn - S.tempOff}°C" else "Histereza: —"
            DiagHead("🌡️ KOPCIUCH — PROGI TEMPERATURY PIECA", hysteresis)
            if (thresholdsKnown) {
                val stopPct = ((S.tempOff - minScale) * 100.0 / (maxScale - minScale)).coerceIn(0.0, 100.0).toFloat()
                val startPct = ((S.tempOn - minScale) * 100.0 / (maxScale - minScale)).coerceIn(0.0, 100.0).toFloat()
                BoxWithConstraints(Modifier.fillMaxWidth()) {
                    val w = maxWidth
                    val stopX = w * (stopPct / 100f)
                    val startX = w * (startPct / 100f)
                    val chipWidth = minOf(80.dp, w)
                    val chipMaxLeft = (w - chipWidth).coerceAtLeast(0.dp)
                    val stopLeft = (stopX - chipWidth / 2f).coerceIn(0.dp, chipMaxLeft)
                    val startLeft = (startX - chipWidth / 2f).coerceIn(0.dp, chipMaxLeft)
                    val labelsOverlap = stopLeft < startLeft + chipWidth && startLeft < stopLeft + chipWidth
                    val secondLabelY = if (labelsOverlap) 20.dp else 0.dp
                    val labelLaneHeight = if (labelsOverlap) 38.dp else 18.dp

                    Column(Modifier.fillMaxWidth()) {
                        Box(Modifier.fillMaxWidth().height(labelLaneHeight)) {
                            ThresholdChip(
                                "STOP ${S.tempOff}°C", Color(0xFF38BDF8), Color(0xFF082F49),
                                modifier = Modifier.offset(x = stopLeft).width(chipWidth).height(18.dp)
                            )
                            ThresholdChip(
                                "START ${S.tempOn}°C", Pal.Accent, Color(0xFF431407),
                                modifier = Modifier.offset(x = startLeft, y = secondLabelY).width(chipWidth).height(18.dp)
                            )
                        }
                        Box(Modifier.fillMaxWidth().height(4.dp))
                        Box(Modifier.fillMaxWidth().height(14.dp)) {
                            Box(Modifier.fillMaxWidth().height(14.dp)
                                .background(Brush.horizontalGradient(listOf(Color(0xFF38BDF8), Pal.Yellow, Pal.Accent, Pal.Err)), RoundedCornerShape(7.dp)))
                            Marker(stopX)
                            Marker(startX)
                            if (tempKnown) {
                                val curPct = ((curTemp - minScale) * 100.0 / (maxScale - minScale)).coerceIn(0.0, 100.0).toFloat()
                                Box(Modifier.offset(x = w * (curPct / 100f) - 1.5.dp, y = (-4).dp).width(3.dp).height(22.dp)
                                    .background(Color.White, RoundedCornerShape(2.dp)))
                            }
                        }
                    }
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("$minScale°C (zimny)", fontSize = 7.5.sp, fontWeight = FontWeight.Bold, color = Pal.TextDim)
                    Text("$maxScale°C (gorący)", fontSize = 7.5.sp, fontWeight = FontWeight.Bold, color = Pal.TextDim)
                }
            } else {
                Text("Oczekiwanie na rzeczywiste progi temperatury z centrali.", fontSize = 8.sp, color = Pal.TextDim)
            }
            val tempLabel = if (tempKnown) "${S.fmt1(curTemp)}°C" else "— (brak odczytu)"
            val pumpLabel = if (pumpKnown) {
                if (S.pompa) "PRACUJE" else "STOI"
            } else "— (brak odczytu)"
            Text(
                "Piec: $tempLabel · Pompa: $pumpLabel",
                fontSize = 8.sp, fontWeight = FontWeight.Bold,
                color = if (pumpKnown && S.pompa) Pal.Live else Pal.TextDim,
                modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center,
                maxLines = 1, overflow = TextOverflow.Ellipsis
            )
        }
    }

    ManualRow("pompa", onSend = { m.send(it) })
    if (S.hasData("pompa_override_min") && S.pompa_override_min > 0) {
        Text(
            "Wymuszenie ręczne jeszcze ok. ${S.pompa_override_min} min, potem powrót do automatyki.",
            style = Txt.note.copy(fontSize = 9.5.sp), color = Pal.Warn, modifier = Modifier.padding(top = 6.dp)
        )
    }
    SectionHeader("Parametry trybu Czasowego (Trociniak)")
    NumRow("Czas ON (Praca)", "Minuty załączenia pompy w cyklu", S.czasOn, 1, 180, unit = "min", known = S.hasData("czasOn")) { v ->
        m.commitNum("Czas ON (Praca)", "czasOn", 1, 180, v)
    }
    NumRow("Czas OFF (Postój)", "Minuty wyłączenia pompy w cyklu", S.czasOff, 1, 180, unit = "min", known = S.hasData("czasOff")) { v ->
        m.commitNum("Czas OFF (Postój)", "czasOff", 1, 180, v)
    }
    NumRow("Temp MIN cyklu", "°C pieca — poniżej pompa stoi, cykl wraca przy +2 °C (centrala 3.58.27+)", S.tempMinTrociniak, 20, 60, unit = "°C", known = S.hasData("tempMinTrociniak")) { v ->
        m.commitNum("Temp MIN cyklu", "tempMinTrociniak", 20, 60, v)
    }
    SectionHeader("Parametry trybu Temperaturowego (Kopciuch)")
    NumRow("Temp START (ON)", "°C pieca — uruchomienie pompy", S.tempOn, 0, 100, unit = "°C", known = S.hasData("tempOn")) { v ->
        m.commitNum("Temp START (ON)", "tempOn", 0, 100, v)
    }
    NumRow("Temp STOP (OFF)", "°C pieca — wyłączenie pompy (histereza)", S.tempOff, 0, 100, unit = "°C", known = S.hasData("tempOff")) { v ->
        m.commitNum("Temp STOP (OFF)", "tempOff", 0, 100, v)
    }
    SectionHeader("Zabezpieczenie Antystop")
    CheckRowEcho("Włączony antystop", null, S.antystopWlaczony, known = S.hasData("antystopWlaczony")) { v ->
        m.commitBool("Antystop", "antystopWlaczony", v)
    }
    NumRow("Dni bez ruchu", "Wymuszony puls 45s po X dniach bezczynności", S.antystopDni, 1, 45, unit = "dni", known = S.hasData("antystopDni")) { v ->
        m.commitNum("Dni bez ruchu", "antystopDni", 1, 45, v)
    }
}

/** Etykieta progu pozycjonowana nad znacznikiem skali; jej kontener nie przycina tekstu. */
@Composable
private fun ThresholdChip(text: String, bg: Color, fg: Color, modifier: Modifier = Modifier) {
    Box(modifier.background(bg, RoundedCornerShape(6.dp)), contentAlignment = Alignment.Center) {
        Text(
            text = text,
            fontSize = 9.sp,
            fontWeight = FontWeight.ExtraBold,
            color = fg,
            textAlign = TextAlign.Center,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.padding(horizontal = 4.dp)
        )
    }
}

/** Biały znacznik dokładnego położenia progu na skali temperatury. */
@Composable
private fun Marker(x: androidx.compose.ui.unit.Dp) {
    Box(Modifier.offset(x = x - 1.dp, y = (-4).dp).width(2.dp).height(22.dp).background(Color.White))
}

@Composable
private fun RowScope.ServoPositionMetric(
    name: String,
    angleDegrees: Int?,
    percent: Int?,
    preview: ServoPositionPreview?,
    live: Boolean,
    accent: Color
) {
    val shownDegrees = preview?.targetDegrees ?: angleDegrees
    val shownPercent = preview?.requestedPercent ?: percent
    val pending = preview != null
    val hasValue = shownDegrees != null && shownPercent != null
    val valueColor = when {
        pending -> Pal.Warn
        !hasValue -> Pal.TextDim
        live -> accent
        else -> Pal.Warn
    }
    Column(
        Modifier.weight(1f)
            .background(Pal.Surface2, RoundedCornerShape(11.dp))
            .border(BorderStroke(1.dp, if (pending) Pal.Warn.copy(alpha = .55f) else Pal.Border), RoundedCornerShape(11.dp))
            .padding(horizontal = 9.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        Text(name, fontSize = 8.sp, fontWeight = FontWeight.ExtraBold, color = if (pending) Pal.Warn else Pal.TextDim)
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.Bottom, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(
                shownPercent?.let { "$it%" } ?: "—",
                fontSize = 18.sp,
                fontWeight = FontWeight.ExtraBold,
                color = if (hasValue) valueColor else Pal.TextDim,
                maxLines = 1
            )
            shownDegrees?.let {
                Text(
                    "$it°",
                    fontSize = 9.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = Pal.TextDim,
                    maxLines = 1,
                    modifier = Modifier.padding(bottom = 3.dp)
                )
            }
        }
        Box(
            Modifier.fillMaxWidth().height(4.dp)
                .background(Pal.rgba(255, 255, 255, .08f), RoundedCornerShape(4.dp))
        ) {
            if (shownPercent != null) {
                Box(
                    Modifier.fillMaxWidth(shownPercent.coerceIn(0, 100) / 100f).fillMaxHeight()
                        .background(valueColor, RoundedCornerShape(4.dp))
                )
            }
        }
    }
}

@Composable
private fun ServoPositionSummary(m: AppModel) {
    val s = m.S
    val flapAngle = s.klapa.takeIf { s.hasData("klapa") && it in 0..180 }
    val damperAngle = s.syberka.takeIf { s.hasData("syberka") && it in 0..90 }
    val flapPercent = flapAngle?.let { s.klapaPercent(it) }       // [0.31.118] % zakresu roboczego
    val damperPercent = damperAngle?.let { s.syberekPercent(it) }
    val flapPreview = m.servoPositionPreview(ServoPositionAxis.KLAPA)
    val damperPreview = m.servoPositionPreview(ServoPositionAxis.SYBEREK)
    val hasPending = flapPreview != null || damperPreview != null
    val hasPosition = flapAngle != null || damperAngle != null || hasPending
    val live = m.isFbFresh && s.online
    val stateColor = when {
        hasPending -> Pal.Warn
        !hasPosition -> Pal.TextDim
        live -> Pal.Live
        else -> Pal.Warn
    }
    val stateLabel = when {
        hasPending -> "OCZEKUJE NA STATUS"
        !hasPosition -> "BRAK ODCZYTU"
        live -> "NA ŻYWO"
        else -> "OSTATNI ODCZYT"
    }

    Column(
        Modifier.fillMaxWidth().padding(top = 8.dp)
            .background(Pal.rgba(8, 20, 33, .55f), RoundedCornerShape(14.dp))
            .border(BorderStroke(1.dp, Pal.Border), RoundedCornerShape(14.dp))
            .padding(10.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text(if (hasPending) "OCZEKUJĄCY CEL" else "BIEŻĄCA POZYCJA", style = Txt.sect, modifier = Modifier.weight(1f))
            Box(
                Modifier.background(stateColor.copy(alpha = .12f), RoundedCornerShape(999.dp))
                    .border(BorderStroke(1.dp, stateColor.copy(alpha = .38f)), RoundedCornerShape(999.dp))
                    .padding(horizontal = 8.dp, vertical = 4.dp)
            ) {
                Text(stateLabel, style = Txt.pill, color = stateColor, maxLines = 1)
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            ServoPositionMetric("KLAPA", flapAngle, flapPercent, flapPreview, live, Pal.Cyan)
            ServoPositionMetric("SYBEREK", damperAngle, damperPercent, damperPreview, live, Pal.Live)
        }
    }
}

/** `MENUS.serwo` — tryb klapy, panel ręczny (`.manual.on`), automatyka. */
@Composable
fun SerwoSheet(m: AppModel) {
    val S = m.S
    val modePresentation = m.servoModePresentation()
    val positionPending = m.servoPositionPreview(ServoPositionAxis.KLAPA) != null ||
        m.servoPositionPreview(ServoPositionAxis.SYBEREK) != null
    val servoMode = if (positionPending) 2 else modePresentation.mode
    val modeKnown = servoMode != null
    Note("Tryb pracy klapy i syberka")
    ServoPositionSummary(m)
    if (!modeKnown) Note("Aktualny tryb: oczekiwanie na odczyt z centrali.")
    Seg(listOf(1 to "Auto", 2 to "Ręczny", 3 to "Bezpieczna"), current = servoMode ?: -1) { v ->
        m.setServoMode(v)
    }
    if (modePresentation.awaitingStatus) {
        Note("Sterownik potwierdził zmianę trybu; oczekuję na świeży odczyt centrali.")
    }
    if (servoMode == 2) {
        Column(Modifier.fillMaxWidth().padding(top = 10.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Box(Modifier.fillMaxWidth().height(1.dp).background(Color(0x14FFFFFF)))
            Text("Ręczna pozycja", style = Txt.rowLabel)
            val flapPreview = m.servoPositionPreview(ServoPositionAxis.KLAPA)
            if ((S.hasData("klapa") && S.klapa in 0..180) || flapPreview != null) {
                SliderRow(
                    name = "Klapa",
                    value = flapPreview?.requestedPercent?.toFloat() ?: S.klapaPercent(S.klapa).toFloat(),
                    min = 0f, max = 100f, step = 1f,
                    fmt = { v -> v.toInt().toString() + "% (" + (v.toInt() * S.klapaMaxDeg() / 100) + "°)" }, onValue = { }, onCommit = { v -> m.send("klapa ${v.toInt()}") }
                )
            } else {
                Note("Pozycja klapy: brak prawidłowego odczytu z centrali.")
            }
            val syberkaPreview = m.servoPositionPreview(ServoPositionAxis.SYBEREK)
            if ((S.hasData("syberka") && S.syberka in 0..90) || syberkaPreview != null) {
                SliderRow(
                    name = "Syberek",
                    value = syberkaPreview?.requestedPercent?.toFloat() ?: S.syberekPercent(S.syberka).toFloat(),
                    min = 0f, max = 100f, step = 1f,
                    fmt = { v -> v.toInt().toString() + "% (" + (S.syberekMinDeg() + v.toInt() * (90 - S.syberekMinDeg()) / 100) + "°)" }, onValue = { }, onCommit = { v -> m.send("syberek ${v.toInt()}") }
                )
            } else {
                Note("Pozycja syberka: brak prawidłowego odczytu z centrali.")
            }
            if (S.hasData("serwo_override_min") && S.serwo_override_min > 0) {
                Text(
                    "Ręczna pozycja jeszcze ok. ${S.serwo_override_min} min, potem powrót do automatyki.",
                    style = Txt.note.copy(fontSize = 9.5.sp), color = Pal.Warn
                )
            }
        }
    }
    // [0.31.125] nastawy pokazywane wg trybu regulatora (centrala 3.58.35 robi to samo w Telegramie i na WWW): najpierw tryb,
    // pod nim tylko te nastawy, które ten tryb czyta. Wartości schowanych nastaw zostają w centrali i wracają po zmianie trybu.
    // Brak pola trybRegSerw w JSON (starsza centrala) -> pokaż wszystko.
    val tryb = if (S.hasData("trybRegSerw")) S.trybRegSerw else -1
    fun uzywana(pole: String) = regNastawaUzywana(pole, tryb)
    // [0.31.119] regulator zdarzeniowy (centrala 3.58.30): co minutę trend + przewidywanie, korekta czujnika na pionie,
    // jeden krok i przerwa. Starsza centrala nie zgłasza pól -> wiersze "brak odczytu" / kwadracik "?".
    SectionHeader("Regulator i automatyka (tryb Auto)")
    // [0.31.124] trzy tryby (centrala 3.58.34): 0 jak dawniej, 1 zdarzeniowy (krok + przerwa), 2 PI na powietrzu (ciągłe
    // sterowanie: ile powietrza ma dostać piec, a kąty klapy i syberka wychodzą z geometrii; kroki/histereza/mnożnik bez znaczenia).
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        RowLabel(
            "Tryb regulatora",
            when (S.trybRegSerw) {
                2 -> "Ciągły PI: co minutę regulator PI dokręca „ile powietrza” o kilka procent; serwa ruszają, gdy cel różni się o ≥ 10°, nie częściej niż co 5 min (centrala ≥ 3.58.34). Na długie, spokojne palenie."
                1 -> "Trend: co minutę trend + przewidywanie, jeden skok klapy/syberka, potem przerwa „minimalny odstęp”. Gdy temperatura ucieka między cyklami pompy."
                else -> "Podstawowy: serwa ruszają tylko wtedy, gdy pompa się włącza lub wyłącza. Awaryjnie / do testów — regulator nie pilnuje temperatury."
            }
        ) { if (!S.hasData("trybRegSerw")) Pill("?", Pal.TextDim, Pal.Surface2) }
        // [0.31.126] zmiana trybu regulatora TYLKO po potwierdzeniu (centrala 3.58.36 robi to samo w Telegramie).
        // Powód: 02.12 05:21 regulator został wyłączony przypadkowym kliknięciem i przez 4 h nikt o tym nie wiedział.
        var pendingTryb by remember { mutableStateOf<Int?>(null) }
        // [0.31.127] echo: po potwierdzeniu segment od razu pokazuje nowy tryb, aż status centrali go potwierdzi (max 15 s)
        var wyslanyTryb by remember { mutableStateOf<Int?>(null) }
        LaunchedEffect(wyslanyTryb, tryb) { if (wyslanyTryb != null && tryb == wyslanyTryb) wyslanyTryb = null }
        LaunchedEffect(wyslanyTryb) { val c = wyslanyTryb ?: return@LaunchedEffect; delay(15_000); if (wyslanyTryb == c) wyslanyTryb = null }
        Seg(listOf(0 to "Podstawowy", 1 to "Trend", 2 to "Ciągły PI"), current = wyslanyTryb ?: tryb) { v ->
            if (v != (wyslanyTryb ?: tryb)) pendingTryb = v
        }
        if (wyslanyTryb != null) Text("Wysyłanie trybu ${regTrybNazwa(wyslanyTryb!!)}… czekam na potwierdzenie centrali", style = Txt.note.copy(fontSize = 9.5.sp), color = Pal.Cyan)
        pendingTryb?.let { nowy ->
            RegTrybConfirmDialog(
                obecny = tryb, nowy = nowy,
                onDismiss = { pendingTryb = null },
                onConfirm = { m.commitNum("Tryb regulatora", "trybRegSerw", 0, 2, nowy); wyslanyTryb = nowy; pendingTryb = null }
            )
        }
        val schowane = REG_NASTAWY_OPIS.filter { !uzywana(it.first) }.map { it.second }
        if (schowane.isNotEmpty()) {
            Text(
                "Poniżej tylko nastawy używane w tym trybie. Bez znaczenia tutaj (schowane, wrócą po zmianie trybu): ${schowane.joinToString(", ")}.",
                style = Txt.note.copy(fontSize = 9.5.sp), color = Pal.TextDim
            )
        }
    }
    NumRow("Temperatura zadana pieca", "°C — punkt odniesienia serwa", S.tempZadServo, 0, 100, unit = "°C", known = S.hasData("tempZadServo")) { v ->
        m.commitNum("Temperatura zadana pieca", "tempZadServo", 0, 100, v)
    }
    if (uzywana("histerServo")) NumRow("Histereza", "°C — pasmo bez reakcji", S.histerServo, 0, 50, unit = "°C", known = S.hasData("histerServo")) { v ->
        m.commitNum("Histereza", "histerServo", 0, 50, v)
    }
    if (uzywana("wyprzedzenieServo")) NumRow("Wyprzedzenie", if (tryb == 2) "min — horyzont przewidywania temperatury; to nastawa regulatora, nie ostrzeżenia" else "min — o ile do przodu przewidywać temperaturę (0 = bez przewidywania)", S.wyprzedzenieServo, 0, 120, unit = "min", known = S.hasData("wyprzedzenieServo")) { v -> // [0.31.131] usuń nieaktualne zalecenie „PI: 10”
        m.commitNum("Wyprzedzenie", "wyprzedzenieServo", 0, 120, v)
    }
    if (uzywana("minOdstepServo")) NumRow("Minimalny odstęp ruchów", "min — po ruchu serwa regulator czeka co najmniej tyle (zalecane 15)", S.minOdstepServo, 1, 60, unit = "min", known = S.hasData("minOdstepServo")) { v ->
        m.commitNum("Minimalny odstęp ruchów", "minOdstepServo", 1, 60, v)
    }
    // [0.31.130] nastawy regulatora PI z aplikacji (centrala 3.58.42): Kp × 1000 i czas całkowania Ti; Ki = Kp / Ti.
    // Starsza centrala nie zgłasza pól -> wiersze "brak odczytu" (known = false), tak jak przy 0.31.118/119.
    if (uzywana("piKp")) NumRow("Wzmocnienie Kp (×1000)", "ile powietrza na 1 °C błędu; 80 = 0,080 (dotychczas). Mniej = spokojniej, więcej = ostrzej", S.piKp, 5, 250, unit = "", known = S.hasData("piKp")) { v ->
        m.commitNum("Wzmocnienie Kp (×1000)", "piKp", 5, 250, v)
    }
    if (uzywana("piTi")) NumRow("Czas całkowania Ti", "min — po ilu minutach całka „dokręci” tyle co Kp; 20 = wartość dotychczasowa. Mniejszy Ti przyspiesza całkę, większy ją spowalnia; dobieraj ostrożnie na podstawie obserwacji", S.piTi, 5, 240, unit = "min", known = S.hasData("piTi")) { v -> // [0.31.131] usuń nieaktualne zalecenie „50–90 spokojniej”
        m.commitNum("Czas całkowania Ti", "piTi", 5, 240, v)
    }
    // [0.31.131] Nastawy ostrzeżenia „Możliwe wygasanie” — informacja, nie sterowanie piecem.
    if (uzywana("dolozU")) NumRow("Próg powietrza — Dołóż", "%, próg aktywacji ostrzeżenia (domyślnie 90); reset ostrzeżenia dopiero poniżej 70% przez 10 min", S.dolozU, 70, 100, unit = "%", known = S.hasData("dolozU")) { v ->
        m.commitNum("Próg powietrza ostrzeżenia", "dolozU", 70, 100, v)
    }
    if (uzywana("dolozMin")) NumRow("Czas utrzymania progu", "min — powietrze musi być ≥ progu, kocioł poniżej zadanej i trend nie rosnąć", S.dolozMin, 5, 240, unit = "min", known = S.hasData("dolozMin")) { v ->
        m.commitNum("Czas warunku ostrzeżenia", "dolozMin", 5, 240, v)
    }
    // [0.31.134] Nastawy z centrali 3.60 (deficyt, przypomnienia) i 3.61 (próg trendu).
    // Starsza centrala tych pól nie wysyła -> wiersz w ogóle się nie pokazuje, zamiast
    // pokazywać zero i udawać, że to nastawa.
    if (uzywana("dolozDeficyt") && S.maDeficyt()) NumRow(
        "Deficyt temperatury",
        "°C — o ile kocioł musi być POD zadaną, żeby ostrzeżenie się uzbroiło (3.61.0: 7). Wyżej = mniej fałszywych, ale później",
        S.dolozDeficyt, 1, 20, unit = "°C", known = true
    ) { v -> m.commitNum("Deficyt temperatury ostrzeżenia", "dolozDeficyt", 1, 20, v) }
    if (uzywana("dolozPrzyp") && S.maPrzypomnienia()) NumRow(
        "Przypomnienie ostrzeżenia",
        "min — co ile powtarzać, gdy warunek nadal trwa; 0 = tylko pierwszy komunikat",
        S.dolozPrzyp, 0, 240, unit = "min", known = true
    ) { v -> m.commitNum("Przypomnienie ostrzeżenia", "dolozPrzyp", 0, 240, v) }
    if (uzywana("dolozTrend") && S.maProgTrendu()) NumRow(
        "Próg trendu",
        "°C/h — ostrzeżenie uzbraja się, gdy kocioł rośnie nie szybciej niż tyle. 0 = tylko gdy nie rośnie (jak 3.58–3.60); 1 = dopuszcza lekki wzrost",
        S.dolozTrend, 0, 10, unit = "°C/h", known = true
    ) { v -> m.commitNum("Próg trendu ostrzeżenia", "dolozTrend", 0, 10, v) }
    // [0.31.118] zakres roboczy serw (centrala 3.58.29); starsza centrala nie zgłasza pól -> wiersze "brak odczytu"
    NumRow("Kąt klapy = 100 %", "° serwa — koniec zakresu roboczego klapy (180 = jak dawniej). Klapa 16×7 cm na sznurku: 36 ≈ połowa powietrza, 72 ≈ 90 %, 81 = pełny otwór — pilnuj luzu sznurka", S.katMaxKlapy, 10, 180, unit = "°", known = S.hasData("katMaxKlapy")) { v ->
        m.commitNum("Kąt klapy = 100 %", "katMaxKlapy", 10, 180, v)
    }
    NumRow("Kąt syberka = 0 %", "° serwa — dolna granica syberka w Auto (0 = jak dawniej; 45 = pół-motylek niżej nie dusi)", S.katMinSyberka, 0, 80, unit = "°", known = S.hasData("katMinSyberka")) { v ->
        m.commitNum("Kąt syberka = 0 %", "katMinSyberka", 0, 80, v)
    }
    if (uzywana("skokKlapy")) NumRow("Skok klapy", "% zakresu roboczego na jedno wywołanie", S.skokKlapy, 1, 100, unit = "%", known = S.hasData("skokKlapy")) { v ->
        m.commitNum("Skok klapy", "skokKlapy", 1, 100, v)
    }
    if (uzywana("skokSyberka")) NumRow("Skok syberka", "% zakresu roboczego na jedno wywołanie", S.skokSyberka, 1, 100, unit = "%", known = S.hasData("skokSyberka")) { v ->
        m.commitNum("Skok syberka", "skokSyberka", 1, 100, v)
    }
    if (uzywana("odchylTemp")) NumRow("Odchylenie przyspieszające", "°C — powyżej: krok × mnożnik", S.odchylTemp, 1, 50, unit = "°C", known = S.hasData("odchylTemp")) { v ->
        m.commitNum("Odchylenie przyspieszające", "odchylTemp", 1, 50, v)
    }
    if (uzywana("mnoznik")) NumRow("Mnożnik korekty", "Mnożnik kroku przy dużym odchyleniu", S.mnoznik, 1, 10, known = S.hasData("mnoznik")) { v ->
        m.commitNum("Mnożnik korekty", "mnoznik", 1, 10, v)
    }
    // [0.31.120] Diagnostyka regulatora ze statusu "zd" (centrala ≥ 3.58.33 wysyła ją do Firebase; wcześniej tylko LAN /api/status).
    if (S.hasData("zd")) {
        val ogrz = if (S.hasData("t_ogrz")) S.fmt1(S.t_ogrz) else "—"
        val trend = if (S.zdV.isFinite()) String.format(java.util.Locale.US, "%+.2f", S.zdV) else "—"
        val popr = if (S.zdD.isFinite()) String.format(java.util.Locale.US, "%+.1f", S.zdD) else "—"
        val ost = if (S.zdOstRuchMin >= 0) "${S.zdOstRuchMin} min temu" else "jeszcze nie było"
        DiagCard(
            lbl = "REGULATOR TERAZ" + (if (S.trybRegSerw == 0) " (WYŁ — tylko podgląd)" else if (S.trybRegSerw == 2) " (PI)" else ""),
            value = "czujnik ${ogrz} °C · wg regulatora ${S.fmt1(S.zdTkor)} °C · za ${S.wyprzedzenieServo} min: ${S.fmt1(S.zdPred)} °C" +
                (if (S.trybRegSerw == 2 && S.zdU >= 0) " · powietrze ${S.zdU} %" else ""),   // [0.31.124] u regulatora PI (3.58.34)
            sub = "trend ${trend} °C/h · poprawka czujnika D (maks. po postoju pompy) ${popr} °C · ruchów od startu: ${S.zdRuchy} · ostatni ${ost}. " +
                (if (S.trybRegSerw == 2) "„Powietrze” to wielkość, którą regulator PI prowadzi płynnie (0 % = klapa 0 i syberek na podłodze, 100 % = klapa na suficie i syberek 90); kąty serw wychodzą z niej z geometrii klapy. " else "") +
                "„Czujnik” to odczyt na żywo, „wg regulatora” i „za N min” — z ostatniego kroku regulatora (co 60 s). " +
                "Te same wartości są na wykresie temperatur: „Kocioł wg reg.” (kreskowana), „Oczekiwana” (kropkowana), „Ruchy reg.” (pionowe kreski)."
        )
    } else {
        Note("Podgląd „jak regulator widzi piec” (kocioł wg regulatora, oczekiwana temperatura, ruchy) pojawi się po wgraniu centrali 3.58.33.")
    }
}

/** `MENUS.mieszadlo` — załączenie, override ręczny, cykl pracy. */
@Composable
fun MieszadloSheet(m: AppModel) {
    val S = m.S
    val modePresentation = m.mixerModePresentation()
    val selectedCommand = when (modePresentation.mode) {
        0 -> "mieszadlo_auto"
        1 -> "mieszadlo_wl"
        2 -> "mieszadlo_wyl"
        else -> null
    }
    val modeLabel = when (modePresentation.mode) {
        0 -> "AUTO"
        1 -> "WYMUSZONE WŁ."
        2 -> "WYMUSZONE WYŁ."
        else -> "BRAK ODCZYTU"
    }

    CheckRowEcho(
        "Automatyka włączona",
        "Zezwolenie na cykliczną pracę mieszadła",
        S.mieszadloWlaczony,
        known = S.hasData("mieszadloWlaczony")
    ) { v -> m.commitBool("Mieszadło", "mieszadloWlaczony", v) }
    Text(
        "Stan przekaźnika: " + when {
            !S.hasData("mieszadlo") -> "brak odczytu"
            S.mieszadlo -> "WŁĄCZONE"
            else -> "WYŁĄCZONE"
        },
        style = Txt.note.copy(fontSize = 10.sp),
        color = if (S.hasData("mieszadlo") && S.mieszadlo) Pal.Live else Pal.TextDim,
        modifier = Modifier.padding(top = 3.dp)
    )
    Text(
        "Tryb sterowania: $modeLabel" + if (modePresentation.awaitingStatus) " · oczekuję na status" else "",
        style = Txt.note.copy(fontSize = 10.sp),
        color = if (modePresentation.mode != null) Pal.Cyan else Pal.TextDim,
        modifier = Modifier.padding(top = 2.dp)
    )
    SectionHeader("Sterowanie ręczne")
    ManualRow(
        "mieszadlo",
        onSend = { command ->
            val mode = when (command) {
                "mieszadlo_auto" -> 0
                "mieszadlo_wl" -> 1
                "mieszadlo_wyl" -> 2
                else -> null
            }
            if (mode == null) m.send(command) else m.setMixerMode(mode)
        },
        selectedCommand = selectedCommand
    )
    if (modePresentation.awaitingStatus) {
        Text(
            "Sterownik przyjął wybór; czekam na świeży odczyt.",
            style = Txt.note.copy(fontSize = 9.5.sp), color = Pal.Warn, modifier = Modifier.padding(top = 6.dp)
        )
    }
    if (S.hasData("mieszadlo_override_min") && S.mieszadlo_override_min > 0) {
        Text(
            "Ręczny override jeszcze ok. ${S.mieszadlo_override_min} min, potem powrót do automatyki.",
            style = Txt.note.copy(fontSize = 9.5.sp), color = Pal.Warn, modifier = Modifier.padding(top = 6.dp)
        )
    }
    MixerConditionsCard(m)
    SectionHeader("Cykl pracy")
    NumRow("Czas ON", "s — jak długo przekaźnik załączony", S.mieszadloCzasOn, 1, 255, unit = "s", known = S.hasData("mieszadloCzasOn")) { v ->
        m.commitNum("Czas ON", "mieszadloCzasOn", 1, 255, v)
    }
    NumRow("Czas OFF", "min — przerwa między cyklami", S.mieszadloCzasOff, 1, 180, unit = "min", known = S.hasData("mieszadloCzasOff")) { v ->
        m.commitNum("Czas OFF", "mieszadloCzasOff", 1, 180, v)
    }
}

/**
 * [0.31.112] „Dlaczego mieszadło stoi?" — lista warunków automatyki centrali (mieszadlo() w firmware):
 * automatyka WŁ (sama włącza się przy trocinach > 30 °C) ∧ brak override ∧ (warunek temp. ∨ Rozpalanie)
 * [0.31.113] warunek temp.: centrala 3.58.25+ → trociny > 35 °C (histereza do 34 °C); starsza → piec ≥ 55 °C
 * → odliczanie „Czas OFF" od chwili spełnienia warunków → ON na „Czas ON".
 */
@Composable
private fun MixerConditionsCard(m: AppModel) {
    val S = m.S
    val mode = m.mixerModePresentation().mode
    data class W(val ok: Boolean?, val text: String)
    val autoOk = if (S.hasData("mieszadloWlaczony")) S.mieszadloWlaczony else null
    val ovr = if (mode == null) null else mode == 0
    val rozp = S.hasData("rozpalanie") && S.rozpalanie
    // [0.31.113] reguła temperaturowa wg wersji centrali: 3.58.25+ trociny > 35 °C, starsze piec ≥ 55 °C
    val rule = MixerRules.tempRule(S.firmware)
    val tempRow: W = if (rule == MixerRules.TempRule.SAWDUST) {
        val trKnown = S.hasData("t_trociny") && S.t_trociny.isFinite()
        // bez historii decyzji centrali: w pasie histerezy 34–35 °C pokazujemy „?” (zależy, czy już pracowało)
        val ok: Boolean? = when {
            rozp -> true
            !trKnown -> null
            S.t_trociny > MixerRules.SAWDUST_ON_C -> true
            S.t_trociny <= MixerRules.SAWDUST_ON_C - MixerRules.SAWDUST_HYSTERESIS_C -> false
            else -> null
        }
        W(ok, if (rozp) "Tryb Rozpalanie aktywny (zastępuje próg trocin)"
            else "Trociny > ${MixerRules.SAWDUST_ON_C.toInt()} °C (trzyma do ${(MixerRules.SAWDUST_ON_C - MixerRules.SAWDUST_HYSTERESIS_C).toInt()} °C)" +
                (if (trKnown) " — teraz ${S.fmt1(S.t_trociny)} °C" else " — brak odczytu"))
    } else {
        val ogrzKnown = S.hasData("t_ogrz") && S.t_ogrz.isFinite()
        val ok: Boolean? = if (!ogrzKnown && !rozp) null else (rozp || S.t_ogrz >= MixerRules.MIN_BOILER_C)
        W(ok, if (rozp) "Tryb Rozpalanie aktywny (zastępuje próg pieca)"
            else "Piec ≥ ${MixerRules.MIN_BOILER_C.toInt()} °C (centrala do 3.58.24; od 3.58.25: trociny > 35 °C)" +
                (if (ogrzKnown) " — teraz ${S.fmt1(S.t_ogrz)} °C" else " — brak odczytu"))
    }
    val rows = listOf(
        W(autoOk, "Automatyka włączona" + if (autoOk == false) " — włączy się sama, gdy trociny > 30 °C" else ""),
        W(ovr, when (mode) { 1 -> "Ręczne WYMUSZONE WŁ. — automatyka pominięta"; 2 -> "Ręczne WYMUSZONE WYŁ. — automatyka pominięta"; 0 -> "Brak ręcznego wymuszenia"; else -> "Tryb sterowania nieznany" }),
        tempRow
    )
    val all = rows.all { it.ok == true }
    SectionHeader("Warunki pracy (automatyka)")
    Column(
        Modifier.fillMaxWidth().background(Pal.Surface2, RoundedCornerShape(12.dp)).padding(10.dp, 8.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        rows.forEach { w ->
            Text(
                (when (w.ok) { true -> "✓ "; false -> "✗ "; null -> "? " }) + w.text,
                style = Txt.note.copy(fontSize = 10.sp),
                color = when (w.ok) { true -> Pal.Live; false -> Pal.Warn; null -> Pal.TextDim }
            )
        }
        Text(
            if (all) "Warunki spełnione: po „Czas OFF” (${if (S.hasData("mieszadloCzasOff")) S.mieszadloCzasOff else "?"} min, liczony od chwili spełnienia warunków) przekaźnik załączy się na „Czas ON” (${if (S.hasData("mieszadloCzasOn")) S.mieszadloCzasOn else "?"} s)."
            else if (rows.any { it.ok == false }) "Mieszadło NIE ruszy, dopóki wszystkie trzy warunki nie są spełnione. Odliczanie „Czas OFF” zaczyna się od nowa, gdy warunki znów będą spełnione."
            else "Czekam na pełny status centrali.",
            style = Txt.note.copy(fontSize = 9.5.sp), color = if (all) Pal.Live else Pal.TextDim
        )
    }
}

/** `MENUS.czas` — zegar telefonu + RTC centrali + synchronizacja. */
@Composable
fun CzasSheet(m: AppModel) {
    val S = m.S
    val now = remember { java.util.Calendar.getInstance() }
    fun p(v: Int) = if (v < 10) "0$v" else "$v"
    Text("CZAS TELEFONU", style = Txt.note.copy(fontSize = 10.sp))
    Text(
        "${p(now.get(java.util.Calendar.DAY_OF_MONTH))}.${p(now.get(java.util.Calendar.MONTH) + 1)}." +
            now.get(java.util.Calendar.YEAR) + " " + p(now.get(java.util.Calendar.HOUR_OF_DAY)) + ":" +
            p(now.get(java.util.Calendar.MINUTE)) + ":" + p(now.get(java.util.Calendar.SECOND)),
        fontSize = 20.sp, fontWeight = FontWeight.Bold, color = Pal.White, modifier = Modifier.padding(top = 3.dp)
    )
    SectionHeader("Zegar sterownika (RTC)")
    Row(Modifier.fillMaxWidth().padding(vertical = 5.dp)) {
        Column(Modifier.weight(1f)) {
            Text(if (!S.hasData("rtc_ok")) "RTC: oczekiwanie na odczyt" else if (S.rtc_ok) "RTC gotowy" else "RTC niegotowy", style = Txt.rowLabel)
            val dateKnown = S.hasAllData("dzien", "miesiac", "rok") &&
                S.dzien in 1..31 && S.miesiac in 1..12 && S.rok in 2000..2100
            val date = if (dateKnown) "${S.dzien}.${S.miesiac}.${S.rok}" else "—"
            Text("data w sterowniku: $date", style = Txt.rowDesc)
        }
    }
    com.sterownikco.pro.ui.components.UstBtn(
        "Synchronizuj z czasem urządzenia", variant = "primary",
        modifier = Modifier.fillMaxWidth(), onClick = { m.rtcSync() }
    )
}

// [0.31.125] Które nastawy regulatora serw mają znaczenie w danym trybie — TA SAMA tabela co w centrali 3.58.35
// (C++ nastawaRegUzywana, JS regNastawaUzywana). tryb: 0 jak dawniej, 1 zdarzeniowy, 2 PI; inny/nieznany -> wszystko widoczne.
internal fun regNastawaUzywana(pole: String, tryb: Int): Boolean {
    if (tryb !in 0..2) return true
    return when (pole) {
        "wyprzedzenieServo" -> tryb >= 1
        "minOdstepServo" -> tryb == 1
        "piKp", "piTi", "dolozU", "dolozMin", "dolozDeficyt", "dolozPrzyp", "dolozTrend" -> tryb == 2 // [0.31.130] [0.31.131] [0.31.134] tylko PI
        "histerServo", "skokKlapy", "skokSyberka", "odchylTemp", "mnoznik" -> tryb <= 1
        else -> true
    }
}

// [0.31.126] Pytanie przed zmianą trybu regulatora. Wyłączenie (0) jest czerwone — po nim serwa ruszają tylko przy zmianie
// fazy pompy, bez trendu i przewidywania; łatwo to przeoczyć.
@Composable
private fun RegTrybConfirmDialog(obecny: Int, nowy: Int, onDismiss: () -> Unit, onConfirm: () -> Unit) {
    val wylaczenie = nowy == 0
    Dialog(onDismissRequest = onDismiss) {
        Column(
            Modifier.fillMaxWidth()
                .background(Pal.Surface2, RoundedCornerShape(16.dp))
                .border(1.dp, if (wylaczenie) Pal.Err else Pal.BorderStrong, RoundedCornerShape(16.dp))
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text(if (wylaczenie) "Wyłączyć regulator serw?" else "Zmienić tryb regulatora?", style = Txt.sheetTitle,
                color = if (wylaczenie) Pal.Err else Pal.Text)
            Text(
                "Obecnie: ${regTrybNazwa(obecny)}\nPo zmianie: ${regTrybNazwa(nowy)}",
                style = Txt.note.copy(fontSize = 12.sp), color = Pal.Text
            )
            Text(
                when (nowy) {
                    0 -> "Serwa będą ruszać tylko przy włączeniu/wyłączeniu pompy — bez trendu, przewidywania i sterowania powietrzem. " +
                        "Centrala (≥ 3.58.36) wyśle o tym ostrzeżenie na Telegram i zapisze zmianę w dzienniku nastaw."
                    1 -> "Co minutę trend + przewidywanie, jeden krok klapy/syberka, potem przerwa „minimalny odstęp”. Zmiana trafi do dziennika nastaw."
                    else -> "Regulator PI będzie płynnie prowadził „ile powietrza” (centrala ≥ 3.58.34). Zmiana trafi do dziennika nastaw."
                },
                style = Txt.note.copy(fontSize = 10.5.sp), color = Pal.TextDim
            )
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                UstBtn("Anuluj", onClick = onDismiss, modifier = Modifier.weight(1f))
                UstBtn(if (wylaczenie) "Tak, wyłącz" else "Zmień", onClick = onConfirm, modifier = Modifier.weight(1f),
                    variant = if (wylaczenie) "danger" else "primary")
            }
        }
    }
}

internal fun regTrybNazwa(tryb: Int): String = when (tryb) {
    0 -> "Podstawowy (regulator wyłączony)"
    1 -> "Trend"
    2 -> "Ciągły PI"
    else -> "nieznany"
}

// nazwy do napisu "schowane: ..." (kolejność jak na ekranie)
private val REG_NASTAWY_OPIS = listOf(
    "histerServo" to "histereza", "wyprzedzenieServo" to "wyprzedzenie", "minOdstepServo" to "minimalny odstęp ruchów",
    "piKp" to "wzmocnienie Kp", "piTi" to "czas całkowania Ti",
    "dolozU" to "próg powietrza ostrzeżenia", "dolozMin" to "czas ostrzeżenia Dołóż", // [0.31.131]
    "dolozDeficyt" to "deficyt temperatury ostrzeżenia", "dolozPrzyp" to "przypomnienie ostrzeżenia", // [0.31.134]
    "dolozTrend" to "próg trendu ostrzeżenia", // [0.31.134]
    "skokKlapy" to "skok klapy", "skokSyberka" to "skok syberka", "odchylTemp" to "odchylenie przyspieszające", "mnoznik" to "mnożnik korekty"
)
