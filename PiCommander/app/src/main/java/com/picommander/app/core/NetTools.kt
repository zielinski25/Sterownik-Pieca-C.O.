package com.picommander.app.core

/**
 * Narzędzia sieciowe — czysta logika (bez Androida), testy JVM w NetToolsTest.
 */
object NetTools {

    /**
     * Lista adresów IP do skanowania dla CIDR. Na razie obsługiwany tylko /24
     * (typowa sieć domowa): zwraca .1 … .254 (bez adresu sieci i broadcastu).
     * Część hostowa w adresie jest ignorowana (192.168.100.5/24 == 192.168.100.0/24).
     */
    fun ipsForCidr(cidr: String): List<String> {
        val parts = cidr.trim().split("/")
        require(parts.size == 2) { "Podaj CIDR, np. 192.168.100.0/24" }
        val prefix = parts[1].trim().toIntOrNull()
            ?: throw IllegalArgumentException("Zły prefiks w $cidr")
        require(prefix == 24) { "Na razie obsługiwany jest tylko /24 (podano /$prefix)" }
        val octets = parts[0].trim().split(".").map {
            it.trim().toIntOrNull() ?: throw IllegalArgumentException("Zły adres IP w $cidr")
        }
        require(octets.size == 4 && octets.all { it in 0..255 }) { "Zły adres IP w $cidr" }
        return (1..254).map { "${octets[0]}.${octets[1]}.${octets[2]}.$it" }
    }

    /**
     * Normalizacja adresu MAC do 6 bajtów. Akceptuje "AA:BB:CC:DD:EE:FF",
     * "AA-BB-CC-DD-EE-FF" i sam heksadecymalny ciąg. Zwraca null gdy zły.
     */
    fun normalizeMac(raw: String): ByteArray? {
        val hex = raw.trim().replace(":", "").replace("-", "").replace(".", "")
        if (hex.length != 12 || !hex.all { it in '0'..'9' || it in 'a'..'f' || it in 'A'..'F' }) {
            return null
        }
        return ByteArray(6) { i -> hex.substring(i * 2, i * 2 + 2).toInt(16).toByte() }
    }

    /** Magiczny pakiet Wake-on-LAN: 6× FF + 16× powtórzony MAC. */
    fun magicPacket(mac: ByteArray): ByteArray {
        require(mac.size == 6) { "MAC musi mieć 6 bajtów" }
        val pkt = ByteArray(6 + 16 * 6)
        for (i in 0 until 6) pkt[i] = 0xFF.toByte()
        for (r in 0 until 16) {
            for (i in 0 until 6) pkt[6 + r * 6 + i] = mac[i]
        }
        return pkt
    }

    /** Podpowiedź usługi dla portu (do listy skanu). */
    fun serviceHint(port: Int): String = when (port) {
        22 -> "SSH"
        23 -> "Telnet"
        80, 8000, 8080, 8888 -> "HTTP"
        443 -> "HTTPS"
        5000 -> "HTTP (UPnP)"
        9100 -> "Drukarka"
        3232 -> "OTA ESP"
        else -> "?"
    }

    /** Ludzki opis urządzenia na podstawie portów (skan sieci). */
    fun deviceLabel(ports: List<Int>): String = when {
        ports.contains(9100) -> "Drukarka"
        ports.contains(22) && ports.any { it == 80 || it == 8080 || it == 8000 } -> "Linux + WWW (SSH)"
        ports.contains(22) -> "Linux (SSH)"
        ports.contains(23) && ports.any { it == 80 || it == 8080 } -> "Panel WWW (Telnet)"
        ports.any { it == 80 || it == 8080 || it == 8000 } -> "Panel WWW (ESP/ruter)"
        ports.contains(443) -> "Serwer HTTPS"
        else -> "Urządzenie sieciowe"
    }
}
