package com.sterownikco.pro.core

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** [0.31.134] Pola ostrzeżenia z centrali 3.60 (deficyt, przypomnienia) i 3.61 (próg trendu). */
class WygasanieNastawy361Test {

    @Test
    fun centrala361ParsesNewFields() {
        val s = PiecState()
        s.applyIncomingData(
            JSONObject(
                "{\"fw\":\"v3.61.0\",\"wygasanie\":true,\"dolozU\":95,\"dolozMin\":45," +
                    "\"dolozDeficyt\":7,\"dolozPrzyp\":60,\"dolozTrend\":1,\"trybRegSerw\":2}"
            )
        )

        assertEquals(7, s.dolozDeficyt)
        assertEquals(60, s.dolozPrzyp)
        assertEquals(1, s.dolozTrend)
        assertTrue(s.maDeficyt())
        assertTrue(s.maPrzypomnienia())
        assertTrue(s.maProgTrendu())
        assertEquals(7, s.progDeficytuC())
    }

    /** Centrala 3.59.x nie wysyła tych pól — aplikacja NIE może udawać, że są. */
    @Test
    fun centrala359DoesNotInventFields() {
        val s = PiecState()
        s.applyIncomingData(
            JSONObject("""{"fw":"v3.59.0","dolozU":95,"dolozMin":45,"trybRegSerw":2}""")
        )

        assertFalse(s.maDeficyt())
        assertFalse(s.maPrzypomnienia())
        assertFalse(s.maProgTrendu())
        // brak pola = centrala działała na 4 °C wpisanych w kod
        assertEquals(4, s.progDeficytuC())
        assertTrue(s.progTrenduOpis().startsWith("0"))
    }

    /** Centrala 3.60.x ma deficyt i przypomnienia, ale jeszcze nie próg trendu. */
    @Test
    fun centrala360HasDeficitButNoTrend() {
        val s = PiecState()
        s.applyIncomingData(
            JSONObject("""{"fw":"v3.60.0","dolozU":95,"dolozMin":45,"dolozDeficyt":7,"dolozPrzyp":60}""")
        )

        assertTrue(s.maDeficyt())
        assertTrue(s.maPrzypomnienia())
        assertFalse(s.maProgTrendu())
    }

    @Test
    fun outOfRangeValuesAreIgnored() {
        val s = PiecState()
        s.applyIncomingData(
            JSONObject("""{"dolozDeficyt":21,"dolozPrzyp":241,"dolozTrend":11}""")
        )

        assertFalse(s.maDeficyt())
        assertFalse(s.maPrzypomnienia())
        assertFalse(s.maProgTrendu())
    }

    @Test
    fun wersjaCentraliJestCzytana() {
        val s = PiecState()
        assertEquals(null, s.wersjaCentrali())          // brak `fw` = nie wiadomo

        s.applyIncomingData(JSONObject("""{"fw":"v3.61.0"}"""))
        assertTrue(s.centralaOd(3, 61, 0) == true)
        assertTrue(s.centralaOd(3, 62, 0) == false)
        assertTrue(s.centralaOd(3, 60, 0) == true)      // 3.61 jest nowsza niż 3.60
    }

    @Test
    fun podsumowanieWarunkuPokazujeDeficyt() {
        val s = PiecState()
        s.applyIncomingData(
            JSONObject("""{"t_ogrz":57.4,"tempZadServo":65,"dolozDeficyt":7,"zd":{"u":99,"v":-0.5}}""")
        )

        val opis = WygasanieNotify.podsumowanieWarunku(s)
        assertTrue(opis.contains("deficyt 7.6"))
        assertTrue(opis.contains("próg 7"))
        assertTrue(opis.contains("powietrze 99"))
        assertTrue(opis.contains("trend -0.5"))
    }

    @Test
    fun podsumowanieWarunkuBezZadanejNieZmyslaDeficytu() {
        val s = PiecState()
        s.applyIncomingData(JSONObject("""{"t_ogrz":57.4}"""))

        val opis = WygasanieNotify.podsumowanieWarunku(s)
        assertTrue(opis.contains("kocioł 57.4"))
        assertFalse(opis.contains("deficyt"))
    }

    @Test
    fun podsumowanieZJsonWTle() {
        val d = JSONObject("""{"t_ogrz":57.4,"tempZadServo":65,"dolozDeficyt":7,"zd":{"u":99,"v":-0.5}}""")
        val opis = WygasanieNotify.podsumowanieWarunku(d)
        assertTrue(opis.contains("deficyt 7.6"))
        assertTrue(opis.contains("powietrze 99"))
    }
}
