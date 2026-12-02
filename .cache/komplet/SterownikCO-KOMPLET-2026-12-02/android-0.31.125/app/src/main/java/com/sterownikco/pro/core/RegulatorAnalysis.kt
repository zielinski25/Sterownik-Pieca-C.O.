package com.sterownikco.pro.core

import kotlin.math.abs

/* ══════════════════════════════════════════════════════════════════════════
   [0.31.122] REGULATOR NA WYKRESIE — czyste funkcje (bez Compose), testowane jednostkowo.
   - kierunek ruchu serw (▲ otwarcie / ▼ domknięcie) wyliczany z pozycji klapy+syberka w próbkach,
     bo centrala 3.58.33 wysyła tylko znacznik "zd_ruch":1 bez kierunku;
   - analiza „czy regulator ma rację”: czas w paśmie, błąd prognozy po W minutach, ruchy pod prąd.
   ══════════════════════════════════════════════════════════════════════════ */

/**
 * Kierunek ruchu serw zgłoszonego w próbce `i` (regMoveOn = true): +1 otwarcie, −1 domknięcie, 0 nieznany.
 * Centrala ustawia znacznik w NAJBLIŻSZEJ próbce po ruchu, a pozycje serw w tej próbce zwykle są już po ruchu —
 * więc porównujemy z próbką poprzednią; gdy tam nie ma zmiany (ruch tuż przed próbką, serwo jeszcze jedzie),
 * patrzymy na różnicę do próbki następnej.
 */
fun regMoveDirection(rows: List<TelemPoint>, i: Int): Int {
    val cur = rows.getOrNull(i) ?: return 0
    fun delta(a: TelemPoint, b: TelemPoint): Double? {
        val ds = if (a.syberka != null && b.syberka != null) b.syberka - a.syberka else null
        val dk = if (a.klapa != null && b.klapa != null) b.klapa - a.klapa else null
        if (ds == null && dk == null) return null
        return (ds ?: 0.0) + (dk ?: 0.0)
    }
    fun sign(d: Double?): Int = when { d == null -> 0; d > 0.5 -> 1; d < -0.5 -> -1; else -> 0 }
    val prev = rows.getOrNull(i - 1)
    val fromPrev = if (prev != null && cur.ts - prev.ts <= 180_000L) sign(delta(prev, cur)) else 0
    if (fromPrev != 0) return fromPrev
    val next = rows.getOrNull(i + 1)
    return if (next != null && next.ts - cur.ts <= 180_000L) sign(delta(cur, next)) else 0
}

/** Wynik analizy regulatora w zakresie wykresu. */
data class RegAnalysis(
    /** % minut (próbek z Ogrz.), w których czujnik był w paśmie zadana ± histereza. */
    val inBandPct: Double,
    val samples: Int,
    /** Średni |prognoza sprzed W min − Ogrz. teraz| w °C; NaN, gdy brak par. */
    val meanAbsErr: Double,
    val errPairs: Int,
    val moves: Int,
    val opens: Int,
    val closes: Int,
    /** Ruchy „pod prąd”: domknięcie, gdy czujnik był pod pasmem, albo otwarcie, gdy był nad pasmem. */
    val movesAgainst: Int,
    val verdict: String
)

/**
 * Analiza „czy regulator ma rację” dla próbek `rows` (posortowanych po czasie).
 * `zad`/`hist` ze statusu (tempZadServo/histerServo), `wMin` = aktualne wyprzedzenie (do oceny prognozy).
 * null, gdy nie ma z czego liczyć (< 10 próbek z Ogrz. albo zadana nieustawiona).
 */
fun analyzeRegulator(rows: List<TelemPoint>, zad: Double, hist: Double, wMin: Int): RegAnalysis? {
    if (zad <= 0.0 || rows.size < 2) return null
    val lo = zad - hist; val hi = zad + hist
    val withOgrz = rows.filter { it.t_ogrz != null && it.t_ogrz.isFinite() }
    if (withOgrz.size < 10) return null
    val inBand = withOgrz.count { it.t_ogrz!! in lo..hi }
    val inBandPct = inBand * 100.0 / withOgrz.size

    // błąd prognozy: pred(t) vs Ogrz.(t + W), tolerancja dopasowania ±90 s
    var errSum = 0.0; var errN = 0
    if (wMin > 0) {
        val ts = LongArray(withOgrz.size) { withOgrz[it].ts }
        val lastTs = ts.last()
        for (r in rows) {
            val pred = r.zd_pred ?: continue
            if (!pred.isFinite()) continue
            val target = r.ts + wMin * 60_000L
            if (target > lastTs) break
            var a = 0; var b = ts.size - 1
            while (a < b) { val m = (a + b) / 2; if (ts[m] < target) a = m + 1 else b = m }
            val cand = listOfNotNull(withOgrz.getOrNull(a - 1), withOgrz.getOrNull(a)).minByOrNull { abs(it.ts - target) } ?: continue
            if (abs(cand.ts - target) > 90_000L) continue
            errSum += abs(pred - cand.t_ogrz!!); errN++
        }
    }
    val meanAbsErr = if (errN > 0) errSum / errN else Double.NaN

    var moves = 0; var opens = 0; var closes = 0; var against = 0
    rows.forEachIndexed { i, r ->
        if (r.regMoveOn != true) return@forEachIndexed
        moves++
        val dir = regMoveDirection(rows, i)
        if (dir > 0) opens++ else if (dir < 0) closes++
        val t = r.t_ogrz ?: return@forEachIndexed
        if ((dir < 0 && t < lo) || (dir > 0 && t > hi)) against++
    }

    val verdict = when {
        inBandPct >= 60.0 && against == 0 -> "Regulator trzyma pasmo. Nic nie zmieniaj."
        meanAbsErr.isFinite() && meanAbsErr > 3.0 && against >= 2 ->
            "Prognoza przesadza (błąd > 3 °C) i są ruchy pod prąd — skróć wyprzedzenie (teraz $wMin min)."
        moves >= 5 && inBandPct < 40.0 -> "Dużo ruchów, mało czasu w paśmie — wydłuż minimalny odstęp między ruchami."
        inBandPct < 30.0 -> "Czujnik poza pasmem przez większość czasu — sprawdź poprawkę czujnika (odstęp „Kocioł wg reg.” od Ogrz. przy załączeniach pompy)."
        else -> "Umiarkowanie. Obserwuj kolejny cykl, zanim coś zmienisz."
    }
    return RegAnalysis(inBandPct, withOgrz.size, meanAbsErr, errN, moves, opens, closes, against, verdict)
}
