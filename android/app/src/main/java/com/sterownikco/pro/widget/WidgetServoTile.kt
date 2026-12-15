package com.sterownikco.pro.widget

import com.sterownikco.pro.core.servoPercent

/* ══════════════════════════════════════════════════════════════════════════
   [0.31.129] Kafelek KLAPA · SYBEREK w widżecie.

   Gdy centrala pracuje jako TROCINIAK (ustawienie `wybor` = 1), kolektor
   słoneczny i tak nic nie wnosi — w jego miejscu (klucz `t_panel`, w każdym
   wariancie widżetu i bez przestawiania konfiguracji) pokazujemy pozycje serw:

        KLAPA · SYBEREK
         28%↑ 100%

   • procent zakresu roboczego jak w arkuszu Serwo i na wykresach: klapa 0..katMaxKlapy,
     syberek katMinSyberka..90°. Dla starszych central bez tych pól zachowujemy zakres 0..180° / 0..90°.
   • strzałka przy tej pozycji, która ostatnio się zmieniła: ↑ otwieranie,
     ↓ zamykanie. Serwo pokonuje pełny zakres w ~3,6 s, więc „w ruchu” nigdy
     nie trafi w migawkę — kierunek liczymy z porównania kolejnych migawek
     i pokazujemy przez ARROW_MS od zaobserwowanej zmiany;
   • mała linijka pod spodem: „ruch 3 min temu” ze statusu `zd.ost_ruch_min`
     (regulator; ruchy ręczne nie mają tej informacji → linijka znika).

   Czysta logika bez Androida — testy w WidgetServoTileTest.
   ══════════════════════════════════════════════════════════════════════════ */
internal object WidgetServoTile {
    /** Jak długo po zaobserwowanej zmianie pokazujemy strzałkę. */
    const val ARROW_MS = 10L * 60_000L

    /** Ostatnie znane pozycje + kierunek i czas ostatniej zmiany każdej z nich. */
    data class Motion(
        val klapa: Int?, val syberek: Int?,
        val dirK: Int = 0, val tsK: Long = 0L,
        val dirS: Int = 0, val tsS: Long = 0L
    )

    private fun asInt(raw: Any?): Int? = when (raw) {
        is Number -> raw.toDouble().takeIf { it.isFinite() && it % 1.0 == 0.0 }?.toInt()
        is String -> raw.trim().toIntOrNull()
        else -> null
    }

    fun klapaDeg(raw: Any?): Int? = asInt(raw)?.takeIf { it in 0..180 }
    fun syberekDeg(raw: Any?): Int? = asInt(raw)?.takeIf { it in 0..90 }

    /** Błędna/brakująca nastawa zakresu oznacza starą centralę: 180° klapy i 0° syberka. */
    fun klapaMaxDeg(raw: Any?): Int = asInt(raw)?.takeIf { it in 10..180 } ?: 180
    fun syberekMinDeg(raw: Any?): Int = asInt(raw)?.takeIf { it in 0..80 } ?: 0

    /** Kafelek zastępuje panel tylko w trybie trociniaka i tylko, gdy obie pozycje są sensowne. */
    fun active(wybor: Any?, klapa: Any?, syberek: Any?): Boolean =
        asInt(wybor) == 1 && klapaDeg(klapa) != null && syberekDeg(syberek) != null

    fun klapaPct(deg: Int, maxDeg: Int = 180): Int =
        servoPercent(deg, 0, maxDeg.coerceIn(10, 180))

    fun syberekPct(deg: Int, minDeg: Int = 0): Int =
        servoPercent(deg, minDeg.coerceIn(0, 80), 90)

    /** Nowa migawka: zapamiętaj pozycje; jeśli któraś się zmieniła — kierunek i czas. */
    fun update(prev: Motion?, klapa: Int?, syberek: Int?, now: Long): Motion {
        var dirK = prev?.dirK ?: 0; var tsK = prev?.tsK ?: 0L
        var dirS = prev?.dirS ?: 0; var tsS = prev?.tsS ?: 0L
        val pk = prev?.klapa; val ps = prev?.syberek
        if (klapa != null && pk != null && klapa != pk) { dirK = if (klapa > pk) 1 else -1; tsK = now }
        if (syberek != null && ps != null && syberek != ps) { dirS = if (syberek > ps) 1 else -1; tsS = now }
        return Motion(klapa ?: pk, syberek ?: ps, dirK, tsK, dirS, tsS)
    }

    fun arrow(dir: Int, ts: Long, now: Long): String =
        if (dir == 0 || ts <= 0L || now - ts < 0L || now - ts > ARROW_MS) "" else if (dir > 0) "↑" else "↓"

    fun label(short: Boolean): String = if (short) "KLAPA · SYB." else "KLAPA · SYBEREK"

    /** „28%↑ 100%” — pierwsza klapa, druga syberek (krótko: kafelek ma ~70 dp szerokości). */
    fun valueText(
        klapaDeg: Int,
        syberekDeg: Int,
        m: Motion?,
        now: Long,
        klapaMaxDeg: Int = 180,
        syberekMinDeg: Int = 0
    ): String {
        val aK = if (m == null) "" else arrow(m.dirK, m.tsK, now)
        val aS = if (m == null) "" else arrow(m.dirS, m.tsS, now)
        return "${klapaPct(klapaDeg, klapaMaxDeg)}%$aK ${syberekPct(syberekDeg, syberekMinDeg)}%$aS"
    }

    /** „ruch 3 min temu” / „ruch <1 min temu”; null gdy brak danych lub > 99 min. */
    fun lastMoveText(ostRuchMin: Any?): String? {
        val m = asInt(ostRuchMin) ?: return null
        if (m < 0 || m > 99) return null
        return if (m == 0) "ruch <1 min temu" else "ruch $m min temu"
    }

    fun encode(m: Motion): String =
        listOf(m.klapa ?: "", m.syberek ?: "", m.dirK, m.tsK, m.dirS, m.tsS).joinToString(";")

    fun decode(s: String?): Motion? {
        val p = s?.split(";") ?: return null
        if (p.size != 6) return null
        return try {
            Motion(
                klapa = p[0].toIntOrNull(), syberek = p[1].toIntOrNull(),
                dirK = p[2].toInt(), tsK = p[3].toLong(), dirS = p[4].toInt(), tsS = p[5].toLong()
            )
        } catch (e: Exception) { null }
    }
}
