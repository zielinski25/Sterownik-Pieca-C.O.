package com.picommander.app.ui

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.picommander.app.core.Device
import com.picommander.app.core.HttpClient
import com.picommander.app.core.NetTools
import com.picommander.app.core.Prefs
import com.picommander.app.core.RemoteFile
import com.picommander.app.core.Res
import com.picommander.app.core.Shell
import com.picommander.app.core.SshClient
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.InputStream
import java.io.OutputStream
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.util.UUID

enum class Screen { LIST, MENU, ADD, SCANNER, TERMINAL, FILES, INFO, MONITOR, PROCS, QUICK, WEB, STATUS }

data class ScanHit(val ip: String, val ports: List<Int>, val title: String = "")

/**
 * Jeden model stanu aplikacji (Compose state) — wzór z projektu pieca.
 * Blokujące operacje SSH idą na Dispatchers.IO.
 */
class AppModel(private val ctx: Context) {

    val prefs = Prefs(ctx)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)

    // --- urządzenia ---
    val devices = mutableStateListOf<Device>()
    val onlineMap = mutableStateMapOf<String, Boolean>()
    var current by mutableStateOf<Device?>(null)
    var editing by mutableStateOf<Device?>(null)
    var screen by mutableStateOf(Screen.LIST)
    var toast by mutableStateOf<String?>(null)

    // --- terminal ---
    var termBusy by mutableStateOf(false)
    var termOut by mutableStateOf("Wpisz komendę i naciśnij WYKONAJ.")
    var lastAnswer by mutableStateOf("")
    val termHistory = mutableStateListOf<String>()

    // --- pliki ---
    var filesBusy by mutableStateOf(false)
    var filesPath by mutableStateOf("")
    val files = mutableStateListOf<RemoteFile>()
    var filesError by mutableStateOf<String?>(null)

    // --- skaner ---
    var scanning by mutableStateOf(false)
    var scanProgress by mutableStateOf(0)
    var scanTotal by mutableStateOf(0)
    val scanFound = mutableStateListOf<ScanHit>()
    var scanCidr by mutableStateOf(prefs.getString(Prefs.K_SCAN_CIDR, "192.168.100.0/24"))
    private var scanJob: Job? = null

    init {
        devices.addAll(prefs.loadDevices())
    }

    // ---------- urządzenia ----------

    fun saveDevices() = prefs.saveDevices(devices.toList())

    fun upsertDevice(d: Device) {
        val i = devices.indexOfFirst { it.id == d.id }
        if (i >= 0) devices[i] = d else devices.add(d)
        saveDevices()
    }

    fun removeDevice(d: Device) {
        devices.removeAll { it.id == d.id }
        if (current?.id == d.id) current = null
        saveDevices()
    }

    /** Dopisuje szablony szybkich komend (bez duplikatów, max 8) i zapisuje urządzenie. */
    fun addQuickTemplates(t: Device, szablony: List<String>) {
        val merged = (t.quickCmds + szablony).distinct().take(8)
        val nd = t.copy(quickCmds = merged)
        upsertDevice(nd)
        if (current?.id == nd.id) current = nd
        toast = "Szablony dodane (${nd.quickCmds.size} poleceń)"
    }

    fun newId(): String = UUID.randomUUID().toString()

    // ---------- ulubione foldery (per urządzenie) ----------

    fun isFav(path: String): Boolean = current?.favDirs?.contains(path) == true

    fun toggleFav(path: String) {
        val d = current ?: return
        val favs = d.favDirs.toMutableList()
        val updated = if (favs.remove(path)) {
            toast = "Usunięto z ulubionych"
            d.copy(favDirs = favs)
        } else {
            favs.add(path)
            toast = "Dodano do ulubionych: $path"
            d.copy(favDirs = favs)
        }
        upsertDevice(updated)
        current = updated
    }

    // ---------- schowek plików: kopiuj / przenieś → wklej ----------

    data class FileClip(val name: String, val path: String, val isDir: Boolean, val move: Boolean)

    var fileClip by mutableStateOf<FileClip?>(null)

    fun pasteClip() {
        val d = current ?: return
        val clip = fileClip ?: return
        val dst = joinPath(filesPath, clip.name)
        if (dst == clip.path) {
            toast = "To ten sam katalog"
            return
        }
        val q = Shell::quote
        val cmd = when {
            clip.move -> "mv ${q(clip.path)} ${q(dst)}"
            clip.isDir -> "cp -R ${q(clip.path)} ${q(dst)}"
            else -> "cp ${q(clip.path)} ${q(dst)}"
        }
        filesBusy = true
        filesError = null
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(d).exec(cmd) }
            filesBusy = false
            when (r) {
                is Res.Ok -> {
                    toast = if (clip.move) "Przeniesiono ${clip.name}" else "Skopiowano ${clip.name}"
                    if (clip.move) fileClip = null
                    refreshFiles()
                }
                is Res.Err -> {
                    filesError = r.msg
                    toast = "BŁĄD: ${r.msg}"
                }
            }
        }
    }

    /** Szybki test „czy urządzenie odpowiada na porcie" — kropki online/offline na liście. */
    fun refreshOnline() {
        val snapshot = devices.toList()
        scope.launch {
            snapshot.forEach { d ->
                launch {
                    val up = withContext(Dispatchers.IO) {
                        probe(d.host, d.port, 600) ||
                                (d.effHttpPort() > 0 && probe(d.host, d.effHttpPort(), 600))
                    }
                    onlineMap[d.id] = up
                }
            }
        }
    }

    /** Jednorazowe wykonanie komendy na bieżącym urządzeniu (Informacje, Monitor, Procesy). */
    fun execOn(device: Device, cmd: String, onDone: (String) -> Unit) {
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(device).exec(cmd) }
            onDone(
                when (r) {
                    is Res.Ok -> r.value.ifBlank { "(brak wyniku)" }
                    is Res.Err -> "BŁĄD: ${r.msg}"
                }
            )
        }
    }

    fun testDevice(d: Device) {
        toast = "Testuję ${d.host}…"
        if (d.isEsp()) {
            scope.launch {
                val u = HttpClient.url(d.host, d.effHttpPort().coerceAtLeast(80), "/")
                val r = withContext(Dispatchers.IO) { HttpClient.get(u) }
                toast = when {
                    r.code in 200..299 -> "✓ ${d.name} — HTTP ${r.code} OK"
                    r.code == -1 -> "✗ ${d.name}: ${r.body}"
                    else -> "✗ ${d.name}: HTTP ${r.code}"
                }
            }
            return
        }
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(d).test() }
            toast = when (r) {
                is Res.Ok ->
                    if (r.value.contains("PiCommander-OK")) "✓ ${d.name} — połączenie OK"
                    else "Odpowiedź: ${r.value.take(100)}"
                is Res.Err -> "✗ ${d.name}: ${r.msg}"
            }
        }
    }

    fun sendWol(d: Device) {
        val mac = NetTools.normalizeMac(d.mac)
        if (mac == null) {
            toast = "Brak poprawnego adresu MAC (wpisz go w edycji urządzenia)"
            return
        }
        toast = "Wysyłam WoL do ${d.name}…"
        scope.launch {
            val ok = withContext(Dispatchers.IO) {
                try {
                    val pkt = NetTools.magicPacket(mac)
                    DatagramSocket().use { s ->
                        s.broadcast = true
                        s.send(
                            DatagramPacket(
                                pkt, pkt.size,
                                InetAddress.getByName("255.255.255.255"), 9
                            )
                        )
                    }
                    true
                } catch (_: Exception) {
                    false
                }
            }
            toast = if (ok) "Wysłano WoL (${d.mac})" else "Nie udało się wysłać WoL"
        }
    }

    // ---------- terminal ----------

    fun runCommand(cmd: String) {
        val d = current ?: return
        if (cmd.isBlank()) return
        if (d.isEsp() || cmd.startsWith("http://") || cmd.startsWith("https://")) {
            runHttp(d, cmd)
            return
        }
        if (!termHistory.contains(cmd)) termHistory.add(0, cmd)
        termBusy = true
        termOut = "Łączę z ${d.host}…"
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(d).exec(cmd) }
            val out = when (r) {
                is Res.Ok -> r.value.ifBlank { "(brak wyniku)" }
                is Res.Err -> "BŁĄD: ${r.msg}"
            }
            termOut = out
            lastAnswer = out
            termBusy = false
        }
    }

    /** Polecenie dla urządzeń bez SSH (ESP): ścieżka, GET/POST z ciałem albo pełny adres → HTTP. */
    private fun runHttp(d: Device, cmd: String) {
        val req = HttpClient.parseReq(
            cmd,
            "http://${d.host}:${d.effHttpPort().coerceAtLeast(80)}"
        )
        if (!termHistory.contains(cmd)) termHistory.add(0, cmd)
        termBusy = true
        termOut = "Łączę HTTP ${req.method} ${req.url}…"
        scope.launch {
            val r = withContext(Dispatchers.IO) { HttpClient.request(req) }
            val out = r.asText()
            termOut = out
            lastAnswer = out
            termBusy = false
        }
    }

    /** Otwiera adres w zewnętrznej przeglądarce telefonu. */
    fun openInBrowser(url: String) {
        try {
            val i = android.content.Intent(
                android.content.Intent.ACTION_VIEW,
                Uri.parse(url)
            )
            i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
            ctx.startActivity(i)
        } catch (e: Exception) {
            toast = "BŁĄD: ${e.message}"
        }
    }

    // ---------- pliki ----------

    fun refreshFiles() {
        val d = current ?: return
        filesBusy = true
        filesError = null
        scope.launch {
            val c = SshClient(d)
            if (filesPath.isBlank()) {
                when (val p = withContext(Dispatchers.IO) { c.pwd() }) {
                    is Res.Ok -> filesPath = p.value
                    is Res.Err -> {
                        filesError = p.msg
                        filesBusy = false
                        return@launch
                    }
                }
            }
            when (val r = withContext(Dispatchers.IO) { c.list(filesPath) }) {
                is Res.Ok -> {
                    files.clear()
                    files.addAll(r.value)
                }
                is Res.Err -> filesError = r.msg
            }
            filesBusy = false
        }
    }

    fun enterDir(f: RemoteFile) {
        filesPath = f.path
        refreshFiles()
    }

    fun goUp() {
        val i = filesPath.lastIndexOf('/')
        filesPath = if (i <= 0) "/" else filesPath.substring(0, i)
        refreshFiles()
    }

    fun deleteFile(f: RemoteFile) {
        val d = current ?: return
        filesBusy = true
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(d).delete(f.path, f.isDir) }
            toast = when (r) {
                is Res.Ok -> "Usunięto ${f.name}"
                is Res.Err -> "BŁĄD usuwania: ${r.msg}"
            }
            filesBusy = false
            refreshFiles()
        }
    }

    fun renameFile(f: RemoteFile, newName: String) {
        val d = current ?: return
        if (newName.isBlank()) return
        val target = joinPath(filesPath, newName)
        filesBusy = true
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(d).rename(f.path, target) }
            toast = when (r) {
                is Res.Ok -> "Zmieniono nazwę na $newName"
                is Res.Err -> "BŁĄD zmiany nazwy: ${r.msg}"
            }
            filesBusy = false
            refreshFiles()
        }
    }

    fun makeDir(name: String) {
        val d = current ?: return
        if (name.isBlank()) return
        filesBusy = true
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(d).mkdir(joinPath(filesPath, name)) }
            toast = when (r) {
                is Res.Ok -> "Utworzono katalog $name"
                is Res.Err -> "BŁĄD tworzenia katalogu: ${r.msg}"
            }
            filesBusy = false
            refreshFiles()
        }
    }

    fun loadText(f: RemoteFile, onDone: (String?) -> Unit) {
        val d = current ?: return
        filesBusy = true
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(d).readText(f.path) }
            filesBusy = false
            when (r) {
                is Res.Ok -> onDone(r.value)
                is Res.Err -> {
                    toast = "BŁĄD odczytu: ${r.msg}"
                    onDone(null)
                }
            }
        }
    }

    fun saveText(f: RemoteFile, text: String, onDone: () -> Unit) {
        val d = current ?: return
        filesBusy = true
        scope.launch {
            val r = withContext(Dispatchers.IO) { SshClient(d).writeText(f.path, text) }
            toast = when (r) {
                is Res.Ok -> "Zapisano ${f.name}"
                is Res.Err -> "BŁĄD zapisu: ${r.msg}"
            }
            filesBusy = false
            onDone()
        }
    }

    fun uploadTo(input: InputStream, name: String) {
        val d = current ?: return
        val target = joinPath(filesPath, name)
        filesBusy = true
        scope.launch {
            val r = withContext(Dispatchers.IO) {
                try {
                    SshClient(d).upload(input, target)
                } finally {
                    try { input.close() } catch (_: Exception) {}
                }
            }
            toast = when (r) {
                is Res.Ok -> "Wgrano $name"
                is Res.Err -> "BŁĄD wgrywania: ${r.msg}"
            }
            filesBusy = false
            refreshFiles()
        }
    }

    fun downloadTo(f: RemoteFile, out: OutputStream, onDone: () -> Unit) {
        val d = current ?: return
        filesBusy = true
        scope.launch {
            val r = withContext(Dispatchers.IO) {
                try {
                    SshClient(d).download(f.path, out)
                } finally {
                    try { out.close() } catch (_: Exception) {}
                }
            }
            toast = when (r) {
                is Res.Ok -> "Pobrano ${f.name} na telefon"
                is Res.Err -> "BŁĄD pobierania: ${r.msg}"
            }
            filesBusy = false
            onDone()
        }
    }

    fun displayNameOf(uri: Uri): String {
        try {
            ctx.contentResolver.query(uri, null, null, null, null)?.use { c ->
                val idx = c.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                if (c.moveToFirst() && idx >= 0) {
                    val n = c.getString(idx)
                    if (!n.isNullOrBlank()) return n
                }
            }
        } catch (_: Exception) {
        }
        return uri.lastPathSegment ?: "plik.bin"
    }

    // ---------- skaner ----------

    fun startScan() {
        if (scanning) return
        val ips = try {
            NetTools.ipsForCidr(scanCidr)
        } catch (e: IllegalArgumentException) {
            toast = e.message ?: "Zły adres CIDR"
            return
        }
        prefs.putString(Prefs.K_SCAN_CIDR, scanCidr)
        scanFound.clear()
        scanProgress = 0
        scanTotal = ips.size
        scanning = true
        scanJob = scope.launch {
            try {
                // Grupy po SCAN_PARALLEL hostów — bez limitu 254 równoległych socketów
                // przytłaczało radio WiFi telefonu i skan nic nie znajdował (0.1.x).
                for (chunk in ips.chunked(SCAN_PARALLEL)) {
                    coroutineScope {
                        for (ip in chunk) {
                            launch {
                                val open = mutableListOf<Int>()
                                for (p in SCAN_PORTS) {
                                    if (!isActive) break
                                    if (withContext(Dispatchers.IO) { probe(ip, p) }) open.add(p)
                                }
                                if (open.isNotEmpty()) {
                                    scanFound.add(ScanHit(ip, open))
                                    scanFound.sortBy { it.ip.substringAfterLast('.').toIntOrNull() ?: 0 }
                                    // Nazwa urządzenia ze strony WWW („co to za sprzęt") — w tle,
                                    // na własnym scope, żeby nie spowalniać skanu.
                                    val wwwPort = open.firstOrNull { it == 80 || it == 8080 || it == 8000 || it == 5000 }
                                    if (wwwPort != null) {
                                        scope.launch {
                                            val r = withContext(Dispatchers.IO) {
                                                HttpClient.get("http://$ip:$wwwPort/", 1500)
                                            }
                                            val t = HttpClient.htmlTitle(r.body)
                                            if (t.isNotBlank()) {
                                                val idx = scanFound.indexOfFirst { it.ip == ip }
                                                if (idx >= 0) scanFound[idx] = scanFound[idx].copy(title = t)
                                            }
                                        }
                                    }
                                }
                                scanProgress++
                            }
                        }
                    }
                }
            } finally {
                scanning = false
            }
        }
    }

    fun stopScan() {
        scanJob?.cancel()
        scanning = false
    }

    fun addFromScan(hit: ScanHit) {
        val type = when {
            hit.ports.contains(9100) -> "DRUKARKA"
            hit.ports.contains(22) -> "RPI"
            hit.ports.contains(80) || hit.ports.contains(8080) -> "ESP"
            else -> "INNE"
        }
        val httpPort = when {
            hit.ports.contains(80) -> 80
            hit.ports.contains(8080) -> 8080
            else -> 0
        }
        upsertDevice(
            Device(
                id = newId(),
                name = hit.ip,
                host = hit.ip,
                port = if (hit.ports.contains(22)) 22 else hit.ports.first(),
                user = "pi",
                type = type,
                httpPort = httpPort
            )
        )
        toast = "Dodano ${hit.ip}"
    }

    private fun probe(ip: String, port: Int, timeoutMs: Int = 800): Boolean = try {
        Socket().use { s ->
            s.connect(InetSocketAddress(ip, port), timeoutMs)
            true
        }
    } catch (_: Exception) {
        false
    }

    private fun joinPath(dir: String, name: String): String =
        if (dir.endsWith("/")) dir + name else "$dir/$name"

    companion object {
        /** Kolejność od najczęstszych: SSH, HTTP, OctoPrint (5000), HTTPS, Telnet, drukarka. */
        val SCAN_PORTS = listOf(22, 80, 8080, 5000, 443, 23, 9100, 8000)

        /** Ile hostów skanujemy jednocześnie (reszta w kolejnych grupach). */
        const val SCAN_PARALLEL = 32
    }
}
