package com.sterownikco.pro.ui.components

import androidx.activity.compose.BackHandler
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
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
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.sterownikco.pro.core.AppModel
import com.sterownikco.pro.ui.LocalModel
import com.sterownikco.pro.ui.art.ArtState
import com.sterownikco.pro.ui.art.Ilu
import com.sterownikco.pro.ui.icons.AppIcon
import com.sterownikco.pro.ui.svg.SvgView
import com.sterownikco.pro.ui.theme.Dimens
import com.sterownikco.pro.ui.theme.Pal
import com.sterownikco.pro.ui.theme.Txt

/* ══════════════════════════════════════════════════════════════════════════
   CHROME — pasek górny, pasek systemowy, banery, hero, kafelki szybkie,
   sekcje, nawigacja, arkusz dolny i toast. Wszystkie klasy CSS
   (.topbar, .sysstrip, .hero, .quick, .qcard, .sect, .nav, .sheet,
   .toast) mają tu swój odpowiednik 1:1.
   ══════════════════════════════════════════════════════════════════════════ */

/** `.topbar` — wysokość 62, brand + ikony + chip stanu. */
@Composable
fun TopBar(m: AppModel) {
    Row(
        modifier = Modifier.fillMaxWidth()
            // [0.31.73] KOLEJNOSC MODYFIKATOROW (bląd 0.31.72): w Compose padding
            // dziala "na zewnatrz", wiec .statusBarsPadding().background() maluje
            // tlo DOPIERO pod paskiem statusu — nad nim zostawaloby tło okna i
            // gradient zaczynalby sie od nowa (widoczna linia pod paskiem).
            // Dlatego: najpierw tlo (do samej gornej krawedzi), potem wciecie.
            // [0.31.74] Obramowanie PRZED wcieciem paska statusu: postawione po
            // wcieciu rysowalo pozioma linie pod paskiem statusu (widoczny szew).
            .background(Brush.linearGradient(listOf(Pal.Top, Pal.Top2)))
            .border(1.dp, Pal.TopBorder, RoundedCornerShape(0.dp))
            .statusBarsPadding()
            .height(Dimens.topBarH)
            .padding(start = 14.dp, end = 10.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(Modifier.weight(1f)) {
            Text("STEROWNIK CO", style = Txt.topTitle)
            Text("CENTRALA • piec_co", style = Txt.topSub)
        }
        // (Przełącznik PC/Smartfon usunięty z APK — tylko w Piec.html.)
        Chip(m)
        IconBtn("more", "Menu sesji") { m.openSheet("sesja") }
    }
}

private data class ChipStyle(val text: String, val fg: Color, val bg: Color, val bd: Color)

@Composable
fun Chip(m: AppModel) {
    val st = when {
        m.connected -> ChipStyle("● LIVE", Pal.Live, Pal.rgba(74, 222, 128, .13f), Pal.rgba(74, 222, 128, .35f))
        else -> ChipStyle("○ BRAK SESJI", Pal.TextDim, Pal.rgba(127, 147, 163, .12f), Pal.rgba(127, 147, 163, .3f))
    }
    val (txt, fg, bg, bd) = st
    Box(
        modifier = Modifier.height(24.dp).background(bg, RoundedCornerShape(999.dp))
            .border(1.dp, bd, RoundedCornerShape(999.dp)).padding(horizontal = 9.dp),
        contentAlignment = Alignment.Center
    ) { Text(txt, style = Txt.chip, color = fg, maxLines = 1) }
}

@Composable
fun IconBtn(icon: String, title: String, tint: Color = Pal.TextDim, onClick: () -> Unit) {
    Box(
        modifier = Modifier.size(36.dp).background(Pal.rgba(255, 255, 255, .04f), CircleShape)
            .border(1.dp, Pal.Border, CircleShape).clickable { onClick() },
        contentAlignment = Alignment.Center
    ) {
        AppIcon(icon, size = 18.dp, tint = tint)
    }
}

/** `.sysstrip` — CENTRALA CO + podtytuł + pill stanu. */
@Composable
fun SysStrip(sub: String, state: String, stateCls: String, onClick: () -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth().background(Pal.Surface, RoundedCornerShape(14.dp))
            .border(1.dp, Pal.Border, RoundedCornerShape(14.dp)).clickable { onClick() }.padding(10.dp, 9.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(9.dp)
    ) {
        Box(
            modifier = Modifier.size(30.dp).background(Pal.rgba(0, 212, 245, .1f), RoundedCornerShape(10.dp))
                .border(1.dp, Pal.Border, RoundedCornerShape(10.dp)),
            contentAlignment = Alignment.Center
        ) { AppIcon("shield", size = 16.dp, tint = Pal.Cyan) }
        Column(Modifier.weight(1f)) {
            Text("CENTRALA CO", style = Txt.diagLbl)
            Text(sub, style = Txt.lead, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
        val c = when (stateCls) { "err" -> Pal.Err; "warn" -> Pal.Warn; else -> Pal.Live }
        Box(
            modifier = Modifier.height(20.dp).background(c.copy(alpha = .14f), RoundedCornerShape(999.dp))
                .border(1.dp, c.copy(alpha = .4f), RoundedCornerShape(999.dp)).padding(horizontal = 8.dp),
            contentAlignment = Alignment.Center
        ) { Text(state, style = Txt.pill, color = c) }
    }
}

/** `.conn-banner` / `.alarmbanner` */
@Composable
fun Banner(text: String, kind: String, action: String? = null, onAction: (() -> Unit)? = null) {
    val c = if (kind == "alarm") Pal.Err else Pal.Warn
    Row(
        modifier = Modifier.fillMaxWidth().background(c.copy(alpha = .1f), RoundedCornerShape(13.dp))
            .border(1.dp, c.copy(alpha = .38f), RoundedCornerShape(13.dp)).padding(10.dp, 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        AppIcon("shield", size = 16.dp, tint = c)
        Text(text, style = Txt.cardDesc, color = Pal.Text, modifier = Modifier.weight(1f))
        if (action != null && onAction != null) {
            Box(
                modifier = Modifier.height(26.dp).background(c.copy(alpha = .18f), RoundedCornerShape(9.dp))
                    .border(1.dp, c.copy(alpha = .5f), RoundedCornerShape(9.dp)).clickable { onAction() }
                    .padding(horizontal = 9.dp),
                contentAlignment = Alignment.Center
            ) { Text(action, style = Txt.pill, color = c) }
        }
    }
}

/** `.hero` — temperatura + ilustracja kotła + 3 statystyki. */
@Composable
fun Hero(
    m: AppModel,
    art: ArtState,
    alarm: Boolean,
    heroSub: String,
    onSetpointClick: () -> Unit
) {
    val servoMode = m.servoModePresentation().mode
    val showTrociniak = Ilu.shouldShowTrociniak(art.tTrociny, art.tZewn)
    val waitingForInitialTrociniakStatus = Ilu.shouldWaitForInitialTrociniakStatus(
        initialStatusReceived = m.lastFetchTs > 0L,
        readingKnown = m.S.hasData("t_trociny")
    )
    Column(
        modifier = Modifier.fillMaxWidth()
            .background(Brush.linearGradient(listOf(Pal.HeroA, Pal.HeroB)), RoundedCornerShape(20.dp))
            .border(1.dp, Pal.BorderStrong, RoundedCornerShape(20.dp))
            .padding(start = 12.dp, end = 12.dp, top = 9.dp, bottom = 8.dp)
    ) {
        if (waitingForInitialTrociniakStatus) {
            Column(Modifier.fillMaxWidth()) {
                HeroReading(m, alarm, heroSub)
                Text(
                    "OCZEKIWANIE NA STATUS STEROWNIKA",
                    style = Txt.cardDesc,
                    color = Pal.TextDim,
                    modifier = Modifier.padding(top = 6.dp, bottom = 4.dp)
                )
            }
        } else if (showTrociniak) {
            Column(Modifier.fillMaxWidth()) {
                Text("GŁÓWNY OBIEG KOTŁA", style = Txt.heroK)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(.4f)) {
                        Text(
                            (if (m.S.symAktywna("ogrz")) "~" else "") + m.S.fmt1(m.S.valOf("ogrz", "t_ogrz")) + " °C",
                            style = Txt.heroTemp.copy(fontSize = 32.sp, lineHeight = 34.sp),
                            color = if (alarm) Pal.Err else Pal.White,
                            maxLines = 1,
                            softWrap = false
                        )
                        Text(heroSub, style = Txt.heroD, maxLines = 2, overflow = TextOverflow.Ellipsis)
                    }
                    BoxWithConstraints(Modifier.weight(.6f)) {
                        val illustrationHeight = maxWidth * (250f / 355f)
                        Box(Modifier.fillMaxWidth().height(illustrationHeight)) {
                            SvgView(
                                src = remember(art) { Ilu.heroKotlowia(art) },
                                modifier = Modifier.fillMaxSize(),
                                animFor = { t -> Ilu.anim(t, art) }
                            )
                            // Klikalny pozostaje wyłącznie obszar pieca C.O.
                            Box(
                                Modifier.align(Alignment.CenterEnd).fillMaxHeight().fillMaxWidth(.44f)
                                    .clip(RoundedCornerShape(12.dp))
                                    .clickable(onClickLabel = "Ustaw temperaturę pieca") { onSetpointClick() }
                            )
                        }
                    }
                }
            }
        } else {
            // Przy Trociniaku w spoczynku wracamy do pierwotnego układu hero:
            // zostaje piec C.O. z bojlerem, bez dodatkowego kotła i tunelu.
            Row(verticalAlignment = Alignment.CenterVertically) {
                HeroReading(m, alarm, heroSub, Modifier.weight(1f))
                Box(
                    Modifier.size(100.dp).clip(RoundedCornerShape(14.dp))
                        .clickable(onClickLabel = "Ustaw temperaturę pieca") { onSetpointClick() }
                ) {
                    SvgView(
                        src = remember(art) { Ilu.heroBoiler(art) },
                        modifier = Modifier.fillMaxSize(),
                        animFor = { t -> Ilu.anim(t, art) }
                    )
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        Row(modifier = Modifier.fillMaxWidth().background(Pal.rgba(8, 20, 33, .55f), RoundedCornerShape(13.dp)).padding(9.dp, 7.dp)) {
            HStat("TRYB SERWA", PiecTrybNazwa(m), if (servoMode == null) Pal.TextDim else if (servoMode == 2) Pal.Warn else if (servoMode == 3) Pal.Err else Pal.White, Modifier.weight(1f))
            HStat("POMPA C.O.", if (m.S.hasData("pompa")) if (m.S.pompa) "ON" else "OFF" else "—", if (!m.S.hasData("pompa")) Pal.TextDim else if (m.S.pompa) Pal.Live else Pal.TextDim, Modifier.weight(1f))
            HStat("BEZPIECZEŃSTWO", alarmSummary(m), if (anyAlarm(m)) Pal.Err else if (m.S.hasAllData("dym_alarm", "alarm_ogrzewanie", "alarm_panel")) Pal.Live else Pal.TextDim, Modifier.weight(1f))
        }
    }
}

@Composable
private fun HeroReading(m: AppModel, alarm: Boolean, heroSub: String, modifier: Modifier = Modifier) {
    Column(modifier) {
        Text("GŁÓWNY OBIEG KOTŁA", style = Txt.heroK)
        Spacer(Modifier.height(2.dp))
        Text(
            (if (m.S.symAktywna("ogrz")) "~" else "") + m.S.fmt1(m.S.valOf("ogrz", "t_ogrz")) + " °C",
            style = Txt.heroTemp,
            color = if (alarm) Pal.Err else Pal.White,
            maxLines = 1,
            softWrap = false
        )
        Text(heroSub, style = Txt.heroD, maxLines = 2, overflow = TextOverflow.Ellipsis)
    }
}

private fun PiecTrybNazwa(m: AppModel): String =
    m.servoModePresentation().mode?.let { com.sterownikco.pro.core.PiecState.TRYB_NAZWA[it] } ?: "—"
fun anyAlarm(m: AppModel): Boolean =
    (m.S.hasData("dym_alarm") && m.S.dym_alarm) ||
        (m.S.hasData("alarm_ogrzewanie") && m.S.alarm_ogrzewanie) ||
        (m.S.hasData("alarm_panel") && m.S.alarm_panel)
private fun alarmSummary(m: AppModel): String = when {
    anyAlarm(m) -> "ALARM"
    m.S.hasAllData("dym_alarm", "alarm_ogrzewanie", "alarm_panel") -> "OK"
    else -> "—"
}

@Composable
private fun HStat(lbl: String, value: String, color: Color, modifier: Modifier = Modifier) {
    Column(modifier, verticalArrangement = Arrangement.spacedBy(2.dp)) {
        Text(lbl, style = Txt.hStatLbl, maxLines = 1)
        Text(value, style = Txt.hStatVal, color = color, maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

/** `.qcard` — szybka karta 3-kolumnowa. */
@Composable
fun RowScope.QCard(
    title: String, icon: String, value: String, sub: String, state: String, onClick: () -> Unit,
    /** [0.31.68] Drobniejszy podpis — gdy musi zmieścić DWIE liczby
     *  („klapa 100% · syberek 100%”) w karcie o szerokości 1/3 ekranu. */
    subCompact: Boolean = false
) {
    val bd = when (state) {
        "ok" -> Pal.rgba(74, 222, 128, .45f); "warn" -> Pal.rgba(251, 191, 36, .5f)
        "err" -> Pal.rgba(255, 95, 120, .55f); else -> Pal.Border
    }
    val vc = when (state) { "ok" -> Pal.Live; "warn" -> Pal.Warn; "err" -> Pal.Err; else -> Pal.White }
    Column(
        modifier = Modifier.weight(1f).height(Dimens.quickH)
            .background(Pal.Surface, RoundedCornerShape(15.dp)).border(1.dp, bd, RoundedCornerShape(15.dp))
            .clickable { onClick() }.padding(9.dp, 8.dp),
        verticalArrangement = Arrangement.SpaceBetween
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(title, style = Txt.quickTitle, modifier = Modifier.weight(1f), maxLines = 1)
            AppIcon(icon, size = 15.dp, tint = Pal.Cyan)
        }
        Text(value, style = Txt.quickVal, color = vc, maxLines = 1, overflow = TextOverflow.Ellipsis)
        Text(sub, style = if (subCompact) Txt.quickSub.copy(fontSize = 6.6.sp) else Txt.quickSub,
            maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

/** `.sect` — pasek sekcji. */
@Composable
fun Sect(title: String) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(top = 14.dp, bottom = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(9.dp)
    ) {
        Box(Modifier.width(3.dp).height(16.dp).background(Pal.Cyan, RoundedCornerShape(4.dp)))
        Text(title.uppercase(), style = Txt.sect)
        Box(Modifier.weight(1f).height(1.dp).background(Pal.rgba(62, 90, 112, .2f)))
    }
}

/** `.nav` — nawigacja dolna (5 zakładek jak PAGES w Piec.html). */
@Composable
fun NavBar(page: Int, onNav: (Int) -> Unit) {
    val items = listOf("dashboard" to "Dashboard", "chart" to "Wykresy", "weather" to "Pogoda", "settings" to "Ustawienia", "more" to "Więcej")
    Row(
        modifier = Modifier.fillMaxWidth().height(Dimens.navH)
            .background(Brush.linearGradient(listOf(Pal.Nav, Pal.Nav2)))
            .border(1.dp, Pal.NavBorder, RoundedCornerShape(0.dp))
            .padding(start = 9.dp, end = 9.dp, top = 6.dp, bottom = 9.dp),
        horizontalArrangement = Arrangement.spacedBy(6.dp)
    ) {
        items.forEachIndexed { i, (ico, label) ->
            val on = i == page
            Column(
                modifier = Modifier.weight(1f).height(Dimens.navBtnH)
                    .background(if (on) Pal.rgba(0, 212, 245, .1f) else Color.Transparent, RoundedCornerShape(16.dp))
                    .border(1.dp, if (on) Pal.rgba(0, 212, 245, .25f) else Color.Transparent, RoundedCornerShape(16.dp))
                    .clickable { onNav(i) },
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Box(Modifier.size(24.dp), contentAlignment = Alignment.Center) {
                    AppIcon(ico, size = 22.dp, tint = if (on) Pal.Cyan else Pal.TextDim2)
                }
                Spacer(Modifier.height(2.dp))
                Text(label, style = Txt.navLabel, color = if (on) Pal.Cyan else Pal.TextDim2, maxLines = 1)
            }
        }
    }
}

/**
 * `.nav` w wariancie pionowym (0.31.69) — te same 5 zakładek co w [NavBar], ale
 * ustawione w kolumnie po lewej stronie. Włączane przez [com.sterownikco.pro.core.ScreenLayout.useNavRail]
 * wtedy, gdy okno jest niskie i szerokie (telefon w poziomie): dolny pasek zabrałby
 * wtedy 74 dp z ~330 dp wysokości i wykres (220 dp) nie zmieściłby się na ekranie.
 *
 * Pozycje mają `weight(1f)`, więc przy bardzo niskim oknie równo się kurczą
 * zamiast wychodzić poza ekran.
 */
@Composable
/**
 * Szyna nawigacji po lewej (telefon w poziomie).
 *
 * [0.31.71] `startInset` to szerokość wycięcia kamery po lewej stronie. Szyna
 * sama je pochłania: tło (gradient) dochodzi do samej krawędzi ekranu, a ikony
 * i podpisy zaczynają się dopiero za wycięciem. Wcześniej odsunięcie robił
 * `displayCutoutPadding()` na całym wierszu, przez co przy krawędzi zostawał
 * pas koloru tła (Pal.Bg) — widoczny szew między tłem a szyną.
 */
fun NavRail(page: Int, startInset: Dp = 0.dp, onNav: (Int) -> Unit) {
    val items = listOf("dashboard" to "Dashboard", "chart" to "Wykresy", "weather" to "Pogoda", "settings" to "Ustawienia", "more" to "Więcej")
    Column(
        modifier = Modifier.width(Dimens.railW + startInset).fillMaxHeight()
            // [0.31.73] Tlo PRZED wcieciem paska statusu — tak samo jak w TopBarze.
            // Inaczej gorny rog ekranu mial kolor paska gornego zamiast koloru szyny.
            // [0.31.74] Obramowanie przed wcieciem — inaczej pozioma linia na
            // gorze szyny (to ja widac bylo jako szew pod paskiem statusu).
            .background(Brush.linearGradient(listOf(Pal.Nav, Pal.Nav2)))
            .border(1.dp, Pal.NavBorder, RoundedCornerShape(0.dp))
            .statusBarsPadding()
            // [0.31.74] 8 -> 6 dp: przy szynie 68 dp wewnatrz zostaje 56 dp,
            // a najdluzsza etykieta (Ustawienia, 9 sp) ma ~44 dp.
            .padding(start = 6.dp + startInset, end = 6.dp, top = 10.dp, bottom = 10.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(6.dp)
    ) {
        items.forEachIndexed { i, (ico, label) ->
            val on = i == page
            Column(
                modifier = Modifier.weight(1f).fillMaxWidth()
                    .background(if (on) Pal.rgba(0, 212, 245, .1f) else Color.Transparent, RoundedCornerShape(16.dp))
                    .border(1.dp, if (on) Pal.rgba(0, 212, 245, .25f) else Color.Transparent, RoundedCornerShape(16.dp))
                    .clickable { onNav(i) },
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Box(Modifier.size(24.dp), contentAlignment = Alignment.Center) {
                    AppIcon(ico, size = 22.dp, tint = if (on) Pal.Cyan else Pal.TextDim2)
                }
                Spacer(Modifier.height(2.dp))
                Text(label, style = Txt.navLabel, color = if (on) Pal.Cyan else Pal.TextDim2, maxLines = 1)
            }
        }
    }
}

/** `.sheet` — standardowo arkusz dolny 75%; wybrane okna mogą zajmować cały ekran. */
@Composable
fun Sheet(
    title: String,
    icon: String,
    onDismiss: () -> Unit,
    fullScreen: Boolean = false,
    content: @Composable ColumnScope.() -> Unit
) {
    BackHandler(onBack = onDismiss)
    val sheetShape = if (fullScreen) RoundedCornerShape(0.dp) else
        RoundedCornerShape(topStart = Dimens.radiusSheet, topEnd = Dimens.radiusSheet)
    Box(
        modifier = Modifier.fillMaxSize().background(Pal.rgba(3, 8, 15, .62f)).clickable { onDismiss() },
        contentAlignment = if (fullScreen) Alignment.Center else Alignment.BottomCenter
    ) {
        Column(
            modifier = Modifier.fillMaxWidth().fillMaxHeight(if (fullScreen) 1f else .75f)
                // [0.31.72] edge-to-edge: dolny arkusz nie moze wchodzic pod pasek
                // nawigacji Androida (tam nie da sie kliknac).
                .navigationBarsPadding()
                .background(Pal.Surface, sheetShape)
                .border(1.dp, Pal.BorderStrong, sheetShape)
                .clickable(enabled = false) {}
        ) {
            if (!fullScreen) {
                Box(Modifier.fillMaxWidth().padding(top = 8.dp), contentAlignment = Alignment.Center) {
                    Box(Modifier.width(42.dp).height(5.dp).background(Pal.rgba(120, 150, 175, .35f), RoundedCornerShape(99.dp)))
                }
            }
            Row(
                modifier = Modifier.fillMaxWidth().padding(start = 14.dp, end = 8.dp, top = 8.dp, bottom = 10.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Box(
                    modifier = Modifier.size(36.dp).background(Pal.Surface2, RoundedCornerShape(12.dp))
                        .border(1.dp, Pal.Border, RoundedCornerShape(12.dp)),
                    contentAlignment = Alignment.Center
                ) { AppIcon(icon, size = 19.dp, tint = Pal.Cyan) }
                Text(title, style = Txt.sheetTitle, modifier = Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis)
                Box(Modifier.size(30.dp).clickable { onDismiss() }, contentAlignment = Alignment.Center) {
                    AppIcon("close", size = 17.dp, tint = Pal.TextDim)
                }
            }
            Column(
                Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState())
                    .padding(start = 14.dp, end = 14.dp, bottom = 20.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
                content = content
            )
        }
    }
}

/** `.toast` — potwierdzenie polecenia (wait / ok / err). */
@Composable
fun Toast(text: String, stage: String, cls: String) {
    val c = when (cls) { "err" -> Pal.Err; "wait" -> Pal.Cyan; "warn" -> Pal.Warn; else -> Pal.Live }
    Row(
        modifier = Modifier.padding(bottom = 88.dp).widthIn(min = 260.dp, max = 380.dp)
            .background(Pal.Surface2.copy(alpha = .97f), RoundedCornerShape(14.dp))
            .border(1.dp, c.copy(alpha = .5f), RoundedCornerShape(14.dp)).padding(11.dp, 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(9.dp)
    ) {
        Box(Modifier.size(22.dp).background(c.copy(alpha = .16f), RoundedCornerShape(8.dp)), contentAlignment = Alignment.Center) {
            if (cls == "wait") {
                val transition = rememberInfiniteTransition(label = "toast-wait")
                val rotation by transition.animateFloat(
                    0f, 360f, animationSpec = infiniteRepeatable(tween(800), RepeatMode.Restart), label = "rotation"
                )
                AppIcon("refresh", modifier = Modifier.rotate(rotation), size = 13.dp, tint = c)
            } else {
                AppIcon(if (cls == "err" || cls == "warn") "cross" else "check", size = 13.dp, tint = c)
            }
        }
        Column(Modifier.weight(1f)) {
            // Nazwa działania jest dla użytkownika; nie pokazujemy tu surowej składni komendy.
            Text(text, style = Txt.rowDesc.copy(fontSize = 9.sp), color = Pal.TextDim, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(stage, style = Txt.pill, color = c)
        }
    }
}
