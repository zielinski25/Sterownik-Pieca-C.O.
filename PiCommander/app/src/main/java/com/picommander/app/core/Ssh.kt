package com.picommander.app.core

import com.jcraft.jsch.ChannelExec
import com.jcraft.jsch.ChannelSftp
import com.jcraft.jsch.JSch
import com.jcraft.jsch.Session
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.io.OutputStream
import java.util.Vector

/** Wynik operacji SSH — bez wyjątków wychodzących na zewnątrz. */
sealed class Res<out T> {
    data class Ok<T>(val value: T) : Res<T>()
    data class Err(val msg: String) : Res<Nothing>()
}

/** Plik/katalog na urządzeniu (SFTP). */
data class RemoteFile(
    val name: String,
    val path: String,
    val isDir: Boolean,
    val size: Long,
    val modified: Long
)

/**
 * Klient SSH/SFTP oparty na JSch (fork mwiede). Każda operacja otwiera
 * własne połączenie i zamyka je po zakończeniu — proste i bezpieczne na start.
 * Blokujące — wołaj z Dispatchers.IO.
 */
class SshClient(private val d: Device) {

    private fun connect(timeoutMs: Int = (d.timeoutSec.coerceIn(2, 120)) * 1000): Session {
        val jsch = JSch()
        val s = jsch.getSession(d.user, d.host, d.port)
        if (d.password.isNotEmpty()) s.setPassword(d.password)
        s.setConfig("StrictHostKeyChecking", "no")
        s.connect(timeoutMs)
        return s
    }

    /** Test połączenia: wykonuje `echo` i zwraca odpowiedź. */
    fun test(): Res<String> = exec("echo PiCommander-OK")

    /** Wykonaj komendę shell (exec, bez interaktywnego PTY). */
    fun exec(cmd: String, timeoutMs: Int = 15000): Res<String> {
        var session: Session? = null
        var ch: ChannelExec? = null
        return try {
            session = connect()
            ch = session.openChannel("exec") as ChannelExec
            ch.setCommand(cmd)
            val out = ByteArrayOutputStream()
            val err = ByteArrayOutputStream()
            ch.setOutputStream(out)
            ch.setErrStream(err)
            ch.connect(8000)
            val deadline = System.currentTimeMillis() + timeoutMs
            while (!ch.isClosed && System.currentTimeMillis() < deadline) Thread.sleep(50)
            if (!ch.isClosed) {
                Res.Err("Komenda przekroczyła limit czasu ($timeoutMs ms)")
            } else {
                var msg = out.toString("UTF-8")
                val e = err.toString("UTF-8")
                if (e.isNotBlank()) {
                    msg = if (msg.isBlank()) e else msg + "\n" + e
                }
                val code = ch.exitStatus
                if (code > 0) msg = msg + "\n[kod wyjścia: $code]"
                Res.Ok(msg)
            }
        } catch (ex: Exception) {
            Res.Err(ex.message ?: ex.javaClass.simpleName)
        } finally {
            try { ch?.disconnect() } catch (_: Exception) {}
            try { session?.disconnect() } catch (_: Exception) {}
        }
    }

    /** Aktualny katalog startowy na serwerze (katalog domowy użytkownika). */
    fun pwd(): Res<String> = sftpOp { it.pwd() }

    /** Lista plików w katalogu (posortowana: katalogi alfabetycznie, potem pliki). */
    fun list(path: String): Res<List<RemoteFile>> = sftpOp { ch ->
        @Suppress("UNCHECKED_CAST")
        val entries = ch.ls(path) as Vector<ChannelSftp.LsEntry>
        entries
            .filter { it.getFilename() != "." && it.getFilename() != ".." }
            .map { e ->
                val a = e.getAttrs()
                val dir = (a.getPermissions() and 0x4000) != 0
                RemoteFile(
                    name = e.getFilename(),
                    path = join(path, e.getFilename()),
                    isDir = dir,
                    size = a.getSize(),
                    modified = a.getMTime().toLong()
                )
            }
            .sortedWith(compareBy({ !it.isDir }, { it.name.lowercase() }))
    }

    /** Odczyt pliku tekstowego (limit bezpieczeństwa 512 KB). */
    fun readText(path: String, maxBytes: Int = 512 * 1024): Res<String> = sftpOp { ch ->
        val ins = ch.get(path)
        val text = try {
            ins.readCapped(maxBytes)
        } finally {
            try { ins.close() } catch (_: Exception) {}
        }
        text
    }

    /** Zapisz tekst jako plik (nadpisuje). */
    fun writeText(path: String, text: String): Res<Unit> = sftpOp { ch ->
        ch.put(ByteArrayInputStream(text.toByteArray(Charsets.UTF_8)), path)
        Unit
    }

    /** Wgraj strumień na urządzenie (nadpisuje). Strumień zamyka wywołujący. */
    fun upload(input: InputStream, path: String): Res<Unit> = sftpOp { ch ->
        ch.put(input, path)
        Unit
    }

    /** Pobierz plik do strumienia (np. do ContentResolver). */
    fun download(path: String, out: OutputStream): Res<Unit> = sftpOp { ch ->
        val ins = ch.get(path)
        try {
            ins.copyTo(out)
        } finally {
            try { ins.close() } catch (_: Exception) {}
        }
        Unit
    }

    /** Usuń plik albo pusty katalog. */
    fun delete(path: String, isDir: Boolean): Res<Unit> = sftpOp { ch ->
        if (isDir) ch.rmdir(path) else ch.rm(path)
        Unit
    }

    /** Zmień nazwę / przenieś. */
    fun rename(from: String, to: String): Res<Unit> = sftpOp { ch ->
        ch.rename(from, to)
        Unit
    }

    /** Utwórz katalog. */
    fun mkdir(path: String): Res<Unit> = sftpOp { ch ->
        ch.mkdir(path)
        Unit
    }

    private fun <T> sftpOp(block: (ChannelSftp) -> T): Res<T> {
        var session: Session? = null
        var ch: ChannelSftp? = null
        return try {
            session = connect()
            ch = session.openChannel("sftp") as ChannelSftp
            ch.connect(8000)
            Res.Ok(block(ch))
        } catch (ex: Exception) {
            Res.Err(ex.message ?: ex.javaClass.simpleName)
        } finally {
            try { ch?.disconnect() } catch (_: Exception) {}
            try { session?.disconnect() } catch (_: Exception) {}
        }
    }

    private fun join(dir: String, name: String): String =
        if (dir.endsWith("/")) dir + name else "$dir/$name"

    private fun InputStream.readCapped(max: Int): String {
        val buf = ByteArrayOutputStream()
        val tmp = ByteArray(8192)
        var total = 0
        while (total < max) {
            val n = read(tmp, 0, minOf(tmp.size, max - total))
            if (n < 0) break
            buf.write(tmp, 0, n)
            total += n
        }
        return buf.toString("UTF-8")
    }
}
