package com.picommander.app.core

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class NetToolsTest {

    @Test
    fun cidr_24_zwraca_254_adresy() {
        val ips = NetTools.ipsForCidr("192.168.100.0/24")
        assertEquals(254, ips.size)
        assertEquals("192.168.100.1", ips.first())
        assertEquals("192.168.100.254", ips.last())
    }

    @Test
    fun cidr_ignoruje_czesc_hosta() {
        assertEquals(
            NetTools.ipsForCidr("192.168.100.0/24"),
            NetTools.ipsForCidr("192.168.100.5/24")
        )
    }

    @Test(expected = IllegalArgumentException::class)
    fun zly_prefiks_rzuc_wyjatek() {
        NetTools.ipsForCidr("192.168.100.0/16")
    }

    @Test(expected = IllegalArgumentException::class)
    fun zly_adres_rzuc_wyjatek() {
        NetTools.ipsForCidr("192.168.100/24")
    }

    @Test
    fun mac_normalizacja() {
        val mac = NetTools.normalizeMac("aa:bb:cc:dd:ee:ff")
        assertNotNull(mac)
        assertEquals(6, mac!!.size)
        assertEquals(0xAA.toByte(), mac[0])
        assertEquals(0xFF.toByte(), mac[5])
        assertArrayEquals(mac, NetTools.normalizeMac("AA-BB-CC-DD-EE-FF"))
        assertArrayEquals(mac, NetTools.normalizeMac("aabb.ccdd.eeff".replace(".", "")))
    }

    @Test
    fun zly_mac_zwraca_null() {
        assertNull(NetTools.normalizeMac("aa:bb:cc"))
        assertNull(NetTools.normalizeMac("zz:zz:zz:zz:zz:zz"))
        assertNull(NetTools.normalizeMac(""))
    }

    @Test
    fun magiczny_pakiet_budowa() {
        val mac = NetTools.normalizeMac("01:02:03:04:05:06")!!
        val pkt = NetTools.magicPacket(mac)
        assertEquals(102, pkt.size)
        for (i in 0 until 6) assertEquals(0xFF.toByte(), pkt[i])
        for (r in 0 until 16) {
            for (i in 0 until 6) assertEquals(mac[i], pkt[6 + r * 6 + i])
        }
    }

    @Test
    fun podpowiedzi_portow() {
        assertEquals("SSH", NetTools.serviceHint(22))
        assertEquals("HTTP", NetTools.serviceHint(80))
        assertEquals("Telnet", NetTools.serviceHint(23))
        assertEquals("Drukarka", NetTools.serviceHint(9100))
        assertEquals("?", NetTools.serviceHint(12345))
    }

    @Test
    fun opis_typu_urzadzenia() {
        assertEquals("Linux + WWW (SSH)", NetTools.deviceLabel(listOf(22, 80, 8080)))
        assertEquals("Linux (SSH)", NetTools.deviceLabel(listOf(22)))
        assertEquals("Drukarka", NetTools.deviceLabel(listOf(9100)))
        assertEquals("Panel WWW (ESP/ruter)", NetTools.deviceLabel(listOf(8080)))
        assertEquals("Panel WWW (Telnet)", NetTools.deviceLabel(listOf(80, 23)))
        assertEquals("Urządzenie sieciowe", NetTools.deviceLabel(listOf(12345)))
    }
}
