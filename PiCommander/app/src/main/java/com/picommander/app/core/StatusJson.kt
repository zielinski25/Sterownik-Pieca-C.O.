package com.picommander.app.core

/** Prosty odczyt statusu urzadzenia ESP z JSON-a /api/status (bez bibliotek). */
object StatusJson {
    /**
     * Plaska lista klucz -> wartosc z JSON-a. Zagniezdzenia: klucz.podklucz.
     * Nie-JSON lub blad = pusta lista (ekran pokaze wtedy surowy tekst).
     */
    fun rows(json: String): List<Pair<String, String>> {
        val wynik = mutableListOf<Pair<String, String>>()
        try {
            val obj = org.json.JSONObject(json)
            for (k in obj.keys()) {
                val v = obj.get(k)
                when (v) {
                    is org.json.JSONObject -> {
                        for (k2 in v.keys()) wynik.add("$k.$k2" to v.get(k2).toString())
                    }
                    is org.json.JSONArray -> wynik.add(k to v.toString().take(100))
                    else -> wynik.add(k to v.toString())
                }
            }
        } catch (e: Exception) {
            return emptyList()
        }
        return wynik.sortedBy { it.first }
    }
}
