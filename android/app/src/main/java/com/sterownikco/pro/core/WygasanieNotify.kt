package com.sterownikco.pro.core

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.net.Uri
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import com.sterownikco.pro.R
import com.sterownikco.pro.WygasanieActivity

/** Full-screen informational warning, separate from smoke/overheat safety alarm loops. */
internal object WygasanieNotify {
    private const val CHANNEL_ID = "mozliwe_wygasanie_fullscreen_v1"
    private const val NOTIFICATION_ID = 0x584743
    const val ACTION_CLOSE = "com.sterownikco.pro.WYGASANIE_CLOSED"
    private const val PREFS = "wygasanie_notify"

    /**
     * [0.31.134] Jedno zdanie „dlaczego" — z tych samych pól, które zna aplikacja.
     * Pokazywanie samych progów bez odczytu było bezużyteczne: nie dało się ocenić,
     * czy ostrzeżenie jest realne. Puste pola po prostu znikają z opisu.
     */
    fun podsumowanieWarunku(s: PiecState): String {
        val czesci = ArrayList<String>(3)
        if (s.hasData("t_ogrz") && s.t_ogrz.isFinite()) {
            val zadana = if (s.hasData("tempZadServo") && s.tempZadServo > 0) s.tempZadServo.toDouble() else Double.NaN
            val prog = s.progDeficytuC()
            val deficyt = if (zadana.isFinite()) zadana - s.t_ogrz else Double.NaN
            czesci.add(
                if (deficyt.isFinite())
                    "kocioł ${s.fmt1(s.t_ogrz)} °C, zadana ${s.fmt1(zadana)} °C → deficyt ${s.fmt1(deficyt)} °C (próg $prog °C)"
                else "kocioł ${s.fmt1(s.t_ogrz)} °C"
            )
        }
        if (s.zdU >= 0) czesci.add("powietrze ${s.zdU} %")
        if (s.zdV.isFinite()) czesci.add("trend ${s.fmt1(s.zdV)} °C/h")
        return czesci.joinToString(" · ")
    }

    /**
     * [0.31.134] To samo podsumowanie dla monitora w tle, który ma tylko JSON statusu.
     * Wartości poza zakresem traktujemy jak brak — lepiej pokazać mniej niż nieprawdę.
     */
    fun podsumowanieWarunku(d: org.json.JSONObject): String {
        fun l(v: Any?, min: Double, max: Double): Double {
            val x = (v as? Number)?.toDouble() ?: return Double.NaN
            return if (x.isFinite() && x >= min && x <= max) x else Double.NaN
        }
        fun f1(v: Double) = String.format(java.util.Locale.US, "%.1f", v)
        val czesci = ArrayList<String>(3)
        val kociol = l(d.opt("t_ogrz"), 0.0, 99.0)
        val zadana = l(d.opt("tempZadServo"), 0.0, 100.0)
        val prog = l(d.opt("dolozDeficyt"), 1.0, 20.0).let { if (it.isFinite()) it.toInt() else 4 }
        if (kociol.isFinite()) {
            czesci.add(
                if (zadana.isFinite())
                    "kocioł ${f1(kociol)} °C, zadana ${f1(zadana)} °C → deficyt ${f1(zadana - kociol)} °C (próg $prog °C)"
                else "kocioł ${f1(kociol)} °C"
            )
        }
        val zd = d.optJSONObject("zd")
        if (zd != null) {
            val u = l(zd.opt("u"), 0.0, 100.0)
            if (u.isFinite()) czesci.add("powietrze ${u.toInt()} %")
            val v = l(zd.opt("v"), -10.0, 10.0)
            if (v.isFinite()) czesci.add("trend ${f1(v)} °C/h")
        }
        return czesci.joinToString(" · ")
    }

    /** Dedupe foreground and background polling; one server event creates one alert per phone. */
    fun onStatus(ctx: Context, active: Boolean, muted: Boolean, sequence: Long?, warunek: String = "") {
        synchronized(this) {
            val prefs = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            val hadState = prefs.contains("active")
            val wasActive = prefs.getBoolean("active", false)
            val wasMuted = prefs.getBoolean("muted", false)
            val hadSequence = prefs.contains("sequence")
            val previousSequence = prefs.getLong("sequence", Long.MIN_VALUE)
            if (!active || muted) {
                cancel(ctx)
                val editor = prefs.edit().putBoolean("active", active).putBoolean("muted", muted)
                if (sequence != null) editor.putLong("sequence", sequence)
                editor.commit()
                return
            }
            val isNewEvent = !hadState || !wasActive || wasMuted ||
                (sequence != null && (!hadSequence || sequence != previousSequence))
            if (isNewEvent) post(ctx, sequence ?: 0L, warunek)
            val editor = prefs.edit().putBoolean("active", true).putBoolean("muted", false)
            if (sequence != null) editor.putLong("sequence", sequence)
            editor.commit()
        }
    }

    private fun post(ctx: Context, sequence: Long, warunek: String = "") {
        val manager = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val soundUri = Uri.parse("android.resource://${ctx.packageName}/${R.raw.wygasanie_4pikniecia}")
        val soundAttributes = AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ALARM)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
            .build()
        if (Build.VERSION.SDK_INT >= 26) {
            manager.createNotificationChannel(
                NotificationChannel(
                    CHANNEL_ID,
                    "Możliwe wygasanie — 4 piknięcia",
                    NotificationManager.IMPORTANCE_HIGH
                ).apply {
                    description = "Pełnoekranowe przypomnienie informacyjne co 15 min, dopóki ktoś go nie wyłączy."
                    setShowBadge(true)
                    setSound(soundUri, soundAttributes)
                }
            )
        }

        val fullScreen = PendingIntent.getActivity(
            ctx,
            0x584743,
            Intent(ctx, WygasanieActivity::class.java)
                .setAction("com.sterownikco.pro.SHOW_WYGASANIE")
                .setData(Uri.parse("sterownikco://wygasanie/$sequence"))
                .putExtra(WygasanieActivity.EXTRA_WARUNEK, warunek)   // [0.31.134]
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val notification = NotificationCompat.Builder(ctx, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.stat_sys_warning)
            .setContentTitle("MOŻLIWE WYGASANIE — DOŁÓŻ")
            .setContentText(
                if (warunek.isNotEmpty()) warunek
                else "Sprawdź palenisko. To ostrzeżenie, nie alarm bezpieczeństwa."
            )
            .setStyle(
                NotificationCompat.BigTextStyle().bigText(
                    (if (warunek.isNotEmpty()) warunek + "\n\n" else "") +
                        "Sprawdź palenisko i dołóż paliwa, jeśli potrzeba. To ostrzeżenie, nie potwierdzenie zgaśnięcia ani alarm dymu/przegrzania."
                )
            )
            .setCategory(NotificationCompat.CATEGORY_ALARM)
            .setPriority(NotificationCompat.PRIORITY_MAX)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setAutoCancel(false)
            .setOngoing(true)
            .setOnlyAlertOnce(false)
            .setContentIntent(fullScreen)
            .setFullScreenIntent(fullScreen, AlarmNotify.canFullScreen(ctx))
            .build()
        try {
            NotificationManagerCompat.from(ctx).notify(NOTIFICATION_ID, notification)
        } catch (_: SecurityException) {
            // The dashboard banner remains visible if Android notifications are disabled.
        }
    }

    /** Called after the controller accepted the shared mute, or when its status confirms it. */
    fun finishLocally(ctx: Context) = cancel(ctx)

    private fun cancel(ctx: Context) {
        try { NotificationManagerCompat.from(ctx).cancel(NOTIFICATION_ID) } catch (_: Exception) { /* ignore */ }
        try { ctx.sendBroadcast(Intent(ACTION_CLOSE).setPackage(ctx.packageName)) } catch (_: Exception) { /* ignore */ }
    }
}
