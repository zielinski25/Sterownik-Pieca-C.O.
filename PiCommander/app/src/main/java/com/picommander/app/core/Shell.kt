package com.picommander.app.core

/**
 * Komendy zbierające dane z urządzenia (busybox/Linux — bez zależności od Raspbiana).
 * Odpowiedź w formacie „PC_KLUCZ: wartość", parsowana przez CmdParse.
 */
object Shell {

    /** Informacje o urządzeniu: host, system, jądro, architektura, uptime, użytkownicy. */
    const val INFO: String =
        "echo \"PC_HOST: \$(hostname 2>/dev/null)\"; " +
                "echo \"PC_UNAME: \$(uname -a 2>/dev/null)\"; " +
                "echo \"PC_UPTIME: \$(uptime 2>/dev/null)\"; " +
                "echo \"PC_ARCH: \$(uname -m 2>/dev/null)\"; " +
                "echo \"PC_OS: \$(grep PRETTY_NAME /etc/os-release 2>/dev/null | cut -d= -f2-)\"; " +
                "echo \"PC_USERS: \$(who 2>/dev/null | wc -l)\""

    /** Monitorowanie: obciążenie, RAM, dysk. */
    const val MONITOR: String =
        "echo \"PC_LOAD: \$(cat /proc/loadavg 2>/dev/null)\"; " +
                "echo \"PC_MEM: \$(free -m 2>/dev/null | grep -i mem | tr -s ' ')\"; " +
                "echo \"PC_DISK: \$(df -h / 2>/dev/null | tail -1 | tr -s ' ')\"; " +
                "echo \"PC_UPTIME: \$(uptime 2>/dev/null)\""

    /** Lista procesów (pierwsze 40 linii). */
    const val PROCS: String = "ps aux 2>/dev/null | head -40 || ps 2>/dev/null | head -40"

    /** Bezpieczne cytowanie ścieżki w powłoce (spacje, apostrofy, polskie znaki). */
    fun quote(s: String): String = "'" + s.replace("'", "'\\''") + "'"
}
