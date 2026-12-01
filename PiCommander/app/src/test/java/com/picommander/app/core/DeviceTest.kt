package com.picommander.app.core

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class DeviceTest {

    @Test
    fun zapis_i_odczyt_json_zachowuje_pola() {
        val d = Device(
            id = "id-1",
            name = "Ryby",
            host = "192.168.100.40",
            port = 2222,
            user = "root",
            password = "haslo",
            type = "ESP",
            mac = "AA:BB:CC:DD:EE:FF",
            note = "akwarium",
            timeoutSec = 25,
            authMode = "KLUCZE",
            quickCmds = listOf("systemctl status ryby", "tail -n 20 /var/log/ryby.log"),
            favDirs = listOf("/home/root", "/etc"),
            httpPort = 8080
        )
        val d2 = Device.fromJson(JSONObject(d.toJson().toString()))
        assertEquals(d, d2)
    }

    @Test
    fun pola_z_domyslnymi_wartosciami_wstecznie_zgodne() {
        val old = JSONObject()
            .put("id", "x")
            .put("name", "Stary")
            .put("host", "10.0.0.9")
        val d = Device.fromJson(old)
        assertEquals(22, d.port)
        assertEquals(15, d.timeoutSec)
        assertEquals("HASLO", d.authMode)
        assertTrue(d.quickCmds.isEmpty())
        assertTrue(d.favDirs.isEmpty())
        assertEquals(0, d.httpPort)
    }

    @Test
    fun efektywny_port_http_dla_esp_i_zwyklych() {
        assertEquals(80, Device(id = "a", name = "e", host = "h", type = "ESP").effHttpPort())
        assertEquals(0, Device(id = "a", name = "p", host = "h", type = "RPI").effHttpPort())
        assertEquals(8080, Device(id = "a", name = "p", host = "h", type = "RPI", httpPort = 8080).effHttpPort())
    }

    @Test
    fun pusta_lista_daje_pusty_json() {
        assertTrue(DeviceStore.parse("").isEmpty())
        assertEquals("[]", DeviceStore.dump(emptyList()))
    }

    @Test
    fun store_roundtrip_dwie_pozycje() {
        val list = listOf(
            Device(id = "a", name = "Pi", host = "10.0.0.1"),
            Device(
                id = "b",
                name = "Drukarka",
                host = "10.0.0.2",
                type = "DRUKARKA",
                quickCmds = listOf("lpstat -p")
            )
        )
        val parsed = DeviceStore.parse(DeviceStore.dump(list))
        assertEquals(list, parsed)
    }

    @Test
    fun typy_zawieraja_podstawowe_profile() {
        assertTrue(Device.TYPES.contains("RPI"))
        assertTrue(Device.TYPES.contains("DRUKARKA"))
        assertTrue(Device.TYPES.contains("DEKODER"))
    }

    @Test
    fun emoji_dla_typow() {
        assertEquals("\uD83D\uDDA5\uFE0F", Device.emoji("RPI"))
        assertEquals("\uD83D\uDCFA", Device.emoji("DEKODER"))
        assertEquals("\uD83D\uDCE6", Device.emoji("INNE"))
        assertEquals("\uD83D\uDCE6", Device.emoji("cos"))
    }

    @Test
    fun httpBase_z_portem() {
        val esp = Device(id = "1", name = "ryby", host = "192.168.100.50", type = "ESP")
        assertEquals("http://192.168.100.50:80", esp.httpBase())
        val centrala = Device(id = "2", name = "c", host = "192.168.100.151", httpPort = 80)
        assertEquals("http://192.168.100.151:80", centrala.httpBase())
        val custom = Device(id = "3", name = "c", host = "host", type = "ESP", httpPort = 8080)
        assertEquals("http://host:8080", custom.httpBase())
    }
}
